"""Two-edition reading and adoption on a disposable local manuscript only."""
from pathlib import Path
import os
import socket
import subprocess
import sys
import tempfile
import time
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
ORIGINAL="雨下了一整夜。\n\n同一句。\n小船进了港。\n同一句。\n尾页\n"
REVISED="雨停了。\n\n同一句。\n小船进了港。\n尾页\n"
OTHER="雨下了一整夜。\n\n同一句。\n小船离了港。\n同一句。\n尾页\n"


def test(page,url,mobile,folder):
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_default_timeout(11000)
    page.goto(url)
    from shelf_actions import choose_book
    choose_book(page)
    def wait(js):
        page.wait_for_function("()=>("+js+")")
    def hit(selector):
        if mobile:page.tap(selector)
        else:page.click(selector)
    wait("live&&live.loaded()&&C&&window.paraDiff")
    assert page.evaluate("""()=>{
      const marker='<img src=x onerror=alert(2)>'
      const box=document.createElement('div')
      box.innerHTML=paraDiff('晴天',marker)
      return !box.querySelector('img') && box.textContent.includes(marker)
    }""")
    assert page.evaluate("([a,b])=>paraChanges(a,b)",[ORIGINAL,REVISED])==[
        dict(i=0,j=0,left='雨下了一整夜。',right='雨停了。',kind='change'),
        dict(i=4,j=4,left='同一句。',right=None,kind='remove')]
    assert page.evaluate("""()=>{
      const a=Array.from({length:9000},(_,i)=>'段落'+i)
      const b=a.slice()
      b[20]='改这里';b.splice(8801,0,'追加')
      return paraChanges(a.join('\\n'),b.join('\\n')).map(x=>[x.i,x.kind])
    }""")==[[20,'change'],[8801,'add']]
    assert page.evaluate("paraChanges('a\\r\\n\\r\\nb','a\\nb')[0].left===''")
    assert page.evaluate("""()=>{
      const edge='风'.repeat(120000),box=document.createElement('div')
      box.innerHTML=paraDiff(edge+'甲'+edge, edge+'乙'+edge)
      return box.querySelector('del').textContent==='甲'&&box.querySelector('ins').textContent==='乙'
    }""")
    # Make a new book without any previous version.
    page.evaluate("""async original=>{
        const id=await api('new',{title:'临时稿',body:'临时章'})
        await goBook(id)
        return true
    }""",ORIGINAL)
    def compare():
        hit('[data-act=compare]')
        wait("!dlg.open && $('cmSource') && !$('cmNotice').textContent.includes('正在读取')")
    def close():
        hit('#authorTools [data-act=manuscript]')
        wait('!dlg.open')
    compare()
    assert page.locator('#cmStart').is_visible()
    assert not page.locator('#cmInput,#cmPaste,#cmImport').count()
    assert page.locator('#cmGetDraft button').is_visible()
    close()
    page.evaluate("""async value=>{
       body.value=value
       C.notes=[{quote:'同一句。',note:'对照重复段'}]
       dirtyChange();await flush()
    }""",ORIGINAL)
    page.fill('#body',REVISED)
    compare()
    # Select the exact earlier edition even when a review baseline exists.
    version=page.evaluate("""async source=>{
      const vs=await api('history')
      for(const v of vs)if((await api('past',{id:v.id})).body===source)return String(v.id)
    }""",ORIGINAL)
    assert version
    hit('#cmPast summary')
    page.select_option('#cmSource',version)
    wait("$('cmRows').querySelectorAll('.cm-pair').length===7")
    assert not page.is_checked('#cmOnly')
    hit('#cmOnly')
    wait("$('cmRows').querySelectorAll('.cm-pair').length===2")
    assert page.evaluate("""()=> {
       const cells=document.querySelectorAll('#cmRows .cm-pair:first-child .cm-cell')
       const a=cells[0].getBoundingClientRect(),b=cells[1].getBoundingClientRect()
       return {stacked:b.y>=a.bottom-1,fits:$('deskBody').scrollWidth<=$('deskBody').clientWidth+1}
    }""")==dict(stacked=False,fits=True)
    assert page.locator('#cmRows del').count() and page.locator('#cmRows ins').count()
    hit('#cmOnly')
    assert page.locator('#cmRows .cm-pair').count()==7
    hit('#cmOnly')
    hit('.cm-remove [data-choice=left]')
    wait("$('cmRows').querySelectorAll('.cm-pair').length===1")
    assert page.evaluate('C.body')==ORIGINAL.replace('雨下了一整夜。','雨停了。')
    hit('.cm-change [data-choice=left]')
    wait("!$('cmRows').querySelector('.cm-pair')")
    assert page.evaluate('C.body')==ORIGINAL
    assert page.evaluate("C.notes[0].note")=='对照重复段'
    hit('#cmUndo')
    wait("$('cmRows').querySelectorAll('.cm-pair').length===1")
    assert page.evaluate('C.body')==ORIGINAL.replace('雨下了一整夜。','雨停了。')
    hit('.cm-change [data-note]')
    assert page.locator('.cm-editor #vNote').is_visible()
    page.locator('.cm-editor label textarea').first.fill('雨下了一整夜。')
    page.locator('.cm-editor label textarea').last.fill('留着这场雨。')
    hit('.cm-editor .primary')
    wait("C.notes.length===2 && !$('cmRows').querySelector('.cm-editor')")
    assert page.evaluate('C.body')==ORIGINAL
    assert page.evaluate("C.notes[1].quote")==ORIGINAL.splitlines()[0]
    assert page.evaluate("api('chapter').then(x=>x.body===C.body&&x.notes[0].note==='对照重复段')")
    assert page.evaluate("api('history').then(v=>v.length>=4)")
    close()
    assert not errors,errors
    print('PASS', 'mobile touch' if mobile else 'desktop',
          'automatic pairing, no import controls, duplicate paragraphs, preserved whitespace, historical recovery, annotations and undo')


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
                    test(page,f'http://127.0.0.1:{port}/',mobile,folder)
                    page.close()
                b.close()
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait()


if __name__=='__main__':
    run()


