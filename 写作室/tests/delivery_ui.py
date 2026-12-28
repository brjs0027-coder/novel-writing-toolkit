"""End-to-end submission, comparison, Skill extraction, chapter selection. Disposable library and offline agent double."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import subprocess
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT.parent / 'work'
sys.path.insert(0, str(ROOT))

EARLIER = '他还没走到码头，客船就已经开走了。\n岸上还站着几个等船的人。\n\n他有些失望，低头看了看手里的两张船票。'
ORIGINAL = '他还没到渡口，船已经走了。\n岸上还有人。\n\n他把票攥在手里，感觉很失望。'
MOBILE = '还没到渡口，便听见码头的汽笛。\n他跑过去，只剩半截湿麻绳搭在石阶上。'
LOCAL = '电脑上的另一份手稿，不能丢。'
QUOTE = '半截湿麻绳'
NOTE = '这条绳子留着，别直接写他失望。'
RULE = '应以渡船汽笛作为声响线索。'
RESULT = MOBILE + '\n他用鞋尖将绳头拨进水里，站在原地，数完了河心里那只小拖轮冒出来的七股白烟。镇上的钟才敲了六下。'


def exercise(stack, folder):
    pw = stack.enter_context(sync_playwright())
    browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server', '--enable-unsafe-swiftshader'])
    stack.callback(browser.close)
    stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(folder), XINGJIAN_TOOLKIT=str(folder/'toolkit'),
                                  USERPROFILE=str(folder), HOME=str(folder)))
    stack.enter_context(patch.object(Path, 'home', return_value=folder))
    (folder/'host.json').write_text('{"host":"ollama","model":"offline-fixture"}', 'utf8')
    import model
    stack.enter_context(patch.object(model, 'locate', return_value=None))
    transport = stack.enter_context(patch.object(model, 'run', side_effect=AssertionError('Unexpected model call')))
    import deployment, engine, service, skill_catalog, start, store
    stack.enter_context(patch.object(deployment, 'STANDARD', False))
    stack.enter_context(patch.object(deployment, 'models', return_value=['offline-fixture']))
    stack.enter_context(patch.object(skill_catalog, 'ROOT', folder/'app'))
    assert model.HOME == skill_catalog.HOME == store.DB.parent == folder
    store.init()
    import outbox
    engine.HOST=dict(host='codex',model='',label='Codex',exe='offline-test-fixture',actor='GPT')
    skill = service.api('skillSave', dict(name='ferry-rules', language='zh', title='渡船的声音', text=RULE))['key']
    with store.db(True) as c:
        first = store.create(c, '河上的时钟')
        store.add(c, first, '离家', '他早晨五点就起床了。')
        store.add(c, first, '赶船', EARLIER)
        store.save(c, first, 2, 0, '赶船', ORIGINAL, [])
        other = store.create(c, '冬日来客')
        old_text='门铃响了两声。\n她拉开门，见是周川，愣了一下。\n“要不要坐下来喝杯茶？”\n她的心里还是很生气，低着头，等他先开口道歉。'
        new_text='门铃响了两声。\n她拉开门。台阶上，周川的半边肩膀全白了。\n“你还来干什么？”\n他没吭声，把一只冻得发红的手从大衣里抽出来。掌心里，躺着她上午摔成两截的那枚木簪。'
        store.add(c, other, '第一场雪', old_text,[dict(quote='要不要坐下来喝杯茶？',note='这俩人刚吵完架。')])
        store.add(c, first, '码头的灯', '他站在渡口，第一次等到天亮。')
        store.add(c, first, '风声', '她在公路边下了车。')
        store.add(c, first, '晚餐', '他烧了晚餐，盛了两碗。')
        store.save(c, first, 2, 1, '赶船', '他赶到码头时，船已经开走了。\n站在岸上的人还没散。\n\n他手里还攥着两张票。', [])

    def listen(ip):
        server = start.ThreadingHTTPServer((ip, 0), start.Handler)
        stack.callback(server.server_close)
        thread = threading.Thread(target=server.serve_forever, args=(.05,), daemon=True)
        thread.start()
        stack.callback(thread.join, 3)
        stack.callback(server.shutdown)
        return server

    start.main = listen('127.0.0.1')
    start.LAN = listen('127.0.0.2')
    start.PAIR = secrets.token_urlsafe(24)
    start.EXPIRES = time.time() + 300
    errors = []

    def page(mobile=False):
        p = browser.new_page(viewport={'width': 360 if mobile else 1440, 'height': 846},
                             has_touch=mobile, is_mobile=mobile, service_workers='block')
        p.set_default_timeout(8500)
        p.on('pageerror', lambda err: errors.append(str(err)))
        p.add_init_script(f"localStorage.xjBook='{first}';localStorage['read.{first}']='2';")
        p.goto('http://%s:%d/#%s' % (*(start.LAN if mobile else start.main).server_address,
                                    start.PAIR if mobile else ''))
        from shelf_actions import choose_book
        choose_book(p)
        p.wait_for_function('()=>!!C && !changing && !!acts.skills')
        assert p.evaluate('[H.local,bookId,C.n]') == [not mobile, first, 2]
        return p

    def fits(p):
        assert p.evaluate("""()=>['dialog','panel'].every(id=>$(id).scrollWidth<=$(id).clientWidth+1)""")

    desk, phone = page(), page(True)

    shots=os.environ.get('AUTHOR_SHOTS')
    def capture(p,stage):
        p.wait_for_timeout(260)
        if shots:p.screenshot(path=str(Path(shots)/(stage+'.png')))
    def bye(p):
        if not p.is_visible('#dialog') and p.is_visible('#comparison'):
            p.click('#authorTools [data-act=manuscript]')
            return
        p.click('#dialog [data-act=close]')
        p.wait_for_function('()=>!dlg.open')
    def ob(p=desk):
        if p==phone:
            p.tap('#bar [data-act=more]')
            p.tap('#roomTools [data-act=publish]')
        else:p.click('#library [data-act=publish]')
        p.wait_for_selector('#dispatchDesk')
    try:
        assert desk.inner_text('#stationCredit').replace('\n','')=='MAX的写作站𝕏 @BbZ33415817501'
        assert desk.get_attribute('#stationCredit','href')=='https://x.com/BbZ33415817501'
        capture(desk,'desk')
        desk.click('#authorTools [data-act=compare]')
        desk.wait_for_selector('.cm-pair')
        fits(desk)
        capture(desk,'compare')
        firstrow=desk.locator('.cm-pair').first
        firstrow.locator('[data-choice=left]').click()
        desk.wait_for_function("()=>!!document.querySelector('.cm-pair[data-picked=left]')")
        assert firstrow.locator('.cm-cell').count()==2
        firstrow.locator('[data-choice=right]').click()
        desk.wait_for_function("()=>!!document.querySelector('.cm-pair[data-picked=right]')")
        firstrow.locator('[data-writing]').first.click()
        desk.wait_for_selector('#vNote')
        desk.locator('.cm-editor label textarea').first.fill('雨停了。')
        desk.locator('.cm-editor label textarea').last.fill('别先写天气，改成动作。')
        desk.click('.cm-editor .primary')
        desk.wait_for_function("()=>C.notes.length===1&&!dirty&&!document.querySelector('.cm-editor')")
        assert desk.evaluate('C.body.startsWith("雨停了。")&&C.notes[0].quote==="雨停了。"')
        desk.click('#cmUndo')
        desk.wait_for_function('()=>C.notes.length===0&&!dirty&&!document.querySelector(".cm-editor")')
        bye(desk)
        print('PASS stable originals, edit, anchored comment, voice controls and undo')
        desk.click('#library [data-act=translateBook]')
        desk.click('#trScope [data-scope=custom]')
        desk.fill('.cp-spec','1-2, 4')
        desk.click('#trScope summary')
        fits(desk)
        capture(desk,'translate')
        desk.click('#translator [data-act=skills]')
        desk.click('#skSave')
        desk.wait_for_selector('#translator')
        assert desk.input_value('.cp-spec')=='1-2, 4'
        desk.fill('.cp-spec','0')
        assert desk.is_disabled('#beginTranslation')
        bye(desk)
        for lng,site in [('en','Royal Road'),('ja','小説家になろう'),('zh','起点中文网')]:
            desk.select_option('#languageSwitch select',lng)
            ob()
            desk.wait_for_selector('#obSiteButton')
            assert site in desk.inner_text('#obSiteButton')
            fits(desk)
            top={'zh':['qidian','fanqie','qimao','zongheng','ciweimao','xirang','youdu','jjwxc'],'ja':['narou','kakuyomu','alphapolis','estar','novelup','pixiv'],'en':['royalroad','webnovel','wattpad','scribble','inkitt','freereels']}[lng]
            assert desk.locator('#obFast button').evaluate_all("buttons=>buttons.map(x=>x.dataset.quickSite)")==top
            capture(desk,'publish-'+lng)
            if lng=='zh':
                desk.click('[data-quick-site=youdu]')
                assert '息壤' in desk.inner_text('#obVerifyBrand')
                desk.click('[data-quick-site=xirang]')
                assert not desk.locator('#obVerifyBrand').count()
                assert '息壤中文网' in desk.inner_text('#obSiteButton')
            desk.click('[data-quick-site='+top[2]+']')
            assert desk.locator('#obFast [aria-pressed=true]').get_attribute('data-quick-site')==top[2]
            desk.click('[data-quick-site='+top[0]+']')
            desk.click('#obSiteButton')
            desk.wait_for_selector('#obNames button')
            assert desk.locator('#obNames button').count()>=46
            assert desk.locator('#obNames button').first.get_attribute('data-site')==top[0]
            capture(desk,'sites-'+lng)
            if lng!='zh':bye(desk)
        desk.fill('#obSearch','番茄')
        desk.click('[data-site=fanqie]')
        desk.click('#obRange [data-scope=custom]')
        desk.fill('#obRange .cp-spec','1, 3-4')
        desk.click('#obMethod [data-select=submit]')
        desk.click('#obAdd')
        desk.wait_for_selector('#obRail [data-index="1"]')
        assert desk.input_value('#obBook')==str(other)
        desk.click('#obSiteButton')
        desk.click('[data-site=qidian]')
        desk.click('#obMethod [data-select=pitch]')
        desk.fill('[data-field=editor]','测试编辑')
        capture(desk,'multi')
        desk.click('#obLater')
        desk.wait_for_selector('.ob-history')
        assert desk.locator('.ob-history').count()==2
        assert not outbox.once()
        desk.locator('.ob-history').last.click()
        desk.click('#obResume')
        desk.wait_for_selector('#obPause')
        calls=[]
        def post(client,prompt):
            d=json.loads(prompt.splitlines()[-1]);calls.append(d)
            r=dict(receiptId=d['receiptId'],batchKey=d['batchKey'])
            if len(calls)==1:r.update(stop='login',receipts=[],message='登录后可继续。')
            else:r.update(receipts=[dict(n=x['n'],status='review',evidence='测试回执') for x in d['chapters']])
            return json.dumps(r),{}
        with patch.object(model,'submit_to_author_host',side_effect=post):
            assert outbox.once()
            desk.wait_for_selector('.ob-state[data-state=login]')
            capture(desk,'signin')
            desk.click('#obResume')
            desk.wait_for_selector('#obPause')
            assert outbox.once()
            desk.wait_for_selector('.ob-state[data-state=done]')
            assert [x['n'] for x in calls[1]['chapters']]==[1,3,4]
            assert '私人标记' not in str(calls)
        bye(desk)
        print('PASS author dashboard handoff, only selected chapters, CN/JP/EN regional priority, draft queue')
        phone.goto('http://%s:%d/#%s'%(*start.LAN.server_address,start.PAIR))
        from shelf_actions import choose_book
        if phone.is_visible('#reading'):phone.reload()
        choose_book(phone)
        phone.wait_for_function('()=>!!C && !changing')
        ob(phone)
        phone.tap('#dispatchDesk [data-select=new]')
        phone.tap('#obSiteButton')
        phone.tap('#obRegions [data-select=ja]')
        phone.tap('[data-site=kakuyomu]')
        phone.tap('#obRange [data-scope=first]')
        phone.fill('#obRange .cp-spec','2')
        fits(phone)
        capture(phone,'phone-order')
        phone.tap('#obSend')
        phone.wait_for_selector('.ob-state[data-state=ready]')
        assert not phone.locator('#obResume').count()
        bye(phone)
        ob()
        desk.locator('.ob-history').first.click()
        assert 'カクヨム' in desk.inner_text('.ob-record')
        assert desk.locator('#obResume').is_visible()
        assert not desk.locator('#obManual,#obText,#obReceipt,#obRecord').count()
        desk.click('#obResume')
        desk.wait_for_selector('#obPause')
        def save_draft(client,prompt):
            d=json.loads(prompt.splitlines()[-1])
            assert d['destination']['site']['id']=='kakuyomu'
            assert [x['n'] for x in d['chapters']]==[1,2]
            return json.dumps(dict(receiptId=d['receiptId'],batchKey=d['batchKey'],
                      receipts=[dict(n=x['n'],status='draft',evidence='草稿测试记录') for x in d['chapters']])),{}
        with patch.object(model,'submit_to_author_host',side_effect=save_draft):
            assert outbox.once()
            desk.wait_for_selector('.ob-state[data-state=done]')
        bye(desk)
        print('PASS paired phone task queue and protected desktop submission handoff')
        def host_cli(command,report=None,good=True):
            cmd=[sys.executable,'-B','start.py','--port',str(start.main.server_address[1]),'--writer-host','codex',*command]
            r=subprocess.run(cmd,input=json.dumps(report).encode() if report else b'',cwd=ROOT,
                             capture_output=True,timeout=10,creationflags=0x08000000 if os.name=='nt' else 0)
            assert (r.returncode==0)==good,(command,r.stderr)
            if good:return json.loads(r.stdout)
        assert not host_cli(['--writer-inbox'])
        assert phone.evaluate("api('writerBridge',{action:'list',host:'codex'}).catch(e=>e.status)") == 403
        d=store.db()
        with d as c:newest=store.book(c,first)
        owner=engine.HOST['exe']
        try:
            engine.HOST['exe']=None
            request=service.api('outboxCreate',dict(host=engine.binding(),language='zh',kind='publish',send=True,
                requests=[dict(b=first,rev=newest['rev'],chapters='2',dest='royalroad',action='draft')]),True)[0]
            assert request['state']=='inbox'
            ident=str(request['id'])
            assert host_cli(['--writer-inbox'])[0]['id']==request['id']
            host_cli(['--writer-take',ident,'--writer-browser','chrome'],good=False)
            packet=host_cli(['--writer-take',ident,'--writer-browser','external','--writer-browser','internal'])
            assert packet['browserPlan']['selected']=='internal'
            assert json.loads(packet['prompt'].splitlines()[-1])['browserPlan']==packet['browserPlan']
            host_cli(['--writer-take',ident],good=False)
            data=json.loads(packet['prompt'].splitlines()[-1])
            assert data['chapters'][0]['n']==2
            receipt=dict(receiptId=data['receiptId'],batchKey=data['batchKey'],browserUsed='internal',receipts=[dict(n=2,status='draft',evidence='草稿测试记录')])
            assert host_cli(['--writer-report',ident],receipt)['state']=='done'
            assert not host_cli(['--writer-inbox'])
            host_cli(['--writer-report',ident],receipt,False)
        finally:engine.HOST['exe']=owner
        print('PASS agent CLI via authenticated loopback, phone cannot claim, single claim and unique receipt')
        desk.click('#pickSkills')
        desk.click('#skExtract')
        desk.click('#obFocus [data-select="1"]')
        desk.click('#obRange [data-scope=here]')
        fits(desk)
        capture(desk,'reference')
        desk.click('#obSend')
        desk.wait_for_selector('#obPause')
        transport.side_effect=None
        transport.return_value=(json.dumps(dict(title='从选择写出后果',description='让行动推动情节',text='先给人物一次有代价的选择。',observations='依据第二章的渡船。')), {})
        assert outbox.once()
        assert '怎样引出下一件事' in transport.call_args_list[-1].args[1]
        desk.click('#obEditResult')
        assert desk.input_value('#skTitle')=='从选择写出后果'
        desk.fill('#skName','choices-and-consequences')
        desk.fill('#skText','让人物掂量代价，做一个回不了头的选择。')
        desk.click('#skWriteUse')
        desk.wait_for_function("()=>activeSkills().some(k=>k.includes('choices-and-consequences'))")
        desk.wait_for_selector('#skExtract')
        capture(desk,'skill')
        def pick(spec,prompt):
            data=json.loads(prompt.splitlines()[-1])
            assert '两张票' in data['sample']
            assert '私人标记' not in str(data)
            choices=data['options']
            assert any(x['selected'] and x['title']=='从选择写出后果' for x in choices)
            key=next(x['id'] for x in choices if not x['selected'] and x['title']=='渡船的声音')
            return json.dumps(dict(ids=[key],reason='用汽笛和散去的人群写出错过船的失落。')),{}
        transport.side_effect=pick
        desk.click('#skMatch')
        desk.wait_for_function("()=>document.querySelectorAll('#skSelected button').length===2")
        assert '汽笛' in desk.inner_text('#skRecommendation')
        assert desk.evaluate('activeSkills().length')==1
        capture(desk,'skill-match')
        desk.click('#skSave')
        desk.wait_for_function('()=>!dlg.open&&activeSkills().length===2')
        desk.click('#pickSkills')
        desk.click('#skNew')
        transport.side_effect=[(json.dumps(dict(title='用动作写争执',description='让争执藏在说话间的动作里。',text='当人物还在生气时，先停一下。用手上的动作代替解释。')), {})]
        desk.fill('#skIdea','用动作和潜台词写出火气。')
        desk.click('#skCompose')
        desk.wait_for_function("()=>$('skText').value.includes('还在生气')")
        assert desk.input_value('#skTitle')=='用动作写争执'
        assert old_text not in transport.call_args_list[-1].args[1]
        fits(desk)
        capture(desk,'skill-create')
        desk.click('#skWriteUse')
        desk.wait_for_function("()=>activeSkills().length===3")
        desk.wait_for_selector('#skExtract')
        bye(desk)
        print('PASS AI Skill pairing keeps existing choice, draft from one sentence, save and enable without typing an ID')
        print('PASS selected chapter -> specific craft analysis -> editable Skill -> apply to book')
        desk.evaluate("b=>goBook(b,1)",other)
        desk.click('#authorTools [data-act=compare]')
        desk.wait_for_selector('#cmGenerate')
        assert not desk.locator('#cmInput,#cmImport,#cmPaste').count()
        capture(desk,'one-version')
        transport.side_effect=[(json.dumps(dict(score=95,issues=[],voices={})),{}),
             (json.dumps(dict(title='第一场雪',body=new_text,summary='周川带着木簪回来了。',facts=[],score=91)),{})]
        desk.click('#cmGenerate')
        desk.wait_for_selector('#record')
        desk.wait_for_function('()=>!!window.followRevision')
        assert engine.once() and engine.once()
        desk.wait_for_selector('#cmProposal')
        assert desk.evaluate('C.body')==old_text
        assert desk.locator('.cm-change').count()==3
        fits(desk)
        capture(desk,'compare-ai')
        desk.locator('.cm-change [data-choice=left]').first.click()
        desk.wait_for_function("()=>document.querySelector('.cm-pair[data-picked=left]') && !$('comparison').inert")
        assert desk.evaluate('C.body')==old_text
        assert desk.locator('#cmAdvise,#cmUseTips,.cm-reason').count()==0
        calls=transport.call_count
        for idx in [1,2]:
            desk.locator('.cm-change [data-choice=right]').nth(idx).click()
            desk.wait_for_function("(idx)=>document.querySelectorAll('.cm-pair[data-picked=right]').length===idx && !$('comparison').inert",arg=idx)
        assert transport.call_count==calls
        desk.locator('.cm-pair[data-picked=right]').first.evaluate("(n)=>n.scrollIntoView({block:'center'})")
        capture(desk,'compare-author')
        expected=new_text.replace(new_text.splitlines()[1],old_text.splitlines()[1])
        assert desk.evaluate("$('cmSelected').querySelector('.prose').textContent")==expected
        assert not desk.is_disabled('#cmSaveSelection')
        phone.evaluate("b=>goBook(b,1)",other)
        phone.tap('#authorTools [data-act=compare]')
        phone.wait_for_selector('#cmProposal')
        fits(phone)
        assert phone.evaluate("$('cmSelected').querySelector('.prose').textContent")==expected
        assert phone.locator('.cm-pair[data-picked=right]').count()==2
        assert not phone.locator('#cmAdvise,#cmUseTips,.cm-reason').count()
        phone.locator('.cm-pair[data-picked=right]').first.evaluate("(n)=>n.scrollIntoView({block:'center'})")
        capture(phone,'compare-phone')
        bye(phone)
        bye(desk)
        desk.click('#authorTools [data-act=compare]')
        desk.wait_for_selector('#cmProposal')
        assert desk.evaluate("$('cmSelected').querySelector('.prose').textContent")==expected
        desk.click('#cmSaveSelection')
        desk.wait_for_function("()=>!dlg.open&&!changing&&!document.getElementById(\u0027comparison\u0027)")
        assert desk.evaluate('C.body')==expected
        desk.click('#authorTools [data-act=compare]')
        desk.wait_for_selector('#cmRows .cm-change')
        assert desk.locator('.cm-change .cm-cell .cm-text').first.text_content()==old_text.splitlines()[2]
        bye(desk)
        print('PASS one-click write -> automatic comparison -> author choices, zero AI requests during selection -> persistent preview -> commit -> find original')
        q='这两个人刚吵过架，见面之后要不要再说一句？'
        a='不用补对白。让她认出木簪，手从门把上松开就够了。'
        transport.side_effect=[(json.dumps(dict(action='talk',skills=[])),{}),(json.dumps(dict(answer=a)),{})]
        if not desk.is_visible('#studioEntry'):desk.click('#deskActions [data-act=assistantPane]')
        desk.click('#studioEntry')
        desk.fill('#vQuestion',q)
        desk.click('#vSend')
        desk.wait_for_selector('.talkRevise')
        fits(desk)
        capture(desk,'talk')
        desk.click('.talkRevise')
        desk.wait_for_selector('#record')
        desk.wait_for_function('()=>!!window.followRevision')
        j=desk.evaluate('openedTask.job')
        assert j['kind']=='edit' and q in j['ask'] and a in j['ask'] and '私人标记' not in j['ask']
        assert desk.evaluate('C.body')==expected
        print('PASS discussion -> chapter revision without copy or changing the original')
        assert not errors,errors
    except Exception:
        print('errors',errors)
        for k,p in enumerate([desk,phone]):
            print(p.locator('body').inner_text()[-360:])
            capture(p,'error'+str(k))
        raise

if __name__=='__main__':
    with ExitStack() as stack:
        exercise(stack, Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='delivery-ui-'))).resolve())
