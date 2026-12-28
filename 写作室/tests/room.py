"""Check the writing room against a temporary local library with no model calls."""
from pathlib import Path
import tempfile,subprocess,os,socket,sys,time
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
def run(pw,folder):
    b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
    p=b.new_page(viewport={'width':1340,'height':820})
    errors=[]
    p.on('pageerror',lambda e: errors.append(str(e)))
    p.set_default_timeout(10500)
    p.goto('http://127.0.0.1:19153/')
    from shelf_actions import choose_book
    choose_book(p)
    def wait(test): p.wait_for_function("()=>("+test+")")
    def hit(k): p.locator('[data-act='+k+']:visible').first.click()
    wait("live && live.loaded() && !!C")
    def check():
        assert p.evaluate("""()=>{
          const a=$('actor'),r=a.getBoundingClientRect()
          return document.querySelectorAll('canvas').length===1&&live.actor==='GPT'&&
            !document.querySelector('[data-act=actor],[data-act=together],[data-act=wardrobe]')&&
            (r.width>42&&r.height>51&&r.top>=-1&&r.left>=-1&&r.bottom<=innerHeight+1&&r.right<=innerWidth+1&&
             document.body.scrollWidth<=innerWidth)
        }"""),p.evaluate("[$('actor').getBoundingClientRect().toJSON(), document.body.scrollWidth]")
    for _ in range(2):
        p.reload()
        from shelf_actions import choose_book
        choose_book(p)
        wait("live && live.loaded() && !!C && live.frame().t>.23")
        check()
        assert p.evaluate("""()=>{
          const g=$('actor').getContext('2d')
          const a=g.getImageData(0,0,512,576).data
          let n=0
          for(let i=3;i<a.length;i+=4)if(a[i]>100)n++
          return n>47000&&n<170000&&!a[3]&&!a[a.length-1]
        }""")
    p.click('#actor');wait("live.frame().scene==='pet'")
    a=p.locator('#actor')
    r=a.bounding_box()
    p.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2)
    p.mouse.down();p.mouse.move(655,392,steps=10)
    wait("live.frame().scene==='drag' && !!petPoint")
    p.mouse.up()
    wait("live.frame().scene!=='drag'")
    r=a.bounding_box()
    assert abs(r['x']+r['width']/2-655)<3 and abs(r['y']+r['height']/2-392)<3,r
    p.reload()
    from shelf_actions import choose_book
    choose_book(p)
    wait("live && live.loaded() && !!petPoint");check()
    p.set_viewport_size({'width':320,'height':650});check()
    hit('petHome');wait("!petPoint");check()
    p.click('#actor',button='right');wait("dlg.open && !!$('stage')")
    for pose in ['idle','write','read','snack','rest','cheer','pet']:
        p.click('[data-act=pose][data-v='+pose+']')
        wait("live.frame().scene==='{}'".format(pose))
    p.locator('[data-act=petScale]').last.click()
    assert p.evaluate("petScale===1.1")
    hit('petReset');p.click('#petPause')
    t=p.evaluate("live.frame().t")
    p.wait_for_timeout(280)
    assert t==p.evaluate("live.frame().t")
    p.click('#petPause');p.keyboard.press('Escape')
    wait("!dlg.open && !preview && live.frame().scene==='idle'");check()
    for tab in ['shelf','paper','pal','paper']:
        p.locator('#mobile [data-act='+tab+']').click()
        check()
    hit('focus');check();hit('focus')
    for w,h in [(390,426),(320,650),(390,844),(768,915),(1024,700),(1260,810),(1536,862)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.wait_for_timeout(120)
        check()

    # Exercise the two switches independently. The menu must remain reachable
    # when the page pet and the task-window pet are both invisible.
    marker=Path(folder)/'pet.disabled'
    def options(page_on,desk_on):
        hit('more');hit('petConfig')
        p.locator('#petOnDesk:enabled').wait_for()
        assert p.locator('#petOnPage').is_checked()==page_on
        assert p.locator('#petOnDesk').is_checked()==desk_on
        assert p.evaluate("api('pet').then(x=>!x.disabled)")==desk_on
        assert marker.exists()==(not desk_on)
    def desktop_switch(disabled):
        with p.expect_response('**/api/petToggle') as pending:
            p.locator('#petOnDesk').click()
        response=pending.value
        assert response.request.method=='POST' and response.request.post_data_json['disabled'] is disabled
        assert response.ok and response.json()=={'disabled':disabled}
        p.locator('#petOnDesk:enabled').wait_for()
        assert p.locator('#petOnDesk').is_checked()==(not disabled)
        assert marker.exists()==disabled
    options(True,True)
    desktop_switch(True)
    assert p.locator('#petOnPage').is_checked() and p.locator('#dock').is_visible()
    p.reload()
    from shelf_actions import choose_book
    choose_book(p)
    wait("live && live.loaded() && !!C && H.local")
    options(True,False)
    p.locator('#petOnPage').uncheck()
    p.locator('#dock').wait_for(state='hidden')
    desktop_switch(False)
    assert not p.locator('#petOnPage').is_checked()
    p.reload()
    from shelf_actions import choose_book
    choose_book(p)
    wait("live && !!C && H.local")
    assert p.locator('#dock').is_hidden() and p.locator('#actor').is_hidden()
    p.click('#deskActions [data-act=progress]')
    p.locator('#info [data-act=task]').first.click()
    wait("dlg.open && !!$('taskPet') && $('record')?.childElementCount")
    assert p.locator('#taskPet').is_hidden() and p.locator('#actor').is_hidden()
    p.keyboard.press('Escape');wait("!dlg.open")
    options(False,True)
    p.locator('#petOnPage').check()
    p.locator('dialog [data-act=close]').first.click()
    wait("!dlg.open && live.loaded() && $('dock').offsetHeight>0");check()
    p.reload()
    from shelf_actions import choose_book
    choose_book(p)
    wait("live && live.loaded() && !!C && live.frame().t>.1");check()
    assert 'disabled' not in p.evaluate("api('pet')") and not marker.exists()
    print('PASS independent pet switches, desktop API, persisted visibility, hidden task pet and menu recovery')

    p.fill('#body','这里是临时书库。')
    wait("live.frame().scene==='write'&&live.frame().desk===1")
    p.locator('#body').evaluate("el=>el.setSelectionRange(0,3)")
    wait("live.frame().scene==='read' && live.frame().desk===1")
    p.keyboard.press('ArrowRight')
    wait("live.frame().scene==='idle' && live.frame().desk===0")
    p.click('#deskActions [data-act=progress]')
    p.locator('#info [data-act=task]').first.click()
    wait("$('actor').parentElement.id==='taskPet' && live.frame().desk===1 && live.frame().scene==='read'")
    p.keyboard.press('Escape');wait("$('actor').parentElement.id==='scene'")
    check()
    u=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
    u.on('pageerror',lambda e:errors.append(str(e)))
    u.goto('http://127.0.0.1:19153/')
    from shelf_actions import choose_book
    choose_book(u)
    u.wait_for_function("()=>live && live.loaded() && live.frame().t>.1")
    u.tap('#actor')
    u.wait_for_function("()=>live.frame().scene==='pet'")
    r=u.locator('#actor').bounding_box()
    touch=u.context.new_cdp_session(u)
    touch.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':r['x']+r['width']/2,'y':r['y']+r['height']/2}]})
    u.wait_for_timeout(705)
    touch.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
    u.wait_for_function("()=>dlg.open && !!$('stage')")
    u.tap('[data-act=pose][data-v=write]')
    u.wait_for_function("()=>live.frame().scene==='write' && live.frame().desk===1")
    u.tap('dialog [data-act=close]')
    u.wait_for_function("()=>!dlg.open && live.frame().scene==='idle' && live.frame().desk===0")
    print('PASS active task window, touch emulation tap, long press and menu on mobile')
    assert not errors,errors
    print('PASS single transparent pet, cold start, tap, drag + restore + resize, menu, pause, focus, viewport, typing, selection and desk exit')
    b.close()
if __name__=='__main__':
    work=root.parent/'work'
    with tempfile.TemporaryDirectory(dir=work if work.exists() else root,ignore_cleanup_errors=True) as d:
        proc=subprocess.Popen([sys.executable,'-X','utf8','start.py','--port','19153','--silent','--deploy','ollama','--model','gpt-oss:integration-test'],cwd=root,env=dict(os.environ,XINGJIAN_DATA=d))
        try:
            for _ in range(50):
                if proc.poll() is not None:break
                if not (Path(d)/'books.db').is_file():
                    time.sleep(.1);continue
                try:
                    with socket.create_connection(('127.0.0.1',19153),.15):break
                except OSError:time.sleep(.1)
            assert proc.poll() is None and (Path(d)/'books.db').is_file(), 'temporary writing room failed to start'
            with sync_playwright() as pw:run(pw,d)
        finally:
            proc.terminate();proc.wait()
