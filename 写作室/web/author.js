'use strict'
// Preserve exact paragraph spans and the intervening whitespace.
function paragraphsOf(text){
 const out=[]
 for(const m of text.matchAll(/[^\r\n]+/g))
  if(m[0].trim())out.push({text:m[0],start:m.index,end:m.index+m[0].length})
 return out
}
const tagNames=['AI腔/翻译腔','上下文接不上','晦涩看不懂','多余定语/废话','对白不像活人','换词搭配错位','人设偏了','好句习惯保留','仅这次']
function tagTray(){
 return '<div class="tagTray">'+tagNames.map(t=>'<button type="button" aria-pressed="false" data-tag="'+E(t)+'">'+E(ui(t))+'</button>').join('')+'</div>'
}
function bindTags(wrap){
 for(let el of wrap.querySelectorAll('.tagTray button'))el.onclick=()=>el.setAttribute('aria-pressed',el.getAttribute('aria-pressed')!=='true')
}
function tagNote(wrap,note){
 return Array.from(wrap.querySelectorAll('.tagTray button[aria-pressed=true]'),b=>'【'+(b.dataset.original||ui(b.dataset.tag))+'】').join('')+note.trim()
}
// Offsets use the browser's UTF-16 indices. A stale or ambiguous quote must
// never fall back to the first identical sentence in a different paragraph.
addWords(`
编辑批注|Edit note|注釈を編集
移除批注|Remove note|注釈を削除
确认移除这条批注|Confirm removal|この注釈を削除する
批注已更新，请重新打开|This note changed. Open it again.|注釈が更新されました。もう一度開いてください。
批注已移除|Note removed|注釈を削除しました
语音批注|Voice note|音声メモ
原句已变动|Quote changed|原文が変更されました
请先保存当前语音批注，再更换引用|Save this voice note before choosing a different quote.|引用を変える前に、この音声メモを保存してください。
第 {0} 段 · 第 {1} 字|Paragraph {0} · character {1}|第{0}段落・{1}文字目
第 {0} 至 {1} 段|Paragraphs {0}–{1}|第{0}〜{1}段落
`)
function noteAt(text,quote,note,pos,spoken=false){
 const item={quote,note}
 if(spoken)item.voice=true
 if(quote&&(spoken||text.indexOf(quote)!==text.lastIndexOf(quote)))item.start=pos
 return item
}
function notePosition(text,x){
 if(!x.quote)return -1
 if(x.start!==undefined)return Number.isInteger(x.start)&&x.start>=0&&text.startsWith(x.quote,x.start)?x.start:-1
 const pos=text.indexOf(x.quote)
 return pos===text.lastIndexOf(x.quote)?pos:-1
}
function noteLabel(text,x,lines){
 if(text.includes('\r')){text=text.replace(/\r\n?/g,'\n');lines=null}
 const parts=x.voice===true?[ui('语音批注')]:[]
 if(x.quote){
  const pos=notePosition(text,x)
  if(pos<0)parts.push(ui('原句已变动'))
  else{
   const rows=lines||paragraphsOf(text),index=rows.findIndex(r=>r.end>pos),row=rows[index]
   const end=atOffset(rows,pos+x.quote.length-1)
   if(row&&end>index)parts.push(ui('第 {0} 至 {1} 段',index+1,end+1))
   else if(row){
    const repeated=row.text.indexOf(x.quote)!==row.text.lastIndexOf(x.quote)
    parts.push(repeated?ui('第 {0} 段 · 第 {1} 字',index+1,[...text.slice(row.start,pos)].length+1):ui('第 {0} 段',index+1))
   }
  }
 }
 return parts.join(' · ')
}
// Map edits using the actual replaced range when available. When the caller
// supplied only before/after text, don't choose between equally plausible
// insertions or deletions of identical text.
function rebaseNotes(notes,before,after,range=null){
 if(!notes.length||before===after)return notes
 const delta=after.length-before.length
 let left=0,right=before.length
 if(range){
  left=range[0];right=range[1]
 }else{
  const n=Math.min(before.length,after.length)
  let prefix=0,suffix=0
  while(prefix<n&&before[prefix]===after[prefix])prefix++
  while(suffix<n&&before[before.length-1-suffix]===after[after.length-1-suffix])suffix++
  left=Math.min(prefix,n-suffix);right=before.length-Math.min(suffix,n-prefix)
 }
 return notes.map(x=>{
  if(!x.quote)return x
  const pos=notePosition(before,x)
  // Legacy unanchored notes are usable only while their match is unique.
  if(pos<0){
   if(x.start!==-1&&(x.start!==undefined||before.includes(x.quote)||after.includes(x.quote)))return {...x,start:-1}
   return x
  }
  let next=-1
  if(pos+x.quote.length<=left)next=pos
  else if(pos>=right)next=pos+delta
  else if(range&&right+delta>left){
   const a=before.slice(left,right),b=after.slice(left,right+delta)
   const hit=b.indexOf(x.quote)
   if(hit>=0&&hit===b.lastIndexOf(x.quote)&&a.indexOf(x.quote)===a.lastIndexOf(x.quote))next=left+hit
  }
  if(next<0||!after.startsWith(x.quote,next)){
   return x.start===undefined&&!after.includes(x.quote)?x:{...x,start:-1}
  }
  return x.start===undefined&&after.indexOf(x.quote)===after.lastIndexOf(x.quote)?x:{...x,start:next}
 })
}
function voiceTarget(field,root,from,quote,index,selection,source=body.value,noteOnly=false){
 field.addEventListener('input',()=>{if(!field.value.trim())delete field.dataset.voice})
 window.voiceDesk?.attach({field,root,noteOnly,chapter:C.n,book:bookId,rev:C.rev,source,from,quote,index,
  getSelection:selection||(()=>({from,quote})),
  onTranscript(){
   if(!root.isConnected||(!dlg.open&&!root.closest('#deskBody')))return
   field.dataset.voice='1';if(root.id==='revPane')rememberPass()
  }})
}
function toolState(){
 const count=C?.notes.length||0
 for(const badge of [$('noteCount'),$('sideCount')]){
  badge.hidden=!count;badge.textContent=count>99?'99+':String(count)
  badge.title=ui('本章批注 · {0} 条',count)
  if(badge.id==='noteCount')badge.setAttribute('aria-label',badge.title)
 }
 for(const b of $('authorTools').querySelectorAll('button'))b.disabled=!C&&b.dataset.act!=='skills'
 for(const [act,off] of [['prev',!C||C.n<=1],['next',!C||C.n>=S.chapters.length]])$('meter').querySelector('[data-act='+act+']').disabled=off
}
function showSide(name){
 document.body.classList.remove('focus')
 side=name;renderSide()
 mapTab('pal')
 $('info').scrollTop=0
}
acts.showNotes=()=>showSide('notes')
window.reviewSnapshot=async(n=C?.n,known=null)=>{
 if(!n)return null
 const b=bookId,slot='xjOrigin.'+b+'.'+n
 const records=known||await api('history',{b,n})
 if(!records.length)return null
 const earliest=records.at(-1).id
 const id=+(localStorage.getItem(slot)||0)
 let v
 if(id&&id<earliest)try{v=await api('past',{b,n,id})}catch(e){if(offline)throw e}
 if(!v)v=await api('past',{b,n,id:earliest})
 if(!v.body.trim()){
  const first=records.slice().reverse().find(x=>x.chars)
  if(!first)return null
  v=await api('past',{b,n,id:first.id})
 }
 try{localStorage.setItem(slot,v.id)}catch{}
 return v
}
window.reviewBaseline=async(n=C?.n,known=null)=>(await window.reviewSnapshot(n,known))?.body??null
window.applyComparison=async(expected,next,notes)=>{
 if(!C||changing||body.value!==expected)throw Error(ui('正文已变化，请重新打开对比'))
 if(typeof next!=='string'||next.length>500000)throw Error(ui('单章请控制在 50 万字符以内'))
 if(notes&&notes.length>300)throw Error(ui('每章最多保存 300 条批注'))
 if(expected===next&&!notes)return
 body.value=next
 C.notes=notes||rebaseNotes(C.notes,expected,next)
 dirtyChange();toolState()
 await flush()
}
function restoreSelection(text,position){
 if(!body.value.startsWith(text,position))return false
 body.setSelectionRange(position,position+text.length);sel=text;return true
}
function noteEditor(index=null){
 if(!C)return msg('请先打开章节')
 const editing=index!==null,old=editing?C.notes[index]:null
 if(editing&&!old)return msg('批注已更新，请重新打开')
 const chosen=body.value.slice(body.selectionStart,body.selectionEnd)
 const quote=old?old.quote||'':chosen.trim()?chosen:''
 const from=old&&quote?notePosition(body.value,old):body.selectionStart
 const label=old&&quote?noteLabel(body.value,old):ui(quote?'选中文字':'本章整体意见')
 const original=old?JSON.stringify(old):''
 modal(editing?'编辑批注':'添加批注',`<div id="noteEdit" class="stack"><div class="row noteScope"><b>${E(label)}</b><em></em>${editing?'':btn('listFromNote',ui('本章批注 · {0} 条',C.notes.length),'link','','checklist')}</div>
 <div class="quote">${E(quote||ui('本章整体意见'))}</div>
 ${tagTray()}${area('crit','批注意见','',3)}
 <div class="row">${editing?btn('removeNote','移除批注','link'):'<small>'+E(ui('可直接选标签，也可以写下修改意见。'))+'</small>'}<em></em>${btn('addNote','保存批注','primary')}</div></div>`)
 const pane=$('noteEdit'),field=$('crit')
 pane.annotation={b:bookId,n:C.n,source:body.value,quote,from,index,original}
 bindTags(pane)
 // Keep the spelling used by the author when the UI language changes.
 if(old){
  let rest=old.note
  for(let m;(m=/^【([^】]+)】/.exec(rest));){
   const tag=Array.from(pane.querySelectorAll('[data-tag]')).find(b=>b.getAttribute('aria-pressed')==='false'&&
    (b.dataset.tag===m[1]||Object.values(roomWords.get(b.dataset.tag)||{}).includes(m[1])))
   if(!tag)break
   tag.dataset.original=m[1];tag.setAttribute('aria-pressed','true');rest=rest.slice(m[0].length)
  }
  field.value=rest
 }
 if(from>=0)voiceTarget(field,pane,from,quote,atOffset(spans(),from))
 if(!mobile())field.focus()
}
acts.annotate=()=>noteEditor()
acts.editNote=i=>noteEditor(Number(i))
acts.listFromNote=()=>{
 if(window.voiceDesk?.busy())return
 const pane=$('noteEdit')
 if(!pane)return
 if(value('crit')||pane.querySelector('[data-tag][aria-pressed=true]')){
  msg('请先保存这条批注，或关闭后放弃草稿');return
 }
 closePane();showSide('notes')
}
async function saveNote(el,remove){
 if(window.voiceDesk?.busy())return
 const pane=$('noteEdit')
 if(!dlg.open||!pane?.annotation||pane.inert)return
 const {b,n,quote,from,source,index,original}=pane.annotation
 const editing=index!==null,old=editing?C?.notes[index]:null
 if(!C||bookId!==b||n!==C.n||body.value!==source||from>=0&&body.value.slice(from,from+quote.length)!==quote)return msg('原文已变化，请重新选择')
 if(editing&&(!old||JSON.stringify(old)!==original))return msg('批注已更新，请重新打开')
 if(remove){
  if(!editing)return
  if(el.dataset.confirm!=='yes'){
   el.dataset.confirm='yes';el.textContent=ui('确认移除这条批注');return
  }
  C.notes.splice(index,1)
 }else{
  const note=tagNote(pane,value('crit')),spoken=$('crit').dataset.voice==='1'
  if(!note)return msg('选一个标签或写下批注意见')
  if(editing){
   const saved={...old,note}
   if(spoken){saved.voice=true;if(quote&&from>=0)saved.start=from}
   if(JSON.stringify(saved)===original){closePane();return}
   C.notes[index]=saved
  }else{
   if(C.notes.length>=300)return msg('本章已有 300 条批注')
   C.notes.push(noteAt(body.value,quote,note,from,spoken))
  }
 }
 pane.inert=true
 const stay=document.body.classList.contains('focus')||mobile()&&document.body.dataset.tab!=='pal'
 const offset=$('reading').scrollTop
 dirtyChange();closePane()
 if(!editing)body.setSelectionRange(from,from)
 toolState()
 if(stay){
  side='notes';renderSide();$('reading').scrollTop=offset
 }else showSide('notes')
 await flush()
 if(!dirty&&!blocked&&bookId===b&&C?.n===n)await roomDesk.updated()
 if((stay||remove)&&!dirty&&!blocked&&!dlg.open&&bookId===b&&C?.n===n)msg(remove?'批注已移除':'批注已保存')
}
acts.addNote=(v,el)=>saveNote(el,false)
acts.removeNote=(v,el)=>saveNote(el,true)

let pass,turning=false
function spans(text=body.value){
 let lines=paragraphsOf(text)
 return lines.length?lines:[{text:'',start:0,end:0}]
}
const passKey=()=> 'xjParagraph.'+bookId+'.'+C.id
const atOffset=(lines,pos)=>Math.max(0,lines.findLastIndex(x=>x.start<=pos))
function preparePass(index,fromDraft=true){
 const text=body.value,lines=spans(text),k=passKey()
 let resume,changes=[]
 try{resume=JSON.parse(localStorage.getItem(k));changes=resume?.seen||[]}catch{}
 if(fromDraft&&resume?.draft&&resume.rev===C.rev)index=resume.index
 if(!Number.isInteger(index)){
  const pos=body.selectionStart
  index=pos&&pos!==text.length?atOffset(lines,pos):resume?.index||0
 }
 index=Math.max(0,Math.min(index,lines.length-1))
 pass={b:bookId,n:C.n,key:k,title:C.title,rev:C.rev,source:text,lines,index,row:lines[index],seen:new Set(changes),draft:null}
 if(fromDraft&&resume?.draft){
  if(resume.rev===C.rev && resume.index===index)pass.draft=resume.draft
  else pass.orphan=resume.draft
 }
}
function keepPass(draft){
 if(!pass)return
 try{localStorage.setItem(pass.key,JSON.stringify({rev:pass.rev,index:pass.index,seen:[...pass.seen],draft:draft||pass.orphan}))}
 catch{msg('无法缓存修改，请点保存')}
}
function passDraft(){
 return {after:$('revText').value,note:$('revOpinion').value,quote:pass.quote,where:pass.where,
  voice:$('revOpinion').dataset.voice==='1',tags:Array.from($('revPane').querySelectorAll('.tagTray [aria-pressed=true]'),x=>x.dataset.tag)}
}
function passChanged(){
 const d=passDraft()
 return d.after!==pass.row.text||d.note.trim()||d.tags.length?d:null
}
function rememberPass(){
 if($('revPane')&&pass)keepPass(passChanged())
}
function renderPass(intent='edit'){
 let {lines,index,row,draft}=pass
 const d=draft||{},old=lines[index-1],later=lines[index+1]
 pass.quote=d.quote??row.text;pass.where=d.where??0
 let current=pass.index+1
 const nav=(label,move,disabled,primary='')=>'<button type="button" data-move="'+move+'" class="'+primary+'" '+(disabled?'disabled':'')+'>'+(Number.isInteger(Number(move))?label:E(ui(label)))+'</button>'
 roomDesk.editor(pass,intent,`<div id="revPane">
 <div class="chNav">${nav('‹ 上一章','prevChapter',C.n===1)}
 <select id="chapterPicker" aria-label="${E(ui('选择修改章节'))}">${S.chapters.map(c=>'<option value="'+c.n+'" '+(c.n===C.n?'selected':'')+'>'+E(ui('第{0}章',c.n))+' · '+E(c.title)+'</option>').join('')}</select>
 ${nav('下一章 ›','nextChapter',C.n===S.chapters.length)}</div>
 <div class="revProgress"><b>${E(ui('第 {0} / {1} 段',current,lines.length))}</b><progress value="${current}" max="${lines.length}"></progress><button id="pickRow">${E(ui('跳段'))}</button><button id="revCompare">${E(ui('对比修改'))}</button></div>
 <div id="revOutline" hidden></div>
 <div class="twoProof">
 <section><div class="revLabel"><b>${E(ui('原文'))}</b><em></em><button id="revSelect">${E(ui('引用选中词句'))}</button></div>
 <div id="revSource" tabindex="0">${E(row.text)}</div></section>
 <section><div class="revLabel"><b>${E(ui('修改稿'))}</b><em></em><button id="revRevert">${E(ui('恢复原文'))}</button><button id="revRemove">${E(ui('整段删除'))}</button></div>
 <textarea id="revText" rows="5" aria-label="${E(ui('本段修改稿'))}" placeholder="${E(ui('在这里写下修改稿'))}">${E(d.after??row.text)}</textarea></section></div>
 <div class="revInfo"><span id="revSelection"></span><button id="revClear">${E(ui('取消引用'))}</button><em></em><button id="revAsk">${E(ui('AI 精修本段'))}</button></div>
 ${tagTray()}
 <textarea id="revOpinion" rows="2" aria-label="${E(ui('本段批注'))}" placeholder="${E(ui('写下本段批注，或直接选择上面的标签'))}">${E(d.note)}</textarea>
 <div id="revExisting"></div>
 ${old||later?'<details id="nearby"><summary>'+E(ui('查看前后文'))+'</summary><p>'+E(old?.text||ui('章首'))+'</p><b>'+E(ui('本段'))+'</b><p>'+E(later?.text||ui('章末'))+'</p></details>':''}
 ${pass.orphan?'<details class="box"><summary>'+E(ui('另有旧稿，展开核对后再修改'))+'</summary><p>'+E(pass.orphan.after)+'</p><p>'+E(pass.orphan.note)+'</p></details>':''}
 <div class="revFoot">${nav('上一段','back',!index)}${nav('下一段','forward',current===lines.length)}${nav('保存','save',false,'minor')}${nav(current<lines.length?'保存并下一段':C.n<S.chapters.length?'保存并下一章':'保存并完成','go',false,'primary')}</div>
 </div>`,true)
 const pane=$('revPane')
 if(d.voice)$('revOpinion').dataset.voice='1'
 const selected=()=>({quote:pass.quote,from:row.start+pass.where})
 voiceTarget($('revOpinion'),pane,selected().from,pass.quote,index,selected,pass.source)
 function displayQuote(){
  const section=pass.quote!==row.text
  $('revSelection').textContent=section?ui('引用「{0}」',pass.quote.slice(0,85)):ui('批注本段')
  $('revClear').hidden=!section
 }
 displayQuote()
 const shadow=C.notes.filter(it=>{
  const pos=notePosition(pass.source,it)
  return pos>=0&&pos<row.end&&pos+it.quote.length>row.start
 })
 $('revExisting').innerHTML=shadow.map(it=>'<p>'+E(it.note)+'</p>').join('')
 function changeQuote(quote,where){
  if($('revOpinion').dataset.voice==='1'&&(quote!==pass.quote||where!==pass.where))return msg('请先保存当前语音批注，再更换引用')
  pass.quote=quote;pass.where=where;displayQuote();rememberPass()
 }
 $('revSelect').onpointerdown=e=>e.preventDefault()
 $('revSelect').onclick=()=>{
  if(window.voiceDesk?.busy())return
  const sel=getSelection(),p=$('revSource')
  if(!sel.rangeCount||!sel.toString().trim()||!p.contains(sel.anchorNode)||!p.contains(sel.focusNode))return msg('先在原文里选一段要批注的文字')
  const range=sel.getRangeAt(0),pos=range.cloneRange()
  pos.selectNodeContents(p);pos.setEnd(range.startContainer,range.startOffset)
  changeQuote(sel.toString(),pos.toString().length)
 }
 $('revClear').onclick=()=>{if(!window.voiceDesk?.busy())changeQuote(row.text,0)}
 bindTags(pane)
 for(let b of pane.querySelectorAll('.tagTray button')){
  if(d.tags?.includes(b.dataset.tag))b.setAttribute('aria-pressed','true')
  b.addEventListener('click',rememberPass)
 }
 $('revText').oninput=rememberPass
 $('revOpinion').addEventListener('input',rememberPass)
 $('revRevert').onclick=()=>{$('revText').value=row.text;rememberPass()}
 $('revRemove').onclick=()=>{$('revText').value='';rememberPass();$('revRevert').focus()}
 $('pickRow').onclick=()=>{
  const box=$('revOutline');box.hidden=!box.hidden
  if(box.hidden)return
  box.innerHTML='<input type="number" id="revGoto" min="1" max="'+lines.length+'" value="'+current+'" aria-label="'+E(ui('目标段号'))+'">'+nav('跳转','jump',false)+
   lines.slice(Math.max(0,index-20),index+21).map((r,j)=>{
    let i=Math.max(0,index-20)+j
    return nav((pass.seen.has(i)?'✓ ':'')+(i+1)+'　'+E(r.text.slice(0,45)),String(i),index===i)
   }).join('')
 }
 pane.onclick=e=>{let b=e.target.closest('[data-move]');if(b)turnPass(b.dataset.move)}
 $('revCompare').onclick=()=>turnPass('compare')
 $('revAsk').onclick=()=>turnPass('ask')
 $('chapterPicker').onchange=()=>turnPass('chapter',+$('chapterPicker').value)
 pane.onkeydown=e=>{if(e.key==='Enter'&&(e.ctrlKey||e.metaKey)){e.preventDefault();turnPass('go')}}
 if(draft)msg('已恢复上次未保存的段落修改')
}

async function turnPass(move,to){
 if(turning||!pass||!$('revPane'))return
 if(window.voiceDesk?.busy()){$('chapterPicker').value=pass.n;return}
 turning=true
 const pane=$('revPane'),d=passChanged(),p=pass
 const old=p.row,i=p.index
 const original=p.source
 let dest=move==='jump'?Number(value('revGoto'))-1:move==='back'?i-1:move==='forward'?i+1:/^\d+$/.test(move)?Number(move):i
 const text=d?.after??old.text
 const remove=!text.trim()&&!!old.text
 const action=move==='go'||move==='save'
 try{
  if(!Number.isInteger(dest)||dest<0||dest>=p.lines.length)return msg('段号超出本章范围')
  if(d&&!action&&move!=='ask'&&move!=='saveThen'){
   let decision=$('pendingPass')
   if(!decision){
    decision=document.createElement('div');decision.id='pendingPass';decision.className='box'
    pane.querySelector('.revFoot').before(decision)
   }
   decision.innerHTML=E(ui('这段还没保存。'))+'<button id="savePassThen" class="primary">'+E(ui('保存后继续'))+'</button><button id="keepEditing">'+E(ui('继续编辑'))+'</button>'
   $('savePassThen').onclick=()=>turnPass('saveThen',{move,to,dest})
   $('keepEditing').onclick=()=>{decision.remove();$('chapterPicker').value=p.n}
   decision.scrollIntoView({block:'nearest'});return
  }
  if(p.b!==bookId||C?.n!==p.n||p.source!==body.value||p.rev!==C.rev)throw Error(ui('章节有变化，段落草稿已保留，请重新打开核对'))
  if(move==='ask'&&remove)return msg('已选择整段删除，请先恢复原文')
  if(move==='saveThen'){move=to.move;dest=to.dest;to=to.to}
  pane.inert=true
  let next=original
  if(d){
   const note=tagNote(pane,d.note)
   let notes=note?[...C.notes,noteAt(original,p.quote,note,old.start+p.where,d.voice)]:undefined
   const left=remove&&i===p.lines.length-1?p.lines[i-1]?.end??0:old.start
   const right=remove?p.lines[i+1]?.start??original.length:old.end
   next=original.slice(0,left)+(remove?'':text)+original.slice(right)
   if(next!==original)notes=rebaseNotes(notes||C.notes,original,next,[left,right])
   await window.applyComparison(original,next,notes)
  }
  if($('revPane')!==pane)return
  if(!remove)p.seen.add(i)
  else p.seen=new Set([...p.seen].filter(k=>k!==i).map(k=>k>i?k-1:k))
  const parts=spans(next)
  let following=p.lines[i+1]?atOffset(parts,p.lines[i+1].start+next.length-original.length):parts.length
  if(move==='go'||move==='forward')dest=following
  else if(dest>i)dest+=following-i-1
  const end=dest>=parts.length
  p.index=Math.min(parts.length-1,Math.max(0,dest));p.rev=C.rev;keepPass(null)
  body.setSelectionRange(parts[p.index].start,parts[p.index].start)
  if(move==='compare')return await acts.compare()
  if(move==='ask'){
   if(!text.trim()||text.length>4200){preparePass(i,false);renderPass();return msg('请在正文里选择 1 至 4200 字再精修')}
   if(!restoreSelection(text,old.start))return msg('原文已变化，请重新选择')
   const prompt=d?tagNote(pane,d.note):''
   preparePass(p.index,false);roomDesk.lines(pass,true)
   return await taskForm('line',prompt)
  }
  if(move==='go'&&end&&C.n===S.chapters.length){preparePass(p.index,false);roomDesk.lines(pass,true);msg('已经改到本书最后一段，可点「对比修改」查看改动');return}
  if(move==='chapter'||move==='prevChapter'||move==='nextChapter'||(move==='go'&&end)){
   const n=move==='chapter'?to:move==='prevChapter'?C.n-1:C.n+1
   await openBook(bookId,n,false)
   if($('revPane')!==pane)return
   preparePass(undefined,true)
  }else preparePass(p.index,false)
  if(move==='save')roomDesk.lines(pass,true)
  else renderPass()
 }catch(e){if($('revPane')===pane)msg(e.message)}
 finally{turning=false;pane.inert=false}
}
acts.paragraphs=async()=>{
 if(!C)return msg('先打开一章正文')
 await flush()
 preparePass()
 roomDesk.lines(pass)
 if(pass.draft||pass.orphan)renderPass()
}
