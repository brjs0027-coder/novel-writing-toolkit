"""Desktop + paired, touch-sized browser. Tests use a local fixture and never post."""
from contextlib import ExitStack
import json
import os
from pathlib import Path
import tempfile
from public_skills_ui import live_fixture, sync_playwright


def run(stack, folder, pw):
    page, transport, errors, store, b = live_fixture(stack, folder, pw)
    import engine, service
    with store.db(True) as c:
        store.add(c, b, '问路', '她问售票员，下一班船几点开？')
        store.add(c, b, '离岸', '桨叶碰到了船舷。')
        store.add(c, b, '靠岸', '他在岸上等着。')
        empty=store.create(c,'新书')
    def prepare(p):
        if not p.is_visible('#studioEntry'):
            p.evaluate('acts.assistantPane()')
        p.wait_for_selector('#studioEntry')
    def submit(p, q, *results):
        prepare(p)
        transport.side_effect=[(json.dumps(r),{}) for r in results]
        p.fill('#ask', q)
        p.click('#studioEntry')
    def check(p, target, name):
        try:
            p.wait_for_selector(target,timeout=13000)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth+1")
            assert not errors, errors
            dest=os.getenv('INTENT_SHOTS')
            if dest:
                Path(dest).mkdir(exist_ok=True,parents=True)
                p.screenshot(path=Path(dest)/(name+'.png'))
        except Exception:
            print('waiting for',target,errors,p.inner_text('#panel')[-550:],flush=True)
            raise
    def bye(p):
        p.evaluate('closePane()')
        p.wait_for_selector('#dialog',state='hidden')

    p=page(1390,'zh',False)
    submit(p,'这段对白自然吗？',dict(action='talk',skills=[3]),dict(answer='把解释留给后面的动作。'))
    check(p,'.talkExchange .intentSkills','discussion')
    assert '通用文风与结构' in p.inner_text('.talkExchange .intentSkills')
    assert not p.input_value('#ask')
    bye(p)
    submit(p,'把第2到3章投到番茄',dict(action='publish',site='fanqie',chapters='2-3'))
    check(p,'#obRange .cp-spec','handoff')
    assert p.input_value('#obRange .cp-spec')=='2-3'
    assert '番茄' in p.inner_text('#obSiteButton')
    assert not service.api('outboxList',dict(kind='publish'))
    bye(p)
    submit(p,'参考第二章提炼对话技巧',dict(action='extract',chapters='2'))
    check(p,'#obQuestion','extract')
    assert '提炼对话技巧' in p.input_value('#obQuestion')
    assert p.input_value('#obRange .cp-spec')=='2'
    bye(p)
    print('PASS desktop one send, temporary Skill label, site/range and extraction preview only')
    submit(p,'按批注改这一章',dict(action='edit',skills=[12]))
    check(p,'#record','edit')
    assert p.evaluate('openedTask.job.kind')=='edit'
    assert '分步审改策略' in p.inner_text('.intentSkills')
    assert p.evaluate('openedTask.job.id===window.followRevision')
    with store.db(True) as c:
        assert store.chapter(c,b,1)['body']=='天刚亮，第一条船靠了岸。'
        c.execute('delete from jobs')
    bye(p)
    p.evaluate('id=>openBook(id)',empty)
    submit(p,'写第一章',dict(action='write',skills=[3]))
    check(p,'#record','empty')
    assert p.evaluate('openedTask.job.kind')=='write'
    p.context.close()
    with store.db(True) as c:c.execute('delete from jobs')
    print('PASS revision to comparison path, empty book to draft')
    p=page(390,'ja',True)
    submit(p,'最初の三話を翻訳して',dict(action='translate',chapters='1-3'))
    check(p,'.talkExchange','question')
    assert '何語' in p.inner_text('.talkExchange')
    assert not p.locator('.talkRevise').count()
    transport.side_effect=[(json.dumps(dict(action='translate',chapters='1-3',target='en',skills=[7])),{})]
    p.fill('#vQuestion','英語に')
    p.click('#vSend')
    check(p,'#record','phone')
    assert p.evaluate("openedTask.job.kind==='translate'&&openedTask.job.goal===3")
    assert p.evaluate('openedTask.job.ask.includes("最初の三話")&&openedTask.job.ask.includes("英語に")')
    assert len(p.evaluate('openedTask.job.autoSkills'))==1
    assert '英語小説' in p.inner_text('.intentSkills')
    assert '選択した話を翻訳' in p.inner_text('#title')
    assert not errors,errors
    p.context.close()
    with store.db(True) as c:c.execute('delete from jobs')
    print('PASS Japanese paired touch UI, clarification, 3-chapter translation with temporary Skill')
    p=page(360,'en',True)
    prepare(p)
    assert 'Ask AI' in p.inner_text('#studioEntry')
    p.click('#studioEntry')
    check(p,'#vQuestion','english')
    assert 'What would you like' in p.get_attribute('#vQuestion','placeholder')
    assert not errors
    print('PASS English narrow layout')


if __name__=='__main__':
    with ExitStack() as stack:
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        run(stack,folder,stack.enter_context(sync_playwright()))
