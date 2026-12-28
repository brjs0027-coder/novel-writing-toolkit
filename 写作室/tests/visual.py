from pathlib import Path
from playwright.sync_api import sync_playwright
from os import environ
root=Path(__file__).resolve().parents[1]
url='http://127.0.0.1:18746/'
with sync_playwright() as pw:
 b=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
 p=b.new_page(viewport=dict(width=1460,height=924))
 errors=[]
 p.on('pageerror',lambda err:(print("JS",err),errors.append(err)))
 p.on('console',lambda r:print(r.type,r.text[:150]) if r.type=='error' else None)
 p.set_default_timeout(11000)
 p.goto(url)
 def snap(s):
    p.wait_for_timeout(480)
    p.screenshot(path=root/'docs'/(s+'.png'))
 p.wait_for_function("()=>live?.loaded() && live.frame().t>0 && $('actor').offsetHeight>130")
 snap('写作室')
 print(p.evaluate('''()=>[live.frame().backend,document.getElementById('body').value.length,document.body.scrollWidth,H.host.label]'''))
 p.click('#info [data-act=task]')
 p.wait_for_selector('#record details')
 snap('修订')
 p.keyboard.press('Escape')
 p.click('[data-act=plan]')
 snap('路线')
 p.keyboard.press('Escape')
 p.set_viewport_size(dict(width=390,height=844))
 snap('手机正文')
 p.click('#mobile [data-act=pal]')
 snap('手机搭档')
 for w,h in [(320,650),(390,844),(768,915),(1024,700),(1260,810),(1536,862)]:
    p.set_viewport_size(dict(width=w,height=h))
    if w<=960:p.click('#mobile [data-act=paper]')
    print(w,p.evaluate("()=>[document.body.scrollWidth,$('body').scrollWidth,$('body').clientWidth,$('pal').scrollHeight,$('pal').clientHeight]"))
 assert not errors
 b.close()

