"""Handoff against a disposable library and the real HTTP handlers, with no worker or host."""
import os
from pathlib import Path
import sys
import tempfile
import threading

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT.parent/'work'
FIRST='灯并没有亮。\n这一段要整段删除。\n有人在敲门。'
AFTER='灯灭了。\n有人在敲门。\n“谁？”'
NOTES=[dict(quote='灯并没有亮',note='【多余定语/废话】【好句习惯保留】直接写看到的东西。'),
       dict(quote='',note='注意保留原声。\n```\n<img src=x onerror="window.injected=true">')]
DRAFT='仅存于聊天框的另一个想法'


def run(folder):
    os.environ['XINGJIAN_DATA']=folder
    sys.path.insert(0,str(ROOT))
    import start,store,engine,editor,model
    assert store.DB.parent==Path(folder).resolve()
    def forbid(*args,**kw):
        raise AssertionError('No model allowed in handoff tests')
    model.run=forbid
    engine.HOST=model.agent('ollama','gemini:handoff-test')
    store.init()
    with store.db(True) as c:
        b=store.create(c,'潮声')
        store.add(c,b,'归港',FIRST,NOTES)
        store.add(c,b,'秋汛','他飞快地快速游泳。')
        store.save(c,b,2,0,'秋汛','他游了过去。',[dict(quote='飞快地',note='【多余定语/废话】不要重复。')])
        store.add(c,b,'未动的章节','不必交接的正文')
        store.add(c,b,'只作了批注','只读一眼。',[dict(quote='一眼',note='【好句习惯保留】有节奏。')])
    start.main=start.ThreadingHTTPServer(('127.0.0.1',0),start.Handler)
    threading.Thread(target=start.main.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
            context=browser.new_context(viewport={'width':1340,'height':900},service_workers='block')
            context.add_init_script("""Object.defineProperty(navigator,'clipboard',{configurable:true,
              value:{writeText:async text=>{window.testClipboard=text}}})""")
            p=context.new_page()
            p.set_default_timeout(8000)
            errors=[]
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.goto('http://127.0.0.1:%s/'%start.main.server_port)
            from shelf_actions import choose_book
            choose_book(p)
            p.wait_for_function("()=>!!C && !!window.reviewBaseline && !!window.paraChanges")
            def wait(s):p.wait_for_function('()=>('+s+')')
            def hit(k,v=None):
                suffix='' if v is None else '[data-v="'+v+'"]'
                p.locator('[data-act="'+k+'"]'+suffix+':visible').first.click()
            def handoff():
                hit('handoff')
                p.locator('#hfView').wait_for()
            def check_layout():
                assert p.evaluate("""()=>['dialog','panel','handoff','hfView'].every(k=>{
                  const e=$(k),r=e.getBoundingClientRect();return r.left>=-1&&r.right<=innerWidth+1
                   && e.scrollWidth<=e.clientWidth+1})"""),p.evaluate("""['dialog','panel','handoff','hfView']
                  .map(k=>[k,$(k).scrollWidth,$(k).clientWidth])""")
            def download():
                if not p.evaluate("$('hfExport').open"):p.click('#hfExport summary')
                with p.expect_download() as download:
                    hit('hfSave')
                file=download.value
                assert file.suggested_filename.endswith('.md')
                return file.path().read_text('utf8')
            def screenshot(name):
                if '--preview' in sys.argv and WORK.is_dir():
                    p.screenshot(path=WORK/('handoff-'+name+'.png'))
            p.click('#deskActions [data-act=assistantPane]')
            p.fill('#ask',DRAFT)
            p.click('#sideReturn [data-act=paper]')
            p.fill('#body',AFTER)
            handoff()
            check_layout()
            assert '整段删除' in p.inner_text('#hfView') and '灯灭了' in p.inner_text('#hfView')
            screenshot('wide')
            hit('hfTab','body')
            assert p.text_content('#hfView')==AFTER
            hit('hfTab','notes')
            assert p.locator('#hfView .pill').all_text_contents()==['多余定语/废话','好句习惯保留']
            assert not p.locator('#hfView img').count()
            hit('hfTab','doc')
            doc=download()
            assert doc==p.text_content('#hfView') and all(x in doc for x in [AFTER,'整段删除',NOTES[1]['note'],'【好句习惯保留】'])
            hit('hfCopy')
            assert doc==p.evaluate('window.testClipboard')
            hit('hfTab','request')
            req=p.input_value('#hfInstruction')
            assert '灯灭了' in req and '灯并没有亮' in req and DRAFT not in req
            assert p.evaluate("$('handoff').packet.intent==='edit' && $('ask').value===localStorage['ask.'+bookId]")
            with store.db() as c:assert not store.rows(c,'select * from jobs')
            # The HTTP endpoint queues a real task. No worker runs in this process.
            hit('hfTask')
            wait("!!$('record')")
            assert p.input_value('#ask')==DRAFT
            with store.db(True) as c:
                j=store.one(c,'select * from jobs')
                assert j['kind']=='edit' and j['ask']==req and j['state']=='queued'
                prompt=editor.context(c,j)
                assert '灯灭了' in prompt and '注意保留原声' in prompt and DRAFT not in prompt
                engine.receive(c,j['id'],dict(issues=[]),{})
                engine.receive(c,j['id'],dict(title='归港',body=AFTER+'\n他没有回答。',summary='归来',facts=[],score=92),{})
                assert engine.job(c,j['id'])['state']=='waiting'
                assert store.chapter(c,b,1)['body']==AFTER
            p.wait_for_selector('#cmProposal')
            assert p.evaluate('C.body')==AFTER
            p.click('#cmRight')
            p.wait_for_function("()=>$('cmSaveSelection')&&!$('cmSaveSelection').disabled")
            p.click('#cmSaveSelection')
            wait("C.body.endsWith('他没有回答。') && !dlg.open")
            assert p.evaluate('C.notes')==NOTES
            print('PASS chapter Markdown, labels, safe text, explicit review submission, retained draft/notes after approval')
            p.set_viewport_size({'width':390,'height':844})
            handoff()
            check_layout()
            screenshot('phone')
            hit('hfMode','all')
            p.locator('#hfView details').first.wait_for()
            check_layout()
            assert p.locator('#hfView details').count()==3
            assert '多余定语/废话 × 2' in p.inner_text('#hfView')
            screenshot('all')
            whole=download()
            assert all(x in whole for x in ['归港','秋汛','只作了批注','飞快地快速','有节奏','他没有回答。'])
            assert '未动的章节' not in whole
            for w,h in [(320,640),(768,890),(1100,640)]:
                p.set_viewport_size({'width':w,'height':h})
                check_layout()
            hit('hfTab','request')
            assert p.evaluate("$('handoff').packet.intent==='ask'") and p.input_value('#hfInstruction')==whole
            hit('hfTask')
            wait("!!$('record')")
            with store.db(True) as c:
                j=store.one(c,'select * from jobs order by id desc limit 1')
                assert j['kind']=='ask' and j['ask']==whole and j['state']=='queued'
                assert '飞快地快速' in editor.context(c,j)
                engine.receive(c,j['id'],dict(answer='仅供核对的提炼结果'),{})
            assert p.input_value('#ask')==DRAFT
            print('PASS whole-book synthesis includes annotations without edits, ignores untouched chapters, 320–1340 widths')
            p.reload()
            from shelf_actions import choose_book
            choose_book(p)
            wait('!!C')
            handoff()
            with store.db(True) as c:
                store.add(c,b,'大章','原始长稿')
                store.save(c,b,5,0,'大章','😀'*30100+'全文尾标记',[])
                store.add(c,b,'多批注','短稿',[dict(quote='',note='第%d条说明'%i) for i in range(1,52)])
            hit('hfTask')
            wait("$('panel').innerText.includes('书稿已变化')")
            assert not p.locator('#record').count()
            with store.db() as c:assert len(store.rows(c,'select * from jobs'))==2
            p.reload()
            from shelf_actions import choose_book
            choose_book(p)
            wait('!!C && S.chapters.length===6')
            p.evaluate('()=>acts.jump(5)')
            handoff()
            assert p.locator('[data-act=hfTask]').is_enabled()
            assert p.evaluate("$('handoff').packet.pieces")==3
            assert '全文尾标记' in download()
            hit('hfMode','all')
            p.locator('#hfView details').first.wait_for()
            assert not p.locator('#hfBatch').count()
            samples=p.evaluate("$('handoff').packet.materials")
            assert len(samples)>=4 and not p.locator('#cap').count()
            assert all(len(x)<=8000 and '\ufffd' not in x for x in samples)
            assert ''.join(samples).count('😀')==30100 and '全文尾标记' in ''.join(samples)
            assert '提交一次' in p.inner_text('#hfContent')
            with p.expect_response('**/api/submit') as sub:hit('hfTask')
            assert sub.value.ok and sub.value.request.post_data_json['materials']==samples
            wait("!!$('record')")
            with store.db(True) as c:
                job=engine.job(c,sub.value.json())
                assert job['kind']=='ask' and job['cap']==len(samples)
                engine.control(c,job['id'],'cancel')
            hit('close')
            p.evaluate('()=>acts.jump(6)')
            handoff()
            hit('hfTab','request')
            assert '第51条说明' in p.input_value('#hfInstruction')
            assert not errors and not p.evaluate('!!window.injected'),errors
            hit('close')
            p.evaluate('()=>acts.jump(1)')
            handoff()
            hit('hfIntent','review')
            p.fill('#req','只找前后不连贯的句子，不改原稿。')
            hit('hfTab','request')
            p.locator('#hfAdvanced').click()
            p.select_option('#delay','900')
            assert not p.locator('#cap').count()
            with store.db() as c:before=store.chapter(c,b,1)
            hit('hfTask')
            wait("!!$('record')")
            with store.db(True) as c:
                assert len(store.rows(c,'select * from jobs'))==4
                j=store.one(c,'select * from jobs order by id desc limit 1')
                assert j['kind']=='review' and j['state']=='queued' and j['cap']==1 and 895<=j['due']-j['stamp']<=905
                assert '只找前后不连贯的句子' in j['ask'] and DRAFT not in j['ask'] and '注意保留原声' in editor.context(c,j)
                engine.receive(c,j['id'],dict(issues=[]),{})
                assert engine.job(c,j['id'])['state']=='done' and store.chapter(c,b,1)==before
            assert not errors,errors
            print('PASS review-only queued once with delay, cap and custom instructions, no manuscript changes')
            print('PASS stale snapshot protection, automatic 30k revision and all-record batching, non-BMP batch boundaries, 51st note')
            browser.close()
    finally:
        start.main.shutdown()
        start.main.server_close()


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT) as folder:
        run(folder)
