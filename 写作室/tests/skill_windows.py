"""Exercise a packaged Windows server against three disposable personal directories.

python -B tests/skill_windows.py [path to 写作室.exe] [optional screenshots folder]
Only loopback connections. No model requests.
"""
from contextlib import closing
from pathlib import Path
import os, secrets, shutil, signal, socket, sqlite3, subprocess as sp, sys, tempfile, time
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOSTS = {'codex': ('Codex', '.codex/skills'), 'antigravity': ('反重力', '.gemini/config/skills'),
         'claude': ('Claude', '.claude/skills')}
ID = 'review-habit-extractor'

def run(binary, folder, shots):
    work = folder/'test'
    home = folder/'user'
    data = folder/'books'
    work.mkdir()
    binary = shutil.copy2(binary, work/'写作室.exe')
    shutil.copytree(ROOT/'web', work/'web')
    shutil.copytree(ROOT/'author_toolkit', work/'author_toolkit')
    shutil.copytree(ROOT/'builtin_skills', work/'builtin_skills')
    shutil.copy2(ROOT/'example.json', work/'example.json')
    paths = {}
    for label, rel in HOSTS.values():
        dst = home/rel/ID/'SKILL.md'
        dst.parent.mkdir(parents=True)
        marker = '---\nname: '+ID+'\ndescription: 写作与修改\n---\n保留作者的批注。'+secrets.token_hex(16)
        dst.write_bytes(marker.encode())
        paths[label] = dst, marker
    env = dict(os.environ, XINGJIAN_DATA=str(data), XINGJIAN_TOOLKIT=str(work/'author_toolkit'),
               USERPROFILE=str(home), HOME=str(home))
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port = sock.getsockname()[1]
    p = sp.Popen([binary,'--silent','--port',str(port),'--deploy','codex','--language','zh'], cwd=work,
                 env=env,creationflags=sp.CREATE_NEW_PROCESS_GROUP|sp.CREATE_NO_WINDOW)
    try:
        for _ in range(150):
            try:
                with socket.create_connection(('127.0.0.1', port), .15):break
            except OSError:time.sleep(.1)
        assert p.poll() is None
        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
            t = browser.new_page(viewport={'width':1440,'height':1030}, service_workers='block')
            t.set_default_timeout(7000)
            errors = []
            t.on('pageerror', lambda e: errors.append(str(e)))
            t.goto('http://127.0.0.1:%d/'%port)
            from shelf_actions import choose_book
            choose_book(t)
            t.wait_for_function('()=>!!C && !changing && H.local')
            rows = t.evaluate("api('skillCatalog')")
            assert len(rows)==66 and sum(bool(x['publicNo']) for x in rows)==63
            assert all(not x['bundled'] for x in rows if x['name']==ID)
            # Refuse to perform any native mutation until all three roots are proven isolated.
            for label,(dst,marker) in paths.items():
                if t.evaluate("key=>api('skillRead',{key}).then(x=>x.text)",label+'/'+ID)!=marker:
                    raise RuntimeError('Personal directory isolation failed')
            assert (data/'books.db').exists()
            def shot(name):
                if shots:
                    shots.mkdir(exist_ok=True,parents=True)
                    t.locator('#dialog').screenshot(path=shots/(name+'.png'),animations='disabled')
            def picker():
                t.click('#pickSkills')
                t.wait_for_function('()=>!!$("skillPicker")?.state?.catalog && !$("skillPicker").inert')
            picker()
            if not t.is_disabled('#skRemoveAll'):t.click('#skRemoveAll')
            t.click('#skNew')
            t.fill('#skName','dialogue-distance')
            t.fill('#skTitle','对白里的距离感')
            t.fill('#skDescription','用称呼和停顿表现关系变化，保留人物说话的分寸。')
            t.fill('#skText','检查两人称呼的变化。关系转折优先用对话或停顿体现，避免直接解释。')
            t.click('#skWrite')
            t.locator('#skEditor').wait_for(state='hidden')
            t.locator('.skItem').filter(has_text='dialogue-distance-zh').locator('input').check()
            t.click('#skSave')
            t.locator('#dialog').wait_for(state='hidden')
            assert t.evaluate('B.cfg.skills') == ['写作室/dialogue-distance-zh']
            picker()
            shot('Skill管理')
            t.click('[data-act=nativeSkillSync]')
            for h,(label,rel) in HOSTS.items():
                t.click('[data-plan='+h+']')
                t.locator('#linkConfirm').wait_for()
                dst,marker = paths[label]
                assert dst.read_bytes().decode()==marker
                if h=='antigravity':shot('Skill联动预览')
                t.click('#linkConfirm')
                t.locator('[data-restore='+h+']').wait_for()
                assert not dst.exists()
                assert dst.with_name('.writing-room-paused').read_bytes().decode()==marker
                assert len(list((home/rel).glob('wr-link-*/SKILL.md')))==1
            shot('Skill客户端')
            t.click('#skillLinks [data-act=skills]')
            t.wait_for_function('()=>!!$("skillPicker")?.state?.catalog && !$("skillPicker").inert')
            t.locator('.skItem').filter(has_text='dialogue-distance-zh').locator('[data-act=skToggle]').click()
            t.click('[data-act=skCommitToggle]')
            t.wait_for_function('()=>!$("skillPicker").inert && !activeSkills().length')
            assert not list(home.rglob('wr-link-*/SKILL.md'))
            backup = Path(t.evaluate("api('backup')"))
            assert backup.is_relative_to(data)
            with closing(sqlite3.connect(backup.with_suffix('.skills.sqlite'))) as db:
                assert db.execute('SELECT family FROM disabled').fetchone()==('dialogue-distance',)
            t.click('[data-act=nativeSkillSync]')
            for h,(label,rel) in HOSTS.items():
                t.click('[data-restore='+h+']')
                t.click('#linkConfirm')
                t.locator('[data-plan='+h+']').wait_for()
                assert not t.locator('[data-restore='+h+']').count()
                dst,marker = paths[label]
                assert dst.read_bytes().decode()==marker
            assert not list(home.rglob('.writing-room-paused'))
            assert not t.evaluate("api('skillLinks')")
            assert not errors, errors
            browser.close()
            print('PASS Windows executable with isolated Codex / Antigravity / Claude roots, preview, copies, disable, backup and restore')
    finally:
        if p.poll() is None:
            # The PyInstaller launcher and its child are private to this test.
            sp.run(['taskkill.exe','/PID',str(p.pid),'/T','/F'],capture_output=True,creationflags=sp.CREATE_NO_WINDOW)
            p.wait(8)

if __name__=='__main__':
    with tempfile.TemporaryDirectory(prefix='wr-qa-') as folder:
        run(Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'写作室.exe', Path(folder),
            Path(sys.argv[2]) if len(sys.argv)>2 else None)
