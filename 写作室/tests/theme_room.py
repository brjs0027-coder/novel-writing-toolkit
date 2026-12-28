"""Theme previews, on-device override and a second browser following the deployment."""
from pathlib import Path
import os,sys,socket,time,subprocess,tempfile
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
out=root.parent/'outputs'
url='http://127.0.0.1:19179/'
def check(pw):
    b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
    errors=[]
    def page(w,h):
        p=b.new_page(viewport={'width':w,'height':h})
        p.set_default_timeout(10000)
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(url)
        wait(p)
        return p
    def wait(p):p.wait_for_function("()=>live && live.loaded() && !!C && live.frame().t>.06")
    def snap(p,name):
        p.wait_for_timeout(230)
        if '--save' in sys.argv:
            out.mkdir(exist_ok=True)
            p.screenshot(path=out/(name+'.png'))
    def selected(p,name):
        assert p.get_attribute('body','data-theme')==name,(p.get_attribute('body','data-theme'),name)
        assert p.evaluate('document.body.scrollWidth<=innerWidth')
    p=page(1440,922)
    selected(p,'ayan')
    snap(p,'room-day')
    p.click('#themes')
    p.click('[data-scheme=cute]')
    snap(p,'room-preferences')
    p.keyboard.press('Escape')
    p.wait_for_function("()=>document.body.dataset.theme==='ayan'")
    p.click('#themes');p.click('[data-scheme=cute]');p.click('#themeHere')
    p.reload();wait(p);selected(p,'cute')
    snap(p,'room-cute')
    p.click('[data-act=theater]')
    snap(p,'room-pet')
    for pct in (175,65,175,100):
        p.locator('#petZoom').fill(str(pct))
        assert p.locator('#petSize').inner_text()==str(pct)+'%'
        assert p.locator('#actor').is_visible() and p.locator('#dialog').bounding_box()['width']<=313 and p.locator('#stage #actor').count()==0
    print('PASS live pet zoom 175-65-175-100')
    p.click('#dialog [data-act=togglePet]')
    p.wait_for_function("()=>edgePet.hidden && $('edgePet').contains($('actor')) && !dlg.open")
    p.evaluate("()=>edgePet.hide()")
    assert p.locator('#edgePet').get_attribute('data-edge') in ['left','right','top','bottom']
    p.click('#edgePet')
    p.wait_for_function("()=>!edgePet.hidden && $('actor').parentElement.id==='scene' && $('actor').offsetHeight>0")
    print('PASS local preset, Escape rollback, reload and visibility',flush=True)
    p.click('#themes');p.click('[data-scheme=violet]');p.click('#themeAll')
    p.wait_for_function("()=>!dlg.open")
    selected(p,'violet')
    mobile=page(390,844)
    selected(mobile,'violet')
    mobile.click('#themes');mobile.click('[data-scheme=cute]');mobile.click('#themeHere')
    mobile.wait_for_function("()=>!$('toast').textContent")
    snap(mobile,'room-phone')
    mobile.click('#mobile [data-act=pal]')
    snap(mobile,'room-phone-tools')
    mobile.click('#mobile [data-act=paper]')
    mobile.click('#themes')
    snap(mobile,'room-phone-themes')
    mobile.click('#followTheme')
    selected(mobile,'violet')
    p.click('#themes')
    p.locator('#colorInk').evaluate("e=>{e.value='#326661';e.dispatchEvent(new Event('input'))}")
    p.select_option('#adorn','none')
    p.click('#night')
    p.click('#themeHere')
    p.reload();wait(p);selected(p,'custom')
    assert p.evaluate("document.body.classList.contains('dark') && getComputedStyle(document.body).getPropertyValue('--rose')==='#326661'")
    snap(p,'room-custom')
    p.click('#themes');p.click('[data-scheme=classic]');p.click('#night');p.click('#themeHere')
    selected(p,'classic')
    snap(p,'room-classic')
    print('PASS deployment, second browser, local override, follow, night and custom colours',flush=True)
    for w,h in [(320,650),(390,760),(680,900),(975,705),(1120,675),(1260,840),(1540,940)]:
        p.set_viewport_size(dict(width=w,height=h))
        p.wait_for_timeout(150)
        r=p.evaluate("""()=>['bar','reading','mobile','meter','pal','library'].map(x=>[x,$(x).scrollWidth-$(x).clientWidth]).filter(a=>a[1]>3)""")
        assert not r,(w,r)
        p.click('#themes')
        assert p.evaluate("$('panel').scrollWidth<=$('panel').clientWidth+2")
        p.click('[data-scheme=cute]');p.click('#themeHere')
        selected(p,'cute')
    assert not errors,errors
    b.close()
    print('PASS 7 window sizes',flush=True)
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        proc=subprocess.Popen([sys.executable,'-X','utf8','start.py','--port','19179','--silent','--deploy','codex'],cwd=root,env=dict(os.environ,XINGJIAN_DATA=d,USERPROFILE=d,HOME=d,XINGJIAN_TOOLKIT=str(Path(d)/'empty')))
        try:
            for _ in range(55):
                if proc.poll() is not None:raise RuntimeError('service failed')
                try:
                    with socket.create_connection(('127.0.0.1',19179),.1):break
                except OSError:time.sleep(.1)
            with sync_playwright() as pw:check(pw)
        finally:proc.terminate();proc.wait()
