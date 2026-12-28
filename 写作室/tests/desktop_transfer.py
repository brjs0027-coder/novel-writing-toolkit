"""Offline browser and HTTP tests for web ↔ Windows pet handoff.

Only deployment's subprocess dependency is replaced. Neither the real helper
path nor the OS companion event is opened. No user profile or DB is used.
"""
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import secrets
import sys
import tempfile
import threading
import time
from types import SimpleNamespace
from unittest.mock import patch

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


class DesktopStub:
    DEVNULL = -3

    def __init__(self, root):
        self.path = root / 'fake-companion.never-execute'
        self.path.write_text('test fixture', 'ascii')
        self.active = False
        self.calls = []
        self.requests = []

    def Popen(self, args, **kwargs):
        assert len(args) == 2 and args[0] == str(self.path)
        assert args[1] in ('--return', '--detach', '--show-desktop')
        assert kwargs['cwd'] == self.path.parent
        self.calls.append(args[1])
        self.active = args[1] != '--return'
        return SimpleNamespace(poll=lambda: 0)


@contextmanager
def sandbox():
    with ExitStack() as stack:
        base = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='pet-transfer-')))
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(base)))
        (base/'host.json').write_text(json.dumps(dict(host='ollama', model='gpt-oss:offline')), 'utf-8')
        import start
        d = start.service.deployment
        assert d.DATA == base and start.store.DB == base/'books.db'
        stub = DesktopStub(base)
        # Keep these guards installed until both HTTP servers have stopped.
        stack.enter_context(patch.object(d, 'subprocess', stub))
        stack.enter_context(patch.object(d, 'EXE', stub.path))
        stack.enter_context(patch.object(d, 'alive', new=lambda: stub.active))
        stack.enter_context(patch.object(d, 'STANDARD', True))
        stack.enter_context(patch.object(d, 'sys', SimpleNamespace(platform='win32')))
        stack.enter_context(patch.object(start.service, 'OLD', base/'unused.sqlite'))
        stack.enter_context(patch.object(start.model, 'HOME', base))
        stack.enter_context(patch.object(start.service.skill_catalog, 'HOME', base))
        model = stack.enter_context(patch.object(start.model, 'run', side_effect=AssertionError('no model')))
        start.store.init()
        start.service.api('new', {'title':'独立书库', 'body':'第一章 夜\n窗外下着雪。'})
        native_api = start.service.api

        def inspect(op, data, local=True):
            if op in ('deskTransfer', 'deskRecall'):
                assert d.subprocess is stub and d.EXE == stub.path
                stub.requests.append((op, local, data.get('drag')))
            return native_api(op, data, local)

        stack.enter_context(patch.object(start.service, 'api', new=inspect))
        start.main = start.ThreadingHTTPServer(('127.0.0.1', 0), start.Handler)
        start.LAN = start.ThreadingHTTPServer(('127.0.0.2', 0), start.Handler)
        start.PAIR = secrets.token_urlsafe(32)
        start.EXPIRES = time.time()+180
        for server in (start.main, start.LAN):
            stack.callback(server.server_close)
            thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05}, daemon=True)
            thread.start()
            stack.callback(thread.join, 3)
            stack.callback(server.shutdown)
        yield start, stub
        model.assert_not_called()


def backend(start, stub):
    api = start.service.api
    state = api('deskState', {})
    assert state == dict(available=True, active=False, disabled=False)
    assert api('companionState', {}, local=False)['desktop'] is None
    assert api('deskRecall', {}) == state and not stub.calls
    api('petToggle', {'disabled':True})
    assert api('deskState', {})['disabled']
    try:
        api('deskTransfer', {'drag':True})
        raise AssertionError('disabled handoff accepted')
    except ValueError:
        pass
    api('petToggle', {'disabled':False})
    for name in ('deskTransfer','deskRecall','deskState'):
        try:
            api(name, {'drag':True}, local=False)
            raise AssertionError('paired device accepted')
        except ValueError:
            pass
    assert not stub.calls
    stub.requests.clear()
    print('PASS disabled, inactive, and paired backend guards', flush=True)


def ready(page):
    page.set_default_timeout(10000)
    page.wait_for_function("()=>!!H && !!C && !changing && !offline && !!live && live.loaded()")
    page.locator('#actor').wait_for(state='visible')


def center(page):
    box = page.locator('#actor').bounding_box()
    assert box
    x, y = box['x']+box['width']/2, box['y']+box['height']/2
    assert page.evaluate('([x,y])=>document.elementFromPoint(x,y)?.id', [x,y]) == 'actor'
    return x, y


def press(page):
    x,y = center(page)
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x-20,y+15)
    page.wait_for_function('()=>petPress?.moved===true')


def recall(page, stub):
    page.wait_for_function("()=>document.body.classList.contains('deskActive')")
    assert not page.locator('#actor').is_visible()
    assert '收回网页' in page.locator('#floatButton').inner_text()
    with page.expect_response('**/api/deskRecall') as result:
        page.locator('#floatButton').click()
    assert result.value.ok
    assert stub.calls[-1] == '--return' and not stub.active
    page.wait_for_function("()=>!document.body.classList.contains('deskActive')")
    page.locator('#actor').wait_for(state='visible')
    assert '移到桌面' in page.locator('#floatButton').inner_text()


def local(browser, start, stub):
    ctx = browser.new_context(viewport={'width':1366,'height':840}, has_touch=True, service_workers='block')
    errors = []
    page = ctx.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://%s:%d/' % start.main.server_address)
    ready(page)
    page.locator('#floatButton').wait_for()
    assert page.evaluate('H.local') is True
    # A tap, an ordinary interior move, and a near-edge release must stay in the page.
    page.mouse.click(*center(page))
    press(page)
    page.mouse.move(630,400)
    assert not page.locator('#dropHint').is_visible()
    page.mouse.move(42,400)
    page.locator('#dropHint').wait_for()
    page.mouse.up()
    page.locator('#dropHint').wait_for(state='hidden')
    assert not stub.requests and not stub.calls
    # Chromium touch simulation targets this disposable headless page only.
    touch = ctx.new_cdp_session(page)
    x,y = center(page)
    for event, points in [('touchStart',[dict(x=x,y=y)]), ('touchMove',[dict(x=470,y=350)]),
                          ('touchMove',[dict(x=2,y=330)]), ('touchEnd',[])]:
        touch.send('Input.dispatchTouchEvent', {'type':event, 'touchPoints':points})
    touch.detach()
    assert not stub.requests and not stub.calls
    print('PASS click, ordinary drag, near-edge hint, touch drag stay in page', flush=True)
    # Each independent drag produces exactly one dispatch, even with extra moves.
    for x,y in ((2,390), (1364,430), (500,2), (720,838)):
        count = len(stub.calls)
        press(page)
        with page.expect_response('**/api/deskTransfer') as result:
            page.mouse.move(x,y)
            page.mouse.move(x+1,y+1)
            page.mouse.up()
        assert result.value.ok
        assert stub.calls[count:] == ['--detach'], stub.calls
        assert stub.requests[-1] == ('deskTransfer',True,True)
        assert not page.locator('#dropHint').is_visible()
        recall(page,stub)
        assert stub.calls[count:] == ['--detach','--return']
    print('PASS four mouse edges, one detach per gesture, recall via visible control', flush=True)
    with page.expect_response('**/api/deskTransfer') as result:
        page.locator('#floatButton').click()
    assert result.value.ok
    assert stub.requests[-1] == ('deskTransfer',True,False) and stub.calls[-1] == '--show-desktop'
    page.wait_for_function("()=>document.body.classList.contains('deskActive')")
    page.locator('[data-act=more]').first.click()
    with page.expect_response('**/api/deskTransfer') as result:
        page.locator('#panel [data-act=rescuePet]').click()
    assert result.value.ok and stub.calls[-2:]==['--show-desktop','--show-desktop']
    page.locator('#dialog [data-act=close]').click()
    print('PASS desktop rescue shortcut uses existing window command',flush=True)
    recall(page,stub)
    assert not errors, errors
    ctx.close()


def paired(browser, start, stub):
    # Paired desktop browser also must not detach on a genuine mouse edge drag.
    ctx = browser.new_context(viewport={'width':1366,'height':840}, service_workers='block')
    page = ctx.new_page()
    page.goto('http://%s:%d/#%s' % (*start.LAN.server_address, start.PAIR))
    ready(page)
    assert page.evaluate('H.local') is False
    assert not page.locator('#floatButton').is_visible()
    calls, events = list(stub.calls), list(stub.requests)
    press(page)
    page.mouse.move(2,390)
    page.mouse.up()
    assert not page.locator('#dropHint').is_visible()
    assert stub.requests == events
    for name in ('deskTransfer','deskRecall'):
        code = page.evaluate("""async ([name,key])=>(await fetch('/api/'+name,{
            method:'POST', headers:{'X-Key':key,'Content-Type':'application/json'},
            body:JSON.stringify({drag:true})})).status""", [name,start.PAIR])
        assert code in (400,403), code
    assert stub.calls == calls
    ctx.close()
    print('PASS paired browser cannot initiate handoff or recall. No native window used.')


if __name__ == '__main__':
    with sandbox() as (start,stub), sync_playwright() as pw:
        backend(start,stub)
        browser = pw.chromium.launch(channel='msedge', headless=True, args=['--no-proxy-server'])
        try:
            local(browser,start,stub)
            paired(browser,start,stub)
        finally:
            browser.close()
