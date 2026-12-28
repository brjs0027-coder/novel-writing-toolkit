"""No remote network, publications, email handlers or live accounts are used."""
from contextlib import ExitStack
from pathlib import Path
import concurrent.futures,os,re,sys,tempfile
from urllib.parse import parse_qs,urlsplit
from playwright.sync_api import sync_playwright
from public_skills_ui import live_fixture

def check(stack,folder,pw):
    unexpected=[]
    signals=[]
    def setup(p,lang,phone):
        def local(route):
            u=urlsplit(route.request.url)
            if u.hostname not in ('127.0.0.1','127.0.0.2'):
                unexpected.append(u.hostname)
                return route.abort()
            if u.path=='/api/feedbackOnce':
                signals.append(route.request.post_data)
            route.continue_()
        p.context.route('**/*',local)
        # Drive only the reminder clock. Normal chapter, autosave and pairing logic runs as usual.
        p.add_init_script("""(()=>{
          const original=window.setInterval.bind(window),now=Date.now;
          let leap=0;
          Date.now=()=>now()+leap;
          window.setInterval=(fn,ms,...args)=>{
             if(fn.name!=='sample'||ms!==5000)return original(fn,ms,...args);
             window.tickFeedback=async(sec=5)=>{leap+=sec*1000;await fn()};
             return -100;
          }
        })()""")
    page,blocked,errors,store,b=live_fixture(stack,folder,pw,setup)
    import service
    flag=folder/'feedback.seen'
    def shot(p,name,selector=None):
        dest=os.getenv('PUBLIC_SKILL_QA')
        if not dest:return
        p.wait_for_timeout(350)
        target=p.locator(selector) if selector else p
        target.screenshot(path=Path(dest)/(name+'.png'))
    def validate(p,lang):
        note=p.locator('.fbNote')
        assert note.count()==1
        assert note.locator('.fbActions a').count()==2
        star=note.locator('#fbStar')
        mail=note.locator('#fbMail')
        assert 'GitHub' in star.inner_text() and star.get_attribute('target')=='_blank'
        assert set((star.get_attribute('rel') or '').split())>={'noopener','noreferrer'}
        assert star.get_attribute('href')=='https://github.com/brjs0027-coder/novel-writing-toolkit'
        dest=urlsplit(mail.get_attribute('href'))
        assert dest.scheme=='mailto' and re.fullmatch(r'[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}',dest.path)
        assert dest.path==note.locator('.fbAddress span').inner_text()
        assert not dest.path.endswith(('.test','.invalid'))
        if p.locator('#dialog').is_visible():
            assert p.locator('#dialog').bounding_box()['height']<note.bounding_box()['height']+150
        params=parse_qs(dest.query)
        assert list(params)==['subject'] and not dest.fragment
        assert not any(s in dest.query for s in ['127.0.0.1','127.0.0.2','books.db'])
        assert {'zh':'使用反馈','en':'Feedback','ja':'フィードバック'}[lang] in params['subject'][0]
        assert {'zh':'写邮件反馈','en':'Send feedback','ja':'メールで感想を送る'}[lang]==mail.inner_text()
        assert note.evaluate("""el=>[el,el.parentElement,...el.querySelectorAll('a')].every(n=>{
          let rect=n.getBoundingClientRect()
          return rect.left>=-1 && rect.right<=innerWidth+1 && n.scrollWidth<=n.clientWidth+1 && rect.bottom<=innerHeight+1})""")
    def near(p):
        p.evaluate("""()=>{document.activeElement.blur();localStorage.setItem('writingRoom.feedback.activeMs','1785000');
                      document.body.dispatchEvent(new Event('pointerdown',{bubbles:true}))}""")
    def tick(p,count=1):
        p.evaluate("async n=>{while(n-->0)await window.tickFeedback()}",count)
    for lang,width,phone in [('zh',1440,False),('ja',390,True),('en',320,True)]:
        flag.unlink(missing_ok=True)
        p=page(width,lang,phone)
        assert not flag.exists()
        tick(p,4)
        assert not flag.exists()
        near(p)
        # A long suspended tab must not count as an active session.
        p.evaluate('tickFeedback(2000)')
        assert not flag.exists()
        near(p);tick(p,2)
        assert not flag.exists()
        p.evaluate("document.body.classList.add('focus')")
        tick(p,2);assert not flag.exists()
        p.evaluate("document.body.classList.remove('focus')")
        p.click('#bar [data-act=more]')
        tick(p,4)
        assert not flag.exists()
        p.click('#dialog [data-act=close]')
        p.evaluate("document.body.dispatchEvent(new CompositionEvent('compositionstart',{bubbles:true}))")
        tick(p,4)
        assert not flag.exists()
        p.evaluate("document.body.dispatchEvent(new CompositionEvent('compositionend',{bubbles:true}))")
        p.evaluate("document.body.dispatchEvent(new Event('input',{bubbles:true}))")
        tick(p,1)
        assert not flag.exists()
        before=p.evaluate("document.activeElement.id")
        tick(p,2)
        assert flag.is_file() and flag.stat().st_size==0
        assert before==p.evaluate("document.activeElement.id")
        assert p.locator('#fbReminder').is_visible() and not p.locator('#dialog').is_visible()
        validate(p,lang)
        assert p.evaluate("""()=>{
          const box=$('fbReminder').getBoundingClientRect()
          return ['actions','meter','mobile'].every(id=>!$(id).offsetHeight||
           $(id).getBoundingClientRect().top>=box.bottom-1)&&$('bar').scrollWidth<=$('bar').clientWidth+1
        }""")
        shot(p,'reminder-'+lang)
        shot(p,'card-'+lang,'#fbReminder')
        if phone:p.tap('.fbClose')
        else:p.keyboard.press('Escape')
        tick(p,5)
        assert not p.locator('#fbReminder').count()
        p.reload()
        from shelf_actions import choose_book
        choose_book(p)
        p.wait_for_function('()=>!!B&&!!C')
        assert p.evaluate("typeof tickFeedback")== 'undefined'
        p.click('#bar [data-act=more]')
        p.click('#roomTools [data-act=feedback]')
        validate(p,lang)
        shot(p,'manual-'+lang,'#dialog')
        p.context.close()
        # Reaching the threshold on the other device cannot repeat the reminder.
        p=page(390 if not phone else 1380,lang,not phone)
        near(p);tick(p,4)
        assert not p.locator('#fbReminder').count()
        assert p.evaluate("localStorage.getItem('writingRoom.feedback.shown')")=='1'
        p.context.close()
        print('PASS',lang,'timer, idle, IME, dialog, focus, two actions, reload, second device')
    flag.unlink()
    p=page(390,'zh',True)
    p.click('#bar [data-act=more]')
    with p.expect_response('**/api/feedbackOnce'):
        p.click('#roomTools [data-act=feedback]')
    validate(p,'zh')
    shot(p,'manual-zh-mobile')
    assert flag.is_file()
    p.context.close()
    assert len(signals)==7 and set(signals)=={'{}'},len(signals)
    assert not unexpected,unexpected
    assert not errors,errors
    blocked.assert_not_called()
    with store.db() as c:assert store.chapter(c,b,1)['body']=='天刚亮，第一条船靠了岸。'
    flag.unlink()
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        seen=list(pool.map(lambda i:service.api('feedbackOnce',{},bool(i%2))['show'],range(30)))
    assert sum(seen)==1
    print('PASS early manual open, 30 concurrent claims, no external requests, no manuscript data')
if __name__=='__main__':
    with ExitStack() as stack:
        folder=Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        pw=stack.enter_context(sync_playwright())
        check(stack,folder,pw)
