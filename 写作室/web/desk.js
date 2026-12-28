'use strict'
// The shelf is a real route. Document, revision list and comparison share one reading area.
;(()=>{
 const page=document.body,host=$('deskBody'),grid=$('bookGrid')
 const shelf=()=>page.dataset.view==='shelf'
 const text=(id,key)=>$(id).textContent=ui(key)
 const stage=k=>({draft:'写初稿',review:'检查稿子',polish:'修改并保存',plan:'拟大纲',index:'整理人物和剧情',world:'推演其他人物的行动'}[k]||H.labels[k]||'未能解析')
 const kind=k=>({run:'让 AI 续写',write:'让 AI 续写',index:'整理人物和剧情',plan:'帮我拟大纲',world:'推演其他人物的行动'}[k]||H.kinds[k]||k)
 const q=s=>host.querySelector(s)
 const num=x=>Number(x).toLocaleString(locales[uiLanguage])
 const tone=['#ac4b3b','#516a9e','#965e77','#665081','#b17c3e','#42536e','#8d584a']
 function coverArt(book){
  const k=+book.id%tone.length,art=[
  '<path d="M0 112L38 64 63 90 86 59 122 105V155H0Z" fill="#ffffff56"/><path d="M0 111L32 81 44 92 65 73 84 99 94 90 120 106V160H0Z" fill="#17192c86"/>',
  '<circle cx="79" cy="65" r="22" fill="#fff1c3"/><path d="M0 78Q65 128 120 72V162H0Z" fill="#fff0d969"/><path d="M0 88Q63 113 120 92V160H0Z" fill="#1017297a"/><path d="M61 118h35m-21 8h30m-71 9h55" stroke="#fff7df" fill="none"/>',
  '<path d="M78 58l18 30H60Zm0 10v56m-5-51L53 93h20Z" fill="#fff4d8" stroke="#fff4d8"/><path d="M47 99h54L90 112H55Z" fill="#17192cbb"/><path d="M8 107Q33 92 61 111T120 102V158H8Z" fill="#fff0de70"/>',
  '<path d="M62 148V93a18 18 0 0 1 36 0v55ZM19 148V93a18 18 0 0 1 36 0v55Z" fill="#ffefcf77"/><path d="M68 148V95a12 12 0 0 1 24 0v53ZM25 148V95a12 12 0 0 1 24 0v53Z" fill="#1b193c77"/>'
  ][k%4]
  return `<svg class="bookBinding" aria-hidden="true" viewBox="0 0 120 160" style="background:${tone[k]}">
  <circle cx="37" cy="52" r="11" fill="#ffedbc"/><path d="M85 23l2 6 6 2-6 2-2 6-2-6-6-2 6-2Z M62 50l1.5 4 4 1.5-4 1-1.5 4-1-4-4-1 4-1.5Z" fill="#ffe7bd"/>
  ${art}<rect width="10" height="160" fill="#120f1e38"/><path d="M12 0v160M17 7h96v146H17Z" stroke="#fff7db88" fill="none"/>
  <path d="M26 17h40m-40 6h25" stroke="#fff4db" stroke-width="2.5"/></svg>`
 }
 let shelfVersion=0
 function shelfCards(){
  if(!H||!shelf())return
  const pattern=value('bookSearch').normalize('NFKC').toLocaleLowerCase()
  const list=H.books.filter(x=>[x.title,x.series].some(v=>String(v||'').normalize('NFKC').toLocaleLowerCase().includes(pattern)))
  const sort=value('bookOrder')
  list.sort((a,b)=>(sort==='title'?a.title.localeCompare(b.title,locales[uiLanguage]):sort==='length'?b.chars-a.chars:b.stamp-a.stamp)||b.id-a.id)
  const total=H.books.reduce((n,b)=>n+b.chars,0)
  $('shelfTotal').textContent=H.books.length?ui('共 {0} 部作品 · {1} 字',num(H.books.length),num(total)):ui('写下第一个故事，或把以前的稿子放进来。')
  const focus=grid.contains(document.activeElement)?document.activeElement.dataset.v:null
  grid.innerHTML=list.map(x=>{
   const working=x.job&&!['done','canceled'].includes(x.job)
   const last=String(x.id)===localStorage.xjBook
   const detail=x.series?E(x.series):last?panelUi('上次打开'):''
   return `<button type="button" data-act="book" class="bookrow" data-v="${+x.id}">${coverArt(x)}
    <span class="bookMeta"><small>${working?'<span class="workDot"></span>'+panelUi(states[x.job]):detail}</small>
    <strong>${E(x.title)}</strong><span>${panelUi('{0} 章 · {1} 字',num(x.cnt),num(x.chars))}</span>
    <small>${panelUi('修改于 {0}',fmt(x.stamp))}</small></span>${icon('chevron')}</button>`
  }).join('')||'<section class="shelfEmpty">'+(pattern?'<p>'+panelUi('没有找到匹配的作品')+'</p>'+btn('clearSearch','清空搜索','minor'):'<p>'+panelUi('还没有作品')+'</p>'+btn('help','使用教程','minor','start','book'))+'</section>'
  if(focus)grid.querySelector('[data-v="'+Number(focus)+'"]')?.focus({preventScroll:true})
 }
 function refresh(){
  if(!H)return
  for(const el of document.querySelectorAll('[data-pc]'))el.hidden=!H.local
  $('shelfHost').querySelector('span').textContent=ui('当前 AI · {0}',ui(H.host.label))
  if(shelf()){shelfCards();return}
  const label=S.chapters.length?'让 AI 续写':'让 AI 写第一章'
  text('writeAction',label);text('writeActionPal',label)
  const job=active()
  $('jobBadge').hidden=!job
  $('jobBadge').title=job?ui(states[job.state]):''
  $('jobBadge').textContent=job?'•':''
  if(job){
   text('writeAction','查看正在处理的稿件');text('writeActionPal','查看正在处理的稿件')
  }
 }
 async function reloadShelf(){
  if(!shelf()||!H||changing||offline||document.hidden)return
  const stamp=++shelfVersion
  try{
   const next=await api('home')
   if(!shelf()||changing||shelfVersion!==stamp)return
   const redraw=JSON.stringify(next.books)!==JSON.stringify(H.books)||next.host.host!==H.host.host||next.host.model!==H.host.model
   H=next
   if(redraw){refresh();if(live)alignPet()}
  }catch{}
 }
 function petSlot(){
  if(shelf())return mobile()?$('shelfPocket'):$('railDesk')
  if(!mobile()&&page.dataset.tab!=='pal'&&!page.matches('.focus,.fold'))return $('railDesk')
 }
 function setMode(mode){
  page.dataset.mode=mode;host.hidden=mode==='write'
  $('sel').hidden=true
  for(const b of $('authorTools').querySelectorAll('[data-act=manuscript],[data-act=paragraphs],[data-act=compare]')){
   b.setAttribute('aria-pressed',String((mode==='write'?'manuscript':mode)===b.dataset.act))
  }
  if(mobile()&&page.dataset.tab!=='paper')mapTab('paper')
 }
 function panel(mode,html){
  if(dlg.open)closePane()
  if($('panel').querySelector('#vPanel'))$('panel').replaceChildren()
  setMode(mode)
  host.innerHTML=html;host.scrollTop=0
  host.setAttribute('aria-label',ui(mode==='compare'?'对比修改':'逐段修改'))
  if(mode==='compare')host.focus({preventScroll:true})
 }
 function write(){
  setMode('write')
  host.replaceChildren()
  requestAnimationFrame(resize)
 }
 function positionCredit(){
  const credit=$('stationCredit'),rail=$('library')
  if(!credit)return
  if(shelf()&&mobile()){
   const wrap=$('homePage').querySelector('.shelfWrap')
   if(credit.parentNode!==wrap)wrap.append(credit)
  }else if(credit.parentNode!==rail)rail.insertBefore(credit,rail.querySelector('footer'))
 }
 matchMedia('(max-width:960px)').addEventListener('change',positionCredit)
 function book(){
  $('feedbackAddress').hidden=true
  ++shelfVersion;page.dataset.view='book';$('toast').textContent='';positionCredit()
  write()
  updateDock()
 }
 function home(){
  ++shelfVersion
  closePane()
  page.dataset.view='shelf';positionCredit()
  page.classList.remove('fold','focus')
  write();side='write';curId=0;sel='';pass=null
  S=B=C=rev=null;bookId=0;stale=blocked=dirty=false
  $('list').replaceChildren();$('info').replaceChildren()
  $('ask').value=body.value=title.value=''
  $('crumb').textContent='';$('book').replaceChildren()
  $('restingCat').hidden=true
  document.title=ui('写作室')
  refresh();mapTab('paper')
  $('homePage').scrollTop=0
  if(live){alignPet();window.relayBox?.poll()}
 }
 function failure(reason){
  $('shelfTotal').textContent=ui(reason)
  grid.innerHTML=btn('retryDesk','重新连接','primary','','sync')
  $('shelfNav').inert=true
  for(const el of document.querySelectorAll('.createRow,#shelfFilter,#shelfPocket'))el.inert=true
 }
 acts.retryDesk=()=>location.reload()
 acts.clearSearch=()=>{$('bookSearch').value='';shelfCards();$('bookSearch').focus()}
 $('bookSearch').oninput=shelfCards
 $('bookOrder').onchange=shelfCards
 window.addEventListener('focus',reloadShelf)
 setInterval(reloadShelf,12000)
 dlg.addEventListener('close',()=>{if(shelf()&&!dlg.open)reloadShelf()})
 acts.manuscript=()=>{closePane();write()}
 acts.progress=()=>{closePane();showSide('jobs')}
 acts.assistantPane=()=>{closePane();showSide('write')}
 acts.shelfMenu=()=>modal('更多功能','<div class="stack" id="shelfOptions">'+
  (H.local?btn('bookFolders','本地书库','minor','','library')+btn('relay','手机改稿','minor','','phone'):'')+
  btn('deployment','AI 部署','minor','','settings')+btn('petConfig','桌宠设置','minor','','pet')+
  btn('feedback','意见反馈','minor','','mail')+'</div>')

 const rowAt=i=>q('[data-paragraph="'+i+'"]')
 function lines(p,saved=false){
  const scroll=host.scrollTop
  const notes=new Map()
  for(const [i,note] of C.notes.entries()){
   if(!note.quote)continue
   const where=notePosition(p.source,note)
   if(where<0)continue
   const id=atOffset(p.lines,where)
   if(!notes.has(id))notes.set(id,[])
   notes.get(id).push([i,note])
  }
  const caption=ui('第{0}章',p.n)
  const html=p.lines.map((r,i)=>{
   const flags=notes.get(i)||[]
   return `<article class="deskLine" data-paragraph="${i}">
   <div class="lineBar"><span>${panelUi('第 {0} 段',i+1)}</span>
   ${p.seen.has(i)?'<small>'+icon('check')+panelUi('已查看')+'</small>':''}
   <em></em><button data-row-action="edit">${icon('pen')}${panelUi('修改')}</button>
   <button data-row-action="note">${icon('note')}${panelUi('批注')}${flags.length?' · '+flags.length:''}</button></div>
   <div class="lineText">${E(r.text)||panelUi('这一章还是空的')}</div>
   ${flags.map(([k,v])=>`<button class="lineNote" data-act="editNote" data-v="${k}">${icon('note')}<span>${E(v.note)}</span></button>`).join('')}
   <div class="lineEditor"></div></article>`
  }).join('')
  panel('paragraphs',`<div id="deskLines" data-chapter="${p.n}"><header><h2>${E(caption)}　${E(C.title)}</h2>
   <div>${panelUi('共 {0} 段',p.lines.length)}<span>${panelUi('选一段修改原文，或写下批注。')}</span></div></header>${html}</div>`)
  if(saved){
   host.scrollTop=scroll
   const node=rowAt(p.index)
   node.classList.add('lineSaved')
   node.scrollIntoView({block:'nearest'})
   msg('已保存本段。')
  }
 }
 function editor(p,intent,html){
  if(!q('#deskLines')||q('.currentLine')||p.n!==Number(q('#deskLines').dataset.chapter)){
   const old=host.scrollTop
   lines(p)
   host.scrollTop=old
  }
  const row=rowAt(p.index)
  row.classList.add('currentLine')
  row.dataset.intent=intent
  row.querySelector('.lineEditor').innerHTML=`<div class="lineHead"><strong>${panelUi(intent==='note'?'给第 {0} 段写批注':'修改第 {0} 段',p.index+1)}</strong>
   <em></em><button data-switch-line>${panelUi(intent==='note'?'同时修改原文':'只写批注')}</button>
   <button data-dismiss-line>${panelUi('取消')}</button></div>`+html
  const input=$(intent==='note'?'revOpinion':'revText')
  const other=row.querySelector('[data-switch-line]')
  other.onclick=()=>{
   if(row.dataset.intent==='edit'&&$('revText').value!==p.row.text)return msg('正文已修改，请先保存这一段。')
   row.dataset.intent=row.dataset.intent==='note'?'edit':'note'
   const note=row.dataset.intent==='note'
   other.textContent=ui(note?'同时修改原文':'只写批注')
   row.querySelector('strong').textContent=ui(note?'给第 {0} 段写批注':'修改第 {0} 段',p.index+1)
   $(note?'revOpinion':'revText').focus({preventScroll:true})
  }
  row.querySelector('[data-dismiss-line]').onclick=()=>{
   if(turning||window.voiceDesk?.busy())return
   keepPass(null)
   const old=host.scrollTop
   preparePass(p.index,false);lines(pass)
   host.scrollTop=old;rowAt(p.index).scrollIntoView({block:'nearest'})
  }
  requestAnimationFrame(()=>{
   if(!input.isConnected)return
   input.focus({preventScroll:true})
   row.scrollIntoView({block:'start'})
   if(input.getBoundingClientRect().bottom>host.getBoundingClientRect().bottom)input.scrollIntoView({block:'center'})
  })
 }
 const editing=()=>!!q('.cm-editor,#revPane,[inert]')
 function safeToLeave(){
  if(turning||window.voiceDesk?.busy())return false
  const inline=q('.cm-editor')
  if(inline){inline.scrollIntoView({block:'nearest'});msg('先保存或取消正在修改的段落。');return false}
  if(q('#revPane')&&pass&&passChanged()){
   rememberPass()
   $('revPane').querySelector('.revFoot').scrollIntoView({block:'nearest'})
   msg('这段还没有保存，请先点「保存」或「取消」。')
   return false
  }
  return true
 }
 host.addEventListener('click',e=>{
  const button=e.target.closest('[data-row-action]')
  if(!button||!safeToLeave())return
  const i=Number(button.closest('[data-paragraph]').dataset.paragraph)
  preparePass(i,false);renderPass(button.dataset.rowAction)
 })
 document.addEventListener('click',e=>{
  if(!editing()||dlg.open)return
  const a=e.target.closest('[data-act]')
  if(!a||a.closest('.cm-editor,#revPane,#dock')||['focus','fold','paper','shelf','pal','write','jobs','notes','progress','assistantPane'].includes(a.dataset.act))return
  if(!safeToLeave()){e.preventDefault();e.stopImmediatePropagation()}
  else if(a.dataset.act!=='help'&&q('#revPane')){
   const top=host.scrollTop
   preparePass(pass.index,false);lines(pass);host.scrollTop=top
  }
 },true)
 window.addEventListener('beforeunload',e=>{
  if(q('#revPane')&&pass&&passChanged())rememberPass()
  if(q('.cm-editor')){e.preventDefault();e.returnValue=''}
 })
 async function updated(){
  if(!C||editing())return
  const mode=page.dataset.mode
  if(mode!=='write'&&['paragraphs','compare'].includes(mode)&&!dlg.open){
   const top=host.scrollTop
   await acts[mode]()
   host.scrollTop=top
  }
 }
 function language(){
  window.refreshFeedbackLinks?.()
  if(!H)return
  refresh()
  if(!B||dlg.open)return
  if(q('#revPane')&&pass){
   const d=passDraft(),intent=q('.currentLine').dataset.intent
   preparePass(pass.index,false);pass.draft=d
   renderPass(intent)
  }else if(q('.cm-editor')){
   // Keep both fields intact. The updated labels will appear after this save or cancel.
   return
  }else updated().catch(e=>msg(e.message))
 }

 const guide=[
  ['start','library','从选书开始','打开写作室先到书架。点封面打开旧书，或点「写新书」填一句灵感。已有 TXT 或 Markdown 稿子，点「导入书稿」就能按章整理。','home','返回书架'],
  ['write','feather','让 AI 接着写','点「让 AI 续写」，填下一章想发生的事，也可以留空。AI 从全书最后一章接着写，不会从你正在看的章节插入。新书会先拟大纲。','run','让 AI 续写'],
  ['progress','checklist','写完去哪里看？','打开「进度与结果」，点一条记录就能读稿、暂停或继续。看到「等待审阅」时，先看内容再决定是否采用。采用的新章会出现在目录里。','progress','进度与结果'],
  ['edit','note','逐段修改和批注','打开一章，点「逐段修改」。每段都有「修改」和「批注」。修改会改正文，批注只留下意见。保存后点「传给 AI」，可以只听建议，也可以让它改一版。','paragraphs','逐段修改'],
  ['compare','compare','比较两版稿子','点「对比修改」并排看原稿和改稿。每段由你选择，也可以自己再改。还没有第二版时，可以先改一段并保存。','compare','对比修改'],
  ['archive','archive','记住人物和剧情','让 AI 读已有章节，整理谁做了什么、人物关系和没有揭晓的伏笔。结果放在「世界档案」，方便往后写。','index','整理人物和剧情'],
  ['skills','layers','选用写作 Skill','点「选择 Skill」给这本书搭配写法和规则。点「传给 AI」时，还能选择让它从你的修改和批注里总结写作习惯。','skills','选择 Skill'],
  ['phone','phone','在手机上改稿','电脑和手机连同一个可信 Wi-Fi。在电脑点「手机改稿」，展开「连接手机」生成二维码。手机扫码后选书、改稿并保存，再回电脑从「手机改稿」传给 AI。电脑要保持运行。','relay','手机改稿'],
  ['client','settings','哪个 AI 在写？','写作室跟随电脑上连接的 AI。用 Codex 启动就交给 Codex，用 Claude Code 启动就交给 Claude，用反重力启动就交给反重力。在「AI 部署」也能切换到已配置的客户端或 Ollama。','deployment','AI 部署'],
  ['tools','send','翻译和投稿','打开一本书，点「作品工具」就能选择翻译、投稿或导出。翻译按所选章节另存为一本书。投稿交给连接的 AI 处理，登录和提交状态在投稿页查看。','more','作品工具']
 ]
 acts.help=topic=>{
  const goBack=dlg.open&&$('requestPane')&&topic==='write'
  const draft=goBack?{ask:$('req').value,num:$('num').value,delay:$('delay').value,kind:currentKind}:null
  const first=guide.find(x=>x[0]===topic)?.[0]||'start'
  const pieces=guide.map(([id,ico,label,desc,act,action])=>{
   const usable=(id==='start'||id==='client'||id==='phone'&&H.local||B&&(C||['write','tools','skills','progress'].includes(id)))&&(id!=='phone'||H.local)
   const link=usable?btn('tryGuide',id==='write'&&B&&!S.chapters.length?'让 AI 写第一章':action,'link',act,'forward'):''
   const detail=id==='write'?'<p class="guideTip">'+panelUi('只想看一章，就用默认设置。要连写几章，在「创作偏好」里选「每章写好先给我看」或连续写作，再填章数。短篇一次写一章。')+'</p>':id==='client'?'<p class="guideTip">'+panelUi('每次只发给你当前选的 AI。普通聊天网页需要先接通写作室，不能直接接收稿子。')+'</p>':''
   return `<details data-guide="${id}" ${id===first?'open':''}><summary>${icon(ico)}${panelUi(label)}${icon('chevron')}</summary><p>${panelUi(desc)}</p>${detail}${link}</details>`
  }).join('')
  modal('使用教程',`<div id="guidePane"><div class="guideHost">${panelUi('当前 AI · {0}',ui(H.host.label))}${draft?btn('guideBack','返回续写','minor'):'<span>'+panelUi('点开一项看做法')+'</span>'}</div>${pieces}</div>`)
  const open=$('guidePane').querySelector('details[open]')
  if(first!=='start')open.scrollIntoView({block:'nearest'})
  acts.guideBack=async()=>{
   if(!draft)return
   await taskForm(draft.kind,draft.ask)
   if($('requestPane')){$('num').value=draft.num;$('delay').value=draft.delay;$('num').oninput()}
  }
  acts.tryGuide=async a=>{
   if(!guide.some(g=>g[4]===a))return
   if(a==='run'&&draft)return acts.guideBack()
   closePane()
   if(!safeToLeave())return
   return acts[a]()
  }
 }
 window.roomDesk={home,book,refresh,language,panel,write,lines,editor,stage,kind,editing,petSlot,failure,updated}
 boot()
})()

