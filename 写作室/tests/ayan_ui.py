"""Run python -B tests/ayan_ui.py. Separate browser profiles, no actual model."""
from pathlib import Path
from unittest.mock import patch
from author_tools import sync_playwright, isolated_studio, ready, controls

TITLE='Max的临时校样'
LINE='  第二回见面，她还是带了书。<b>不要加粗我</b>  '
SOURCE='雨停了。🐈\n\n'+LINE+'\n\n'+LINE+'\n\n“给你留的。'
def session(s,browser,url,book,lang,phone):
    width,height=(390,844) if phone else (1440,918)
    ctx=browser.new_context(viewport={'width':width,'height':height},has_touch=phone,is_mobile=phone,
        locale=lang,service_workers='block' if phone else 'allow')
    ctx.add_init_script('localStorage.xjBook='+str(book)+';localStorage.setItem("writingRoom.language","'+lang+'");')
    page=ctx.new_page()
    page.set_default_timeout(12500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('response',lambda r:errors.append(str(r.status)+' '+r.url.split('/')[-1]) if r.status>=400 else None)
    def hit(selector):
        el=page.locator(selector)
        el.tap() if phone else el.click()
    def check_theme(name):
        page.wait_for_function('key=>document.body.dataset.theme===key',arg=name)
    def safe():
        return page.evaluate("""()=>[...document.querySelectorAll('body,#bar,#library,#mobile,#meter,#reading,#authorTools,#dialog[open],#panel,#themeEditor,#proofDesk,#pal,#themeEditor .schemes,.talkQuick')]
          .filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2).map(e=>[e.id||e.className,e.scrollWidth-e.clientWidth])""")
    from shelf_actions import choose_book
    try:
        page.goto(url)
        choose_book(page,book)
        ready(page)
        check_theme('ayan')
        assert page.evaluate("()=>live.actor==='Local' && $('body').value.length>40")
        controls(page)
        assert '2'==page.inner_text('#ayanCount')
        assert page.is_visible('#lint')
        assert page.evaluate("""()=>[...document.querySelectorAll('#library header img,#restingCat img,#ayanFold')].every(i=>i.complete&&i.naturalWidth>=180)""")
        hit('#lint')
        assert page.locator('#proofDesk [data-proof]').count()==2
        assert not safe(),safe()
        assert page.locator('#proofDesk .paperLine b').count()==0
        assert '<b>' in page.inner_text('[data-proof="0"] .paperLine')
        assert '2' in page.inner_text('[data-proof="0"] b') and '3' in page.inner_text('[data-proof="0"] small')
        hit('[data-proof="0"]')
        page.wait_for_function('q=>body.selectionStart===body.value.lastIndexOf(q)&&body.value.slice(body.selectionStart,body.selectionEnd)===q',arg=LINE.strip())
        assert page.input_value('#body')==SOURCE and page.evaluate("()=>!dirty&&!dlg.open&&document.body.dataset.tab==='paper'")
        hit('#lint')
        hit('[data-proof="1"]')
        page.wait_for_function("()=>body.value.slice(body.selectionStart,body.selectionEnd)==='“'")
        assert page.input_value('#body')==SOURCE
        # Preview, Escape and saved preference are separate states.
        hit('#themes')
        assert page.inner_text('[data-scheme=ayan]')=={'zh':'Max','en':'Max','ja':'Max'}[lang]
        hit('[data-scheme=violet]');check_theme('violet')
        page.keyboard.press('Escape');check_theme('ayan')
        hit('#themes');hit('#cuteToggle');hit('#themeHere');check_theme('cute')
        hit('#themes');hit('[data-scheme=ayan]');hit('#themeHere');check_theme('ayan')
        hit('#themes');page.select_option('#adorn','none');hit('#night');hit('#themeHere')
        page.reload();choose_book(page,book);ready(page);check_theme('ayan')
        assert page.evaluate("()=>document.body.classList.contains('dark') && document.body.dataset.decor==='none'") and not page.is_visible('#restingCat')
        hit('#themes')
        assert bool(page.locator('#themeAll').count())!=phone
        hit('[data-scheme=ayan]');hit('#night')
        hit('#themeHere' if phone else '#themeAll')
        page.wait_for_function('()=>!dlg.open')
        assert page.input_value('#body')==SOURCE
        sizes=[(320,650),(360,740),(390,844),(768,960),(844,390)] if phone else [(975,705),(1092,720),(1200,780),(1366,768),(1600,960)]
        for w,h in sizes:
            page.set_viewport_size(dict(width=w,height=h))
            page.wait_for_timeout(100)
            if h>550:controls(page)
            assert not safe(),(lang,w,safe())
            hit('#themes')
            assert not safe(),(lang,w,safe())
            assert page.evaluate("""()=>{const a=document.querySelector('[data-scheme=ayan] .sample');return Math.abs(a.clientWidth-a.clientHeight)<=1}""")
            hit('#dialog [data-act=close]')
            hit('#lint');assert not safe(),(lang,w,safe())
            hit('#dialog [data-act=close]')
        assert not errors,(lang,errors)
        if not phone and lang=='zh':
            page.wait_for_function("()=>navigator.serviceWorker.controller!==null")
            assert page.evaluate("""async()=>{const a=await caches.keys();const c=await caches.open(a.find(k=>k.startsWith('writing-room-ayan-')))
             const req=await Promise.all(['flow.css','ayan.css','ayan-proof.png','mark.svg','stage.js','ayan-192.png','ayan-32.png','ayan-512.png'].map(u=>c.match('/'+u)))
             return req.every(r=>r&&r.ok)}""")
            ctx.set_offline(True)
            page.reload(wait_until='domcontentloaded')
            page.wait_for_function("()=>offline && !!C && live && live.loaded()")
            assert page.input_value('#body')==SOURCE and page.inner_text('#ayanCount')=='2'
            hit('#lint');hit('[data-proof="1"]')
            page.wait_for_function("()=>body.value.slice(body.selectionStart,body.selectionEnd)==='“'")
            print('PASS cached desktop reload, actor, manuscript and local check while offline',flush=True)
        print('PASS',lang,'paired' if phone else 'desktop','proof locations, theme settings, actor and 5 sizes',flush=True)
    finally:ctx.close()

if __name__=='__main__':
    with isolated_studio(2) as (s,pc,lan),sync_playwright() as pw:
        with s.store.db(True) as c:
            book=s.store.create(c,TITLE)
            s.store.add(c,book,'重逢',SOURCE)
        b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--disable-webgl'])
        try:
            with patch.dict(s.engine.HOST,host='ollama',exe='',actor='Local',model='qwen2.5',label='Ollama'):
                for lang in ('zh','en','ja'):
                    for phone in (False,True):
                        session(s,b,lan if phone else pc,book,lang,phone)
        finally:b.close()
        with s.store.db() as c:assert s.store.chapter(c,book,1)['body']==SOURCE
