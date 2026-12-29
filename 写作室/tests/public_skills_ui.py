"""Real Writing Room UI and paired API over loopback. No book or account required."""
import os,sys,tempfile,time,threading,secrets,json
from pathlib import Path
from contextlib import ExitStack
from unittest.mock import patch
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))


def live_fixture(stack,folder,pw,setup=None):
    env=dict(XINGJIAN_DATA=str(folder),XINGJIAN_TOOLKIT=str(root/'author_toolkit'),
             USERPROFILE=str(folder),HOME=str(folder))
    stack.enter_context(patch.dict(os.environ,env))
    stack.enter_context(patch.object(Path,'home',return_value=folder))
    (folder/'host.json').write_text(json.dumps(dict(host='antigravity')),'utf8')
    import model
    blocked=stack.enter_context(patch.object(model,'run',side_effect=AssertionError('No AI')))
    stack.enter_context(patch.object(model,'locate',return_value=None))
    import start,store,skill_catalog,engine,deployment,agy_events
    stack.enter_context(patch.object(deployment,'STANDARD',False))
    stack.enter_context(patch.object(agy_events,'status',return_value={'supported':False,'enabled':False,'reason':''}))
    assert store.DB==folder/'books.db' and skill_catalog.HOME==folder
    engine.HOST=dict(host='antigravity',actor='Gemini',label='Antigravity',model='',exe='fake')
    store.init()
    with store.db(True) as c:
        b=store.create(c,'雾港来信','',{})
        store.add(c,b,'清晨','天刚亮，第一条船靠了岸。')
    def listen(ip):
        s=start.ThreadingHTTPServer((ip,0),start.Handler)
        stack.callback(s.server_close)
        t=threading.Thread(target=s.serve_forever,daemon=True)
        t.start()
        stack.callback(t.join,3);stack.callback(s.shutdown)
        return s
    start.main=listen('127.0.0.1');start.LAN=listen('127.0.0.2')
    start.PAIR=secrets.token_urlsafe(32)
    start.EXPIRES=time.time()+600
    errors=[]
    browser=pw.chromium.launch(channel='msedge',headless=True,args=['--no-proxy-server','--mute-audio','--disable-sync'])
    stack.callback(browser.close)
    def page(width,lang,phone,*,on_shelf=False):
        c=browser.new_context(viewport=dict(width=width,height=850 if phone else 975),
            locale={'zh':'zh-CN','ja':'ja-JP','en':'en-US'}[lang],service_workers='block',is_mobile=phone,has_touch=phone)
        p=c.new_page()
        p.set_default_timeout(16000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        if setup:setup(p,lang,phone)
        p.add_init_script("localStorage.setItem('writingRoom.language','"+lang+"')")
        s=start.LAN if phone else start.main
        p.goto('http://%s:%d/#%s'%(*s.server_address,start.PAIR if phone else ''))
        p.wait_for_selector('#bookGrid [data-act=book]')
        assert not p.evaluate('Boolean(B || C)') and p.locator('#homePage').is_visible()
        if not on_shelf:
            p.locator(f'#bookGrid [data-act=book][data-v="{b}"]').click()
            p.wait_for_function('()=>!!H && !!C && !changing && !!acts.skills')
        assert p.evaluate('ui.lang')==lang and p.evaluate('H.local')!=phone
        return p
    return page,blocked,errors,store,b


def run(stack,folder,pw):
    page,blocked,errors,store,b=live_fixture(stack,folder,pw)
    def ready(p):
        p.wait_for_function('()=>!!$("skillPicker")?.state?.catalog && !$("skillPicker").inert')
    def size(p):
        overflow=p.evaluate("""()=>['dialog','panel','skillPicker','skList','choices','skPublic'].filter(id=>$(id).scrollWidth>$(id).clientWidth+1)""")
        assert not overflow,(p.viewport_size,overflow)
    def save(p):
        p.click('#skSave')
        p.locator('#dialog').wait_for(state='hidden')
    def pick(p):
        p.click('#pickSkills')
        ready(p)
        p.click('#skPublic')
        ids=p.locator('#choices .skItem').evaluate_all('els=>els.map(e=>+e.dataset.public)')
        assert ids==list(range(1,22)),ids
        assert p.locator('#skPublic').get_attribute('aria-pressed')=='true'
        size(p)
    def shot(p,name):
        dest=os.getenv('PUBLIC_SKILL_QA')
        if not dest:return
        p.evaluate("()=>{$('panel').scrollTop=0;$('choices').scrollTop=0}")
        p.wait_for_timeout(280)
        p.screenshot(path=Path(dest)/(name+'.png'))
    for lang,phone,width in [('zh',False,1440),('ja',True,390),('en',True,320),('ja',False,1400),('en',False,1400),('zh',True,390)]:
        p=page(width,lang,phone)
        pick(p)
        assert p.locator('#choices .skItem[data-language="'+lang+'"]').count()==21
        assert (not p.locator('.skActions [data-act="skToggle"],.skActions [data-act="skEdit"]').count())==phone
        assert p.locator('.skActions [data-act="skPick"]').count()==21
        shot(p,'group-'+lang+'-'+str(width))
        p.fill('#skSearch','21')
        assert p.locator('.skItem').count()==1 and 'carbon-pure-novel-craft' in p.inner_text('.skKey')
        p.fill('#skSearch','4C')
        assert p.locator('.skItem[data-public="21"]').count()==1
        assert not p.locator('.skItem input:disabled').count()
        size(p)
        if lang=='zh' and not phone:
            p.click('#skPresets button:has-text("4C")')
            assert p.locator('#skSelected button').count()==2
            p.fill('#skSearch','04')
            p.locator('.skItem input').check()
            assert p.locator('#skSelected button').count()==3
            p.fill('#skSearch','21')
            shot(p,'combination')
            save(p)
            assert p.evaluate('B.cfg.skills.map(k=>k.split("/").pop())')==['carbon-pure-novel-craft','novel-three-layer-architect','iron-pragmatist-protagonist']
        elif lang=='ja' and phone:
            assert p.locator('.skItem input').is_checked()
            p.tap('.skItem [data-act="skPick"]')
            p.fill('#skSearch','06')
            p.tap('.skItem [data-act="skPick"]')
            save(p)
            assert p.evaluate('B.cfg.skills.every(k=>k.endsWith("-ja"))')
            assert p.evaluate('B.cfg.skills[0]')=='小说工具箱/novel-market-topic-scout-ja'
        elif lang=='en' and phone:
            p.fill('#skSearch','06')
            assert p.locator('.skItem input').is_checked() and p.inner_text('.skKey').endswith('-en')
            p.tap('.skItem [data-act="skPick"]')
            p.fill('#skSearch','21')
            p.tap('.skItem [data-act="skPick"]')
            save(p)
            assert p.evaluate('B.cfg.skills[0]')=='小说工具箱/carbon-pure-novel-craft-en'
        else:
            assert p.locator('.skItem input').is_checked()
            shot(p,'selected-'+lang+'-'+str(width))
            if lang=='ja' and not phone:
                p.click('[data-public="21"] [data-act=skToggle]')
                p.click('[data-act=skCommitToggle]');ready(p)
                assert p.locator('[data-public="21"] input').is_disabled()
                p.click('[data-public="21"] [data-act=skToggle]')
                p.click('[data-act=skCommitToggle]');ready(p)
                assert p.locator('[data-public="21"] input').is_checked()
            p.click('#skPublic')
            assert p.locator('#choices .skItem').count()==21
            p.select_option('#skCategories','all')
            assert p.locator('#choices .skItem').count()==63
            size(p)
            save(p)
        p.context.close()
        print('PASS',lang,width,'paired' if phone else 'desktop',flush=True)
    blocked.assert_not_called()
    assert not errors,errors
    with store.db() as c:
        assert c.execute('select count(*) from jobs').fetchone()[0]==0
        assert store.chapter(c,b,1)['body']=='天刚亮，第一条船靠了岸。'
    print('PASS cross-device selection, switching, public filter, permissions, manual override and no model calls')


if __name__=='__main__':
    with ExitStack() as stack:
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        pw=stack.enter_context(sync_playwright())
        run(stack,folder,pw)

