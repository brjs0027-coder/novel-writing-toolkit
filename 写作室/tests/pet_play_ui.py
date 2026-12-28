"""Exercise the actual game UI over isolated loopback. No model, external assets or user profile."""
import sys,os,threading,tempfile,time,secrets
from pathlib import Path
from unittest.mock import patch
from contextlib import ExitStack
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))

def play(stack,folder,out):
    pw=stack.enter_context(sync_playwright())
    browser=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
    stack.callback(browser.close)
    stack.enter_context(patch.dict(os.environ,XINGJIAN_DATA=str(folder),XINGJIAN_TOOLKIT=str(folder/'empty'),HOME=str(folder),USERPROFILE=str(folder)))
    import model,start,engine,store,deployment
    assert store.DB.parent==model.HOME==folder
    stack.enter_context(patch.object(model,'run',side_effect=AssertionError('No inference')))
    deployment.STANDARD=False
    store.init()
    with store.db(True) as c:
        b=store.create(c,'蓝白信纸')
        store.add(c,b,'茶杯','保留原稿。')
    def listen(address):
        server=start.ThreadingHTTPServer((address,0),start.Handler)
        stack.callback(server.server_close)
        thread=threading.Thread(target=server.serve_forever,args=(.05,),daemon=True)
        thread.start()
        stack.callback(thread.join,3)
        stack.callback(server.shutdown)
        return server
    start.main=listen('127.0.0.1')
    start.LAN=listen('127.0.0.2')
    start.PAIR=secrets.token_urlsafe(24)
    start.EXPIRES=time.time()+300
    errors=[]
    def page(host,actor,phone=False):
        engine.HOST=dict(host=host,actor=actor,model='',label=actor,exe=None)
        p=browser.new_page(viewport={'width':320 if phone else 1366,'height':680 if phone else 829},
                           has_touch=phone,is_mobile=phone,service_workers='block')
        p.set_default_timeout(8000)
        p.on('pageerror',lambda e: errors.append(str(e)))
        p.goto('http://%s:%d/#%s'%(*(start.LAN if phone else start.main).server_address,start.PAIR if phone else ''))
        from shelf_actions import choose_book
        choose_book(p)
        p.wait_for_function('()=>!!C && !!live && live.loaded() && !!acts.petPlay')
        assert p.evaluate('live.actor')==actor
        return p
    def open_game(p):
        p.click('#actor',button='right')
        p.click('[data-act=petPlay]')
        p.wait_for_selector('#playBoard')
        assert p.locator('#playBuddy #actor').count()==1
    def snap(p,stem):
        if out:
            p.locator('#dialog').screenshot(path=out/(stem+'.png'),animations='disabled')
    def fits(p):
        assert p.evaluate("""()=>['dialog','panel','petPlay','playField'].every(n=>$(n).scrollWidth<=$(n).clientWidth+1)""")
    p=page('codex','GPT')
    p.click('#actor',button='right')
    snap(p,'网页桌宠菜单')
    p.click('[data-act=petPlay]')
    assert p.get_attribute('#petPlay','data-kind')=='0'
    fits(p)
    snap(p,'白龙拾晶')
    # Drive the browser's real animation callback with a deterministic clock. Do not
    # expose any production testing hooks. The regular UI still handles every input.
    def finish(p,mode):
        result=p.evaluate("""mode=>{
            const request=requestAnimationFrame,cancel=cancelAnimationFrame,rng=Math.random
            const slot=n=>document.querySelector('[data-slot="'+n+'"]')
            const score=()=>Number($('playStat0').textContent)
            const game=$('petPlay')
            const check=(ok,why)=>{if(!ok)throw Error(why)}
            const key=k=>$('playBoard').dispatchEvent(new KeyboardEvent('keydown',{key:k,bubbles:true}))
            try{
                let callback=null,now=performance.now()
                window.requestAnimationFrame=cb=>{callback=cb;return 777}
                window.cancelAnimationFrame=()=>{callback=null}
                if(mode!==2)Math.random=()=>.5
                function step(ms){
                    const run=callback;callback=null
                    check(run,'Missing next frame')
                    run(now+=ms)
                }
                function watch(){
                    for(let i=0;slot(2).disabled&&i<110;i++)step(76)
                    check(!slot(2).disabled,'Did not enter answer phase')
                }
                $('playToggle').click()
                if(mode===1){
                    watch()
                    key('3')
                    check(score()===10,'Number key')
                    $('playAgain').click()
                    watch()
                    check(score()===0&&$('playAgain').disabled,'Replay resets partial credit')
                    slot(3).click()
                    watch()
                    check(score()===0,'Penalty clamps at zero')
                    for(let round=1;round<=5;round++){
                        if(round>1)watch()
                        for(let i=0;i<round+2;i++)slot(2).click()
                        if(round===1)check(score()===32,'Third hit awards streak bonus')
                    }
                    while(game.dataset.play==='play')step(75)
                }else{
                    for(let i=0;i<85&&game.dataset.play==='play';i++){
                        step(400)
                        if(mode===2&&game.dataset.play==='play'){
                            if(i===4){
                                const prev=score()
                                document.querySelector('[data-item=ink]').click()
                                check(score()===prev-5&&$('playStat1').textContent==='0','Ink')
                            }else document.querySelector('[data-item=star]')?.click()
                        }
                    }
                }
                check(game.dataset.play==='done','Game completion')
                check($('playMedals').textContent==='★★★','Medals')
                check(score()>250&&Number($('playStat2').textContent)===score(),'Best score')
                return score()
            }finally{
                window.requestAnimationFrame=request
                window.cancelAnimationFrame=cancel
                Math.random=rng
            }
        }""",mode)
        print('PASS',mode,result,'points')
        return result

    p.click('#playToggle')
    p.keyboard.down('ArrowRight')
    p.wait_for_timeout(180)
    p.keyboard.up('ArrowRight')
    p.click('#playToggle')
    assert p.get_attribute('#petPlay','data-play')=='pause'
    p.click('#playToggle')
    p.evaluate("window.dispatchEvent(new Event('blur'))")
    assert p.get_attribute('#petPlay','data-play')=='pause'
    p.click('#playRestart')
    assert p.get_attribute('#petPlay','data-play')=='play'
    p.keyboard.press('Escape')
    assert p.locator('#scene #actor').count()==1
    open_game(p)
    score=finish(p,0)
    p.click('[data-game="2"]')
    assert p.evaluate('live.actor')=='GPT' and p.inner_text('#playStat2')=='0'
    p.keyboard.press('Escape')
    p.reload()
    from shelf_actions import choose_book
    choose_book(p)
    p.wait_for_function('()=>!!live && live.loaded()')
    open_game(p)
    assert int(p.inner_text('#playStat2'))==score
    p.close()

    p=page('claude','Claude')
    open_game(p)
    assert p.get_attribute('#petPlay','data-kind')=='1'
    snap(p,'大小姐的茶会')
    finish(p,1)
    p.close()

    p=page('antigravity','Gemini',True)
    box=p.locator('#actor').bounding_box()
    client=p.context.new_cdp_session(p)
    client.send('Input.dispatchTouchEvent',dict(type='touchStart',touchPoints=[dict(x=box['x']+box['width']/2,y=box['y']+box['height']/2)]))
    p.wait_for_timeout(680)
    client.send('Input.dispatchTouchEvent',dict(type='touchEnd',touchPoints=[]))
    p.tap('[data-act=petPlay]')
    assert p.get_attribute('#petPlay','data-kind')=='2'
    fits(p)
    snap(p,'猫爪追星')
    p.tap('#playToggle')
    p.tap('[data-item=star]')
    assert int(p.inner_text('#playStat0'))==10
    p.tap('[data-game="1"]')
    fits(p)
    p.tap('[data-game="2"]')
    finish(p,2)
    p.keyboard.press('Escape')
    for lang,name in [('en','Star paws'),('ja','星あつめ')]:
        p.select_option('#languageSwitch select',lang)
        open_game(p)
        assert p.inner_text('[data-game="2"]')==name
        for mode in range(3):
            p.tap('[data-game="%d"]'%mode)
            fits(p)
        p.keyboard.press('Escape')
    p.close()
    p=page('local','Local')
    open_game(p)
    assert p.get_attribute('#petPlay','data-kind')=='0'
    p.click('#playToggle')
    p.keyboard.press('Escape')
    assert p.locator('#scene #actor').count()==1
    p.close()
    with store.db() as c:
        ch=store.chapter(c,b,1)
        assert (ch['body'],ch['notes'],ch['rev'])==('保留原稿。',[],0)
        assert c.execute('SELECT COUNT(*) FROM jobs').fetchone()[0]==0
    assert not errors,errors
    model.run.assert_not_called()
    print('PASS menu, long press, touch, keyboard, replay, pause, narrow viewport, three languages, persistence')

if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else None
    if out:out.mkdir(exist_ok=True,parents=True)
    with ExitStack() as stack:
        play(stack,Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve(),out)
