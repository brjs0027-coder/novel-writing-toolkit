"""End-to-end paragraph revision in disposable local and paired touch sessions.

python -B tests/paragraphs.py
No host worker is started. Screenshots come only from the private test pages.
"""
from pathlib import Path
import tempfile

from author_tools import isolated_studio, ready, sync_playwright

WORK=Path(__file__).resolve().parents[2]/'work'
INTRO='　　潮水慢慢地逐渐漫过石阶，灯塔的影子被一点一点地拉长。'
REVISED='　　潮水漫过石阶。灯塔的影子越过堤岸，落在她脚边。'
SECOND='“那座灯塔，是谁点亮的？”'
THIRD='她不由自主地默默想了一想。'
LAST='船夫收起缆绳，没有回答。'
QUOTE='灯塔'
SOURCE='\n\n'.join((INTRO,SECOND,THIRD,LAST))
NOTE='留下影子的落点，去掉重复的副词。'
FOLLOW='“灯塔是你点亮的吗？”'
NEXT='风从海上吹来。\n\n她拆开信封。'


def exercise(browser,server,url,phone):
    book=server.service.api('new',dict(title='潮汐与回信'))
    with server.store.db(True) as c:
        server.store.add(c,book,'归航',SOURCE)
        server.store.add(c,book,'来信',NEXT)
        server.store.add(c,book,'月光','窗台上躺着一枚贝壳。')
    viewport={'width':390,'height':844} if phone else {'width':1240,'height':782}
    context=browser.new_context(viewport=viewport,is_mobile=phone,has_touch=phone,service_workers='block')
    context.add_init_script('localStorage.xjBook='+str(book))
    page=context.new_page()
    page.set_default_timeout(6500)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    def hit(selector):
        loc=page.locator(selector)
        if phone:loc.tap()
        else:loc.click()
    def wait(expr):page.wait_for_function('()=>('+expr+')')
    def row(source):
        page.wait_for_function("s=>!turning && $('revSource')?.textContent===s",arg=source)
    def move(name):hit('[data-move="'+name+'"]')
    def close():
        hit('#dialog [data-act=close]')
        wait('!dlg.open')
    def tool(name):hit('#authorTools [data-act="'+name+'"]')
    def tag(text):hit('#revPane .tagTray button:has-text("'+text+'")')
    def jump(number):
        hit('#pickRow')
        page.fill('#revGoto',str(number))
        move('jump')
    def current(n=1):
        with server.store.db() as c:return server.store.chapter(c,book,n)
    def opening():
        tool('paragraphs')
        page.locator('#revSource').wait_for()
    def layout():
        assert page.evaluate("""()=>['dialog','panel','revPane'].every(k=>{
          const r=$(k).getBoundingClientRect()
          return r.left>=-1&&r.right<=innerWidth+1&&$(k).scrollWidth<=$(k).clientWidth+1})"""),page.viewport_size
        blocked=page.evaluate("""()=>[...document.querySelectorAll('.revFoot button')].filter(b=>{
          const r=b.getBoundingClientRect()
          return !b.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2))
        }).map(b=>b.innerText)""")
        assert not blocked,(page.viewport_size,blocked)
    def selection(fragment):
        page.locator('#revSource').evaluate("""(el,text)=>{
          const r=new Range(),i=el.textContent.indexOf(text)
          r.setStart(el.firstChild,i);r.setEnd(el.firstChild,i+text.length)
          const sel=getSelection();sel.removeAllRanges();sel.addRange(r)
        }""",fragment)
        hit('#revSelect')
        assert fragment in page.inner_text('#revSelection'),page.inner_text('#panel')
    def check_repeated_quote():
        close()
        if phone:hit('#mobile [data-act=pal]')
        hit('#tabs [data-act=notes]')
        hit('#info [data-act=locate][data-v="1"]')
        wait("body.selectionStart===body.value.lastIndexOf('灯塔') && body.selectionEnd===body.selectionStart+2")
        opening()
    try:
        page.goto(url)
        ready(page)
        assert page.evaluate('H.local')!=phone and page.evaluate('B.id')==book
        opening()
        assert page.text_content('#revSource')==INTRO,('initial paragraph',page.text_content('#revSource'))
        assert page.locator('[data-move=prevChapter]').is_disabled()
        assert page.locator('[data-move=back]').is_disabled()
        page.fill('#revText',REVISED)
        page.fill('#revOpinion',NOTE)
        tag('多余定语/废话')
        tag('AI腔/翻译腔')
        layout()
        if WORK.is_dir():
            # Let the native mobile tap highlight fade before the visual check.
            if phone:page.wait_for_timeout(320)
            page.screenshot(path=WORK/('rev-mobile.png' if phone else 'rev-pc.png'))
        for w,h in ([(320,650),(360,740)] if phone else [(1024,700),(1370,870)]):
            page.set_viewport_size(dict(width=w,height=h))
            layout()
        page.set_viewport_size(viewport)
        close()
        assert current()['body']==SOURCE and not current()['notes']
        page.reload()
        ready(page)
        opening()
        row(INTRO)
        assert page.input_value('#revText')==REVISED and page.input_value('#revOpinion')==NOTE
        assert page.locator('#revPane [aria-pressed=true]').count()==2
        assert '已恢复' in page.inner_text('#panel')
        move('go')
        row(SECOND)
        saved=current()
        assert saved['body']==SOURCE.replace(INTRO,REVISED)
        assert saved['notes']==[dict(quote=INTRO,note='【AI腔/翻译腔】【多余定语/废话】'+NOTE)]
        assert page.inner_text('#noteCount')=='1'
        move('back')
        row(REVISED)
        move('forward')
        row(SECOND)
        selection(QUOTE)
        hit('#revClear')
        selection(QUOTE)
        tag('好句习惯保留')
        move('save')
        wait("!turning && C.notes.length===2")
        assert current()['notes'][1]['start']==saved['body'].rindex(QUOTE)
        assert current()['notes'][1]['quote']==QUOTE
        check_repeated_quote()
        row(SECOND)
        page.fill('#revText',FOLLOW)
        move('forward')
        hit('#keepEditing')
        assert page.input_value('#revText')==FOLLOW and FOLLOW not in current()['body']
        move('forward')
        hit('#savePassThen')
        row(THIRD)
        assert FOLLOW in current()['body']
        # The second occurrence moved two characters toward the beginning
        # inside the edited paragraph. It must not jump to the first one.
        check_repeated_quote()
        row(FOLLOW)
        move('forward')
        row(THIRD)
        hit('#revRemove')
        assert page.input_value('#revText')==''
        hit('#revRevert')
        assert page.input_value('#revText')==THIRD
        hit('#revRemove')
        move('go')
        row(LAST)
        composed='\n\n'.join((REVISED,FOLLOW,LAST))
        assert current()['body']==composed
        assert page.locator('[data-move=forward]').is_disabled()
        hit('#revCompare')
        page.locator('#cmRows [data-cm]').first.wait_for()
        assert page.evaluate("async()=>Number($('cmSource').value)===(await window.reviewSnapshot()).id")
        assert page.locator('#cmSource option:checked').text_content().startswith('本轮批改前的原稿')
        assert THIRD in page.inner_text('#cmRows')
        page.locator('#cmRows [data-cm]').first.click()
        wait("!$('cmUndo').disabled")
        assert current()['body']!=composed
        hit('#cmUndo')
        wait("$('cmUndo').disabled && !saving")
        assert current()['body']==composed and len(current()['notes'])==2
        close();tool('paragraphs')
        page.locator('#revSource').wait_for()
        jump(1)
        row(REVISED)
        jump(3)
        row(LAST)
        move('go')
        wait("C.n===2 && !turning")
        assert page.text_content('#revSource')=='风从海上吹来。'
        page.select_option('#chapterPicker','3')
        row('窗台上躺着一枚贝壳。')
        assert page.locator('[data-move=nextChapter]').is_disabled()
        move('prevChapter')
        row('风从海上吹来。')
        hit('#revAsk')
        page.locator('#req').wait_for()
        assert page.evaluate("currentKind==='line' && picked.quote==='风从海上吹来。'")
        close()
        opening()
        row('风从海上吹来。')
        page.fill('#revText','风从海面上掠过。')
        page.select_option('#chapterPicker','1')
        hit('#keepEditing')
        assert page.input_value('#chapterPicker')=='2'
        page.select_option('#chapterPicker','3')
        hit('#savePassThen')
        row('窗台上躺着一枚贝壳。')
        assert current(2)['body']=='风从海面上掠过。\n\n她拆开信封。'
        page.fill('#revText','一枚贝壳搁在窗台。')
        move('go')
        wait('!dlg.open')
        assert current(3)['body']=='一枚贝壳搁在窗台。'
        assert not errors,errors
        print('PASS',('paired mobile' if phone else 'desktop'),
              'open, draft recovery, tags, quote, navigation, delete, compare, undo, jump, chapter selection, finish')
    finally:context.close()


if __name__=='__main__':
    if WORK.is_dir():tempfile.tempdir=str(WORK.resolve())
    with isolated_studio() as (server,desktop,paired),sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
        exercise(browser,server,desktop,False)
        exercise(browser,server,paired,True)
        browser.close()
