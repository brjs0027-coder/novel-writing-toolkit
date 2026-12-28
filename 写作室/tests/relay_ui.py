"""Mobile editing -> desktop handoff -> reviewed edit, over actual HTTP and Edge.

Run standalone with python -B tests/relay_ui.py. Two isolated browser profiles,
a disposable library and two loopback listeners. No AI process or online model.
"""
from contextlib import ExitStack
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
WORK = ROOT.parent / 'work'
sys.path.insert(0, str(ROOT))

EARLIER = '早期底稿已经舍弃。'
ORIGINAL = '还没到渡口，船已经走了。'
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
    skill = service.api('skillSave', dict(name='ferry-rules', language='zh', title='渡船的声音', text=RULE))['key']
    with store.db(True) as c:
        first = store.create(c, '河上的时钟')
        store.add(c, first, '离家', '他早晨五点就起床了。')
        store.add(c, first, '赶船', EARLIER)
        store.save(c, first, 2, 0, '赶船', ORIGINAL, [])
        other = store.create(c, '另一册书')
        store.add(c, other, '第一场雪', '这一章无需修订。')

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
    # Delay one real save so both devices deterministically edit the same revision.
    pending = []
    desk.route('**/api/save', lambda route: pending.append(route), times=1)
    desk.fill('#body', LOCAL)
    with desk.expect_request('**/api/save'):
        desk.press('#body', 'Control+s')
    assert pending, 'Expected an unsaved desktop draft'
    with phone.expect_response('**/api/save') as saved:
        phone.fill('#body', MOBILE)
    assert saved.value.ok and saved.value.json()['body'] == MOBILE
    with desk.expect_response('**/api/save') as conflict:
        pending[0].continue_()
    assert conflict.value.status == 409
    desk.locator('#remoteBody').wait_for()
    assert desk.input_value('#remoteBody') == MOBILE and desk.input_value('#localBody') == LOCAL
    desk.click('[data-act=duplicate]')
    desk.wait_for_function('()=>C.n===3 && !changing && !dirty && !blocked')
    assert desk.input_value('#body') == LOCAL
    with store.db() as c:
        assert store.chapter(c, first, 2)['body'] == MOBILE and store.chapter(c, first, 3)['body'] == LOCAL
    print('PASS simultaneous desktop draft protected, phone changes retained, local draft saved separately')

    desk.click('#book')
    desk.click(f'[data-act=book][data-v="{other}"]')
    desk.wait_for_function('id=>!changing && bookId===id', arg=other)
    phone.reload()
    from shelf_actions import choose_book
    choose_book(phone)
    phone.wait_for_function('()=>!!C && C.n===2 && !changing')
    phone.locator('#body').evaluate('(el,q)=>el.setSelectionRange(el.value.indexOf(q),el.value.indexOf(q)+q.length)', QUOTE)
    phone.tap('#authorTools [data-act=annotate]')
    phone.fill('#crit', NOTE)
    with phone.expect_response('**/api/save') as saved:
        phone.tap('[data-act=addNote]')
    assert saved.value.ok and saved.value.json()['notes'] == [dict(quote=QUOTE, note=NOTE)]
    phone.wait_for_function('()=>!saving && !dirty && !blocked')
    phone.tap('#pickSkills')
    phone.wait_for_function('()=>!!$("skillPicker")?.state?.catalog && !$("skillPicker").inert')
    phone.tap('.skItem:has-text("渡船的声音") input')
    phone.tap('#skSave')
    phone.locator('#dialog').wait_for(state='hidden')
    assert phone.evaluate('B.cfg.skills') == [skill]
    print('PASS paired mobile text, quote annotation and Skill selection saved to server')

    def pending_item():
        tickets = desk.evaluate("api('relayList')")
        assert len(tickets) == 1, tickets
        t = tickets[0]
        assert (t['b'], t['n'], t['chapter'], t['notes']) == (first, 2, '赶船', 1)
        assert t['currentRev'] == t['chapterRev'] and not t['stale']
        assert desk.evaluate("([id,b])=>api('past',{id,b,n:2}).then(v=>v.body)", [t['baseline'],first]) == ORIGINAL
        return t

    def no_jobs():
        with store.db() as c:
            assert not c.execute('select 1 from jobs').fetchone()
        transport.assert_not_called()

    def open_relay(p):
        if not p.locator('[data-act=relay]:visible').count() and p == phone:
            p.tap('#mobile [data-act=paper]')
        control = p.locator('#relayButton')
        control.tap() if p == phone else control.click()
        p.locator('#dialog').wait_for()
        p.locator('#panel').get_by_text('赶船', exact=False).first.wait_for()
        fits(p)

    def to_edit():
        open_relay(desk)
        desk.click('[data-act=relayOpen]')
        desk.locator('[data-act=relayEdit]').wait_for()
        fits(desk)
        preview = desk.locator('#relayPreview')
        assert preview.locator('.relayProse').text_content().startswith(MOBILE)
        assert NOTE in preview.inner_text() and skill in preview.inner_text()
        assert 'offline-fixture' in preview.inner_text()
        desk.click('[data-act=relayEdit]')
        desk.locator('#hfView').wait_for()
        assert desk.evaluate('[bookId,C.n,activeSkills()]') == [first, 2, [skill]]
        desk.click('[data-act=hfTab][data-v=notes]')
        assert NOTE in desk.inner_text('#hfView')
        desk.click('[data-act=hfTab][data-v=request]')
        desk.locator('#hfInstruction').wait_for()
        assert ORIGINAL in desk.input_value('#hfInstruction') and QUOTE in desk.input_value('#hfInstruction')
        assert EARLIER not in desk.input_value('#hfInstruction')
        assert desk.locator('#hfSubmit').is_enabled()
        no_jobs()

    before = pending_item()
    open_relay(phone)
    assert not phone.locator('[data-act=relayEdit]:visible').count()
    assert not before['marked']
    phone.tap('[data-act=relayMark]')
    phone.locator('#relayRows .marked').wait_for()
    assert pending_item()['marked']
    phone.tap('#dialog [data-act=close]')
    no_jobs()

    # A locally configured name can outlive the installed model. Do not offer
    # inference or silently switch to another model that happens to be present.
    with patch.object(deployment, 'models', return_value=['different-model']):
        open_relay(desk)
        desk.click('[data-act=relayOpen]')
        desk.locator('#relayPreview .relayBottom [data-act=deployment]').wait_for()
        assert desk.evaluate('[bookId, C.n]') == [first, 2]
        assert not desk.locator('#relayPreview :is([data-act=relayEdit],[data-act=relayReview])').count()
        assert pending_item()['marked']
        no_jobs()
        desk.click('#dialog [data-act=close]')
    print('PASS missing installed model blocks inference and retains the pending chapter')

    # A change after a desktop preview must block submission of the earlier revision.
    to_edit()
    latest = MOBILE + '\n远处，最后一盏航灯熄灭了。'
    phone.tap('#mobile [data-act=paper]')
    with phone.expect_response('**/api/save') as saved:
        phone.fill('#body', latest)
    assert saved.value.ok
    after = pending_item()
    assert not after['marked']
    assert before['id'] == after['id'] and after['chapterRev'] > before['chapterRev']
    # The combined panel checks for a newer revision before even sending a
    # request. The API must also reject a late request racing with a phone save.
    with desk.expect_response('**/api/pulse'):
        desk.click('#hfSubmit')
    desk.wait_for_function("()=>document.querySelector('#panel .notice')?.textContent.includes('书稿已变化')")
    no_jobs()
    with desk.expect_response('**/api/submit') as rejected:
        desk.evaluate("""x=>api('submit',{relayId:x.id,chapterRev:x.chapterRev,kind:'edit',num:1,
          ask:'stale test',cap:2,delay:0,host:JSON.stringify([H.host.host,H.host.model])}).catch(()=>null)""", before)
    assert rejected.value.status == 409
    assert pending_item()['id'] == after['id']
    no_jobs()
    desk.click('#dialog [data-act=close]')
    print('PASS cross-book relay, coalesced saves, retained baseline, stale desktop submission blocked')

    open_relay(desk)
    desk.click('[data-act=relayOpen]')
    desk.click('[data-act=relayEdit]')
    desk.locator('#hfSubmit').wait_for()
    assert not desk.locator('#relayPreview').count()
    desk.click('[data-act=hfTab][data-v=request]')
    assert latest.splitlines()[-1] in desk.input_value('#hfInstruction')
    assert '原稿、修改稿和批注' in desk.inner_text('#hfStyleHelp')
    desk.click('#sendChanges')
    assert '原稿、修改稿和批注' not in desk.inner_text('#hfStyleHelp')
    desk.click('#sendChanges')
    assert '原稿、修改稿和批注' in desk.inner_text('#hfStyleHelp')
    def capture(stage):
        if os.environ.get('STYLE_SHOTS'):
            target=Path(os.environ['STYLE_SHOTS']);target.mkdir(exist_ok=True,parents=True)
            desk.wait_for_timeout(250)
            desk.screenshot(path=target/(stage+'.png'))
    assert desk.is_checked('#hfAuto')
    capture('submit')
    desk.uncheck('#hfAuto')
    assert '这次只给建议' in desk.inner_text('#hfStyleHelp')

    desk.click('#dialog [data-act=close]')
    open_relay(desk)
    assert desk.is_checked('.relayLearn input')
    desk.uncheck('.relayLearn input')
    with desk.expect_response('**/api/submit') as sent:
        desk.click('[data-act=relayQuick]')

    assert sent.value.ok
    job_id = sent.value.json()
    payload = sent.value.request.post_data_json
    assert (payload['relayId'], payload['chapterRev']) == (after['id'], after['chapterRev'])
    assert payload['expectedSkills'] == [skill] and payload['improveSkill'] is False
    desk.locator('#record').wait_for()
    assert not desk.evaluate("api('relayList')")
    with store.db() as c:
        job = engine.job(c, job_id)
        assert (job['kind'], job['state'], job['b'], job['n']) == ('edit', 'queued', first, 2)
        assert store.chapter(c, first, 2)['body'] == latest

    # Replaying a consumed ticket (e.g. after a lost HTTP response) is never a second task.
    assert desk.evaluate("payload=>api('submit',payload).then(()=>0,e=>e.status)", payload) == 409
    transport.assert_not_called()
    hint='人物失望时，尽量让动作或物件传达情绪。'
    reason='第二章的批注希望保留湿绳子，也希望省去对失望的解释。'
    transport.side_effect = [
        (json.dumps(dict(voices={}, issues=[], score=90,styleHint=dict(rule=hint,why=reason))), {}),
        (json.dumps(dict(title='赶船', body=RESULT, summary='错过渡船', facts=[], score=92)), {})
    ]
    assert engine.once() and engine.once() and not engine.once()
    assert transport.call_count == 2
    assert '文笔风格和写作手法' in transport.call_args_list[0].args[1]
    for call in transport.call_args_list:
        host, prompt = call.args
        assert (host['host'], host['model']) == ('ollama', 'offline-fixture')
        ctx = json.loads(prompt.split('\n【本次资料】\n', 1)[1])
        assert ctx['目标正文'] == latest and ctx['目标标题'] == '赶船'
        assert ctx['作者批注'] == [dict(quote=QUOTE, note=NOTE)]
        assert list(ctx['本书选定技能']) == [skill] and RULE in ctx['本书选定技能'][skill]
        assert ORIGINAL in prompt and LOCAL not in prompt
    with store.db() as c:
        assert c.execute('select count(*) from jobs').fetchone()[0] == 1
        assert engine.job(c, job_id)['state'] == 'waiting'
        assert store.chapter(c, first, 2)['body'] == latest

    desk.wait_for_selector('#cmProposal')
    assert desk.locator('#cmProposal').is_visible()
    desk.click('#comparison [data-act=task]')
    desk.locator('[data-act=control][data-v=approve]').wait_for()
    desk.locator('.styleFinding').wait_for()
    assert hint in desk.inner_text('.styleFinding') and reason in desk.inner_text('.styleFinding')
    assert 'styleHint' not in desk.inner_text('#record')
    assert not desk.locator('.taskRequest').get_attribute('open')
    assert not any(h['active'] for h in desk.evaluate("api('habits').then(r=>r.items)") if h['proposed'])
    fits(desk)
    capture('review')
    desk.click('[data-act=control][data-v=approve]')
    desk.wait_for_function('s=>C.body===s && !changing', arg=RESULT)
    with store.db() as c:
        accepted = store.chapter(c, first, 2)
        assert accepted['body'] == RESULT and accepted['notes'] == [dict(quote=QUOTE, note=NOTE)]
        assert store.chapter(c, first, 3)['body'] == LOCAL
        assert store.chapter(c, other, 1)['body'] == '这一章无需修订。'
        assert engine.job(c, job_id)['state'] == 'done'
    phone.wait_for_function('s=>C.body===s && !changing', arg=RESULT)
    assert not phone.evaluate("api('relayList')")
    desk.evaluate("id=>acts.task(id)",job_id)
    desk.locator('.styleFinding [data-act=inspectWriting]').click()
    desk.locator('.fromReview details[open]').wait_for()
    assert hint in desk.inner_text('.fromReview') and reason in desk.inner_text('.fromReview')
    capture('evidence')
    with desk.expect_response('**/api/habitChange') as change:desk.click('.fromReview [data-hab=pin]')
    assert change.value.ok and any(item['text']==hint and item['active'] for item in change.value.json()['profile']['items'])
    desk.locator('#habitView [data-hab=save]').click()
    desk.locator('#skText').wait_for()
    assert hint in desk.input_value('#skText') and QUOTE not in desk.input_value('#skText') and RULE not in desk.input_value('#skText')
    desk.fill('#skName','my-style')
    capture('new-skill')
    with desk.expect_response('**/api/skillSave') as new:desk.click('#skWrite')
    assert new.value.ok and hint in new.value.request.post_data_json['text']
    desk.locator('#skText').wait_for(state='hidden')
    desk.click('#dialog [data-act=close]')
    desk.evaluate("()=>acts.habits()")
    desk.click('#habitView [data-hab=merge]')
    desk.locator('#hbTarget [data-hab=addTo]',has_text='渡船的声音').first.click()
    desk.locator('#skText').wait_for()
    newtext=desk.input_value('#skText')
    assert hint in newtext and RULE in newtext and newtext.count(hint)==1 and reason not in newtext
    capture('merge-skill')
    with desk.expect_response('**/api/skillSave') as merged:desk.click('#skWrite')
    assert merged.value.ok and merged.value.json()['key']==skill
    desk.locator('#skText').wait_for(state='hidden')
    desk.click('#dialog [data-act=close]')
    desk.evaluate("()=>acts.habits()")
    desk.click('#habitView [data-hab=merge]')
    desk.locator('#hbTarget [data-hab=addTo]',has_text='渡船的声音').first.click()
    desk.locator('#skText').wait_for()
    assert desk.input_value('#skText').count(hint)==1
    assert transport.call_count==2
    print('PASS review hint linked to exact evidence, confirm, save as Skill, append to selected Skill, no duplicate, no additional inference')
    assert not errors, errors
    print('PASS exactly one desktop submission, actual edit contexts, manual acceptance and paired refresh')

if __name__ == '__main__':
    with ExitStack() as stack:
        work = WORK if WORK.is_dir() else ROOT
        exercise(stack, Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='relay-ui-', dir=work))).resolve())

