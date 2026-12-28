'use strict'
function diff(a,b){
 let ls=a.split('\n').filter(Boolean),rs=b.split('\n').filter(Boolean)
 let A=new Set(ls),Z=new Set(rs)
 return `<div class="diff"><h4>${panelUi('删改前')}</h4>${ls.filter(x=>!Z.has(x)).map(x=>'<del>'+E(x)+'</del>').join('')||panelUi('无')}<h4>${panelUi('新增或改写')}</h4>${rs.filter(x=>!A.has(x)).map(x=>'<ins>'+E(x)+'</ins>').join('')||panelUi('无')}</div>`
}
async function conflict(){
 confDoc=await api('chapter')
 modal('另一端修改了这一章',`<div class="stack"><p>${panelUi('左侧为书库当前版本，右侧为此设备的草稿。可编辑合并后的稿件，也可把草稿另存一章。')}</p><div class="twos">${area('remoteBody',confDoc.title,confDoc.body,10)}${area('localBody',title.value,body.value,10)}</div><div class="row">${btn('keepServer','使用书库版本','minor')}${btn('duplicate','草稿另存一章','minor')}${btn('merge','按右侧稿保存','primary')}</div></div>`,true)
 $('remoteBody').readOnly=true
}
acts.keepServer=async()=>{localStorage.removeItem(dKey());blocked=dirty=false;await goBook(bookId,C.n)}
acts.merge=async()=>{
 C.rev=confDoc.rev;C.notes=[...new Map([...C.notes,...confDoc.notes].map(x=>[JSON.stringify(x),x])).values()]
 body.value=$('localBody').value;blocked=false;dirty=true;stash();closePane();await flush();await refresh()
}
acts.duplicate=async()=>{
 let latest=await api('open'),n=await api('add',{rev:latest.book.rev,title:title.value+' · 副本',body:$('localBody').value,notes:C.notes})
 localStorage.removeItem(dKey());blocked=dirty=false;await goBook(bookId,n)
}
acts.local=()=>{
 if(!C)return msg('还没有章节')
 const draft=body.value,chapter=C.n,book=bookId
 const issues=proofItems().sort((a,b)=>a.start-b.start)
 const rows=[...draft.matchAll(/[^\n]+/g)].filter(m=>m[0].trim())
 let row=0
 const findings=issues.map(({start,length,message},i)=>{
  while(row+1<rows.length&&rows[row+1].index<=start)row++
  const stop=start+length,line=rows[row]?.[0]||'',base=rows[row]?.index||0
  const range=Array.from(draft.slice(start,Math.min(stop,start+58))),spot=range.slice(0,27).join('')+(range.length>27?'…':'')
  const before=Array.from(line.slice(Math.max(0,start-base-32),Math.max(0,start-base))).slice(-14).join('')
  const after=Array.from(line.slice(stop-base,stop-base+32)).slice(0,14).join('')
  return `<button type="button" class="paperFault" data-proof="${i}"><span><b>${E(message)}</b>
   <small>${panelUi('第 {0} 段',row+1)}</small></span><span class="paperLine">${E(before)}<mark>${E(spot)}</mark>${E(after)}</span>
   <span class="paperLocate">${panelUi('定位原文')}${icon('forward')}</span></button>`
 }).join('')
 modal('本地校对',`<div class="stack" id="proofDesk"><div class="paperSummary">
  <div><strong>${issues.length?panelUi('有 {0} 处值得看看',issues.length):panelUi('本章已校对')}</strong>
  <small>${panelUi('{0} 字 · {1} 段',word(draft),rows.length)}</small></div>
  <img alt="" src="/ayan-proof.png" width="120" height="63"></div>
  ${findings||'<p>'+panelUi('未发现禁用词、整段重复、超长段落或成对符号数量异常。')+'</p>'}
  <p class="mut">${panelUi('人物动机、剧情因果和文风需要结合上下文审阅。')}</p>
  ${btn('review','配置 AI 审稿','primary','','proof')}</div>`)
 $('proofDesk').onclick=e=>{
  const link=e.target.closest('[data-proof]')
  if(!link)return
  const item=issues[Number(link.dataset.proof)]
  if(!item)return
  if(C?.n!==chapter||bookId!==book||body.value!==draft){
   acts.local();msg('正文有变化，已重新校对');return
  }
  findText(draft.slice(item.start,item.start+item.length),item.start)
 }
}
// History and external comparisons share one version picker and diff renderer.
acts.history=()=>acts.compare('history')
acts.past=id=>acts.compare(String(id))
let picked
const taskNames={line:'line',simulate:'world',draft:'write',run:'run',outline:'plan',review:'review',edit:'edit',chat:'ask',index:'index'}
for(let [a,k] of Object.entries(taskNames))acts[a]=()=>taskForm(k)
const explanation={
 world:'AI 会想一想，主角不在场的时候，其他人物可能做什么，又会怎样影响后面的故事。你可以挑一个方向继续写。',
 line:'AI 会改写你选中的句子。你点了采用，才会替换原句。',
 run:'AI 从书末往后写。缺少大纲时会先拟大纲，再写初稿、检查和修改。已有章节保持原样。',
 plan:'AI 会给出三种故事走向，再整理人物、背景和每章要写的事。你看过后再决定是否采用。',
 write:'AI 直接写下一章，检查后交给你看。已有章节保持原样。',
 review:'AI 会指出这一章哪里读不懂、哪里前后矛盾，并给出修改建议。正文保持原样。',
 edit:'AI 会结合你的批注和想法改这一章。你可以逐段对比，决定保留哪一版。',
 ask:'AI 会参考本章和已有设定回答你。回答保存在「进度与结果」，不会改动正文。',
 index:'AI 会从你选的章节整理人物经历、剧情和伏笔，放进「世界档案」，方便以后接着写。正文保持原样。'
}
const requestLabels={run:'接下来想写什么？（可选）',write:'接下来想写什么？（可选）',plan:'想写一个什么故事？（可选）',index:'想重点整理什么？（可选）',review:'想让 AI 重点看哪里？（可选）',edit:'想让 AI 怎么改？（可选）',line:'想让 AI 怎么改？（可选）',ask:'你的问题',world:'想看看谁接下来会做什么？（可选）'}
function requestBudget(kind,num){
 const passes=2*Math.max(0,(B.cfg.loops||1)-1)
 return Math.min(200,num*({write:3+passes,run:4+passes,edit:2}[kind]||1))
}
let formOverride=false
async function taskForm(kind,requirements,relay=null){
 await flush()
 if(active())return acts.task(active().id)
 if(!C&&['review','edit','index'].includes(kind))return msg('请先打开正文')
 if(kind==='run'&&B.cfg.mode===0)kind='write'
 if(kind==='line'){
  if(!sel||sel.length>4200)return msg('请选择 1 至 4200 字符')
  picked={quote:sel,start:[...body.value.slice(0,body.selectionStart)].length}
  $('sel').hidden=true
 }
 if(relay&&(bookId!==relay.b||C?.n!==relay.n||C.rev!==relay.chapterRev))throw Error('手机改稿已更新或已处理，请刷新后重试')
 currentKind=kind;formOverride=typeof requirements==='string'
 let multi=(kind=='run'&&B.cfg.mode>=2&&B.cfg.scale!=='短篇')||kind=='index'
 let max=kind=='index'?Math.min(50,S.chapters.length-C.n+1):50
 let initial=kind==='index'?Math.min(max,5):1
 const writing=['run','write'].includes(kind)
 const starts=writing||kind==='plan'?S.chapters.length+1:C?.n||1
 const title=writing?S.chapters.length?'让 AI 续写':'让 AI 写第一章':roomDesk.kind(kind)
 const review=B.cfg.lockChapter&&B.cfg.mode>=3?'每章写好先给我看':modes[B.cfg.mode]
 const noteRows=C?.notes.length&&['review','edit'].includes(kind)?paragraphsOf(body.value):[]
 modal(title,`<div class="stack" id="requestPane">${relay?window.relayBox.banner(relay):''}
 <div class="requestLead"><div>${panelUi(explanation[kind])}</div>${writing?btn('help','使用教程','link','write','book'):''}</div>${kind==='line'?'<div class="quote">'+E(picked.quote)+'</div>':''}
 <div class="box requestSpec"><b>${E(B.title)}</b><p id="writeScope"></p>
 <div class="row"><span>${panelUi('由 {0} 处理',ui(H.host.label))}</span>${btn('deployment','切换 AI','link','','settings')}</div>
 ${writing?'<div class="row"><span>'+panelUi(review)+'</span><button type="button" id="writeSettings" class="link">'+panelUi('更改写作设置')+'</button></div>':''}
 </div>
 ${S.habits?.used&&kind!=='index'?'<small class="hbTask">'+panelUi(habitDesk.title(S.habits))+' · '+panelUi('随本书使用，不占 Skill 名额')+'</small>':''}
 ${C&&['review','edit'].includes(kind)?'<details id="requestNotes"><summary>'+panelUi('本章批注 · {0} 条',C.notes.length)+'</summary><div>'+C.notes.map(n=>'<small>'+E(noteLabel(body.value,n,noteRows))+'</small><div class="quote">'+E(n.quote||ui('全章'))+'</div><p>'+E(n.note)+'</p>').join('')+(!C.notes.length?panelUi('暂无批注，仍可填写修改要求。'):'')+'</div></details>':''}
 ${multi?field('num',kind==='index'?'整理几章':'往后写几章',initial,'number','min="1" max="'+max+'"'):'<input id="num" type="hidden" value="1">'}
 ${area('req',requestLabels[kind],formOverride?requirements:$('ask').value,3)}
 <details><summary>${panelUi('开始时间')}</summary>${select('delay','开始时间',[[0,'立即执行'],[900,'15 分钟后'],[3600,'1 小时后'],[28800,'8 小时后']],0)}</details>
 <p class="mut">${panelUi(H.host.host==='ollama'?'使用电脑本机的模型服务。':'AI 会收到相关书稿、设定、要求和所选 Skill，可能使用云端额度。')} ${panelUi(inHostChat()?'请保持启动写作室的 AI 对话可用。':'请保持电脑上的写作室运行。')}</p>
 <div class="row end">${btn('start',ui('提交给 {0}',ui(H.host.label)),'primary','','send')}</div></div>`)
 const input=$('req')
 input.taskContext=snapshotTask(relay)
 if(writing){
  input.placeholder=ui('比如，让两个人在车站重逢，先别揭开失踪的原因。')
  // Keep an unsent request in memory only. Switching providers never submits it.
  const remember=()=>{
   const text=input.value,number=$('num').value,delay=$('delay').value,book=bookId
   return async()=>{
    if(!B||bookId!==book)return
    await taskForm('run',text,relay)
    if($('requestPane')){
     if($('num').type!=='hidden')$('num').value=number
     $('delay').value=delay;$('num').oninput()
    }
   }
  }
  $('requestPane').remember=remember
  $('writeSettings').onclick=()=>acts.config(remember())
 }
 $('num').oninput=()=>{
  const num=+value('num')
  const range=Number.isInteger(num)&&num>1&&num<=max?ui('第 {0} 至 {1} 章',starts,starts+num-1):ui('第{0}章',starts)
  $('writeScope').textContent=[range,writing?ui('每章约 {0} 字',B.cfg.size):kind==='plan'?'':C?.title,activeSkills().length?ui('已选 {0} 个 Skill',activeSkills().length):''].filter(Boolean).join(' · ')
 }
 $('num').oninput()
}
// The same guard covers direct tasks and the chapter handoff. Never switch
// a queued request to a different host, edition, manuscript or skill profile.
function snapshotTask(relay=null){
 return {relay,binding:JSON.stringify([H.host.host,H.host.model]),b:bookId,n:C?.n,rev,
  skills:JSON.stringify(activeSkills()),language:uiLanguage}
}
function validateTask(ctx){
 if(ctx.b!==bookId||ctx.rev!==rev||ctx.n!==C?.n||ctx.language!==uiLanguage||ctx.skills!==JSON.stringify(activeSkills())||dirty||blocked||changing)
  throw Error('书稿或技能已变化，请重新打开任务。')
 if(ctx.binding!==JSON.stringify([H.host.host,H.host.model]))throw Error('宿主已更新，请重新打开页面')
}
async function sendTask(ctx,{kind,ask,num,cap,delay,keepDraft,improveSkill,materials,notesInMaterials,follow},el){
 if(el.disabled||!dlg.open||!el.isConnected)return
 if(!Number.isInteger(num)||num<1||num>50)return msg('请检查章数')
 if(!Number.isInteger(cap)||cap<1||cap>200)return msg('调用次数应为 1 到 200')
 el.disabled=true
 let submitted=false
 try{
  validateTask(ctx)
  if(ctx.relay){
   const {current:host,check}=await api('deployment',{currentOnly:true})
   if(!dlg.open||!el.isConnected)return
   if(!check.ready)throw Error(deploymentStatus(check))
   if(ctx.binding!==JSON.stringify([host.host,host.model]))throw Error('宿主已更新，请重新打开页面')
   validateTask(ctx)
  }
  const ticket=ctx.relay?{relayId:ctx.relay.id,chapterRev:ctx.relay.chapterRev}:{}
  const id=await api('submit',{kind,ask,num,cap,delay,improveSkill,materials,notesInMaterials,host:ctx.binding,...ticket})
  submitted=true
  if(!keepDraft&&ctx.b===bookId){$('ask').value='';$('ask').oninput()}
  if(!dlg.open||!el.isConnected||ctx.b!==bookId)return
  side='jobs';if(mobile())mapTab('pal')
  await refresh()
  if(dlg.open&&el.isConnected&&ctx.b===bookId){
   if(follow)window.followRevision=id
   await acts.task(id)
  }
 }finally{el.disabled=submitted}
}
acts.start=async(v,el)=>{
 let ask=value('req'),num=+value('num'),cap=requestBudget(currentKind,num)
 if(currentKind==='line')ask=JSON.stringify({...picked,instruction:ask||'保留叙述视角，精简赘词并加强动作的准确性'})
 if($('num').max&&num>+$('num').max)return msg('请检查章数')
 return sendTask($('req').taskContext,{kind:currentKind,ask,num,cap,delay:+value('delay'),keepDraft:formOverride},el)
}
const namesZH={target:'目标语言',book:'译本编号',part:'当前分块',parts:'分块总数',replacement:'修订后',boundary:'人物知识边界',events:'备选事件链',timeline:'时间与行动',signal:'传入主线',impact:'连锁影响',voices:'四方意见',issues:'逐句审阅',score:'自评（满分 100）',opportunity:'创作机会',changes:'修订取舍',next:'下章建议',risk:'需注意',body:'章节正文',summary:'内容提要',facts:'事实与证据',evidence:'原文',value:'状态',kind:'类别',name:'名称',closed:'已回收',due:'回收章',moves:'人物推演',offstage:'幕后进展',title:'章名',routes:'候选方向',pitch:'冲突与代价',tradeoff:'权衡',choice:'选择',reason:'理由',world:'世界规则',cast:'人物设计',arc:'主线与结局',outline:'章节规划',n:'章号',beat:'情节',quote:'原句',problem:'问题',fix:'修改建议',answer:'回复',reply:'原始返回'}
function unpack(v,deep=0){
 if(deep>5)return E(JSON.stringify(v))
 if(Array.isArray(v))return v.map(x=>'<div class="box">'+unpack(x,deep+1)+'</div>').join('')
 if(v&&typeof v==='object')return Object.entries(v).filter(([k,x])=>x!==''&&x!=null).map(([k,x])=>`<div class="stack tight spaced"><b>${panelUi(Object.hasOwn(namesZH,k)?namesZH[k]:k)}</b>${k==='body'?'<div class="prose">'+E(x)+'</div>':unpack((k==='kind'||k==='target')&&typeof x==='string'?ui(x):x,deep+1)}</div>`).join('')
 return '<pre>'+E(typeof v==='boolean'?ui(v?'是':'否'):v)+'</pre>'
}
// Translate server status labels, leaving model comments and quoted text intact.
function taskMessage(s){
 if(s==='已到调用上限，未继续消耗')return ui('这一批已暂停。要继续处理剩下的内容，点「从此步继续」。')

 const progress=/^(.+?) · 已译 (\d+)\/(\d+) 章(?:，下一步为第 (\d+) 章第 (\d+)\/(\d+) 块)?(.*)$/.exec(s)
 if(progress){
  const [,lang,count,goal,n,part,total,tail]=progress
  return [ui('{0} · 已译 {1}/{2} 章',ui(lang),count,goal),n&&ui('下一步为第 {0} 章第 {1}/{2} 块',n,part,total),tail&&ui(tail.slice(1))].filter(Boolean).join(' · ')
 }
 const host=/^(.+) 调用失败（(-?\d+)）。请检查登录、网络、模型名称和额度。$/.exec(s)
 if(host)return ui('{0} 调用失败（{1}）。请检查登录、网络、模型名称和额度。',ui(host[1]),host[2])
 if(s.startsWith('本步未写入 · '))return ui('本步未写入')+' · '+taskMessage(s.slice('本步未写入 · '.length))
 if(s.startsWith('重大取舍 · '))return ui('重大取舍')+' · '+s.slice('重大取舍 · '.length)
 if(s.startsWith('缺少有效字段 '))return ui('缺少有效字段 {0}',s.slice('缺少有效字段 '.length))
 return s.split(' · ').map(x=>x.startsWith('请核对成对符号 ')?ui('请核对成对符号 {0}',x.slice('请核对成对符号 '.length)):ui(x)).join(' · ')
}
// Keep full requests accessible without burying the review under a chapter-sized diff.
function requestSummary(j){
 if(!j.ask)return ''
 const message=j.kind==='line'?JSON.parse(j.ask).instruction:j.ask
 return Array.from(message).length>126?'<details class="taskRequest"><summary>'+panelUi('查看本次提交内容')+'</summary><p>'+E(message)+'</p></details>':'<p>'+E(message)+'</p>'
}
// Never promote arbitrary fields from the host. Link only to a reviewable suggestion
// already accepted by the book store, never to a deleted, muted or one-off item.
async function styleSuggestion(task,row,step){
 if(!S.habits?.on||task.job.state==='canceled')return ''
 let h=step?.styleHint
 if(row.stage==='polish'&&task.job.kind==='edit'){
  const prior=task.steps.filter(s=>s.n===row.n&&s.stage==='review'&&s.id<row.id).at(-1)
  if(!prior)return ''
  h=(await api('step',{id:prior.id}))?.styleHint
 }else if(!['review','line','ask'].includes(row.stage))return ''
 if(typeof h?.rule!=='string'||typeof h?.why!=='string'||h.rule.length>320||h.why.length>320)return ''
 const book=await api('habits')
 const clean=x=>x.replace(/\s+/g,' ').trim()
 const match=book.on&&book.items.find(r=>r.proposed&&['auto','learned'].includes(r.mode)&&r.text===clean(h.rule)&&r.examples?.some(e=>e.n===row.n&&e.note===clean(h.why)))
 if(!match)return ''
 if(match.mode==='learned')return '<section class="styleFinding"><b>'+panelUi('已自动加入本书的写作 Skill')+
 '</b><p>'+E(match.text)+'</p><small>'+E(clean(h.why))+'</small><div class="row">'+btn('inspectWriting','修改这条写法','minor',match.code,'layers')+'</div></section>'
 return '<section class="styleFinding"><div class="row"><b>'+panelUi('AI 从这次改稿里看到的写法')+'</b><em></em><small>'+panelUi('待你确认')+'</small></div>'+
 '<p>'+E(match.text)+'</p><small>'+E(clean(h.why))+'</small>'+
 '<div class="row">'+btn('inspectWriting','查看这条写法','minor',match.code,'layers')+
 '<small>'+panelUi(H.local?'确认后可存为个人 Skill，或补充到已有 Skill。':'确认后可回到电脑保存为个人 Skill。')+'</small></div></section>'
}
let openedTask=null,readStep=0
acts.task=async(id,el,pick=0,refreshOnly=false)=>{
 const a=await api('steps',{id:+id}),j=a.job
 if(refreshOnly&&(!dlg.open||!$('record')||curId!==+id))return
 openedTask=a
 if(window.followRevision===j.id&&j.kind==='edit'&&j.state==='waiting'&&j.stage==='polish'&&C?.n===j.n){
  window.followRevision=null;curId=0;return acts.compare('ai')
 }
 let tokens=a.steps.reduce((t,s)=>t+(s.usage.input_tokens||0)+(s.usage.output_tokens||0),0)
 const st=j.state,finished=closed(j)
 let controls=st=='waiting'?btn('control',j.stage=='draft'?'继续审稿':'确认采用','primary','approve'):
 ['paused','failed'].includes(st)?btn('control','从此步继续','primary','resume'):
 ['queued','running'].includes(st)?btn('control','暂停','minor','pause','pause'):''
 if(j.kind==='edit'&&st==='waiting'&&j.stage==='polish')controls=btn('compareAI',j.mix?'继续对比修改':'对比修改','primary',id,'compare')+(j.mix?'':btn('control','采用整篇改稿','minor','approve'))
 modal(ui('创作过程 · {0}',ui(j.translation?.scope?'翻译所选章节':roomDesk.kind(j.kind))),`<div class="stack"><div class="box taskIntro"><div id="taskPet"></div><div class="row"><span class="pill">${panelUi(states[st])}</span><b>${panelUi('第 {0} / {1} 章',j.n,j.goal)} · ${panelUi(roomDesk.stage(j.stage))}</b><em></em>${btn('task','刷新','link',id,'sync')}</div>
 ${inHostChat()&&st==='running'?'<div class="box" role="status">'+panelUi(chatWait)+'</div>':''}
 ${j.progress?'<p class="mut">'+panelUi(j.progress.type==='material'?'正在整理改稿记录 · {0} / {1}':'正在处理本章 · {0} / {1}',j.progress.now,j.progress.total)+'</p>':''}
 ${j.translation?'<div class="row"><p>'+panelUi(j.translation.target)+' · '+panelUi('已完成 {0} 章',j.translation.completed)+(j.translation.scope?'<br><small>'+panelUi('译文顺序对应原书的 {0} 章',j.translation.scope)+(j.state==='done'?'':' · '+panelUi('原书第 {0} 章',j.translation.sourceChapter))+'</small>':'')+'</p>'+btn('book','打开独立译本','minor',j.translation.book)+'</div>':''}
 <p class="mut">${tokens?panelUi('{0} tokens（含缓存）',tokens.toLocaleString()):''}${j.due>Date.now()/1000?' · '+panelUi('计划于 {0}',fmt(j.due)):''}</p>
  ${j.autoSkills?.length?'<p class="mut intentSkills">'+panelUi('本次 Skill')+' · '+E(j.autoSkills.map(name=>ui(name)).join(' · '))+'</p>':''}
  ${requestSummary(j)}${j.msg?'<p class="danger">'+E(taskMessage(j.msg))+'</p>':''}
 <div class="row">${controls}${finished?'':btn('control','停止任务','link danger','cancel')}${finished&&S.chapters[j.n-1]?btn('jump','阅读该章','link',j.n):''}</div></div>
 <div class="row" id="trail">${a.steps.map(x=>btn('step',x.n+' · '+ui(roomDesk.stage(x.stage)),'minor',x.id)).join('')}</div>
 <div id="record">${panelUi(a.steps.length?'读取中…':'已提交。关掉窗口后，点「进度与结果」就能回来查看。')}</div></div>`,true)
 edgePet.clear();$('taskPet').append($('actor'));curId=+id
 if(a.steps.length)await acts.step(pick||a.steps.at(-1).id)
}
acts.compareAI=async id=>{
 const job=openedTask?.job
 if(!job||job.id!==+id||job.b!==bookId)return
 await flush()
 if(C?.n!==job.n)await openBook(bookId,job.n)
 return acts.compare('ai')
}
acts.control=async action=>{
 await flush()
 let id=openedTask.job.id
 await api('control',{action,id,extra:3})
 await refresh();return acts.task(id,null,0,true)
}
acts.step=async id=>{
 const task=openedTask,serial=++readStep,container=$('record'),book=bookId
 const stable=()=>task===openedTask&&serial===readStep&&container&&container===$('record')&&dlg.open&&book===bookId
 const x=await api('step',{id:+id})
 if(!stable())return
 let a=task.steps.find(x=>x.id==id)
 if(!a)return
 for(let el of $('trail').children)el.className=el.dataset.v==id?'primary':'minor'
 let initial=openedTask.steps.find(v=>v.n==a.n&&v.stage=='draft')
 let extra=''
 if(a.stage=='line')extra='<div class="quote">'+panelUi('原句')+'　'+E(JSON.parse(openedTask.job.ask).quote)+'</div>'
 if(a.stage=='ask')extra=btn('follow','接着问','minor')
 if(a.stage=='world'){
  extra=x.events.map((event,i)=>btn('useRoute',ui('采用思路 · {0}',event.title),'minor',i)).join(' ')
  acts.useRoute=i=>{let r=x.events[i];closePane();$('ask').value='按以下幕后事件推进，注意线索到达主角的时间。\n'+[r.timeline,r.signal,r.impact].join('\n');$('ask').oninput();if(mobile())mapTab('pal');$('ask').focus()}
 }
 if(a.stage==='line'&&x.replacement)extra+=window.paraDiff(JSON.parse(openedTask.job.ask).quote,x.replacement)
 if(a.stage==='polish'&&!initial&&jForCompare()&&x.body)extra='<details class="box" open><summary>'+panelUi('原文与 AI 修改对比')+'</summary>'+window.paraDiff(C.body,x.body)+'</details>'
 function jForCompare(){return C?.n===a.n && openedTask.job.kind==='edit'}
 if(a.stage=='polish'&&initial){
  let draft=await api('step',{id:initial.id});extra='<details class="box"><summary>'+panelUi('查看初稿与定稿差异')+'</summary>'+diff(draft.body,x.body)+'</details>'
 }
 if(!stable())return
 const rendered={...x}
 if(['ask','line','review'].includes(a.stage))delete rendered.styleHint
 container.innerHTML=extra+'<div class="row spaced"><small>'+fmt(a.stamp)+' · '+panelUi('输入 {0} 字符 · 输出 {1} 字符',a.usage.chars_in||0,a.usage.chars_out||0)+'</small>'+btn('copyResult','复制','link','','copy')+'</div>'+unpack(rendered)
 acts.copyResult=()=>copyText(x.body||x.answer||JSON.stringify(rendered,null,2))
 const suggestion=await styleSuggestion(task,a,x).catch(()=>'')
 if(suggestion&&stable())container.insertAdjacentHTML('afterbegin',suggestion)
}
let polling=false
async function sync(){
 if(polling||changing||document.hidden||!B||dirty||blocked||saving)return
 polling=true
 try{
   const id=bookId,[r,jobs]=await api('pulse')
   if(changing||dirty||saving||bookId!=id)return
   let j=jobs[0],a=S.jobs[0]
   let changed=j?.id!==a?.id||j?.state!==a?.state||j?.calls!==a?.calls||j?.stage!==a?.stage
   if(offline){offline=false;setStatus('已连接')}
   if(r!==rev||changed){
     let s=await api('open'),chapterChanged=C&&s.chapters[C.n-1]?.rev!==C.rev
     if(changing||dirty||saving||bookId!=id)return
     if((dlg.open&&!$('record')||roomDesk.editing())&&r!==rev){setStatus('有新版本',true);return}
     if(!C||chapterChanged){
      let n=C?.n||1,c=s.chapters.length?await api('chapter',{n}):null
      if(dirty||changing||saving||bookId!==id||C&&C.n!==n)return
      C=c
     }
     S=s;B=S.book;rev=B.rev;renderBook()
     if(chapterChanged||$('sheet').hidden&&C){showChapter();await roomDesk.updated()}
     if(j&&j.state!==a?.state){
       if(j.state==='done') live.react('done')
       if(j.state==='failed') live.react('error')
       if(!dlg.open&&(closed(j)||j.state==='failed'))msg(ui('任务{0}',ui(states[j.state])))
     }
     if(changed&&$('record')&&curId===j?.id)await acts.task(curId,null,0,true)
     cache()
   }
 }catch(e){if(offline)setStatus('离线阅读',true)}finally{polling=false}
}
async function connect(){
 if(location.hash){sessionStorage.pair=location.hash.slice(1);history.replaceState(null,'','/')}
 key=sessionStorage.pair||''
 if(location.hostname==='127.0.0.1')key=(await api('connect')).key
 H=await api('home')
 applyRoomTheme()
 if(live)alignPet()
}
async function boot(){
 readStyle();mapTab('paper')
 try{
  await connect()
  roomDesk.home()
 }catch(e){
  const snapshot=localStorage.getItem('xjLast')
  if(!offline||!snapshot){roomDesk.failure(e.message);return}
  ;({S,C,H}=JSON.parse(snapshot));B=S.book;bookId=B.id;rev=B.rev
  roomDesk.book();applyRoomTheme();renderBook();showChapter();restoreDraft()
 }
 animate()
 window.relayBox?.poll()
 if(typeof refreshCompanion==='function')refreshCompanion()
 setInterval(async()=>{
  if(offline){try{await connect();offline=false;if(dirty&&!blocked)await flush();else if(!blocked){if(B)await refresh(false);else roomDesk.refresh()}}catch{}}
  else await sync()
 },2900)
 if(location.hostname==='127.0.0.1'&&'serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js').catch(()=>{})
}


acts.follow=async()=>{let n=openedTask.job.n;closePane();if(C&&C.n!==n)await acts.jump(n);if(mobile())mapTab('pal');$('ask').value='';$('ask').focus();msg('提问会引用本章最近三轮对话')}
