"""Integrated editor regressions. Use temporary loopback stores, never a model."""
from author_tools import isolated_studio, sync_playwright,ready
from pathlib import Path
from unittest.mock import patch
import json, os, sys

BEFORE='八月最后一天，林夏听见有人敲门。\n\n“你要不要先坐下，喝杯茶？”林夏问。\n\n他没动。'
AFTER=BEFORE.replace('你要不要先坐下，喝杯茶？','你还来干什么？')
PREV=dict(quote='喝杯茶',note='这两个人刚吵完架，怎么还客客气气的？')
NOTE=dict(quote='你还来干什么？',note='让陈屿在门口多站一会儿，别马上接话。')
def assert_fits(p,stage):
    p.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
    result=p.evaluate("""()=>[...document.querySelectorAll(
      'body,main,#bar,#themes,#library,#mobile,#meter,#reading,#authorTools,#authorTools button,#dialog[open],#panel,'+
      '#themeEditor,#pal,#pal header,#hfContent,.hfIntent button,#hfView,.hfActions,#tabs button,.quick button,'+
      '#actions,#studioEntry,#info,.toolGroup,#roomTools,#cmVersion,#hfOptions,.hfTiming,#phonePane,#hostSwitch')]
      .filter(e=>e.clientWidth&&e.scrollWidth>e.clientWidth+2).map(e=>[e.id||e.textContent.slice(0,22),e.scrollWidth-e.clientWidth])""")
    assert not result,(p.viewport_size,stage,result)

def test(browser,s,url,bid,phone,lang):
    initial=(390,844) if phone else (1440,900)
    ctx=browser.new_context(locale=lang,viewport=dict(zip(('width','height'),initial)),has_touch=phone,is_mobile=phone,service_workers='block')
    ctx.add_init_script(f'localStorage.xjBook={bid};localStorage.setItem("writingRoom.language","{lang}");')
    p=ctx.new_page();p.set_default_timeout(11000)
    issues=[];attempts=[]
    p.on('pageerror',lambda e:issues.append(str(e)))
    p.on('request',lambda req:attempts.append(req.url) if req.url.split('/')[-1] in ('pair','submit','themeDefault','nativeSkillSync','studioChat','voiceChat') else None)
    def snap(name):
        if os.environ.get('FLOW_SHOTS') and lang=='zh':
            path=Path(os.environ['FLOW_SHOTS']);path.mkdir(parents=True,exist_ok=True)
            p.wait_for_timeout(250)
            p.screenshot(path=path/(('phone-' if phone else 'pc-')+name+'.png'))
    def click(k):
        a=p.locator(k)
        if phone:a.tap()
        else:a.click()
    def close():
        click('#dialog [data-act=close]')
        p.locator('#dialog').wait_for(state='hidden')
    def width(w,h):
        p.set_viewport_size({'width':w,'height':h})
    def wait(s):
        p.wait_for_function("()=>"+s)
    def tool(name):
        click('#authorTools [data-act='+name+']')
    def safe(k):
        p.locator(k).wait_for()
        assert p.locator(k).evaluate("""e=>{const r=e.getBoundingClientRect();return e.contains(document.elementFromPoint(r.x+r.width*.5,r.y+r.height*.5))}"""),k
    try:
        p.goto(url)
        from shelf_actions import choose_book
        choose_book(p)
        ready(p)
        assert (p.evaluate('H.local')== (not phone)) and p.input_value('#body')==AFTER
        assert p.locator('#authorTools>button,#authorTools>.noteOp').count()==6
        for w,h in ([(320,620),(360,750),(390,844),(768,910),(960,740),initial] if phone else [(961,705),(1024,720),(1280,740),(1366,770),(1560,980),initial]):
            width(w,h);assert_fits(p,'paper')
            for key in ('#relayButton','#themes','#historyLink','#noteCount','#pickSkills','#authorTools [data-act=annotate]','#authorTools [data-act=handoff]'):
                safe(key)
        assert p.inner_text('#noteCount')=='1'
        snap('editor')
        click('#noteCount')
        p.locator('#info [data-act=locate]').first.wait_for()
        assert NOTE['note'] in p.inner_text('#info')
        click('#info [data-act=locate]')
        wait("body.selectionStart!==body.selectionEnd&&document.body.dataset.tab==='paper'")
        if not phone:
            click('#bar [data-act=fold]');safe('#compactRelay #relayButton')
            click('#bar [data-act=fold]');safe('#relaySlot #relayButton')
        click('#relayButton');p.locator('#relayRows').wait_for()
        if phone:
            assert p.locator('#phoneSetup,[data-act=pair]').count()==0
        else:
            click('#phoneSetup summary');p.locator('#phonePane').wait_for()
            assert p.inner_text('#qr')=='' and p.locator('[data-act=pair]').count()==1
            snap('pair')
        assert_fits(p,'paired');close()
        click('#bar [data-act=more]');p.locator('#roomTools').wait_for()
        for act in ['translateBook','export','goto','petConfig','fork']:
            assert p.locator('#roomTools [data-act='+act+']').is_visible()
        assert p.locator('#roomTools [data-act=backup]').is_visible()!=phone
        assert_fits(p,'more');close()
        click('#themes');click('.typePanel summary')
        p.locator('#fs').fill('22');p.locator('#lh').fill('2.3');click('#sans');click('#cuteToggle')
        wait("document.body.dataset.theme==='cute'")
        assert_fits(p,'type')
        assert p.evaluate("getComputedStyle($('typePreview')).fontSize")== '22px'
        p.keyboard.press('Escape')
        wait("!dlg.open&&document.body.dataset.theme==='ayan'")
        assert p.evaluate('localStorage.xjFs||null') is None
        click('#themes');click('.typePanel summary')
        p.locator('#fs').fill('21');p.locator('#lh').fill('2.2');click('#sans')
        snap('theme')
        click('#themeHere');wait('!dlg.open')
        p.reload()
        from shelf_actions import choose_book
        choose_book(p)
        ready(p)
        assert p.evaluate('[localStorage.xjFs,localStorage.xjLh,localStorage.xjSans]')==['21','2.2','1']
        assert p.evaluate("getComputedStyle(body).fontSize")=='21px'
        click('#historyLink');p.locator('#cmFull').wait_for();assert not p.locator('#cmRestore').is_visible()
        click('#cmFull summary');assert_fits(p,'history')
        assert p.inner_text('#pastTitle')=='来信' and p.text_content('#pastBody')==BEFORE
        assert PREV['note'] in p.inner_text('#pastNotes') and NOTE['note'] in p.inner_text('#currentNotes')
        assert p.locator('#cmSource option:not(:disabled)').count()==1
        assert p.text_content('#currentBody')==AFTER and p.inner_text('#currentTitle')=='第二次见面'
        click('#cmRestore');safe('#cmCancel')
        click('#cmCancel');assert not p.locator('#cmConfirm').is_visible()
        assert p.input_value('#body')==AFTER
        click('#cmFull summary');snap('compare');tool('manuscript')
        if not phone:
            click('#lint');click('#proofDesk [data-act=review]')
            p.locator('#hfSubmit').wait_for()
            assert p.get_attribute('.hfIntent [data-v=review]','aria-pressed')=='true'
            close()
        tool('handoff')
        p.locator('#hfSubmit').wait_for()
        assert_fits(p,'handoff')
        assert p.input_value('#req')==''
        click('.hfTabs [data-v=notes]')
        assert NOTE['note'] in p.inner_text('#hfView')
        extra='保留人物的动作，只改不合适的对白。'
        p.fill('#req',extra)
        click('.hfIntent [data-v=review]')
        click('.hfTabs [data-v=request]')
        assert '你要不要先坐下' in p.input_value('#hfInstruction')
        click('#sendChanges')
        assert '你要不要先坐下' not in p.input_value('#hfInstruction')
        p.fill('#hfInstruction','只检查说话的口吻。')
        click('#hfAdvanced')
        assert not p.locator('#cap').count()
        p.select_option('#delay','3600')
        click('.hfIntent [data-v=edit]')
        assert not p.locator('#cap').count() and p.input_value('#delay')=='3600'
        assert p.input_value('#req')==extra and '只检查说话' not in p.input_value('#hfInstruction')
        click('.hfIntent [data-v=review]')
        assert not p.locator('#cap').count() and p.input_value('#hfInstruction')=='只检查说话的口吻。'
        assert_fits(p,'options')
        click('[data-act=hfConfig]');p.locator('#cfgPane').wait_for()
        p.fill('#style','这个修改应当放弃')
        click('#dialog [data-act=close]')
        p.locator('#hfSubmit').wait_for()
        assert p.input_value('#hfInstruction')=='只检查说话的口吻。'
        assert p.evaluate("B.cfg.style")!='这个修改应当放弃'
        click('[data-act=hfConfig]');p.locator('#cfgPane').wait_for()
        p.fill('#style','尽量少用形容词')
        click('[data-act=saveCfg]');p.locator('#hfSubmit').wait_for()
        assert p.evaluate("B.cfg.style")=='尽量少用形容词'
        assert p.input_value('#req')==extra and not p.locator('#cap').count() and p.input_value('#delay')=='3600'
        assert p.input_value('#hfInstruction')=='只检查说话的口吻。'
        click('#hfAdvanced');click('#hfSkills')
        p.locator('#skSave').wait_for()
        p.wait_for_function("()=>!$('skillPicker').inert")
        p.locator('.skItem input[type=checkbox]:enabled').first.click()
        click('#skSave')
        p.locator('#hfSubmit').wait_for()
        assert p.evaluate('activeSkills().length')==1
        assert p.input_value('#req')==extra and not p.locator('#cap').count() and p.input_value('#delay')=='3600'
        assert p.input_value('#hfInstruction')=='只检查说话的口吻。'
        click('#hfSkills');p.locator('#skSave').wait_for();click('#dialog [data-act=close]')
        p.locator('#hfSubmit').wait_for()
        assert p.input_value('#req')==extra and p.evaluate('activeSkills().length')==1
        p.fill('#req','字'*8001)
        assert p.locator('#hfSubmit').is_disabled() and p.locator('#hfLimit').is_visible()
        p.fill('#req',extra)
        click('.hfIntent [data-v=edit]')
        click('#sendChanges')
        click('.hfTabs [data-v=notes]')
        snap('send')
        if phone:width(320,620)
        assert_fits(p,'note with changes')
        click('[data-act=hfMode][data-v=all]')
        p.locator('#hfView details').first.wait_for()
        assert p.input_value('#req')==''
        click('[data-act=hfMode][data-v=one]')
        p.locator('#hfSubmit').wait_for()
        assert p.input_value('#req')==extra and p.input_value('#delay')=='3600'
        close();width(*initial)
        assert not attempts and not issues,(attempts,issues)
        previous=p.evaluate('C.rev')
        click('#historyLink');click('#cmFull summary')
        click('#cmRestore')
        with p.expect_response('**/api/restore') as saved:click('#cmApply')
        assert saved.value.ok
        wait('!changing&&!dlg.open&&C.title==="来信"')
        assert p.input_value('#body')==BEFORE and p.evaluate('C.notes')==[PREV]
        assert p.evaluate('C.rev')>previous
        click('#historyLink');click('#cmFull summary')
        wait("$('pastBody').textContent.length>0")
        assert p.text_content('#pastBody')==AFTER
        click('#cmRestore');click('#cmApply')
        wait('!changing&&!dlg.open&&C.title==="第二次见面"')
        assert p.input_value('#body')==AFTER and p.evaluate('C.notes')==[NOTE]
        assert not attempts and not issues,(attempts,issues)
        click('#noteCount')
        click('#info [data-act=editNote]')
        assert p.input_value('#crit')==NOTE['note']
        p.fill('#crit','取消修改的批注');close()
        assert p.evaluate('C.notes')==[NOTE]
        click('#info [data-act=editNote]')
        p.fill('#crit','留一会儿空白。')
        click('#noteEdit [data-tag="仅这次"]')
        with p.expect_response('**/api/save') as saved:click('#noteEdit [data-act=addNote]')
        assert saved.value.ok
        wait('!changing&&!dirty&&!dlg.open')
        item=p.evaluate('C.notes')
        assert len(item)==1 and item[0]['quote']==NOTE['quote'] and item[0]['note'].endswith('】留一会儿空白。')
        assert p.input_value('#body')==AFTER
        click('#info [data-act=editNote]')
        assert p.input_value('#crit')=='留一会儿空白。'
        assert p.get_attribute('#noteEdit [data-tag="仅这次"]','aria-pressed')=='true'
        click('#noteEdit [data-act=removeNote]');close()
        assert p.evaluate('C.notes')==item
        click('#info [data-act=editNote]')
        click('#noteEdit [data-act=removeNote]')
        with p.expect_response('**/api/save') as saved:click('#noteEdit [data-act=removeNote]')
        assert saved.value.ok
        wait('!changing&&!dirty&&!dlg.open')
        assert not p.evaluate('C.notes') and p.locator('#noteCount').is_hidden()
        assert p.input_value('#body')==AFTER
        assert not attempts and not issues,(attempts,issues)
        print('PASS',lang,'phone' if phone else 'desktop','five tools, layout, typography, safe pairing, previews, requirements preserved across Skills and settings, history round trip, note edit, cancel and delete',flush=True)
    except Exception:
        snap('failure-'+lang)
        raise
    finally:
        ctx.close()

if __name__=='__main__':
    with isolated_studio(7) as (s,pc,lan),sync_playwright() as p:
        browser=p.chromium.launch(channel='msedge',args=['--no-proxy-server','--disable-webgl','--mute-audio'])
        try:
            with patch.dict(s.engine.HOST,host='codex',exe='',model='',actor='GPT',label='Codex'):
                for lang in ('zh','ja','en'):
                    for phone in (False,True):
                        with s.store.db(True) as c:
                            book=s.store.create(c,'夏天的回信')
                            s.store.add(c,book,'来信',BEFORE,[PREV])
                            s.store.save(c,book,1,0,'第二次见面',AFTER,[NOTE])
                        test(browser,s,lan if phone else pc,book,phone,lang)
        finally:browser.close()
