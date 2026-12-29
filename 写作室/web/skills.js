'use strict';
(()=>{
 addWords(`
逐段审改|Paragraph review|段落ごとに推敲
MAX 公开 Skill|MAX’s public skills|MAX 公開スキル
搜名称或编号|Name or ID|名前・番号
已选 {0} 字。过长时保留首尾。|{0} characters. Long skills keep the start and end.|全{0}文字。長い場合は冒頭と末尾を残します。
最多选 6 个，保存后用于本书。|Choose up to 6 and save for this book.|6件まで選んで、この作品に保存できます。
自建和外部 Skill 仍有字数限制。|Personal and external skills have a separate length limit.|自作・外部スキルには別途文字数制限があります。
只看当前语言的公开 Skill|Show public skills in the current language|現在の言語の公開スキルだけを表示
查看所有来源|Show all sources|すべての入手元を表示
纯 4C 中档直写与去 AI 味重修|4C Medium · Draft and revise|純4C中位・執筆と脱AI臭改稿
从头写新章，或按整段对白和情节重修旧稿，检查人物反应、场景衔接和结局。沿用当前部署。|Draft or rework whole passages. Check dialogue, character reactions, scene changes and endings. Uses your current AI.|新規執筆や段落単位の改稿で、会話や人物の反応、場面のつながり、結末を点検します。現在のAIを使います。
4C 直写|4C drafting|4Cで執筆
公开版 · {0}|Public · {0}|公開版・{0}
已选 {0} 字。先放正文和批注，空间不足时会缩短 Skill，保留开头和末尾的规则。|{0} characters selected. Drafts and notes come first. When space is tight, bundled skills keep their opening and closing rules.|選択中は {0} 文字。原稿と注釈を優先し、容量が足りないときは同梱スキルの冒頭と末尾を残します。
管理与搭配 Skill|Manage skills|スキル管理と選択
让 AI 搭配|Let AI choose|AI に選んでもらう
根据本书设定、正文片段和批注补充搭配，保留你选过的 Skill。|Use book settings, an excerpt and comments to add Skills without removing your own picks.|作品の設定・本文の一部・注釈から、選択済みの Skill を残して組み合わせを提案します。
AI 正在为这本书挑选 Skill…|AI is choosing Skills for this book…|この作品に合う Skill を選んでいます…
已补充 {0} 项，保存后用于本书。|Added {0}. Save to use in this book.|{0} 件追加しました。保存するとこの作品に適用されます。
没有适合补充的写作 Skill，已保留你的搭配。|No further Skills needed. Your selection is unchanged.|追加に適した Skill はありません。選択はそのままです。
AI 返回的内容不完整，已保留原有设置。|The AI reply was incomplete. Your settings are unchanged.|AI の回答が不完全なため、元の設定を維持しました。
一句话写出你想要的效果|Describe what you want in one sentence|希望する書き方を一言で
比如，两个人吵架时，用动作和潜台词写出火气。|For example, show anger in a quarrel through gestures and subtext.|例：口論の怒りを、しぐさと言葉の裏ににじませる。
让 AI 起草 Skill|Draft with AI|AI に下書きを依頼
正在起草…|Drafting…|作成中…
已生成草稿，可以直接修改或保存。|Draft ready. Edit or save it below.|下書きができました。編集または保存できます。
已有正文，保留你的内容。|Existing text kept.|入力済みの本文を残しました。
新增 Skill|Add skill|スキルを追加
保存并用于本书|Save & use in this book|保存してこの作品に適用
也会保存当前试选的搭配。|Also saves your current selection.|仮選択中の構成も保存します。
已保存并用于本书。下一次任务生效。|Saved for this book’s next task.|保存しました。次のタスクから適用されます。
技能已存入库，搭配未保存。请重新核对本书。|Skill saved to the library. Review the book before applying.|スキルは保存済みです。作品の設定を再確認してください。
当前部署 · {0}|Current host · {0}|使用中 · {0}
本书任务|Book tasks|作品のタスク
客户端目录已同步 {0} 项 · {1}|{0} synced to client folder · {1}|クライアントに {0} 件同期済み · {1}
有 {0} 项未启用|{0} inactive|無効 {0} 件
联动需核对|Review sync|連携を確認
预览同步到 {0}|Preview sync to {0}|{0} への同期を確認
查看同步|Sync details|同期の詳細
正在跟随另一本书|Following another book|別の作品と連携中
客户端联动|Client sync|クライアント連携
本书搭配有改动。请先保存搭配，再打开客户端联动。|Save the changes to this book’s skills before opening client sync.|この作品のスキル構成を保存してからクライアント連携を開いてください。
反重力 CLI|Antigravity CLI|Antigravity CLI
「MAX 公开 Skill」只显示随软件发布的版本。本机扫描和自建的 Skill 不随软件发布。|MAX’s public skills shows only the releases bundled with the app. Skills found or created locally stay out of the download.|「MAX 公開スキル」には同梱版のみ表示されます。端末で見つかったスキルや自作スキルは配布されません。
可选择电脑上的写作 Skill。点「MAX 公开 Skill」只看随软件发布的版本。|Select writing skills from your computer. MAX’s public skills shows only bundled editions.|パソコン上のスキルを選べます。「MAX 公開スキル」には同梱版のみ表示されます。
保存本书搭配时也将同步到 {0}。|Saving this book’s skills also syncs them to {0}.|この作品のスキル構成を保存すると {0} にも同期されます。
已开启联动的客户端也会跟随调整。|Linked clients will also be updated.|連携中のクライアントにも変更が反映されます。
未改动时保留原选择。|Unchanged selections are kept.|変更しない限り元の選択を保持します。
可选，留空自动填写|Optional, filled automatically|省略時は自動入力
自动生成|Automatic|自動生成
保存时以上方字段为准。|The fields above take precedence when saved.|保存時は上の入力欄が優先されます。
清空本书|Clear book skills|この作品から全て外す
全部 Skill|All skills|すべてのスキル
全局已停用|Disabled globally|全作品で無効
全局停用 {0} 项|Disabled globally · {0}|全作品で無効・{0}件
本书选用|Use in book|この作品で使う
更换|Replace|入れ替え
换成此项|Use instead|これに変更
取消更换|Cancel replacement|入れ替えを中止
请选择要替换「{0}」的技能。|Choose a replacement for “{0}”.|「{0}」の代わりに使うスキルを選んでください。
已更换，保存搭配后生效。|Replaced. Save to apply.|入れ替えました。保存すると反映されます。
编辑 Skill|Edit skill|スキルを編集
另存副本|Save a copy|複製して保存
添加语言版|Add language|別の言語版を追加
全局停用|Disable globally|全作品で無効化
全局恢复|Enable globally|全作品で有効化
确认停用|Disable|無効にする
确认恢复|Enable|有効にする
暂不更改|Cancel|キャンセル
在写作室所有书中停用「{0}」的全部来源和语言版？已保存的搭配会保留。|Disable “{0}” across all sources, languages and books in Writing Room? Saved selections will be kept.|執筆室の全作品で「{0}」のすべての入手元と言語版を無効にしますか？保存した組み合わせは残ります。
在写作室所有书中恢复「{0}」的全部来源和语言版？已选用它的书会重新使用它。|Enable “{0}” for all sources and languages? Books that selected it will use it again in Writing Room.|執筆室で「{0}」のすべての入手元と言語版を有効にしますか？選択済みの作品で再び使われます。
「{0}」已在写作室全局停用。|“{0}” is disabled throughout Writing Room.|執筆室の全作品で「{0}」を無効にしました。
「{0}」已在写作室全局恢复。|“{0}” is enabled throughout Writing Room.|執筆室の全作品で「{0}」を有効にしました。
试选中有停用项，恢复后可继续试选。|Some draft choices are disabled. Enable them to include them again.|仮選択の一部が無効です。有効にすると選択に戻ります。
导入 SKILL.md|Import SKILL.md|SKILL.md を読み込む
返回搭配|Back to skills|選択に戻る
保存到写作室|Save to Writing Room|執筆室に保存
保存修改|Save changes|変更を保存
技能标题|Skill title|スキル名
技能标识|Skill ID|スキル ID
语言版本|Language|言語版
技能简介|Description|スキルの概要
技能正文|Skill instructions|スキル本文
使用小写英文、数字和短横线，不带语言后缀。共用标识的中英日版本会随界面语言切换。|Use lowercase letters, digits and hyphens without a language suffix. Versions with the same ID follow the interface language.|英小文字、数字、ハイフンを使い、言語の接尾辞は付けません。同じ ID の各言語版は表示言語に合わせて切り替わります。
粘贴 Markdown 正文或完整的 SKILL.md。|Paste Markdown or a full SKILL.md file.|Markdown 本文または SKILL.md 全体を貼り付けてください。
仅导入可信文本。每份文档含头部最多 500 KB。配对设备可见标题和简介。|Import trusted text only. Maximum 500 KB including metadata. Paired devices can see the title and description.|信頼できるテキストのみ読み込んでください。ヘッダー込みで最大 500 KB です。ペアリング端末にも名前と概要が表示されます。
编辑会更新写作室中所有选用此版本的书。|Edits apply to every book using this version in Writing Room.|この版を使う執筆室の全作品に変更が反映されます。
副本将存入写作室，原文件保持不变。|The copy stays in Writing Room. The original file stays unchanged.|複製を執筆室に保存します。元のファイルは変更されません。
用导入的文档替换当前正文？|Replace the current instructions with the imported file?|現在の本文を読み込んだ内容に置き換えますか？
放弃尚未保存的技能编辑？|Discard unsaved edits to this skill?|スキルの未保存の変更を破棄しますか？
已存入写作室。勾选并保存搭配后，本书即可使用。|Saved to Writing Room. Select it and save to use it in this book.|執筆室に保存しました。選択して組み合わせを保存すると、この作品で使えます。
已存入写作室。切换到{0}界面后可使用该版本。|Saved to Writing Room. Switch the interface to {0} to use this version.|執筆室に保存しました。表示言語を{0}にするとこの版を使えます。
已保存。此技能仍处于全局停用状态。|Saved. This skill is still disabled globally.|保存しました。このスキルは全作品で無効のままです。
写作室技能已更新。|Skill updated in Writing Room.|執筆室のスキルを更新しました。
已保存，但列表刷新失败。请重新打开技能面板。|Saved, but the list could not be refreshed. Reopen the skills panel.|保存しましたが一覧を更新できませんでした。スキル画面を開き直してください。
技能参数无效|Invalid skill settings.|スキル設定が正しくありません。
技能库不可用，请检查文件和可用空间|Cannot access the skill library. Check the files and available disk space.|スキルライブラリを利用できません。ファイルと空き容量を確認してください。
找不到该技能，请刷新后重试|Skill not found. Refresh and try again.|スキルが見つかりません。再読み込みしてお試しください。
只能编辑写作室自建的技能|Only skills created in Writing Room can be edited directly.|直接編集できるのは執筆室で作成したスキルのみです。
技能已更改，请重新打开后再保存|The skill has changed. Reopen it before saving.|スキルが変更されました。開き直してから保存してください。
编辑时不能更改标识或语言|The ID and language cannot change during editing.|編集中は ID と言語を変更できません。
技能标识请用小写英文、数字和单个短横线，最多 61 位，不带语言后缀|Use up to 61 lowercase letters and digits separated by single hyphens. Omit the language suffix.|ID は英小文字と数字をハイフン 1 個で区切り、61 文字以内にしてください。言語の接尾辞は付けません。
请选择中文、英文或日文|Choose Chinese, English or Japanese.|中国語、英語、日本語のいずれかを選んでください。
技能标题不能超过 80 字|Keep the title to 80 characters.|スキル名は 80 文字以内にしてください。
技能简介不能超过 1024 字|Keep the description to 1,024 characters.|概要は 1,024 文字以内にしてください。
请填写技能正文|Enter skill instructions.|スキル本文を入力してください。
技能文档须为 UTF-8 纯文本|Use plain UTF-8 text.|UTF-8 形式のプレーンテキストを指定してください。
技能文档含头部不能超过 500 KB|The skill must be 500 KB or less including metadata.|ヘッダー込みで 500 KB 以内にしてください。
技能文档的头部格式不完整|The metadata header is incomplete.|ヘッダーが不完全です。
该标识已用于其他来源，请换一个标识|That ID is used by another source. Choose another ID.|この ID は他の入手元で使用されています。別の ID を指定してください。
该语言版本已存在，请打开原技能编辑|That language version already exists. Open it to edit.|この言語版は既に存在します。既存の版を開いて編集してください。
`)
 const LIMIT=6, BUDGET=15600, MAX_BYTES=500000, LANGS=['zh','en','ja']
 const groups=['习惯提炼','写作精修','翻译改写','构思规划','人物设定','题材考据','其他工具']
 const presets=[
  ['4C 直写','carbon-pure-novel-craft','novel-three-layer-architect'],
  ['改稿提炼','author-style-skill-extractor','protagonist-persona-extractor'],
  ['长篇开书','novel-layered-architecture-framework','novel-three-layer-architect','novel-market-topic-scout'],
  ['逐段审改','multi-model-novel-pipeline','novel-three-layer-architect'],
  ['日译中','japanese-to-chinese-novel-craft','novel-three-layer-architect'],
  ['英译中','english-to-chinese-novel-craft','novel-three-layer-architect'],
  ['中英转日','japanese-webnovel-craft','foreign-to-japanese-webnovel-craft'],
  ['转英文','english-webnovel-craft'],
  ['历史人物','chinese-historical-craft','iron-pragmatist-protagonist']
 ]
 const unique=a=>[...new Set(a)]
 const languageLabel=locale=>ui(({zh:'简体中文',en:'英语',ja:'日语'})[locale]||'其他')
 const altered=s=>s.initial.length!==s.selected.length||s.initial.some(k=>!s.selected.includes(k))||
  s.cleared&&s.profile.disabled.length>0
 let pendingTranslation=null
 window.skillLocaleSummary=profile=>{
  const blocked=profile.blocked?.length||0, unmatched=(profile.disabled?.length||0)-blocked
  return [ui('技能语言 · {0}',languageLabel(ui.lang)),
   profile.switched?ui('已自动换版 {0} 项',profile.switched):'',
   blocked?ui('全局停用 {0} 项',blocked):'',
   unmatched>0?ui('无匹配版本，已停用 {0} 项',unmatched):''
  ].filter(Boolean).join(' · ')
 }
 // Prefer a single explicitly named deployment's version without changing the
 // actual inference host. Authors can still pick any source individually.
 function arrange(items,chosen){
  const host=({codex:'Codex',claude:'Claude',antigravity:'反重力'})[H.host.host]
  const priority=x=>chosen.includes(x.key)?0:x.source==='内置'?1:x.source===host?2:x.source==='小说工具箱'?3:4
  const catalog=items.map((x,id)=>{
   // Keep raw keys, descriptions, and IDs available for search and submission.
   const known=!x.managed&&x.group!=='其他工具'
   const family=x.family||x.name.replace(/-(ja|en|zh)$/,'')
   const language=x.language||x.name.match(/-(ja|en|zh)$/)?.[1]||'zh'
   const label=known?ui(x.title):x.title
   const details=known||!x.managed&&x.description==='此技能未标明用途，请核对本机说明后再选择。'?ui(x.description):x.description
   return {...x,id,family,language,label,details,enabled:x.enabled!==false,selectable:x.enabled!==false&&language===ui.lang}
  })
  // A search by the old, language-specific ID also finds its active variant.
  const aliases=new Map()
  for(const x of catalog){
   if(!aliases.has(x.family))aliases.set(x.family,new Set())
   aliases.get(x.family).add(x.name)
  }
  for(const x of catalog)x.search=[x.label,x.details,ui(x.group),ui(x.source),x.title,
   x.description,x.group,x.key,x.family,...aliases.get(x.family),languageLabel(x.language),
   x.publicNo?'MAX '+ui('MAX 公开 Skill')+' #'+String(x.publicNo).padStart(2,'0'):'']
    .join(' ').toLocaleLowerCase()
  const order=catalog.filter(x=>x.selectable).sort((a,b)=>priority(a)-priority(b))
  const recipes=presets.flatMap(([title,main,...extra])=>{
   const pick=family=>order.find(x=>x.family===family&&chosen.includes(x.key))||
    order.find(x=>x.family===family&&x.publicNo)||order.find(x=>x.family===family)
   const first=pick(main)
   return first?[{title,items:[first,...extra.map(pick).filter(Boolean)]}]:[]
  })
  return {catalog,recipes}
 }
 function pane(){return $('skillPicker')?.state}
 const current=s=>dlg.open&&pane()===s&&s.id===bookId
 async function run(s,action){
  if(!s||s.busy||!current(s))return
  if(s.rev!==rev)return msg('书稿已更新，请重新打开技能面板。')
  const el=$('skillPicker')
  s.busy=el.inert=true
  el.setAttribute('aria-busy','true')
  try{await action()}
  finally{
   s.busy=el.inert=false
   el.removeAttribute('aria-busy')
  }
 }
 function summary(s){
  const choices=s.selected.map(key=>s.byKey.get(key))
  const total=choices.reduce((t,x)=>t+(x?.chars||0),0)
  $('skCount').textContent=ui('本书已选 {0} / {1}',choices.length,LIMIT)
  $('skSelected').innerHTML=choices.map((x,i)=>{
   const title=x?x.label+' · '+ui(x.source):ui(H.local?'已失效 {0}':'电脑端保留项 {0}',i+1)
   const shown=x?.publicNo?'#'+String(x.publicNo).padStart(2,'0')+' '+x.label:title
   return '<button data-act="skDrop" data-v="'+i+'" title="'+E(title)+'" aria-label="'+E(ui('移除 {0}',title))+'">'+E(shown)+icon('close')+'</button>'
  }).join('')||'<small>' +E(ui('不选技能时，沿用作品偏好。'))+'</small>'
  $('skRemoveAll').disabled=!choices.length&&!s.suspended&&(!s.profile.disabled.length||s.cleared)
  const changed=altered(s)
  if($('skHabits'))$('skHabits').disabled=changed
  $('skLocaleWarning').textContent=changed&&s.profile.disabled.length?
   ui('保存会替换原组合并移除 {0} 项停用技能。取消可保留原选择。',s.profile.disabled.length):
   changed&&s.profile.switched?ui('保存后将以当前语言的组合替换原选择。'):
   s.profile.disabled.length||s.profile.switched?ui('未改动时保留原选择。'):''
  $('skLocaleWarning').classList.toggle('skWarning',changed)
  const drops=changed&&s.profile.disabled.length
  $('skSave').textContent=ui(drops?'保存并移除停用项':s.translation?'保存搭配并返回翻译':'保存搭配')
  const over=choices.length>LIMIT
  const missing=H.local && choices.some(x=>!x)
  const complete=choices.every(x=>x?.bundled)
  const mixed=!complete&&choices.some(x=>x?.bundled)
  $('skBudget').textContent=over?ui('最多选 6 个。先移除一项，再试一次。'):missing?ui('已选技能不再可用，请移除或在电脑上恢复。'):
   !choices.length?ui('最多选 6 个，保存后用于本书。'):
   mixed?ui('自建和外部 Skill 仍有字数限制。'):
   complete?ui('已选 {0} 字。过长时保留首尾。',total.toLocaleString(locales[ui.lang])):
   (total>BUDGET?ui('合计 {0} 字，长技能会按剩余额度截短。',total.toLocaleString())+' ':'')+
    ui('每次最多引用 15,600 字技能正文给 {0}，不执行脚本或附带工具。',ui(H.host.label))
  $('skBudget').title=complete&&choices.length?ui('已选 {0} 字。先放正文和批注，空间不足时会缩短 Skill，保留开头和末尾的规则。',total.toLocaleString(locales[ui.lang])):''
  $('skBudget').classList.toggle('skWarning',Boolean(over || missing || (!complete&&total>BUDGET)))
  $('skSave').disabled=over||missing
  if($('skMatch'))$('skMatch').disabled=choices.length>=LIMIT||missing
  const replacing=s.byKey.get(s.replace)
  $('skReplacement').hidden=!replacing
  if(replacing)$('skReplacement').firstElementChild.textContent=ui('请选择要替换「{0}」的技能。',replacing.label)
  for(const input of $('choices').querySelectorAll('input')){
   const key=s.catalog[+input.dataset.id].key
   input.checked=s.selected.includes(key)
   const card=input.closest('.skItem')
   card.classList.toggle('chosen',input.checked)
   const pick=card.querySelector('[data-act=skPick]')
   if(pick)pick.textContent=ui(input.checked?'更换':replacing?'换成此项':'本书选用')
  }
  for(const b of $('skPresets').querySelectorAll('button')){
   const recipe=s.recipes[+b.dataset.v]
   b.setAttribute('aria-pressed',recipe.items.every(x=>s.selected.includes(x.key)))
  }
 }
 function availableLanguages(s,x){
  return LANGS.filter(lang=>!s.catalog.some(item=>item.managed&&item.family===x.family&&item.language===lang))
 }
 function card(s,x){
  const status=!x.enabled?ui('全局已停用'):x.selectable?languageLabel(x.language):ui('{0} · 非当前语言',languageLabel(x.language))
  const badge=x.publicNo?'<span class="skNumber" aria-label="'+E(ui('公开版 · {0}',x.publicNo))+'">MAX '+String(x.publicNo).padStart(2,'0')+'</span>':''
  const controls=(x.selectable?btn('skPick','本书选用','skPick',x.id):'')+(H.local?
   btn('skEdit',x.managed?'修改 Skill':'修改副本','',x.id)+
   (x.managed&&availableLanguages(s,x).length?btn('skEdition','添加语言版','',x.id):'')+
   btn('skToggle',x.enabled?'全局停用':'全局恢复','skToggle',x.id):'')
  return `<article class="skItem${x.selectable?'':' skOther'}" data-language="${E(x.language)}" data-public="${x.publicNo||0}">
   <label for="sk${x.id}"><input type="checkbox" data-id="${x.id}" id="sk${x.id}"${x.selectable?'':' disabled'}><span>
    <b>${badge}${E(x.label)}</b><small><span class="skLocale">${E(status)}</span> ${!x.enabled?E(languageLabel(x.language))+' · ':''}${E(ui(x.source))} · ${E(ui(x.group))} · ${E(ui('{0} 字',x.chars.toLocaleString(locales[ui.lang])))}</small>
    <span>${E(x.details)}</span><small class="skKey">${E(x.name)}</small></span></label>
   ${controls?'<div class="skActions">'+controls+'</div>':''}</article>`
 }
 function render(s){
  const query=$('skSearch').value.toLocaleLowerCase().trim().split(/\s+/).filter(Boolean)
  const source=$('skSource').value
  const published=s.catalog.filter(x=>x.publicNo&&x.language===ui.lang)
  const toggle=$('skPublic')
  if(!published.length)s.publicOnly=false
  toggle.hidden=!published.length
  toggle.setAttribute('aria-pressed',!!s.publicOnly)
  toggle.title=ui(s.publicOnly?'查看所有来源':'只看当前语言的公开 Skill')
  toggle.innerHTML=icon('library')+E(ui('MAX 公开 Skill'))+'<span>'+published.length+'</span>'
  $('skSource').hidden=!!s.publicOnly
  $('skList').classList.toggle('skPublished',!!s.publicOnly)
  $('skSearch').placeholder=ui(s.publicOnly?'搜名称或编号':'搜索用途、名称或关键词')
  $('skSource').closest('.skFilter').classList.toggle('skPublicMode',!!s.publicOnly)
  const rows=(s.publicOnly?published:s.catalog).filter(x=>(!source||x.source===source)&&query.every(q=>
   x.publicNo&&/^#?\d{1,2}$/.test(q)?x.publicNo===Number(q.replace('#','')):x.search.includes(q)))
  const matches=(x,g)=>g==='all'||(g==='disabled'?!x.enabled:g?x.group===g:x.group!=='其他工具'&&(!x.bundled||x.language===ui.lang||!!query.length))
  const pool=s.publicOnly?published:s.catalog
  const filters=[...(s.publicOnly?['']:['','all']),...groups.filter(g=>pool.some(x=>x.group===g))]
  if(pool.some(x=>!x.enabled))filters.push('disabled')
  if(!filters.includes(s.group))s.group=''
  $('skCategories').innerHTML=filters.map(g=>{
   const count=rows.filter(x=>matches(x,g)).length
   const label=g==='all'?'全部 Skill':g==='disabled'?'全局已停用':g||'全部写作'
   return '<option value="'+E(g)+'" '+(s.group===g?'selected':'')+'>'+E(ui(label))+' · '+count+'</option>'
  }).join('')
  const available=rows.filter(x=>matches(x,s.group)).sort((a,b)=>s.publicOnly?a.publicNo-b.publicNo:Number(b.key===s.featured)-Number(a.key===s.featured)||
   Number(b.selectable)-Number(a.selectable)||
   Number(!!b.managed)-Number(!!a.managed)||groups.indexOf(a.group)-groups.indexOf(b.group)||a.label.localeCompare(b.label,locales[ui.lang]))
  $('choices').innerHTML=available.map(x=>card(s,x)).join('')||
   '<p class="mut">'+E(ui('没有符合当前筛选的技能。'))+(!s.group&&rows.some(x=>x.group==='其他工具')?' '+E(ui('可切换到「其他工具」。')):'')+'</p>'
  $('choices').scrollTop=0
  summary(s)
 }
 function update(s,keys,message=''){
  if(keys.length>LIMIT&&keys.length>=s.selected.length){
   $('skMessage').textContent=ui('最多选 6 个。先移除一项，再试一次。')
  }else{
   // Store book changes separately so global changes can re-resolve editions
   // without discarding a trial selection, including temporarily inactive IDs.
   for(const k of s.selected)if(!keys.includes(k))s.edits.set(k,false)
   for(const k of keys)if(!s.selected.includes(k))s.edits.set(k,true)
   s.selected=keys
   s.replace=null
   $('skMessage').textContent=message
  }
  summary(s)
 }
 acts.skDrop=i=>{
  const s=pane()
  update(s,s.selected.filter((_,j)=>j!==+i))
 }
 acts.skClear=()=>{
  const s=pane()
  s.cleared=true
  s.suspended=false
  $('skSuspended').textContent=''
  s.edits.clear()
  update(s,[])
 }
 function choose(s,x){
  if(!x.selectable)return
  if(s.selected.includes(x.key))return update(s,s.selected.filter(k=>k!==x.key))
  if(s.replace)return update(s,s.selected.map(k=>k===s.replace?x.key:k),ui('已更换，保存搭配后生效。'))
  update(s,[...s.selected,x.key])
 }
 acts.skPick=i=>{
  const s=pane(),x=s.catalog[+i]
  if(!s.selected.includes(x.key))return choose(s,x)
  s.replace=x.key
  $('skSearch').value=$('skSource').value=''
  s.group=s.publicOnly?'':'all'
  render(s)
  $('skSearch').focus()
 }
 acts.skCancelReplace=()=>{
  const s=pane()
  s.replace=null
  summary(s)
 }
 acts.skPreset=i=>{
  const s=pane(),recipe=s.recipes[+i]
  const keys=recipe.items.map(x=>x.key)
  const present=keys.every(k=>s.selected.includes(k))
  update(s,present?s.selected.filter(k=>!keys.includes(k)):unique([...s.selected,...keys]),
   ui(present?'移除「{0}」{1} 项，保存后生效。':'加入「{0}」{1} 项，保存后生效。',ui(recipe.title),keys.length))
 }
 acts.applySkill=async()=>{
  const s=pane()
  await run(s,async()=>{
   if(altered(s))await configure({skills:s.selected.slice()})
   if(current(s)){
    if(s.onHandoff)return await s.onHandoff()
    if($('skillPicker')?.relay)return await acts.relayOpen($('skillPicker').relay)
    if(s.translation)return await acts.translateBook(s.translation)
    closePane()
    msg(!altered(s)&&(s.profile.disabled.length||s.profile.switched)?
     ui('已保留原选择，当前启用 {0} 个技能。',s.selected.length):
     ui('本书已选 {0} 个技能，下一次任务生效。',s.selected.length))
   }
  })
 }
 // Global actions apply to a family. Confirm in place, keeping the current
 // selection and scroll position visible.
 acts.skToggle=(i,button)=>{
  const s=pane(),x=s.catalog[+i]
  if(!H.local)return
  $('skConfirm')?.remove()
  button.closest('.skItem').insertAdjacentHTML('beforeend',`<div id="skConfirm" role="group"><span>${panelUi(x.enabled?
   '在写作室所有书中停用「{0}」的全部来源和语言版？已保存的搭配会保留。':
   '在写作室所有书中恢复「{0}」的全部来源和语言版？已选用它的书会重新使用它。',x.label)} ${panelUi('已开启联动的客户端也会跟随调整。')}</span>
   ${btn('skCancelToggle','暂不更改')}${btn('skCommitToggle',x.enabled?'确认停用':'确认恢复','primary',x.id)}</div>`)
  $('skConfirm').querySelector('button').focus()
  $('skConfirm').scrollIntoView({block:'nearest'})
 }
 acts.skCancelToggle=()=>$('skConfirm')?.remove()
 acts.skCommitToggle=async i=>{
  const s=pane(),x=s.catalog[+i]
  if(!H.local)return
  await run(s,async()=>{
   await api('skillToggle',{key:x.key,enabled:!x.enabled})
   await reloadAfterSave(s,ui(x.enabled?'「{0}」已在写作室全局停用。':'「{0}」已在写作室全局恢复。',x.label))
  })
 }
 function copyName(s,family){
  const used=new Set(s.catalog.map(x=>x.family.toLowerCase()))
  const base=family.toLowerCase().replace(/[^a-z0-9]+/g,'-').slice(0,48).replace(/^-|-$/g,'')||'skill'
  let name=base+'-copy',n=1
  while(used.has(name))name=base+'-copy-'+(++n)
  return name
 }
 function confirmDiscard(s){
  return !s.editor?.dirty||confirm(ui('放弃尚未保存的技能编辑？'))
 }
 function closeEditor(s){
  const editor=s.editor
  s.editor=null
  $('skEditor').replaceChildren()
  $('skEditor').hidden=true
  $('skList').hidden=false
  $('title').textContent=ui('管理与搭配 Skill')
  $('panel').querySelector('.notice')?.remove()
  $('panel').scrollTop=editor.scroll
  editor.focus?.focus({preventScroll:true})
 }
 acts.skBack=()=>{
  const s=pane()
  if(confirmDiscard(s))closeEditor(s)
 }
 acts.skNew=(_,button)=>openEditor(pane(),button)
 acts.skEdition=(i,button)=>{
  const s=pane(),x=s.catalog[+i]
  openEditor(s,button,{name:x.family},availableLanguages(s,x))
 }
 acts.skEdit=async(i,button)=>{
  const s=pane(),x=s.catalog[+i]
  if(!H.local)return
  await run(s,async()=>{
   const doc=await api('skillRead',{key:x.key})
   if(!current(s))return
   if(!doc.managed){
    doc.name=copyName(s,x.family)
    if(x.group!=='其他工具'){doc.title=x.label;doc.description=x.details}
   }
   openEditor(s,button,doc)
  })
  if(current(s)&&s.editor)$('skTitle').focus()
 }
 function openEditor(s,button,doc={},editions=null){
  if(!H.local||s.editor)return
  const edit=doc.managed,copy=doc.key&&!edit
  const languages=editions||LANGS
  if(!languages.length)return
  const language=doc.language||(languages.includes(ui.lang)?ui.lang:languages[0])
  const editor=s.editor={key:edit?doc.key:'',version:edit?doc.version:'',focus:button,scroll:$('panel').scrollTop}
  $('panel').querySelector('.notice')?.remove()
  $('skList').hidden=true
  $('skEditor').hidden=false
  $('title').textContent=ui(edit?'编辑 Skill':copy?'另存副本':editions?'添加语言版':'新增 Skill')
  $('skEditor').innerHTML=`<div class="skEditorBar">${btn('skBack','返回搭配','link')}
   <button id="skImport" class="minor">${icon('upload')}${panelUi('导入 SKILL.md')}</button>
   <input type="file" id="skFile" accept=".md,.markdown,.txt,text/markdown,text/plain" hidden></div>
   ${edit||copy?'<small class="skScope">'+(copy?panelUi('副本将存入写作室，原文件保持不变。'):
    panelUi('编辑会更新写作室中所有选用此版本的书。')+' '+panelUi('已开启联动的客户端也会跟随调整。'))+'</small>':''}
   ${edit||copy||doc.text||editions?'':'<div class="skBrainstorm"><label>'+panelUi('一句话写出你想要的效果')+'<input id="skIdea" maxlength="720" placeholder="'+panelUi('比如，两个人吵架时，用动作和潜台词写出火气。')+'"></label><button id="skCompose" type="button" class="minor">'+icon('feather')+panelUi('让 AI 起草 Skill')+'</button><small id="skIdeaStatus" role="status" hidden></small></div>'}
   <div class="skFields">${field('skTitle','技能标题',doc.title,'text','maxlength="80"')}
   ${select('skLanguage','语言版本',languages.map(k=>[k,languageLabel(k)]),language)}
   ${field('skName','技能标识',doc.name,'text','maxlength="61" autocapitalize="none" spellcheck="false"')}</div>
   ${edit?'':'<small>'+panelUi('使用小写英文、数字和短横线，不带语言后缀。共用标识的中英日版本会随界面语言切换。')+'</small>'}
   ${area('skDescription','技能简介',doc.description,2)}
   <label>${panelUi('技能正文')} <small>${panelUi('保存时以上方字段为准。')}</small><textarea id="skText" rows="9" spellcheck="false" placeholder="${panelUi('粘贴 Markdown 正文或完整的 SKILL.md。')}"></textarea></label>
   <div class="skFooter"><div><small>${panelUi('仅导入可信文本。每份文档含头部最多 500 KB。配对设备可见标题和简介。')}</small></div>
   <div class="skCommit"><button id="skWrite" data-act="skWrite">${panelUi(edit?'保存修改':'保存到写作室')}</button>
   <button class="primary" data-act="skWrite" data-v="use" id="skWriteUse">${panelUi('保存并用于本书')}</button>
   ${altered(s)?'<small>'+panelUi('也会保存当前试选的搭配。')+'</small>':''}</div></div>`
  $('skText').value=doc.text||''
  $('skDescription').maxLength=1024
  if($('skIdea')){
   const idea=$('skIdea'),status=$('skIdeaStatus'),compose=$('skCompose')
   idea.onkeydown=e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();compose.click()}}
   compose.onclick=()=>{
    if(!idea.value.trim()){idea.focus();return}
    if($('skText').value.trim()){status.hidden=false;status.textContent=ui('已有正文，保留你的内容。');return}
    run(s,async()=>{
     status.hidden=false;status.textContent=ui(inHostChat()?chatWait:'正在起草…')
     try{
      const r=await api('skillAssist',{mode:'draft',idea:idea.value.trim(),language:value('skLanguage'),host:JSON.stringify([H.host.host,H.host.model])})
      if(!current(s)||s.editor!==editor)return
      if(!$('skTitle').value.trim())$('skTitle').value=r.title
      if(!$('skDescription').value.trim())$('skDescription').value=r.description
      $('skText').value=r.text
      status.textContent=ui('已生成草稿，可以直接修改或保存。')
     }catch(err){if(current(s)&&s.editor===editor)status.textContent=ui(err.message)}
    })
   }
  }
  $('skName').readOnly=!!(edit||editions)
  $('skLanguage').disabled=!!edit
  const reflect=()=>{$('skWriteUse').hidden=value('skLanguage')!==ui.lang}
  reflect()
  $('skLanguage').addEventListener('change',reflect)

  $('skTitle').placeholder=$('skDescription').placeholder=ui('可选，留空自动填写')
  $('skName').placeholder=ui('自动生成')
  $('skEditor').oninput=()=>{editor.dirty=true}
  $('skLanguage').onchange=()=>{editor.manualLanguage=true}
  // Only use explicit language hints. The server owns metadata parsing.
  function hintLanguage(){
   if(edit||editor.manualLanguage)return
   const header=$('skText').value.match(/^\uFEFF?---[ \t]*\n([\s\S]*?)\n---[ \t]*(?:\n|$)/)?.[1]
   const lang=header?.match(/^name:[ \t]*[^\n]+-(en|ja|zh)["']?[ \t]*$/m)?.[1]||
    header?.match(/^language:[ \t]*["']?(en|ja|zh)\b/im)?.[1].toLowerCase()
   if(languages.includes(lang)){$('skLanguage').value=lang;reflect()}
  }
  $('skText').oninput=e=>{if(e.inputType==='insertFromPaste'||e.inputType==='insertFromDrop')hintLanguage()}
  $('skImport').onclick=()=>$('skFile').click()
  $('skFile').onchange=async e=>{
   const file=e.target.files[0]
   e.target.value=''
   if(!file||s.busy)return
   if(file.size>MAX_BYTES)return msg('技能文档含头部不能超过 500 KB')
   if($('skText').value.trim()&&!confirm(ui('用导入的文档替换当前正文？')))return
   await run(s,async()=>{
    try{
     const text=new TextDecoder('utf-8',{fatal:true}).decode(await file.arrayBuffer())
     if(!current(s)||s.editor!==editor)return
     if(text.includes('\0'))return msg('技能文档须为 UTF-8 纯文本')
     $('skText').value=text
     editor.dirty=true
     hintLanguage()
     $('panel').querySelector('.notice')?.remove()
    }catch{msg('技能文档须为 UTF-8 纯文本')}
   })
  }
  $('skEditor').onkeydown=e=>{
   if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==='s'){
    e.preventDefault()
    e.stopPropagation()
    $('skWrite').click()
   }
  }
  $('panel').scrollTop=0
  const initial=$('skIdea')||$('skTitle')
  initial.focus()
 }
 acts.skWrite=async(mode)=>{
  const s=pane(),editor=s.editor
  if(!H.local||!editor)return
  const text=$('skText').value
  if(!text.trim())return msg('请填写技能正文')
  if(new TextEncoder().encode(text).length>MAX_BYTES)return msg('技能文档含头部不能超过 500 KB')
  await run(s,async()=>{
   const language=value('skLanguage')
   const saved=await api('skillSave',{key:editor.key,version:editor.version,language,text,
    name:value('skName'),title:value('skTitle'),description:value('skDescription')})
   if(!current(s))return
   closeEditor(s)
   await reloadAfterSave(s,editor.key?ui('写作室技能已更新。'):language!==ui.lang?
    ui('已存入写作室。切换到{0}界面后可使用该版本。',languageLabel(language)):
    ui('已存入写作室。勾选并保存搭配后，本书即可使用。'),saved.key)
   if(mode!=='use'||!current(s)||language!==ui.lang)return
   const item=s.byKey.get(saved.key)
   if(!item?.selectable||s.suspended)return
   if(!s.selected.includes(saved.key))choose(s,item)
   if(!s.selected.includes(saved.key))return
   if(altered(s)){
    try{await configure({skills:s.selected.slice()})}
    catch(err){return msg(ui('技能已存入库，搭配未保存。请重新核对本书。')+' '+err.message)}
    if(!current(s))return
    s.rev=rev;s.edits.clear();s.cleared=false;s.suspended=false
   }
   await reloadAfterSave(s,ui('已保存并用于本书。下一次任务生效。'),saved.key)
  })
 }
 async function reloadAfterSave(s,message,key=''){
  try{await reloadCatalog(s,key)}
  catch{
   if(current(s))msg('已保存，但列表刷新失败。请重新打开技能面板。')
   return
  }
  if(current(s))$('skMessage').textContent=key&&s.byKey.get(key)?.enabled===false?
   ui('已保存。此技能仍处于全局停用状态。'):message
 }
 async function reloadCatalog(s,key=''){
  const native=H.local&&['codex','antigravity','claude'].includes(H.host.host)
  const [items,profiles,effects,links]=await Promise.all([api('skillCatalog'),api('skillProfiles'),api('skillEffects'),native?api('skillLinks'):[]])
  if(!current(s))return
  S.skillLocales=profiles
  renderBook()
  const profile=skillProfile(),active=unique(activeSkills())
  const {catalog,recipes}=arrange(items,active)
  const byKey=new Map(catalog.map(x=>[x.key,x]))
  const initial=active.filter(k=>byKey.get(k)?.selectable!==false)
  const added=[...s.edits].filter(([,on])=>on).map(([k])=>k)
  const selected=unique([...(s.cleared?[]:initial.filter(k=>s.edits.get(k)!==false)),...added.filter(k=>byKey.get(k)?.selectable)])
  s.suspended=added.some(k=>!byKey.get(k)?.selectable)
  Object.assign(s,{selected,initial,profile,catalog,recipes,byKey})
  if(!selected.includes(s.replace))s.replace=null
  const inactive=profile.disabled.map(k=>byKey.get(k)).filter(Boolean)
  const sources=unique(items.map(x=>x.source))
  const source=$('skSource').value,offset=$('choices').scrollTop
  $('skSource').innerHTML='<option value="">'+panelUi('全部来源')+'</option>'+
   sources.map(x=>'<option value="'+E(x)+'">'+E(ui(x))+'</option>').join('')
  s.featured=key
  if(key){
   s.publicOnly=false
   $('skSearch').value=''
   s.group=''
  }else if(sources.includes(source))$('skSource').value=source
  $('skScope').textContent=effects.length?ui('保存本书搭配时也将同步到 {0}。',effects.map(host=>ui(host)).join(' / ')):
   ui(H.local?'「MAX 公开 Skill」只显示随软件发布的版本。本机扫描和自建的 Skill 不随软件发布。':'可选择电脑上的写作 Skill。点「MAX 公开 Skill」只看随软件发布的版本。')
  if(H.local){
   const host=H.host.host, name={codex:'Codex',claude:'Claude',antigravity:ui('反重力')}[host]||H.host.label||host
   const link=links.find(row=>row.host===host),bound=link?.book===s.id
   const status=!link?ui('本书任务'):!bound?ui('正在跟随另一本书'):link.problem?ui('联动需核对'):
     ui('客户端目录已同步 {0} 项 · {1}',link.synced,languageLabel(link.lang))+(link.unavailable?' · '+ui('有 {0} 项未启用',link.unavailable):'')
   $('skHost').innerHTML='<b>'+panelUi('当前部署 · {0}',name)+'</b><span>'+E(status)+'</span>'+
     (native?'<button id="skLinkNow">'+(bound?panelUi('查看同步'):panelUi('预览同步到 {0}',name))+'</button>':'')
   if(native)$('skLinkNow').onclick=async()=>{
    if(altered(s)||s.suspended)return msg('本书搭配有改动。请先保存搭配，再打开客户端联动。')
    pendingTranslation=s.translation
    try{await acts.nativeSkillSync(bound?'':host)}catch(err){msg(err.message)}
   }
  }
  $('skScope').classList.toggle('skWarning',!!effects.length)
  $('skLocale').textContent=skillLocaleSummary(profile)
  $('skInactive').textContent=inactive.length?ui('已停用：{0}',inactive.map(x=>x.label+' · '+languageLabel(x.language)).join(ui('、'))):''
  $('skSuspended').textContent=s.suspended?ui('试选中有停用项，恢复后可继续试选。'):''
  $('skPresets').innerHTML=(recipes.length?'<small>'+panelUi('快捷搭配')+'</small>':'')+
   recipes.map((r,i)=>'<button data-act="skPreset" data-v="'+i+'" title="'+E(r.items.map(x=>x.label).join(ui('、')))+'">'+E(ui(r.title))+'</button>').join('')
  render(s)
  if(!key)$('choices').scrollTop=offset
 }
 acts.skills=async(onReturn)=>{
  await flush()
  const id=bookId,version=rev
  const translation=$('translator') && dlg.open ? {book:id,scope:$('trScope').selector.snapshot(),autoTranslate:$('trAutoSkill').checked,fields:Object.fromEntries(
   ['language','customLang','trInstructions'].map(key=>[key,$(key).value]))}:
   dlg.open&&pendingTranslation?.book===id?pendingTranslation:null
  pendingTranslation=null
  modal(H.local?'管理与搭配 Skill':'搭配技能','<div id="skillPicker"></div>',true)
  const el=$('skillPicker')
  const s=el.state={id,translation,rev:version,edits:new Map(),group:''}
  if(typeof onReturn==='function')s.onHandoff=onReturn
  el.innerHTML=`<p class="mut" id="skLoading">${panelUi('正在读取可用技能…')}</p><div id="skList" hidden>
   <div class="skHeading"><b id="skCount"></b><span>${E(B.title)}</span><button id="skRemoveAll" data-act="skClear">${panelUi('清空本书')}</button>
   ${H.local?'<div class="skManage">'+btn('nativeSkillSync','客户端联动','minor','','sync')+'<button data-act="skNew" id="skNew">'+icon('plus')+panelUi('新增 Skill')+'</button></div>':''}</div>
   ${H.local?'<div id="skHost"></div>':''}
   <div class="skRecommend">
    ${!s.translation?'<button id="skMatch" type="button" class="minor" title="'+panelUi('根据本书设定、正文片段和批注补充搭配，保留你选过的 Skill。')+'">'+icon('feather')+panelUi('让 AI 搭配')+'</button>':''}
    ${H.local?'<button id="skExtract" type="button" class="minor">'+icon('book')+panelUi('从书里提炼 Skill')+'</button>':''}
    <small id="skRecommendation" role="status" hidden></small>
   </div>
   <div id="skSelected"></div><div class="skHabitHint"><button id="skHabits" data-act="habits">${icon('bookmark')}${panelUi(habitDesk.title(S.habits))}</button><small>${panelUi('随本书使用，不占 Skill 名额')}</small></div>
   <div class="skLanguage"><button type="button" hidden id="skPublic" aria-controls="choices" aria-pressed="false"></button><b id="skLocale"></b><small class="skScope" id="skScope"></small>
   <small id="skInactive"></small><small id="skSuspended"></small><small id="skLocaleWarning" aria-live="polite"></small></div>
   <div id="skPresets"></div>
   <div id="skReplacement" hidden><span></span>${btn('skCancelReplace','取消更换','link')}</div>
   <div class="skFilter"><input type="search" id="skSearch" placeholder="${panelUi('搜索用途、名称或关键词')}" aria-label="${panelUi('搜索技能')}">
   <select id="skCategories" aria-label="${panelUi('按用途筛选')}"></select><select id="skSource" aria-label="${panelUi('按来源筛选')}"></select></div>
   <div id="choices"></div>
   <div class="skFooter"><div><div id="skMessage" role="status"></div><small id="skBudget"></small></div>
   <button class="primary" id="skSave" data-act="applySkill">${panelUi('保存搭配')}</button></div></div><div id="skEditor" hidden></div>`
  if($('skMatch'))$('skMatch').onclick=()=>run(s,async()=>{
   const label=$('skRecommendation')
   label.hidden=false;label.textContent=ui(inHostChat()?chatWait:'AI 正在为这本书挑选 Skill…')
   try{
    const r=await api('skillAssist',{mode:'match',host:JSON.stringify([H.host.host,H.host.model]),language:ui.lang,
     chapterRev:C?.rev,selected:s.selected})
    if(!current(s))return
    if(s.rev!==rev||!r.keys.every(k=>s.byKey.get(k)?.selectable))throw Error(ui('书稿已更新，请重新打开技能面板。'))
    if(!r.keys.length){label.textContent=ui('没有适合补充的写作 Skill，已保留你的搭配。');return}
    update(s,unique([...s.selected,...r.keys]),'')
    label.textContent=ui('已补充 {0} 项，保存后用于本书。',r.keys.length)+(r.reason?' '+r.reason:'')
   }catch(err){if(current(s))label.textContent=ui(err.message)}
  })
  if(H.local)$('skExtract').onclick=async e=>{
   if(s.busy||s.editor)return
   const button=e.currentTarget
   try{await window.craftStudio.open({alive:()=>current(s)&&!s.editor,use:doc=>openEditor(s,button,doc)})}
   catch(err){msg(err.message)}
  }
  $('skPublic').onclick=()=>{
   s.publicOnly=!s.publicOnly
   s.group=''
   $('skSource').value=$('skSearch').value=''
   render(s)
  }
  $('skCategories').onchange=e=>{s.group=e.target.value;render(s)}
  $('skSearch').oninput=$('skSource').onchange=()=>render(s)
  $('choices').onchange=e=>{
   const item=s.catalog[+e.target.dataset.id]
   if(item?.selectable&&!s.busy)choose(s,item)
  }
  const sync=el.querySelector('[data-act=nativeSkillSync]')
  if(sync)sync.onclick=e=>{
   if(altered(s)||s.suspended){
    e.stopPropagation()
    msg('本书搭配有改动。请先保存搭配，再打开客户端联动。')
   }else pendingTranslation=s.translation
  }
  await run(s,async()=>{
   try{
    await reloadCatalog(s)
    if(current(s)){
     $('skLoading').remove()
     $('skList').hidden=false
    }
   }
   catch(err){
    if(!current(s))return
    el.remove()
    closePane()
    throw err
   }
  })
 }
 function guardClose(e){
  const s=pane()
  if(!s)return
  // Loading is read-only. A detached picker cannot repopulate a later dialog.
  if(s.onHandoff&&!s.editor&&(!s.busy||$('skLoading'))){
   e.preventDefault();e.stopPropagation()
   const resume=s.onHandoff;s.onHandoff=null
   Promise.resolve(resume()).catch(err=>msg(err.message))
   return
  }
  if(s.busy&&$('skLoading')&&!s.editor)return
  if(s.busy||s.editor){
   e.preventDefault()
   e.stopPropagation()
   if(!s.busy)acts.skBack()
  }
 }
 dlg.addEventListener('cancel',guardClose)
 dlg.addEventListener('click',e=>{if(e.target.closest('[data-act=close]'))guardClose(e)})
 dlg.addEventListener('close',()=>{
  if(!dlg.open){
   pendingTranslation=null
   $('skillPicker')?.remove()
  }
 })
})()
