'use strict'
;(()=>{
addWords(`
全部 {0} 个平台|All {0} sites|全 {0} サイト
常用投稿平台|Quick picks|主な投稿先
由 AI 先核实「有毒小说」的作者入口。只找到息壤时，任务会停下。|AI will verify the Youdu author portal first. If it only finds Xirang, it stops.|AI が先に「有毒小说」の投稿先を確認します。息壤しか見つからない場合は停止します。
修改 Skill|Edit Skill|Skill を編集
修改副本|Edit a copy|コピーを編集
提炼 Skill|Extract Skill|Skill を抽出
参考作品|Reference book|参考作品
从书里提炼 Skill|Study a book’s technique|作品から技法を抽出
从书架里选一本参考作品，指定想学的写法。|Choose a reference book and the technique you want to study.|本棚から作品を選び、学びたい書き方を指定します。
选书与章节|Select works and chapters|作品と話数を選ぶ
添加一本书|Add a book|作品を追加
再投一个平台|Add another destination|投稿先を追加
移除这项|Remove|この項目を削除
选择书稿|Manuscript|投稿する作品
选择投稿平台|Choose a platform|投稿先を選択
新建投稿|New submission|新規投稿
任务进度|Progress|進行状況
新建提炼|New analysis|新しく分析
还没有任务|No tasks yet|まだタスクがありません
投稿平台|Destination|投稿先
平台名称|Platform name|サイト名
其他平台|Another platform|その他の投稿先
平台的 HTTPS 官网地址（可选）|Official HTTPS website (optional)|公式サイトの HTTPS アドレス（任意）
搜索平台名称|Search platforms|サイト名を検索
中文网站|Chinese|中国語
日文网站|Japanese|日本語
英文网站|English|英語
全部平台|All|すべて
按当前语言排序，其余平台也能选择。|Your interface language comes first. All regions are available.|現在の言語を優先して表示。他の言語のサイトも選べます。
共 {0} 个平台|{0} platforms|全 {0} サイト
没找到？让 AI 查找其他平台|Ask AI to locate another platform|見つからない場合は AI に別のサイトを探してもらう
请填写平台的 HTTPS 官网地址|Enter the official HTTPS address.|公式の HTTPS アドレスを入力してください
请检查任务内容和长度|Check your task fields and their length.|入力内容と文字数を確認してください
请填完任务信息|Complete the required fields.|必要事項を入力してください
没有找到投稿规则|The submission Skill could not be found.|投稿ルールが見つかりません
请选择投稿平台|Choose a platform.|投稿先を選択してください
请检查投稿方式|Check the submission method.|投稿方法を確認してください
请选择已有作品或新书|Select an existing or new work.|既存作品か新作を選んでください
请选择要投稿的作品|Select the manuscripts to submit.|作品を選んでください
请选择一本参考作品|Select a reference book.|参考作品を選んでください
请选择作品|Select a work.|作品を選択してください
请选择较少的章节|Select fewer chapters.|話数を減らしてください
同一本书在该平台已有重叠的投稿任务|A pending task already includes these chapters on this site.|この投稿先で話数が重複する未完了の依頼があります
所选章节中有空正文|Some selected chapters are empty.|本文が空の話があります
单章过长，请先拆分或单独处理|A chapter exceeds 27,000 characters. Split or handle it separately.|27,000 字を超える話は分割するか、別に処理してください
内投需要同批处理，请缩小范围|An editorial pitch must fit in one batch. Select fewer chapters.|編集者への持ち込みは一括で処理します。話数を減らしてください
请确认投稿回执|Check the submission receipt.|投稿結果を確認してください
回执格式错误|Invalid receipt format.|報告の形式が正しくありません
回执与投稿方式不同，请确认结果|The result differs from the chosen action.|指定した投稿方法と結果が異なります
投稿规则已改变，请重新创建任务|Submission rules have changed. Create a new task.|投稿ルールが変更されました。タスクを作り直してください
重启后已暂停|Paused after restart|再起動のため一時停止
提炼未完成，请检查模型连接后继续|Check the AI connection and resume analysis.|AI の接続を確認し、分析を再開してください
任务已变化，请刷新|This task changed. Refresh to continue.|タスクが更新されました。再読み込みしてください
投稿方式|Submission method|投稿方法
只存草稿|Save draft only|下書きのみ
提交投稿|Submit|投稿する
起点内投|Pitch to a Qidian editor|起点の編集者に持ち込む
已建作品|Existing work|既存の作品
新建作品|New work|新しい作品
投稿书名|Title on the site|投稿先の作品名
笔名（可选）|Pen name (optional)|ペンネーム（任意）
作品编号（可选）|Site work ID (optional)|作品 ID（任意）
分卷名（可选）|Volume (optional)|章・巻名（任意）
编辑名（可选）|Editor (optional)|担当編集者（任意）
作品简介|Synopsis|あらすじ
站点资料|Work details|作品の詳細
复用同一份稿件|Use this manuscript again|同じ原稿を使う
已选 {0} 项 · 合计 {1} 章|{0} tasks · {1} chapter deliveries|{0} 件・延べ {1} 話
交给 {0} 存草稿|Send to {0} for drafts|{0} に下書きを依頼
交给 {0} 投稿|Submit via {0}|{0} に投稿を依頼
交给 {0} 提炼|Analyze with {0}|{0} に分析を依頼
传回电脑|Send to computer|パソコンへ送る
只放入队列|Queue for later|依頼を保留
由 {0} 查找作者后台并操作。需要登录时，回到该 AI 继续。|{0} will find and operate the author dashboard. Return to that AI to sign in if needed.|{0} が投稿先を探して操作します。ログインが必要なときは AI 側で続けます。
电脑收到后，点击交给 AI 执行。|Send this to your computer, then start it there.|パソコンに送り、そちらから AI に依頼します。
查看随任务发送的规则|View attached Skill|添付する Skill を確認
书架还没有正文，先导入一本书。|Import a book with chapters first.|まず本文のある作品を本棚に追加してください
想学哪种写法？|Which technique should AI examine?|どんな書き方を学びたいですか？
人物对白|Dialogue|会話
情节推进|Plot progression|物語の展開
叙事节奏|Pacing|テンポ
人物塑造|Characterization|人物描写
例如，这场争吵没有一句狠话，为什么读着这么紧张？|For example, why does this argument feel tense without a single harsh word?|例：激しい言葉がないのに、なぜこの口論は緊迫しているのか？
看看人物之间是什么关系，话里还有哪些意思。提炼这段对话的写法，告诉我怎么用在自己的小说里。|Identify what the characters mean beyond their words. Extract dialogue techniques I can use in my own novel.|人物の関係や言葉の裏にある気持ちを読み取り、自分の小説に生かせる会話の書き方をまとめてください。
人物的选择是怎样引出下一件事的？提炼作者怎样让情节自然发展，少靠巧合。|Trace the effects of character decisions and extract ways to move the plot forward.|人物の選択が次の出来事にどうつながるかを追い、物語を進めるコツをまとめてください。
找出节奏变化的地方，提炼作者怎样用场景、句子长短和信息量控制节奏。|Explain how scene changes, sentence lengths and revelations control pacing.|場面転換や文の長さ、情報量がテンポに与える効果を分析する。
提炼作者怎样通过动作、语气和前后的选择，写出人物性格的变化。|Analyze how actions, tone and decisions reveal character growth.|行動・口調・選択から人物像と変化の描き方を分析する。
选出你想学的对话或情节|Specify the dialogue or plot point to study.|分析したい会話や展開を指定してください
这份 Skill 用自己的话写，分析依据单独列出。|The Skill contains reusable techniques. References are kept separate.|技法は独自の言葉でまとめ、分析の根拠は分けて表示します。
查看提炼结果|View analysis|分析結果を表示
提炼依据|What the analysis found|分析の根拠
修改并保存 Skill|Edit and save Skill|編集して Skill を保存
返回投稿单|Back to submission|投稿に戻る
返回选择|Back to selection|選択に戻る
投稿单|Submission sheet|投稿依頼書
尚未交给 AI|Ready to send|AI に未送信
AI 正在处理|AI is working|AI が処理中
需要你登录|Sign-in required|ログインが必要
需要作者处理|Needs your input|作者の対応待ち
需要浏览器工具|Browser tools required|ブラウザ機能が必要
结果待核实|Unverified result|結果の確認待ち
请重新选稿|Select the manuscript again|原稿を再選択
已到调用上限|Call limit reached|上限に到達
已存草稿|Draft saved|下書き保存済み
已提交|Submitted|投稿済み
审核中|Under review|審査中
待发布|Scheduled|予約済み
已公开|Published|公開済み
后台已有相同稿件|Identical version exists|同じ原稿が登録済み
已分析|Analyzed|分析済み
查看进度|View progress|進行状況を見る
进度来自 {0} 的回执。|Progress is reported by {0}.|{0} の報告に基づく進行状況です。
使用 {0} 继续|Continue with {0}|{0} で再開
切回原来的部署后继续|Switch back to the original deployment to continue.|元の AI に切り替えて再開します
追加 10 次并继续|Allow 10 more calls|10 回追加して再開
登录后继续|Continue after sign-in|ログイン後に再開
暂停后续步骤|Pause after this step|この処理の後に停止
取消未执行的部分|Cancel pending steps|未処理分を取り消す
在 {0} 中登录，再回这里继续。|Sign in through {0}, then return here.|{0} 側でログインし、ここで再開してください。
章节与回执|Chapters & receipts|各話と投稿結果
正在准备下一批|Preparing next batch|次の処理を準備中
计划使用的部署|Bound AI|使用する AI
接收任务|Task inbox|受信した依頼
AI 会先查作者后台，确认哪些章节已经投过。|Your AI will check which chapters are already there first.|AI が投稿済みの話を先に確認します。
让 {0} 核对投稿进度|Ask {0} to check progress|{0} に投稿状況の確認を依頼
等待部署对话接手|Waiting for the deploying chat|起動した AI の受け取り待ち
部署对话正在处理|The deploying AI is working|起動した AI が処理中
上次投稿没有收到完整结果。|The last submission result was incomplete.|前回の投稿結果を取得できませんでした。
当前 AI 只能处理文本，投稿需要能使用浏览器的 AI。|Your AI is text-only. Submissions need an AI with browser access.|投稿にはブラウザを操作できる AI が必要です。
任务已留给 {0}。在部署写作室的对话里说「处理写作室里的投稿」，它会直接读取任务。|Ask {0} in the deploying chat to handle Writing Room submissions. It can read the request directly.|執筆室を起動した {0} に「執筆室の投稿を処理して」と伝えると、依頼を直接読み取れます。
任务会交给部署写作室的 {0} 对话。|Your request will be available in the {0} chat that deployed this app.|執筆室を起動した {0} のチャットに依頼を渡します。
AI 正在核对进度|AI is checking progress|AI が進捗を確認中
交给部署对话|Send to the deploying chat|起動した AI に依頼
已确认进度，等待继续|Progress checked, ready to resume|進捗を確認済み・再開待ち
使用浏览器的 AI 暂不可用|No browser-enabled AI is available.|ブラウザを使える AI に接続できません
本次没有重复投稿。|No duplicates submitted.|重複して投稿していません
更多设置|More options|詳細設定
简介留空时，由 AI 根据正文拟写。|Leave the summary blank to have your AI write it.|空欄の場合は AI が本文から紹介文を作成します。
作者后台使用的书名和笔名|Title and author name on the site|投稿先の作品名とペンネーム
整理中…|Preparing…|準備中…
`)

 const text=(k,...args)=>E(ui(k,...args))
 const item=(id,title,cl='',ic='')=>`<button type="button" id="${id}" class="${cl}">${ic?icon(ic):''}${E(title)}</button>`
 const status={ready:'尚未交给 AI',working:'AI 正在处理',login:'需要你登录',author:'需要作者处理',unsupported:'需要浏览器工具',
  uncertain:'结果待核实',changed:'请重新选稿',limit:'已到调用上限',inbox:'等待部署对话接手',claimed:'部署对话正在处理',recheck:'AI 正在核对进度',verifying:'AI 正在核对进度',checked:'已确认进度，等待继续',error:'需要处理',
  draft:'已存草稿',submitted:'已提交',review:'审核中',scheduled:'待发布',published:'已公开',identical:'后台已有相同稿件',analyzed:'已分析',...globalStates()}
 function globalStates(){return {...states}}
 const actionNames={draft:'只存草稿',submit:'提交投稿',pitch:'起点内投'}
 const labels={zh:'中文网站',ja:'日文网站',en:'英文网站'}
 const names={codex:'Codex',claude:'Claude',antigravity:'反重力',ollama:'Ollama'}
 const suggestions=[
 ['人物对白','看看人物之间是什么关系，话里还有哪些意思。提炼这段对话的写法，告诉我怎么用在自己的小说里。'],
 ['情节推进','人物的选择是怎样引出下一件事的？提炼作者怎样让情节自然发展，少靠巧合。'],
 ['叙事节奏','找出节奏变化的地方，提炼作者怎样用场景、句子长短和信息量控制节奏。'],
 ['人物塑造','提炼作者怎样通过动作、语气和前后的选择，写出人物性格的变化。']]
 const groups=()=>Object.keys(labels).sort((a,b)=>(b===uiLanguage)-(a===uiLanguage))
 const activeJob=state=>['working','queued','pausing','claimed','recheck','verifying'].includes(state)
 const complete=state=>['done','canceled'].includes(state)
 const hash=host=>JSON.stringify([host.host,host.model])
 const pill=(key,picked,t)=>`<button type="button" data-select="${E(key)}" aria-pressed="${picked}">${text(t)}</button>`
 const pick=(nodes,callback)=>nodes.querySelectorAll('[data-select]').forEach(b=>b.onclick=()=>callback(b.dataset.select))
 const safe=(handler)=>async(...args)=>{try{await handler(...args)}catch(err){msg(err.message)}}
 const listHtml=(root,s)=>{root.innerHTML=s;return root}
 const fieldHtml=(key,label,x,length,multi=false)=>`<label>${text(label)}${multi?`<textarea data-field="${key}" rows="3" maxlength="${length}">${E(x)}</textarea>`:`<input data-field="${key}" value="${E(x)}" maxlength="${length}">`}</label>`
 let session=0
 async function open(kind,inject,preset){
  await flush()
  if(!bookId)return
  const run=++session,original=bookId
  const extract=kind==='extract'
  const [home,sites]=await Promise.all([api('home'),extract?[]:api('outboxSites',{language:uiLanguage})])
  if(run!==session||bookId!==original)return
  // A newly refreshed tab can still be attached to the previous desktop process.
  const legacyDirectory=sites.some(site=>site.id==='youdu'&&!site.verifyBrand)
  if(legacyDirectory){
   const first={zh:['qidian','fanqie','qimao','zongheng','ciweimao','xirang','youdu','jjwxc'],ja:['narou','kakuyomu','alphapolis','estar','novelup','pixiv'],en:['royalroad','webnovel','wattpad','scribble','inkitt','freereels']}
   const score=d=>{const rank=first[d.lang]?.indexOf(d.id)??-1;return groups().indexOf(d.lang)*100+(rank<0?90:rank)}
   sites.sort((a,b)=>score(a)-score(b))
   Object.assign(sites.find(s=>s.id==='youdu'),{verifyBrand:true,url:''})
  }
  const host=home.host,label=ui(host.label),local=home.local
  const direct=local&&(extract?home.ready:['codex','claude','antigravity'].includes(host.host))
  const books=home.books.filter(b=>b.cnt)
  const title=ui(extract?'从书里提炼 Skill':'一键投稿')
  const shell=`<section id="dispatchDesk">
   <div class="ob-top">${inject?item('obBack',ui('返回搭配'),'link','layers'):''}<div class="ob-tabs">
    ${pill('new',true,extract?'新建提炼':'新建投稿')}${pill('list',false,'任务进度')}
   </div><span class="ob-host">${icon('chat')}${E(label)}</span></div>
   <div id="obStage"></div></section>`
  if(inject){
   if(!dlg.open||!$('skList')||!inject.alive())return
   $('skList').hidden=true;$('title').textContent=title
   $('skillPicker').insertAdjacentHTML('beforeend',shell)
  }else modal(title,shell,true)
  const root=$('dispatchDesk'),stage=$('obStage')
  const live=()=>root.isConnected&&dlg.open&&session===run&&original===bookId
  const db=new Map(),send=(op,args={})=>api('outbox'+op,{host:hash(host),language:uiLanguage,...args})
  let editing=0,version=0,cap=25,timer,loading=false,view='new',page=0
  let batch=[]
  async function bookData(b){
   if(!db.has(b))db.set(b,await send('Book',{b}))
   return db.get(b)
  }
  const tab=k=>{
   view=k;clearTimeout(timer);version++
   root.querySelectorAll('.ob-tabs button').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.select===(k==='new'?'new':'list'))))
  }
  const schedule=fn=>{
   const old=version
   clearTimeout(timer)
   timer=setTimeout(()=>{if(live()&&old===version)safe(fn)()},1450)
  }
  const shellBack=()=>{
   if(!live())return
   clearTimeout(timer);version++
   if(inject){
    root.remove();$('skList').hidden=false;$('title').textContent=ui('管理与搭配 Skill')
   }
  }
  if(inject)$('obBack').onclick=shellBack
  pick(root.querySelector('.ob-tabs'),k=>safe(k==='list'?()=>historyList(0):editBatch)())
  function newItem(b,prior){
   return {b,range:'all',dest:sites[0]?.id||'',action:'draft',work:'existing',target:'',volume:'',pen:'',intro:'',editor:'',bookRef:'',platform:'',url:'',focus:ui(suggestions[0][1]),...prior}
  }
  const dest=row=>sites.find(x=>x.id===row.dest)||{id:'other',name:row.platform||ui('其他平台'),skill:'author-submission'}
  const displayBook=row=>books.find(x=>x.id===row.b)?.title||''
  function sitePicker(r,commit){
   const node=$('obSites')
   const current=dest(r)
   const shortcuts=sites.filter(x=>x.lang===uiLanguage).slice(0,uiLanguage==='zh'?8:6)
   const nick={qidian:'起点',fanqie:'番茄',qimao:'七猫',zongheng:'纵横',ciweimao:'刺猬猫',xirang:'息壤',youdu:'有毒',jjwxc:'晋江',pixiv:'pixiv'}
   node.innerHTML=`<div class="ob-head"><b>${text('投稿平台')}</b><small>${text(labels[uiLanguage])}</small></div>
    <div id="obFast" lang="${uiLanguage}" role="group" aria-label="${text('常用投稿平台')}">${shortcuts.map(x=>`<button type="button" data-quick-site="${x.id}" title="${E(x.name)}" aria-pressed="${x.id===r.dest}">${E(nick[x.id]||x.name)}</button>`).join('')}</div>
    <button type="button" class="ob-siteChoice" id="obSiteButton" aria-controls="obDrop" aria-expanded="false">
     <span class="ob-sign">${E(current.name.slice(0,1))}</span><b>${E(current.name)}</b><small>${text('全部 {0} 个平台',sites.length)}</small>${icon('chevron')}</button>
    <section id="obDrop" hidden><input id="obSearch" type="search" placeholder="${text('搜索平台名称')}" aria-label="${text('搜索平台名称')}">
    <div class="ob-tabs" id="obRegions"></div><div id="obNames"></div></section>`
   let group='all'
   function paint(){
    const compact=s=>s.normalize('NFKC').toLowerCase().replace(/[\s・_.＋+－-]/g,'')
    const needle=compact(value('obSearch'))
    const found=sites.filter(d=>(group==='all'||group===d.lang)&&compact(d.name+' '+d.id+' '+d.tags).includes(needle))
    $('obRegions').innerHTML=['all',...groups()].map(code=>pill(code,code===group,labels[code]||'全部平台')).join('')
    pick($('obRegions'),code=>{group=code;paint()})
    $('obNames').innerHTML=groups().map(lang=>{
     const rows=found.filter(x=>x.lang===lang)
     return rows.length?'<small>'+text(labels[lang])+'</small><div>'+rows.map(x=>`<button type="button" data-site="${x.id}" aria-pressed="${x.id===r.dest}">${E(x.name)}</button>`).join('')+'</div>':''
    }).join('')+`<button type="button" data-site="other" class="link">${text('没找到？让 AI 查找其他平台')}</button>`
    $('obNames').scrollTop=0
   }
   $('obSiteButton').onclick=()=>{
    const box=$('obDrop');box.hidden=!box.hidden
    $('obSiteButton').setAttribute('aria-expanded',String(!box.hidden))
    if(!box.hidden){paint();$('obSearch').focus({preventScroll:true})}
   }
   $('obSearch').oninput=paint
   function selectSite(id,quick){
    if(!id)return
    if(id!==r.dest){
     r.dest=id
     // IDs and editor references from another site must not travel with the text.
     r.bookRef='';r.editor=''
     if(id!=='qidian'&&r.action==='pitch')r.action='draft'
    }
    commit()
    const focus=quick?$('obFast').querySelector('[aria-pressed=true]'):$('obSiteButton')
    focus?.focus({preventScroll:true})
   }
   $('obNames').onclick=e=>selectSite(e.target.closest('[data-site]')?.dataset.site,false)
   $('obFast').onclick=e=>selectSite(e.target.closest('[data-quick-site]')?.dataset.quickSite,true)
   $('obDrop').onkeydown=e=>{
    if(e.key!=='Escape')return
    e.preventDefault(); e.stopPropagation()
    $('obDrop').hidden=true;$('obSiteButton').setAttribute('aria-expanded','false');$('obSiteButton').focus({preventScroll:true})
   }
  }
  function formFields(el,r){
   el.querySelectorAll('[data-field]').forEach(f=>f.oninput=()=>{
    r[f.dataset.field]=f.value
    updateSummary()
   })
  }
  function posting(r){
   const controls=$('obPost')
   const current=dest(r)
   controls.innerHTML=`${r.dest==='other'?fieldHtml('platform','平台名称',r.platform,64)+fieldHtml('url','平台的 HTTPS 官网地址（可选）',r.url,375):''}
    ${current.verifyBrand?`<small role="status" id="obVerifyBrand">${text('由 AI 先核实「有毒小说」的作者入口。只找到息壤时，任务会停下。')}</small>`:''}
    <div class="ob-head"><b>${text('投稿方式')}</b></div>
    <div class="ob-tabs" id="obMethod">${['draft','submit',...(r.dest==='qidian'?['pitch']:[])].map(k=>pill(k,r.action===k,actionNames[k])).join('')}</div>
    ${r.action==='pitch'?'':`<div class="ob-tabs" id="obWork">${pill('existing',r.work==='existing','已建作品')}${pill('new',r.work==='new','新建作品')}</div>`}
    <details ${r.action==='pitch'||r.more?'open':''} id="obMetadata"><summary>${text('站点资料')} · ${E(r.target||displayBook(r))}</summary>
     <div class="ob-fields">${fieldHtml('target','投稿书名',r.target,120)+fieldHtml('pen','笔名（可选）',r.pen,80)+
      (r.action==='pitch'?fieldHtml('editor','编辑名（可选）',r.editor,70):fieldHtml('volume','分卷名（可选）',r.volume,90)+
      (r.work==='existing'?fieldHtml('bookRef','作品编号（可选）',r.bookRef,125):''))}</div>
      ${fieldHtml('intro','作品简介',r.intro,2800,true)}<small>${text('简介留空时，由 AI 根据正文拟写。')}</small>
    </details><details id="obRules"><summary>${text('查看随任务发送的规则')} · ${E(current.skill)}</summary><pre></pre></details>`
   controls.querySelector('[data-field=target]').placeholder=displayBook(r)
   $('obMetadata').ontoggle=e=>{if(e.target.isConnected)r.more=e.target.open}
   pick($('obMethod'),k=>{r.action=k;posting(r)})
   if($('obWork'))pick($('obWork'),k=>{r.work=k;posting(r)})
   $('obRules').ontoggle=safe(async e=>{
    const d=e.target
    if(d.open&&!d.querySelector('pre').textContent)d.querySelector('pre').textContent=await send('Rules',{skill:current.skill})
   })
   formFields(controls,r);updateSummary()
  }
  function reading(r){
   const controls=$('obPost')
   controls.innerHTML=`<div class="ob-head"><b>${text('想学哪种写法？')}</b></div>
    <div id="obFocus">${suggestions.map(([t,v],i)=>pill(i,r.focus===ui(v),t)).join('')}</div>
    <textarea rows="5" maxlength="380" id="obQuestion" aria-label="${text('想学哪种写法？')}" placeholder="${text('例如，这场争吵没有一句狠话，为什么读着这么紧张？')}">${E(r.focus)}</textarea>
    <small>${text('这份 Skill 用自己的话写，分析依据单独列出。')}</small>`
   pick($('obFocus'),i=>{r.focus=ui(suggestions[+i][1]);reading(r)})
   $('obQuestion').oninput=e=>{
    r.focus=e.target.value
    $('obFocus').querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(ui(suggestions[+b.dataset.select][1])===r.focus)))
    updateSummary()
   }
   updateSummary()
  }

  function updateSummary(){
   if(!live()||view!=='new'||!$('obSend'))return
   const sendLabel=extract?'交给 {0} 提炼':batch.some(r=>r.action!=='draft')?'交给 {0} 投稿':'交给 {0} 存草稿'
   $('obSend').textContent=direct?ui(sendLabel,label):ui(local?'AI 部署':'传回电脑')
   $('obSend').disabled=loading||!batch.length||batch.some(x=>!x.numbers?.length||(extract?!x.focus.trim():x.dest==='other'&&!x.platform.trim()))
   if($('obLater'))$('obLater').disabled=$('obSend').disabled
   const rail=$('obRail')
   if(rail){
    rail.innerHTML=batch.map((x,i)=>`<button type="button" data-index="${i}" aria-pressed="${i===editing}">
      <strong>${i+1} · ${E(displayBook(x))}</strong>
      <span>${E(dest(x).name)} · ${text(actionNames[x.action])}</span>
      <small>${E(x.numbers?.length?chapterPicker.compact(x.numbers):ui('尚未选择章节'))}</small></button>`).join('')
    rail.querySelectorAll('button').forEach(b=>b.onclick=safe(()=>{editing=+b.dataset.index;return editBatch()}))
   }
   $('obCount').textContent=extract?ui('参考作品')+' · '+displayBook(batch[0]):
    ui('已选 {0} 项 · 合计 {1} 章',batch.length,batch.reduce((s,x)=>s+(x.numbers?.length||0),0))
  }
  async function editBatch(){
   if(!live()||loading)return
   tab('new')
   const token=version
   if(!books.length){
    stage.innerHTML=`<div class="ob-quiet">${text('书架还没有正文，先导入一本书。')}${btn('import','上传稿件','minor','','upload')}</div>`
    return
   }
   if(!batch.length)batch.push(newItem(books.some(b=>b.id===original)?original:books[0].id))
   const row=batch[editing]
   stage.innerHTML='<p class="mut">'+text('整理中…')+'</p>'
   const data=await bookData(row.b)
   if(!live()||version!==token)return
   row.rev=data.rev
   stage.innerHTML=`<div class="ob-content ${extract?'ob-reading':''}">
    ${extract?'':`<div class="ob-rail">
     <div id="obRail"></div>
     ${item('obAdd',ui('添加一本书'),'minor','plus')}
     ${item('obDuplicate',ui('再投一个平台'),'link','copy')}
    </div>`}
    <section class="ob-pane"><div class="ob-head"><b>${text(extract?'参考作品':'选择书稿')}</b>${batch.length>1?item('obDelete',ui('移除这项'),'link'):''}</div>
     <select id="obBook" aria-label="${text('选择书稿')}">${books.map(b=>`<option value="${b.id}" ${b.id===row.b?'selected':''}>${E(b.title)} · ${text('共 {0} 章',b.cnt)}</option>`).join('')}</select>
     <div id="obRange"></div>
    </section>
    <section class="ob-pane">${extract?'':'<div id="obSites"></div>'}<div id="obPost"></div></section>
    </div>
    <small class="ob-help">${extract?text('从书架里选一本参考作品，指定想学的写法。'):text(!local?'电脑收到后，点击交给 AI 执行。':!direct?'当前 AI 只能处理文本，投稿需要能使用浏览器的 AI。':home.ready?'由 {0} 查找作者后台并操作。需要登录时，回到该 AI 继续。':'任务会交给部署写作室的 {0} 对话。',label)}</small>
    <div class="ob-foot"><b id="obCount"></b>${direct&&!extract?item('obLater',ui('只放入队列'),'link'):''}${item('obSend',ui('整理中…'),'primary')}</div>`
   $('obBook').onchange=safe(e=>{
    batch[editing]=newItem(+e.target.value,{dest:row.dest,pen:row.pen,action:row.action,focus:row.focus})
    return editBatch()
   })
   if(!extract){
    const addRow=safe(async dupe=>{
     if(batch.length>=40)return
     const next=dupe?row.b:(books.find(b=>!batch.some(x=>x.b===b.id))||books[0]).id
     const x=newItem(next,dupe?{...row,dest:sites.find(s=>!batch.some(x=>x.b===row.b&&x.dest===s.id))?.id||'other',action:'draft',pen:'',bookRef:'',editor:''}:{})
     editing=batch.push(x)-1
     await editBatch()
     $('obRail')?.lastElementChild?.scrollIntoView({block:'nearest'})
    })
    $('obAdd').onclick=()=>addRow(false)
    $('obDuplicate').onclick=()=>addRow(true)
    if($('obDelete'))$('obDelete').onclick=safe(()=>{batch.splice(editing,1);editing=Math.min(editing,batch.length-1);return editBatch()})
    const setup=()=>{sitePicker(row,setup);posting(row)}
    setup()
   }else reading(row)
   chapterPicker.mount($('obRange'),data.chapters,row.b===original?C?.n:null,row.range,(ns,snapshot)=>{
    row.range=snapshot;row.numbers=ns;updateSummary()
   })
   const submit=safe(async runNow=>{
    if(loading)return
    if(batch.some(x=>!x.numbers?.length))return msg('请检查所选章节范围')
    const requests=batch.map(({range,numbers,more,...x})=>({...x,chapters:chapterPicker.compact(numbers),
     work:x.action==='pitch'?'new':x.work,editor:x.action==='pitch'?x.editor:'',bookRef:x.work==='existing'?x.bookRef:''}))
    if(legacyDirectory&&!extract)for(const x of requests)if(x.dest==='youdu'){
     // Ask the host to look up the exact platform instead of passing a retired link.
     Object.assign(x,{dest:'other',platform:'有毒小说（仅限有毒小说作者入口，不可改投息壤）',url:''})
    }
    loading=true;root.inert=true
    try{
     const created=await send('Create',{kind,requests,cap,send:runNow})
     batch=[];editing=0
     if(!live())return
     if(created.length===1)await showTask(created[0].id)
     else await historyList(0)
    }finally{loading=false;root.inert=false;updateSummary()}
   })
   $('obSend').onclick=()=>local&&!direct?acts.deployment():submit(direct)
   if($('obLater'))$('obLater').onclick=()=>submit(false)
  }
  async function historyList(offset=0,quiet=false){
   if(!live())return
   tab('list')
   const token=version
   page=offset
   if(!quiet)stage.innerHTML='<p class="mut">'+text('整理中…')+'</p>'
   const jobs=await send('List',{kind,offset})
   if(!live()||token!==version)return
   const html=jobs.length?jobs.map(j=>`<button class="ob-history" data-id="${j.id}">
     <div><strong>${E(j.title)}</strong><small>${E(j.name)}${j.action?' · '+text(actionNames[j.action]):''} · ${E(j.scope)}</small></div>
     <span class="ob-state" data-state="${j.state}">${text(status[j.state])} · ${j.done}/${j.goal}</span>
     ${icon('chevron')}</button>`).join(''):`<p class="ob-quiet">${text('还没有任务')}</p>`
   if(stage.dataset.history!==html||!quiet){
    stage.dataset.history=html
    stage.innerHTML=html+'<div class="row end">'+(offset?item('obPrev',ui('上一页'),'minor'):'')+(jobs.length===100?item('obNext',ui('下一页'),'minor'):'')+'</div>'
    for(const b of stage.querySelectorAll('[data-id]'))b.onclick=safe(()=>showTask(+b.dataset.id))
    if($('obPrev'))$('obPrev').onclick=safe(()=>historyList(offset-100))
    if($('obNext'))$('obNext').onclick=safe(()=>historyList(offset+100))
   }
   if(jobs.some(j=>activeJob(j.state)||j.state==='inbox'))schedule(()=>historyList(offset,true))
  }

  async function showTask(id,offset=0,quiet=false){
   if(!live())return
   tab('record')
   const token=version
   const q=await send('View',{id,offset})
   if(!live()||version!==token)return
   const busy=activeJob(q.state),done=complete(q.state),ready=!done&&!busy
   const waiting=q.state==='uncertain',chat=q.state==='inbox'
   const originalHost=hash(q)===hash(host)
   const approved=originalHost&&local
   const explain=q.state==='login'?ui('在 {0} 中登录，再回这里继续。',label):chat&&local?ui('任务已留给 {0}。在部署写作室的对话里说「处理写作室里的投稿」，它会直接读取任务。',label):waiting&&!extract?ui('AI 会先查作者后台，确认哪些章节已经投过。'):''
   const resume=q.state==='login'?'登录后继续':q.calls>=q.cap?'从此步继续':waiting?'让 {0} 核对投稿进度':
    ready&&q.state==='ready'?(extract?'交给 {0} 提炼':q.action==='draft'?'交给 {0} 存草稿':'交给 {0} 投稿'):'使用 {0} 继续'
   const canResume=ready&&q.state!=='changed'&&approved&&!chat
   const result=extract&&q.result?.text?`<article class="ob-skill"><h3>${E(q.result.title)}</h3><p>${E(q.result.description)}</p>
    <details><summary>${text('提炼依据')}</summary><p>${E(q.result.observations)}</p></details><pre>${E(q.result.text)}</pre>
    ${inject&&q.state==='done'?item('obEditResult',ui('修改并保存 Skill'),'primary','pen'):''}</article>`:''
   const stateKey=[q.id,q.state,q.calls,q.done,q.msg,offset].join('-')
   if(quiet&&stateKey===stage.dataset.key){if(busy||chat)schedule(()=>showTask(id,offset,true));return}
   stage.dataset.key=stateKey
   stage.innerHTML=`<div class="ob-top">${item('obReturn','‹ '+ui('任务进度'),'link')}<small>${text('计划使用的部署')} · ${text(names[q.host]||q.host)} ${E(q.model)}</small></div>
    <div class="ob-record"><div class="ob-head"><h3>${E(q.target||q.title)}</h3>
     <span data-state="${q.state}" class="ob-state">${text(status[q.state])} · ${q.done}/${q.goal}</span></div>
    <p>${E(q.name)}${q.action?' · '+text(actionNames[q.action]):''} · ${E(q.scope)}</p>
    <progress max="${q.goal}" value="${q.done}"></progress>
    ${!extract&&q.done?'<small>'+text('进度来自 {0} 的回执。',ui(names[q.host]||q.host))+'</small>':''}
    ${q.msg?'<p class="ob-msg">'+text(q.msg)+'</p>':''}
    ${explain?'<p>'+E(explain)+'</p>':''}
    ${!originalHost&&ready?'<small>'+text('切回原来的部署后继续')+'</small>':''}
    <div class="ob-commands">${local&&['working','queued'].includes(q.state)?item('obPause',ui('暂停后续步骤'),'minor'):''}
     ${canResume&&direct?item('obResume',ui(resume,label),'primary','send'):''}
     ${ready&&local?item('obCancel',ui('取消未执行的部分'),'link'):''}
    </div>
    </div>${result}
    <details class="ob-parts" ${extract?'':'open'}><summary>${text('章节与回执')}</summary>
    ${q.items.map(r=>`<section><div><b>${r.n}　${E(r.title)}</b> <small>${r.stage?text(status[r.stage]):'—'}</small></div>${r.evidence?'<p>'+E(r.evidence)+'</p>':''}
     ${r.url?'<small>'+E(r.url)+'</small>':''}</section>`).join('')}
     <div class="row end">${offset?item('obPrev',ui('上一页'),'minor'):''}${q.goal>offset+100?item('obNext',ui('下一页'),'minor'):''}</div></details>`
   const bind=(key,cb)=>{const el=$(key);if(el)el.onclick=safe(async()=>{el.disabled=true;try{await cb()}finally{el.disabled=false}})}
   bind('obReturn',()=>historyList(page))
   bind('obPrev',()=>showTask(id,offset-100))
   bind('obNext',()=>showTask(id,offset+100))
   const control=async action=>{await send('Control',{id,action,extra:10});if(live()&&version===token)await showTask(id,offset)}
   bind('obPause',()=>control('pause'));bind('obCancel',()=>control('cancel'));bind('obResume',()=>control('send'))
   bind('obEditResult',()=>{
    if(!inject?.alive())return
    shellBack();inject.use({title:q.result.title,description:q.result.description,text:q.result.text,language:q.language})
   })
   if(busy||chat)schedule(()=>showTask(id,offset,true))
  }
  const pending=(await send('List',{kind})).some(j=>!complete(j.state))
  if(!live())return
  if(preset){
   const range=preset.range==='all'?'all':{mode:'custom',text:preset.range}
   if(!extract&&!sites.some(site=>site.id===preset.site))throw Error(ui('请选择投稿平台'))
   batch.push(newItem(original,{range,...(extract?{focus:preset.focus}:{dest:preset.site})}))
  }else if(pending){await historyList();return}
  await editBatch()
 }
 acts.publish=()=>open('publish')
 function badge(counts){
  const tag=$('outboxCount')
  if(!tag||!counts)return
  tag.hidden=!(counts.waiting||counts.live)
  tag.textContent=counts.waiting?(counts.waiting>99?'99+':counts.waiting):'…'
 }
 window.craftStudio={prepare:p=>open(p.action,null,p),open:inject=>open('extract',inject),badge}
 setTimeout(async()=>{try{if(key&&B&&!offline)badge(await api('outboxBrief'))}catch{}},1200)
})()
