"""Isolated Skill discovery, authorization, prompt and desktop/paired UI checks.

Run with python -B tests/skill_catalog.py. Both servers bind ephemeral loopback
ports; no AI worker runs, no user settings or genuine manifests are accessed.
"""
import os
from pathlib import Path
import sys
import tempfile
import threading
import time

from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT.parent/'work'


def run(folder):
    sys.path.insert(0,str(ROOT))
    data=folder/'data'
    data.mkdir()
    (data/'host.json').write_text('{"host":"ollama","model":"skill-test"}','utf-8')
    os.environ['XINGJIAN_DATA']=str(data)
    os.environ['XINGJIAN_TOOLKIT']=str(folder/'toolkit')
    import skill_catalog as sc
    import start,engine,editor,model,store,service
    assert store.DB.parent==data
    sc.HOME=folder/'home'
    sc.ROOT=folder/'app'
    def forbid(*args,**kwargs):raise AssertionError('No model calls permitted')
    model.run=forbid
    def fixture(file,name,size=64):
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_text('---\nname: '+name+'\ndescription: >-\n  双行描述\n  <script>alert(1)</script>\n---\n隐私内容 '+name+'\n'+'字'*size,'utf8')
        return file
    def seed(base,name,size=64):return fixture(base/name/'SKILL.md',name,size)
    seed(sc.ROOT/'builtin_skills','review-habit-extractor')
    extra=seed(sc.HOME/'.codex/skills','forge-assistant')
    seed(sc.HOME/'.claude/skills','author-style-skill-extractor',6000)
    seed(sc.HOME/'.gemini/config/skills','protagonist-persona-extractor',10000)
    seed(sc.HOME/'.gemini/config/skills','novel-three-layer-architect')
    seed(sc.HOME/'.gemini/config/skills','novel-market-topic-scout')
    seed(data/'skills','japanese-to-chinese-novel-craft',16400)
    fixture(folder/'toolkit/10_testSkill_english-to-chinese-novel-craft.md','english-to-chinese-novel-craft')
    seed(folder/'toolkit/ja-skills','english-webnovel-craft-ja')
    seed(sc.HOME/'.codex/skills','.system')
    seed(sc.HOME/'.codex/skills','too-large',175000)
    (data/'skills/script.py').write_text('raise AssertionError("not executable")','utf8')
    invalid=data/'skills/invalid/SKILL.md'
    invalid.parent.mkdir();invalid.write_bytes(b'\xff\xfe')
    symlink=data/'skills/runaway'
    try:symlink.symlink_to(extra.parent,target_is_directory=True)
    except OSError:pass
    paths=sc.paths(data)
    assert len(paths)==9 and paths['Codex/forge-assistant']==extra,paths
    view=service.api('skillCatalog',{},False)
    assert len(view)==8 and all(x['group']!='其他工具' for x in view)
    assert '隐私内容' not in str(view) and str(folder) not in str(view) and 'forge-assistant' not in str(view)
    chosen=[x['key'] for x in view if x['group']=='习惯提炼']
    assert len(chosen)==3 and sc.allowed(data,chosen,False)
    assert sc.allowed(data,['Codex/forge-assistant'],True)
    assert sc.allowed(data,['Codex/forge-assistant'],False,existing=['Codex/forge-assistant'])
    for invalid in [None,'abc',[{}],['Codex/forge-assistant'],['../../SKILL.md'],chosen*2,[x['key'] for x in view]]:
        assert not sc.allowed(data,invalid,False),invalid
    material=sc.material(data,chosen)
    assert list(material)==chosen and sum(map(len,material.values()))==sc.BUDGET
    assert all('隐私内容' in text for text in material.values())
    assert sc.material(data,[chosen[0]])[chosen[0]]==paths[chosen[0]].read_text('utf8')
    try:sc.material(data,['../SKILL.md'])
    except ValueError:pass
    else:raise AssertionError('accepted unknown path')
    print('PASS trusted roots, publishing manifest, local vs paired metadata, read-only context budgeting')
    store.init()
    with store.db(True) as c:
        b=store.create(c,'技能搭配测试')
        store.add(c,b,'靠岸','船回来了。')
        state=store.book(c,b)
    def reject(new,**edits):
        payload=dict(b=b,rev=state['rev'],title=state['title'],seed='',cfg={**state['cfg'],'skills':new,**edits})
        try:service.api('config',payload,False)
        except ValueError:pass
        else:raise AssertionError('untrusted change was accepted')
    reject(['Codex/forge-assistant'])
    reject(['星笺/../../secrets'])
    reject(chosen,learn=True)
    start.main=start.ThreadingHTTPServer(('127.0.0.1',0),start.Handler)
    start.LAN=start.ThreadingHTTPServer(('127.0.0.1',0),start.Handler)
    start.EXPIRES=time.time()+120
    start.PAIR='ephemeral-test-key'
    for server in (start.main,start.LAN):
        threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
            errors=[]
            for server in (start.main,start.LAN):
                mobile=server is start.LAN
                context=browser.new_context(viewport={'width':390 if mobile else 1360,'height':844},is_mobile=mobile,
                                            has_touch=mobile,service_workers='block')
                p=context.new_page()
                p.set_default_timeout(8000)
                p.on('pageerror',lambda err:errors.append(str(err)))
                if mobile:
                    # Simulate the QR bootstrap only. Requests still travel to
                    # the actual paired Handler with local=False.
                    p.route('**/api/connect',lambda r:r.fulfill(json={'key':start.PAIR}))
                p.goto('http://127.0.0.1:%d/'%server.server_port)
                from shelf_actions import choose_book
                choose_book(p)
                p.wait_for_function('()=>!!C && !!acts.skills')
                assert p.evaluate('H.local')!=mobile
                p.click('#pickSkills')
                p.locator('#choices').wait_for()
                if '--preview' in sys.argv and WORK.is_dir():
                    p.screenshot(path=WORK/('skill-phone.png' if mobile else 'skill-desktop.png'))
                assert p.evaluate("['dialog','panel','choices','skillPicker'].every(k=>$(k).scrollWidth<=$(k).clientWidth+1)")
                if mobile:
                    assert p.evaluate('B.cfg.skills.length')==2
                    assert '其他工具' not in p.inner_text('#skCategories')
                    p.tap('#skRemoveAll')
                    p.tap('#skPresets button:has-text("日译中")')
                    p.set_viewport_size({'width':320,'height':650})
                    p.fill('#skSearch','英文小说')
                    assert p.locator('.skItem').count()>=1
                    assert p.evaluate("['dialog','panel','choices','skillPicker'].every(k=>$(k).scrollWidth<=$(k).clientWidth+1)")
                else:
                    p.select_option('#skCategories','其他工具')
                    assert '双行描述' in p.inner_text('#choices') and not p.locator('#choices script').count()
                    p.select_option('#skCategories','')
                    p.click('#skPresets button:has-text("改稿提炼")')
                    assert p.locator('#skSelected button').count()==2
                    for i in range(5):p.locator('.skItem input:not(:checked):enabled').first.click()
                    assert p.locator('#skSelected button').count()==6 and '最多' in p.inner_text('#skMessage')
                    p.click('#skRemoveAll')
                    p.click('#skPresets button:has-text("改稿提炼")')
                p.click('#skSave')
                p.wait_for_function('()=>!dlg.open || !!document.querySelector("#panel .notice")')
                assert p.evaluate('!dlg.open'),(mobile,p.inner_text('#panel .notice'),errors)
                current=p.evaluate('B.cfg.skills')
                assert set(current)==set(['星笺/japanese-to-chinese-novel-craft','反重力/novel-three-layer-architect'] if mobile else [k for k in chosen if 'review-habit' not in k]),current
                context.close()
            browser.close()
            assert not errors,errors
        with store.db(True) as c:
            assert store.book(c,b)['cfg']['skills']==current
            j=engine.submit(c,b,'ask',1,'本章有哪些翻译问题？')
            prompt=editor.context(c,engine.job(c,j))
            assert '隐私内容 japanese-to-chinese-novel-craft' in prompt and '隐私内容 novel-three-layer-architect' in prompt
            assert '隐私内容 forge-assistant' not in prompt
        print('PASS desktop and paired phone presets, search, 6-item cap, separate permissions and selected Skill context')
    finally:
        for server in (start.main,start.LAN):
            server.shutdown()
            server.server_close()


if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=WORK if WORK.exists() else ROOT) as folder:
        run(Path(folder).resolve())
