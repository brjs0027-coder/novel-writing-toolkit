"""Exercise editing controls from a desktop session and a paired touch session.

Both HTTP listeners are bound to disposable loopback ports. No LAN interface,
existing book, deployment file, model worker or logged-in browser is used.
Run this test as its own process with python -B tests/author_tools.py.
"""
from contextlib import contextmanager, ExitStack
from pathlib import Path
import json
import os
import secrets
import sys
import tempfile
import threading
import time
from unittest.mock import patch

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TOOLS = ('paragraphs', 'compare', 'annotate', 'skills', 'handoff')


@contextmanager
def isolated_studio(expected_books=3):
    with ExitStack() as stack:
        folder = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        stack.enter_context(patch.dict(os.environ, XINGJIAN_DATA=str(folder)))
        # Prevent any fallback to the current user's previous deployment.
        (folder / 'host.json').write_text(json.dumps(dict(host='ollama', model='gpt-oss:ui-test')), 'utf-8')
        import start
        assert start.DATA == folder and start.store.DB == folder / 'books.db'
        stack.enter_context(patch.object(start.service, 'OLD', folder / 'unused.sqlite'))
        stack.enter_context(patch.object(start.model, 'HOME', folder))
        model = stack.enter_context(patch.object(start.model, 'run', side_effect=AssertionError('unexpected model call')))
        start.store.init()
        start.service.api('new', {'title': '隔离书架', 'body': '第一章  开始\n这本书不应被覆盖。'})
        submissions = []

        class Handler(start.Handler):
            def do_POST(self):
                if self.path == '/api/submit':
                    submissions.append(self.path)
                    self.reply({'error': '本测试禁止提交 AI 任务'}, 403)
                    return
                super().do_POST()

        # 127.0.0.2 follows the frontend's paired-client path; 127.0.0.1
        # automatically authenticates as the deployment computer.
        start.main = start.ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        stack.callback(start.main.server_close)
        start.LAN = start.ThreadingHTTPServer(('127.0.0.2', 0), Handler)
        stack.callback(start.LAN.server_close)
        start.PAIR = secrets.token_urlsafe(32)
        start.EXPIRES = time.time() + 600
        for server in (start.main, start.LAN):
            thread = threading.Thread(target=server.serve_forever, kwargs={'poll_interval': .05}, daemon=True)
            thread.start()
            stack.callback(thread.join, 3)
            stack.callback(server.shutdown)
        desktop = 'http://%s:%d/' % start.main.server_address
        paired = 'http://%s:%d/#%s' % (*start.LAN.server_address, start.PAIR)
        yield start, desktop, paired
        model.assert_not_called()
        assert not submissions, submissions
        with start.store.db() as connection:
            assert connection.execute('select count(*) from jobs').fetchone()[0] == 0
            assert connection.execute('select count(*) from books').fetchone()[0] == expected_books
            assert start.store.chapter(connection, 1, 1)['body'] == '这本书不应被覆盖。'


def ready(page):
    page.wait_for_function("()=>!!H && !!C && !changing && !offline && !!live && live.loaded()")
    page.locator('#authorTools').wait_for(state='visible')


def controls(page):
    # Check the visible, tappable center, not just the existence of a DOM node.
    selectors = ['#themes', '#relayButton'] + [f'#authorTools [data-act="{action}"]' for action in TOOLS]
    result = page.evaluate("""selectors => {
        const bad = [];
        for(const key of selectors) {
            const el=document.querySelector(key);
            if(!el){bad.push([key,'missing']);continue;}
            const r=el.getBoundingClientRect(), x=r.x+r.width/2, y=r.y+r.height/2;
            const target=document.elementFromPoint(x,y);
            if(r.width<1 || r.height<1 || r.left<-.5 || r.right>innerWidth+.5 ||
               r.top<-.5 || r.bottom>innerHeight+.5 || !el.contains(target) || el.disabled)
                bad.push([key,r.toJSON(),target?.outerHTML.slice(0,110)]);
        }
        if(document.documentElement.scrollWidth>innerWidth+1)
            bad.push(['overflow',document.documentElement.scrollWidth,innerWidth]);
        return bad;
    }""", selectors)
    assert not result, (page.viewport_size, result)


def exercise(browser, server, url, phone, desktop_book=None):
    width, height = (390, 844) if phone else (1366, 820)
    context = browser.new_context(
        viewport=dict(width=width, height=height), has_touch=phone, is_mobile=phone,
        device_scale_factor=2 if phone else 1, service_workers='block',
    )
    page = context.new_page()
    page.set_default_timeout(10000)
    errors = []
    page.on('pageerror', lambda exc: errors.append(str(exc)))

    def hit(selector):
        control = page.locator(selector)
        if phone:
            control.tap()
        else:
            control.click()

    def tool(name):
        hit(f'#authorTools [data-act="{name}"]')

    def close():
        hit('#dialog [data-act="close"]')
        page.locator('#dialog').wait_for(state='hidden')

    try:
        page.goto(url)
        from shelf_actions import choose_book
        choose_book(page)
        ready(page)
        assert page.evaluate("H.local") is (not phone)
        if desktop_book is not None:
            assert page.evaluate("H.books.some(b=>b.id===" + str(desktop_book) + ")")
        sizes = [(320, 650), (360, 760), (390, 844)] if phone else [(1024, 700), (1366, 820)]
        for w, h in sizes:
            page.set_viewport_size({'width': w, 'height': h})
            page.evaluate("()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(done)))")
            controls(page)

        hit('#themes')
        page.locator('#themeEditor').wait_for()
        assert page.locator('#themeAll').count() == (0 if phone else 1)
        hit('#themeEditor [data-scheme="classic"]')
        hit('#themeHere')
        page.wait_for_function("()=>!dlg.open && document.body.dataset.theme==='classic'")
        hit('#themes')
        hit('#cuteToggle')
        hit('#themeHere')
        page.wait_for_function("()=>document.body.dataset.theme==='cute' && document.body.dataset.decor==='full'")
        page.reload()
        from shelf_actions import choose_book
        choose_book(page)
        ready(page)
        assert page.evaluate("document.body.dataset.theme==='cute' && document.body.dataset.decor==='full'")
        controls(page)

        title = '海边来信·' + ('手机' if phone else '桌面')
        initial = '潮退以后，沙滩上的脚印全都指向海里。'
        more = '灯塔里的钟已经停了三十年。'
        upload = f'第一章 逆流\n{initial}\n第二章 钟声\n{more}'
        old_id = page.evaluate('bookId')
        hit('#bar [data-act=more]')
        hit('#roomTools [data-act=import]')
        page.locator('#file').set_input_files({
            'name': title + '.txt', 'mimeType': 'text/plain', 'buffer': upload.encode('utf-8'),
        })
        with page.expect_response('**/api/new') as pending:
            hit('#dialog [data-act="parse"]')
        response = pending.value
        assert response.ok, response.status
        new_id = response.json()
        assert new_id != old_id
        page.wait_for_function("id=>bookId===id && !changing && !dlg.open && !!C", arg=new_id)
        assert page.evaluate('B.title') == title
        assert page.evaluate('S.chapters.length') == 2
        assert page.locator('#body').input_value() == initial
        hit('#meter [data-act="next"]')
        page.wait_for_function("()=>C.n===2 && !changing")
        assert page.locator('#body').input_value() == more
        hit('#meter [data-act="prev"]')
        page.wait_for_function("()=>C.n===1 && !changing")

        quote = '蓝塔熄灭了最后一盏灯'
        comment = '请保留这处隐喻，补一笔守塔人的反应。' + ('触屏' if phone else '电脑')
        text = '\n'.join([initial, '🌊 海浪慢慢拍响堤岸。'] +
                         [f'第 {n} 天，港里的船仍旧没有回来。' for n in range(1, 31)] +
                         [f'就在那年冬天，{quote}。', '她把信折起来，收进怀里。'] + ['远方传来一声汽笛。'] * 14)
        editor = page.locator('#body')
        with page.expect_response('**/api/save') as written:
            editor.fill(text)
        assert written.value.ok
        page.wait_for_function('()=>!dirty && !saving && !blocked')
        # Place the caret, then make a real native textarea selection using
        # Shift+Right. Do not set the application's selection variable.
        editor.evaluate("""(el,target)=>{
            const at=el.value.indexOf(target);
            if(at<0)throw Error('missing annotation target');
            el.focus(); el.setSelectionRange(at,at);
        }""", quote)
        for _ in quote:
            page.keyboard.press('Shift+ArrowRight')
        page.wait_for_function("q=>sel===q && body.value.slice(body.selectionStart,body.selectionEnd)===q", arg=quote)
        controls(page)
        tool('annotate')
        assert page.locator('#dialog .quote').inner_text() == quote
        page.locator('#crit').fill(comment)
        with page.expect_response('**/api/save') as annotated:
            hit('#dialog [data-act="addNote"]')
        expected = {'quote': quote, 'note': comment}
        assert annotated.value.ok and expected in annotated.value.request.post_data_json['notes']
        page.wait_for_function('()=>!dirty && !saving && !dlg.open')
        saved = server.service.api('chapter', {'b': new_id, 'n': 1}, not phone)
        assert saved['body'] == text and saved['notes'] == [expected]
        page.reload()
        from shelf_actions import choose_book
        choose_book(page)
        ready(page)
        assert page.evaluate('C.notes') == [expected]
        assert page.evaluate("body.selectionStart===body.selectionEnd")
        if phone:
            hit('#mobile [data-act=pal]')
        else:
            hit('#deskActions [data-act=assistantPane]')
        hit('#tabs [data-act=notes]')
        locate = page.locator('[data-act="locate"]:visible').first
        locate.wait_for()
        assert comment in page.locator('body').inner_text()
        if phone:
            locate.tap()
        else:
            locate.click()
        page.wait_for_function("""q=>!dlg.open && document.activeElement===body &&
            body.value.slice(body.selectionStart,body.selectionEnd)===q &&
            document.getElementById('reading').scrollTop>0""", arg=quote)
        controls(page)

        for kind in ('review', 'edit'):
            tool('handoff')
            hit(f'.hfIntent [data-v="{kind}"]')
            assert page.locator(f'.hfIntent [data-v="{kind}"]').get_attribute('aria-pressed')=='true'
            hit('.hfTabs [data-v=notes]')
            assert quote in page.inner_text('#hfView') and comment in page.inner_text('#hfView')
            hit('.hfTabs [data-v=request]')
            prompt=page.input_value('#hfInstruction')
            assert ('只给审稿意见' if kind=='review' else '逐条处理批注') in prompt
            assert page.locator('#hfSubmit').is_enabled()
            assert not page.locator('#cap').count()
            close()
        assert page.locator('#body').input_value() == text
        assert not errors, errors
        print('PASS', 'paired touch' if phone else 'desktop',
              'toolbar, themes, TXT upload, native selection, persisted annotation, jump, review/edit notes', flush=True)
        return new_id
    finally:
        context.close()


def main():
    with isolated_studio() as (server, local, paired), sync_playwright() as pw:
        browser = pw.chromium.launch(channel='msedge', args=['--no-proxy-server'])
        try:
            book = exercise(browser, server, local, False)
            exercise(browser, server, paired, True, book)
        finally:
            browser.close()
    print('PASS isolated storage, no task submission or generation')


if __name__ == '__main__':
    main()

