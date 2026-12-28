"""Language hand-off from a deploying assistant. Isolated CLI, PC, mobile and actual temporary Skill files."""
from contextlib import ExitStack
import http.client
import json
import os
from pathlib import Path
import secrets
import socket
import subprocess as sp
import sys
import tempfile
import threading
import time
from unittest.mock import patch
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def cli(folder):
    data=folder/'cli'
    env=dict(os.environ,XINGJIAN_DATA=str(data),XINGJIAN_TOOLKIT=str(folder/'empty'),
             USERPROFILE=str(folder),HOME=str(folder),XINGJIAN_LANGUAGE='en-US')
    with socket.socket() as s:
        s.bind(('127.0.0.1',0))
        port=s.getsockname()[1]
    base=[sys.executable,'-B','start.py','--port',str(port),'--silent']
    def launch(args):
        p=sp.Popen(base+args,cwd=ROOT,env=env,stdout=sp.DEVNULL,stderr=sp.PIPE,
                   creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(130):
                if p.poll() is not None:raise RuntimeError(p.stderr.read())
                try:
                    conn=http.client.HTTPConnection('127.0.0.1',port,timeout=1)
                    conn.request('GET','/')
                    with conn.getresponse() as r:
                        assert r.status==200
                        return p,r.read().decode()
                except OSError:time.sleep(.05)
                finally:conn.close()
            raise RuntimeError("No listener")
        except BaseException:
            stop(p)
            raise
    def stop(p):
        p.terminate()
        p.wait(8)
        p.stderr.close()
    def update(args,other=False):
        e=dict(env)
        if other:e['XINGJIAN_DATA']=str(folder/'other')
        return sp.run(base+args,cwd=ROOT,env=e,timeout=12,capture_output=True,
                      creationflags=getattr(sp,'CREATE_NO_WINDOW',0)).returncode
    def current():return json.loads((data/'host.json').read_text('utf8'))
    args=['--deploy','codex']
    p,html=launch(args+['--language','ja_JP.UTF-8'])
    try:
        assert '<html lang="ja"' in html and '<title>執筆室</title>' in html
        assert current()==dict(host='codex',model='',language='ja')
        assert update(args+['--language','fr-FR'])!=0
        assert update(args+['--language','zh-Hans'],True)!=0
        assert current()['language']=='ja'
        assert update(args)==0 and current()['language']=='en'
        assert update(args+['--language','zh-Hans-CN'])==0 and current()['language']=='zh'
    finally:stop(p)
    env.pop('XINGJIAN_LANGUAGE')
    p,html=launch([])
    try:
        assert '<html lang="zh-CN"' in html and current()['language']=='zh'
    finally:stop(p)
    print('PASS CLI, environment default, regional tags, warm relaunch, wrong library and restart')

def clients(stack,folder):
    pw=stack.enter_context(sync_playwright())
    browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--disable-webgl'])
    stack.callback(browser.close)
    data=folder/'data'
    data.mkdir()
    (data/'host.json').write_text('{"host":"codex","model":"","language":"ja"}','utf8')
    stack.enter_context(patch.dict(os.environ,XINGJIAN_DATA=str(data),XINGJIAN_TOOLKIT=str(folder/'empty'),
                                   USERPROFILE=str(folder),HOME=str(folder)))
    stack.enter_context(patch.object(Path,'home',return_value=folder))
    import model
    stack.enter_context(patch.object(model,'locate',return_value='fixture'))
    run=stack.enter_context(patch.object(model,'run',side_effect=AssertionError('No inference')))
    import start,service,store,host_link,deployment,engine
    deployment.STANDARD=False
    assert store.DB.parent==model.DATA==data
    assert host_link._root('codex')==folder/'.codex/skills'
    store.init()
    api=service.api
    editions={}
    for lang,text in [('zh','测试河流'),('en','Fixture river'),('ja','テストの川')]:
        editions[lang]=api('skillSave',dict(name='river',language=lang,text=text))['key']
    with store.db(True) as c:
        b=store.create(c,'书名',cfg={'skills':[editions['zh']]})
        store.add(c,b,'本章','保留我的原稿。')
    for host in ('codex','claude'):
        request=dict(b=b,client=host,language='zh')
        plan=api('skillLinkPlan',request)
        api('skillLinkApply',dict(request,token=plan['token'],confirm=True))
    other=list((folder/'.claude/skills').glob('*/SKILL.md'))
    assert len(other)==1
    def latest():
        mirrors=list((folder/'.codex/skills').glob('*/SKILL.md'))
        assert len(mirrors)==1
        assert '测试河流' in other[0].read_text('utf8')
        return mirrors[0].read_text('utf8')
    assert '测试河流' in latest()
    def serve(ip):
        server=start.ThreadingHTTPServer((ip,0),start.Handler)
        stack.callback(server.server_close)
        thread=threading.Thread(target=server.serve_forever,args=(.05,),daemon=True)
        thread.start()
        stack.callback(thread.join,3)
        stack.callback(server.shutdown)
        return server
    start.main=serve('127.0.0.1')
    start.LAN=serve('127.0.0.2')
    start.PAIR,start.EXPIRES=secrets.token_urlsafe(32),time.time()+120
    def language(lang):
        result=start.set_running_language(start.main.server_port,lang)
        assert not result.get('linkIssues')
    language('ja')
    assert 'テストの川' in latest() and api('pet',{})['language']=='ja'
    for op in ('petLanguage','deploymentLanguage'):
        try:api(op,dict(language='en',expected=['codex','']),False)
        except ValueError:pass
        else:raise AssertionError(op)
    errors=[]
    def open_page(mobile):
        p=browser.new_page(viewport=dict(width=340 if mobile else 1280,height=800),
                           is_mobile=mobile,has_touch=mobile,locale='en-US',service_workers='block')
        p.on('pageerror',lambda err:errors.append(str(err)))
        p.set_default_timeout(9000)
        server=start.LAN if mobile else start.main
        p.goto('http://%s:%d/#%s'%(*server.server_address,start.PAIR if mobile else ''))
        from shelf_actions import choose_book
        choose_book(p)
        p.wait_for_function("()=>C&&!changing&&live?.loaded()")
        return p
    def current(p,lang):
        p.wait_for_function("([l,k])=>ui.lang===l && activeSkills().length===1 && activeSkills()[0]===k",
                            arg=[lang,editions[lang]])
        assert p.input_value('#languageSwitch select')==lang
        assert p.evaluate("getComputedStyle(document.body).visibility==='visible'")
        assert p.input_value('#body')=='保留我的原稿。'
    def switch(p,lang):
        with p.expect_response('**/api/petLanguage') as req:p.select_option('#languageSwitch select',lang)
        assert req.value.ok
    pc,phone=open_page(False),open_page(True)
    current(pc,'ja');current(phone,'ja')
    phone.select_option('#languageSwitch select','en')
    current(phone,'en')
    assert api('pet',{})['language']=='ja' and 'テストの川' in latest()
    language('zh')
    current(pc,'zh');current(phone,'en')
    assert '测试河流' in latest()
    switch(pc,'en')
    language('ja')
    pc.reload()
    from shelf_actions import choose_book
    choose_book(pc)
    pc.wait_for_function("()=>C&&!changing&&live?.loaded()")
    current(pc,'en')
    assert api('pet',{})['language']=='en' and 'Fixture river' in latest()
    pc.click('#hostSwitch')
    pc.click('#useMyLanguage')
    pc.locator('#useMyLanguage').wait_for(state='detached')
    pc.click('#dialog [data-act=close]')
    assert service.language_policy(True)['default']=='en'
    language('ja')
    pc.wait_for_function("()=>roomLanguage.default==='ja'")
    switch(pc,'auto')
    current(pc,'ja')
    assert not (data/'pet.language').exists() and 'テストの川' in latest()
    current(phone,'en')
    phone.select_option('#languageSwitch select','auto')
    current(phone,'ja')
    api('setDeployment',dict(host='claude',model='',language='en',expected=['codex','']))
    current(pc,'en');current(phone,'en')
    assert api('pet',{})['actor']=='Claude'
    assert 'Fixture river' in next((folder/'.claude/skills').glob('*/SKILL.md')).read_text('utf8')
    assert 'テストの川' in next((folder/'.codex/skills').glob('*/SKILL.md')).read_text('utf8')
    api('setDeployment',dict(host='antigravity',model='',language='ja',expected=['claude','']))
    current(pc,'ja');current(phone,'ja')
    assert api('pet',{})['actor']=='Gemini'
    assert not (folder/'.gemini/config/skills').exists()
    assert not errors,errors
    assert api('open',dict(b=b))['book']['cfg']['skills']==[editions['zh']]
    run.assert_not_called()
    print('PASS first paint, paired overrides, resume following, current host only, live Skill editions and preserved text')

if __name__=='__main__':
    with ExitStack() as stack:
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        cli(folder)
        clients(stack,folder)
