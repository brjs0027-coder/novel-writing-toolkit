'use strict'
function skillDisplayKey(key){
 const split=key.indexOf('/')
 return split<0?key:ui(key.slice(0,split))+key.slice(split)
}
function deployCaption(){
 if(!H||!B)return
 $('ai').textContent=ui(H.host.label)
 $('hostSwitch').title=ui('{0} 部署',ui(H.host.label))
 $('hostSwitch').setAttribute('aria-label',$('hostSwitch').title)
 const skills=activeSkills(),profile=skillProfile()
 $('pickSkills').querySelector('span').textContent=ui('选择 Skill')
 const count=$('skillCount')
 count.hidden=!(skills.length||profile.disabled.length)
 count.textContent=String(skills.length)
 $('pickSkills').title=[ui('管理与搭配 Skill'),skillLocaleSummary(profile),skills.length?skills.map(skillDisplayKey).join(ui('、')):ui('选择和搭配技能')].join('\n')
}
addWords(`
当前使用|In use|使用中
重新检测|Check again|再検出
正在检测本机…|Checking this computer…|パソコンを確認中…
仅检查程序入口和本机模型列表，不发稿、不调用模型。|Checks executables and the local model list only. No text is sent and no model is run.|プログラムとローカルモデル一覧だけを確認します。原稿は送信せず、モデルも実行しません。
命令行入口已找到|CLI found|CLI を検出
本机列表中有此模型|Model listed locally|一覧にモデルあり
本机程序入口已变更，请重新绑定|CLI changed. Reconnect the client.|CLI が変わりました。再接続してください
所选模型已不在本机列表|Model no longer listed|モデルが一覧から消えました
Ollama 检测超时|Ollama check timed out|Ollama の確認がタイムアウトしました
未连接到本机 Ollama|Local Ollama is offline|ローカルの Ollama に接続できません
无法读取本机模型列表|Cannot read the local model list|ローカルモデル一覧を取得できません
本机模型列表为空|No local models listed|ローカルモデルなし
其他窗口已切换部署，请重新检测|Another window changed the client. Check again.|別の画面で接続先が変わりました。再検出してください
请先检查 {0} 命令能否在这台电脑上使用，再重新检测。|Make sure the {0} command is available on this computer, then check again.|まずこのパソコンで {0} コマンドが使えるか確認し、再検出してください。
请确认本机的 Ollama 服务已启动，然后重新检测。|Make sure Ollama is running on this computer, then check again.|このパソコンで Ollama が起動しているか確認し、再検出してください。
已连接 Ollama，请先准备一个本地模型。|Ollama is connected. Add a local model to continue.|Ollama に接続しました。先にローカルモデルを用意してください。
请选择列表中的模型|Choose a listed model|一覧からモデルを選択
仅检查 {0} 入口，未验证登录、模型权限或额度。提交稿件可能使用云端服务。|Checks for {0} only. Sign-in, model access and quota are unverified. Submissions may use cloud services.|{0} の有無のみ確認します。ログイン、モデル権限、利用枠は未確認です。原稿の送信時にクラウドを使う場合があります。
将请求发送给本机 Ollama。列表只说明模型名称可见，未试运行。|Requests go to Ollama on this computer. The list confirms model names only. No generation test was run.|このパソコンの Ollama にリクエストを送ります。一覧で名前だけを確認し、モデルは実行していません。
切换后，电脑和配对手机的新任务都使用此部署。暂停的任务需切回原部署继续。|Switching affects new tasks on this computer and paired phones. Resume paused tasks with their original client and model.|切り替え後はこのパソコンとペアリングした携帯の新規タスクに反映されます。一時停止中のタスクは元の接続先とモデルに戻して再開してください。
正在使用此部署|Already in use|使用中の設定です
无法完成本机检查，请重新检测。|Local check failed. Try again.|パソコンの確認に失敗しました。再検出してください。
连接地址|Local endpoint|接続先
部署默认语言|Deployment language|初期表示言語
使用当前语言|Use my language|現在の言語を使う
新设备会以此语言打开，手动选择的语言保留。|New devices start in this language. Manual choices stay in place.|新しい端末はこの言語で開きます。手動の選択は維持されます。
`)
function deploymentStatus(check){
 if(check?.status==='available')return ui(check.host==='ollama'?'本机列表中有此模型':'命令行入口已找到')
 return ui(({missing:'未找到客户端',changed:'本机程序入口已变更，请重新绑定',model_missing:'所选模型已不在本机列表',
  timeout:'Ollama 检测超时',offline:'未连接到本机 Ollama',invalid:'无法读取本机模型列表',empty:'本机模型列表为空'})[check?.status]||
  '无法完成本机检查，请重新检测。')
}
acts.deployment=async()=>{
 const ticket=dlg.open&&$('relayPreview')?.record?.id
 const back=dlg.open&&H.local&&$('requestPane')?.remember?.()
 if(!H.local)return modal('当前部署',`<div id="pairedDeployment" class="stack">
  <div class="box"><b>${E(ui(H.host.label))} · ${E(modelLabel(H.host.model)||ui('默认模型'))}</b>
  <p>${E(ui('这台设备跟随电脑上的 {0}。在部署电脑上切换客户端。可以在这里选择本书的写作技能。',ui(H.host.label)))}</p></div>
  ${B?btn('skills','选择 Skill','primary'):''}</div>`)
 await flush()
 let state,selected,checking=false,savingHost=false
 const drafts=new Map()
 modal('AI 部署',`<div id="deploySheet" class="stack">
 ${ticket?'<div>'+btn('relayOpen','返回核对','link',ticket,'mail')+'</div>':''}
 ${back?'<div><button type="button" id="returnToWriting" class="link">'+E(ui('返回续写'))+'</button></div>':''}
 <div class="deploySummary"><div role="status" id="deployStatus"></div>
 <button type="button" id="recheckHost" class="minor" title="${E(ui('仅检查程序入口和本机模型列表，不发稿、不调用模型。'))}">${icon('sync')}${E(ui('重新检测'))}</button></div>
 <div id="hosts"></div><div id="hostModel"></div>
 <small id="hostMsg" role="status"></small>
 <div class="deployApply"><small>${E(ui('切换后，电脑和配对手机的新任务都使用此部署。暂停的任务需切回原部署继续。'))}</small>
 <button type="button" id="bindClient" class="primary" disabled>${E(ui('使用此部署'))}</button></div>
 <div id="deploymentLocale" class="deploySummary"></div>
 <section id="externalSettings" class="box" hidden></section></div>`)
 const root=$('deploySheet'),valid=()=>dlg.open&&root.isConnected
 if(back)$('returnToWriting').onclick=()=>{if(!savingHost)back().catch(e=>msg(e.message))}
 function languageInfo(){
  const fallback=H.locale?.default||roomLanguage.default
  const field=$('deploymentLocale')
  field.innerHTML='<div><b>'+E(ui('部署默认语言'))+' · '+E(ui(({zh:'简体中文',en:'英语',ja:'日语'})[fallback]))+
   '</b><br><small>'+E(ui('新设备会以此语言打开，手动选择的语言保留。'))+'</small></div>'
  if(fallback===uiLanguage)return
  const apply=document.createElement('button')
  apply.id='useMyLanguage';apply.className='minor';apply.type='button';apply.textContent=ui('使用当前语言')
  apply.onclick=async()=>{
   apply.disabled=true
   try{
    const data=await api('deploymentLanguage',{language:uiLanguage,expected:[H.host.host,H.host.model]})
    window.adoptRoomLanguage(data.locale)
    if(valid())languageInfo()
   }catch(err){if(valid()){apply.disabled=false;msg(err.message)}}
  }
  field.append(apply)
 }
 languageInfo()
 const text=(k,...args)=>E(ui(k,...args))
 const remember=()=>{if(selected&&$('modelName')&&(selected!=='ollama'||$('modelName').value))drafts.set(selected,$('modelName').value)}
 const entry=()=>state.choices.find(c=>c.host===selected)
 function controls(){
  const button=$('bindClient'),field=$('modelName')
  const same=state?.check.ready&&state.current.host===selected&&state.current.model===(field?.value||'').trim()
  button.disabled=checking||savingHost||!state||!entry().ready||same||selected==='ollama'&&!field?.value
  button.textContent=ui(same?'正在使用此部署':'使用此部署')
  $('recheckHost').disabled=checking||savingHost
  $('hosts').inert=$('hostModel').inert=checking||savingHost
 }
 function paint(){
  const it=entry(),local=selected==='ollama',same=state.current.host===selected
  const previous=drafts.get(selected)??(same&&state.current.model!=='@chat'?state.current.model:'')
  for(const b of $('hosts').children)b.setAttribute('aria-pressed',b.dataset.host===selected)
  let info=''
  if(local){
   const exact=it.models.includes(previous),alias=!previous.split('/').pop().includes(':')&&it.models.includes(previous+':latest')
   const options=[...it.models]
   if(previous&&alias&&!exact)options.unshift(previous)
   const missing=previous&&!exact&&!alias
   if(!options.length||missing)options.unshift(['',ui('请选择列表中的模型')])
   $('hostModel').innerHTML=select('modelName','已安装的模型',options,missing?'':previous)
   const hint=it.ready?'将请求发送给本机 Ollama。列表只说明模型名称可见，未试运行。':
    it.status==='empty'?'已连接 Ollama，请先准备一个本地模型。':'请确认本机的 Ollama 服务已启动，然后重新检测。'
   info=ui(hint)+' '+ui('连接地址')+' · 127.0.0.1:11434'
  }else{
   $('hostModel').innerHTML=field('modelName','模型名（留空使用客户端默认值）',previous,'text','maxlength="100" autocomplete="off"')
   const command=({antigravity:'agy',claude:'claude',codex:'codex'})[selected]
   info=ui(it.ready?'仅检查 {0} 入口，未验证登录、模型权限或额度。提交稿件可能使用云端服务。':'请先检查 {0} 命令能否在这台电脑上使用，再重新检测。',command)
  }
  $('hostMsg').textContent=info
  $('hostMsg').classList.toggle('deployWarning',!it.ready)
  $('modelName').disabled=!it.ready
  $('modelName').oninput=$('modelName').onchange=controls
  controls()
 }
 async function probe(){
  if(!valid()||savingHost||checking)return
  remember()
  checking=true
  controls()
  $('panel').querySelector('.notice')?.remove()
  const area=$('deployStatus')
  area.textContent=ui('正在检测本机…')
  try{
   const next=await api('deployment')
   if(!valid())return
   state=next
   selected=selected||state.current.host
   const {current,check}=state
   area.innerHTML='<div><b>'+text('当前使用')+' · '+text(current.label)+'</b> <span>'+E(modelLabel(current.model)||ui('默认模型'))+'</span></div>'+
    '<small class="deployTag" data-ready="'+check.ready+'">'+E(deploymentStatus(check))+'</small>'
   $('hosts').innerHTML=state.choices.map(c=>`<button type="button" data-host="${E(c.host)}">
    <b>${text(c.label)}${c.host===current.host?'<span class="inUse">'+text('当前使用')+'</span>':''}</b>
    <small class="deployTag" data-ready="${c.ready}">${E(c.host==='ollama'&&c.ready?ui('{0} 个本地模型',c.models.length):deploymentStatus(c))}</small></button>`).join('')
   for(const b of $('hosts').children)b.onclick=()=>{
    if(selected===b.dataset.host)return
    remember();selected=b.dataset.host;paint()
   }
   paint()
   if(typeof presentAgEvents==='function')presentAgEvents().catch(err=>{if(valid())msg(err.message)})
  }catch(err){
   if(!valid())return
   state=null
   area.textContent=ui('无法完成本机检查，请重新检测。')
   for(const id of ['hosts','hostModel','hostMsg'])$(id).replaceChildren()
   msg(err.message)
  }finally{
   checking=false
   if(valid())controls()
  }
 }
 $('recheckHost').onclick=probe
 $('bindClient').onclick=async()=>{
  if(!state||!valid()||checking||savingHost||$('bindClient').disabled)return
  savingHost=true
  controls()
  try{
   await api('setDeployment',{host:selected,model:value('modelName'),expected:[state.current.host,state.current.model]})
   await connect()
   if(valid()&&ticket)await acts.relayOpen(ticket)
   else if(valid()){
    if(B)await refresh()
    roomDesk.refresh()
    if(valid()){if(back)await back();else closePane()}
   }
   msg(ui('已切换到 {0}',ui(H.host.label)))
  }catch(err){
   if(valid())msg(err.message)
  }finally{
   savingHost=false
   if(valid())controls()
  }
 }
 await probe()
}
acts.translateBook=async(draft)=>{
 await flush()
 if(active())return acts.task(active().id)
 if(!S.chapters.length)return msg('先添加一章正文')
 const n=S.chapters.length,skills=activeSkills(),profile=skillProfile()
 let budget=1
 modal('一键翻译',`<div class="stack" id="translator">
 <div class="box"><b>${E(B.title)} · ${E(ui('共 {0} 章',n))}</b><p>${E(ui('由 {0} 分章翻译。译文会另存为一本新书，保留原稿。',ui(H.host.label)))}</p></div>
 <div id="trScope"></div>
 ${select('language','译成',['日语','英语','繁体中文','简体中文','韩语','法语','德语','西班牙语','俄语','意大利语','葡萄牙语','其他'],'日语')}
 <input id="customLang" hidden placeholder="${E(ui('目标语言'))}">
 <div class="box trCraft"><div class="row"><label class="check"><input type="checkbox" id="trAutoSkill" ${draft?.autoTranslate===false?'':'checked'}>${E(ui('自动搭配翻译 Skill'))}</label><em></em>${btn('skills','更换组合','link','','layers')}</div>
 <p id="trChosen" role="status"></p></div>
 ${area('trInstructions','译名表与翻译要求（可选）','',3)}
 <small><span id="trEstimate"></span> ${H.host.host!=='ollama'?E(ui('正文将发送到所选客户端，可能使用云端额度。')):''}</small>
 <div class="row end"><button id="beginTranslation" class="primary">${E(ui('一键翻译'))}</button></div></div>`)
 let seq=0,planned=null,timer,selected=[],busy=false
 const root=$('translator'),trigger=$('beginTranslation')
 const lang=()=>value('language')==='其他'?value('customLang').trim():value('language')
 const state=()=>({target:lang(),autoTranslate:$('trAutoSkill').checked,language:uiLanguage,chapters:selected.length===n?'all':chapterPicker.compact(selected)})
 async function matchSkills(){
  if(!root.isConnected||!dlg.open||busy)return
  const id=++seq
  planned=null;trigger.disabled=true;clearTimeout(timer)
  const opts=state()
  if(!selected.length||!opts.target){$('trChosen').textContent='';return}
  $('trChosen').textContent=ui('正在匹配 Skill…')
  timer=setTimeout(async()=>{
   if(!root.isConnected||!dlg.open||id!==seq)return
   try{
    const result=await api('translationSkills',opts)
    if(!root.isConnected||!dlg.open||id!==seq)return
    $('trChosen').textContent=result.names.length?ui('本次使用 {0}',result.names.map(v=>ui(v)).join(ui('、'))):ui('使用基础翻译指令')
    planned={...opts,translationKeys:result.keys}
    trigger.disabled=false
   }catch(err){if(root.isConnected&&id===seq)$('trChosen').textContent=ui(err.message)}
  },110)
 }
 $('language').onchange=()=>{$('customLang').hidden=value('language')!=='其他';matchSkills()}
 $('customLang').oninput=matchSkills
 $('trAutoSkill').onchange=matchSkills
 const picker=chapterPicker.mount($('trScope'),S.chapters,C?.n,draft?.scope||'all',nums=>{
  const size=nums.reduce((sum,k)=>sum+Math.max(1,Math.ceil(S.chapters[k-1].chars/2200)),0)
  $('trEstimate').textContent=ui('已选 {0} 章',nums.length)
  budget=Math.min(200,Math.max(1,Math.ceil(size*1.15)))
  trigger.textContent=ui(H.host.label)+' · '+ui('翻译这 {0} 章',nums.length)
  selected=nums
  matchSkills()
 })
 if(draft?.book===bookId){
  for(const [id,text] of Object.entries(draft.fields))$(id).value=text
  $('language').onchange()
 }
 $('beginTranslation').onclick=async e=>{
  if(!planned||busy||planned.chapters!==picker.spec||planned.target!==lang())return matchSkills()
  const el=e.currentTarget;el.disabled=true;busy=true;root.inert=true
  try{
   const id=await api('submit',{kind:'translate',...planned,ask:value('trInstructions'),cap:budget,delay:0,host:JSON.stringify([H.host.host,H.host.model])})
   side='jobs';await refresh();await acts.task(id)
  }catch(e){msg(e.message)}finally{root.inert=false;busy=false;if(root.isConnected)matchSkills()}
 }
}

acts.bookFolders=async()=>{
 if(!H.local)return acts.home()
 await flush()
 let s=await api('novelLibrary')
 modal('本地书库','<section id="novels" class="stack"></section>',true)
 const panel=$('novels')
 let timer,opId=0
 const cmd=(action,text,it,cl='minor')=>'<button class="'+cl+'" data-novel="'+action+'" data-key="'+E(it.id)+'">'+E(ui(text))+'</button>'
 const states={ready:'待入库',review:'待确认',excluded:'已忽略',missing:'未找到源稿',imported:'已入库',duplicate:'书库已有'}
 function draw(){
  if(!dlg.open||$('novels')!==panel)return
  const entries=s.items.filter(it=>it.status!=='excluded').sort((a,b)=>(b.status==='imported')-(a.status==='imported'))
  const list=it=>`<article class="novelRow"><div class="shelfStatus"><h4>${E(it.title)}</h4><span class="pill">${E(ui(states[it.status]||'待确认'))}</span>
  <small>${E(ui(it.origin))} · ${E(ui('{0} 章 · {1} 字',it.chapters,(+it.chars).toLocaleString()))}</small></div>
  <details><summary>${E(ui('查看文件位置'))}</summary>${E(it.source)}<p>${E(it.folder)}</p></details>
  ${it.sourceChanged?'<p>' +E(ui('原文件已变化，入库版本未被覆盖。'))+'</p>':''}
  ${it.syncError?'<p class="danger">'+E(ui(it.syncError))+'</p>':''}
  <div class="row">
  ${it.status==='excluded'?cmd('novelRestore','恢复发现',it):it.status==='imported'?
    btn('book','打开作品','primary',it.book)+(it.canUndo?cmd('novelUndo','撤销导入',it):''):
    (['ready','review'].includes(it.status)?cmd('novelImport','导入到写作室',it,'primary'):'')+cmd('novelExclude','忽略',it)}
  </div></article>`
  panel.innerHTML=`<div class="shelfStatus"><button id="libraryRefresh" class="primary" ${s.running?'disabled':''}>${E(ui(s.running?'正在查找…':'查找本机小说'))}</button>
   <button id="libraryNow" class="minor">${E(ui('同步当前书到目录'))}</button>${btn('home','我的书架','link')}<em></em>
   <label class="check"><input id="autoFind" type="checkbox" ${s.auto?'checked':''}>${E(ui('自动发现'))}</label></div>
   <div class="box"><p>${E(ui('只在这台电脑查找已导出的小说。分章明确的作品会自动入库，其他稿件由你挑选。逐章保留新版本，原文件不变。'))}</p>
   <span id="novelRoot">${E(s.root)}</span></div>
   ${s.error?'<p class="danger">'+E(ui(s.error))+'</p>':''}
   ${s.limited?'<p>' +E(ui('已达到本轮查找上限。没有列出的作品可通过「上传稿件」导入。'))+'</p>':''}
   <div>${entries.map(list).join('')||'<p class="mut">' +E(ui('还没有候选稿件，也可以点「上传稿件」手动导入。'))+'</p>'}</div>
   <details><summary>${E(ui('已忽略的稿件'))}</summary>${s.items.filter(it=>it.status==='excluded').map(list).join('')}</details>`
  $('libraryRefresh').onclick=()=>run('novelScan')
  $('libraryNow').onclick=()=>run('novelSync')
  $('autoFind').onchange=e=>run('novelAuto',{enabled:e.target.checked})
  for(const b of panel.querySelectorAll('[data-novel]'))b.onclick=async()=>{
   if(b.dataset.novel==='novelUndo'&&!b.dataset.confirmed){b.dataset.confirmed='1';b.textContent=ui('确认移除未改动的导入副本');return}
   const it=s.items.find(x=>String(x.id)===b.dataset.key)
   await run(b.dataset.novel,{id:it.id})
   if(it.book==bookId&&b.dataset.novel==='novelUndo'){
    H=await api('home')
    if(!H.books.some(x=>x.id===bookId))roomDesk.home()
   }
  }
  if(s.running)timer=setTimeout(()=>{if($('novels')===panel&&dlg.open)run('novelLibrary')},900)
 }
 async function run(act,a={}){
  clearTimeout(timer)
  const stamp=++opId
  panel.inert=true
  try{const state=await api(act,a);if(stamp===opId){s=state;draw()}}
  catch(e){msg(e.message)}finally{panel.inert=false}
 }
 draw()
}
async function presentAgEvents(){
 const panel=$('externalSettings')
 if(!panel)return
 let state=await api('agyHooks')
 const render=()=>{
  panel.hidden=!state.enabled&&H.host.host!=='antigravity'
  if(panel.hidden)return
  panel.innerHTML=`<b>${E(ui('反重力桌宠联动'))}</b>
   <p>${E(ui(state.enabled?'已连接。反重力重新加载事件配置后生效。':'开启后会在这台电脑的反重力 Hooks 添加任务开始和结束通知。'))}</p>
   <p class="mut">${E(ui('本机根据任务文字区分读稿和写作，只保存动作与过期时间。最多保持 3 分钟，不保存提示词。'))} ${E(ui(state.reason||''))}</p>
   <button id="agSwitch" class="minor" ${!state.supported&&!state.enabled?'disabled':''}>${E(ui(state.enabled?'断开反重力联动':'开启反重力联动'))}</button>`
  $('agSwitch').onclick=async e=>{
   const bt=e.currentTarget;bt.disabled=true
   try{state=await api('agyToggle',{enabled:!state.enabled});render()}catch(err){msg(err.message);bt.disabled=false}
  }
 }
 render()
}

let desktopStatus,transferring=false,ticking=false,previousAction=''
function presentDesk(status){
 if(!H?.local||!status)return
 desktopStatus=status
 const entry=$('floatButton'),show=status.active&&!status.disabled
 entry.hidden=!status.available
 entry.querySelector('span').textContent=ui(show?'收回网页':'移到桌面')
 entry.title=ui(show?'将桌宠带回写作室':'独立悬浮在电脑上，可跨窗口拖动')
 if(show!==document.body.classList.contains('deskActive')){
  if(show&&edgePet.hidden)edgePet.clear()
  document.body.classList.toggle('deskActive',show)
  updateDock()
 }
}
async function refreshCompanion(){
 if(!H||!live||ticking||offline||document.hidden)return
 ticking=true
 try{
  const {host,desktop,external,locale}=await api('companionState')
  window.adoptRoomLanguage(locale)
  if(!transferring)presentDesk(desktop)
  if(host.host!==H.host.host||host.model!==H.host.model){
   await connect();roomDesk.refresh();deployCaption();$('ai').textContent=ui(H.host.label)
  }
  const action=host.host==='antigravity'?external?.action:''
  if(previousAction&&previousAction!=='done'&&action==='done')live.react('done')
  previousAction=action
  window.outsideJob=action&&action!=='done'?{state:'running',stage:action==='write'?'draft':'review'}:null
 }catch{}finally{ticking=false}
}
async function desktopTransfer(drag=false){
 if(!H?.local||transferring)return
 if(desktopStatus?.disabled){
  if(drag)return
  await api('petToggle',{disabled:false})
 }
 transferring=true
 try{
  if(desktopStatus?.platform==='darwin')msg('正在准备 Mac 桌宠，首次启动可能需要一点时间。')
  const state=await api('deskTransfer',{drag})
  if(drag){endPetPress();acts.petHome()}
  presentDesk(state)
  if(state.active)msg('桌宠已移到电脑桌面，关闭网页后仍可拖动')
 }catch(e){msg(e.message)}finally{transferring=false}
}
window.offerDesktop=(event,press)=>{
 if(!desktopStatus?.available||desktopStatus.active||desktopStatus.disabled||press.sent)return
 const distance=Math.min(event.clientX,event.clientY,innerWidth-event.clientX,innerHeight-event.clientY)
 document.body.classList.toggle('dragOnEdge',distance<80)
 if(distance<=6&&Math.hypot(event.clientX-press.x,event.clientY-press.y)>18){
  press.sent=true
  desktopTransfer(true)
 }
}
acts.rescuePet=async(_,button)=>{
 if(!H?.local||transferring)return
 if($('petOnDesk')&&!$('petOnDesk').checked)return msg(desktopStatus?.platform==='darwin'?'请先开启 Mac 桌面悬浮窗':'请先开启 Windows 桌面悬浮窗')
 button.disabled=true;transferring=true
 try{
  const state=await api('deskTransfer',{drag:false})
  presentDesk(state)
  if(state.active)msg('已呼叫桌宠回到鼠标所在屏幕的右下角。')
 }catch(e){msg(e.message)}finally{button.disabled=false;transferring=false}
}
acts.floating=async()=>{
 if(!desktopStatus?.active||desktopStatus.disabled)return desktopTransfer()
 await api('deskRecall')
 msg('桌宠挥手后会回到写作室')
}
window.addEventListener('focus',refreshCompanion)
document.addEventListener('visibilitychange',refreshCompanion)
setInterval(refreshCompanion,1900)
