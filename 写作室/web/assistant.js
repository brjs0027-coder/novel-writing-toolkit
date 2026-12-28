'use strict'
;(()=>{
 addWords(`
按这个思路改一版|Revise using this idea|この方針で修正
按本轮讨论修改本章。只把以下问答当作改稿参考，保留无关段落和原有设定。|Revise this chapter in line with this exchange. Use the text below only as editorial guidance. Preserve unrelated passages and established facts.|このやり取りを参考に、今回の方針でこの話を直してください。関係のない段落と既存の設定は維持してください。
我的问题|My question|私の質問
这次的建议|Suggestion|今回の提案
`)
 const tr=panelUi
 const sessions=new Map()
 const pairs=[['检查对白','这一句像这个人说的话吗？哪里不自然？'],['改得短些','删去多余的解释，保留原意，给我一个更短的版本。'],['给个改法','按人物处境改写这句，给我可以直接替换的版本。']]
 const analyze=[['为什么这么改','结合选中的修改和批注，判断我为什么这么改，引用段号解释。'],['找出例外','这些改动里，哪些只适合当前人物或场景，不能写成全书通用规则？'],['怎么改 Skill','请指出我的改法和所选 Skill 的差别。写一条可以补进 Skill 的规则，并说明什么时候不适用。']]
 const chapter=[['找逻辑问题','这一章的时间、动机或因果有哪里接不上？请引用原句。'],['人物动机','这一章里，哪个人的行为最缺铺垫？请结合原句解释。'],['试改一句','找出一句最值得改的对白，解释原因，给我一版替换稿。'],['下一章怎么写','根据这一章的结尾，给我两个不同的下一章开场。']]
 function choose(text,src){
  const start=body.selectionStart,quote=text.slice(start,body.selectionEnd)
  if(src==='patterns')return {scope:src,quote:'',from:0}
  if(quote.trim()&&src!=='chapter'){
   if(/[\r\n]/.test(quote)||[...quote].length>4200)throw Error(ui('请只选一段原文再聊'))
   return {scope:'passage',quote,from:start}
  }
  if(src==='selected')throw Error(ui('原句已变，请重新选中后再改'))
  return {scope:'chapter',quote:'',from:0}
 }
 const taskChat=acts.chat
 acts.taskChat=async()=>{
  if(voiceDesk.busy())return
  const draft=$('vQuestion')?.value
  return draft?.trim()?taskForm('ask',draft):taskChat()
 }
 acts.chat=()=>acts.studio('compose')
 acts.quote=()=>acts.studio('selected')
 acts.studio=async src=>{
  if(!C&&(!H.smartRequests||src!=='compose'))return taskChat()
  if(dirty||saving)await flush()
  if(active())return acts.task(active().id)
  const before=body.value,target=choose(before,src),{scope,quote,from}=target
  const current=C,baseRev=rev
  const samples=scope==='patterns'?(await api('habits')).sources:null
  if(samples&&(baseRev!==rev||current!==C))return msg('写作习惯已更新，请重新打开')
  if(samples&&!samples.length)return msg('还没有改稿记录')
  if(src==='compose'&&Array.from($('ask').value).length>1000)return taskChat()
  await flush()
  if(current!==C||body.value!==before)return msg('原句已变，请重新选中后再改')
  if(!H.smartRequests&&scope==='chapter'&&[...before].length>30000)return msg('本章超过 3 万字，请选一段再聊')
  $('sel').hidden=true
  const index=scope==='passage'?atOffset(spans(before),from):-1
  const label=!C?ui('想让 AI 做什么？'):scope==='passage'?ui('第 {0} 章 · 第 {1} 段',C.n,index+1):scope==='patterns'?ui('分析我的改稿'):ui('第{0}章',C.n)+' · '+C.title
  modal(scope==='patterns'?'分析我的改稿':'对话助手',
   '<div id="talkRoom"><header class="talkScope"><div><small>'+E(B.title)+'　/　'+E(label)+'</small>'+
   (quote?'<p>'+E(quote)+'</p>':'')+'</div><span>'+tr(habitDesk.title(S.habits))+'</span></header>'+
   '<section id="talkMain"><div id="talkMemo" hidden><label>'+tr('批注内容')+'<textarea id="talkText" maxlength="2400" rows="2"></textarea></label>'+
   '<button class="primary" id="talkSave">'+tr(quote?'保存批注':'保存批注到本章')+'</button></div></section>'+
   (scope==='chapter'?'<div class="talkMore">'+btn('taskChat','转为后台任务','link','','checklist')+'</div>':'')+'</div>',true)
  const root=$('talkRoom'),field=$('talkText'),memo=$('talkMemo')
  field.oninput=()=>{memo.hidden=!field.value}
  $('talkSave').onclick=async()=>{
   if(voiceDesk.busy()||root.inert)return
   if(!field.value.trim())return
   if(current!==C||body.value!==before||!before.startsWith(quote,from))return msg('原句已变，请重新选中后再改')
   if(!C)return
   if(C.notes.length>=300)return msg('本章已有 300 条批注')
   root.inert=true
   try{
    const after=C.notes.concat(noteAt(before,quote,field.value.trim(),from))
    await applyComparison(before,before,after)
    closePane();showSide('notes')
   }catch(e){msg(e.message)}finally{root.inert=false}
  }
  window.voiceDesk.attach({root,field,chapter:C?.n||0,book:bookId,rev:C?.rev||0,source:before,from,quote,scope,index,samples,standalone:true,autoSend:!!(H.smartRequests&&src==='compose'&&$('ask').value.trim()),
   initial:scope==='patterns'?ui('请分析我为什么这么改，结合批注和选用的 Skill，提出一条能复用的规则，说明适合什么情况，什么时候例外。'):src==='selected'?'':$('ask').value,
   getSelection:()=>target,onTranscript(){field.dataset.voice='1'}})
 }
 function enhance(controller){
  const {x,scope,box,panel,q,log,field,alive,valid,status,busy}=controller
  const revision=x.root.id==='revPane'
  const pinpoint=scope==='passage'
  const analysis=scope==='patterns'
  const examples=(x.samples||[]).map(e=>({...e,chosen:true}))
  const selection=()=>examples.filter(e=>e.chosen).map(e=>[e.n,e.para])
  const me=H.host.label||H.host.host
  let id='',version=C?.rev||0,draftUndo=null
  const rememberKey=()=>{
   const t=x.getSelection()
   return JSON.stringify([x.book,x.chapter,version,scope,t.from,t.quote,uiLanguage,H.host.host,H.host.model,activeSkills(),analysis?[selection(),rev]:null])
  }
  const head=panel.firstElementChild
  head.classList.add('talkHead')
  head.querySelector('b').innerHTML=icon('chat')+tr('向 {0} 提问',ui(me))
  const clear=document.createElement('button')
  clear.id='talkClear';clear.type='button';clear.innerHTML=tr('清空对话');head.append(clear)
  const tip=head.nextElementSibling
  tip.textContent=ui(analysis?'发送选中依据、提问、作品设置与 Skill，可能使用云端额度。':pinpoint?'以选段为准，连同前后文、当前意见和所选 Skill 发送。可能使用云端额度。':'本次会带上本章、设定和已选 Skill，可能使用云端额度。')
  const smart=H.smartRequests&&x.standalone&&!analysis
  if(smart&&!pinpoint)tip.textContent=ui('按这次要求选择 Skill，处理相关章节。原稿保留，可能使用云端额度。')
  if(x.standalone){
   const source=document.createElement('details')
   source.className='talkRef'
   tip.after(source)
   source.innerHTML='<summary><span>'+tr('查看本次参考')+'</span></summary><div></div>'
   const inner=source.querySelector('div')
   const updateCount=()=>{source.querySelector('summary span').textContent=ui('选依据 {0}/{1}',selection().length,examples.length)}
   if(analysis){
    source.classList.add('selectExamples')
    updateCount()
    inner.onchange=e=>{
     const el=e.target.closest('[data-sample]')
     if(!el)return
     const item=examples[Number(el.dataset.sample)]
     if(busy()){el.checked=item.chosen;return}
     if(!el.checked&&selection().length<=1){
      el.checked=true;status('请至少选择一处改稿依据');return
     }
     item.chosen=el.checked;updateCount()
     // Scope changes cannot reuse a turn that mentioned a now-excluded example.
     const draft=q.value
     reset();open();q.value=draft
     status('')
    }
   }
   source.ontoggle=async()=>{
    if(!source.open||!alive())return
    const request=rev,keys=activeSkills(),all=[]
    inner.textContent='…'
    try{
     const [info,skills]=await Promise.all([api('habits'),keys.length?api('skillCatalog'):Promise.resolve([])])
     if(!alive()||rev!==request)return
     if(analysis)all.push('<div class="sampleIntro">'+tr('只发送勾选的片段。更改选择后单独对话。')+'</div>'+examples.map((e,i)=>
       '<label class="sampleRow"><input type="checkbox" data-sample="'+i+'" '+(e.chosen?'checked':'')+'>'+habitDesk.source(e)+'</label>').join(''))
     if(keys.length)all.push('<b>'+tr('技能搭配')+'</b><p>'+keys.map(k=>{const item=skills.find(x=>x.key===k);return E(item?.title||item?.name||k)}).join('　·　')+'</p>')
     if(info.used)all.push('<b>'+tr('本书习惯')+'</b><ul>'+info.items.filter(x=>x.active).map(x=>'<li>'+E(x.custom?x.text:ui(x.text))+'</li>').join('')+'</ul>')
     inner.innerHTML=all.join('')||tr('这次没有启用额外的 Skill 或习惯。')
    }catch(e){inner.textContent=e.message}
   }
   source.querySelector('summary').prepend(tip)
  }
  const quick=document.createElement('div')
  quick.className='talkQuick'
  const requests=!C?[['规划大纲','根据我的灵感，拟一份大纲。'],['写第一章','根据我的灵感写第一章。']]:[chapter[0],['按批注改稿','按我的批注改这一章，给我看对比。'],['续写下一章','接着写下一章，先给我看草稿。'],['翻译本章','把这一章翻译成']]
  for(const [name,key] of (pinpoint?pairs:analysis?analyze:smart?requests:chapter)){
   const button=document.createElement('button')
   button.type='button';button.textContent=ui(name)
   button.onclick=()=>{if(busy())return;q.value=ui(key)+(name==='翻译本章'&&uiLanguage==='en'?' ':'');q.dispatchEvent(new Event('input'));q.focus()}
   quick.append(button)
  }
  const empty=document.createElement('div')
  empty.className='talkEmpty'
  empty.innerHTML='<img alt="" src="/ayan-192.png"><div><b>'+tr(analysis?'分析我的改稿':pinpoint?'想把这句改成什么感觉？':smart?'想让 AI 做什么？':'想先看看这一章的哪里？')+'</b><p>'+tr(analysis?'从修改和批注里找共性，建议由你决定是否记住。':pinpoint?'聊完可以先对照改动，再保存或记为批注。':smart?'直接说想法，AI 会选合适的 Skill。选中一句，就只改那一句。':'直接问，或点下面的选项。只想改一句，在正文选中它再问。')+'</p></div>'
  log.before(empty)
  q.before(quick)
  if(!pinpoint)q.placeholder=ui(analysis?'补充你的想法，或问问原因…':smart?'想让 AI 做什么？比如，按批注改这一章…':'想聊聊这一章的哪件事？')
  if(pinpoint)q.placeholder=ui('问问这句话，或直接说你想怎么改…')
  if(x.standalone){
   box.classList.add('talkFull')
   const tray=box.querySelector('.vLine')
   tray.querySelector('.vAnchor').remove()
   $('vNote').parentElement.classList.add('talkAudio')
   for(const key of ['vNote','vTalk','vFile'])$(key).classList.add('talkUnused')
   const line=$('vSend').parentElement
   line.insertBefore($('vSource'),$('vAskMic'))
   line.insertBefore($('vDone'),$('vSend'))
   line.insertBefore($('vAbort'),$('vSend'))
   line.insertBefore($('vUndo'),$('vSend'))
   panel.insertBefore($('vStatus'),q)
  }
  const update=()=>{clear.hidden=!log.children.length;empty.hidden=!!log.children.length||!x.standalone;quick.hidden=!quick.children.length}
  function persist(items){
   if(!id)return
   sessions.set(id,{items:items.slice(-8),draft:q.value})
   while(sessions.size>12)sessions.delete(sessions.keys().next().value)
  }
  function open(){
   const key=rememberKey()
   if(key===id)return
   id=key
   const previous=sessions.get(key)
   if(previous?.items?.length)controller.restore(previous.items)
   q.value=(analysis?previous?.draft||x.initial:x.initial||previous?.draft)||''
   update()
   if(previous?.items?.length)requestAnimationFrame(()=>log.scrollTop=log.scrollHeight)
  }
  function saved(pair,result,target){
   if(!id)id=rememberKey()
   persist([...(sessions.get(id)?.items||[]),{pair,result,target}])
   if(x.initial&&x.initial===$('ask').value){$('ask').value='';$('ask').oninput()}
   x.initial=''
   update()
  }
  function fresh(target){
   if(busy()||box.inert){status('请先完成或取消当前语音操作');return false}
   if(!valid(target)||C.rev!==version){status('原句已变，请重新选中后再改');return false}
   return true
  }
  function decorate(section,pair,result,target){
   section.className='talkExchange'
   const toolbar=section.querySelector('.vLine')
   const chip=section.querySelector('small')
   chip.className='talkQuestion'
   if(result.autoSkills?.length){
    const line=document.createElement('small')
    line.className='intentSkills';line.textContent=ui('本次 Skill')+' · '+result.autoSkills.map(name=>ui(name)).join(' · ')
    toolbar.before(line)
   }
   if(analysis||result.action==='patterns'||result.action==='clarify')toolbar.firstElementChild.hidden=true
   if(scope==='chapter'&&x.standalone&&x.source.trim()&&pair.answer&&!result.blocked&&!['patterns','clarify'].includes(result.action)){
    const revise=document.createElement('button')
    revise.type='button';revise.className='talkRevise primary'
    revise.textContent=ui('按这个思路改一版')
    toolbar.prepend(revise)
    revise.onclick=async()=>{
     if(!fresh(target)||id!==rememberKey())return
     const discussion=[ui('按本轮讨论修改本章。只把以下问答当作改稿参考，保留无关段落和原有设定。'),
      ui('我的问题')+'\n'+pair.question,ui('这次的建议')+'\n'+pair.answer].join('\n\n')
     revise.disabled=true
     try{await window.makeRevision(window.relayBox?.current()||null,true,discussion)}
     catch(e){msg(e.message)}
     finally{if(revise.isConnected)revise.disabled=false}
    }
   }
   const answer=section.querySelector('p')
   answer.insertAdjacentHTML('beforebegin','<div class="talkBy">'+icon('chat')+E(ui(me))+'</div>')
   const change=result.change
   if(result.blocked)toolbar.insertAdjacentHTML('beforebegin','<small>'+tr('建议里含本书禁用词，未提供替换')+'</small>')
   if(change){
    const view=document.createElement('div')
    view.className='talkDiff'
    view.innerHTML='<div><small>'+tr('改写前')+'</small><p>'+E(change.original)+'</p></div><div><small>'+tr('改写后')+'</small><p>'+E(change.replacement)+'</p></div>'
    toolbar.before(view)
    const adopt=document.createElement('button')
    adopt.type='button';adopt.className='useRewrite'
    adopt.textContent=ui(revision?'放入修改稿':'用这个版本')
    toolbar.append(adopt)
    adopt.onclick=async()=>{
     if(!fresh(target))return
     const {original,replacement,start}=change
     if(!Number.isInteger(start)||start<0||!original||!replacement||!x.source.startsWith(original,start))return status('原句已变，请重新选中后再改')
     if(revision){
      const draft=$('revText')
      if(draftUndo?.button===adopt&&draft.value===draftUndo.after){
       draft.value=draftUndo.before
       draft.dispatchEvent(new Event('input'));draftUndo=null
       adopt.textContent=ui('放入修改稿');status('');return
      }
      if(draft.value!==pass.row.text)return status('修改稿里有你的改动，请先保存或恢复')
      const pos=start-pass.row.start
      if(pos<0||!draft.value.startsWith(original,pos))return status('原句已变，请重新选中后再改')
      const after=draft.value.slice(0,pos)+replacement+draft.value.slice(pos+original.length)
      draftUndo={before:draft.value,after,button:adopt}
      draft.value=after;draft.dispatchEvent(new Event('input'))
      adopt.textContent=ui('撤回这次改写');status('已放入修改稿，保存后生效')
      draft.scrollIntoView({block:'nearest'})
      return
     }
     if(!adopt.dataset.ready){
      adopt.dataset.ready='yes';adopt.textContent=ui('保存到正文')
      const input=document.createElement('textarea')
      input.className='talkAmend';input.rows=3;input.value=replacement
      input.setAttribute('aria-label',ui('改写后'))
      const prior=view.lastElementChild.querySelector('p')
      prior.replaceWith(input)
      const cancel=document.createElement('button')
      cancel.type='button';cancel.textContent=ui('取消')
      cancel.className='talkCancel'
      cancel.onclick=()=>{if(!fresh(target))return;input.replaceWith(prior);cancel.remove();delete adopt.dataset.ready;adopt.textContent=ui('用这个版本')}
      adopt.after(cancel)
      view.scrollIntoView({block:'nearest'});return
     }
     const value=view.querySelector('textarea').value
     if(!value.trim()||/[\n\r]/.test(value)||Array.from(value).length>4200)return status('请在正文里选择 1 至 4200 字再精修')
     if(B.cfg.ban.split('\n').some(t=>t.trim()&&value.includes(t.trim())))return status('建议里含本书禁用词，未提供替换')
     box.inert=true
     try{
      const next=x.source.slice(0,start)+value+x.source.slice(start+original.length)
      let notes=C.notes
      if(field.value.trim()){
       if(notes.length>=300)return msg('本章已有 300 条批注')
       const note=x.root.id==='noteEdit'?tagNote(x.root,field.value):field.value.trim()
       notes=notes.concat(noteAt(x.source,target.quote,note,target.from,!!field.dataset.voice))
      }
      notes=rebaseNotes(notes,x.source,next,[start,start+original.length])
      await applyComparison(x.source,next,notes)
      if(alive()){closePane();mapTab('paper');findText(value,start);msg('已保存，原稿可在版本记录找回')}
     }catch(e){msg(e.message)}finally{box.inert=false}
    }
   }
   if(result.habit&&S.habits?.on!==false){
    const card=document.createElement('details')
    card.className='talkRemember';card.open=analysis
    card.innerHTML='<summary>'+tr('从这次对话里记住')+'</summary>'+(result.why?'<div>'+E(result.why)+'</div>':'')+
     '<div class="hbEdit"><textarea maxlength="160" rows="2" aria-label="'+tr('本书习惯')+'"></textarea><button type="button" class="pinRule">'+tr('记住这条')+'</button></div>'
    const input=card.querySelector('textarea'),pin=card.querySelector('button')
    input.value=result.habit
    pin.onclick=async()=>{
     if(!fresh(target))return
     if(!input.value.trim())return status('请填写一条写作习惯')
     pin.disabled=true
     try{
      await habitDesk.update('pin',{text:input.value.trim(),...(result.suggestion?{code:result.suggestion}:{})})
      input.readOnly=true;pin.textContent=ui('已记入本书习惯')
      const ref=x.root.querySelector('.talkRef')
      if(ref)ref.open=false
      const detail=x.root.querySelector('.talkScope span')
      if(detail)detail.textContent=ui(habitDesk.title(S.habits))
      status('已记入本书习惯')
     }catch(e){pin.disabled=false;status(e.message)}
    }
    section.append(card)
   }
  }
  function reset(){id='';controller.clear();q.value='';update()}
  clear.onclick=()=>{if(!busy()){sessions.delete(id);x.initial='';reset();open()}}
  q.addEventListener('input',()=>{if(id)persist(sessions.get(id)?.items||[])})
  if(x.standalone)queueMicrotask(()=>{if(!alive())return;controller.open();open();if(x.autoSend){x.autoSend=false;controller.send()}else if(!mobile())q.focus()})
  update()
  return {saved,decorate,reset,open,selection,dispose(){if(id&&q.value)persist(sessions.get(id)?.items||[])}}
 }
 async function deliver(r,initial,book){
  if(bookId!==book)return
  if(r.job){
   side='jobs';if(mobile())mapTab('pal')
   if(r.action==='edit')window.followRevision=r.job
   await refresh()
   if(bookId===book&&dlg.open)await acts.task(r.job)
  }else await window.craftStudio.prepare(r)
  if(bookId===book&&initial&&initial===$('ask').value){$('ask').value='';$('ask').oninput()}
 }
 window.studioAssistant={enhance,deliver}
})()
