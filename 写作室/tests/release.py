"""Reproducible package allowlist and independent cold launch verification."""
from pathlib import Path
import sys,os,re,socket,subprocess as sp,tempfile,time,zipfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root.parent/'outputs'
media={'白龙告别.mp4','English.png','日本語.png','白龙配色.png','逐段修改.png','手机逐段修改.png','贴边隐藏.mp4','掀角告别.mp4','桌宠动作演示.mp4','樱桃奶霜.png','主题设置.png','桌宠菜单.png','写作室.png','手机正文.png','手机搭档.png','GPT桌宠.mp4','Claude桌宠.mp4','Gemini桌宠.mp4','桌宠小游戏.mp4'}
media.update(['我的书架.png', '使用教程.png', '手机书架.png', '公开Skill.png'])
media.update(('当前对比.png','手机对比.png','当前桌面.png'))
media.update(('Max主页.png', 'Max夜间.png', 'Max主题设置.png', 'Max手机目录.png', 'Max手机正文.png', 'Max定位校对.png', 'Max动作.mp4'))
media.update(('改稿工作区.png', '手机改稿工作区.png', '日语工作区.png', '英文工作区.png', '手机提交页.png', '对比与历史版本.png', '提交与任务设置.png', '主题与排版.png', '核对手机改稿.png'))
# Keep the native loops in sync with tests/pet_frames.py. Check even the last
# frame of every clip: the desktop player stops reading at the first gap.
clips={'idle':36,'pet':18,'snack':29,'rest':36,'cheer':20,'drag':16,'summon':36,'write':49,'read':50}

def files(source=False):
    if str(root) not in sys.path:sys.path.insert(0,str(root))
    import credit
    credit.verify(root)
    include={root/'ATTRIBUTION.md',root/'使用说明.md',root/'example.json',root/'desktop/README.md',root/'desktop/拍照 · Claude 和 Gemini.cmd',root/'desktop/结束拍照.cmd'}
    include.update(root/'docs'/name for name in media)
    include.update(p for p in (root/'docs').iterdir() if p.suffix in {'.md','.html','.json'})
    include.update(f for f in (root/'builtin_skills').glob('*/*') if f.is_file() and f.name in {'LICENSE','SKILL.md'})
    include.update((root/'licenses').glob('*.txt'))

    # The web player uses the layer-only artist. Ship its current pose sheets,
    # hand and tool assets, not the older full-room fallback backgrounds.
    web=root/'web'
    include.update(web/name for name in ['index.html','language.css','i18n.js','lang-room.js','lang-review.js','lang-tools.js','lang-panels.js','language.js','sw.js','app.webmanifest','mark.svg','nap.svg',
        'paper.css','themes.js','author.css','author.js','atelier.css','habits.js','assistant.js','lang-atelier.js','voice.css','voice.js','notes-skill.js','notes-skill.css','compare.css','compare.js','handoff.css','handoff.js','skills.js','skills.css','skill-links.js','relay.js','relay.css','pet-play.js','mac-pet.js','pet-play.css','deploy.js','deploy.css','peek.js','bloom.svg','kitty.svg','stamps.svg','charms.svg','teacat.png','style.css','icons.js','stage.js','studio.js','panels.js','tasks.js','pet-idle.png','pet-play.png','pet-work.png','pet-hello.png',
        'dragon.png','friends.png','desk-hands.png','atlas-sleeve.png','quillbook.png'])
    include.update(web/n for n in ['flow.css', 'delivery.css', 'chapters.js', 'delivery.js', 'ayan.css', 'ayan-32.png', 'ayan-180.png', 'ayan-192.png', 'ayan-512.png', 'ayan-proof.png', 'ayan-pencil.svg', 'ayan-scribbles.svg', 'ayan-stamps.svg'])
    include.update(web/n for n in ['feedback.js','feedback.css','desk.js','desk.css','desk-words.js'])
    include.update(web.glob('*.LICENSE.txt'))
    precache=re.findall(r"""['"]/(.*?)['"]""",(web/'sw.js').read_text('utf-8'))
    assert precache and all(web/(name or 'index.html') in include for name in precache),precache

    for actor in ('GPT','Claude','Gemini','Local'):
        if actor!='Local':
            include.add(root/'desktop'/'frames'/actor/'blink'/'000.png')
            for action in ('wonder','savor'):
                include.update(root/'desktop'/'frames'/actor/action/f'{i:03}.png' for i in range(36))
        for motion,count in clips.items():
            frames=root/'desktop/frames'/actor/motion
            include.update(frames/f'{n:03}.png' for n in range(count))

    include.add(root/'writing-room-deploy/SKILL.md')
    # Include paired reference material and only the two reviewed local
    # audit helpers plus their flat-file copy. The app never executes them.
    include.add(root/'author_toolkit'/'public-index.json')
    for pattern in ('zh-skills/*/references/*.md','en-skills/*/references/*.md',
                    'scripts/audit_and_export_html.ps1','zh-skills/chinese-xianxia-craft/scripts/audit_and_export_html.ps1',
                    'ja-skills/chinese-xianxia-craft-ja/scripts/audit_and_export_html.ps1',
                    '[0-9][0-9]_*Skill_*.md','ja-skills/*/SKILL.md','zh-skills/*/SKILL.md','en-skills/*/SKILL.md','references/*.md','ja-skills/*/references/*.md'):
        include.update((root/'author_toolkit').glob(pattern))
    include.update(root/'publishing'/name/'SKILL.md' for name in ('fanqie-publish','author-submission'))
    if source:
        include.add(root/'打开写作室.command')
        include.update(root/'macos'/n for n in ('__init__.py','launch.py','companion.py','Pet.swift','Launch.command','README.md'))
        include.update(root/name for name in ['启动写作室.cmd','model.py','start.py','store.py','credit.py','outbox.py','author_sites.py','chapters.py','mix.py','writing_bridge.py','skill_assist.py','review_batches.py','skill_catalog.py','skill_library.py','host_link.py','relay.py','translator.py','novel_library.py','agy_events.py','deployment.py','engine.py',
            'habits.py','editor.py','voice_chat.py','voice_stt.py','service.py','pilot.py','.gitignore','desktop/build.ps1','desktop/selftest.py',
            'desktop/Photo.cs','desktop/PlayRules.cs','desktop/PetPlay.cs','desktop/PlayArt.cs','desktop/PetMenu.cs','desktop/Portal.cs','desktop/Peek.cs','desktop/DesktopFold.cs','desktop/AgEvent.cs','desktop/Motion.cs','desktop/Companion.cs','desktop/Program.cs','desktop/Sprites.cs','desktop/Studio.cs'])
        include.update((root/'tests').glob('*.py'))
        include.add(root/'tests'/'PeekFilm.cs')
        include.add(root/'tests'/'PlayFilm.cs')
        include.update(p for p in (root/'animation').iterdir() if p.suffix in {'.js','.json','.yaml'})
        include.update(p for p in (root/'vendor').rglob('*') if p.is_file() and
            not {'bin','__pycache__','node_modules'}.intersection(p.parts) and p.suffix not in {'.pyc','.exe'})
    else:
        include.update({root/'写作室.exe',root/'desktop/桌宠.exe'})
    for p in include:
        assert p.is_file() and p.resolve()==p and (root/'data') not in p.parents,p
        assert p.suffix not in {'.db','.sqlite','.sqlite3'} and (not source or p.suffix!='.exe'),p
        if p.suffix in {'.mp4','.png','.exe'}:assert p.stat().st_size>0,p
    return sorted(include)

def make(dest,source=False,mac=False):
    include=files(source)
    if mac:
        # Same sources and frames, no Windows helpers, build tools or test fixtures.
        include=[p for p in include if p.relative_to(root).parts[0] not in ('tests','animation') and
                 p.suffix.lower() not in ('.cmd','.cs','.ps1') and p.name not in ('selftest.py','.gitignore')]
    with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for p in include:
            name=Path('写作室')/p.relative_to(root)
            if p.suffix=='.command':
                info=zipfile.ZipInfo.from_file(p,name)
                info.create_system=3
                info.external_attr=0o100755<<16
                z.writestr(info,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)
            else:z.write(p,name)
    print(dest.name,len(include),dest.stat().st_size,flush=True)
def verify(folder):
    url='http://127.0.0.1:19461/'
    with zipfile.ZipFile(out/'写作室-Windows便携版.zip') as z:
        assert z.testzip() is None
        z.extractall(folder)
    p=Path(folder)/'写作室'
    def check_pet(*args):
        result=sp.run([str(p/'desktop/桌宠.exe'),*args],cwd=p/'desktop',
            capture_output=True,timeout=90,creationflags=sp.CREATE_NO_WINDOW)
        assert result.returncode==0,(result.stdout,result.stderr)
    check_pet('--self-test')
    check_pet('--window-test')
    proc=sp.Popen([str(p/'写作室.exe'),'--port','19461','--silent','--deploy','codex','--language','zh'],cwd=p,
        env=dict(os.environ,XINGJIAN_DATA=str(p/'data'),XINGJIAN_TOOLKIT=str(p/'empty-toolkit'),
                 USERPROFILE=str(p/'test-home'),HOME=str(p/'test-home')),creationflags=sp.CREATE_NEW_PROCESS_GROUP)
    try:
        for i in range(150):
            try:
                with socket.create_connection(('127.0.0.1',19461),.1):break
            except OSError:time.sleep(.1)
        assert proc.poll() is None
        with sync_playwright() as pw:
            b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--disable-webgl'])
            t=b.new_page()
            t.set_default_timeout(9500)
            errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
            from shelf_actions import choose_book
            t.goto(url);choose_book(t);t.wait_for_function("()=>live && live.loaded() && $('actor').offsetHeight>0")
            assert t.evaluate("H.books.length===1 && S.jobs.length===2 && C.title==='十二声以后' && H.host.host==='codex'")
            assert t.title().endswith(' · 写作室')
            assert t.get_attribute('body','data-theme')=='ayan'
            assert t.evaluate("()=>['#library header img','#restingCat img'].every(k=>document.querySelector(k).naturalWidth>170)")
            t.click('#lint')
            t.wait_for_selector('#proofDesk')
            t.click('#dialog [data-act=close]')
            t.click('#themes')
            t.click('[data-scheme=ayan]')
            t.click('#themeAll')
            t.wait_for_function("()=>!dlg.open && H.theme?.name==='ayan'")
            print('PASS packaged Max art, local proofreader and theme default',flush=True)
            assert t.evaluate("!!S.habits?.on && !!window.habitDesk && !!window.studioAssistant")
            assert t.evaluate("fetch('/api/studioChat',{method:'POST',body:'{}'}).then(x=>x.status===403)")
            t.click('#studioEntry')
            t.wait_for_selector('#talkRoom #vQuestion')
            t.click('#talkRoom .talkQuick button')
            assert t.input_value('#vQuestion')
            t.click('#dialog [data-act=close]')
            t.click('#habitEntry')
            t.wait_for_selector('#habitView .hbTabs')
            t.click('#habitView [data-hab=toggle]')
            t.wait_for_function("()=>S.habits.on===false")
            t.click('#habitView [data-hab=toggle]')
            t.wait_for_function("()=>S.habits.on===true")
            t.click('#dialog [data-act=close]')
            print('PASS bundled studio chat, unauthenticated request rejected, default rules, pause and resume',flush=True)
            assert t.evaluate("live.actor==='GPT' && H.host.actor==='GPT' && document.querySelectorAll('#actor').length===1")
            assert t.evaluate("async()=>await edgePet.hide() && edgePet.hidden && !!$('edgePet')")
            t.click('#edgePet')
            t.wait_for_function("()=>!edgePet.hidden && $('actor').parentElement.id==='scene'")
            print('PASS bundled edge slide and click to return',flush=True)
            assert t.evaluate("typeof window.voiceDesk?.attach==='function' && typeof acts.notesSkill==='function'")
            assert t.evaluate("api('voiceOptions').then(d=>d.maxSeconds===60 && Array.isArray(d.languages))")
            assert t.evaluate("fetch('/api/voice-zh',{method:'POST',body:'RIFF'}).then(x=>x.status===403)")
            assert t.evaluate("fetch('/api/voiceChat',{method:'POST',body:'{}'}).then(x=>x.status===403)")
            t.click('#authorTools [data-act=paragraphs]')
            t.wait_for_selector('#vNote')
            assert t.evaluate("!!$('vSource') && !!$('vTalk') && !$('vQuestion').value")
            t.click('#dialog [data-act=close]')
            print('PASS packaged voice controls, local capability query, unpaired audio and chat blocked',flush=True)
            t.click('#actor',button='right')
            t.click('[data-act=petPlay]')
            t.wait_for_selector('#playBuddy #actor')
            assert t.get_attribute('#petPlay','data-kind')=='0'
            t.click('#playToggle')
            t.wait_for_selector('#petPlay[data-play=play]')
            t.click('#playToggle')
            t.wait_for_selector('#petPlay[data-play=pause]')
            t.click('#dialog [data-act=close]')
            t.wait_for_selector('#scene #actor')
            print('PASS bundled game, start, pause and actor return',flush=True)
            pet=t.evaluate("api('pet')")
            assert set(pet)=={'actor','state','stage','id'} and pet['actor']=='GPT',pet
            check_pet('--service-test','19461','GPT','idle',pet['state'],str(pet['id']))
            assert t.evaluate("api('relayList').then(r=>r.length===0)")
            t.click('#relayButton')
            t.click('[data-act=relayMark]')
            t.wait_for_selector('#relayRows .marked')
            t.click('[data-act=relayOpen]')
            t.wait_for_selector('#relayPreview')
            assert t.evaluate("document.querySelector('.relayProse').innerText.includes('第九声')")
            assert 'Codex' in t.inner_text('.relayHost')
            t.click('#relayPreview [data-act=relayRefresh]')
            t.click('[data-act=relayDismiss]')
            t.click('[data-act=relayRemove]')
            t.wait_for_selector('.relayEmpty')
            t.click('#dialog [data-act=close]')
            assert t.evaluate("api('relayList').then(r=>r.length===0)")
            assert t.evaluate("api('relayPulse').then(r=>r.count===0)")
            print('PASS installed inbox, deployment check, existing draft, preview and dismissal',flush=True)
            assert t.evaluate("api('backup').then(x=>x.includes('backups'))")
            assert t.evaluate("api('steps',{id:1}).then(x=>x.steps.length===7)")
            assert t.evaluate("api('search',{q:'铜签'}).then(x=>x.length===2)")
            assert t.evaluate("fetch('/api/home',{method:'POST',body:'{}'}).then(x=>x.status===403)")
            assert t.evaluate("fetch('/data/books.db').then(x=>x.status===404)")
            assert (p/'data/books.db').exists()
            assert not errors,errors
            print('PASS clean Windows launch, web pet, desktop frames and status, bundled case, search, backup, API rejection, no DB served',flush=True)
            b.close()
    finally:
        if proc.poll() is None:
            import signal
            proc.send_signal(signal.CTRL_BREAK_EVENT)
            try:proc.wait(6)
            except sp.TimeoutExpired:
                sp.run(['taskkill.exe','/PID',str(proc.pid),'/T','/F'],capture_output=True)
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,default=out)
    dest=parser.parse_args().output.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    # Build beside the destination, check both archives and cold-start the
    # Windows version in the OS temp directory before replacing an existing zip.
    with tempfile.TemporaryDirectory(dir=dest,prefix='.staged-') as staging:
        out=Path(staging)
        win=out/'写作室-Windows便携版.zip'
        src=out/'写作室-跨平台源码.zip'
        make(win)
        make(src,source=True)
        mac=out/'写作室-macOS.zip'
        make(mac,source=True,mac=True)
        with zipfile.ZipFile(mac) as archive:
            assert archive.testzip() is None
            assert archive.getinfo('写作室/打开写作室.command').external_attr>>16==0o100755
            assert all('写作室/'+name in archive.namelist() for name in
                       ('macos/Launch.command','macos/Pet.swift','macos/companion.py','web/mac-pet.js','start.py'))
            assert not any(item.endswith(('.exe','.cmd','.ps1')) for item in archive.namelist())
        with zipfile.ZipFile(src) as archive:
            assert archive.testzip() is None
            info=archive.getinfo('写作室/macos/Launch.command')
            assert info.create_system==3 and info.external_attr>>16==0o100755 and b'\r' not in archive.read(info)
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:verify(folder)
        for package in (win,src,mac):os.replace(package,dest/package.name)

