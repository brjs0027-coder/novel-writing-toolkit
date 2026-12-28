"""Browser integration on loopback only. No real books, clients, hooks or models."""
from contextlib import ExitStack, contextmanager
from http.server import ThreadingHTTPServer
import json
import os
from pathlib import Path
import sys
import tempfile
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


@contextmanager
def fixture():
    with ExitStack() as stack:
        temp = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='xj-deploy-')))
        data = temp / 'books'
        data.mkdir()
        (data / 'host.json').write_text('{"host":"codex","model":""}', 'utf8')
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(data),
                                       USERPROFILE=str(temp), HOME=str(temp)))
        stack.enter_context(patch.object(Path,'home',return_value=temp))
        import model
        assert model.DATA == data
        # Never discover a real client or call an actual model.
        stack.enter_context(patch.object(model,'locate',
            side_effect=lambda name,*_: None if name=='claude' else 'fixture-'+name))
        calls, switches = [], []
        def translate(spec, prompt):
            args = json.loads(prompt.rsplit('\n',1)[-1])
            calls.append((spec['host'],spec['model'],args['target'],args['chapter'],
                          args['instructions'],[p['text'] for p in args['paragraphs']]))
            result = {'title':'Chapter '+str(args['chapter']),
                      'paragraphs':[dict(id=p['id'], text='Translated '+str(args['chapter'])+
                                         '.'+str(p['id'])) for p in args['paragraphs']]}
            return json.dumps(result), {'input_tokens':30,'output_tokens':20}
        stack.enter_context(patch.object(model,'run',side_effect=translate))
        import start, engine, deployment, agy_events, store
        assert store.DB.parent == data == deployment.DATA
        assert engine.HOST['host'] == 'codex' and engine.HOST['exe']=='fixture-codex'
        def status(root, folder, host):
            assert folder == data
            return dict(enabled=bool(switches and switches[-1]), supported=True, reason='')
        def toggle(root,folder,host,enabled):
            assert folder == data and host == 'antigravity'
            switches.append(enabled)
            return status(root,folder,host)
        # Even the temporary home must never contain a hooks.json.
        stack.enter_context(patch.object(agy_events,'_path',side_effect=AssertionError('No hooks')))
        stack.enter_context(patch.object(agy_events,'status',side_effect=status))
        stack.enter_context(patch.object(agy_events,'toggle',side_effect=toggle))
        stack.enter_context(patch.object(deployment,'STANDARD',False))
        stack.enter_context(patch.object(deployment,'models',return_value=['test-local:7b']))
        store.init()
        with store.db(True) as c:
            source = store.create(c,'临时短篇','',{})
            store.add(c,source,'初遇','雨落在岛上。\n\n灯亮了。')
            store.add(c,source,'归舟','他们出海了。')
        done = threading.Event()
        def worker():
            while not done.wait(.1):
                engine.once()
        loop = threading.Thread(target=worker,daemon=True)
        loop.start()
        stack.callback(loop.join,3)
        stack.callback(done.set)
        # 127.0.0.2 simulates a paired browser without listening on a LAN.
        def serve(ip):
            srv = ThreadingHTTPServer((ip,0),start.Handler)
            stack.callback(srv.server_close)
            threading.Thread(target=srv.serve_forever,daemon=True).start()
            stack.callback(srv.shutdown)
            return srv
        start.main = serve('127.0.0.1')
        start.LAN = serve('127.0.0.2')
        start.PAIR, start.EXPIRES = 'test-pair', time.time()+120
        yield ('http://127.0.0.1:%d/'%start.main.server_port,
               'http://127.0.0.2:%d/#test-pair'%start.LAN.server_port,
               data,source,calls,switches,store)
        assert not (temp/'.gemini/config/hooks.json').exists()



def verify(browser, url, paired_url, data, source, calls, switches, store):
    errors = []
    def page_at(address, mobile):
        page = browser.new_page(viewport=dict(width=390 if mobile else 1260,height=850),
            is_mobile=mobile,has_touch=mobile,service_workers='block')
        page.on('pageerror',lambda err: errors.append(str(err)))
        page.set_default_timeout(12000)
        page.goto(address)
        from shelf_actions import choose_book
        choose_book(page)
        page.wait_for_function('()=>H&&C&&live&&live.loaded()')
        assert page.evaluate('H.local') == (not mobile)
        return page
    pc = page_at(url,False)
    phone = page_at(paired_url,True)

    def wait(page,expr):
        try:
            page.wait_for_function('()=>('+expr+')')
        except Exception:
            print('UI state:',page.locator('#dialog').inner_text()[:500],
                  page.locator('#toast').inner_text(),page.evaluate('H?.host'),errors)
            raise
    def check_host(page, label, actor):
        wait(page,"$('hostSwitch').textContent.includes("+json.dumps(label)+")"+
                  "&& $('ai').textContent==="+json.dumps(label))
        assert page.evaluate('H.host.actor') == actor
        wait(page,"live?.actor==="+json.dumps(actor)+" && live.loaded()")
    check_host(pc,'Codex','GPT')
    pc.fill('#body','雨落在岛上。\n\n第一盏灯亮了。')
    pc.click('#hostSwitch')
    pc.click('#hosts [data-host=claude]')
    assert '未找到客户端' in pc.locator('#hosts [data-host=claude]').inner_text()
    assert pc.locator('#bindClient').is_disabled()
    assert '请先' in pc.locator('#hostMsg').inner_text()
    pc.click('#hosts [data-host=ollama]')
    assert pc.input_value('#modelName') == 'test-local:7b'
    pc.click('#bindClient')
    wait(pc,'!dlg.open')
    check_host(pc,'Ollama','Local')
    check_host(phone,'Ollama','Local')
    assert json.loads((data/'host.json').read_text('utf8')) == dict(host='ollama',model='test-local:7b')
    print('PASS missing-client guard, local model selection and paired status update')
    pc.click('#hostSwitch')
    pc.click('#hosts [data-host=antigravity]')
    pc.fill('#modelName','gemini-test')
    pc.click('#bindClient')
    wait(pc,'!dlg.open')
    check_host(pc,'反重力','Gemini')
    check_host(phone,'反重力','Gemini')
    pc.click('#hostSwitch')
    pc.click('#agSwitch')
    wait(pc,"$('agSwitch').textContent.includes('断开')")
    pc.click('#dialog [data-act=close]')
    pc.click('#hostSwitch')
    wait(pc,"$('agSwitch')&&$('agSwitch').textContent.includes('断开')")
    pc.click('#agSwitch')
    wait(pc,"$('agSwitch').textContent.includes('开启')")
    assert switches == [True,False]
    pc.click('#dialog [data-act=close]')
    phone.tap('#mobile [data-act=pal]')
    phone.tap('#hostSwitch')
    assert '跟随电脑' in phone.locator('#panel').inner_text()
    assert not phone.locator('#agSwitch,#bindClient').count()
    phone.tap('#dialog [data-act=close]')
    print('PASS mocked opt-in/out, paired client follows the selected host with no system controls')
    # Budget is computed from the selected chapters, with no user input needed.
    phone.tap('#mobile [data-act=paper]')
    phone.tap('#bar [data-act=more]')
    phone.tap('#roomTools [data-act=translateBook]')
    assert '共 2 章' in phone.locator('#translator').inner_text()
    assert '反重力' in phone.locator('#beginTranslation').inner_text()
    phone.select_option('#language','其他')
    assert phone.locator('#customLang').is_visible()
    phone.select_option('#language','英语')
    assert not phone.locator('#customLang').is_visible()
    phone.fill('#trInstructions','保持人名不变')
    assert not phone.locator('#trLimit').count()
    phone.tap('#translator [data-act=skills]')
    phone.tap('#skSave')
    assert phone.input_value('#language')=='英语'
    assert phone.input_value('#trInstructions')=='保持人名不变'
    assert not phone.locator('#trLimit').count()
    phone.tap('#beginTranslation')
    wait(phone,"dlg.open && $('record') && openedTask?.job.state==='done'")
    assert calls[0][-1]==['雨落在岛上。','第一盏灯亮了。']
    assert [x[:5] for x in calls]==[('antigravity','gemini-test','英语',i,'保持人名不变') for i in [1,2]]
    assert '已完成 2 章' in phone.locator('.taskIntro').inner_text()
    phone.tap('#dialog [data-act=book]')
    wait(phone,"!dlg.open && B.title.includes('译本') && C?.n===1")
    assert phone.input_value('#body')=='Translated 1.1\n\nTranslated 1.2'
    destination=phone.evaluate('bookId')
    assert source!=destination
    phone.tap('[data-act=next]')
    wait(phone,'C.n===2')
    assert phone.input_value('#body')=='Translated 2.1'
    with store.db() as c:
        assert store.total(c,destination)==2
        assert store.chapter(c,source,1)['body']=='雨落在岛上。\n\n第一盏灯亮了。'
        assert store.chapter(c,source,2)['body']=='他们出海了。'
    assert not errors,errors
    print('PASS paired translation, automatic budget, edition navigation and unchanged source')


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
        try:
            with fixture() as configured:
                verify(browser,*configured)
        finally:
            browser.close()

