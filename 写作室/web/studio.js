'use strict'
const $=id=>document.getElementById(id),E=x=>String(x??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))
const btn=(act,label,cl='',v='',ic='')=>`<button data-act="${act}" data-v="${E(v)}" class="${cl}">${ic?icon(ic):''}${E(ui(label))}</button>`
const zh=n=>n<11?'〇一二三四五六七八九十'[n]:n<100?((n<20?'':zh(Math.floor(n/10)))+'十'+(n%10?zh(n%10):'')):n
addWords(`
当前 AI 聊天|Current AI conversation|現在の AI チャット
正在等待当前 AI 聊天接手。如果聊天已停下，回去说「继续处理写作室里的任务」即可。|Waiting for your AI conversation. If it has stopped, say “Continue my Writing Room tasks” in that chat.|現在の AI チャットの対応を待っています。停止している場合は、そのチャットで「執筆室の作業を続けて」と伝えてください。
此轮写作请求已结束，请读取当前请求。|This turn has ended. Check for a new request.|この要求は終了しました。新しい要求を確認してください。
当前聊天没有接手。回到部署写作室的 AI 聊天，再继续这一步。|The conversation timed out. Return to the chat that launched Writing Room and resume this step.|応答がありません。執筆室を起動したチャットに戻り、この手順を再開してください。
`)
const inHostChat=()=>H?.host?.model==='@chat'
const modelLabel=x=>x==='@chat'?ui('当前 AI 聊天'):x
const chatWait='正在等待当前 AI 聊天接手。如果聊天已停下，回去说「继续处理写作室里的任务」即可。'
const word=x=>x.replace(/\s/g,'').length
const value=k=>$(k).value.trim()
const modes=['只做我点的这一步','大纲、初稿和定稿都先给我看','每章写好先给我看','写到第 5、10、15 章时停下','连续写完指定章数']
const states={queued:'排队中',running:'进行中',pausing:'正在暂停',paused:'已暂停',waiting:'等待审阅',failed:'需要处理',done:'已完成',stopping:'正在停止',canceled:'已停止'}
let H,S,B,C,rev,side='write',key='',dirty=false,blocked=false,saving,offline=false,changing=false,saveTimer,tipTimer,stale=false
let live,mini=false,preview='',paused=localStorage.xjPause==='1',lastType=0,sel='',bookId=0,editing=0,pending='',curId=0
const acts={},dlg=$('dialog'),body=$('body'),title=$('heading')
const mobile=()=>matchMedia('(max-width:960px)').matches
const fmt=t=>new Date(t*1000).toLocaleString(locales[uiLanguage],{month:'numeric',day:'numeric',hour:'2-digit',minute:'2-digit'})
const closed=j=>!j||['done','canceled'].includes(j.state)
const active=()=>!closed(S?.jobs[0])?S.jobs[0]:null
function msg(s){
 s=ui(s)
 clearTimeout(tipTimer)
 if(dlg.open){$('panel').querySelector('.notice')?.remove();$('panel').insertAdjacentHTML('afterbegin','<div class="notice">'+E(s)+'</div>');$('panel').scrollTop=0}
 else{$('toast').textContent=s;tipTimer=setTimeout(()=>$('toast').textContent='',4400)}
}
function modal(name,html,big=false){
 if($('stage')||$('taskPet')||$('petLift')||$('petPlay'))returnActor()
 $('title').textContent=ui(name);$('panel').innerHTML=html;dlg.className=big?'big':''
 if(!dlg.open)dlg.showModal()
 $('panel').scrollTop=0
}
function closePane(){if(dlg.open){returnActor();dlg.close()}}
acts.close=closePane
dlg.addEventListener('close',()=>{returnActor();curId=0})
document.addEventListener('click',async e=>{
 const el=e.target.closest('[data-act]');if(!el||el.disabled)return
 try{await acts[el.dataset.act](el.dataset.v,el)}catch(err){msg(err.message)}
})
async function api(op,v={}){
 let r
 try{r=await fetch('/api/'+op,{method:'POST',headers:{'X-Key':key,'Content-Type':'application/json'},body:JSON.stringify({b:bookId,n:C?.n||1,rev,...v,...(op==='submit'?{language:uiLanguage,expectedSkills:activeSkills()}:{}),...(op==='config'?{language:uiLanguage}:{})}),signal:AbortSignal.timeout(op==='skillAssist'?740000:45000)})}
 catch(err){offline=true;throw new Error('暂时无法连接，草稿留在此设备')}
 const data=await r.json()
 if(r.ok&&['save','restore','new','add','submit'].includes(op))window.relayBox?.poll()
 if(!r.ok)throw Object.assign(new Error(data.error||'无法完成操作'),{status:r.status})
 if(data?.linkIssues?.length)setTimeout(()=>msg(ui('本书或技能已保存。请在电脑上检查客户端联动，未能完全同步到 {0}。',data.linkIssues.map(x=>ui(x)).join(' / '))),550)
 return data
}
function setStatus(name,warning=false){$('saved').dataset.label=name;$('saved').textContent=ui(name);$('saved').classList.toggle('warn',warning)}
function cover(id){
 const colors=[['#86acb4','#d2dfc5'],['#efad84','#ffe7b4'],['#9daf97','#e9e4bb']][id%3]
 return `<svg class="cover" data-binding="${Number(id)%3}" viewBox="0 0 58 80" aria-hidden="true"><rect width="58" height="80" rx="3" fill="${colors[1]}"/><path fill="${colors[0]}" d="M0 0H58V35Q23 44 0 28Z"/><circle cx="40" cy="19" r="9" fill="#fff1c8"/><path fill="#fff6de" d="M10 18q4-8 9-4 4-11 11 0 7-2 8 5H10Z"/><path fill="#88a899" d="M1 51Q20 23 58 51V80H0Z"/><path fill="#f9dba9" d="M17 34H37V68H17Z"/><path d="M13 34 26 16 41 34" fill="#8f6154"/><circle cx="27" cy="43" r="7" fill="#fff5d7" stroke="#956357"/><path d="M27 37v6l4 2m-10 9v8m5-8v9m5-9v9" stroke="#986451" stroke-width="1.4" fill="none"/><path d="M0 62Q23 72 58 52V80H0Z" fill="#517d6f"/><path d="M13 80Q32 61 58 63V80Z" fill="#336354"/><path d="M5 0V80" stroke="#69483340" stroke-width="2"/>
 <g class="inkCover" display="none">
 <rect width="58" height="80" rx="3" fill="var(--binding)"/><path d="M5 0v80" stroke="#211e1990" stroke-width="1.2"/>
 <path d="M9 4h45v72H9z" stroke="#fff8dd" opacity=".66" fill="none" stroke-width=".8"/>
 <path d="M16 13h32m-26 5h20" fill="none" stroke="#fffbe6" stroke-width="2.6"/>
 <path d="M11 55 14 32 24 39Q31 37 38 39L48 31 51 56 42 63H20Z" fill="#282221"/>
 <path d="M18 47l11 3Q24 56 18 47m16 3 11-3Q40 56 34 50" fill="#ffbf16"/>
 <path d="M16 69h31M11 50l10 3m30-3-10 3" stroke="#fff3d1" stroke-width="1.3" fill="none"/>
 <path d="M43 41l9-13 1 4-9 11Z" fill="#e43c20" stroke="#32231a" stroke-width=".6"/>
 </g></svg>`
}
function mapTab(t){
 if(t!=='paper')document.body.classList.remove('focus')
 if(t==='pal')document.body.classList.remove('fold')
 document.body.dataset.tab=t
 updateDock()
 for(let el of $('mobile').children)el.classList.toggle('on',el.dataset.act==t)
 if(t=='paper')requestAnimationFrame(resize)
}
for(let t of ['shelf','pal','paper'])acts[t]=()=>mapTab(t)
acts.fold=()=>{
 if(mobile())return mapTab('shelf')
 if(document.body.dataset.tab==='pal')return mapTab('paper')
 document.body.classList.toggle('fold')
 updateDock()
}
acts.focus=()=>{document.body.classList.toggle('focus');updateDock();requestAnimationFrame(resize)}
acts.theme=()=>switchNight()
function readStyle(){
 applyRoomTheme()
 document.documentElement.style.setProperty('--fs',(localStorage.xjFs||19)+'px')
 document.documentElement.style.setProperty('--lh',localStorage.xjLh||1.9)
 body.style.fontFamily=localStorage.xjSans=='1'?'var(--sans)':'var(--serif)'
 resize()
}
function resize(){if(body.offsetWidth){let y=$('reading').scrollTop;body.style.height='1px';body.style.height=(body.scrollHeight+8)+'px';$('reading').scrollTop=y}}
new ResizeObserver(()=>{requestAnimationFrame(resize)}).observe($('reading'))
function renderBook(){
 const cnt=S.chapters.length,num=S.chapters.reduce((t,x)=>t+x.chars,0)
 $('book').innerHTML=cover(bookId)+`<div><small class="shelfTitle">${ui('返回书架')}</small><b>${E(B.title)}</b><small>${ui('{0} 章 · {1} 字',cnt,num.toLocaleString(locales[uiLanguage]))}</small></div>`+icon('chevron')
 $('chapCount').textContent=cnt;$('filter').hidden=cnt<12
 $('ai').textContent=ui(H.host.label)
 if(typeof deployCaption==='function')deployCaption()
 $('filter').oninput=()=>{renderList();window.relayBox?.paint()}
 window.habitDesk?.refresh();renderList();renderSide();roomDesk.refresh()
}
function renderList(){
 const q=value('filter')
 let ls=S.chapters.filter(x=>!q||x.title.includes(q)||String(x.n).includes(q))
 let start=q?0:Math.min(Math.max((C?.n||1)-65,0),Math.max(ls.length-140,0))
 let top=ls.slice(start,start+140)
 $('list').innerHTML=(start?btn('goto','跳转至其他章节','wide'):'')+top.map(x=>`<button data-act="jump" data-v="${x.n}" class="${C?.n===x.n?'on':''}"><i>${String(x.n).padStart(2,'0')}</i><strong>${E(x.title)}</strong><small>${x.notes?'✧ ':''}${x.chars}</small></button>`).join('')+(ls.length>top.length?btn('goto','跳转至章节','wide'):'')+(!ls.length?'<small>'+ui('暂无匹配章节')+'</small>':'')
}
function renderSide(){
 if(!S)return
 toolState()
 for(let el of $('tabs').children)el.classList.toggle('on',side==el.dataset.act)
 let j=active(),all=S.jobs,plan=B.blue.outline||[],n=S.chapters.length+1,next=plan.find(v=>v.n===n)
 let tasks=j=>`<div class="card click" data-act="task" data-v="${j.id}"><div class="row"><b>${E(ui(roomDesk.kind(j.kind)))}</b><small>${ui(states[j.state])}</small></div><p class="mut">${E(ui('第{0}章',j.n)+' · '+ui(roomDesk.stage(j.stage)))}</p>${j.msg?`<p class="mut">${E(taskMessage(j.msg).slice(0,90))}</p>`:''}${btn('task',closed(j)?'查看过程':'查看与控制','link',j.id,'history')}</div>`
 let html=''
 if(side=='write'){
   let f=S.facts.find(f=>f.due&&!f.closed&&f.due<=n)
   html=(j?tasks(j):`<details class="hint"><summary><span class="memo">${icon('bookmark')}</span><div><small>${ui(next?'下章便签':'灵感便签')}</small><h4>${E(next?.title||B.title)}</h4></div><em></em>${icon('chevron')}</summary><p>${E(B.blue.上章建议||next?.beat||B.seed||ui('写下一句灵感，让故事从这里开始。'))}</p>${btn('plan','故事大纲','link')}</details>`)+
   `<div class="quick">${btn('outline','帮我拟大纲','','','book')}${btn('index','整理人物和剧情','','','star')}</div>`+
   (f?btn('memory',ui('待回收 · {0}',f.name),'link spaced','','bookmark'):(!j&&all.length?btn('task','创作过程','link spaced',(all.find(x=>x.kind==='run')||all[0]).id,'history'):''))
 }else if(side=='notes'){
   const text=dirty?body.value:C?.body||'',rows=C?.notes.length?paragraphsOf(text):[]
   html='<div class="notesMobile row">'+btn('annotate','添加批注','minor','','plus')+btn('handoff','传给 AI','primary','','send')+'</div>'+(C?.notes||[]).map((x,i)=>`<div class="card spaced"><small>${E(noteLabel(text,x,rows))}</small><div class="quote">${E(x.quote||ui('全章'))}</div><p>${E(x.note)}</p>${(x.quote?btn('locate','定位原文','link',i):'')}${btn('editNote','编辑批注','link',i)}</div>`).join('')+(!C?.notes.length?'<p class="mut spaced">'+ui('选中正文，再点「批注」。修订时会带上原句和批语。')+'</p>':'')
   if(H.local&&C?.notes.length)html+=btn('notesSkill','把批注攒成 Skill','minor wide','','layers')
 }else html=all.map(tasks).join('')||'<p class="mut">'+ui('让 AI 续写、改稿或翻译后，在这里看进度和结果。需要你决定时，点进去就能看稿。')+'</p>'
 if(side=='write'&&!j&&C)html+=btn('simulate','推演其他人物的行动','link spaced','','dice')
 $('info').innerHTML=html+(side==='write'&&H.local?'<button id="relayQuick" data-act="relayJump" hidden></button>':'')
 if(window.relayBox)window.relayBox.paint()
}
for(let s of ['write','notes','jobs'])acts[s]=()=>{side=s;renderSide()}
function meter(){
 toolState()
 let l=word(body.value)
 $('length').textContent=ui('{0} / {1} 字',l.toLocaleString(locales[uiLanguage]),B.cfg.size)
 $('pct').textContent=Math.floor(l/B.cfg.size*100)+'%';document.querySelector('.track b').style.width=Math.min(100,l/B.cfg.size*100)+'%'
 let issues=localIssues()
 $('lint').textContent=issues.length?ui('发现 {0} 项',issues.length):ui('校对')
 $('lint').classList.toggle('danger',!!issues.length)
 const marker=$('ayanCount')
 marker.hidden=!issues.length
 marker.textContent=issues.length?String(issues.length):''
}
// Keep exact textarea offsets. A repeated sentence must link to the second
// occurrence, not to an identically worded passage earlier in the chapter.
function proofItems(){
 const t=body.value,out=[],seen=new Map()
 let number=0
 const add=(message,start,length)=>out.push({message,start,length})
 for(const line of (B?.cfg?.ban||'').split('\n')){
  const term=line.trim()
  if(!term)continue
  const at=t.indexOf(term)
  if(at>=0)add(ui('命中禁用词 “{0}”',term),at,term.length)
 }
 for(const match of t.matchAll(/[^\n]+/g)){
  const l=match[0].trim()
  if(l)number++
  if(l.length<=14)continue
  const at=match.index+match[0].indexOf(l)
  if(seen.has(l))add(ui('与第 {0} 段重复',seen.get(l)),at,l.length)
  else seen.set(l,number)
  if(l.length>520)add(ui('这一段有 {0} 字，可以考虑分段',word(l)),at,l.length)
 }
 for(const pair of ['“”','「」','（）']){
  const [open,close]=pair,stack=[]
  if(!t.includes(open)&&!t.includes(close))continue
  let unmatched=-1
  for(let j=0;j<t.length;j++){
   if(t[j]===open)stack.push(j)
   else if(t[j]===close){
    if(stack.length)stack.pop()
    else if(unmatched<0)unmatched=j
   }
  }
  const at=unmatched<0?stack[0]:unmatched
  if(at!==undefined)add(ui('请检查 {0} 是否成对',pair),at,1)
 }
 return out
}
function localIssues(){return proofItems().map(x=>x.message)}
function chapterLabels(){
 const n=C?.n,chapter=n?ui('第{0}章',uiLanguage==='zh'?zh(n):n):''
 document.title=B.title+' · '+ui('写作室')
 $('crumb').textContent=B.title+(n?'　/　'+chapter:'')
 $('folio').textContent=chapter
}
function showChapter(reset=true){
 toolState()
 const n=C?.n
 $('sheet').hidden=!C;$('blank').hidden=!!C;$('meter').hidden=!C;$('restingCat').hidden=!C
 chapterLabels()
 if(!C){
  $('blank').innerHTML=`<div class="orn">✦</div><h2>${E(B.title)}</h2><p>${E(B.seed||ui('在这里落下故事的第一笔。'))}</p><div class="row spaced">${btn('run','从灵感开始','primary','','spark')}${btn('add','自己写第一章','minor')}</div>`
  return
 }
 body.value=C.body;body.setSelectionRange(0,0);title.value=C.title
 body.readOnly=title.readOnly=false;sel='';$('sel').hidden=true
 meter();resize()
 if(reset){$('reading').scrollTop=0;setStatus(offline?'离线快照':'已保存',offline)}
 $('list').querySelector('.on')?.scrollIntoView({block:'nearest'})
}
const dKey=()=>`xjDraft.${bookId}.${C?.n}`
function stash(){
 if(!C||!dirty)return
 try{localStorage.setItem(dKey(),JSON.stringify({rev:C.rev,n:C.n,title:title.value,body:body.value,notes:C.notes}))}
 catch{setStatus('缓存已满，请导出',true)}
}
function cache(){
 try{localStorage.setItem('xjLast',JSON.stringify({S:{...S,chapters:S.chapters.slice(Math.max(0,(C?.n||1)-55),(C?.n||1)+55),facts:S.facts.slice(0,60)},C,H}))}catch{}
}
function restoreDraft(){
 if(!C)return
 let raw=localStorage.getItem(dKey())
 if(!raw)return
 let d=JSON.parse(raw);title.value=d.title;body.value=d.body;C.notes=d.notes;dirty=true
 if(d.rev!==C.rev){blocked=true;setStatus('存在冲突',true);conflict()}
 else{setStatus('已恢复草稿',true);if(!offline)saveTimer=setTimeout(()=>flush().catch(e=>msg(e.message)),700)}
 resize();meter()
}
async function openBook(id,n,reset=true){
 if(dirty)await flush()
 if(changing)throw Error('正在切换章节')
 changing=true;body.readOnly=title.readOnly=true
 try{
  const s=await api('open',{b:id})
  n=Math.min(s.chapters.length,n||Number(localStorage['read.'+id])||1)
  const c=n?await api('chapter',{b:id,n}):null
  S=s;B=S.book;bookId=id;rev=B.rev;C=c;dirty=blocked=stale=offline=false
  localStorage.xjBook=id;localStorage['read.'+id]=n
  if(reset){$('filter').value='';$('ask').value=localStorage['ask.'+id]||''}
  if(reset)roomDesk.book()
  renderBook();showChapter(reset);cache();restoreDraft()
 }finally{changing=false;body.readOnly=title.readOnly=false}
}
function dirtyChange(){
 if(!C)return
 dirty=true;editing++;lastType=Date.now();sel='';$('sel').hidden=true;clearTimeout(saveTimer)
 setStatus(offline?'离线草稿':'正在记录',offline)
 if(!H?.local)window.relayBox?.paint()
 else if($('relayQuick'))$('relayQuick').hidden=true
 stash();resize();meter()
 if(!blocked)saveTimer=setTimeout(()=>flush().catch(()=>{}),1050)
}
async function flush(){
 clearTimeout(saveTimer)
 if(saving)await saving
 if(blocked){await conflict();throw new Error('请先处理两份文稿')}
 if(!dirty||!C)return
 let oldEdit=editing,record={rev:C.rev,title:title.value,body:body.value,notes:structuredClone(C.notes)}
 saving=api('save',{...record,withHabits:true}).then(v=>{
  if(v.habitStatus)S.habits=v.habitStatus
  C.rev=v.rev;C.body=v.body;C.summary=v.summary;C.chars=v.chars
  if(oldEdit===editing){dirty=false;C.title=v.title;title.value=v.title;localStorage.removeItem(dKey())}else stash()
  offline=false;rev++;B.rev=rev
  let x=S.chapters.find(x=>x.n===C.n);Object.assign(x,{title:v.title,rev:v.rev,chars:v.chars,notes:v.notes.length})
  S.facts=S.facts.filter(x=>x.manual||x.n!==C.n||v.summary)
  setStatus(dirty?'正在记录':'已保存');renderBook();cache()
 }).catch(async err=>{
  stash();setStatus(err.status==409?'存在冲突':'保留本地稿',true)
  if(err.status==409){blocked=true;await conflict()}
  throw err
 }).finally(()=>saving=null)
 await saving
 if(dirty)await flush()
}
let noteEditRange=null
body.addEventListener('beforeinput',e=>{
 noteEditRange=C?.notes.length?{chapter:C,before:body.value,from:body.selectionStart,to:body.selectionEnd,kind:e.inputType}:null
})
body.oninput=()=>{
 const edit=noteEditRange;noteEditRange=null
 if(edit&&edit.chapter===C){
  const {before,kind}=edit,after=body.value
  let {from,to}=edit
  // Backspace and forward delete start from a collapsed caret. Infer how
  // many UTF-16 units disappeared, including graphemes and word deletes.
  if(from===to&&before.length>after.length&&kind?.startsWith('delete')){
   if(kind.endsWith('Backward'))from=Math.max(0,from+after.length-before.length)
   if(kind.endsWith('Forward'))to=Math.min(before.length,to+before.length-after.length)
  }
  const exact=after.length>=before.length-(to-from)&&after.startsWith(before.slice(0,from))&&after.endsWith(before.slice(to))
  C.notes=rebaseNotes(C.notes,before,after,exact?[from,to]:null)
 }
 dirtyChange()
}
title.oninput=dirtyChange
$('ask').oninput=()=>{localStorage['ask.'+bookId]=$('ask').value}
window.addEventListener('beforeunload',e=>{if(dirty){stash();e.preventDefault();e.returnValue=''}})
document.addEventListener('visibilitychange',()=>{if(document.hidden&&dirty){stash();flush().catch(()=>{})}})
body.onselect=()=>{sel=body.value.slice(body.selectionStart,body.selectionEnd);$('sel').hidden=!sel.trim()}
body.onkeyup=body.onpointerup=()=>{if(body.selectionStart===body.selectionEnd){sel='';$('sel').hidden=true}}
document.addEventListener('keydown',e=>{
 if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()=='s'){e.preventDefault();flush().catch(err=>msg(err.message))}
 if(e.key=='Escape'&&!dlg.open){document.body.classList.remove('focus');updateDock()}
 if(e.key=='Enter'&&(e.ctrlKey||e.metaKey)&&document.activeElement===$('ask'))acts.chat().catch(err=>msg(err.message))
})
acts.jump=async n=>{
 if(n<1||n>S.chapters.length)return
 const mode=dlg.open?'write':document.body.dataset.mode
 await flush();closePane();mapTab('paper');await openBook(bookId,+n)
 if(C&&!blocked&&['paragraphs','compare'].includes(mode))await acts[mode]()
}
acts.prev=()=>acts.jump(C.n-1);acts.next=()=>acts.jump(C.n+1)
acts.quote=()=>{$('sel').hidden=true;showSide('write');$('ask').value='「'+sel.slice(0,2400)+'」\n';$('ask').focus();$('ask').oninput()}
function copyText(text){
 if(navigator.clipboard)return navigator.clipboard.writeText(text).then(()=>msg('已复制'))
 let f=document.createElement('textarea');(dlg.open?$('panel'):document.body).append(f);f.value=text;f.select();document.execCommand('copy');f.remove();msg('已复制')
}
acts.copy=()=>copyText(sel)
function findText(s,pos){
 let i=Number.isInteger(pos)?(pos>=0&&body.value.slice(pos,pos+s.length)===s?pos:-1):body.value.indexOf(s)
 if(i<0||!s)return msg('原句已变动，可在「对比修改」中查看旧稿')
 closePane();roomDesk.write();mapTab('paper')
 const chapter=C
 requestAnimationFrame(()=>{
  if(dlg.open||blocked||C!==chapter||body.value.slice(i,i+s.length)!==s)return
  resize();body.focus({preventScroll:true});body.setSelectionRange(i,i+s.length)
  const f=body.cloneNode();f.style.cssText=body.style.cssText+';position:absolute;top:-99999px;min-height:0;height:0;font-size:'+getComputedStyle(body).fontSize+';line-height:'+getComputedStyle(body).lineHeight+';width:'+body.clientWidth+'px';f.value=body.value.slice(0,i)
  $('sheet').append(f);$('reading').scrollTop=Math.max(0,f.scrollHeight-35);f.remove()
 })
}
acts.locate=i=>findText(C.notes[i].quote,notePosition(body.value,C.notes[i]))
function updateDock(){
 window.relayBox?.paint()
 const focused=document.body.classList.contains('focus')
 const current=document.body.dataset.tab
 const narrow=mobile()
 const strip=(focused||narrow&&current!=='pal')
 const button=$('hostSwitch')
 const heading=document.querySelector(!narrow&&current!=='pal'&&document.body.dataset.view==='book'?'#library header':'#pal header')
 if(button.parentElement!==heading)heading.querySelector('b').after(button)
 const target=window.roomDesk?.petSlot()||(strip?(current==='shelf'&&!focused?$('library'):document.querySelector('main')):$('pal'))
 if($('dock').parentElement!==target)target.insertBefore($('dock'),target.children[1])
 const viewport=window.visualViewport
 const keyboard=narrow&&viewport&&innerHeight-viewport.height>125
 document.body.classList.toggle('mini',Boolean(keyboard||window.innerHeight<540))
 if(viewport&&narrow){
  document.body.style.setProperty('--usable',viewport.height+'px')
  document.body.style.setProperty('--offsetY',viewport.offsetTop+'px')
 }else{
  document.body.style.removeProperty('--usable');document.body.style.removeProperty('--offsetY')
 }
 if(petPoint)movePet()
}
const petNames={GPT:'GPT 龙娘',Claude:'Claude 大小姐',Gemini:'Gemini',Local:'Max'}
let petPoint=null,petPress=null,petScale=Math.max(.65,Math.min(1.75,+localStorage.xjPetScale||1))
// Keep the caption in an interline gap when the pet floats over the manuscript.
let hintFrame=0,hintCrown=0
function placePetHint(){
 if(hintFrame||!petPoint||petPress||!H?.local)return
 hintFrame=requestAnimationFrame(()=>{
  hintFrame=0
  const scene=$('scene')
  if(!petPoint||petPress||!scene.classList.contains('free'))return
  const pet=scene.getBoundingClientRect()
  if(!pet.width)return
  const x=pet.left+pet.width/2,top=pet.top,margin=18
  let bottom=Math.max(margin,top+pet.height*hintCrown/100)
  const paper=body.getBoundingClientRect(),view=$('reading').getBoundingClientRect()
  if(paper.width&&x+44>paper.left&&x-44<paper.right&&bottom>Math.max(view.top,paper.top)&&bottom-16<Math.min(view.bottom,paper.bottom)){
   const style=getComputedStyle(body),line=parseFloat(style.lineHeight)
   if(line>0){
    const origin=paper.top+parseFloat(style.paddingTop)-body.scrollTop
    const nearest=origin+Math.round((bottom-8-origin)/line)*line+8
    const gap=nearest>bottom+pet.height*.055?nearest-line:nearest
    if(gap>=margin)bottom=gap
   }
  }
  const rail=$('library'),bounds=rail.getBoundingClientRect()
  const onRail=x>bounds.left&&x<bounds.right&&bottom>bounds.top&&bottom<bounds.bottom
  scene.style.setProperty('--hint-color',onRail?getComputedStyle(rail).color:'var(--ink)')
  scene.style.setProperty('--hint-y',(bottom-top)+'px')
 })
}
function movePet(x,y){
 const node=$('scene'),viewport=window.visualViewport
 node.classList.add('free');$('petHome').hidden=false
 const w=Math.max(0,(viewport?.width||innerWidth)-node.offsetWidth),h=Math.max(0,(viewport?.height||innerHeight)-node.offsetHeight)
 const fit=n=>Math.min(1,Math.max(0,n||0))
 if(x!=null)petPoint=[fit((x-(viewport?.offsetLeft||0))/(w||1)),fit((y-(viewport?.offsetTop||0))/(h||1))]
 node.style.left=((viewport?.offsetLeft||0)+w*petPoint[0])+'px'
 node.style.top=((viewport?.offsetTop||0)+h*petPoint[1])+'px'
 placePetHint()
}
acts.petHome=()=>{
 petPoint=null;localStorage.removeItem('xjPetSpot');$('scene').classList.remove('free');$('petHome').hidden=true
 $('scene').style.left=$('scene').style.top=''
 requestAnimationFrame(resize)
}
acts.petScale=v=>{
 petScale=v==='reset'?1:Math.max(.65,Math.min(1.75,Math.round((petScale+(Number(v)||0))*100)/100))
 document.body.style.setProperty('--pet-scale',petScale)
 if(v)localStorage.xjPetScale=petScale
 if($('petSize')){
  $('petSize').textContent=Math.round(petScale*100)+'%'
  $('petZoom').value=Math.round(petScale*100)
  for(const control of dlg.querySelectorAll('[data-act=petScale]'))control.disabled=+control.dataset.v<0?petScale<=.65:petScale>=1.75
 }
 if(petPoint)movePet()
 requestAnimationFrame(resize)
}
acts.petTap=()=>{if(paused)acts.pauseMotion();live?.react()}
function endPetPress(e){
 let p=petPress
 if(!p||(e&&e.pointerId!==p.id))return
 clearTimeout(p.timer);petPress=null;document.body.classList.remove('dragOnEdge')
 if(p.moved){
  $('scene').classList.remove('dragging')
  placePetHint()
  live.drag(false)
  localStorage.xjPetSpot=JSON.stringify(petPoint)
 }else if(e?.type==='pointerup')acts.petTap()
}
function bindPet(c){
 c.onpointerdown=e=>{
  if(e.button!==0||petPress||!e.isPrimary)return
  e.preventDefault()
  const r=c.getBoundingClientRect()
  const p=petPress={x:e.clientX,y:e.clientY,u:(e.clientX-r.left)/r.width,v:(e.clientY-r.top)/r.height,id:e.pointerId,large:c.parentElement.id!=='scene'}
  c.setPointerCapture(e.pointerId)
  if(!p.large)p.timer=setTimeout(()=>{endPetPress();acts.theater()},560)
 }
 c.onpointermove=e=>{
  let p=petPress
  if(p&&p.id!==e.pointerId)return
  if(p&&!p.large&&(p.moved||Math.hypot(e.clientX-p.x,e.clientY-p.y)>5)){
   if(!p.moved){clearTimeout(p.timer);live.drag(true);p.moved=true;$('scene').classList.add('free','dragging')}
   live.pull(e.clientX-(p.lastX??p.x),e.clientY-(p.lastY??p.y),e.timeStamp-(p.stamp??e.timeStamp-17))
   p.lastX=e.clientX;p.lastY=e.clientY;p.stamp=e.timeStamp
   movePet(e.clientX-c.offsetWidth*p.u,e.clientY-c.offsetHeight*p.v)
   if(e.pointerType==='mouse'&&window.offerDesktop)offerDesktop(e,p)
   return
  }
  const r=c.getBoundingClientRect()
  live.aim((e.clientX-r.left)/r.width*2-1,(e.clientY-r.top)/r.height*2-1)
 }
 c.onpointerup=c.onpointercancel=c.onlostpointercapture=endPetPress
 c.oncontextmenu=e=>{e.preventDefault();endPetPress();if(c.parentElement.id==='scene')acts.theater()}
 c.onkeydown=e=>{
  if(['Enter',' '].includes(e.key)){e.preventDefault();acts.petTap()}
  if(e.key==='Home')acts.petHome()
 }
 window.addEventListener('blur',()=>endPetPress())
}
function motionButtons(){
 $('motion').innerHTML=icon(paused?'play':'pause')
 $('motion').title=ui(paused?'继续动画':'暂停动画')
 if($('petPause'))$('petPause').textContent=$('motion').title
}
function alignPet(){
 $('scene').classList.toggle('computerPet',!!H.local)
 const c=$('actor')
 if(live?.actor===petIdentity(H.host))return
 if($('petPlay'))closePane()
 live=makeWritingPet(c,H.host);live.pause(paused);motionButtons()
 c.setAttribute('aria-label',ui(petNames[live.actor])+' · '+ui('轻触摸头，拖动换位置，长按或右击打开桌宠菜单'))
}
function animate(){
 applyPetVisibility();alignPet();bindPet($('actor'))
 window.addEventListener('resize',updateDock)
 window.visualViewport?.addEventListener('resize',updateDock)
 window.visualViewport?.addEventListener('scroll',updateDock)
 try{
  let a=JSON.parse(localStorage.xjPetSpot||'null')
  if(Array.isArray(a)&&a.length===2&&a.every(x=>Number.isFinite(x)&&x>=0&&x<=1))petPoint=a
 }catch{}
 acts.petScale();updateDock()
 const scene=$('scene')
 let scrollEnd
 const measure=new ResizeObserver(placePetHint)
 for(const element of [scene,body,$('reading')])measure.observe(element)
 $('reading').addEventListener('scroll',()=>{
  if(!petPoint)return
  scene.classList.add('hintScrolling')
  clearTimeout(scrollEnd)
  scrollEnd=setTimeout(()=>{scene.classList.remove('hintScrolling');placePetHint()},130)
 },{passive:true})
 function frame(t){
  const j=active()||window.outsideJob,working=['running','pausing'].includes(j?.state)
  const reviewOpen=dlg.open&&$('taskPet')&&$('record')?.childElementCount
  const m=preview||(working?(['draft','polish','line','translate'].includes(j.stage)?'write':'read'):reviewOpen||sel?.trim()?'read':Date.now()-lastType<4200?'write':side==='notes'&&$('info').offsetWidth?'read':'idle')
  live.setScene(m)
  if(localStorage.xjHidePet!=='1'&&(!document.body.classList.contains('deskActive')||$('taskPet')?.contains($('actor'))||$('petPlay')))live.tick(t)
  if(petPoint&&!petPress&&H.local){
   // The seated pose is lower inside the same 512 × 576 canvas. Keep the caption above the head.
   const eye=live.frame().eyeY||206
   const crown=live.actor==='Local'?0:Math.max(0,Math.min(21,Math.round((eye-206)/6)))
   if(crown!==hintCrown){hintCrown=crown;placePetHint()}
  }
  const s=ui(paused?'已暂停':working&&!preview?roomDesk.stage(j.stage):m==='write'?'写字中':m==='read'?'读稿中':petNames[live.actor])
  if($('activity').textContent!==s)$('activity').textContent=s
  requestAnimationFrame(frame)
 }
 requestAnimationFrame(frame)
}
acts.pauseMotion=()=>{
 if(!live)return
 paused=!paused;live.pause(paused);localStorage.xjPause=paused?'1':'0';motionButtons()
}
acts.theater=()=>{
 edgePet.clear()
 if(!live||dlg.open)return
 let scenes=[['','跟随创作'],['idle','待机'],['pet','打招呼'],['cheer','庆祝'],['snack','小点心'],['rest','打盹'],['write','提笔写字'],['read','翻书思考']]
 if(live.actor==='Local')scenes=scenes.filter(([v])=>!['snack','read'].includes(v))
 modal(ui(petNames[live.actor])+' · '+ui('桌宠'),`<div class="petChoices" id="stage">${scenes.map(([v,l])=>btn('pose',l,v?'minor':'primary',v)).join('')}${btn('petPlay','玩一会儿','','','dice')}</div>
 <div class="petSettings">${btn('petScale','−','','-.1')}<input type="range" id="petZoom" min="65" max="175" step="5" value="${Math.round(petScale*100)}" aria-label="${ui('桌宠大小')}"><output id="petSize">${Math.round(petScale*100)}%</output>${btn('petScale','＋','','.1')}<em></em>
 ${btn('togglePet','隐藏桌宠')}${btn('petConfig','桌宠设置')}<button id="petPause" data-act="pauseMotion"></button>${btn('petReset','恢复位置和大小')}</div>
`)
 motionButtons()
 const anchor=()=>{
  if(!dlg.open||!$('stage'))return
  const v=window.visualViewport,w=v?.width||innerWidth,h=v?.height||innerHeight
  const a=$('actor').getBoundingClientRect(),bw=dlg.offsetWidth,bh=dlg.offsetHeight,space=7
  const l=a.left+a.width*.18-bw-space,r=a.right-a.width*.18+space
  let x=l>=space?l:r+bw+space<=w?r:(a.left+a.width/2-bw/2)
  let y=l>=space||r+bw+space<=w?a.top+a.height/2-bh/2:a.bottom+bh+space*2<h?a.bottom+space:a.top-bh-space
  dlg.style.left=Math.max(space,Math.min(x,w-bw-space))+'px'
  dlg.style.top=Math.max(space,Math.min(y,h-bh-space))+'px'
 }
 anchor()
 const obs=new ResizeObserver(anchor);obs.observe($('actor'))
 window.addEventListener('resize',anchor)
 dlg.addEventListener('close',()=>{obs.disconnect();window.removeEventListener('resize',anchor)},{once:true})
 $('petZoom').oninput=()=>acts.petScale(+$('petZoom').value/100-petScale)
 acts.petScale()
}
acts.pose=m=>{
 if(paused)acts.pauseMotion()
 preview=m;live.cancel();live.setScene(m||'idle')
 for(let b of document.querySelectorAll('.petChoices [data-act=pose]'))b.className=b.dataset.v===m?'primary':'minor'
}
acts.petReset=()=>{acts.petHome();acts.petScale('reset')}
dlg.addEventListener('pointerdown',e=>{
 if(e.target!==dlg||!$('stage'))return
 const r=dlg.getBoundingClientRect()
 if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)closePane()
})
function returnActor(){
 $('petPlay')?.dispose?.()
 if($('stage')){preview='';live?.cancel();dlg.style.removeProperty('left');dlg.style.removeProperty('top')}
 if(edgePet.hidden)return
 if($('actor').parentElement.id==='scene')return
 if($('actor').parentElement.id==='stage'){preview='';live?.cancel()}
 $('scene').prepend($('actor'));updateDock()
}

function applyPetVisibility(){
 edgePet.clear()
 document.body.classList.toggle('noPet',localStorage.xjHidePet==='1')
 requestAnimationFrame(resize)
}
acts.togglePet=()=>{
 if(localStorage.xjHidePet==='1'){localStorage.xjHidePet='0';return applyPetVisibility()}
 if(edgePet.hidden)return edgePet.restore()
 closePane()
 return edgePet.hide()
}
window.addEventListener('storage',e=>{
 if(e.key==='xjHidePet'){if(($('stage')||$('petPlay'))&&dlg.open)closePane();applyPetVisibility()}
})
function petOptions(){
 const item=(id,name,info,off)=>`<label class="petSwitch"><span><b>${ui(name)}</b><small>${ui(info)}</small></span><input type="checkbox" role="switch" id="${id}" ${off?'disabled':'checked'}></label>`
 return `<section class="petOptions"><div id="petLift"></div><h4>${ui('桌宠显示')}</h4>
 ${item('petOnPage','写作室里的桌宠','仅影响这个浏览器，关闭后腾出写作空间。',false)}
 ${H.local?(desktopStatus?.platform==='darwin'&&!desktopStatus.available?'<small>'+E(ui('Mac 悬浮窗需要已有的 Swift 编译器，仍可使用网页桌宠。'))+'</small>':item('petOnDesk',desktopStatus?.platform==='darwin'?'Mac 桌面悬浮窗':'Windows 桌面悬浮窗','控制已打开的桌宠，隐藏后可在这里恢复。',true)):''}
 ${H.local&&desktopStatus?.available?btn('rescuePet','找回桌宠 · 移回屏幕右下角','minor','','pet'):''}
 <small id="petNotice">${ui('立即生效，不影响写作和批改任务。')}</small></section>`
}
acts.petConfig=()=>{
 modal('桌宠设置',petOptions()+'<div class="row end spaced">'+btn('close','完成','primary')+'</div>')
 readPetOptions()
}
async function readPetOptions(){
 const page=$('petOnPage'),desk=$('petOnDesk'),notice=$('petNotice')
 page.checked=localStorage.xjHidePet!=='1'
 page.onchange=()=>{localStorage.xjHidePet=page.checked?'0':'1';applyPetVisibility()}
 if(!desk)return
 try{const state=await api('pet');desk.checked=!state.disabled;desk.disabled=false}
 catch{notice.textContent=ui('桌面开关需要连接新版写作室服务。');return}
 desk.onchange=async()=>{
  const v=desk.checked;desk.disabled=true
  try{
   const response=await api('petToggle',{disabled:!v})
   desk.checked=!response.disabled
   notice.textContent=ui(v?(desktopStatus?.platform==='darwin'?'已允许显示。可点「移到桌面」重新打开。':'已允许显示。独立程序如已退出，请重新打开桌宠.exe。'):'桌面悬浮窗将在几秒内隐藏。')
  }catch(e){desk.checked=!v;notice.textContent=ui(e.message)}
  finally{desk.disabled=false}
 }
}
