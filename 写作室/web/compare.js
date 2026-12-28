'use strict'
;(()=>{
 addWords(`
对比修改|Compare drafts|原稿を比較
用原稿|Keep original|元原稿を採用
用改稿|Use revision|修正稿を採用
自己改|Edit|自分で直す
写批注|Comment|注釈を書く
没改动|Unchanged|変更なし
已用原稿|Original kept|元原稿を採用済み
已用改稿|Revision kept|修正稿を採用済み
保留这段|Keep paragraph|この段落を残す
删去这段|Remove paragraph|この段落を削除
不加这段|Skip addition|追加しない
加入这段|Add paragraph|この段落を追加
已加入|Added|追加済み
已删去|Removed|削除済み
这段是新增的|New paragraph|新しい段落
改稿删了这一段|Removed in revision|修正稿では削除
版本记录|Version history|変更履歴
已匹配本章原稿|Original found|元原稿を自動で照合
已找到这章的新稿|Revision found for this chapter|この話の修正稿が見つかりました
本书目录里的新稿|New draft in the book folder|作品フォルダの新しい原稿
本章有新改稿，打开后自动并排显示。|Open the revision to see both drafts side by side.|修正稿を開くと、両方の原稿が並びます。
你选过的段落会保留。|Your choices will be kept.|選択済みの段落はそのままです。
本章还没有正文|This chapter is empty|この話にはまだ本文がありません
有了正文，就可以让 AI 改一版。|AI can revise this chapter once it has text.|本文があれば、AI に修正を頼めます。
起草这一章|Draft this chapter|この話の下書きを作る
查看旧稿|Previous versions|以前の原稿を表示
选择对比的旧版本|Compare with|比較する旧稿
查看全文和批注，或恢复整章|Full text, comments & chapter restore|全文・注釈の確認と復元
把整章恢复到这个版本|Restore this chapter to this version|この版に戻す
章名、正文和批注会一起恢复，现在的稿子会保留在版本记录里。|This restores the chapter title, text and comments. The current draft stays in history.|題名・本文・注釈をまとめて復元します。現在の原稿は履歴に残ります。
确认恢复整章|Restore whole chapter|話全体を復元
这章还只有原稿|Only the original is available|この話にはまだ元原稿しかありません
让 AI 改一版|Ask AI to revise|AI に修正を依頼
让 AI 再改一版|Ask AI to revise again|AI にもう一度依頼
已应用所选段落，可撤销。|Selections applied. You can undo them.|選択を反映しました。取り消せます。
已处理完这些段落|These paragraphs are resolved|選択を反映しました
自己写的版本|Your edit|自分の修正
你选的稿子|Your selection|選択中の原稿
恢复前的正文仍在版本记录里。|Your previous manuscript stays in history.|復元前の本文は履歴に残ります。
第一次保存前|Before first save|初回保存前
只看未选的改动|Unresolved changes|未選択の変更のみ
撤销上次选择|Undo last choice|直前の選択を戻す
每次只改这一段，自动保存。整章原稿保留在版本记录里。|Each choice saves just that paragraph. The original chapter stays in history.|選択した段落だけを自動保存します。元原稿は履歴に残ります。
已自动找到这章的两个版本。|Two versions found for this chapter.|この話の原稿が 2 つ見つかりました。
{0} 会参考本章批注和已选 Skill 改一版，写好后自动并排显示，原稿不动。|{0} will use your comments and Skills to revise the chapter. Both versions will open side by side, with the original untouched.|{0} が注釈と選択中の Skill を使って修正します。元原稿はそのまま残り、修正稿と並んで表示されます。
正在改这章，写好后会自动打开对比。|Revising this chapter. The comparison will open once it is ready.|修正中です。完成すると自動で比較画面が開きます。
改好了再对比|View task|タスクを表示
已保存本段，原稿仍在。|Paragraph saved. Your original is still available.|この段落を保存しました。元原稿は履歴に残ります。
已保存你的批注|Comment saved|注釈を保存しました
所有改动都选好了|All changes reviewed|すべて選択済みです
当前正文|Current manuscript|現在の本文
保留整章原稿|Keep all originals|すべて元原稿に戻す
选用整章改稿|Select all revisions|すべて修正稿を選ぶ
展开空行|Show empty lines|空行を表示
没有不同的段落了。|No more differences.|残りの差分はありません。
暂时没有新稿，原稿没有改动。|No new revision yet. Your original is unchanged.|修正稿はまだありません。元原稿は変更されていません。
AI 修订稿|AI revision|AI 修正稿
采用整篇改稿|Use entire revision|修正稿をすべて採用
继续对比修改|Resume comparison|比較を再開
对比稿有更新，请重新打开|The comparison changed. Reopen it.|比較中の原稿が更新されました。開き直してください
请先挑选需要的段落|Select paragraphs first.|段落を選んでください
已选用部分段落，请从对比修改保存|Open Compare and save your selection.|比較画面で選択済みの原稿を保存してください
未选的段落保留原稿。选择会自动暂存，保存后才替换正文。|Unselected paragraphs stay as written. Your choices are saved separately until you apply them.|未選択の段落は元のままです。選択は一時保存され、確定時に本文へ反映されます。
采用 AI 章名|Use the AI title|AI の話名を採用
保存选定稿|Apply selection|選択した原稿を確定
选定稿预览|Preview selection|選択した原稿のプレビュー
已暂存本段|Selection saved|選択を一時保存しました
已保存选定稿，原稿保留在版本记录里。|Selection applied. The original is in version history.|選択を反映しました。元原稿は履歴に残ります。
回到任务|Back to task|タスクに戻る
未选用的段落保留原稿|Unselected passages keep the original|選ばなかった段落は元のままです
已选 {0} 处|{0} selections|選択済み {0} か所
合成稿为空|The selected draft is empty.|選択した原稿が空です
原稿|Original|元原稿
改稿|Revised|改稿
当前稿|Current|現在の原稿
对照稿|Reference|比較用原稿
修改本段|Edit paragraph|段落を編集
编辑与批注|Edit & annotate|編集・注釈
已自行修改|Edited|編集済み
修改后的正文|Edited text|編集後の本文
保存本段|Save paragraph|この段落を保存
添加这段的批注|Comment on this paragraph|この段落に注釈を付ける
请先填写这段的正文，再添加批注。|Add some text before attaching a note.|本文を入力してから注釈を付けてください。
先保存或取消正在修改的段落。|Save or cancel this paragraph first.|編集中の段落を保存またはキャンセルしてください。
向下对照两版，选一边或自己改。|Read both versions, pick a side or edit the text.|両方を見比べ、採用する段落を選ぶか編集できます。
`)
 // Match identical lines without treating duplicate paragraphs as a set.
 // Small windows use weighted LCS. Large windows first find a monotone
 // sequence of unique anchors, then compare only the gaps between them.
 function anchors(a,b,space=false){
  const out=[]
  function visit(i,u,j,v,depth){
   while(i<u&&j<v&&a[i]===b[j])out.push([i++,j++])
   let suffix=0
   while(i<u&&j<v&&a[u-1]===b[v-1]){u--;v--;suffix++}
   const n=u-i,m=v-j
   if(n&&m&&n*m<=120000){
    const stride=m+1,scores=new Uint32Array((n+1)*stride)
    for(let p=n-1;p>=0;p--){
     const w=space&&!a[i+p].trim()?1:4
     for(let q=m-1;q>=0;q--){
      const k=p*stride+q
      scores[k]=a[i+p]===b[j+q]?scores[k+stride+1]+w:Math.max(scores[k+1],scores[k+stride])
     }
    }
    for(let p=0,q=0;p<n&&q<m;){
     const k=p*stride+q
     if(a[i+p]===b[j+q])out.push([i+p++,j+q++])
     else if(scores[k+stride]>=scores[k+1])p++
     else q++
    }
   }else if(n&&m&&space&&depth<10){
    const indices=(xs,start,end)=>{
     const seen=new Map()
     for(let p=start;p<end;p++)seen.set(xs[p],seen.has(xs[p])?-1:p)
     return seen
    }
    const before=indices(a,i,u),after=indices(b,j,v),tails=[]
    for(const [line,p] of before){
     const q=after.get(line)
     if(p<0||q==null||q<0||!line.trim())continue
     let lo=0,hi=tails.length
     while(lo<hi){const mid=(lo+hi)>>1;if(tails[mid].q<q)lo=mid+1;else hi=mid}
     tails[lo]={p,q,prev:tails[lo-1]}
    }
    const chain=[]
    for(let x=tails.at(-1);x;x=x.prev)chain.push(x)
    if(chain.length){
     for(const {p,q} of chain.reverse()){
      visit(i,p,j,q,depth+1);out.push([p,q]);i=p+1;j=q+1
     }
     visit(i,u,j,v,depth+1)
    }
   }
   for(let p=0;p<suffix;p++)out.push([u+p,v+p])
  }
  visit(0,a.length,0,b.length,0)
  return out
 }
 function lines(source){return source===''?[]:source.split(/\r\n?|\n/)}
 function align(before,after){
  const a=lines(before),b=lines(after),rows=[],stats={add:0,remove:0,change:0}
  let i=0,j=0
  for(const [p,q] of [...anchors(a,b,true),[a.length,b.length]]){
   while(i<p||j<q){
    const left=i<p?a[i]:null,right=j<q?b[j]:null
    const kind=left===right?'same':left==null?'add':right==null?'remove':'change'
    rows.push({left,right,i,j,kind})
    if(kind!=='same')stats[kind]++
    if(i<p)i++
    if(j<q)j++
   }
   if(p<a.length)rows.push({left:a[i],right:b[j],i:i++,j:j++,kind:'same'})
  }
  return {rows,stats}
 }
 const graphemes=typeof Intl.Segmenter==='function'?new Intl.Segmenter('zh',{granularity:'grapheme'}):null
 const units=s=>graphemes&&s.length<4000?Array.from(graphemes.segment(s),x=>x.segment):[...s]
 function marked(a,b){
  if(!a||!b)return [a?'<del>'+E(a)+'</del>':'',b?'<ins>'+E(b)+'</ins>':'']
  let before=units(a),after=units(b),start=0,endA=before.length,endB=after.length
  // Long chapters can arrive as one paragraph. Avoid a pair object and
  // another escaped string per character of a large unchanged run.
  while(start<endA&&start<endB&&before[start]===after[start])start++
  while(start<endA&&start<endB&&before[endA-1]===after[endB-1]){endA--;endB--}
  const prefix=E(before.slice(0,start).join('')),suffix=E(before.slice(endA).join(''))
  before=before.slice(start,endA);after=after.slice(start,endB)
  let i=0,j=0,x=prefix,y=prefix
  const pairs=anchors(before,after)
  pairs.push([before.length,after.length])
  for(const [p,q] of pairs){
   if(i<p)x+='<del>'+E(before.slice(i,p).join(''))+'</del>'
   if(j<q)y+='<ins>'+E(after.slice(j,q).join(''))+'</ins>'
   if(p<before.length){const s=E(before[p]);x+=s;y+=s}
   i=p+1;j=q+1
  }
  return [x+suffix,y+suffix]
 }
 function describe(s){
  return '<div class="cm-count">'+['change','add','remove'].map(k=>'<span'+(s[k]?'':' hidden')+'>'+E(ui(kinds[k]))+' <b>'+s[k]+'</b></span>').join('')+'</div>'
 }

 const kinds={same:'相同',add:'新增',remove:'删除',change:'改写'}
 function renderRow(row,index,external){
  const {left,right,kind,i,j}=row
  const [a,b]=kind==='same'?[E(left),E(right)]:marked(left||'',right||'')
  const blank=!left?.trim()&&!right?.trim()
  const cell=(col,n,s,html)=>'<div class="cm-cell"><small>'+E(s==null?ui(col==='A'?'这段是新增的':'改稿删了这一段'):ui('第 {0} 段',n))+'</small><div class="cm-text">'+
   (s==null?'<em>—</em>':s===''?'<em>'+E(ui('空行'))+'</em>':html)+'</div></div>'
  let act=''
  const choice=row.chosen
  if(index!=null){
   if(kind!=='same')act=['left','right'].map((side,k)=>{
    const label=ui(kind==='add'?(k?'加入这段':'不加这段'):kind==='remove'?(k?'删去这段':'保留这段'):k?'用改稿':'用原稿')
    return `<button type="button" data-cm="${index}" data-choice="${side}" aria-pressed="${choice===side}">${E(label)}</button>`
   }).join('')
   if((left||right||'').trim()||right?.trim())act+=`<button type="button" data-writing="${index}">${E(ui('自己改'))}</button><button type="button" data-writing="${index}" data-note="1">${E(ui('写批注'))}</button>`
  }
  const status=choice?ui(choice==='left'?'已用原稿':choice==='right'?'已用改稿':'已自行修改'):ui(kinds[kind])
  const extra=choice==='edit'?'<div class="cm-finished">'+E(row.edited)+'</div>':''
  return '<section class="cm-pair cm-'+kind+(blank?' cm-gap':'')+'" data-picked="'+(choice||'')+'">'+cell('A',row.numA||i+1,left,a)+cell('B',row.numB||j+1,right,b)+extra+
'<footer><span>'+E(status)+'</span>'+act+'</footer></section>'
 }
 const noChanges=()=>'<p class="cm-empty">'+E(ui('两份正文一致。'))+'</p>'
 window.paraChanges=(before,after)=>align(before,after).rows.filter(row=>row.kind!=='same')
 window.paraDiff=(before,after)=>{
  const {rows,stats}=align(before,after)
  const changes=rows.filter(x=>x.kind!=='same')
  if(!changes.length)return noChanges()
  // Very large read-only previews can be paged without injecting HTML
  // attributes from untrusted manuscript text.
  const visible=changes.slice(0,180)
  const more=visible.length===changes.length?'':'<p class="cm-empty">'+E(ui('这里只预览前 180 处改动，完整内容请查看两版原文。'))+'</p>'
  return '<div class="cm-preview">'+describe(stats)+visible.map(x=>renderRow(x)).join('')+more+'</div>'
 }
 const perPage=160
 acts.compare=async(revision)=>{
  if(!C)return msg('请先打开要对比的章节')
  await flush()
  const book=bookId,n=C.n
  let expected=body.value,expectedRev=C.rev,undo=null
  const original=body.value
  const pending=revision==='ai'?openedTask?.job:!revision?active():null
  let proposal=null
  if(pending?.kind==='edit'&&pending.state==='waiting'&&pending.stage==='polish'&&pending.n===n&&pending.b===book){
   try{proposal=await api('mixGet',{id:pending.id,chapterRev:C.rev})}
   catch(e){if(revision==='ai'||e.status!==409)throw e}
  }
  if(!proposal&&!revision&&!pending&&C&&book===bookId&&C.n===n){
   proposal=await api('mixFile',{chapterRev:expectedRev})
  }
  let generation=proposal?.draft.v||0,chosenNotes=proposal?.draft.notes||C.notes
  const same=()=>C&&bookId===book&&C.n===n
  const past=proposal?[]:await api('history')
  if(!same()||body.value!==expected)return msg('正文已变化，请重新打开对比')
  let baseline=proposal?null:await window.reviewSnapshot(n,past)
  if(!proposal&&revision!=='history'&&past.length){
   const prior=await api('compareSource')
   if(prior?.body&&prior.body!==expected&&(!baseline||baseline.body===expected||prior.source==='AI 修订前'))baseline=prior
  }
  if(!same()||body.value!==expected)return msg('正文已变化，请重新打开对比')
  // A baseline is also a version. Offer it once with the same whole-chapter
  // restore action, even when the local reference predates the 200-row list.
  const options=[]
  if(baseline)options.push([baseline.id,ui('本轮批改前的原稿')+' · '+fmt(baseline.stamp)])
  for(const v of past)if(v.id!==baseline?.id)options.push([v.id,fmt(v.stamp)+' · '+ui(v.source)+' · '+ui('{0} 字',v.chars)])
  const latest=revision==='history'?past[0]?.id:past.find(v=>String(v.id)===revision)?.id
  const first=String(latest||options[0]?.[0]||'')
  roomDesk.panel('compare',`<div id="comparison">
   <div class="cm-head"><span>${E(ui('第{0}章',n))}　${E(C.title)}</span>${proposal&&!proposal.file?btn('task','回到进度与结果','link',proposal.id):''}
    ${proposal?.file?'<small>'+E(ui('已找到这章的新稿'))+'</small>':''}
    <button id="cmAnother" class="minor" type="button" hidden>${icon('feather')}${E(ui('让 AI 再改一版'))}</button></div>
   ${proposal?`<div id="cmProposal">
    <div class="cm-explain">${E(ui('未选的段落保留原稿。选择会自动暂存，保存后才替换正文。'))}</div>
    ${proposal.warning?'<p class="danger">'+E(proposal.warning)+'</p>':''}
    ${proposal.title!==C.title?`<label class="check"><input type="checkbox" id="cmTitleFromAI">${E(ui('采用 AI 章名'))} · ${E(proposal.title)}</label>`:''}
    <details id="cmSelected"><summary>${E(ui('选定稿预览'))}</summary><div class="prose"></div></details></div>`:''}
   <details id="cmPast" ${options.length?'':'hidden'} ${revision?'open':''}>
    <summary>${E(ui('版本记录'))}<small id="cmMatch"></small></summary>
    <div class="cm-pick">
     <label for="cmSource">${E(ui('选择对比的旧版本'))}</label><select id="cmSource" aria-label="${E(ui('选择对比的旧版本'))}">${options.map(([v,label])=>'<option value="'+E(v)+'">'+E(label)+'</option>').join('')}</select>
    </div>
   </details>
   <div class="cm-start" id="cmStart" hidden>
    <img src="/ayan-192.png" alt="" width="52" height="52"><h3>${E(ui('这章还只有原稿'))}</h3>
    <p>${E(ui('{0} 会参考本章批注和已选 Skill 改一版，写好后自动并排显示，原稿不动。',ui(H.host.label)))}</p>
    <div class="row" id="cmGetDraft"></div>
   </div>
   <div id="cmVersion" hidden>
    <div class="cm-history-meta"><details id="cmFull"><summary>${E(ui('查看全文和批注，或恢复整章'))}</summary>
      <div class="twos"><div><h4 id="pastTitle"></h4><div class="prose" id="pastBody"></div><div class="cmNotes" id="pastNotes"></div></div>
      <div><h4 id="currentTitle"></h4><div class="prose" id="currentBody"></div><div class="cmNotes" id="currentNotes"></div></div></div>
      <div class="cm-restore"><small>${E(ui('章名、正文和批注会一起恢复，现在的稿子会保留在版本记录里。'))}</small>
       <button id="cmRestore" class="minor" type="button">${icon('history')}${E(ui('把整章恢复到这个版本'))}</button>
      </div></details></div>
    <div id="cmConfirm" class="box" hidden><p></p><div class="row end">
      <button id="cmCancel" type="button">${E(ui('取消'))}</button>
      <button id="cmApply" type="button" class="primary">${E(ui('确认恢复整章'))}</button>
    </div></div>
   </div>
   <div id="cmHelp" hidden></div>
   <div class="cm-actions"><label class="check"><input type="checkbox" id="cmOnly">${E(ui('只看未选的改动'))}</label>
    <div id="cmStats"></div><button type="button" id="cmUndo" class="link" disabled>${E(ui('撤销上次选择'))}</button>
    ${proposal?`<div class="cm-resolve"><small id="cmDecisionCount"></small>
      <button type="button" id="cmLeft" class="minor">${E(ui('保留整章原稿'))}</button>
      <button type="button" id="cmRight" class="minor">${E(ui('选用整章改稿'))}</button>
      <button type="button" id="cmSaveSelection" class="primary">${E(ui('保存选定稿'))}</button></div>`:''}
    <div id="cmCaptions"><b></b><b></b></div></div>
   <div id="cmNotice" role="status"></div>
   <div id="cmRows"></div>
   <div class="cm-pages" hidden><button type="button" id="cmPrev" class="minor">${E(ui('上一页'))}</button>
    <span></span><button type="button" id="cmNext" class="minor">${E(ui('下一页'))}</button></div>
  </div>`,true)
  const root=$('comparison'),select=$('cmSource')
  const status=$('cmNotice'),rows=$('cmRows'),pages=root.querySelector('.cm-pages')
  const present=()=>root.isConnected
  let source=null,external=false,busy=false,page=0,data=null,visible=[],serial=0
  let historyVersion=null
  const version=$('cmVersion'),confirm=$('cmConfirm'),full=$('cmFull')
  const earlier=$('cmPast')
  earlier.append(version)
  const canRestore=()=>present()&&same()&&historyVersion&&select.value===String(historyVersion.id)&&
   !external&&C.rev===expectedRev&&body.value===expected&&!dirty&&!changing&&!blocked
  const writeNotes=(node,notes)=>{
   const list=document.createDocumentFragment()
   const header=document.createElement('strong')
   header.textContent=ui('本章批注 · {0} 条',notes.length)
   list.append(header)
   for(const item of notes){
    const p=document.createElement('p'),quote=document.createElement('small')
    quote.textContent=item.quote||ui('全章')
    p.append(quote,document.createTextNode(item.note))
    list.append(p)
   }
   node.replaceChildren(list)
  }
  const writeFull=()=>{
   if(!full.open||!historyVersion)return
   $('pastTitle').textContent=historyVersion.title
   $('pastBody').textContent=historyVersion.body
   $('currentTitle').textContent=C.title
   $('currentBody').textContent=expected
   writeNotes($('pastNotes'),JSON.parse(historyVersion.notes))
   writeNotes($('currentNotes'),C.notes)
  }
  full.ontoggle=writeFull
  $('cmRestore').onclick=()=>{
   if(!ready())return
   if(!canRestore())return notice('正文已变化，请重新打开对比',true)
   confirm.querySelector('p').textContent=ui('将恢复 {0} 的章名、正文和 {1} 条批注。当前版本会保留。',fmt(historyVersion.stamp),JSON.parse(historyVersion.notes).length)
   confirm.hidden=false;$('cmCancel').focus()
  }
  $('cmCancel').onclick=()=>{confirm.hidden=true;$('cmRestore').focus()}
  $('cmApply').onclick=async()=>{
   if(busy||confirm.hidden)return
   if(!ready())return
   if(!canRestore())return notice('正文已变化，请重新打开对比',true)
   busy=true;root.inert=true
   try{
    await api('restore',{id:historyVersion.id,rev:expectedRev})
    if(present()&&same()){await goBook(book,n);msg('已恢复，覆盖前的版本仍在历史中')}
   }catch(e){if(present())notice(e.message,true)}
   finally{busy=false;root.inert=false}
  }
  function notice(text,error=false){
   status.textContent=ui(text)
   status.classList.toggle('danger',error)
  }
  function drawPage(scroll=false){
   if(!present())return
   const count=Math.ceil(visible.length/perPage)
   page=clampPage(page,count)
   const start=page*perPage
   rows.innerHTML=visible.length?visible.slice(start,start+perPage)
    .map((r,k)=>renderRow(r,start+k,external)).join(''):data?'<p class="cm-empty">'+E(ui('所有改动都选好了'))+'</p>':''
   pages.hidden=count<2||rows.hidden
   pages.querySelector('span').textContent=(page+1)+' / '+count
   $('cmPrev').disabled=!page;$('cmNext').disabled=page+1>=count
   if(scroll)$('deskBody').scrollTop=0
  }
  function clampPage(p,n){return Math.max(0,Math.min(p,n-1))}
  function filter(){
   rows.hidden=!$('cmStart').hidden
   visible=!data?[]:$('cmOnly').checked?data.rows.filter(x=>x.kind!=='same'&&!x.chosen&&(x.left?.trim()||x.right?.trim())):data.rows
   drawPage()
  }
  function display(text=''){
   if(!present())return
   if(!data&&source!==null)data=external?align(expected,source):align(source,expected)
   const different=data?.rows.some(r=>r.kind!=='same'&&(r.left?.trim()||r.right?.trim()))
   if(data){
    let a=0,b=0
    for(const r of data.rows){
     if(r.left?.trim())r.numA=++a
     if(r.right?.trim())r.numB=++b
    }
   }
   $('cmStart').hidden=!!different||!!proposal
   if(!$('cmStart').hidden)offerDraft()
   $('cmAnother').hidden=!different||!!proposal||!!active()||!H.ready||!expected.trim()||revision==='history'
   $('cmMatch').textContent=!historyVersion?'':' · '+(historyVersion.id===baseline?.id?ui('已匹配本章原稿'):fmt(historyVersion.stamp))
   $('cmHelp').hidden=!different||!!proposal
   $('cmHelp').textContent=ui('每次只改这一段，自动保存。整章原稿保留在版本记录里。')
   root.querySelector('.cm-actions').hidden=!different&&!proposal
   $('cmCaptions').hidden=!data
   $('cmCaptions').firstElementChild.textContent=ui('原稿')
   $('cmCaptions').lastElementChild.textContent=ui(proposal?.file?'本书目录里的新稿':proposal?'AI 修订稿':'改稿')
   if(proposal){
    $('cmSaveSelection').disabled=!generation||!expected.trim()
    $('cmDecisionCount').textContent=ui('已选 {0} 处',data.rows.filter(r=>r.chosen).length)
    $('cmSelected').querySelector('div').textContent=expected
   }
   $('cmOnly').disabled=!data
   $('cmUndo').disabled=!undo
   const meaningful={add:0,remove:0,change:0}
   if(data)for(const r of data.rows)if(r.kind!=='same'&&(r.left?.trim()||r.right?.trim()))meaningful[r.kind]++
   $('cmStats').innerHTML=data?describe(meaningful):''
   notice(text||'')
   filter()
  }

  function offerDraft(){
   const el=$('cmGetDraft')
   if(!original.trim()&&!active()){
    $('cmStart').querySelector('h3').textContent=ui('本章还没有正文')
    $('cmStart').querySelector('p').textContent=ui('有了正文，就可以让 AI 改一版。')
    el.innerHTML=btn('close','返回正文','minor')
    return
   }
   if(active()){
    el.innerHTML=btn('task','打开当前任务','primary',active().id,'chat')
    $('cmStart').querySelector('p').textContent=ui('AI 还在处理这本书。先到「进度与结果」查看或停止，再来提交。')
    return
   }
   if(!H.ready){
    el.innerHTML=btn('deployment','AI 部署','primary','','settings')
    $('cmStart').querySelector('p').textContent=ui('当前部署的模型服务不可用')
    return
   }
   el.innerHTML=`<button id="cmGenerate" class="primary" type="button">${icon('feather')}${E(ui('让 AI 改一版'))}</button>`
   $('cmGenerate').onclick=generate
  }
  $('cmAnother').onclick=generate
  async function generate(e){
    if(!ready())return
    const trigger=e.currentTarget
    trigger.disabled=true
    try{await window.makeRevision()}
    catch(err){msg(err.message)}
    finally{if(trigger.isConnected)trigger.disabled=false}
  }
  async function choose(){
   const token=++serial
   version.hidden=true;confirm.hidden=true;full.open=false;historyVersion=null
   const value=select.value
   page=0
   external=false
   source=null;data=null;undo=null
   if(!value){display();return}
   $('cmStart').hidden=true
   notice('正在读取原稿…')
   try{
    const snapshot=Number(value)===baseline?.id?baseline:await api('past',{id:+value})
    if(token!==serial||!present()||!same())return
    historyVersion=snapshot;version.hidden=!snapshot
    source=snapshot.body
    display()
   }catch(error){if(token===serial)notice(error.message,true)}
  }
  select.onchange=()=>{
   if(!ready()){select.value=String(historyVersion?.id||first);return}
   return choose()
  }
  $('cmOnly').onchange=e=>{
   if(!ready()){e.target.checked=!e.target.checked;return}
   page=0;filter()
  }
  $('cmPrev').onclick=()=>{if(ready()){page--;drawPage(true)}}
  $('cmNext').onclick=()=>{if(ready()){page++;drawPage(true)}}
  const activeText=r=>r.chosen==='edit'?r.edited:r[r.chosen||(external?'left':'right')]
  const offset=r=>{
   let pos=0
   for(const item of data.rows){
    if(item===r)break
    const str=activeText(item)
    if(str!=null)pos+=str.length+1
   }
   return pos
  }
  function compose(){
   const bits=[]
   for(const row of data.rows){
    const value=activeText(row)
    if(value!==null)bits.push(value)
   }
   return bits.length===1&&!bits[0]?'\n':bits.join('\n')
  }
  async function save(row,choice,edit,note='',spoken=false,revert=false){
   if(busy||!present()||window.voiceDesk?.busy())return
   if(!same()||C.rev!==expectedRev||body.value!==(proposal?original:expected))return notice('这章已有变化，未覆盖正文，请关闭后重新比较。',true)
   const before={row,choice:row.chosen,edit:row.edited,body:expected,notes:(proposal?chosenNotes:C.notes).map(x=>({...x}))}
   const old=activeText(row),start=offset(row)
   Object.assign(row,{chosen:choice,edited:edit})
   busy=true;root.inert=true
   const top=$('deskBody').scrollTop
   try{
    const next=revert?undo.body:compose()
    let notes=revert?undo.notes:rebaseNotes(proposal?chosenNotes:C.notes,expected,next,old!=null&&activeText(row)!=null?[start,start+old.length]:null)
    if(note){
     const quote=activeText(row)
     if(!quote?.trim())throw Error(ui('请先填写这段的正文，再添加批注。'))
     notes=[...notes,noteAt(next,quote,note,start,spoken)]
    }
    if(proposal)await saveChoices(next,notes)
    else if(next!==expected||note||revert)await window.applyComparison(expected,next,notes)
    undo=revert?null:before
    expected=next;expectedRev=C.rev;confirm.hidden=true;writeFull()
    display(ui(revert?'已撤销上次调整。':note?'已保存你的批注':proposal?'已暂存本段':'已保存本段，原稿仍在。'))
    $('deskBody').scrollTop=top
   }catch(error){
    row.chosen=before.choice;row.edited=before.edit
    if(present())notice(error.message,true)
   }finally{busy=false;root.inert=false}
  }
  $('cmUndo').onclick=()=>{
   if(!undo||!ready())return
   if(undo.entries)return applyGroup('undo')
   save(undo.row,undo.choice,undo.edit,'',false,true)
  }
  function editLine(el,row){
   if(window.voiceDesk?.busy())return
   const box=document.createElement('div'),original=activeText(row),start=offset(row)
   box.className='cm-editor'
   box.innerHTML=`<label>${E(ui('修改后的正文'))}<textarea rows="4"></textarea></label>
     <label>${E(ui('添加这段的批注'))}<textarea rows="2" maxlength="2800"></textarea></label>
     <div class="row end"><button type="button">${E(ui('取消'))}</button><button type="button" class="primary">${E(ui('保存本段'))}</button></div>`
   el.closest('section').append(box)
   const [field,comment]=box.querySelectorAll('textarea'),[cancel,apply]=box.querySelectorAll('button')
   field.value=original??row.left??row.right??''
   cancel.onclick=()=>{if(!window.voiceDesk?.busy()){box.remove();el.focus()}}
   apply.onclick=()=>{
    const match=field.value===row.left?'left':field.value===row.right?'right':'edit'
    save(row,match,field.value,comment.value.trim(),!!comment.dataset.voice)
   }
   const pos=paragraphsOf(expected).findIndex(p=>p.start===start)
   if(original?.trim()&&pos>=0)voiceTarget(comment,box,start,original,pos,null,body.value,!!proposal)
   ;(el.dataset.note?comment:field).focus({preventScroll:true})
   box.scrollIntoView({block:'nearest'})
  }
  rows.onclick=e=>{
   const el=e.target.closest('[data-cm],[data-writing]')
   if(!el||busy)return
   if(rows.querySelector('.cm-editor'))return notice('先保存或取消正在修改的段落。',true)
   const row=visible[+(el.dataset.cm??el.dataset.writing)]
   if(!row)return
   if(el.hasAttribute('data-writing'))editLine(el,row)
   else save(row,el.dataset.choice)
  }
  async function saveChoices(next,notes){
   const choices=[]
   data.rows.forEach((row,i)=>{
    if(row.chosen)choices.push([i,row.chosen,row.edited||''])
   })
   generation=await api('mixSave',{id:proposal.id,generation,chapterRev:expectedRev,body:next,choices,notes})
   chosenNotes=notes
  }

  function ready(){
   if(busy||!present()||window.voiceDesk?.busy())return false
   if(!same()||C.rev!==expectedRev||body.value!==(proposal?original:expected)||dirty||blocked||changing){
    notice('正文已变化，请重新打开对比',true);return false
   }
   if(rows.querySelector('.cm-editor')){notice('先保存或取消正在修改的段落。',true);return false}
   return true
  }
  async function applyGroup(mode){
   if(!ready())return
   const before={entries:data.rows,body:expected,notes:(proposal?chosenNotes:C.notes).map(x=>({...x}))}
   data.rows=mode==='undo'?undo.entries:data.rows.map(r=>{
    return r.kind!=='same'?{...r,chosen:mode}:r
   })
   busy=true;root.inert=true
   try{
    const next=mode==='undo'?undo.body:compose()
    let notes=mode==='undo'?undo.notes:rebaseNotes(before.notes,expected,next)
    if(mode!=='undo')notes=notes.map((x,i)=>{
     const old=before.notes[i]
     const p=old.quote?next.indexOf(old.quote):-1
     return p>=0&&x.start===-1&&notePosition(expected,old)>=0&&p===next.lastIndexOf(old.quote)&&expected.indexOf(old.quote)===expected.lastIndexOf(old.quote)?{...x,start:p}:x
    })
    if(proposal)await saveChoices(next,notes)
    else if(next!==expected)await window.applyComparison(expected,next,notes)
    undo=mode==='undo'?null:before;expected=next;expectedRev=C.rev;writeFull()
    display(mode==='undo'?'已撤销上次调整。':proposal?'已暂存本段':'已应用所选段落，可撤销。')
   }catch(e){data.rows=before.entries;notice(e.message,true)}
   finally{busy=false;root.inert=false}
  }
  if(proposal){
   external=true;source=proposal.proposal.replace(/\r\n?/g,'\n')
   data=align(original,source)
   for(const [i,k,v] of proposal.draft.choices||[]){
    if(!data.rows[i])throw Error(ui('对比稿有更新，请重新打开'))
    data.rows[i].chosen=k
    if(k==='edit')data.rows[i].edited=v
   }
   if(generation){
    expected=proposal.draft.body
    if(compose()!==expected)throw Error(ui('对比稿有更新，请重新打开'))
   }
   display()
   $('cmLeft').onclick=()=>applyGroup('left')
   $('cmRight').onclick=()=>applyGroup('right')
   $('cmSaveSelection').onclick=async()=>{
    if(!ready()||!generation)return
    busy=true;root.inert=true
    try{
     await api('mixAccept',{id:proposal.id,generation,chapterRev:expectedRev,useTitle:!!$('cmTitleFromAI')?.checked})
     if(present()&&same()){
      await goBook(book,n)
      msg('已保存选定稿，原稿保留在版本记录里。')
     }
    }catch(e){notice(e.message,true)}
    finally{busy=false;root.inert=false}
   }
  }else{
   select.value=first
   await choose()
  }
 }
})()
