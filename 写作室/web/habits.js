'use strict'
;(()=>{
 const tr=panelUi
 const text=item=>item.terms&&(!item.custom||item.text==='「'+item.terms[0]+'」 → 「'+item.terms[1]+'」')?
   ui('同样的语境下，优先用「{1}」代替「{0}」，人物有自己的说法时除外。',...item.terms):item.custom?item.text:ui(item.text)
 const title=x=>x?.on===false?'本书习惯 · 已暂停':x?.used?ui('本书习惯 · {0} 条',x.used):x?.pending?ui('本书习惯 · 观察 {0}',x.pending):'本书习惯 · 学习中'
 const pick=(key,name,cl='',code='',ico='')=>'<button type="button" class="'+cl+'" data-hab="'+key+'" data-key="'+E(code)+'">'+(ico?icon(ico):'')+tr(name)+'</button>'
 const editField=(v='',code='')=>'<div class="hbEdit"><textarea rows="2" aria-label="'+tr('本书的写作习惯')+'" maxlength="160" placeholder="'+tr('写下你的偏好，例如“争吵时少解释，让对话短一点”')+'">'+E(v)+'</textarea>'+pick('write',v?'保存这条':'记住这条','primary',code,'checklist')+'</div>'
 const source=x=>'<div class="hbSource"><small>'+tr(x.para?'第 {0} 章 · 第 {1} 段':'第 {0} 章 · 全章',x.n,x.para)+'</small>'+
   (x.pair?'<div class="hbMatch"><div><i>'+tr('改写前')+'</i>'+E(x.pair[0])+'</div><div><i>'+tr('改写后')+'</i>'+E(x.pair[1])+'</div></div>':'')+
   (x.quote?'<div>'+E(x.quote)+'</div>':'')+(x.note?'<p>'+E(x.note)+'</p>':'')+'</div>'
 let writing=false
 async function update(op,extra={}){
  if(writing||changing)throw Error(ui('写作习惯已更新，请重新打开'))
  const b=bookId,n=C?.id
  writing=true
  try{
   await flush()
   if(b!==bookId||C?.id!==n)throw Error(ui('写作习惯已更新，请重新打开'))
   const was=rev
   const r=await api('habitChange',{action:op,...extra})
   if(b!==bookId||rev!==was)throw Error(ui('写作习惯已更新，请重新打开'))
   rev=B.rev=r.rev
   const {on,used,pending}=r.profile
   S.habits={on,used,pending};renderBook();cache()
   return r.profile
  }finally{writing=false}
 }
 function card(r){
  const manual=r.mode==='pin',off=r.mode==='mute'
  return '<article class="hbCard" data-code="'+E(r.code)+'"><div class="hbTop"><strong class="hbState '+(r.active?'hbYes':'')+'">'+
    tr(off?'已忽略':manual?'已固定':r.active?'自动生效':'先不应用')+'</strong><small>'+(r.mode==='learned'?tr('从本书的改稿中学到'):r.proposed?tr('AI 建议 · 请核对'):r.terms&&!r.active?tr('重复换词 · 请核对'):r.count?tr('来自 {0} 处修改',r.count):tr('你写下的规则'))+'</small></div>'+
    '<p class="hbRule">'+E(text(r))+'</p><section hidden>'+editField(text(r),r.code)+'</section>'+
    (r.examples.length?'<details><summary>'+tr(r.proposed?'为什么这样判断':'看修改依据')+'</summary>'+r.examples.map(source).join('')+'</details>':'')+
    '<div class="hbTools">'+(!manual?pick('pin','现在就用','minor',r.code):'')+pick('edit','修改规则','link',r.code)+
    (off?'':pick('mute','先忽略','link',r.code))+(r.mode!=='auto'?pick('auto',r.code.startsWith('own-')?'移除规则':'恢复自动判断','link',r.code):'')+'</div></article>'
 }
 function skillText(rules){
  return '## '+ui('本书积累的修改偏好')+'\n\n'+ui('只在适用时参考以下偏好。保留原意、人物口吻和作者刻意的写法。')+'\n'+rules.map(r=>'- '+text(r)).join('\n')
 }
 async function makeSkill(data,key){
  const request={id:bookId,version:rev}
  const rules=data.items.filter(r=>r.active)
  if(!H.local||!rules.length)return
  await acts.skills()
  if(!dlg.open||!$('skNew')||bookId!==request.id||rev!==request.version)throw Error(ui('写作习惯已更新，请重新打开'))
  const s=$('skillPicker').state
  if(key){
   const item=s.byKey.get(key)
   if(!item?.enabled||item.language!==ui.lang)throw Error(ui('技能列表已更改，请刷新后重试'))
   await acts.skEdit(item.id,$('skNew'))
  }else{
   acts.skNew('',$('skNew'))
   $('skTitle').value=ui('我的改稿习惯')
   $('skDescription').value=ui('按作者积累的批注意见修改小说。')
  }
  const content=$('skText')
  if(!content||!dlg.open||rev!==request.version||bookId!==request.id)return
  // Update just the explicitly generated section. No automatic writes to the library.
  const opening='<!-- writing-room:habits -->',closing='<!-- /writing-room:habits -->'
  const patch=opening+'\n'+skillText(rules)+'\n'+closing
  const start=content.value.indexOf(opening),end=content.value.indexOf(closing,start)
  content.value=start>=0&&end>start?content.value.slice(0,start)+patch+content.value.slice(end+closing.length):
    (content.value?content.value.trimEnd()+'\n\n':'')+patch
  content.dispatchEvent(new Event('input',{bubbles:true}));content.focus()
  content.setSelectionRange(content.value.indexOf(opening),content.value.indexOf(opening)+patch.length)
  content.scrollTop=content.scrollHeight
 }
 function draw(data,tab,notice=''){
  const tabs=[data.on?'下次会用':'已保存的规则','再观察','已忽略','学习记录']
  const lists=[data.items.filter(r=>r.active),data.items.filter(r=>['auto','archived'].includes(r.mode)&&!r.active),
    data.items.filter(r=>r.mode==='mute'),data.sources]
  if(tab==null)tab=lists.findIndex(rows=>rows.length>0)
  if(tab<0)tab=0
  const contents=lists[tab].map(tab===3?source:card).join('')
  const on=data.on
  modal('本书习惯','<section id="habitView"><div class="hbHead"><div><small>'+tr('我的写作 Skill')+'</small><h3>'+E(B.title)+'</h3><p>'+
   tr(on?'把改稿和批注交给 AI 时，可勾选自动完善本书的写作 Skill。':'学习与使用都已暂停，旧规则仍然保留。')+'</p></div>'+
   pick('toggle',on?'暂停学习':'继续学习',on?'minor':'primary')+'</div>'+
   '<div class="hbWrap"><div class="hbMain"><div class="hbTabs">'+tabs.map((k,i)=>'<button data-hab="tab" data-key="'+i+'" aria-pressed="'+(i===tab)+'">'+tr(k)+' <span>'+lists[i].length+'</span></button>').join('')+
   '</div><div id="habitRows">'+(contents||'<div class="hbEmpty"><img src="/ayan-192.png" alt=""><b>'+tr(data.sources.length||data.items.length?'这一栏暂时没有内容':'第一次改稿，从这里开始')+'</b>'+
    (data.sources.length||data.items.length?'':'<p>'+tr('试着把一句客套的对白改短，或给一句话加上“对白不像活人”的批注。')+'</p>')+'</div>')+'</div></div>'+
   '<aside class="hbSide"><div><b>'+tr('一句话记住偏好')+'</b>'+editField()+'</div>'+
   '<div><b>'+tr('优化我的 Skill')+'</b><p>'+tr('随本书使用，不占 Skill 名额')+'</p>'+
   (on&&data.sources.length&&C?pick('analyze','让 AI 分析','minor wide','','chat')+'<small>'+tr('把近 16 处改动和批注交给当前 AI，找出习惯的原因和例外。')+'</small>':'')+
   (lists[0].length&&H.local?pick('save','另存为 Skill','minor wide','','layers')+pick('merge','补充到已有 Skill','minor wide','','plus')+'<div id="hbTarget"></div>':'')+
   (lists[0].length?'<button type="button" id="downloadBookSkill" class="minor wide">'+tr('下载 SKILL.md')+'</button>':'')+
   (lists[0].length?pick('export','导出当前规则','link wide'):'')+'</div>'+
   '<div><small>'+tr('只自动附上生效的规则。原文样例仅在创作偏好中另行开启或主动分析时提供。')+'</small></div></aside></div>'+
   '<div class="hbFoot"><span role="status">'+E(notice)+'</span><em></em>'+(data.undo?pick('undo','撤销上次调整','link'):'')+
   (H.local?pick('clear','清除本书学习记录','link'):'')+'</div></section>',true)
  const root=$('habitView')
  if($('downloadBookSkill'))$('downloadBookSkill').onclick=()=>{
   const content='---\nname: book-style-'+bookId+'-'+ui.lang+'\ndescription: '+ui('按作者积累的批注意见修改小说。')+'\n---\n\n'+skillText(lists[0])+'\n'
   const link=document.createElement('a')
   link.href=URL.createObjectURL(new Blob([content],{type:'text/markdown'}));link.download='SKILL.md';link.click()
   setTimeout(()=>URL.revokeObjectURL(link.href),2000)
  }
  const input=root.querySelector('.hbSide textarea')
  if(!on){input.disabled=true;input.nextElementSibling.disabled=true}
  function redraw(next,which,msg=''){
   if(!root.isConnected||!dlg.open)return
   const draft=input.value
   draw(next,which,msg)
   $('habitView').querySelector('.hbSide textarea').value=draft
  }
  root.onclick=async e=>{
   const el=e.target.closest('[data-hab]')
   if(!el||root.inert)return
   const {hab:action,key}=el.dataset
   if(action==='tab')return redraw(data,+key)
   if(action==='edit'){
    const area=el.closest('article').querySelector('section')
    area.hidden=!area.hidden
    if(!area.hidden)area.querySelector('textarea').focus()
    return
   }
   if(action==='clear'&&!confirm(ui('清除本书全部习惯、修改依据和撤销记录？正文、批注和手动 Skill 不受影响。')))return
   const t=el.previousElementSibling?.value?.trim()
   if(action==='write'&&!t)return msg('请填写一条写作习惯')
   root.inert=true
   try{
    if(action==='export')return download(skillText(lists[0]),B.title+' · '+ui('本书习惯')+'.md','text/markdown')
    if(action==='analyze')return await acts.studio('patterns')
    if(action==='save'||action==='addTo')return await makeSkill(data,key)
    if(action==='merge'){
     const catalog=(await api('skillCatalog')).filter(x=>x.language===ui.lang&&x.enabled!==false&&x.selectable!==false)
     if(!root.isConnected)return
     catalog.sort((a,b)=>Number(activeSkills().includes(b.key))-Number(activeSkills().includes(a.key))||Number(!!b.managed)-Number(!!a.managed))
     $('hbTarget').innerHTML='<b>'+tr('选择要优化的 Skill')+'</b><small>'+tr('选择后先预览。自己的 Skill 可直接编辑，外部 Skill 会另存副本。')+'</small><div>'+catalog.map(x=>pick('addTo',x.title||x.name,'link',x.key)).join('')+'</div>'
     return
    }
    const args=action==='toggle'?{active:!on}:action==='clear'?{confirm:true}:key?{code:key}:{}
    if(action==='write')args.text=t
    if(action==='pin'){
     const row=data.items.find(r=>r.code===key)
     if(row?.terms)args.text=text(row)
    }
    const next=await update(action==='write'?'pin':action,args)
    if(action==='write'&&!key)input.value=''
    redraw(next,action==='mute'?2:action==='write'||action==='pin'?0:null,ui(action==='clear'?'已清除学习记录':'已更新本书习惯'))
   }catch(e){msg(e.message)}finally{root.inert=false}
  }
 }
 acts.habits=()=>openHabits()
 acts.inspectWriting=code=>openHabits(code)
 async function openHabits(code){
  const origin=code?$('record'):null
  await flush()
  const b=bookId,version=rev
  const profile=await api('habits')
  if(b===bookId&&version===rev){
   const {on,used,pending}=profile
   if(code&&(!origin||origin!==$('record')||!dlg.open))return
   const chosen=code&&profile.items.find(item=>item.code===code&&item.proposed&&['auto','learned'].includes(item.mode))
   S.habits={on,used,pending};habitDesk.refresh();draw(profile,chosen?(chosen.active?0:1):null)
   if(chosen){
    const node=[...$('habitRows').querySelectorAll('.hbCard')].find(el=>el.dataset.code===chosen.code)
    if(node){
     node.classList.add('fromReview')
     const why=node.querySelector('details');if(why)why.open=true
     node.querySelector('button')?.focus({preventScroll:true})
     node.scrollIntoView({block:'nearest'})
    }
   }
  }
 }
 window.habitDesk={title,update,source,refresh(){
  const el=$('habitEntry')
  if(el&&S){el.innerHTML=icon('bookmark')+'<span>'+tr(title(S.habits))+'</span>';el.title=ui('随本书使用，不占 Skill 名额')}
 }}
})()
