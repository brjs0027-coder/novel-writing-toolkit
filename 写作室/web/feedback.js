'use strict'
;(()=>{
 addWords(`
意见反馈|Feedback|ご意見・ご感想
已选中邮箱，请复制|Email selected. Copy it to continue.|宛先を選択しました。コピーしてください。
写作室用着还顺手吗？|How’s Writing Room working for you?|執筆室の使い心地はいかがですか？
有建议或遇到问题，欢迎写信给我。|Found a problem or have an idea? Email me anytime.|ご要望やお困りのことがあれば、メールでお知らせください。
如果喜欢，能不能给项目点个小星星，收藏一下？|If you like it, would you give the project a star on GitHub?|気に入っていただけたら、GitHub でスターを付けていただけるとうれしいです。
写邮件反馈|Send feedback|メールで感想を送る
去 GitHub 点 Star|Star on GitHub|GitHub でスター
MAX的写作站 · 使用反馈|MAX Writing Room · Feedback|MAXの執筆室へのフィードバック
也可以直接写信到|You can also email|メールの宛先
`)
 const project='https://github.com/brjs0027-coder/novel-writing-toolkit'
 const email='zbb17910@gmail.com'
 const shownKey='writingRoom.feedback.shown', elapsedKey='writingRoom.feedback.activeMs'
 const threshold=30*60*1000, tickMs=5000, idleMs=12000
 const star='<svg viewBox="0 0 24 24" class="ico" aria-hidden="true"><path d="M12 2.7c.4 0 .7.2.9.6l2.6 5.1 5.7.9c.8.1 1 1 .5 1.6l-4.1 4 .9 5.7a1 1 0 0 1-1.4 1L12 19l-5.1 2.6a1 1 0 0 1-1.4-1l.9-5.7-4.1-4c-.5-.6-.3-1.5.5-1.6l5.7-.9 2.6-5.1c.2-.4.5-.6.9-.6Z" fill="#ffce4d" stroke="#96611a" stroke-width="1.5" stroke-linejoin="round"/></svg>'
 const foreground=()=>!document.hidden&&document.hasFocus()
 let since=0,last=0,typing=false,pending=false,done=false,timer,hideTimer,retry=0
 function shown(){
  try{return done||localStorage.getItem(shownKey)==='1'}catch{return true}
 }
 function finish(){
  done=true
  clearInterval(timer)
  try{localStorage.setItem(shownKey,'1');localStorage.removeItem(elapsedKey)}catch{}
 }
 // One zero-byte marker in the paired writing room arbitrates phone, PC and concurrent tabs.
 // Deliberately avoid the normal manuscript request envelope and any analytics.
 async function claim(){
  if(!key)return null
  try{
   const result=await fetch('/api/feedbackOnce',{method:'POST',headers:{'Content-Type':'application/json','X-Key':key},
    body:'{}',signal:AbortSignal.timeout(6000)})
   if(result.ok)return (await result.json()).show===true
  }catch{}
  return null
 }
 const t=s=>E(ui(s))
 const mailUrl=()=> 'mailto:'+email+'?subject='+encodeURIComponent(ui('MAX的写作站 · 使用反馈'))
 window.refreshFeedbackLinks=()=>{
  const link=$('homeFeedback')
  link.href=mailUrl()
  $('feedbackAddress').querySelector('span').textContent=ui('也可以直接写信到')
  $('feedbackAddress').querySelector('b').textContent=email
  $('copyAddress').textContent=ui('复制')
  $('dismissAddress').setAttribute('aria-label',ui('关闭'))
  link.title=ui('写邮件反馈')+' · '+email
  link.querySelector('span').textContent=ui('意见反馈')
  $('homeStar').href=project
  $('homeStar').innerHTML=star+'<span>'+t('去 GitHub 点 Star')+'</span>'
 }
 window.refreshFeedbackLinks()
 $('homeFeedback').addEventListener('click',()=>{
  dismiss()
  const read=shown()
  finish()
  if(!read)void claim()
  $('feedbackAddress').hidden=false
 })
 $('dismissAddress').onclick=()=>{
  $('feedbackAddress').hidden=true
  $('homeFeedback').focus({preventScroll:true})
 }
 $('copyAddress').onclick=async()=>{
  try{
   if(navigator.clipboard?.writeText){await navigator.clipboard.writeText(email);return msg('已复制')}
  }catch{}
  const range=document.createRange(),selection=window.getSelection()
  range.selectNodeContents($('feedbackAddress').querySelector('b'))
  selection.removeAllRanges();selection.addRange(range)
  let copied=false
  try{copied=document.execCommand('copy')}catch{}
  msg(copied?'已复制':'已选中邮箱，请复制')
 }
 function content(manual){
  const url=mailUrl()
  return `<div class="fbNote">
    <div class="fbLead"><img src="/ayan-180.png" width="50" height="50" alt="">
     <div><h3 id="fbQuestion">${t('写作室用着还顺手吗？')}</h3><p>${t('有建议或遇到问题，欢迎写信给我。')}</p></div>
    </div>
    <p class="fbAsk">${t('如果喜欢，能不能给项目点个小星星，收藏一下？')}</p>
    <div class="fbActions">
     <a id="fbMail" href="${E(url)}" referrerpolicy="no-referrer">${icon('mail')}<span>${t('写邮件反馈')}</span></a>
     <a id="fbStar" href="${project}" target="_blank" rel="noopener noreferrer">${star}<span>${t('去 GitHub 点 Star')}</span></a>
    </div>
    <p class="fbAddress">${manual?t('也可以直接写信到')+' ':''}<span translate="no" dir="ltr">${E(email)}</span></p>
   </div>`
 }
 function dismiss(){
  clearTimeout(hideTimer)
  window.removeEventListener('resize',position)
  $('fbReminder')?.remove()
 }
 function position(){
  const box=$('fbReminder')
  if(!box)return
  const edge=mobile()?12:16
  const top=Math.min(...['meter','actions','mobile'].map(id=>{
   const el=$(id)
   return el?.offsetHeight?el.getBoundingClientRect().top:innerHeight
  }))
  const sidebar=$('pal')?.offsetWidth
  const room=mobile()||!sidebar?innerWidth:sidebar
  box.style.width=Math.min(394,room-edge*2)+'px'
  box.style.right=edge+'px'
  box.style.bottom=Math.max(edge,innerHeight-top+10)+'px'
  box.style.maxHeight=Math.max(150,top-24)+'px'
 }
 function remind(){
  const box=document.createElement('aside')
  box.id='fbReminder'
  box.setAttribute('role','region')
  box.setAttribute('aria-labelledby','fbQuestion')
  box.setAttribute('aria-live','polite')
  box.innerHTML=`<button type="button" class="fbClose" aria-label="${t('关闭')}">${icon('close')}</button>`+content(false)
  // A passive reminder must not move the cursor or cover the rest of the editor.
  box.querySelector('button').onclick=dismiss
  function later(){
   clearTimeout(hideTimer)
   hideTimer=setTimeout(()=>{
    if(box.matches(':focus-within,:hover')&&foreground())later()
    else dismiss()
   },35000)
  }
  box.onfocusin=box.onpointerenter=()=>clearTimeout(hideTimer)
  box.onfocusout=box.onpointerleave=later
  document.body.append(box)
  position()
  window.addEventListener('resize',position)
  later()
 }
 function quiet(now){
  return foreground()&&!!H&&!!B&&!offline&&!dirty&&!saving&&!blocked&&!changing&&!stale&&!typing&&
   !dlg.open&&!document.body.matches('.focus,.menuOpen')&&!$('toast').textContent&&!sel&&innerHeight>=520&&
   (!mobile()||!document.body.dataset.tab||document.body.dataset.tab==='paper')&&
   !['queued','running','pausing'].includes((active()||window.outsideJob)?.state)&&
   !$('vAbort')?.matches(':not([hidden])')&&now-last>=idleMs&&now-last<60000&&
   !(mobile()&&document.activeElement?.matches('input,textarea,[contenteditable=true]'))
 }
 async function sample(){
  const now=Date.now(),delta=now-since
  since=now
  if(shown())return clearInterval(timer)
  if(!foreground()||!last||!H||!B||offline||pending||now-last>=60000||delta<=0||delta>tickMs*2)return
  try{
   const ms=Math.min(threshold,Math.max(0,Number(localStorage.getItem(elapsedKey))||0)+delta)
   localStorage.setItem(elapsedKey,String(ms))
   if(ms<threshold||retry>now||!quiet(now))return
  }catch{return clearInterval(timer)}
  pending=true
  const granted=await claim()
  pending=false
  if(granted===null){retry=Date.now()+60000;return}
  if(granted&&!done&&quiet(Date.now()))remind()
  finish()
 }
 acts.feedback=()=>{
  dismiss()
  const read=shown()
  finish()
  modal('意见反馈',content(true))
  if(!read)void claim()
 }
 function reset(){last=since=0;typing=false;dismiss()}
 function activity(e){
  if(e.target?.closest?.('#fbReminder'))return
  if($('fbReminder')&&((e.type==='keydown'&&!['Tab','Shift','Escape'].includes(e.key))||e.type==='input'||e.type==='pointerdown'))dismiss()
  if(done||!foreground())return
  const now=Date.now()
  if(!last||now-last>=60000)since=now
  last=now
 }
 for(const name of ['pointerdown','keydown','input','wheel','touchmove']){
  document.addEventListener(name,activity,{capture:true,passive:true})
 }
 document.addEventListener('compositionstart',()=>{typing=true})
 document.addEventListener('compositionend',()=>{typing=false})
 document.addEventListener('keydown',e=>{
  if(e.key==='Escape'&&$('fbReminder')){dismiss();e.stopPropagation()}
 },true)
 document.addEventListener('visibilitychange',()=>{if(document.hidden)reset()})
 window.addEventListener('blur',()=>{last=since=0;typing=false})
 window.addEventListener('storage',e=>{if(e.key===shownKey&&e.newValue==='1')finish()})
 if(!shown())timer=setInterval(sample,tickMs)
})()

