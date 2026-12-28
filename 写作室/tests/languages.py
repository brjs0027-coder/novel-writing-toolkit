"""Exercise the real writing room in two independent, disposable Edge contexts.

Run as a standalone process: python -B tests/languages.py. Both listeners are
loopback-only. No model process, real pairing code, personal files or browser
profile is involved.
"""
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
LANGUAGE = '#languageSwitch select'
LOCALES = {'en':'en','ja':'ja','zh':'zh-CN'}
TITLE = '写作室'
CHAPTER = '历史版本'
TEXT = '故事大纲\n\n🌊 世界档案\n添加批注'
QUOTE = '世界档案'
NOTES = [dict(quote=QUOTE, note='创作偏好')]
DRAFT = TEXT + '\n\n切换主题\nTranslate book\n日本語'
PROMPT = '翻译全文'


@contextmanager
def isolated():
    with ExitStack() as stack:
        folder = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='xj-lang-')))
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(folder),
            XINGJIAN_TOOLKIT=str(folder/'no-tools'), USERPROFILE=str(folder), HOME=str(folder)))
        stack.enter_context(patch.object(Path,'home',return_value=folder))
        (folder/'host.json').write_text(json.dumps(dict(host='ollama',model='gpt-oss:ui-test')),'utf8')
        import model
        stack.enter_context(patch.object(model,'locate',return_value=None))
        run = stack.enter_context(patch.object(model,'run',side_effect=AssertionError('No model calls')))
        import start, deployment, skill_catalog, agy_events
        store = start.store
        assert store.DB == folder/'books.db' and start.DATA == folder
        assert skill_catalog.HOME == model.HOME == folder
        stack.enter_context(patch.object(start.service,'OLD',folder/'empty.sqlite'))
        stack.enter_context(patch.object(deployment,'STANDARD',False))
        stack.enter_context(patch.object(deployment,'models',return_value=['gpt-oss:ui-test']))
        stack.enter_context(patch.object(agy_events,'status',
            return_value={'supported':False,'enabled':False,'reason':''}))
        store.init()
        with store.db(True) as c:
            manuscript = store.create(c,TITLE,'',{})
            store.add(c,manuscript,CHAPTER,TEXT,NOTES)
            clean = store.create(c,'Test novel','',{})
            store.add(c,clean,'The lantern','The light was gone.',[dict(quote='light',note='Check this.')])

        denied = []
        class Restricted(start.Handler):
            def do_POST(self):
                if self.path.rsplit('/',1)[-1] in {
                    'submit','agyToggle','deskTransfer','deskRecall','setDeployment',
                    'novelScan','novelAuto','pair','unpair','legacy','import','backup'
                }:
                    denied.append(self.path)
                    return self.reply({'error':'not in test scope'},403)
                super().do_POST()

        def listen(address):
            listener = start.ThreadingHTTPServer((address,0),Restricted)
            stack.callback(listener.server_close)
            thread = threading.Thread(target=listener.serve_forever,args=(.05,),daemon=True)
            thread.start()
            stack.callback(thread.join,3)
            stack.callback(listener.shutdown)
            return listener
        start.main = listen('127.0.0.1')
        start.LAN = listen('127.0.0.2')
        start.PAIR = secrets.token_urlsafe(32)
        start.EXPIRES = time.time()+600
        desktop = 'http://%s:%d/'%start.main.server_address
        paired = 'http://%s:%d/#%s'%(*start.LAN.server_address,start.PAIR)
        yield desktop, paired, manuscript, clean, folder
        run.assert_not_called()
        assert not denied, denied
        with store.db() as c:
            assert c.execute('select count(*) from jobs').fetchone()[0] == 0
            assert store.book(c,manuscript)['title'] == TITLE
            chapter = store.chapter(c,manuscript,1)
            assert (chapter['title'],chapter['body'],chapter['notes']) == (CHAPTER,DRAFT,NOTES)
            assert store.chapter(c,clean,1)['body'] == 'The light was gone.'


def ready(page):
    page.wait_for_function('()=>!!H && !!C && !changing && !offline && !!live && live.loaded()')
    page.locator(LANGUAGE).wait_for()


def check_locale(page, code):
    assert page.locator('html').get_attribute('lang')==LOCALES[code]
    assert page.locator(LANGUAGE).input_value()==code
    assert page.evaluate('c=>[...document.querySelectorAll(".chooseLanguage select")].every(e=>e.value===c)',code)
    assert page.evaluate("""()=>{
        const el=document.querySelector('#languageSwitch select'),r=el.getBoundingClientRect()
        return r.width>0 && r.height>0 && r.left>=0 && r.right<=innerWidth+1 &&
          document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)===el &&
          document.documentElement.scrollWidth<=innerWidth+1
    }"""), (page.viewport_size,code)
    return page.locator('#authorTools [data-act=annotate] span').inner_text()


def change(page, code):
    assert page.locator(LANGUAGE).input_value() != code
    if page.evaluate('H.local'):
        with page.expect_response('**/api/petLanguage') as response:
            page.select_option(LANGUAGE,code)
        assert response.value.ok and response.value.json()['language']==code
    else:
        page.select_option(LANGUAGE,code)
    assert page.evaluate("localStorage.getItem('writingRoom.language')")==code
    return check_locale(page,code)


def reload(page, code):
    page.reload()
    from shelf_actions import choose_book
    choose_book(page)
    ready(page)
    return check_locale(page,code)



def scan_english(page):
    # Use a Latin-only fixture to distinguish app labels from genuine CJK
    # manuscript content. Ignore other language names and editable values.
    leaks = {}
    def inspect(name,selector):
        found = page.locator(selector).evaluate(r"""root=>{
          const hits=[],han=/[\u3400-\u9fff]/
          const add=s=>{ if(s&&han.test(s))hits.push(s.trim().slice(0,110)) }
          for(const el of [root,...root.querySelectorAll('*')]){
            if(el.closest('script, style, .chooseLanguage, .skKey, [hidden], #stationCredit[translate=no]'))continue
            if(!(el instanceof HTMLOptionElement)&&!el.getClientRects().length)continue
            for(const k of ['title','placeholder','aria-label'])add(el.getAttribute(k))
            if(el.tagName==='TEXTAREA'||(el.matches('#prequel option')&&el.value!=='0'))continue
            for(const n of el.childNodes)if(n.nodeType===Node.TEXT_NODE)add(n.textContent)
          }
          return [...new Set(hits)]
        }""")
        if found:leaks[name]=found
    inspect('editor','body')
    controls=[
        ('#themes','#themeEditor'),('#hostSwitch','#deploySheet'),('#pickSkills','#choices'),
        ('#roomTools [data-act=translateBook]','#translator'),
        ('#authorTools [data-act=annotate]','#noteEdit'),
        ('#authorTools [data-act=paragraphs]','#revPane'),
        ('#authorTools [data-act=compare]','#comparison'),
        ('.hfIntent [data-v=review]','#req'),
        ('.hfIntent [data-v=edit]','#req'),
        ('#roomTools [data-act=import]','#importText'),
        ('#authorTools [data-act=handoff]','.hfTitle'),
        ('#historyLink','#comparison'),
        ('.typePanel summary','#typePreview'),('#bar [data-act=more]','#panel'),
        ('#library [data-act=config]','#panel'),('#library [data-act=plan]','#panel'),
        ('#library [data-act=memory]','#mq'),('#library [data-act=find]','#query')
    ]
    for selector,content in controls:
        if selector.startswith('#roomTools'):page.click('#bar [data-act=more]')
        if selector.startswith('.hfIntent'):page.click('#authorTools [data-act=handoff]')
        if selector.startswith('.typePanel'):page.click('#themes')
        page.click(selector)
        if selector.startswith('.hfIntent'):page.click('#hfAdvanced')
        if content in ('#revPane','#comparison'):
            if content=='#revPane':page.locator('[data-row-action=edit]').first.click()
            page.locator(content).wait_for()
            assert not page.is_visible('#dialog')
            inspect(selector,'#deskBody')
            page.click('#authorTools [data-act=manuscript]')
            continue
        page.locator('#dialog[open]').wait_for()
        page.locator(content).wait_for()
        if selector=='#library [data-act=config]':
            # A title that matches a UI label remains author data in the series picker.
            assert TITLE in page.locator('#prequel option').all_text_contents()
        inspect(selector,'#dialog')
        page.click('#dialog [data-act=close]')
        page.locator('#dialog').wait_for(state='hidden')
    if leaks:print('English UI residue',leaks,flush=True)
    else:print('PASS English labels in editor and',len(controls),'panels',flush=True)
    return leaks


def author_fields(page,expected):
    assert page.evaluate('B.title')==TITLE
    assert page.locator('#book b').text_content()==TITLE
    assert page.input_value('#heading')==CHAPTER
    assert page.input_value('#body')==expected
    assert page.evaluate('C.notes')==NOTES
    assert page.evaluate('document.title.startsWith(B.title) && $("crumb").textContent.startsWith(B.title)')


def select_quote(page):
    page.locator('#body').evaluate("""(el,quote)=>{
      const p=el.value.indexOf(quote)
      if(p<0)throw Error('missing text')
      el.focus();el.setSelectionRange(p,p+quote.length,'backward')
    }""",QUOTE)
    page.wait_for_function("q=>sel===q",arg=QUOTE)
    return selection(page)


def selection(page):
    return page.evaluate("""()=>[body.selectionStart,body.selectionEnd,body.selectionDirection,
      body.value.slice(body.selectionStart,body.selectionEnd),sel]""")


def exercise(browser,desktop,paired,manuscript,clean,folder):
    errors=[]
    def open_page(address,phone):
        p=browser.new_page(viewport=dict(width=390 if phone else 1366,height=844),
            is_mobile=phone,has_touch=phone,service_workers='block')
        p.set_default_timeout(11000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(address)
        from shelf_actions import choose_book
        choose_book(p)
        ready(p)
        assert p.evaluate('H.local')== (not phone)
        return p
    pc=open_page(desktop,False)
    phone=open_page(paired,True)
    try:
        pc.evaluate('id=>goBook(id)',clean)
        zh=check_locale(pc,'zh')
        en=change(pc,'en')
        assert zh!=en and reload(pc,'en')==en
        assert check_locale(phone,'zh')==zh
        for width in (1024,1366):
            pc.set_viewport_size(dict(width=width,height=844))
            assert check_locale(pc,'en')==en
        leaks=scan_english(pc)
        for page in (pc,phone):
            page.evaluate('id=>goBook(id)',manuscript)
            author_fields(page,TEXT)
        ja=change(phone,'ja')
        assert len({zh,en,ja})==3 and reload(phone,'ja')==ja
        author_fields(phone,TEXT)
        assert check_locale(pc,'en')==en
        assert (folder/'pet.language').read_text('ascii')=='en'

        pc.click('#deskActions [data-act=assistantPane]')
        pc.fill('#ask',PROMPT)
        pc.click('#sideReturn [data-act=paper]')
        pc.fill('#body',DRAFT)
        before=select_quote(pc)
        assert before[-2:]==[QUOTE,QUOTE] and pc.evaluate('dirty && C.body!==body.value')
        assert change(pc,'ja')==ja
        assert selection(pc)==before
        author_fields(pc,DRAFT)
        assert pc.input_value('#ask')==PROMPT
        pc.wait_for_function('()=>!dirty&&!saving&&!blocked')
        assert reload(pc,'ja')==ja
        author_fields(pc,DRAFT)
        assert pc.input_value('#ask')==PROMPT
        assert reload(phone,'ja')==ja
        author_fields(phone,DRAFT)
        assert not phone.input_value('#ask')
        before=select_quote(phone)
        assert change(phone,'en')==en and selection(phone)==before
        author_fields(phone,DRAFT)
        assert reload(phone,'en')==en
        for width in (320,360,390):
            phone.set_viewport_size(dict(width=width,height=844))
            assert check_locale(phone,'en')==en
        phone.tap('#mobile [data-act=pal]')
        phone.tap('#tabs [data-act=notes]')
        phone.locator('#info .card .quote').first.wait_for()
        assert phone.locator('#info .card .quote').first.text_content()==QUOTE
        assert phone.locator('#info .card p').first.text_content()==NOTES[0]['note']
        phone.tap('#mobile [data-act=paper]')
        assert change(pc,'zh')==zh and reload(pc,'zh')==zh
        assert check_locale(phone,'en')==en
        assert change(phone,'zh')==zh and reload(phone,'zh')==zh
        for page in (pc,phone):
            author_fields(page,DRAFT)
        assert (folder/'pet.language').read_text('ascii')=='zh'
        assert not errors,errors
        print('PASS independent desktop/touch locale, reload, prompt, draft, selection and untouched annotations')
        assert not leaks,leaks
    finally:
        phone.close()
        pc.close()


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
        try:
            with isolated() as session:
                exercise(browser,*session)
        finally:
            browser.close()

