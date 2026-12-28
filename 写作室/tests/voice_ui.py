"""Run against synthetic articles and mocked AI. Optional --wav supplies real input for the offline transcriber."""
from author_tools import isolated_studio, ready, sync_playwright
from unittest.mock import patch
from pathlib import Path
import argparse, json, time
from contextlib import ExitStack

def exercise(browser,server,url,phone,params):
    import voice_stt
    b=server.service.api('new',{'title':'雨天'})
    body='他很难过。\n\n列车开走了。🚂\n\n他很难过。'
    with server.store.db(True) as c:
        server.store.add(c,b,'车站',body)
    ctx=browser.new_context(viewport={'width':390,'height':844} if phone else {'width':1300,'height':860},has_touch=phone,is_mobile=phone, service_workers='block')
    ctx.add_init_script('localStorage.xjBook='+str(b))
    if phone:ctx.add_init_script('Object.defineProperty(window,"isSecureContext",{value:false})')
    page=ctx.new_page()
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.set_default_timeout(9200)
    click=page.tap if phone else page.click
    wait=page.wait_for_function
    def check():
        assert not errors,errors
        assert page.evaluate("""['panel','revPane'].every(id=>$(id).scrollWidth<=$(id).clientWidth+1)"""), page.evaluate("[$('panel').scrollWidth,$('revPane').scrollWidth,$('panel').clientWidth]")
    def shot(label):
        if params.out:
            page.screenshot(path=str(params.out/(('mobile-' if phone else 'desktop-')+label+'.png')))
    with ExitStack() as stack:
        stack.callback(ctx.close)
        stack.enter_context(patch.dict(server.engine.HOST,exe='test-cli'))
        turns=[]
        def fake(spec,prompt):
            assert '他很难过。' in prompt and '段号' in prompt
            turns.append(prompt)
            return json.dumps({'answer':'留下伞扣弹开的声音。','note':'他反复按着伞扣，咔哒，咔哒。'}),{}
        stack.enter_context(patch.object(server.model,'run',side_effect=fake))
        if not params.wav:
            stack.enter_context(patch.object(voice_stt,'availability',return_value=dict(available=True,engine='test',languages=['zh'],maxBytes=8388608,compressed=False)))
            def stt(raw,lang):
                assert raw[:4]==b'RIFF' and lang=='zh'
                return '这段再含蓄一点。'
            stack.enter_context(patch.object(voice_stt,'transcribe',side_effect=stt))
        page.goto(url)
        from shelf_actions import choose_book
        choose_book(page)
        ready(page)
        from shelf_actions import open_paragraph
        open_paragraph(page)
        for _ in range(2):click('[data-move=forward]')
        wait('()=>!turning && pass.index===2 && !!$("vFile") && !$("vFile").hidden')
        check()
        shot('note')
        page.fill('#revOpinion','开头不动')
        if phone:
            assert page.input_value('#vSource')=='keyboard'
            click('#vNote')
            assert '输入法' in page.inner_text('#vStatus')
        else:
            assert page.input_value('#vSource')=='local'
            click('#vNote')
            page.wait_for_selector('#vDone')
            click('[data-move=back]')
            assert page.evaluate('pass.index')==2
            click('#vAbort')
            assert page.input_value('#revOpinion')=='开头不动'
            click('#vNote')
            page.wait_for_selector('#vDone')
            page.wait_for_timeout(5500 if params.wav else 600)
            click('#vDone')
            wait('()=>!$("vNote").disabled',timeout=75000)
            print('Mic result',page.input_value('#revOpinion'),page.inner_text('#vStatus'),flush=True)
            assert page.input_value('#revOpinion').startswith('开头不动\n')
            click('#vUndo')
            assert page.input_value('#revOpinion')=='开头不动'
        with page.expect_file_chooser() as fc:click('#vFile')
        fc.value.set_files(params.wav if params.wav else {'name':'sample.wav','mimeType':'audio/wav','buffer':b'RIFFtest'})
        wait('()=>!$("vNote").disabled',timeout=90000)
        print('Upload',phone,page.input_value('#revOpinion'),page.inner_text('#vStatus'),flush=True)
        assert page.input_value('#revOpinion').startswith('开头不动\n')
        click('#vTalk')
        page.uncheck('#vRead')
        for query in ['这一句直白吗？','我要更含蓄一点，怎么写？']:
            page.fill('#vQuestion',query)
            click('#vSend')
            wait('()=>!$("vSend").disabled')
            assert not page.input_value('#vQuestion'),(page.inner_text('#vStatus'),errors)
        assert len(turns)==2 and '这一句直白吗？' in turns[-1]
        check()
        shot('chat')
        if not phone and not params.wav:
            # Exercise real UI playback and turn orchestration with a silent speech adapter.
            page.evaluate("""() => {
              window.spoken=[];
              speechSynthesis.speak=u=>{spoken.push(u.text);setTimeout(()=>u.onend?.(),150)}
            }""")
            page.once('dialog',lambda d:d.accept())
            click('#vLoop')
            page.wait_for_selector('#vDone')
            # The synthetic microphone alternates speech-like noise and silence.
            # No click on Finish. Silence must end the recording.
            wait("()=>spoken.length===1 || !voiceDesk.busy()")
            assert page.evaluate("spoken.length===1"),page.inner_text('#vStatus')
            page.wait_for_selector('#vDone')
            click('#vLoop')
            wait("()=>!voiceDesk.busy()")
            assert len(turns)==3 and '这段再含蓄一点' in turns[-1]
            print('PASS opt-in loop, silent playback adapter, auto-listen, manual cancel',flush=True)
        click('#vLog section:last-child button:first-child')
        assert '咔哒' in page.input_value('#revOpinion')
        click('[data-move=save]')
        wait('()=>!turning && C.notes.length===1')
        with server.store.db() as conn:
            ch=server.store.chapter(conn,b,1)
        assert ch['body']==body and ch['notes'][0]['start']==len(body[:body.rfind('他很难过。')].encode('utf-16-le'))//2 and ch['notes'][0]['voice'],ch
        if page.evaluate('dlg.open'):click('#dialog [data-act=close]')
        page.evaluate("body.setSelectionRange(0,4);acts.annotate()")
        wait('()=>!!$("vFile") && !$("vFile").hidden')
        assert '第 1 段' in page.inner_text('#noteEdit')
        if not phone:
            click('#vNote')
            page.wait_for_selector('#vDone')
            click('#dialog [data-act=close]')
            wait('()=>!voiceDesk.busy()')
        assert not errors,errors
        print('PASS','paired touch' if phone else 'desktop',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--out',type=Path)
    ap.add_argument('--wav',type=Path)
    params=ap.parse_args()
    args=['--no-proxy-server','--enable-unsafe-swiftshader','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']
    if params.wav:args.append('--use-file-for-fake-audio-capture='+str(params.wav.resolve()))
    import tempfile, wave, random
    with tempfile.TemporaryDirectory() as folder,isolated_studio() as (server,desk,paired),sync_playwright() as pw:
        if not params.wav:
            capture=Path(folder)/'silence-test.wav'
            with wave.open(str(capture),'wb') as audio:
                audio.setparams((1,2,44100,0,'NONE','NONE'))
                audio.writeframes(random.Random(18).randbytes(2*44100)+bytes(4*44100))
            args.append('--use-file-for-fake-audio-capture='+str(capture))
        browser=pw.chromium.launch(channel='msedge',args=args)
        exercise(browser,server,desk,False,params)
        exercise(browser,server,paired,True,params)
        browser.close()
