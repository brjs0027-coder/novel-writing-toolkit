"""Real UI regression, isolated library, paired browser and request review. No model is invoked."""
import os,tempfile
from contextlib import ExitStack
from pathlib import Path
from playwright.sync_api import sync_playwright
from public_skills_ui import live_fixture

def run(stack,folder,pw):
    output=Path(os.environ.get('PUBLIC_SKILL_QA',folder))
    output.mkdir(parents=True,exist_ok=True)
    def setup(p,lang,phone):
        p.on('pageerror',lambda e: print('JS error',str(e),flush=True))
        p.on('response',lambda r: print('HTTP',r.status,r.url.split('?')[0]) if r.status>=400 else None)
    page,blocked,errors,store,b=live_fixture(stack,folder,pw,setup)
    with store.db(True) as c:
        store.add(c,b,'一封没有署名的信','送信人把一只空信封放在窗台上。\n\n“船还回来吗？”她问。\n没有人回答。\n码头上的风转了向。')
        for title in ['倒着走的钟','转角书店','南山旧事','树下有光','银河便利店']:
            novel=store.create(c,title,'',{})
            store.add(c,novel,'开篇','街角的旧书店今晚还亮着灯。')
    def shot(name):
        p.wait_for_timeout(340)
        p.screenshot(path=str(output/('desk-'+name+'.png')))
    def click(css):
        p.locator(css).first.click(timeout=3500)
    for width,height,lang,phone in [(1440,900,'zh',False),(390,844,'zh',True),(1150,760,'en',False),(1350,850,'ja',False),(375,812,'ja',True),(320,650,'en',True)]:
        print(width,lang,flush=True)
        p=page(width,lang,phone,on_shelf=True)
        p.set_viewport_size(dict(width=width,height=height))
        p.set_default_timeout(5200)
        suffix=str(width)+'-'+lang
        try:
            assert p.locator('#stationCredit').count()==1 and p.is_visible('#stationCredit')
            shot('shelf-'+suffix)
            hint=p.locator('#petDragHint')
            assert hint.is_visible()!=phone
            if not phone:
                assert hint.inner_text()=={'zh':'可拖拽 · 可移动','en':'Drag to move','ja':'ドラッグで移動'}[lang]
                assert hint.evaluate("n=>getComputedStyle(n).pointerEvents==='none'")
                label=hint.bounding_box()
                actor=p.locator('#actor').bounding_box()
                assert label['y']+label['height']<=actor['y']+1
                assert abs(label['x']+label['width']/2-actor['x']-actor['width']/2)<1
                p.wait_for_function("()=>!!document.querySelector('#actor').onpointerdown")
                p.mouse.move(actor['x']+actor['width']/2,actor['y']+actor['height']/2)
                p.mouse.down()
                p.mouse.move(420,340,steps=6)
                assert not hint.is_visible() and p.is_visible('#scene.free #actor')
                p.mouse.up()
                assert hint.is_visible()
                p.set_viewport_size(dict(width=903,height=889))
                p.wait_for_function("()=>document.querySelector('#scene.free')?.parentElement.parentElement.id==='shelfPocket'")
                assert hint.is_visible()
                p.reload()
                p.wait_for_selector('#scene.free #petDragHint')
                assert hint.is_visible()
                p.set_viewport_size(dict(width=width,height=height))
                p.wait_for_selector('#railDesk #petHome')
                click('#petHome')
                assert hint.is_visible() and not p.is_visible('#scene.free')

            # Inspect both native links without sending email or visiting a remote site.
            from urllib.parse import urlsplit,parse_qs
            p.evaluate('''()=>{window.outgoing=[];document.addEventListener("click",e=>{
              const link=e.target.closest("#shelfReach a")
              if(link){e.preventDefault();outgoing.push(link.href)}
            },true)}''')
            assert p.is_visible('#homeFeedback') and p.is_visible('#homeStar')
            click('#homeFeedback')
            assert not p.is_visible('#dialog')
            assert p.locator('#feedbackAddress b').inner_text()=='zbb17910@gmail.com'
            assert p.is_visible('#copyAddress')
            p.evaluate('''()=>{Object.defineProperty(navigator,'clipboard',{configurable:true,
                 value:{writeText:async str=>{window.testCopied=str}}})}''')
            click('#copyAddress')
            assert p.evaluate('window.testCopied')=='zbb17910@gmail.com'
            click('#dismissAddress')
            assert not p.is_visible('#feedbackAddress')
            click('#homeStar')
            mail,project=p.evaluate('window.outgoing')
            address=urlsplit(mail)
            assert (address.scheme,address.path)==('mailto','zbb17910@gmail.com')
            assert parse_qs(address.query)=={'subject':[{'zh':'MAX的写作站 · 使用反馈','en':'MAX Writing Room · Feedback','ja':'MAXの執筆室へのフィードバック'}[lang]]}
            assert project=='https://github.com/brjs0027-coder/novel-writing-toolkit'
            p.fill('#bookSearch','雾港')
            assert p.locator('.bookrow').count()==1
            click('.bookrow')
            p.wait_for_selector('#body')
            assert p.evaluate('C.n')==1
            shot('book-'+suffix)
            assert hint.is_visible()!=phone
            click('#meter [data-act=next]')
            p.wait_for_function('()=>C.n===2 && !changing')
            click('#authorTools [data-act=paragraphs]')
            p.wait_for_selector('.deskLine')
            assert p.locator('.deskLine').count()==4 and not p.is_visible('#dialog')
            for intent in ['edit','note']:
                assert p.locator('[data-row-action="'+intent+'"]').count()==4
            shot('lines-'+suffix)
            click('[data-paragraph="1"] [data-row-action=note]')
            p.fill('#revOpinion','这句问得太急了，停一下。')
            shot('note-'+suffix)
            click('#revPane [data-move=save]')
            p.wait_for_function("()=>C.notes.length===1 && !turning && !document.getElementById('revPane')")
            assert p.evaluate('C.notes[0].quote')=='“船还回来吗？”她问。'
            click('[data-paragraph="2"] [data-row-action=edit]')
            p.fill('#revText','他把那枚邮票轻轻按平。')
            click('#revPane [data-move=save]')
            p.wait_for_function("()=>C.body.includes('他把')&&!turning")
            click('#authorTools [data-act=compare]')
            p.wait_for_selector('#comparison')
            assert not p.is_visible('#dialog') and not p.is_visible('#reading')
            if width in [1440,390]:
                p.wait_for_function("()=>!document.getElementById('toast').textContent")
                p.locator('#cmOnly').check()
            shot('compare-'+suffix)
            click('#authorTools [data-act=manuscript]')
            assert '他把那枚邮票' in p.input_value('#body')
            if width in [1440,390,1350,1150]:
                click('#authorTools [data-act=handoff]')
                p.wait_for_selector('#hfContent #hfView',state='attached')
                shot('submit-'+suffix)
                click('#dialog [data-act=close]')
                click('#pickSkills')
                click('#skPublic')
                assert p.locator('#choices .skItem').count()==21
                shot('skills-'+suffix)
                click('#dialog [data-act=close]')
            click('#bar [data-act=more]')
            p.wait_for_selector('#roomTools')
            click('#dialog [data-act=close]')
            if phone:click('#mobile [data-act=shelf]')
            click('#deskActions [data-act=run]')
            p.wait_for_selector('#requestPane')
            shot('run-'+suffix)
            assert not p.locator('#cap').count() and p.locator('#requestPane').inner_text().find('最多调用')<0
            p.fill('#req','沿着这条河一直走。')
            if not phone:
                click('#requestPane [data-act=deployment]')
                click('#returnToWriting')
                assert p.input_value('#req')=='沿着这条河一直走。'
            click('#requestPane [data-act=help]')
            shot('guide-'+suffix)
            click('#guidePane [data-act=guideBack]')
            p.wait_for_selector('#requestPane')
            assert p.input_value('#req')=='沿着这条河一直走。'
            click('#dialog [data-act=close]')
            click('#book')
            p.wait_for_selector('#homePage')
            p.reload()
            p.wait_for_selector('#bookGrid .bookrow')
            assert p.evaluate('!C && !B')
            assert not errors,errors
        except Exception:
            shot('failure')
            print(p.locator('body').inner_text()[:650],flush=True)
            raise
        with store.db(True) as c:
            # Restore this temporary chapter for the next viewport.
            h=store.chapter(c,b,2)
            store.save(c,b,2,h['rev'],h['title'],h['body'].replace('他把那枚邮票轻轻按平。','没有人回答。'),[],'test')
        p.context.close()
    assert not blocked.called
    print('PASS • shelf, inline edit, notes, compare, request form, guide and paired layouts')
if __name__=='__main__':
    with ExitStack() as stack:
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        run(stack,folder,stack.enter_context(sync_playwright()))

