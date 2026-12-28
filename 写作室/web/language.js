'use strict'
;(()=>{
 addWords(`
跟随 AI 部署|Follow AI deployment|AI の設定に合わせる
跟随电脑语言|Use computer language|パソコンの言語に合わせる
`)
 // Capture only the app's original markup, before any manuscript or user data loads.
 const labels=[],controls=[]
 const initial=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT)
 for(let n=initial.nextNode();n;n=initial.nextNode()){
  const source=n.data.trim()
  if(!roomWords.has(source)||n.parentElement.closest('script,style'))continue
  labels.push(()=>{if(n.isConnected)n.data=ui(source)})
 }
 for(const element of document.querySelectorAll('[title],[placeholder],[aria-label]')){
  for(const attr of ['title','placeholder','aria-label']){
   const k=element.getAttribute(attr)
   if(k && roomWords.has(k))labels.push(()=>element.setAttribute(attr,ui(k)))
  }
 }
 for(const slot of document.querySelectorAll('.chooseLanguage')){
  slot.innerHTML=icon('globe')+'<span aria-hidden="true"></span>'+icon('chevron')+
   '<select><option value="zh" lang="zh-CN">简体中文</option><option value="en" lang="en">English</option><option value="ja" lang="ja">日本語</option><option value="auto"></option></select>'
  const select=slot.querySelector('select')
  select.addEventListener('change',()=>setLanguage(select.value,true))
  controls.push([slot,select])
 }
 function staticUI(){
  document.documentElement.lang=locales[uiLanguage]
  labels.forEach(paint=>paint())
  for(const [slot,select] of controls){
   select.value=uiLanguage
   select.querySelector('[value=auto]').textContent=ui(roomLanguage.source==='host'?'跟随 AI 部署':'跟随电脑语言')+
       ' · '+({zh:'简体中文',en:'English',ja:'日本語'})[roomLanguage.default]
   slot.querySelector('span').textContent={zh:'中文',en:'English',ja:'日本語'}[uiLanguage]
   select.setAttribute('aria-label',ui('界面语言'))
   slot.title=ui('界面语言')+' · 简体中文 / English / 日本語'
  }
 }
 staticUI()
 document.title=ui('写作室')
 document.addEventListener('DOMContentLoaded',()=>document.body.style.removeProperty('visibility'),{once:true})
 let pending='',writing=false
 // Device-local selection is immediate even when offline. Only the PC can update
 // its desktop companion and the current client's previously approved Skill link.
 async function syncNative(){
  if(!pending||writing||!H?.local||offline)return
  writing=true
  let request
  try{
   while(pending){
    request=pending
    pending=''
    const data=await api('petLanguage',{language:request})
    if(!pending&&data.locale)H.locale=data.locale
   }
  }catch{pending=pending||request}finally{writing=false}
 }
 window.addEventListener('online',syncNative)
 window.addEventListener('focus',syncNative)
 function setLanguage(lang,save){
  if(lang!=='auto'&&!Object.hasOwn(locales,lang))return
  if(save){
   try{if(lang==='auto')localStorage.removeItem(languageKey);else localStorage.setItem(languageKey,lang)}catch{}
   if(H?.local)roomLanguage.manual=lang==='auto'?'':lang
  }
  uiLanguage=lang==='auto'?roomLanguage.default:lang
  staticUI()
  if(save&&H?.local){pending=lang;syncNative()}
  const status=$('saved')
  if(status.dataset.label)status.textContent=ui(status.dataset.label)
  $('toast').textContent=''
  applyRoomTheme()
  if(B&&S){
   // Avoid reloads or touching the title, caret, current draft and prompt.
   const top=$('reading').scrollTop,list=$('list').scrollTop,inf=$('info').scrollTop
   const expanded=$('info').querySelector('details.hint')?.open
   renderBook()
   if(C){chapterLabels();meter()}else showChapter(false)
   if(expanded&&$('info').querySelector('details.hint'))$('info').querySelector('details.hint').open=true
   $('list').scrollTop=list;$('info').scrollTop=inf
   if(desktopStatus)presentDesk(desktopStatus)
   $('reading').scrollTop=top
   updateDock()
  }
  window.roomDesk?.language()
  if(live){
   motionButtons()
   $('actor').setAttribute('aria-label',ui(petNames[live.actor])+' · '+ui('轻触摸头，拖动换位置，长按或右击打开桌宠菜单'))
  }
  if($('edgePet')){$('edgePet').title=ui('点我回来');$('edgePet').setAttribute('aria-label',ui('叫桌宠回来'))}
 }
 let deferred=false
 function applyDefault(){
  deferred=false
  const next=readLanguage()
  if(next!==uiLanguage)setLanguage(next,false)
  else staticUI()
 }
 function deferIfEditing(){
  if(deferred)return
  if(!dlg.open)return applyDefault()
  deferred=true
  dlg.addEventListener('close',applyDefault,{once:true})
 }
 window.adoptRoomLanguage=policy=>{
  if(pending&&!writing&&!offline)syncNative()
  if(!policy||!Object.hasOwn(locales,policy.default)||pending||writing)return
  H.locale=policy
  const manual=policy.manual||''
  if(roomLanguage.default===policy.default&&roomLanguage.source===policy.source&&roomLanguage.manual===manual)return
  Object.assign(roomLanguage,{default:policy.default,source:policy.source,manual})
  deferIfEditing()
 }
 window.addEventListener('storage',e=>{
  if(e.key!==languageKey)return
  if(H?.local)roomLanguage.manual=e.newValue||''
  deferIfEditing()
 })
})()
