"""Use a disposable library. Do not submit external AI calls."""
from pathlib import Path
import os,tempfile,threading,sys,json
from unittest.mock import patch
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def test(pw,folder,url):
    b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--disable-webgl'])
    errors=[]
    def new(w=1340,h=890):
        ctx=b.new_context(viewport=dict(width=w,height=h))
        t=ctx.new_page()
        t.on('pageerror',lambda e:(print('Browser error',e),errors.append(e)))
        t.set_default_timeout(9000)
        t.goto(url)
        t.wait_for_function('()=>live && live.loaded()')
        return t
    t=new()
    def hit(a,p=t):p.locator('[data-act="'+a+'"]:visible').first.click()
    def wait(js,p=t):p.wait_for_function("()=>("+js+")")
    def ok(js,p=t):assert p.evaluate(js),js
    def close(p=t):p.keyboard.press('Escape');wait('!dlg.open',p)
    try:
        ok("C.n==1 && S.chapters.length===2 && live.loaded() && live.frame().backend && document.querySelectorAll('#actor').length===1")
        hit('theater');hit('pose');close()
        hit('history');t.click('#cmFull summary');wait("!!$('pastBody').textContent && !!$('cmSource')");close()
        hit('find');t.fill('#query','铜签');hit('search');hit('hit')
        wait('!dlg.open')
        hit('memory');wait('!changing && dlg.open');hit('source');wait('!dlg.open && !changing')
        print('history, search, evidence, renderer passed')
        hit('home');t.click('dialog [data-act=new]');t.fill('#name','孤岛试验');t.fill('#seed','故事');hit('create')
        t.fill('#newChap','十点');t.fill('#initial','钟楼里来了两位客人。\n\n张三说：“好！”');hit('append')
        wait("B.title=='孤岛试验' && C?.n===1 && !dlg.open")
        t.locator('#body').evaluate("el=>el.setSelectionRange(0,3)")
        wait("sel==='钟楼里'")
        hit('annotate');t.fill('#crit','保持口语');hit('addNote')
        wait('!dirty && !saving && C.notes.length==1')
        hit('config');t.fill('#ban','客人');t.check('#learn');hit('saveCfg');wait("B.cfg.learn && !dlg.open")
        ok("localIssues()[0].includes('禁用词')")
        hit('write');hit('skills');wait("!!$('choices')");hit('applySkill');wait('!dlg.open')
        hit('run');t.select_option('#delay','28800');hit('start');wait("!!$('record')")
        ok("active().state==='queued' && $('actor').parentElement.id==='taskPet'");hit('control');wait("active().state==='paused'")
        t.locator('[data-act=control][data-v=cancel]').click();wait('!active()');close()
        print('new book, annotations, prefs, skills, scheduled pause and cancellation passed')
        u=new(390,844);hit('shelf',u);hit('home',u)
        u.locator('.bookrow').filter(has_text='孤岛试验').click()
        wait("B.title=='孤岛试验' && !dlg.open && !changing",u)
        u.fill('#body','手机端修订稿');u.evaluate("clearTimeout(saveTimer)")
        print('base revisions',t.evaluate('C.rev'),u.evaluate('C.rev'))
        t.fill('#body','桌面端修订稿');t.evaluate("flush()")
        print('collision',u.evaluate("flush().catch(e=>e.message)"))
        wait("dlg.open && !!$('localBody')",u)
        hit('merge',u);wait('!dirty&&!dlg.open',u)
        wait("body.value==='手机端修订稿'")
        print('concurrent phone and desktop edit, explicit merge and resync passed')
        hit('more');hit('fork');t.fill('#forkName','分支');hit('doFork')
        wait("B.title=='分支' && !dlg.open")
        ok("body.value==='手机端修订稿'")
        hit('more')
        with t.expect_download() as d:hit('bundle')
        saved=Path(folder)/'backup.json';d.value.save_as(saved);close()
        t.click('#uploadBook');t.set_input_files('#file',saved);prev=t.evaluate('bookId');hit('parse')
        wait(f"bookId!={prev} && C?.n===1 && !dlg.open")
        print('branch, export and reimport passed')
        wait("!!navigator.serviceWorker.controller || navigator.serviceWorker.getRegistration().then(Boolean)")
        assert t.evaluate("Promise.race([navigator.serviceWorker.ready.then(()=>true),new Promise(resolve=>setTimeout(()=>resolve(false),7000))])")
        assert t.evaluate("caches.match('/flow.css').then(r=>r&&r.ok)")
        wait("navigator.serviceWorker.controller!=null")
        t.context.set_offline(True)
        t.reload(wait_until='domcontentloaded')
        wait('!!C && offline')
        ok("body.value==='手机端修订稿'")
        ok("document.querySelectorAll('#authorTools > [data-act],#authorTools > *:not([data-act]) > [data-act]').length>=5 && getComputedStyle($('authorTools')).display!=='none'")
        t.fill('#body','断网也能写。')
        t.wait_for_timeout(1250)
        t.context.set_offline(False)
        wait("!offline&&!dirty")
        t.reload();wait("!!C && body.value==='断网也能写。'")
        print('offline launch, outbox sync, reload passed')
        assert not errors
    except:
        print('State',t.evaluate("()=>[$('title').textContent,$('toast').textContent,document.querySelector('.notice')?.textContent,dirty,blocked,B?.title,rev,C?.rev]"))
        raise
    finally:b.close()
if __name__=='__main__':
    # The real handlers and database run in a temporary library with no task worker.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        os.environ.update(XINGJIAN_DATA=folder,XINGJIAN_TOOLKIT=str(Path(folder)/'no-tools'))
        sys.path.insert(0,str(root))
        import start
        assert start.store.DB==Path(folder)/'books.db'
        start.engine.HOST=start.model.agent('ollama','gpt-oss:integration-test')
        start.store.init()
        with start.store.db(True) as c:
            start.service.restore(c,json.loads((root/'example.json').read_text('utf8')),True)
        with patch.object(start.service,'OLD',Path(folder)/'unused.sqlite'), patch.object(start.model,'run',side_effect=AssertionError('unexpected call')) as run:
            start.main=start.ThreadingHTTPServer(('127.0.0.1',0),start.Handler)
            threading.Thread(target=start.main.serve_forever,daemon=True).start()
            try:
                with sync_playwright() as pw:test(pw,folder,'http://127.0.0.1:%s/'%start.main.server_port)
                run.assert_not_called()
            finally:start.main.shutdown();start.main.server_close()
