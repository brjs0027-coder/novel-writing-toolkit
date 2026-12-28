"""Portable tests of Mac launch selection, scoped child protocol and web handoff.

Run with python -B tests/mac_support.py [--web]. The renderer is replaced by a
pipe reader in a disposable directory. This does not validate Swift or AppKit.
"""
from contextlib import ExitStack
import json
import os
from pathlib import Path
from types import SimpleNamespace
import sys
import tempfile
import threading
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from macos import companion, launch


def launch_checks(temp):
    shell = (ROOT / "macos/Launch.command").read_bytes()
    assert shell.startswith(b"#!/bin/sh\n") and b"\r" not in shell
    home = temp / "stub-home"
    app = temp / "application"
    env = launch.environment({"PATH":"safe","XINGJIAN_LANGUAGE":"ja"},home,app)
    library = Path(env["XINGJIAN_DATA"])
    assert home in library.parents and " " in str(library)
    assert not library.exists()
    assert env["XINGJIAN_LANGUAGE"] == "ja"
    for tag in ("en-US","zh-Hans-CN","ja_JP"):
        with patch.object(launch.subprocess,"run",return_value=SimpleNamespace(stdout=f'("{tag}", en)'.encode())):
            assert launch.mac_language()==tag[:2]
    args = ["--deploy","codex","--language","en-US","--silent"]
    assert launch.host_args(args,dict(env,CLAUDECODE="1"),app) == args
    for marker,h in (("AGY_SESSION_ID","antigravity"),("CODEX_THREAD_ID","codex"),("CLAUDECODE","claude")):
        assert launch.host_args([],dict(env,**{marker:"1"}),app)==["--deploy",h]
    with patch.object(launch.shutil,"which",side_effect=lambda cli,path:cli if cli=="agy" else None):
        assert launch.host_args([],env,app)==["--deploy","antigravity"]
    library.mkdir(parents=True)
    (library/"host.json").write_text('{"host":"codex","model":"test","language":"ja"}',"utf8")
    assert launch.host_args([],dict(env,CODEX_THREAD_ID="1"),app)==[]
    assert launch.host_args([],env,app)==[]
    (app / "data").mkdir(parents=True)
    (app / "data/books.db").touch()
    assert not launch.environment({},home,app).get("XINGJIAN_DATA")
    assert set(companion._environment()).isdisjoint({"CODEX_THREAD_ID","ANTHROPIC_API_KEY","OPENAI_API_KEY"})
    for actor in ("GPT","Gemini","Claude","Local","../outside"):
        for state,stage,expected in (("running","draft","write"), ("pausing","review","read"), ("running","translate","write"), ("done","draft","idle")):
            event = companion._message(dict(actor=actor,state=state,stage=stage,id=11,language="ja",secret="TEST"),"../bad")
            payload = json.loads(event)
            assert len(event)<512 and b"TEST" not in event and b"../" not in event
            assert payload["motion"] == expected and payload["done"] == (state=="done")
            assert payload["language"] == "ja" and payload["job"] == 11 and not payload["command"]
    print("PASS shell LF, language and CLI precedence, library paths, strict state allowlist")


def wait(condition):
    for _ in range(100):
        if condition():
            return
        time.sleep(.06)
    raise AssertionError("Timed out")


def ipc_checks(stack,temp):
    # Start a regular Python child, using a test-only __main__.py instead of AppKit.
    folder = temp / "fake renderer"
    entry = folder / "desktop/frames"
    entry.mkdir(parents=True)
    (entry / "__main__.py").write_text("""import json,sys
from pathlib import Path
with Path(__file__).with_name('events.txt').open('w',encoding='ascii') as log:
    for i,line in enumerate(sys.stdin):
        row=json.loads(line)
        log.write(line)
        log.flush()
        if not i: sys.stdout.buffer.write(b'READY\\n');sys.stdout.buffer.flush()
        if row['command']=='recall':break
""",encoding="utf8")
    from deployment import handle
    import deployment,engine,service,store
    assert store.DB.parent==temp
    store.init()
    engine.HOST=dict(actor="GPT",host="codex",model="",label="Codex",exe=None)
    with store.db(True) as db:
        book=store.create(db,"SECRET TITLE")
        store.add(db,book,"FIRST","SECRET BODY")
        db.execute("INSERT INTO jobs (id,b,stage,state,spec,stamp,ask) VALUES (1,?,?,?, ?,1,'SECRET ASK')",
                   (book,"draft","running",engine.binding()))
    assert set(companion._snapshot()).isdisjoint({"title","body","ask"})
    stack.enter_context(patch.object(deployment,"sys",SimpleNamespace(platform="darwin")))
    stack.enter_context(patch.object(deployment,"STANDARD",True))
    stack.enter_context(patch.object(companion,"compiler",return_value="test"))
    stack.enter_context(patch.object(deployment,"ROOT",folder))
    stack.enter_context(patch.object(companion,"_executable",return_value=Path(sys.executable)))
    stack.callback(companion._shutdown)
    def rows():
        return [json.loads(r) for r in (entry / "events.txt").read_text("ascii").splitlines() if r.endswith("}")]
    assert not deployment.alive()
    for op in ("deskTransfer","deskRecall","deskState"):
        try:handle(op,{},False)
        except ValueError:pass
        else:raise AssertionError("paired client accepted")
    service.toggle_pet(True)
    assert handle("deskState",{},True)["disabled"]
    try:handle("deskTransfer",{},True)
    except ValueError:pass
    else:raise AssertionError("disabled pet started")
    service.toggle_pet(False)
    result=handle("deskTransfer",{"drag":True},True)
    assert result["platform"]=="darwin" and result["active"]
    pid=companion._child.pid
    assert rows()[0]["command"]=="drag" and rows()[0]["motion"]=="write"
    with store.db(True) as db:
        db.execute("UPDATE jobs SET stage='review' WHERE id=1")
    service.desktop_language("ja")
    handle("deskTransfer",{},True)
    wait(lambda:any(r["command"]=="rescue" and r["motion"]=="read" and r["language"]=="ja" for r in rows()))
    assert companion._child.pid==pid
    service.toggle_pet(True)
    wait(lambda:rows()[-1]["disabled"])
    service.toggle_pet(False)
    with store.db(True) as db:
        db.execute("UPDATE jobs SET state='done' WHERE id=1")
    wait(lambda:rows()[-1]["done"] and not rows()[-1]["disabled"])
    engine.HOST=dict(actor="Gemini",host="antigravity",model="",label="Antigravity",exe=None)
    wait(lambda:rows()[-1]["actor"]=="Gemini")
    handle("deskRecall",{},True)
    wait(lambda:not deployment.alive())
    assert rows()[-1]["command"]=="recall" and "SECRET" not in str(rows())
    print("PASS loopback guards, real isolated DB and child IPC, language, write/read, disabled, completion, host switch, recall")


def web_checks(stack,temp,browser):
    import start,store,engine,model
    stack.enter_context(patch.object(model,"run",side_effect=AssertionError("no model")))
    start.main=start.ThreadingHTTPServer(("127.0.0.1",0),start.Handler)
    thread=threading.Thread(target=start.main.serve_forever,daemon=True)
    thread.start()
    stack.callback(start.main.server_close)
    stack.callback(thread.join,3)
    stack.callback(start.main.shutdown)
    page=browser.new_page(service_workers="block")
    errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.set_default_timeout(10000)
    host="http://%s:%d/"%start.main.server_address
    page.goto(host+"?pet=play")
    page.wait_for_function("()=>typeof live!=='undefined' && !!live && live.loaded()")
    assert page.locator("script[src='/mac-pet.js']").count()==1
    page.wait_for_selector("#playBuddy #actor")
    assert page.get_attribute("#petPlay","data-kind")=="2"
    assert page.url==host and page.locator("#actor").count()==1
    page.click("#playToggle")
    page.wait_for_selector("#petPlay[data-play=play]")
    page.click("#dialog [data-act=close]")
    page.wait_for_selector("#scene #actor")
    page.evaluate("acts.petConfig()")
    page.wait_for_selector("#petOnDesk")
    text=page.inner_text("#panel")
    assert "Mac" in text and "Windows" not in text,text
    assert not errors,errors
    model.run.assert_not_called()
    print("PASS game handoff in Edge, one actor, return and Mac-specific preferences")


if __name__=="__main__":
    with ExitStack() as stack:
        if "--web" in sys.argv:
            from playwright.sync_api import sync_playwright
            pw=stack.enter_context(sync_playwright())
            browser=pw.chromium.launch(channel="msedge",args=["--no-proxy-server","--enable-unsafe-swiftshader"])
            stack.callback(browser.close)
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        stack.enter_context(patch.dict(os.environ,XINGJIAN_DATA=str(folder),HOME=str(folder),
                                         USERPROFILE=str(folder),XINGJIAN_TOOLKIT=str(folder/"empty")))
        launch_checks(folder)
        ipc_checks(stack,folder)
        if "--web" in sys.argv:
            web_checks(stack,folder,browser)
