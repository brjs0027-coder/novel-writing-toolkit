'use strict'
;(()=>{
 addWords(`
把批注攒成 Skill|Turn notes into a skill|メモからスキルを作成
在本章勾选想反复用的改稿意见。重复的意见和标签会自动合并。|Choose notes from this chapter to reuse. Repeated comments and tags are merged.|この章から繰り返し使いたいメモを選びます。重複する意見やタグはまとめます。
仅整理批注和标签，不附原文。请检查意见里手写的人名、例句和私密信息。|Only comments and tags are used. Check for names, examples and private details you typed into your notes.|メモとタグだけを使い、本文は添付しません。メモ内の人名、例文、個人情報はご確認ください。
请在部署电脑上创建 Skill|Create skills on the host computer.|スキルはホストのパソコンで作成してください。
本章暂无可整理的批注|No reusable notes in this chapter.|この章に使えるメモはありません。
选常用|Select recurring|頻出を選択
全部勾选|Select all|すべて選択
取消勾选|Clear selection|選択を解除
出现 {0} 次|Used {0} times|{0}回
已选 {0} / {1}|Selected {0} / {1}|{0} / {1} 件を選択中
Skill 预览|Skill preview|スキルのプレビュー
选中一条意见，看看下次改稿时 AI 会收到什么。|Pick a note to preview the guidance for future edits.|メモを選ぶと次回の推敲で AI に渡す指示を確認できます。
下一步 · 编辑 Skill|Next · Edit skill|次へ · スキルを編集
我的改稿习惯|My editing preferences|私の推敲ルール
按作者积累的批注意见修改小说。|Revise fiction using the author’s editing preferences.|作者が集めたメモをもとに小説を推敲します。
只在适用时参考以下偏好。保留原意、人物口吻和作者刻意的写法。|Apply these preferences where relevant. Preserve meaning, character voices and deliberate stylistic choices.|必要な場面で以下を参考にし、原意、人物の口調、意図した表現を尊重してください。
检查重点|What to check|確認項目
作者提醒|Author’s notes|作者からのメモ
删掉空泛的总结，按叙述视角写出具体动作和感受。|Replace vague summaries with concrete action and sensation from the viewpoint character.|抽象的なまとめを減らし、視点人物の動作や感覚を具体的に描く。
核对前后段的时间、动作和因果，只补必要的衔接。|Check timing, actions and cause and effect across paragraphs. Add only missing links.|前後の段落の時間、動作、因果関係を確認し、必要なつなぎだけを補う。
理清主语、指代和动作顺序，保留有意的悬念。|Clarify subjects, references and the order of actions. Keep deliberate suspense.|主語や指示語、動作の順序を明確にし、意図的な謎は残す。
删掉重复解释和无效修饰，保留影响情绪或信息的细节。|Cut repetition and unnecessary modifiers. Keep details that carry information or emotion.|重ねた説明や不要な修飾を削り、情報や感情を伝える細部は残す。
按人物关系和当下目的调整对白，避免让角色替作者解释剧情。|Fit dialogue to the relationship and immediate goal. Avoid using characters to explain the plot.|人物関係と目的に合った台詞に整え、登場人物に筋書きを説明させない。
核对词语搭配、语气和时代背景，优先选择自然的说法。|Check collocations, tone and period. Prefer idiomatic phrasing.|語の組み合わせや口調、時代背景を確認し、自然な言い回しを選ぶ。
核对角色已知信息、动机和习惯，给出行为变化的依据。|Check each character’s knowledge, motives and habits. Ground changes in behavior.|人物の知識、動機、習慣を確認し、行動の変化に理由を持たせる。
保留作者有辨识度的句式和节奏，无需逐句改写。|Keep the author’s distinctive phrasing and rhythm. Leave effective lines alone.|作者らしい言い回しとリズムを保ち、良い文はそのまま残す。
正文较长，搭配其他 Skill 时可能只会使用前半部分。|Long instructions may be truncated when combined with other skills.|他のスキルと併用すると、長い指示の後半が省略されることがあります。
批注已更新，请重新选择|The notes changed. Please select them again.|メモが更新されました。選び直してください。
`)
 // Store rules under stable Chinese keys, even for notes tagged on a paired device
 // in a different UI language. User-written comments keep their original wording.
 const rules=new Map(Object.entries({
  'AI腔/翻译腔':'删掉空泛的总结，按叙述视角写出具体动作和感受。',
  '上下文接不上':'核对前后段的时间、动作和因果，只补必要的衔接。',
  '晦涩看不懂':'理清主语、指代和动作顺序，保留有意的悬念。',
  '多余定语/废话':'删掉重复解释和无效修饰，保留影响情绪或信息的细节。',
  '对白不像活人':'按人物关系和当下目的调整对白，避免让角色替作者解释剧情。',
  '换词搭配错位':'核对词语搭配、语气和时代背景，优先选择自然的说法。',
  '人设偏了':'核对角色已知信息、动机和习惯，给出行为变化的依据。',
  '好句习惯保留':'保留作者有辨识度的句式和节奏，无需逐句改写。'
 }))
 const aliases=new Map()
 for(const key of rules.keys())for(const label of Object.values(roomWords.get(key)||{zh:key}))aliases.set(label,key)
 const normalize=text=>text.trim().replace(/\s+/gu,' ')
 const tr=(...a)=>E(ui(...a))
 function collect(text,notes){
  const rows=paragraphsOf(text),groups=new Map()
  for(const item of notes){
   const tags=new Set()
   function tag(raw){
    const name=normalize(String(raw))
    if(name)tags.add(aliases.get(name)||name)
   }
   if(Array.isArray(item.tags))item.tags.forEach(tag)
   let comment=normalize(item.note).replace(/^(?:【[^】]+】\s*)+/u,prefix=>{
    for(const m of prefix.matchAll(/【([^】]+)】/gu))tag(m[1])
    return ''
   })
   // Never concatenate the source quote, book name, chapter or positions into
   // the skill. Also remove exact copies pasted into the comment itself.
   const quote=normalize(item.quote)
   if(quote&&(quote===comment||quote.length>=3)){
    comment=normalize(comment.split(quote).join(' ').replace(/“\s*”|「\s*」|«\s*»|"\s*"/gu,''))
   }
   if(!comment&&!tags.size)continue
   const key=JSON.stringify([comment,[...tags].sort()])
   let group=groups.get(key)
   if(!group){
    group={comment,tags:[...tags],location:noteLabel(text,item,rows)||ui('全章'),count:0}
    groups.set(key,group)
   }
   group.count++
  }
  return Array.from(groups.values()).sort((a,b)=>b.count-a.count)
 }
 function compose(groups){
  if(!groups.length)return ''
  const topics=new Set(),notes=new Set()
  for(const {tags,comment} of groups){
   for(const tag of tags)topics.add(rules.has(tag)?ui(rules.get(tag)):tag)
   if(comment)notes.add(comment)
  }
  const parts=[ui('只在适用时参考以下偏好。保留原意、人物口吻和作者刻意的写法。')]
  for(const [name,list] of [['检查重点',topics],['作者提醒',notes]]){
   if(list.size)parts.push('## '+ui(name)+'\n'+[...list].map(t=>'- '+t).join('\n'))
  }
  return parts.join('\n\n')
 }
 const heading='把批注攒成 Skill'
 acts.notesSkill=async()=>{
  if(!H?.local)return msg('请在部署电脑上创建 Skill')
  if(!C?.notes.length)return msg('本章暂无可整理的批注')
  const chapter=C.id,book=bookId,language=ui.lang
  await flush()
  if(C?.id!==chapter||bookId!==book||language!==ui.lang)return msg('批注已更新，请重新选择')
  const version=C.rev
  const valid=()=>H.local&&book===bookId&&C?.id===chapter&&C.rev===version&&ui.lang===language
  const groups=collect(body.value,C.notes)
  if(!groups.length)return msg('本章暂无可整理的批注')
  modal(heading,`<div id="noteSkill">
   <div class="nsBar"><b>${tr('在本章勾选想反复用的改稿意见。重复的意见和标签会自动合并。')}</b>
   <div>${groups[0].count>1?'<button id="nsCommon" class="minor">'+tr('选常用')+'</button>':''}
   <button id="nsAll">${tr('全部勾选')}</button><button id="nsNone">${tr('取消勾选')}</button></div></div>
   <div class="nsBody"><div id="nsList">${groups.map((group,i)=>'<label><input type="checkbox" value="'+i+'"><span><small>'+
    E(group.location)+(group.count>1?' · '+tr('出现 {0} 次',group.count):'')+'</small>'+
    group.tags.map(t=>'<em>'+E(rules.has(t)?ui(t):t)+'</em>').join('')+
    (group.comment?'<span>'+E(group.comment)+'</span>':'')+'</span></label>').join('')}</div>
   <div class="nsDraft"><b>${icon('layers')}${tr('Skill 预览')}</b><div id="nsPreview" tabindex="0"></div></div></div>
   <small>${tr('仅整理批注和标签，不附原文。请检查意见里手写的人名、例句和私密信息。')}</small>
   <small id="nsLength" hidden>${tr('正文较长，搭配其他 Skill 时可能只会使用前半部分。')}</small>
   <div class="nsBar"><b id="nsCount" role="status"></b><button id="nsNext" class="primary" disabled>${tr('下一步 · 编辑 Skill')}</button></div></div>`,true)
  const root=$('noteSkill'),checks=Array.from(root.querySelectorAll('input')),next=$('nsNext')
  let draft=''
  function draw(){
   const chosen=checks.filter(x=>x.checked).map(x=>groups[+x.value])
   draft=compose(chosen)
   next.disabled=!draft
   $('nsCount').textContent=ui('已选 {0} / {1}',chosen.length,groups.length)
   $('nsPreview').textContent=draft||ui('选中一条意见，看看下次改稿时 AI 会收到什么。')
   $('nsLength').hidden=draft.length<2600
  }
  function select(min){
   checks.forEach((x,i)=>{x.checked=groups[i].count>=min})
   draw()
  }
  $('nsList').onchange=draw
  $('nsAll').onclick=()=>select(1)
  $('nsNone').onclick=()=>select(Infinity)
  if($('nsCommon'))$('nsCommon').onclick=()=>select(2)
  draw()
  next.onclick=async()=>{
   if(!draft||next.disabled)return
   if(!valid())return msg('批注已更新，请重新选择')
   root.inert=true
   try{
    // Let the normal editor handle versioning, language, budgets, client
    // links and book activation. Until its explicit save nothing is written.
    await acts.skills()
    if(!dlg.open||!$('skNew'))return
    if(!valid())return msg('批注已更新，请重新选择')
    acts.skNew('', $('skNew'))
    $('skTitle').value=ui('我的改稿习惯')
    $('skDescription').value=ui('按作者积累的批注意见修改小说。')
    $('skText').value=draft
    $('skText').dispatchEvent(new Event('input',{bubbles:true}))
    $('skTitle').select()
   }catch(error){
    if(dlg.open&&valid()&&!$('skillPicker')){
     modal(heading,'',true)
     $('panel').append(root)
    }
    msg(error.message)
   }finally{root.inert=false}
  }
 }
})()
