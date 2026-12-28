/* Audio is scoped to a single open note. Only a confirmed chat turn uses the AI. */
;(()=>{
addWords(`
语音批注|Voice note|音声メモ
聊本段|Discuss|段落を相談
本章批注|Chapter note|章のメモ
第 {0} 章 · 第 {1} 段|Ch. {0} · ¶ {1}|第{0}章 · 第{1}段落
听写方式|Dictation method|音声入力方法
电脑转写|On your computer|PC で認識
离线听写|Local dictation|オフライン音声入力
朗读使用设备语音，可能联网|Device speech may use the network|読み上げに通信が必要な場合があります
电脑正在转写另一段录音，请稍后重试|Your computer is transcribing another clip. Try again later.|PC が別の音声を認識中です
本机语音识别失败，请检查识别器或录音格式|Check the local recognizer and the audio format.|認識機能と録音の形式を確認してください
没有听清，请重新录音|No speech detected. Record again.|音声を認識できませんでした。もう一度お試しください
未安装部署宿主|Current AI client is not available.|現在の AI が見つかりません
正在聊本段，请等本次回复后再试|Please wait for the current response.|回答が届くまでお待ちください
请等当前 AI 任务结束后再聊本段|Wait until the current AI task finishes.|AI の処理が終わるまでお待ちください
书稿已发生变化，请载入最新版本后重试|Reload the updated manuscript and retry.|原稿が更新されました。読み込み直してください
语音对话调用失败，请检查当前客户端和模型|Unable to ask the current AI. Check the client and model.|クライアントとモデルの設定を確認してください
本段对话没有收到有效回复，请重试|Invalid AI reply. Try again.|回答の形式が不正です。もう一度お試しください
原文已变化，请重新选择|Select the passage again. The original changed.|原文が変わりました。選択し直してください
对话已就绪，等你发出问题|Ready for your question.|質問を送信してください
录音过短，请重试|Recording too short. Try again.|録音が短すぎます
本次问题请控制在 1000 字以内|Keep this question within 1,000 characters.|質問は1,000文字以内にしてください
键盘听写|Keyboard|キーボード入力
浏览器听写（可能联网）|Browser (may use cloud)|ブラウザ（通信あり）
导入录音|Audio file|録音を選択
说问题|Dictate|声で質問
读出回复|Read aloud|読み上げ
停止朗读|Stop reading|読み上げ停止
请先完成或取消当前语音操作|Finish or cancel the current voice action first.|音声操作を完了またはキャンセルしてください
完成录音|Finish|録音完了
取消录音|Cancel|キャンセル
撤回听写|Undo dictation|入力を戻す
转写完成，请核对后再保存|Check the transcript before saving.|書き起こしを確認して保存してください
请用输入法的麦克风说话|Tap the microphone on your keyboard.|キーボードのマイクを押してください
当前网页无法直接使用麦克风，请用键盘听写或导入录音|No microphone in this page. Use your keyboard mic or a file.|このページではキーボード音声入力か録音をお使いください
麦克风不可用，请检查权限或换用键盘听写|Check microphone access or try keyboard dictation.|マイクの許可を確認するかキーボード音声入力をお使いください
录音中 · {0} 秒|Recording · {0}s|録音中 · {0}秒
等待麦克风|Requesting microphone|マイクを確認中
电脑正在转写…|Transcribing on your computer…|PC で書き起こし中…
没有听清，请重新说一遍|No speech detected. Try again.|音声を認識できませんでした
录音最多 60 秒、8 MB，支持 WAV|WAV · up to 60s, 8 MB|WAV · 60秒、8MB まで
录音最多 60 秒、8 MB，支持 WAV、M4A、MP3 等|WAV, M4A, MP3 etc. · up to 60s, 8 MB|WAV・M4A・MP3 など · 60秒、8MB まで
原文或引用已变化，请重新打开|The target text changed. Reopen the note.|本文か引用が変わりました。開き直してください
没能完成，请重试|Could not finish. Try again.|失敗しました。再試行してください
向 {0} 提问|Ask {0}|{0} に質問
发给 AI|Ask AI|AI に聞く
再次朗读|Replay|再生
记入批注|Add to note|メモに追加
已放入批注，核对后保存|Added. Check and save your note.|メモに追加しました。確認して保存してください
仅讨论原文。发送时会带上前后文、作品设定和启用的 Skill，可能使用云端额度。|Discuss the original with nearby text, book rules and active Skills. Cloud usage may apply.|原文・前後の文・設定・使用中の Skill を送信します。クラウド利用料が発生する場合があります。
说说这段哪里拿不准…|Ask about this passage…|この段落で迷っていることは？
正在等 AI 回答…|Waiting for AI…|AI の返答を待っています…
暂停接收|Stop waiting|受信停止
已停止接收，客户端可能仍在处理|Stopped waiting. The client may still be running.|受信を停止しました。処理が続く場合があります
设备无法朗读，请查看文字回复|Playback unavailable. Read the reply below.|読み上げが使えません。文字で確認してください
按句对话|Hands-free turns|交互に会話
结束对话|End conversation|会話を終了
停顿后会自动把问题发给当前 AI，读完回答继续听。最多 5 轮，可随时停止。|After a pause, send to the current AI, read the reply and listen again. Up to 5 turns. Stop anytime.|間を置くと質問を自動送信し、読み上げ後に録音を再開します。最大5往復。いつでも停止可能です。
对话已结束，录音已关闭|Conversation ended. Microphone off.|会話を終了しマイクを切りました
先发出或清空当前问题|Send or clear your question first.|現在の質問を送信または消去してください
请只选一段原文再聊|Select text within a single paragraph.|一段落の中で選択してください
电脑未配置当前语言的听写，可使用键盘听写|No local recognition for this language. Try keyboard dictation.|この言語はキーボード音声入力をお使いください
`)
let current=null
const recognition=window.SpeechRecognition||window.webkitSpeechRecognition
const micCapable=!!(window.isSecureContext&&navigator.mediaDevices?.getUserMedia&&(window.AudioContext||window.webkitAudioContext))
const synth=window.speechSynthesis
const mic='<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="8" y="2" width="8" height="13" rx="4"/><path d="M5 11a7 7 0 0 0 14 0M12 18v4M9 22h6"/></svg>'
const say=(k,...params)=>E(ui(k,...params))
function wave(frames,rate){
 const all=new Float32Array(frames.reduce((n,f)=>n+f.length,0))
 let offset=0
 for(const f of frames){all.set(f,offset);offset+=f.length}
 const step=rate/16000,n=Math.floor(offset/step),v=new DataView(new ArrayBuffer(44+2*n))
 const put=(p,t)=>{for(const c of t)v.setUint8(p++,c.charCodeAt(0))}
 const u=(p,t)=>v.setUint32(p,t,true),w=(p,t)=>v.setUint16(p,t,true)
 put(0,'RIFF');u(4,36+n*2);put(8,'WAVEfmt ');u(16,16);w(20,1);w(22,1);u(24,16000);u(28,32000);w(32,2);w(34,16);put(36,'data');u(40,n*2)
 for(let i=0;i<n;i++){
  const l=Math.floor(i*step),r=Math.min(offset,Math.max(l+1,Math.floor((i+1)*step)))
  let val=0
  for(let j=l;j<r;j++)val+=all[j]
  v.setInt16(44+2*i,Math.max(-32768,Math.min(32767,Math.round(val*32767/(r-l)))),true)
 }
 return new Blob([v.buffer],{type:'audio/wav'})
}
function attach(x){
 current?.dispose()
 const box=document.createElement('div')
 box.className='speechNote'
 const button=(id,text,icon='')=>'<button id="'+id+'" type="button">'+icon+say(text)+'</button>'
 const place=x.quote?say('第 {0} 章 · 第 {1} 段',x.chapter,x.index+1):say('本章批注')
 const canChat=!!x.standalone||!x.noteOnly&&!!x.quote.trim()&&!/[\n\r]/.test(x.quote)&&Array.from(x.quote).length<=4200
 const speaker=H.host.label||H.host.host
 box.innerHTML='<div class="vLine"><span class="vAnchor">'+place+'</span>'+button('vNote','语音批注',mic)+
   (canChat?button('vTalk','聊本段',icon('chat')):'')+
   '<select id="vSource" aria-label="'+say('听写方式')+'"></select>'+button('vFile','导入录音')+
   '<input hidden id="vAudio" type="file" accept="audio/*,.wav,.m4a,.ogg,.webm,.mp3,.flac">'+button('vDone','完成录音')+
   button('vAbort','取消录音')+button('vUndo','撤回听写')+'</div>'+
   '<div id="vStatus" role="status"></div><div id="vPanel" hidden>'+
   '<div class="vLine"><b>'+say('向 {0} 提问',speaker)+'</b><label title="'+say('朗读使用设备语音，可能联网')+'"><input type="checkbox" id="vRead" checked> '+say('读出回复')+'</label>'+button('vMute','停止朗读')+'</div>'+
   '<small>'+say('仅讨论原文。发送时会带上前后文、作品设定和启用的 Skill，可能使用云端额度。')+'</small>'+
   '<div id="vLog" aria-live="polite"></div><textarea id="vQuestion" rows="2" maxlength="1000" placeholder="'+say('说说这段哪里拿不准…')+'"></textarea>'+
   '<div class="vLine">'+button('vAskMic','说问题',mic)+button('vAskFile','导入录音')+button('vLoop','按句对话')+button('vSend','发给 AI',icon('send'))+'</div></div>'
 const mount=x.standalone?$('talkMemo'):x.field.closest('label')||x.field
 mount.before(box)
 const q=$('vQuestion'),panel=$('vPanel'),src=$('vSource'),log=$('vLog'),field=x.field
 let state='',serial=0,abort=null,release=null,finish=null,utter=null,history=[],undo=null,opts={},local=false,loop=0,again=0,anchor=null,selected=null,fileTo=null
 const scope=x.scope||'passage'
 const alive=()=>box.isConnected&&(box.closest('#deskBody')||dlg.open)&&bookId===x.book&&(C?.n||0)===x.chapter
 const valid=target=>alive()&&body.value===x.source&&target.from===x.getSelection().from&&target.quote===x.getSelection().quote
 const status=s=>{if(alive())$('vStatus').textContent=ui(s)}
 const same=(a,b)=>a&&b&&a.from===b.from&&a.quote===b.quote
 const language=uiLanguage==='en'?'en-US':locales[uiLanguage]
 const check=t=>{if(!valid(t))throw Error(ui('原文或引用已变化，请重新打开'))}
 function refresh(){
  if(!alive())return
  const busy=!!state
  for(const id of ['vNote','vTalk','vAskMic','vSource','vSend','vFile','vAskFile'])if($(id))$(id).disabled=busy||!!loop
  $('vFile').hidden=$('vAskFile').hidden=!local
  $('vDone').hidden=state!=='record'
  $('vAbort').hidden=!busy||!!loop
  $('vAbort').textContent=ui(state==='chat'?'暂停接收':'取消录音')
  $('vUndo').hidden=busy||!undo||undo.to.value!==undo.after
  $('vMute').hidden=!utter||!!loop
  $('vLoop').hidden=!C||!micCapable||!synth||src.value!=='local'
  $('vLoop').disabled=!loop&&busy
  $('vLoop').textContent=ui(loop?'结束对话':'按句对话')
  $('vRead').disabled=!synth||!!loop
  q.readOnly=busy||!!loop
  if($('vTalk'))$('vTalk').setAttribute('aria-expanded',String(!panel.hidden))
  box.classList.toggle('vLive',state==='record')
 }
 function options(d){
  opts=d;local=!!(d.available&&d.languages.includes(uiLanguage))
  src.replaceChildren()
  if(local&&micCapable)src.add(new Option(ui('离线听写'),'local'))
  src.title=local?ui('电脑转写')+' · '+d.engine:ui('听写方式')
  if(!d.compressed)$('vAudio').accept='.wav,audio/wav'
  src.add(new Option(ui('键盘听写'),'keyboard'))
  if(recognition&&micCapable)src.add(new Option(ui('浏览器听写（可能联网）'),'browser'))
  $('vFile').title=$('vAskFile').title=ui(d.compressed?'录音最多 60 秒、8 MB，支持 WAV、M4A、MP3 等':'录音最多 60 秒、8 MB，支持 WAV')
  if(!micCapable&&!q.value&&!log.childElementCount)status('当前网页无法直接使用麦克风，请用键盘听写或导入录音')
  else if(!local&&!q.value&&!log.childElementCount)status('电脑未配置当前语言的听写，可使用键盘听写')
  refresh()
 }
 function mute(){if(utter){utter.onend=utter.onerror=null;utter=null;synth.cancel()}}
 function cancel(){
  serial++;clearTimeout(again);loop=0;mute();abort?.abort();release?.()
  if(alive())delete $('vLoop').dataset.started
  abort=release=finish=null;state='';refresh()
 }
 function dispose(){
  observer.disconnect();chat?.dispose()
  document.removeEventListener('visibilitychange',hide)
  if(current?.box===box)current=null
  cancel()
 }
 function hide(){if(document.hidden&&(loop||state==='record'||state==='opening'||utter)){cancel();status('对话已结束，录音已关闭')}}
 const observer=new MutationObserver(()=>{
  if(!alive()){dispose();return}
  if(selected&&!same(selected,x.getSelection())){
   selected=null;history=[];log.replaceChildren();q.value='';undo=null;chat?.reset()
   cancel();panel.hidden=true;refresh()
  }
 })
 if(box.closest('#deskBody'))observer.observe($('deskBody'),{childList:true,subtree:true})
 observer.observe(dlg,{childList:true,subtree:true,attributes:true,attributeFilter:['open']})
 document.addEventListener('visibilitychange',hide)
 current={box,dispose,busy:()=>{if(!alive())return false;if(state||loop){status('请先完成或取消当前语音操作');return true}return false}}
 function begin(name){
  mute();state=name;anchor=x.getSelection();selected=anchor;refresh();return ++serial
 }
 function fail(id,e){if(id===serial&&alive()){cancel();status(e?.message||'没能完成，请重试')}}
 async function post(op,data,timeout){
  const c=new AbortController()
  abort=c
  const timer=setTimeout(()=>c.abort(),timeout)
  try{
   const response=await fetch('/api/'+op,{method:'POST',headers:{'X-Key':key,'Content-Type':data.type||'application/json'},body:data,signal:c.signal})
   const result=await response.json()
   if(!response.ok)throw Error(result.error||ui('没能完成，请重试'))
   return result
  }finally{clearTimeout(timer);if(abort===c)abort=null}
 }
 function append(to,text,voice=true){
  if(!text.trim())throw Error(ui('没有听清，请重新说一遍'))
  const before=to.value,after=before+(before.trim()&&!before.endsWith('\n')?'\n':'')+text.trim()
  const prior=field.dataset.voice
  to.value=after
  if(voice&&to===field)x.onTranscript()
  to.dispatchEvent(new Event('input',{bubbles:true}))
  undo={to,before,after,prior};refresh()
 }
 function heard(id,to,text){
  if(id!==serial||!alive())return
  check(anchor)
  state='';append(to,text)
  status('转写完成，请核对后再保存')
  if(loop)send()
 }
 async function transcribe(id,to,clip){
  try{
   if(id!==serial||!alive())return
   check(anchor);state='working';refresh();status('电脑正在转写…')
   if(!clip.size||clip.size>opts.maxBytes)throw Error($('vFile').title)
   const data=await post('voice-'+uiLanguage,clip,150000)
   heard(id,to,data.text)
  }catch(e){fail(id,e)}
 }
 function browserInput(id,to){
  const rec=new recognition()
  let words='',timer
  rec.lang=language;rec.interimResults=false;rec.continuous=false
  rec.onresult=e=>{words=Array.from(e.results).filter(v=>v.isFinal).map(v=>v[0].transcript).join(' ')}
  rec.onerror=e=>fail(id,Error(ui(e.error==='no-speech'?'没有听清，请重新说一遍':'麦克风不可用，请检查权限或换用键盘听写')))
  rec.onend=()=>{
   if(id!==serial)return
   clearTimeout(timer);release=finish=null
   try{heard(id,to,words)}catch(e){fail(id,e)}
  }
  release=()=>{clearTimeout(timer);rec.onend=rec.onerror=rec.onresult=null;try{rec.abort()}catch{}}
  finish=()=>rec.stop();state='record';refresh();status('浏览器听写（可能联网）')
  rec.start();timer=setTimeout(()=>finish?.(),58000)
 }
 async function listen(to){
  if(state||!alive())return
  if(src.value==='keyboard'){
   to.focus();status('请用输入法的麦克风说话')
   if(to===field){
    const target=x.getSelection()
    const tag=()=>{if(valid(target)&&field.value.trim())x.onTranscript()}
    field.addEventListener('input',tag,{once:true})
    field.addEventListener('blur',()=>field.removeEventListener('input',tag),{once:true})
   }
   return
  }
  const id=begin('opening')
  try{
   check(anchor);status('等待麦克风')
   if(src.value==='browser')return browserInput(id,to)
   const ctx=new (window.AudioContext||window.webkitAudioContext)()
   let stream,processor,source,quiet,timer,frames=[],loud=0,silence=0,total=0
   release=()=>{
    clearInterval(timer)
    if(processor)processor.onaudioprocess=null
    source?.disconnect();processor?.disconnect();quiet?.disconnect()
    stream?.getTracks().forEach(t=>t.stop());ctx.close().catch(()=>{})
   }
   await ctx.resume()
   if(id!==serial||!alive())return
   stream=await navigator.mediaDevices.getUserMedia({audio:{channelCount:1,echoCancellation:true,noiseSuppression:true},video:false})
   if(id!==serial||!alive()){stream.getTracks().forEach(t=>t.stop());return}
   const rate=ctx.sampleRate
   source=ctx.createMediaStreamSource(stream)
   processor=ctx.createScriptProcessor(4096,1,1)
   quiet=ctx.createGain();quiet.gain.value=0
   source.connect(processor);processor.connect(quiet);quiet.connect(ctx.destination)
   finish=()=>{
    if(id!==serial||state!=='record')return
    release();release=finish=null
    if(total<rate*.18)return fail(id,Error(ui('录音过短，请重试')))
    if(loop&&loud<.18)return fail(id,Error(ui('没有听清，请重新说一遍')))
    transcribe(id,to,wave(frames,rate))
   }
   state='record';refresh()
   const start=Date.now()
   const display=()=>{
    status(ui('录音中 · {0} 秒',Math.floor((Date.now()-start)/1000)))
    if(Date.now()-start>58000)finish?.()
   }
   display();timer=setInterval(display,500)
   processor.onaudioprocess=event=>{
    if(id!==serial||state!=='record')return
    const input=event.inputBuffer.getChannelData(0)
    total+=input.length;frames.push(input.slice())
    if(loop){
     const secs=input.length/rate
     let energy=0
     for(const f of input)energy+=f*f
     if(Math.sqrt(energy/input.length)>.014){loud+=secs;silence=0}else silence+=secs
     if(loud>.18&&silence>1.25||loud<=.18&&total>rate*10)return finish()
    }
    if(total>=rate*58)finish()
   }
   stream.getAudioTracks()[0].onended=()=>{if(id===serial&&state==='record')fail(id,Error(ui('麦克风不可用，请检查权限或换用键盘听写')))}
  }catch(e){fail(id,Error(ui('麦克风不可用，请检查权限或换用键盘听写')))}
 }
 function speak(text){
  mute()
  if(!synth){cancel();status('设备无法朗读，请查看文字回复');return}
  const u=new SpeechSynthesisUtterance(text)
  u.lang=language
  const voice=synth.getVoices().find(v=>v.localService&&v.lang.toLowerCase().startsWith(uiLanguage))
  if(voice)u.voice=voice
  u.onend=()=>{
   if(u!==utter)return
   utter=null
   if(loop&&--loop>0&&!document.hidden){
    again=setTimeout(()=>{if(alive()&&loop&&!document.hidden)listen(q)},380)
   }else if(!loop&&$('vLoop')?.dataset.started){
    delete $('vLoop').dataset.started;status('对话已结束，录音已关闭')
   }
   refresh()
  }
  u.onerror=()=>{if(utter===u){cancel();status('设备无法朗读，请查看文字回复')}}
  utter=u;refresh();synth.speak(u)
 }
 function followUp(pair,result){
  const rewrite=result?.change?.replacement
  if(!rewrite)return pair
  const take=(s,n)=>Array.from(s).slice(0,n).join('')
  const tail='\n'+ui('上次改写')+' '+take(rewrite,260)
  return {question:pair.question,answer:take(pair.answer,480-Array.from(tail).length)+tail}
 }
 function addReply(pair,note,target,result){
  const section=document.createElement('section')
  section.innerHTML='<small>'+E(pair.question)+'</small><p>'+E(pair.answer)+'</p>'+
   (note?'<blockquote>'+E(note)+'</blockquote>':'')+
   '<div class="vLine"><button type="button">'+say('记入批注')+'</button><button type="button">'+say('再次朗读')+'</button></div>'
  const [use,play]=section.querySelectorAll('button')
  use.onclick=()=>{
   if(!valid(target))return status('原文或引用已变化，请重新打开')
   if(state||loop)return status('请先完成或取消当前语音操作')
   append(field,note||pair.answer,false);status('已放入批注，核对后保存')
   field.scrollIntoView({block:'nearest'})
  }
  play.onclick=()=>{if(!state&&!loop)speak(pair.answer)}
  chat?.decorate(section,pair,result,target);log.append(section);log.scrollTop=log.scrollHeight
 }
 let clarify=''
 async function send(){
  if(!alive()||state||loop&&utter)return
  const question=q.value.trim()
  if(!question){q.focus();return}
  if(Array.from(question).length>1000){cancel();status('本次问题请控制在 1000 字以内');return}
  if(!canChat)return status('请只选一段原文再聊')
  const id=begin('chat'),target=anchor
  status(inHostChat()?chatWait:'正在等 AI 回答…')
  try{
   check(target)
   if(dirty||saving)await flush()
   if(id!==serial||!alive())return
   check(target)
   const data={b:bookId,n:C?.n||0,rev,chapterRev:C?.rev||0,host:JSON.stringify([H.host.host,H.host.model]),
    language:uiLanguage,expectedSkills:activeSkills(),start:target.from,quote:target.quote,question,history:history.slice(-3)}
   data.scope=scope;data.rememberSuggestions=S.habits?.on!==false
   const opinion=()=>Array.from((x.standalone?field.value.trim():tagNote(x.root,field.value))).slice(0,600).join('')
   if(scope==='patterns')data.samples=chat.selection()
   if(scope==='passage')data.intent=opinion()
   const snapshot=data.intent
   const smart=H.smartRequests&&x.standalone&&scope!=='patterns'&&!loop
   let r
   if(smart){
    if(clarify)data.question=clarify+'\n'+question
    if(Array.from(data.question).length>1000)throw Error(ui('本次问题请控制在 1000 字以内'))
    status(inHostChat()?chatWait:'正在理解要求、挑选 Skill…')
    const plan=await post('intentPlan',JSON.stringify(data),730000)
    if(id!==serial||!alive())return
    check(target)
    if(data.chapterRev!==(C?.rev||0)||data.rev!==rev||scope==='passage'&&snapshot!==opinion())throw Error(ui('原文或引用已变化，请重新打开'))
    if(plan.ticket){
     status(inHostChat()?chatWait:'正在交给当前 AI…')
     r=await post('intentRun',JSON.stringify({ticket:plan.ticket}),730000)
    }else r=plan
    if(id!==serial||!alive())return
    clarify=r.action==='clarify'?data.question:''
    if(r.job||r.action==='publish'||r.action==='extract'){
     state='';q.value='';refresh()
     await window.studioAssistant.deliver(r,x.initial,x.book)
     return
    }
    if(r.action==='clarify')r.paragraph=scope==='passage'?x.index+1:0
   }else r=await post('studioChat',JSON.stringify(data),730000)
   if(scope==='passage'&&snapshot!==opinion())throw Error(ui('原文或引用已变化，请重新打开'))
   if(id!==serial||!alive())return
   check(target)
   if(r.paragraph!==(scope==='passage'?x.index+1:0)||data.chapterRev!==(C?.rev||0)||data.rev!==rev)throw Error(ui('原文或引用已变化，请重新打开'))
   const pair={question,answer:r.answer}
   if(r.habitStatus){
    S.habits=r.habitStatus;habitDesk.refresh()
    const count=x.root.querySelector('.talkScope span')
    if(count)count.textContent=ui(habitDesk.title(S.habits))
   }
   history.push(followUp(pair,r));state='';q.value='';status('')
   addReply(pair,r.note,target,r);refresh();chat?.saved(pair,r,target)
   if($('vRead').checked||loop)speak(pair.answer)
  }catch(e){fail(id,e)}
 }
 box.addEventListener('keydown',e=>{e.stopPropagation();if(e.target===q&&e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();send()}})
 $('vAbort').onclick=()=>{const chat=state==='chat';cancel();status(chat?'已停止接收，客户端可能仍在处理':'')}
 $('vDone').onclick=()=>finish?.()
 $('vNote').onclick=()=>listen(field)
 $('vAskMic').onclick=()=>listen(q)
 $('vRead').checked=!!synth&&localStorage.getItem('wr.speakReplies')==='yes'
 $('vRead').onchange=()=>{localStorage.setItem('wr.speakReplies',$('vRead').checked?'yes':'no');if(!$('vRead').checked){mute();refresh()}}
 $('vMute').onclick=()=>{mute();refresh()}
 $('vSend').onclick=send
 $('vLoop').onclick=()=>{
  if(loop){cancel();status('对话已结束，录音已关闭');return}
  if(q.value.trim())return status('先发出或清空当前问题')
  if(!confirm(ui('停顿后会自动把问题发给当前 AI，读完回答继续听。最多 5 轮，可随时停止。')))return
  loop=5;$('vLoop').dataset.started='1';listen(q)
 }
 if($('vTalk'))$('vTalk').onclick=()=>{
  panel.hidden=!panel.hidden
  selected=x.getSelection()
  if(panel.hidden)mute()
  else{chat?.open();panel.scrollIntoView({block:'nearest'});if(!mobile())q.focus()}
  refresh()
 }
 $('vUndo').onclick=()=>{
  if(undo&&undo.to.value===undo.after){
   const {to,before,prior}=undo;undo=null;to.value=before
   if(to===field){if(prior)field.dataset.voice=prior;else delete field.dataset.voice}
   to.dispatchEvent(new Event('input',{bubbles:true}))
   status('');refresh()
  }
 }
 for(const input of [field,q])input.addEventListener('input',()=>{if(undo?.to===input)undo=null;refresh()})
 src.onchange=()=>{status('');refresh()}
 const file=$('vAudio')
 function pick(to){fileTo={to,target:x.getSelection()};file.value='';file.click()}
 $('vFile').onclick=()=>pick(field)
 $('vAskFile').onclick=()=>pick(q)
 file.onchange=()=>{
  if(!file.files.length||!fileTo||!alive()||state)return
  if(!valid(fileTo.target))return status('原文或引用已变化，请重新打开')
  transcribe(begin('working'),fileTo.to,file.files[0])
 }
 const chat=window.studioAssistant?.enhance({x,scope,panel,box,q,log,field,alive,valid,status,
  busy:()=>!!state||!!loop,stop:cancel,send,speak,open:()=>{selected=x.getSelection();panel.hidden=false;refresh()},
  restore:items=>{history=items.map(t=>followUp(t.pair,t.result));for(const t of items)addReply(t.pair,t.result.note,t.target,t.result)},
  clear:()=>{clarify='';history=[];log.replaceChildren();mute();refresh()}})
 refresh()
 $('vNote').disabled=$('vAskMic').disabled=true
 api('voiceOptions').then(d=>{if(alive())options(d)}).catch(()=>{if(alive())options({})})
}
window.voiceDesk={attach,busy:()=>current?.busy()||false}
})()
