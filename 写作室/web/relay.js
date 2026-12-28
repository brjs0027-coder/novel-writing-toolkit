'use strict';
(()=>{
 addWords(`
显示更多章节|Show more chapters|さらに表示
手机稿待核对|Phone edits ready to check|スマホ原稿を確認
手机上已改好|Ready on phone|スマホで修正済み
来自手机 · 第{0}章|From phone · Ch. {0}|スマホより · 第{0}章
切换部署|Switch|切り替え
手机改稿|Phone inbox|スマホ原稿
交给电脑|Send to PC|PC に渡す
已到电脑|On PC|PC 保存済み
手机改稿已更新或已处理，请刷新后重试|The phone draft changed or was handled. Refresh and try again.|スマホ原稿が更新済み、または処理済みです。再読み込みしてください。
请在电脑上提交手机改稿|Submit phone edits on the computer.|スマホ原稿はパソコンから送信してください。
请选择审稿或按批注修订|Choose a review or a revision.|講評かコメントに沿った修正を選んでください。
书稿或技能已变化，请重新打开任务。|The manuscript or skills changed. Reopen the task.|原稿またはスキルが変わりました。タスクを開き直してください。
返回核对|Back to preview|確認に戻る
核对手机改稿|Check phone edits|スマホの変更を確認
待处理 {0} 章|{0} pending|未処理 {0} 章
已存到电脑，等待核对|Saved on the computer for review|PC に保存済み・確認待ち
已改好|Ready|修正済み
已同步|Synced|同期済み
版本有变化|Version changed|版に変更あり
连接手机|Pair phone|スマホを接続
本章已改好|Mark chapter ready|修正完了
将本章加入待处理|Add chapter to inbox|この章を追加
已加入电脑的手机改稿箱，尚未发送给 AI。|Added to the computer’s inbox. Nothing has been sent to AI.|PC の受信箱に追加しました。AI には未送信です。
手机保存后自动出现在这里，选一章就能传给 AI。|Edits saved on your phone appear here. Pick a chapter to send it to AI.|スマホで保存した原稿が届きます。話を選んで AI に送れます。
查看改稿|View edits|修正を確認
手机保存后已写入电脑书库。点「本章已改好」可置顶，回电脑从「手机改稿」提交给 AI。|Your edits are saved on the computer. Mark the chapter ready to pin it, then open Phone inbox on the computer to submit to AI.|PC の書庫に保存されます。「修正完了」で先頭に表示し、PC の「スマホ原稿」から AI に送れます。
还没有待处理的章节|No chapters waiting|未処理の章はありません
用手机修改同一书库，或把之前改好的本章加到这里。|Edit on a paired phone, or add a chapter you’ve already revised.|スマホで編集するか、編集済みの章を追加してください。
按书名或章节查找|Find a book or chapter|作品名・章で検索
没有匹配的改稿|No matching drafts|該当する原稿はありません
查看新版|Check latest|最新版を確認
继续改稿|Keep editing|編集を続ける
已处理|Dismiss|処理済み
只从待处理列表移除，书稿和批注会保留。|Remove from the inbox only. The text and notes are kept.|一覧からだけ外します。本文とコメントは残ります。
确认移除|Remove from inbox|一覧から外す
改稿已更新，点击刷新|Updates available. Refresh|更新があります。再読み込み
回到改稿箱|Back to inbox|受信箱へ戻る
只要审稿意见|Review only|講評のみ
核对改动并修订|Compare & revise|変更を確認して修正
采用当前版本|Use latest version|最新版を使用
这章在手机交稿后又被改过。下面是书库最新版本，请核对后再继续。|This chapter changed after handoff. Check the latest library version below before continuing.|送信後に変更されました。以下の最新版を確認してください。
本书使用的 Skill|Skills for this book|作品のスキル
更换 Skill|Change skills|スキルを変更
沿用作品偏好|Book preferences|作品の設定
本章正文|Chapter text|本文
AI 仅提供审稿意见，或按批注生成修订稿。采用修订稿前会请你确认。|Request feedback or a revision based on your notes. You approve revisions before they replace the text.|講評のみ、またはコメントに沿った修正案を依頼できます。本文の反映前に確認します。
另有进行中的任务，先到任务页处理。|Handle the active task first.|進行中のタスクを先に処理してください。
打开当前任务|Open active task|進行中のタスク
连接中断，修改暂存于此设备。恢复连接后再交稿。|Disconnected. Edits are on this device. Reconnect before handing off.|切断中です。変更はこの端末にあります。再接続後にお渡しください。
保留在待处理列表，提交成功后自动移除。|Stays in your inbox until queued successfully.|タスクの登録に成功するまで一覧に残ります。
章节有 {0} 条批注|{0} chapter notes|コメント {0} 件
交给 AI 修订|Revise with AI|AI で修正
选择审稿或修订。修订稿经你确认后才会写回。|Choose feedback or revision. Only approved revisions replace the text.|講評か修正を選びます。承認した修正だけが反映されます。
下一步 · 按批注修订|Next · Revise with notes|次へ · コメントで修正
更新列表|Refresh|更新
当前版本已加入待处理|Latest version in inbox|最新版を追加済み
正在读取改稿…|Loading changes…|変更を読み込み中…
`)
 const button=$('relayButton'), changed='手机改稿已更新或已处理，请刷新后重试'
 const tr=panelUi
 let list=[],seq=0,pending=false,signature='',session=0,match='',limit=40,painted=''
 const entry=id=>list.find(item=>item.id===+id)
 const here=()=>list.find(x=>x.b===bookId&&x.n===C?.n)
 const inView=el=>dlg.open&&el?.isConnected
 const current=()=>H?.local?list.find(x=>x.b===bookId&&x.n===C?.n&&!x.stale&&x.chapterRev===C.rev):null
 function paint(){
  if(!H)return
  const badge=$('shelfInbox')
  badge.hidden=!list.length;badge.textContent=list.length||''
  if(!B)return
  const small=mobile()||document.body.classList.contains('fold')
  const parent=mobile()?$('mobile'):small?$('compactRelay'):$('relaySlot')
  if(button.parentElement!==parent)parent.append(button)
  const item=here()
  const label=H.local?'手机改稿':item&&!item.stale&&item.currentRev===C.rev&&!dirty?'已到电脑':'交给电脑'
  const n=list.length
  const html=icon(H.local?'mail':label==='已到电脑'?'check':'phone')+'<span>'+tr(label)+'</span>'+
    (n&&H.local?'<strong>'+Math.min(n,99)+(n>99?'+':'')+'</strong>':!small?icon('forward'):'')
  if(painted!==html){button.innerHTML=html;painted=html}
  button.title=ui('手机改稿')+' · '+ui('待处理 {0} 章',n)
  button.hidden=false
  button.classList.toggle('received',!!n)
  document.body.classList.toggle('pairedWriter',!H.local)
  const tip=$('relayQuick')
  if(tip){
   const recent=current()
   tip.hidden=!recent||dirty||blocked||!!active()
   if(!tip.hidden){
    tip.dataset.v=recent.id
    const message=ui('来自手机 · 第{0}章',recent.n)
    if(tip.dataset.message!==message){
     tip.dataset.message=message
     tip.innerHTML=icon('phone')+'<b>'+E(message)+'</b><span>'+tr('查看改稿')+'</span>'+icon('forward')
    }
   }
  }
  const nums=new Set(list.filter(x=>x.b===bookId).map(x=>x.n))
  for(const el of $('list').querySelectorAll('[data-act=jump]')){
   el.classList.toggle('fromPhone',nums.has(+el.dataset.v))
  }
 }
 function accept(data,number){
  if(number!==seq)return
  list=data
  const fingerprint=JSON.stringify(list)
  const inbox=$('relayInbox')
  if(inView(inbox)&&inbox.signature!==fingerprint&&$('relayUpdates'))$('relayUpdates').hidden=false
  const view=$('relayPreview')
  if(inView(view)&&view.record){
   const old=view.record,x=entry(old.id)
   if(!x||old.chapterRev!==x.chapterRev||old.currentRev!==x.currentRev){
    $('relayChanged').hidden=false
    for(const el of view.querySelectorAll('[data-act=relayEdit],[data-act=relayReview],[data-act=relayLatest]'))el.disabled=true
   }
  }
  signature=fingerprint;paint()
 }
 async function read(){
  const number=++seq
  accept(await api('relayList'),number)
 }
 async function poll(){
  if(pending||!key||!H||offline||document.hidden)return
  pending=true
  try{await read();return true}catch{}finally{pending=false}
 }
 const titleLine=x=>ui('第{0}章',x.n)+'　'+x.chapter
 const status=x=>x.stale?'版本有变化':x.marked?'已改好':'已同步'
 const label=x=>'<span class="relayPill '+(x.stale?'outdated':x.marked?'marked':'')+'">'+tr(status(x))+'</span>'
 const counts=x=>tr('{0} 字',x.chars.toLocaleString(locales[ui.lang]))+' · '+tr('章节有 {0} 条批注',x.notes)
 function cards(){
  const needle=match.trim().toLowerCase()
  const rows=list.filter(x=>(x.title+' '+titleLine(x)).toLowerCase().includes(needle))
  $('relayRows').innerHTML=rows.slice(0,limit).map(x=>
    '<article><div class="relayItem"><div class="relayNumber">'+String(x.n).padStart(2,'0')+'</div><div class="relayBook">'+
    '<small>'+E(x.title)+' · '+E(fmt(x.stamp))+'</small><b>'+E(x.chapter||ui('第{0}章',x.n))+'</b><small>'+counts(x)+'</small></div>'+label(x)+'</div>'+
    '<div class="relayTools">'+(H.local?btn('relayDismiss','已处理','link',x.id):'')+
    btn('relayOpen',H.local?x.stale?'查看新版':'查看改稿':'继续改稿','minor',x.id,'forward')+
    (H.local&&!x.stale?'<label class="check relayLearn"><input type="checkbox" checked>'+tr('自动完善我的 Skill')+'</label>'+btn('relayQuick','传给 AI','primary',x.id,'send'):'')+'</div></article>'
  ).join('')||'<div class="relayEmpty">'+icon('mail')+'<b>'+tr(list.length?'没有匹配的改稿':'还没有待处理的章节')+'</b>'+
     (!list.length&&H.local?'<small>'+tr('用手机修改同一书库，或把之前改好的本章加到这里。')+'</small>':'')+'</div>'
  if(rows.length>limit)$('relayRows').insertAdjacentHTML('beforeend',btn('relayMore',ui('显示更多章节')+' · '+limit+' / '+rows.length,'minor'))
 }
 acts.relayMore=()=>{
  const pos=$('panel').scrollTop
  limit+=40;cards();$('panel').scrollTop=pos
 }
 async function inbox(keep=false){
  if(!keep){match='';limit=40}
  const token=++session
  if(offline)return msg('连接中断，修改暂存于此设备。恢复连接后再交稿。')
  await flush()
  if(token!==session||blocked)return
  modal('手机改稿','<div id="relayInbox">'+tr('正在读取改稿…')+'</div>')
  const node=$('relayInbox')
  try{await read()}catch(e){if(inView(node))node.innerHTML=btn('relay','更新列表','minor','','sync');throw e}
  if(!inView(node)||token!==session)return
  const item=here(),done=item&&!item.stale&&item.marked&&item.currentRev===C.rev
  node.signature=signature
  node.innerHTML='<div class="relayHeader"><div class="relaySign">'+icon(H.local?'mail':'phone')+'</div><div><h3>'+
   tr('待处理 {0} 章',list.length)+'</h3><p>'+tr(H.local?'手机保存后自动出现在这里，选一章就能传给 AI。':'手机保存后已写入电脑书库。点「本章已改好」可置顶，回电脑从「手机改稿」提交给 AI。')+
   '</p></div></div>'+(H.local?'<details id="phoneSetup"><summary>'+icon('phone')+tr('连接手机')+'</summary>'+phoneControls()+'</details>':'')+
   '<div class="relayTools">'+
   (C&&(!H.local||!item)?(done?'<small>'+tr('当前版本已加入待处理')+'</small>':btn('relayMark',ui(H.local?'将本章加入待处理':'本章已改好')+' · '+ui('第{0}章',C.n),H.local?'minor':'primary','','check')):'')+
   '<button data-act="relayRefresh" aria-label="'+tr('更新列表')+'" title="'+tr('更新列表')+'">'+icon('sync')+'</button></div>'+
   '<button hidden id="relayUpdates" class="minor" data-act="relayRefresh">'+tr('改稿已更新，点击刷新')+'</button>'+
   (list.length>4||match?'<input type="search" id="relaySearch" placeholder="'+tr('按书名或章节查找')+'" aria-label="'+tr('按书名或章节查找')+'" value="'+E(match)+'">':'')+
   '<div id="relayRows"></div>'
  if($('relaySearch'))$('relaySearch').oninput=e=>{match=e.target.value;limit=40;cards()}
  cards()
 }
 acts.relay=()=>inbox()
 acts.relayRefresh=()=>inbox(true)
 acts.relayMark=async(_,el)=>{
  if(!C||dirty||blocked)throw Error(changed)
  el.disabled=true
  try{
   await api('relayMark',{chapterRev:C.rev})
   if(el.isConnected&&dlg.open){await inbox();msg('已加入电脑的手机改稿箱，尚未发送给 AI。')}
  }finally{el.disabled=false}
 }
 acts.relayDismiss=(id,el)=>{
  const x=entry(id)
  if(!x||!H.local)return msg(changed)
  const tools=el.closest('.relayTools')
  tools.innerHTML='<small>'+tr('只从待处理列表移除，书稿和批注会保留。')+'</small>'+btn('relayRefresh','取消','link')+btn('relayRemove','确认移除','minor',id)
  tools.record=x
 }
 acts.relayRemove=async(id,el)=>{
  const x=el.closest('.relayTools')?.record
  if(!x||x.id!==+id||!H.local)return msg(changed)
  el.disabled=true
  try{await api('relayDismiss',{relayId:x.id,chapterRev:x.chapterRev});if(inView(el))await inbox(true)}
  finally{el.disabled=false}
 }
 function banner(x){
  return '<div class="relayHeader taskRelay"><div class="relaySign">'+icon('phone')+'</div><div><b>'+tr('手机改稿')+' · '+tr('第{0}章',x.n)+'</b><small>'+tr('保留在待处理列表，提交成功后自动移除。')+'</small></div></div>'
 }
 function isSame(x){
  return x&&x.b===bookId&&x.n===C?.n&&x.currentRev===C.rev&&!dirty&&!blocked&&!changing
 }
 function action(x,check){
  if(x.stale)return btn('relayLatest','采用当前版本','primary',x.id,'check')
  if(active())return '<small>'+tr('另有进行中的任务，先到任务页处理。')+'</small>'+btn('task','打开当前任务','primary',active().id)
  if(!check.ready)return btn('deployment','AI 部署','primary','','settings')
  return btn('relayEdit','传给 AI','primary',x.id,'send')
 }
 function displayPreview(x,host,check,catalog){
  const skillNames=activeSkills().map(key=>{const item=catalog.find(y=>y.key===key);return '<span title="'+E(skillDisplayKey(key))+'">'+E(item?.title||skillDisplayKey(key))+(item?.title && item.title!==skillDisplayKey(key)?'<small> · '+E(skillDisplayKey(key))+'</small>':'')+'</span>'}).join('')||'<small>'+tr('沿用作品偏好')+'</small>'
  const hostName=[ui(host.label),host.model].filter(Boolean).join(' · ')
  const rows=C.notes.length?paragraphsOf(C.body):[]
  const notes=C.notes.map(note=>'<div class="relayNote"><small>'+E(noteLabel(C.body,note,rows))+'</small>'+(note.quote?'<q>'+E(note.quote)+'</q>':'')+'<p>'+E(note.note)+'</p></div>').join('')
  const html='<div id="relayPreview"><div class="relayTools">'+btn('relayRefresh','回到改稿箱','link','','mail')+label(x)+'</div>'+
   '<div class="relayHeader"><div class="relaySign">'+icon('bookmark')+'</div><div><small>'+E(x.title)+'</small><h3>'+E(titleLine(x))+'</h3><small>'+counts(x)+' · '+E(fmt(x.stamp))+'</small></div></div>'+
   (x.stale?'<p class="relayCaution">'+tr('这章在手机交稿后又被改过。下面是书库最新版本，请核对后再继续。')+'</p>':'')+
   '<button class="minor" data-act="relayRefresh" id="relayChanged" hidden>'+tr('改稿已更新，点击刷新')+'</button>'+
   '<div class="relayReview"><div><div class="relayTools"><b>'+tr('本章正文')+'</b>'+btn('relayRead','继续改稿','link','','pen')+'</div>'+
   '<div class="relayProse" tabindex="0">'+E(C.body)+'</div></div><aside><div class="relayTools"><b>'+tr('AI 部署')+'</b>'+btn('deployment','切换部署','link','','settings')+'</div>'+
   '<div class="relayHost"><b>'+E(hostName)+'</b><small class="'+(check.ready?'':'relayCaution')+'">'+E(deploymentStatus(check))+'</small></div>'+
   '<div class="relayTools"><b>'+tr('本书使用的 Skill')+'</b>'+btn('relaySkills','更换 Skill','link')+'</div><div class="relaySkills">'+skillNames+'<small class="relayLocale">'+E(skillLocaleSummary(skillProfile()))+'</small>'+(S.habits?.used?'<small class="relayLocale">'+tr(habitDesk.title(S.habits))+'</small>':'')+'</div>'+
   '<div class="relayTools"><b>'+tr('本章批注 · {0} 条',C.notes.length)+'</b></div><div class="relayNotes">'+(notes||'<small>'+tr('还没有批注。')+'</small>')+'</div></aside></div>'+
   '<div class="relayBottom"><small>'+tr('选择审稿或修订。修订稿经你确认后才会写回。')+'</small><div class="relayTools">'+action(x,check)+'</div></div></div>'
  modal('核对手机改稿',html,true)
  $('relayPreview').record=x
  $('relayPreview').binding=JSON.stringify([host.host,host.model])
 }
 acts.relayQuick=(id,el)=>acts.relayOpen(id,el,true,el?.closest('.relayTools')?.querySelector('.relayLearn input')?.checked??true)
 acts.relayOpen=async (id,el,quick=false,improve=true)=>{
  const token=++session
  await flush()
  if(token!==session||blocked)return
  const old=entry(id)
  await read()
  const x=entry(id)
  if(token!==session)return
  if(!x||old&&old.chapterRev!==x.chapterRev){await inbox(true);return msg(changed)}
  if(!H.local)return goBook(x.b,x.n)
  modal('核对手机改稿','<p id="relayWait">'+tr('正在读取改稿…')+'</p>')
  const wait=$('relayWait')
  try{
   const {current:host,check}=await api('deployment',{currentOnly:true})
   if(!inView(wait)||token!==session)return
   if(host.host!==H.host.host||host.model!==H.host.model)await connect()
   if(!inView(wait)||token!==session)return
   await openBook(x.b,x.n)
   if(!inView(wait)||token!==session||blocked)return
   if(!isSame(x))throw Error(changed)
   if(quick&&!x.stale&&check.ready&&!active()&&H.host.host===host.host&&H.host.model===host.model){
    mapTab('paper')
    return window.makeRevision(x,improve)
   }
   const catalog=activeSkills().length?await api('skillCatalog').catch(()=>[]):[]
   if(!inView(wait)||token!==session||blocked)return
   if(!isSame(x))throw Error(changed)
   mapTab('paper')
   displayPreview(x,host,check,catalog)
  }catch(err){
   if(inView(wait))wait.innerHTML=btn('relayRefresh','回到改稿箱','minor')
   throw err
  }
 }
 acts.relayJump=id=>acts.relayOpen(id)
 acts.relayRead=()=>{closePane();mapTab('paper')}
 acts.relaySkills=async()=>{
  const x=$('relayPreview').record
  await acts.skills()
  const panel=$('skillPicker')
  if(panel&&dlg.open)panel.relay=x.id
 }
 acts.relayLatest=async id=>{
  const x=$('relayPreview').record
  if(!isSame(x))throw Error(changed)
  const state=await api('relayMark',{chapterRev:C.rev})
  await read()
  await acts.relayOpen(state.id)
 }
 async function prepare(id,editing){
  const view=$('relayPreview'),x=view.record
  if(x.id!==+id||x.stale||!isSame(x))throw Error(changed)
  const [pulse,{current:host,check}]=await Promise.all([api('pulse'),api('deployment',{currentOnly:true})])
  if(!inView(view))return
  if(!check.ready||view.binding!==JSON.stringify([host.host,host.model])||view.binding!==JSON.stringify([H.host.host,H.host.model]))return acts.relayOpen(x.id)
  if(pulse[0]!==rev||!isSame(x))return msg(changed)
  return window.relayHandoff(x,editing?'edit':'review')
 }
 acts.relayEdit=id=>prepare(id,true)
 acts.relayReview=id=>prepare(id,false)
 window.relayBox={poll,paint,banner,current}
 let fingerprint=null
 async function heartbeat(){
  if(!key||!H||offline||document.hidden||pending)return
  try{
   const state=await api('relayPulse',{deliveries:true})
   window.craftStudio?.badge(state.deliveries)
   if(fingerprint!==state.token||list.length!==state.count){
    if(await poll())fingerprint=state.token
   }
  }catch{}
 }
 window.addEventListener('focus',poll)
 document.addEventListener('visibilitychange',poll)
 setInterval(heartbeat,4500)
 if(B){paint();poll()}
})()
