"""Exercise the shipping edge-peek menu against a disposable, local writing room."""
from pathlib import Path
import os
import socket
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]


def test(page, url, mobile):
    errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.set_default_timeout(9000)
    page.goto(url)
    def wait(js):
        page.wait_for_function("()=>("+js+")")

    def parked():
        wait("edgePet.hidden&&!dlg.open&&$('actor').parentElement.id==='edgePet'")
        page.locator('#edgePet').wait_for()
        # Allow the actual slide to finish, including low refresh machines.
        page.evaluate("edgePet.hide()")
        assert page.evaluate("""()=>{
          const head=$('edgePet'), bounds=head.getBoundingClientRect()
          const x=Math.max(1,Math.min(innerWidth-1,bounds.x+bounds.width/2))
          const y=Math.max(1,Math.min(innerHeight-1,bounds.y+bounds.height/2))
          return document.elementFromPoint(x,y)===head &&
                 document.querySelectorAll('canvas').length===1 &&
                 getComputedStyle(head).clipPath.startsWith('ellipse(') &&
                 localStorage.xjHidePet!=='1' && !petPress
        }""")

    def tap(selector):
        if mobile:page.tap(selector)
        else:page.click(selector)

    def park_from_menu():
        if mobile:page.tap('#dock [data-act=theater]')
        else:page.click('#actor',button='right')
        wait("dlg.open&&!!$('stage')&&$('actor').parentElement.id==='scene'")
        tap('#dialog [data-act=togglePet]')
        parked()

    def restore():
        tap('#edgePet')
        wait("!edgePet.hidden&&$('actor').parentElement.id==='scene'")
        assert page.evaluate("!$('edgePet')&&!petPress&&document.querySelectorAll('canvas').length===1")

    wait("live&&live.loaded()&&live.frame().t>.1")
    park_from_menu()
    assert not page.evaluate("petPoint")
    restore()
    for edge in ['left','right','top','bottom']:
        # Existing free-position coordinates must survive even an orientation change.
        pos=page.evaluate("""edge=>{
          let x=innerWidth*.48,y=innerHeight*.57
          if(edge==='left')x=0
          if(edge==='right')x=innerWidth
          if(edge==='top')y=0
          if(edge==='bottom')y=innerHeight
          const r=$('scene').getBoundingClientRect()
          movePet(x-r.width/2,y-r.height/2)
          document.body.classList.toggle('dark',edge==='right')
          return petPoint
        }""",edge)
        # At the upper and lower edges the free character may cover the
        # ordinary shortcut. Enter via its own context menu there.
        page.click('#actor',button='right')
        wait("dlg.open&&!!$('stage')&&$('actor').parentElement.id==='scene'")
        tap('#dialog [data-act=togglePet]')
        parked()
        assert page.get_attribute('#edgePet','data-edge')==edge
        if edge=='left':
            page.evaluate("live.perform('rest',5,true)")
            wait("live.frame().eyeY===324")
            parked()
            page.evaluate("live.cancel()")
            wait("live.frame().eyeY===206")
            parked()
        if edge=='bottom':
            page.fill('#body','临时测试书稿，桌宠跟随作者写字。')
            wait("live.frame().desk===1&&live.frame().scene==='write'")
            parked()
            page.evaluate("body.setSelectionRange(0,4)")
            wait("live.frame().scene==='read'")
            parked()
            page.keyboard.press('ArrowRight')
        if edge=='right' and mobile:
            page.set_viewport_size(dict(width=844,height=390))
            wait("innerHeight===390")
            parked()
        await_scroll=page.evaluate("window.scrollY")
        restore()
        assert page.evaluate("window.scrollY")==await_scroll
        assert page.evaluate("petPoint")==pos
        if mobile:page.set_viewport_size(dict(width=390,height=844))
    page.evaluate("acts.petHome()")
    assert page.evaluate("""async()=>{
      const a=edgePet.hide()
      await new Promise(r=>setTimeout(r,100))
      const b=edgePet.restore()
      return [await a,await b,edgePet.hidden]
    }""")==[False,True,False]
    page.emulate_media(reduced_motion='reduce')
    park_from_menu()
    restore()
    # The persistent opt-out must remove the edge button too.
    park_from_menu()
    tap('[data-act=more]')
    tap('#dialog [data-act=petConfig]')
    page.locator('#petOnPage').uncheck()
    wait("!$('edgePet')&&!$('actor').offsetWidth&&document.body.classList.contains('noPet')")
    assert page.evaluate("localStorage.xjHidePet==='1'")
    page.locator('#petOnPage').check()
    page.keyboard.press('Escape')
    wait("!edgePet.hidden&&$('actor').parentElement.id==='scene'&&$('actor').offsetWidth>0")
    assert not errors,errors
    print('PASS', 'mobile touch' if mobile else 'desktop',
          'menu, four edges, wake, write, read, reversal, reduced motion and opt-out')


def run():
    with tempfile.TemporaryDirectory() as folder:
        with socket.socket() as sock:
            sock.bind(('127.0.0.1',0))
            port=sock.getsockname()[1]
        proc=subprocess.Popen([sys.executable,'-B','start.py','--port',str(port),'--silent',
                               '--deploy','codex'],cwd=ROOT,env=dict(os.environ,XINGJIAN_DATA=folder))
        try:
            for _ in range(100):
                assert proc.poll() is None, 'disposable service failed'
                if (Path(folder)/'books.db').is_file():
                    try:
                        with socket.create_connection(('127.0.0.1',port),.15):
                            break
                    except OSError:pass
                time.sleep(.1)
            else:raise AssertionError('service did not start')
            with sync_playwright() as pw:
                b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
                for mobile in (False,True):
                    page=b.new_page(viewport=dict(width=390 if mobile else 1120,height=844 if mobile else 725),
                                    is_mobile=mobile,has_touch=mobile)
                    test(page,f'http://127.0.0.1:{port}/',mobile)
                    page.close()
                b.close()
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait()


if __name__=='__main__':
    run()
