"""Browser integration against a real, temporary DB and an isolated model boundary."""
import argparse,json
from pathlib import Path
from unittest.mock import patch
from author_tools import isolated_studio,sync_playwright,ready
from shelf_actions import choose_book, open_paragraph

def exercise(s,pc,lan,browser,lang,phone,shots,scale):
    cn=lang=='zh'
    en=lang=='en'
    story=dict(
     zh=['夏天的回信','第二次见面','八月最后一天，楼下卖西瓜的小摊撤了。林夏收晾衣绳的时候，听见有人敲门。','从猫眼望出去，她一眼就认出了他。陈屿还穿着两个人吵架那天的旧衬衫。','“你要不要先坐下，喝杯茶？”林夏问。','他没动。楼道里那盏声控灯暗下去，又因为一声咳嗽亮了起来。','“我来还你的信。”他说。','林夏这才看见他手里捏着的牛皮纸信封。右下角的那朵雏菊，已经被汗水洇成一小片海。','“请问，你能不能等一下？”她喊住他。','他背对着她，手指扣紧了栏杆。'],
     ja=['夏の返事','再会','八月最後の日、下の通りからスイカの屋台が消えた。夏帆が物干しのロープを外していると、ドアをたたく音がした。','すぐに彼だとわかった。あの日、二人でけんかしたときと同じ、くたびれたシャツ。','「よかったら、お茶でも飲みませんか？」夏帆は言った。','彼は動かなかった。廊下の明かりが消え、ひとつ咳をしたらまたついた。','「手紙を返しに来たんだ」','彼の手には茶色の封筒があった。隅に描いた青いひなぎくが、汗で海のようににじんでいる。','「少し待っていただけませんか？」彼女は呼び止めた。','彼は背を向けたまま、手すりを強く握った。'],
     en=['A Letter in August','Back at the Door','The fruit stand was gone. Someone knocked.','It was the same faded shirt he wore the day they fought.','“Would you like some tea?” she asked.','He did not move. The hall light flickered.','“I came to return your letter.”','The blue daisy had bled into the paper.','“Could you wait here, please?” she called.','He tightened his grip on the rail.'])[lang]
    title,name,*lines=story
    if cn:
        q='你要不要先坐下，喝杯茶？';r='你还来干什么？';q2='请问，你能不能等一下？';r2='站住！'
        ask='刚吵完架，她还会这么客气吗？';answer='她还在气头上。让她堵在门口，先问一句，别急着请他进来。';note='删掉寒暄，让她先质问。';rule='争吵之后，用短句和反问保留两个人之间的距离。';reason='两次争执，你都删掉了客套话。';own='她生气时，不解释，只说短句。'
        titles=['蓝色的雏菊','空白的邮戳','最后一班渡船','八月的尾声']
        caption='对白的停顿'
    elif en:
        q='Would you like some tea?';r='What are you doing here?';q2='Could you wait here, please?';r2='Wait!'
        ask='Would she still be so polite after that fight?';answer='She is still angry. Let her block the doorway and ask a question.';note='Cut the greeting.';rule='Use short, guarded questions after a fight.';reason='Both edits replace a polite request.';own='She speaks in short sentences when angry.'
        titles=['The Blue Daisy','The Postmark','The Last Ferry','Late August'];caption='A pause in the conversation'
    else:
        q='よかったら、お茶でも飲みませんか？';r='何しに来たの？';q2='少し待っていただけませんか？';r2='待って！'
        ask='けんかしたばかりなのに、こんなに丁寧に話すかな？';answer='まだ怒っているはず。家に招くより、入り口に立ったまま問い返すほうが自然です。';note='あいさつを省いて、先に問い返す。';rule='けんかの後は、短い問いかけで二人の距離を残す。';reason='二つの場面で、丁寧な言い回しを省いています。';own='彼女は怒ると、説明せずに短く言い切る。'
        titles=['青いひなぎく','消印のない手紙','最終の渡し船','八月の終わり'];caption='せりふの間'
    src='\n\n'.join(lines)
    with s.store.db(True) as c:
        b=s.store.create(c,title)
        s.store.add(c,b,name,src)
        for t in titles:s.store.add(c,b,t,'…')
    k=s.service.api('skillSave',dict(name='pace-'+str(b),title=caption,description=own,text=own,language=lang))
    second={'zh':'人物口吻检查','ja':'登場人物の口調','en':'Character voice'}[lang]
    k2=s.service.api('skillSave',dict(name='voice-'+str(b),title=second,description=rule,text=rule,language=lang))
    spoken={'zh':'这俩人刚吵完架，哪能这么客气？把这句话改得冲一点。','ja':'さっきけんかしたばかりだよね？　もっととげのある言い方にして。','en':'They just had a fight. Make it sound a little sharper.'}[lang]
    later={'zh':'让他在门外多站一会儿，别马上接话。','ja':'すぐには答えず、もう少し玄関の外に立たせて。','en':'Let him wait on the doorstep a little longer before he answers.'}[lang]
    calls=[]
    def reply(spec,prompt):
        if '你在写作室中为作者判断' in prompt:return json.dumps(dict(action='talk',skills=[])),{}
        calls.append(prompt)
        deeper='改稿依据' in prompt
        return json.dumps(dict(answer=reason,habit=rule,why=reason) if deeper else dict(answer=answer,note=note,original=q,replacement=r)),{}
    ctx=browser.new_context(viewport={'width':390,'height':844} if phone else {'width':1536,'height':920},device_scale_factor=scale,
        is_mobile=phone,has_touch=phone,service_workers='block',locale=lang)
    ctx.add_init_script('localStorage.xjBook='+str(b)+';localStorage.setItem("writingRoom.language","'+lang+'");')
    page=ctx.new_page();page.set_default_timeout(18000)
    errs=[]
    page.on('pageerror',lambda e:errs.append(str(e)))
    page.on('response',lambda r:print('status',locale,r.status,r.url.split('/')[-1],flush=True) if r.status>=400 else None)
    locale=lang+('-phone' if phone else '')
    hit=lambda x:page.locator(x+':visible').first.click()
    def close():
        hit('#dialog [data-act=close]');wait('()=>!dlg.open')
    wait=page.wait_for_function
    boxes={}
    def snap(n):
        page.wait_for_timeout(120)
        if shots:
            page.mouse.move(2,2)
            page.screenshot(path=shots/(locale+'-'+n+'.png'),caret='hide')
            boxes[n]=page.evaluate("""()=>Object.fromEntries([...document.querySelectorAll('#dialog[open],#title,#vPanel,#vQuestion,#vSend,#vNote,#vTalk,#vLog,.talkDiff,.talkRemember,.useRewrite,#revSource,#revSelection,#revText,#habitEntry,#studioEntry,.hbHead,.hbCard,.hbRule,.hbSource,#skSelected,#skSearch,#choices,#body,#talkRoom,#habitView,#actor,#skText,.hbSide,.hbMatch,#askbox,#pal,#noteCount,#info button,[data-hab],#vLog .vLine button')].filter(x=>x.offsetWidth).map(x=>{const {x:a,y:b,width:w,height:h}=x.getBoundingClientRect();return [x.id||x.dataset.hab||x.className,[a,b,w,h].map(Math.round)]}))""")
            (shots/(locale+'-box.json')).write_text(json.dumps(boxes,ensure_ascii=False,indent=2),'utf8')
        assert not errs,(n,errs)
        bounds=page.evaluate("""()=>[...document.querySelectorAll('#dialog[open],#dialog[open] #panel,#talkRoom,#habitView,.hbWrap,#vPanel,#vLog,.talkDiff,#pal')].filter(x=>x.clientWidth>0&&x.scrollWidth>x.clientWidth+2).map(x=>[x.id,x.clientWidth,x.scrollWidth])""")
        assert not bounds,(n,bounds)
        print(locale,n,flush=True)
    with patch.dict(s.engine.HOST,host='antigravity',exe='sample',model='gemini-4-carbon-high',actor='Gemini',label='反重力'),patch.object(s.model,'run',side_effect=reply):
        page.goto(lan if phone else pc)
        choose_book(page,b)
        ready(page)
        wait('()=>typeof studioAssistant==="object" && !!C')
        if phone:
            snap('00paper')
            hit('#mobile [data-act=pal]')
        snap('01home')
        if phone:hit('#mobile [data-act=paper]')
        page.evaluate("s=>body.setSelectionRange(body.value.indexOf(s),body.value.indexOf(s))",q)
        open_paragraph(page,next(i for i,t in enumerate(lines) if q in t))
        wait("()=>!!$('revOpinion')")
        assert q in page.inner_text('#revSource')
        original=page.input_value('#revText')
        page.locator('#revSource').evaluate("""(el,text)=>{
          const r=new Range(),i=el.textContent.indexOf(text)
          r.setStart(el.firstChild,i);r.setEnd(el.firstChild,i+text.length)
          const sel=getSelection();sel.removeAllRanges();sel.addRange(r)
        }""",q)
        hit('#revSelect')
        assert q in page.inner_text('#revSelection')
        snap('24speak')
        page.fill('#revOpinion',spoken)
        snap('15note')
        hit('#vTalk')
        page.fill('#vQuestion',ask)
        hit('#vSend')
        wait('()=>!!document.querySelector(".talkDiff")')
        assert spoken in calls[-1]
        snap('25talk')
        hit('.useRewrite')
        assert page.input_value('#revText')==original.replace(q,r)
        snap('16draft')
        hit('.useRewrite');assert page.input_value('#revText')==original
        hit('#talkClear')
        page.fill('#revOpinion','')
        hit('#authorTools [data-act=manuscript]')
        page.evaluate("()=>body.setSelectionRange(0,0)")
        if phone:hit('#mobile [data-act=pal]')
        if not page.is_visible('#studioEntry'):page.evaluate('acts.assistantPane()')
        hit('#studioEntry')
        wait('()=>!!$("vPanel")&&!$("vPanel").hidden')
        snap('02chat')
        hit('.talkQuick button')
        assert page.input_value('#vQuestion')
        hit('#vSend')
        try:wait('()=>!!document.querySelector(".talkExchange")')
        except Exception:
            print(errs,page.inner_text('#vPanel'),page.input_value('#vQuestion'),len(calls),flush=True)
            raise
        assert '本章正文' in calls[-1]
        snap('03chapter')
        page.fill('#vQuestion',ask)
        with page.expect_response('**/api/intentRun') as response:hit('#vSend')
        assert response.value.ok and r in calls[-1]
        wait("()=>!$('vSend').disabled&&!$('vQuestion').value")
        hit('#talkClear')
        close()
        if phone:hit('#mobile [data-act=paper]')
        page.evaluate("""s=>{const a=body.value.indexOf(s);body.focus();body.setSelectionRange(a,a+s.length)}""",q)
        wait('()=>!$("sel").hidden')
        snap('23quote')
        hit('#sel [data-act=quote]')
        wait('()=>!!$("vQuestion") && !$("vPanel").hidden')
        page.fill('#vQuestion',ask);snap('04ask')
        hit('#vSend');wait('()=>!!document.querySelector(".talkDiff")')
        assert '本章正文' not in calls[-1] and '选段' in calls[-1]
        snap('05reply')
        hit('.useRewrite');assert page.input_value('.talkAmend')==r
        snap('06preview')
        hit('.talkCancel');assert not page.locator('.talkAmend').count()
        hit('.useRewrite')
        hit('.useRewrite');wait('()=>!dlg.open && !dirty')
        assert page.input_value('#body')==src.replace(q,r)
        if phone:hit('#mobile [data-act=pal]')
        if not page.is_visible('#habitEntry'):page.evaluate('acts.assistantPane()')
        hit('#habitEntry');wait('()=>!!$("habitView")')
        snap('07first')
        assert page.locator('[data-code=dialogue]').count()==1
        assert page.evaluate('S.habits.used===0')
        close()
        if phone:hit('#mobile [data-act=paper]')
        page.fill('#body',src.replace(q,r).replace(q2,r2))
        page.evaluate('()=>flush()')
        if phone:hit('#mobile [data-act=pal]')
        if not page.is_visible('#habitEntry'):page.evaluate('acts.assistantPane()')
        hit('#habitEntry');wait('()=>!!$("habitView")')
        assert page.evaluate('S.habits.used>=1')
        snap('08learn')
        hit('[data-code=dialogue] summary');snap('09why')
        hit('[data-hab=analyze]')
        wait('()=>!!$("vQuestion") && !$("vPanel").hidden && !!$("vQuestion").value')
        snap('10analyze')
        hit('.talkRef summary')
        wait('()=>document.querySelectorAll(".sampleRow").length===2')
        assert len(page.locator('.talkQuick button').all())==3
        hit('.talkQuick button:last-child')
        assert page.input_value('#vQuestion')
        snap('28sources')
        hit('[data-sample="0"]')
        assert not page.is_checked('[data-sample="0"]')
        hit('[data-sample="1"]')
        assert page.is_checked('[data-sample="1"]')
        hit('.talkRef summary')
        hit('#vSend');wait('()=>!!document.querySelector(".talkRemember")')
        assert q in calls[-1] and q2 not in calls[-1],calls[-1]
        hit('.talkRef summary');wait('()=>document.querySelectorAll(".sampleRow").length===2')
        assert not page.is_checked('[data-sample="0"]')
        hit('[data-sample="0"]')
        assert page.locator('.talkRemember').count()==0
        hit('.talkRef summary')
        hit('.talkQuick button:first-child')
        hit('#vSend');wait('()=>!!document.querySelector(".talkRemember")')
        assert '本书习惯' in calls[-1] and '改稿依据' in calls[-1]
        assert q in calls[-1] and q2 in calls[-1] and '"最近对话":[]' in calls[-1],calls[-1]
        snap('11suggest')
        first=page.evaluate('S.habits.used')
        hit('.pinRule');wait('()=>S.habits.used>'+str(first))
        close();hit('#habitEntry');wait('()=>!!$("habitView")')
        snap('12personal')
        assert rule in page.inner_text('#habitView')
        hit('[data-hab=mute]');wait('()=>!!document.querySelector("[data-hab=undo]")')
        hit('[data-hab=undo]');wait("()=>!!document.querySelector('[data-hab=mute]')")
        if not phone:
            hit('[data-hab=merge]')
            wait('()=>!!document.querySelector("[data-hab=addTo]")')
            page.get_by_role("button",name=caption,exact=True).first.click()
            wait("()=>!!$('skText')&&$('skText').value.includes('writing-room:habits')")
            snap('13skill')
            assert rule in page.input_value('#skText') and own in page.input_value('#skText')
            hit('#skWriteUse')
            wait("()=>!$('skText')&&activeSkills().length===1&&!$('skillPicker').state.busy")
            assert rule in s.service.api('skillRead',dict(key=k['key']))['text']
            snap('14saved')
        else:
            assert not page.locator('[data-hab=merge]').count()
        close()
        if not page.is_visible('#studioEntry'):page.evaluate('acts.assistantPane()')
        hit('#studioEntry');wait('()=>!!$("vQuestion") && !$("vPanel").hidden')
        hit('.talkRef summary')
        page.wait_for_function("r=>document.querySelector('.talkRef div').innerText.includes(r)",arg=rule)
        snap('22ref')
        hit('.talkRef summary')
        page.fill('#vQuestion',ask);hit('#vSend');wait('()=>!$("vSend").disabled&&!$("vQuestion").value')
        assert rule in calls[-1]
        close()
        if phone:hit('#mobile [data-act=paper]')
        page.reload();choose_book(page,b);ready(page)
        snap('26after')
        assert page.evaluate('S.habits.used>=2')
        if phone:
            page.evaluate("s=>body.setSelectionRange(body.value.indexOf(s),body.value.indexOf(s)+s.length)",r)
            hit('#authorTools [data-act=annotate]')
            page.fill('#crit',later)
            snap('27phoneNote')
            hit('[data-act=addNote]')
            wait("()=>!dlg.open && !saving && !dirty && C.notes.length===1")
            hit('#pickSkills')
            wait("()=>!!$('skillPicker')?.state?.catalog && !$('skillPicker').state.busy")
            sid=page.evaluate("k=>$('skillPicker').state.byKey.get(k).id",k['key'])
            hit('[data-act=skPick][data-v="'+str(sid)+'"]')
            snap('17combo')
            hit('#skSave');wait('()=>!dlg.open')
            assert k['key'] in page.evaluate('activeSkills()')
            hit('#mobile [data-act=paper]')
            hit('#relayButton')
            wait("()=>!!document.querySelector('[data-act=relayMark]')")
            snap('18ready')
            hit('[data-act=relayMark]');wait("()=>!!document.querySelector('.relayPill.marked')")
            snap('19sent')
            desktop=browser.new_context(viewport={'width':1536,'height':920},device_scale_factor=scale,service_workers='block',locale=lang)
            desktop.add_init_script('localStorage.xjBook='+str(b)+';localStorage.setItem("writingRoom.language","'+lang+'");')
            mobile_page=page;page=desktop.new_page();page.set_default_timeout(10000)
            with patch.object(s.model,'agent',return_value=s.engine.HOST.copy()):
                page.goto(pc);choose_book(page,b);ready(page)
                hit('#relayButton');page.locator('[data-act=relayOpen]').first.wait_for()
                snap('20inbox')
                hit('[data-act=relayOpen]');page.locator('#relayPreview').wait_for()
                assert r in page.input_value('#body') and k['key'] in page.evaluate('activeSkills()')
                assert later in page.inner_text('#relayPreview')
                assert caption in page.inner_text('.relaySkills')
                snap('21handoff')
            desktop.close();page=mobile_page
        else:
            hit('#pickSkills')
            wait("()=>!!$('skillPicker')?.state?.catalog && !$('skillPicker').state.busy")
            sid=page.evaluate("k=>$('skillPicker').state.byKey.get(k).id",k2['key'])
            hit('[data-act=skPick][data-v="'+str(sid)+'"]')
            snap('17combo')
            hit('#skSave');wait('()=>!dlg.open')
            assert set(page.evaluate("activeSkills()"))=={k['key'],k2['key']}
        # Two matching, local-only word substitutions, also through the paired phone.
        if phone:
            if page.locator('#dialog[open]').count():close()
            hit('#mobile [data-act=paper]')
        needle,replacement,extra={
           'zh':('杯子','茶盏','她从厨房取出一只杯子。\n那只杯子原本放在二楼。'),
           'en':('harbor','harbour','She looked out at the harbor.\nThe harbor had fallen silent.'),
           'ja':('紅茶','珈琲','彼女は紅茶を入れた。\n冷めた紅茶を流しに捨てた。')}[lang]
        before=page.input_value('#body')+'\n\n'+extra
        page.fill('#body',before)
        page.evaluate('()=>flush()')
        page.fill('#body',before.replace(needle,replacement))
        page.evaluate('()=>flush()')
        if phone:hit('#mobile [data-act=pal]')
        if not page.is_visible('#habitEntry'):page.evaluate('acts.assistantPane()')
        hit('#habitEntry');wait('()=>!!$("habitView")')
        hit('[data-hab=tab][data-key="1"]')
        term='[data-code^=term-]'
        hit(term+' summary');snap('29words')
        candidate=page.inner_text(term+' .hbRule')
        assert needle in candidate and replacement in candidate and '{0}' not in candidate
        if not cn:assert '同样的语境' not in candidate
        hit(term+' [data-hab=pin]')
        wait('()=>!!document.querySelector(\'[data-code^="term-"] .hbYes\')')
        assert candidate in page.inner_text(term+' .hbRule')
        assert candidate in [i['text'] for i in s.service.api('habits',dict(b=b))['items']if i['active']]
        assert not errs,errs
    ctx.close()


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path)
    p.add_argument('--lang',default='zh,ja,en')
    p.add_argument('--device',default='both')
    p.add_argument('--scale',type=float,default=1)
    a=p.parse_args()
    if a.out:a.out.mkdir(exist_ok=True,parents=True)
    with isolated_studio(1+len(a.lang.split(','))*(2 if a.device=='both' else 1)) as (s,pc,lan),sync_playwright() as pw:
        br=pw.chromium.launch(channel='msedge',args=['--no-proxy-server','--enable-unsafe-swiftshader'])
        try:
            for i in (False,True):
                if a.device=='both' or a.device==('phone' if i else 'desktop'):
                    for lang in a.lang.split(','):exercise(s,pc,lan,br,lang,i,a.out,a.scale)
                    break
            if a.device=='both':
                for lang in a.lang.split(','):exercise(s,pc,lan,br,lang,True,a.out,a.scale)
        finally:br.close()
