"""Headless local-library UI run with isolated roots, DB and loopback listeners."""
from contextlib import contextmanager, ExitStack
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
sys.path.insert(0, str(ROOT))


@contextmanager
def studio():
    with ExitStack() as stack:
        temp = Path(stack.enter_context(tempfile.TemporaryDirectory(prefix='library-ui-')))
        data = temp / 'local'
        data.mkdir()
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(data)))
        (data / 'host.json').write_text(json.dumps(dict(host='ollama', model='gpt-oss:local-test')), 'utf-8')
        import start
        import novel_library as lib
        assert start.store.DB == data / 'books.db' and lib.OUT.parent == data
        stack.enter_context(patch.object(start.service, 'OLD', data / 'unused.sqlite'))
        stack.enter_context(patch.object(start.model, 'HOME', temp))
        stack.enter_context(patch.object(start.service.skill_catalog, 'HOME', temp))
        stack.enter_context(patch.object(start.service.deployment, 'desk',
                                         return_value=dict(active=False, available=False, disabled=True)))
        model = stack.enter_context(patch.object(start.model, 'run', side_effect=AssertionError('no model calls')))
        source = temp / 'Codex' / 'exports'
        source.mkdir(parents=True)
        stack.enter_context(patch.object(lib, 'roots', return_value=[(source.parent, False)]))
        safe = lib._safe
        stack.enter_context(patch.object(lib, '_safe', new=lambda p,d: True if d and p in temp.parents else safe(p,d)))
        story = '\n'.join(f'“{i}岁的风，是从哪里来的？”小女孩回头望着远方。'
                          '大雪盖住了路口，傍晚最后一辆车亮起了灯。谁都没有说话。' for i in range(20))
        manuscript = source / '《风与灯》.txt'
        manuscript.write_text(story, 'utf-8')
        start.store.init()
        start.service.api('new', dict(title='我的书', body='第一章  开始\n在纸上写下清晨。'))
        lib.start()
        stack.callback(lib.stop)
        blocked = []

        class Handler(start.Handler):
            def do_POST(self):
                if self.path == '/api/submit':
                    blocked.append(self.path)
                    return self.reply({'error': '禁止生成'}, 403)
                super().do_POST()

        start.main = start.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        start.LAN = start.ThreadingHTTPServer(('127.0.0.2', 0), Handler)
        start.PAIR = secrets.token_urlsafe(32)
        start.EXPIRES = time.time()+300
        for server in (start.main, start.LAN):
            stack.callback(server.server_close)
            t = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05}, daemon=True)
            t.start()
            stack.callback(t.join, 3)
            stack.callback(server.shutdown)
        yield start, lib, source, story
        assert manuscript.read_text('utf-8') == story
        assert not blocked
        model.assert_not_called()


def exercise(browser, start, lib, source, story):
    ctx = browser.new_context(viewport={'width': 1340, 'height': 820}, service_workers='block')
    page = ctx.new_page()
    page.set_default_timeout(8000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('dialog', lambda d: d.accept())
    page.goto('http://%s:%d/' % start.main.server_address)
    from shelf_actions import choose_book
    choose_book(page)
    page.wait_for_function("()=>!!H && !!C && !changing && !offline && !!live && live.loaded()")
    entry = '#roomTools [data-act=bookFolders]'
    page.locator('#bar [data-act=more]').click()
    page.locator(entry).click()
    page.locator('#libraryRefresh').wait_for()

    def state():
        return lib.handle('novelLibrary', {})

    def op(name, selector):
        with page.expect_response(lambda res: res.url.endswith('/api/'+name)) as action:
            page.locator(selector).first.click()
        response = action.value
        assert response.ok, (name, response.status, response.text()[:200])
        return response.json()

    assert not state()['auto']
    result = op('novelSync', '#libraryNow')
    synced = next(v for v in result['items'] if v['managed'])
    assert synced['book'] == 1 and synced['title'] == '我的书'
    assert '在纸上写下清晨。' in next(Path(synced['folder']).glob('*.txt')).read_text('utf-8-sig')
    op('novelScan', '#libraryRefresh')
    page.locator('[data-novel=novelImport]').first.wait_for()
    assert '风与灯' in page.locator('#dialog').inner_text()
    for action in ('novelExclude', 'novelRestore', 'novelImport'):
        if action == 'novelRestore':
            page.locator('#novels > details > summary').click()
        result = op(action, f'[data-novel={action}]')
        item = next(v for v in result['items'] if v['title'] == '风与灯')
        assert item['status'] == dict(novelExclude='excluded', novelRestore='review', novelImport='imported')[action]
    with start.store.db() as c:
        assert start.store.chapter(c, item['book'], 1)['body'] == story
    assert item['canUndo']
    backup = next(Path(item['folder']).glob('*.txt'))
    if not page.locator('#dialog').is_visible():
        page.locator('#bar [data-act=more]').click()
        page.locator(entry).click()
    page.locator('[data-novel=novelUndo]').first.click()
    assert '确认' in page.locator('[data-novel=novelUndo]').first.inner_text()
    result = op('novelUndo', '[data-novel=novelUndo]')
    assert next(v for v in result['items'] if v['title'] == '风与灯')['status'] == 'excluded'
    with start.store.db() as c:
        assert c.execute('select count(*) from books').fetchone()[0] == 1
        assert '在纸上写下清晨。' in start.store.chapter(c, 1, 1)['body']
    assert story in backup.read_text('utf-8-sig')
    (source / '《旅途》.md').write_text(f'第一章 雨夜\n{story}\n第二章 午后\n{story.replace("雪", "雨")}', 'utf-8')
    assert op('novelAuto', '#autoFind')['auto']
    lib._scan_thread.join(10)
    page.locator('[data-novel=novelUndo]').first.wait_for()
    assert any(v['title'] == '旅途' and v['status'] == 'imported' for v in state()['items'])
    assert not op('novelAuto', '#autoFind')['auto']
    page.reload()
    from shelf_actions import choose_book
    choose_book(page)
    page.locator('#bar [data-act=more]').click()
    page.locator(entry).click()
    page.locator('#libraryRefresh').wait_for()
    assert not state()['auto']
    assert not errors, errors
    ctx.close()

    paired = browser.new_context(viewport={'width': 390, 'height': 844}, has_touch=True,
                                 is_mobile=True, service_workers='block')
    page = paired.new_page()
    page.goto('http://%s:%d/#%s' % (*start.LAN.server_address, start.PAIR))
    from shelf_actions import choose_book
    choose_book(page)
    page.wait_for_function("()=>!!H && !!C && !changing && !offline && !!live && live.loaded()")
    assert page.evaluate('H.local') is False
    page.locator('#bar [data-act=more]').tap()
    assert not page.locator(entry).count()
    assert not page.locator('#libraryRefresh').is_visible()
    assert '风与灯' not in page.locator('#dialog').inner_text()
    code = page.evaluate("""async key=>(await fetch('/api/novelLibrary',{
        method:'POST',headers:{'X-Key':key,'Content-Type':'application/json'},body:'{}'})).status""",start.PAIR)
    assert code in (400,403), code
    paired.close()
    print('PASS local scan, import, exclude, restore, undo, chapter sync, auto toggle, paired access denied')


if __name__ == '__main__':
    with studio() as args, sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server'])
        try:
            exercise(browser, *args)
        finally:
            browser.close()
