'use strict';
(()=>{
 addWords(`
本书或技能已保存。请在电脑上检查客户端联动，未能完全同步到 {0}。|Saved, but sync to {0} was incomplete. Check Client sync on your computer.|保存しましたが、{0} への同期に問題があります。パソコンで連携を確認してください。
返回技能搭配|Back to skills|スキル選択に戻る
跟随本书的客户端|Clients following this book|この作品と連携するクライアント
仅对写作室生效|Writing Room only|執筆室のみ
正在跟随《{0}》 · {1}|Following “{0}” · {1}|『{0}』に連携中 · {1}
已暂停 {0} 个原件，已同步 {1} 个副本|{0} originals paused · {1} synced copies|元のスキル {0} 件を停止中、コピー {1} 件を同期
预览联动|Preview sync|連携をプレビュー
重新预览|Review changes|変更を確認
解除并恢复|Unlink and restore|連携解除・復元
请核对文件或重新预览|Check files or preview again|ファイルを確認するか再プレビューしてください
只想让写作室用选中的技能，保存搭配就够了。要让客户端单独开的新聊天也跟随这本书，请先预览。|Saving your selection is enough for tasks in Writing Room. Preview a link to use this book’s skills in new chats outside the app.|執筆室のタスクには選択の保存だけで十分です。外部の新しいチャットでも使う場合は、連携をプレビューしてください。
一个客户端只跟随一本书。联动不切换当前写作模型。|Each client follows one book. Sync does not switch your writing model.|各クライアントと連携できるのは 1 作品です。執筆モデルは切り替わりません。
仅列出该客户端个人目录中的已识别写作技能。共享、项目、插件及其他工具不改动。|Only recognized writing skills in this personal directory are managed. Shared, project and plugin skills and other tools stay unchanged.|この個人フォルダー内の認識済み執筆スキルのみが対象です。共有、プロジェクト、プラグイン、その他のツールは変更されません。
此电脑未检测到命令行程序。仅可同步目录，无法确认客户端加载。|CLI not detected on this computer. Only folder sync is available. Loading is unverified.|このパソコンでは CLI が見つかりません。フォルダーのみ同期可能で、読み込みは未確認です。
将从《{0}》改为跟随《{1}》|Switch from “{0}” to “{1}”|『{0}』から『{1}』に変更
联动会影响此客户端其他聊天。电脑或配对手机更改并保存本书搭配、编辑已选技能或全局停用后，客户端目录会跟着更新。|This affects other chats in this client. Saving changes to this book’s selection on this PC or a paired phone, editing a selected skill or globally disabling it will update the folder.|このクライアントの別の会話にも影響します。パソコンやペアリング済みの携帯で構成の変更を保存したとき、選択したスキルを編集・全体停止したときに同期します。
暂停会在原目录内改名保留 SKILL.md。副本仅含文本，不复制脚本或附件。未再选用的同步副本将撤回。|Paused SKILL.md files are kept under another name. Copies contain text only, without scripts or attachments. Deselected copies are withdrawn.|停止時は SKILL.md の名前を変えて元の場所に保持します。テキストのみコピーし、スクリプトや添付ファイルは含めません。選択を外したコピーは取り消します。
保留或恢复原件|Keep or reactivate|維持・再開
暂停原件|Pause originals|元のスキルを停止
同步文字副本|Sync text copies|テキストのコピーを同期
撤回旧副本|Withdraw old copies|以前のコピーを取り消す
仅在写作室内可用|Available in Writing Room only|執筆室のみで使用可能
停用或缺少语言版本|Disabled or unavailable in this language|停止中または言語版なし
未选中任何可同步技能，列表里的原件都会暂停。|No skills to sync. All listed originals will be paused.|同期できるスキルがありません。表示された元のスキルはすべて停止します。
客户端文件变动 {0} 项|{0} file changes|ファイル変更 {0} 件
确认联动本书|Link this book|この作品と連携
已更新客户端目录。请新开对话，必要时重启客户端。|Client folder updated. Start a new chat or restart the client if needed.|フォルダーを更新しました。新しい会話を開始し、必要ならクライアントを再起動してください。
恢复《{0}》联动前的原件并撤回未改动的同步副本？本书搭配会保留。|Restore the originals and remove unmodified synced copies for “{0}”? Your book selection will stay.|『{0}』の元のファイルを復元し、未変更のコピーを取り消しますか？ 作品の構成は保持します。
确认解除|Confirm unlink|解除する
已解除联动并还原客户端目录|Unlinked and restored the client folder|連携を解除し、フォルダーを復元しました
客户端 Skill 已被其他程序修改，未覆盖。请检查冲突后重试|Files changed outside the app. Resolve the conflict and retry.|外部での変更が見つかりました。競合を解消してから再試行してください。
请先备份冲突文件。若改过 wr-link 副本，可将副本移到技能目录外再恢复。|Back up the conflicting file. If you edited a wr-link copy, move it outside the skills folder before restoring.|競合ファイルをバックアップし、変更した wr-link のコピーはスキルフォルダー外に移してから復元してください。
联动预览已变化，请重新核对|The preview has changed. Review again.|プレビューが変わりました。再度確認してください。
技能目录有重定向或文件冲突，未进行同步|A redirected path or file conflict blocked sync.|転送先またはファイル競合のため同期しませんでした。
客户端联动记录异常，请检查本地记录|Unable to read the local sync record.|ローカルの連携記録を確認してください。
客户端同步失败，未应用本次联动|Client sync failed. No changes applied.|同期に失敗し、変更は適用されませんでした。
`)
 const directories={codex:'~/.codex/skills',claude:'~/.claude/skills',antigravity:'~/.gemini/config/skills'}
 const tr=(name,...args)=>E(ui(name,...args))
 const locale=lang=>({en:'English',ja:'日本語',zh:'中文'})[lang]
 const back=()=>btn('skills','返回技能搭配','link')
 const list=(name,items,rows,source)=>items.length?'<section class="linkSection"><b>'+tr(name)+' · '+items.length+
  '</b><div>'+items.map(key=>{
   const item=rows.get(source?source+'/'+key:key)
   return '<span>'+(item?'<small>'+E(item.label)+' · '+locale(item.language)+'</small>':'')+'<code>'+E(skillDisplayKey(key))+'</code></span>'
  }).join('')+'</div></section>':''
 acts.nativeSkillSync=async(preview)=>{
  if(!H.local||!B)return
  const rows=new Map(($('skillPicker')?.state?.catalog||[]).map(x=>[x.key,x]))
  const b=bookId,language=ui.lang,bookTitle=B.title
  modal('客户端联动','<div id="skillLinks" class="stack" aria-live="polite">'+tr('正在读取可用技能…')+'</div>')
  const root=$('skillLinks'),here=()=>dlg.open&&root.isConnected&&bookId===b&&ui.lang===language
  let clients,links
  const get=host=>clients.find(c=>c.host===host),bound=host=>links.find(x=>x.host===host)
  async function run(fn){
   if(!here()||root.inert)return
   root.inert=true
   try{await fn()}catch(e){
    if(here()){
     if(!root.querySelector('button'))root.innerHTML=back()
     if(e.message.includes('客户端 Skill 已被其他程序修改'))e.message+=' · '+ui('请先备份冲突文件。若改过 wr-link 副本，可将副本移到技能目录外再恢复。')
     msg(e.message.split(' · ').map(x=>ui(x)).join(' · '))
    }
   }finally{root.inert=false}
  }
  const heading=c=>'<div class="linkHead"><b>'+tr(c.label)+'</b><small>'+tr(c.ready?'已找到客户端':'未找到客户端')+'</small></div><code>'+directories[c.host]+'</code>'
  function overview(){
   if(!here())return
   root.innerHTML='<div class="linkLead"><b>'+E(bookTitle)+' · '+locale(language)+'</b><small>'+tr('只想让写作室用选中的技能，保存搭配就够了。要让客户端单独开的新聊天也跟随这本书，请先预览。')+'</small></div>'+
    clients.map(c=>{
     const x=bound(c.host)
     return '<section class="box linkCard" data-client="'+c.host+'">'+heading(c)+
       '<div class="linkRow"><div>'+(x?'<b>'+tr('正在跟随《{0}》 · {1}',x.title||'#'+x.book,locale(x.lang))+'</b><small>'+tr('已暂停 {0} 个原件，已同步 {1} 个副本',x.paused,x.copies)+'</small>':'<span class="mut">'+tr('仅对写作室生效')+'</span>')+
       (x?.problem?'<strong>'+tr('请核对文件或重新预览')+'</strong>':'')+'</div><div class="row">'+
       (x?'<button data-restore="'+c.host+'">'+tr('解除并恢复')+'</button>':'')+
       '<button class="minor" data-plan="'+c.host+'">'+tr(x?'重新预览':'预览联动')+'</button></div></div></section>'
    }).join('')+'<small class="mut">'+tr('一个客户端只跟随一本书。联动不切换当前写作模型。')+'</small><div>'+back()+'</div>'
   $('panel').scrollTop=0
  }
  const cancel='<button data-link-back>'+tr('取消')+'</button>'
  async function show(host,restore){
   const c=get(host),x=bound(host),before=x?.title||'#'+x?.book
   const params={b,client:host,language}
   const plan=restore?null:await api('skillLinkPlan',params)
   if(!here())return
   $('panel').querySelector('.notice')?.remove()
   root.innerHTML='<div class="box linkCard">'+heading(c)+'<b>'+(restore?tr('恢复《{0}》联动前的原件并撤回未改动的同步副本？本书搭配会保留。',before):
     (x&&x.book!==b?tr('将从《{0}》改为跟随《{1}》',before,bookTitle):E(bookTitle))+' · '+locale(language))+'</b></div>'+
    (restore?'':(c.ready?'':'<strong>'+tr('此电脑未检测到命令行程序。仅可同步目录，无法确认客户端加载。')+'</strong>')+
     '<small>'+tr('仅列出该客户端个人目录中的已识别写作技能。共享、项目、插件及其他工具不改动。')+'</small>'+
     list('保留或恢复原件',plan.keep,rows,c.label)+list('暂停原件',plan.pause,rows,c.label)+list('同步文字副本',plan.mirrors,rows)+list('撤回旧副本',plan.withdraw,rows)+
     list('仅在写作室内可用',plan.skip,rows)+list('停用或缺少语言版本',plan.disabled,rows)+
     (plan.pause.length&&!plan.keep.length&&!plan.mirrors.length?'<strong>'+tr('未选中任何可同步技能，列表里的原件都会暂停。')+'</strong>':'')+
     '<small>'+tr('暂停会在原目录内改名保留 SKILL.md。副本仅含文本，不复制脚本或附件。未再选用的同步副本将撤回。')+'</small>'+
     '<div class="linkLead">'+tr('联动会影响此客户端其他聊天。电脑或配对手机更改并保存本书搭配、编辑已选技能或全局停用后，客户端目录会跟着更新。')+'</div>')+
     '<div class="linkRow"><b>'+(restore?'':tr('客户端文件变动 {0} 项',plan.changes))+'</b><div class="row">'+cancel+
     '<button id="linkConfirm" class="primary">'+tr(restore?'确认解除':'确认联动本书')+'</button></div></div>'
   $('panel').scrollTop=0
   $('linkConfirm').onclick=()=>run(async()=>{
    if(restore)await api('skillLinkRestore',{client:host,book:x.book})
    else await api('skillLinkApply',{...params,token:plan.token,confirm:true})
    links=await api('skillLinks')
    overview()
    if(here())msg(restore?'已解除联动并还原客户端目录':'已更新客户端目录。请新开对话，必要时重启客户端。')
   })
  }
  root.onclick=e=>{
   const el=e.target.closest('button')
   if(!el||!here())return
   if(el.hasAttribute('data-link-back'))overview()
   if(el.dataset.plan)run(()=>show(el.dataset.plan,false))
   if(el.dataset.restore)run(()=>show(el.dataset.restore,true))
  }
  await run(async()=>{
   const [state,data]=await Promise.all([api('deployment'),api('skillLinks')])
   clients=state.choices.filter(c=>Object.hasOwn(directories,c.host)).sort((a,z)=>Number(z.host===H.host.host)-Number(a.host===H.host.host))
   links=data
   overview()
   if(preview===H.host.host&&get(preview))await show(preview,false)
  })
 }
})()
