'use strict'
addWords(`
、|,|、
{0} 部署|{0}|{0}
选择和搭配技能|Choose and combine skills|スキルを選んで組み合わせる
当前部署|Current client|現在の接続先
这台设备跟随电脑上的 {0}。在部署电脑上切换客户端。可以在这里选择本书的写作技能。|This device uses {0} on your computer. Switch clients on the computer. You can choose writing skills for this book here.|この端末はパソコンの {0} を使います。接続先はパソコンで変更してください。この作品の執筆スキルはここで選べます。
{0} 个本地模型|Local models · {0}|ローカルモデル {0} 件
已找到客户端|Client found|検出済み
未找到客户端|Client not found|未検出
使用此部署|Use this client|この接続先を使う
切换后，后续写作、批改和翻译都由选定的客户端处理。检测到客户端只代表能找到程序，登录和额度以实际调用为准。|The selected client will handle new writing, review and translation tasks. Detection only confirms the app is installed. Sign-in and quota are checked when you use it.|今後の執筆・添削・翻訳は選んだクライアントで処理します。検出済みでも、ログイン状態や利用枠は実行時に確認されます。
已安装的模型|Installed models|インストール済みのモデル
模型名（留空使用客户端默认值）|Model name (leave blank for the client default)|モデル名（空欄なら既定のモデル）
当前使用 {0} {1}。|Currently using {0} · {1}.|現在は {0} の {1} を使用中です。
默认模型|Default model|既定モデル
请先在电脑上准备好此客户端。|Set up this client on the computer first.|先にパソコンでこのクライアントを設定してください。
已切换到 {0}|Switched to {0}|{0} に切り替えました
先添加一章正文|Add a chapter first.|先に本文を1章追加してください。
共 {0} 章|Chapters · {0}|全{0}章
通过 {0} 分章翻译。译文另存为新书，保留原稿。达到次数上限后暂停，可从任务页继续。|{0} translates one chapter at a time and saves a separate book, keeping your original intact. When the call limit is reached, resume from Tasks.|{0} で章ごとに翻訳します。原稿はそのまま残し、翻訳版を別の作品として保存します。呼び出し上限で一時停止したら、タスクから再開できます。
译成|Translate into|翻訳先
日语|Japanese|日本語
英语|English|英語
繁体中文|Traditional Chinese|繁体字中国語
简体中文|Simplified Chinese|簡体字中国語
韩语|Korean|韓国語
法语|French|フランス語
德语|German|ドイツ語
西班牙语|Spanish|スペイン語
俄语|Russian|ロシア語
意大利语|Italian|イタリア語
葡萄牙语|Portuguese|ポルトガル語
其他|Other|その他
目标语言|Target language|翻訳する言語
本书 Skill|Skills for this book|この作品のスキル
更换组合|Change skills|組み合わせを変更
尚未选择，使用基础翻译指令。|No skills selected. Standard translation instructions will apply.|スキル未選択のため、標準の翻訳指示を使います。
译名表与翻译要求（可选）|Glossary and translation instructions (optional)|訳語表と翻訳の希望（任意）
最多调用次数|Call limit|呼び出し回数の上限
每次至多 2200 字符或 52 段。预估约 {0} 次，实际以分块为准。|Each call handles up to 2,200 characters or 52 paragraphs. Estimated calls · {0}. The actual count depends on how chapters are split.|1回につき最大2,200文字または52段落です。約{0}回の見込みですが、分割位置で変わります。
正文将发送到所选客户端，可能使用云端额度。|The selected client receives your text and may use cloud credits.|選択したクライアントに本文を送信します。クラウドの利用枠を消費する場合があります。
提交给 {0} 翻译全文|Translate book with {0}|{0} で全文を翻訳
待入库|Ready to import|取り込み待ち
待确认|Needs review|要確認
已忽略|Ignored|除外済み
未找到源稿|Source missing|原稿なし
已入库|Imported|取り込み済み
书库已有|Already in library|登録済み
本机|This computer|このパソコン
查看文件位置|Show file location|ファイルの場所を表示
原文件已变化，入库版本未被覆盖。|The source changed. Your library copy is intact.|元ファイルに変更がありました。書庫の内容は上書きしていません。
恢复发现|Include again|再び検索対象にする
打开作品|Open book|作品を開く
撤销导入|Undo import|取り込みを取り消す
导入到写作室|Import into Studio|執筆室に取り込む
忽略|Ignore|除外
正在查找…|Searching…|検索中…
查找本机小说|Find local manuscripts|パソコンで原稿を探す
同步当前书到目录|Sync this book to its folder|この作品をフォルダに同期
自动发现|Auto-discover|自動検索
只在这台电脑查找已导出的小说。分章明确的作品会自动入库，其他稿件由你挑选。逐章保留新版本，原文件不变。|Searches this computer for exported novels. Books with clear chapter breaks are imported automatically. You choose the rest. Chapter versions are saved separately and source files stay intact.|このパソコン内の書き出し済み原稿を探します。章分けが明確な作品は自動で取り込み、それ以外は自分で選べます。章ごとに履歴を残し、元ファイルは変更しません。
已达到本轮查找上限。没有列出的作品可通过「上传稿件」导入。|Scan limit reached. Use Upload manuscript to add missing works.|今回の検索上限に達しました。見つからない作品は「原稿をアップロード」から取り込めます。
还没有候选稿件，也可以点「上传稿件」手动导入。|No manuscripts found. You can also use Upload manuscript.|原稿が見つかりません。「原稿をアップロード」から手動で取り込めます。
已忽略的稿件|Ignored manuscripts|除外した原稿
确认移除未改动的导入副本|Confirm removal of the unedited copy|未編集のコピーを削除する
`)
addWords(`
反重力桌宠联动|Antigravity companion|Antigravity 連携
已连接。反重力重新加载事件配置后生效。|Connected. Takes effect when Antigravity reloads its hooks.|接続済みです。Antigravity でフック設定を再読み込みすると有効になります。
开启后会在这台电脑的反重力 Hooks 添加任务开始和结束通知。|Connecting adds task start and finish notifications to Antigravity Hooks on this computer.|有効にすると、このパソコンの Antigravity Hooks にタスク開始・終了の通知を追加します。
本机根据任务文字区分读稿和写作，只保存动作与过期时间。最多保持 3 分钟，不保存提示词。|This computer uses the request to tell reading from writing. It saves only the action and its expiry time for up to 3 minutes. Prompts are never saved.|依頼文から読書と執筆をこのパソコン内で判定します。記録するのは動作と有効期限だけです。動作は最長3分で、プロンプトは保存しません。
断开反重力联动|Disconnect Antigravity|Antigravity 連携を解除
开启反重力联动|Connect Antigravity|Antigravity と連携
收回网页|Bring back|画面に戻す
移到桌面|To desktop|デスクトップへ
将桌宠带回写作室|Bring the companion back into Studio|デスクトップのキャラを執筆室に戻す
独立悬浮在电脑上，可跨窗口拖动|Float above other windows and drag across the desktop|ウィンドウをまたいで自由に移動できます
桌宠已移到电脑桌面，关闭网页后仍可拖动|Your companion is on the desktop. You can still drag it after closing this page.|デスクトップに移動しました。ページを閉じてもドラッグできます。
请先开启 Windows 桌面悬浮窗|Enable the Windows desktop overlay first.|先に Windows のデスクトップ表示をオンにしてください。
已呼叫桌宠回到鼠标所在屏幕的右下角。|Called your companion to the lower-right corner of the screen with your pointer.|カーソルがある画面の右下にキャラを呼び戻しました。
桌宠挥手后会回到写作室|Your companion will wave and return to Studio.|手を振ってから執筆室に戻ります。
Max|Max|Max
与第 {0} 段重复|Repeats paragraph {0}|第{0}段落と重複しています
这一段有 {0} 字，可以考虑分段|{0} characters. Consider splitting this paragraph.|この段落は{0}字あります。分けてみませんか。
有 {0} 处值得看看|Check these spots ({0})|確認してほしい箇所が{0}件あります
本章已校对|Chapter checked|この章の校正が完了しました
正文有变化，已重新校对|The text changed. Checked the latest version.|本文が変更されたため、もう一度校正しました
暖纸|Warm paper|温かな紙
青柠书房|Lime study|ライムの書斎
雾紫|Misty lilac|藤霞
返回上一个主题|Return to the previous theme|前のテーマに戻す
一键切换到樱桃奶霜|Switch to Cherry Cream|チェリークリームに切り替える
我的配色|Custom|自分の配色
主色|Accent|テーマ色
纸色|Paper|紙の色
插画装饰|Illustrations|イラスト
素净|None|なし
轻点缀|Subtle|控えめ
可爱满格|Playful|たっぷり
夜间模式|Night mode|夜間モード
深色纸张会自动调浅，夜间模式会单独调整亮度。|Dark paper is lightened automatically. Night mode adjusts brightness separately.|暗い紙色は自動で明るくします。夜間モードでは別に明るさを調整します。
跟随部署|Use default|既定に戻す
设为部署默认|Set as default|既定に設定
应用到本机|Apply here|この端末に適用
当前使用本机偏好。|Using this device’s theme.|この端末の設定を使用中です。
当前跟随部署。|Using the shared default.|共通の既定テーマを使用中です。
设为默认后，跟随此部署的设备刷新即可生效。|Devices using the default theme will see changes after refreshing.|既定テーマを使う他の端末にも再読み込み後に反映されます。
你可以为这台设备单独设置外观。|You can set a separate theme for this device.|この端末専用のテーマも設定できます。
已保存这台设备的主题|Theme saved on this device.|この端末のテーマを保存しました。
已跟随部署默认主题|Using the shared default theme.|共通の既定テーマに戻しました。
已设为部署默认，其他设备刷新后生效|Default theme saved. Refresh other devices to see it.|既定テーマを保存しました。他の端末では再読み込みで反映されます。
内置|Built-in|内蔵
星笺|Xingjian|星箋
共享|Shared|共有
小说工具箱|Novel toolkit|小説ツール集
习惯提炼|Author preferences|作風の分析
写作精修|Writing and editing|執筆・推敲
翻译改写|Translation and adaptation|翻訳・翻案
构思规划|Story planning|構想・企画
人物设定|Characters|人物設定
题材考据|Genre research|時代・設定考証
其他工具|Other tools|その他のツール
改稿提炼|Learn from edits|推敲の傾向
长篇开书|Start a novel|長編の構想
去 AI 腔|Natural prose|自然な文体
日译中|Japanese to Chinese|日本語→中国語
英译中|English to Chinese|英語→中国語
中英转日|Chinese/English to Japanese|中英→日本語
转英文|Write in English|英語に翻案
历史人物|Historical figures|歴史上の人物
{0} · 日文版|{0} · Japanese edition|{0}・日本語版
{0} 使用日文版规则。|{0} Uses the Japanese edition of the rules.|{0} 日本語版のルールを使用します。
此技能未标明用途，请核对本机说明后再选择。|No description was provided. Check the local instructions before selecting.|用途が未記載です。選択前にパソコンで説明を確認してください。
本书已选 {0} / {1}|Selected · {0} of {1}|選択中 {0} / {1}
已失效 {0}|Unavailable {0}|利用不可 {0}
电脑端保留项 {0}|Kept on computer {0}|パソコン側の設定 {0}
移除 {0}|Remove {0}|{0} を外す
不选技能时，沿用作品偏好。|Without skills, the book’s preferences apply.|スキル未選択時は作品の設定を使います。
已选技能不再可用，请移除或在电脑上恢复。|A selected skill is unavailable. Remove it or restore it on your computer.|使用できないスキルがあります。選択を解除するか、パソコンで復元してください。
合计 {0} 字，长技能会按剩余额度截短。|{0} characters in total. Long skills will be shortened to fit.|合計{0}文字です。長いスキルは残りの枠に合わせて短縮します。
每次最多引用 15,600 字技能正文给 {0}，不执行脚本或附带工具。|Each request sends up to 15,600 characters of skill instructions to {0}. Scripts and bundled tools never run.|1回につき最大15,600文字のスキル説明を {0} に送ります。スクリプトや付属ツールは実行しません。
全部写作|All writing skills|すべての執筆スキル
没有符合当前筛选的技能。|No matching skills.|条件に合うスキルがありません。
可切换到「其他工具」。|Try Other tools.|「その他のツール」もご確認ください。
最多选 6 个。先移除一项，再试一次。|Select up to 6 skills. Remove one to make room.|最大6件です。1件外してから追加してください。
移除「{0}」{1} 项，保存后生效。|Removed “{0}” ({1}). Save to apply.|「{0}」の{1}件を外しました。保存すると反映されます。
加入「{0}」{1} 项，保存后生效。|Added “{0}” ({1}). Save to apply.|「{0}」の{1}件を追加しました。保存すると反映されます。
书稿已更新，请重新打开技能面板。|The manuscript changed. Reopen the skills panel.|原稿が更新されました。スキル画面を開き直してください。
本书已选 {0} 个技能，下一次任务生效。|Saved {0} skills for this book. They apply to the next task.|この作品にスキルを{0}件保存しました。次のタスクから適用します。
搭配技能|Combine skills|スキルの組み合わせ
正在读取可用技能…|Loading skills…|スキルを読み込み中…
清空|Clear|すべて外す
快捷搭配|Presets|おすすめの組み合わせ
搜索用途、名称或关键词|Search by purpose, name or keyword|用途・名前・キーワードで検索
搜索技能|Search skills|スキルを検索
按用途筛选|Filter by purpose|用途で絞り込む
按来源筛选|Filter by source|入手元で絞り込む
全部来源|All sources|すべての入手元
保存搭配|Save skills|組み合わせを保存
保存搭配并返回翻译|Save and return to translation|保存して翻訳に戻る
`)
addWords(`
从改稿提炼习惯|Learn from revisions|推敲の癖を読み取る
比较原稿、改定稿、批注和痛点标签，归纳作者改句与塑造人物的规律。|Compare drafts, edits, annotations and issue tags to identify how the author revises sentences and shapes characters.|初稿・改稿・注釈・課題タグを比較し、文の直し方や人物造形の傾向を整理します。
从样文提炼文风|Style from samples|作例から文体を分析
分析样章里的用词、段长和叙述节奏，拆出通用文风和角色偏好。|Study word choice, paragraph length and pacing to separate the author’s style from individual character voices.|作例の語彙・段落の長さ・語りのテンポから、共通の文体と各人物の癖を分けます。
从样文提炼人设|Character traits from samples|作例から人物像を分析
只观察主角如何说话、决策、用人和分配资源，提炼可复用的行为标准。|Study how the protagonist speaks, decides, chooses people and allocates resources to define consistent behavior.|主人公の話し方、判断、人選、資源配分から一貫した行動原則を読み取ります。
长篇分层框架|Structure for long novels|長編小説の設計
梳理世界规则、作者风格、角色约束的优先级与跨章状态记录。|Prioritize world rules, author style and character constraints, then track changes across chapters.|世界のルール、作風、人物の制約に優先順位をつけ、章をまたぐ変化を記録します。
网文选题与立项|Choose a serial concept|連載小説の企画選び
按题材、目标读者、冲突和连载潜力比较选题。不会自动联网抓取榜单。|Compare ideas by genre, audience, conflict and potential for serialization. No online rankings are fetched.|ジャンル・想定読者・対立・連載の可能性から企画を比較します。ランキングは自動取得しません。
通用文风与结构|Style and structure|文体と構成
把情节、分镜和成文分开处理，检查因果、动作与段落节奏。|Work separately on plot, scenes and prose, checking cause and effect, action and paragraph rhythm.|プロット、場面割り、本文を分けて考え、因果関係や動き、段落のリズムを点検します。
中文网文精修|Polish Chinese web fiction|中国語の連載小説を推敲
调整中文叙述、对白和动作，让信息从场景中自然显现。|Refine narration, dialogue and action so details emerge naturally through each scene.|中国語の地の文・会話・動作を整え、場面の中で自然に情報を伝えます。
务实统帅|Pragmatic commander|現実派の指揮官
校准领袖的利益判断、资源边界、用人层级和对亲近者的态度。|Check the leader’s priorities, resources, chain of command and treatment of trusted allies.|指揮官の利害判断、使える資源、人員配置、身近な相手への態度を整えます。
务实主事者|Pragmatic leader|現実派のリーダー
让决策者按现实资源与代价行动，避免逞强和刻意耍狠。|Ground decisions in actual resources and consequences, avoiding empty bravado or forced cruelty.|実際の資源と代償に基づいて判断させ、無理な強がりやわざとらしい冷酷さを抑えます。
将英文小说译成自然中文，核对称谓、专名、文化语境和对白。|Translate English fiction into natural Chinese, checking forms of address, names, cultural context and dialogue.|英語の小説を自然な中国語に訳し、呼称、固有名詞、文化的背景、会話を点検します。
区分日文题材、敬语和省略主语，处理专名、人物关系与中文语序。|Consider genre, honorifics and omitted subjects while adapting names, relationships and word order to Chinese.|ジャンルや敬語、主語の省略を読み取り、固有名詞や人物関係を踏まえて中国語の語順を整えます。
中英转日文|Chinese or English to Japanese|中国語・英語から日本語へ
把中文或英文小说改写为日文连载，调整敬语、句尾和分段。|Adapt Chinese or English fiction into a Japanese serial, refining honorifics, sentence endings and paragraph breaks.|中国語や英語の小説を日本語の連載向けに翻案し、敬語・語尾・段落を整えます。
外语转日文|Translate into Japanese|外国語から日本語へ
按日文小说习惯处理外语叙述、称呼、对白层次和换行。|Adapt narration, forms of address, dialogue registers and line breaks to Japanese fiction conventions.|外国語の地の文や呼称、会話の調子、改行を日本語の小説に合わせます。
英文小说写作与改写|Write and adapt English fiction|英語小説の執筆・翻案
生成或修订英文连载，处理叙述语态、地道对白和平台阅读节奏。|Draft or revise an English serial with a consistent voice, idiomatic dialogue and pacing suited to the platform.|英語の連載を執筆・改稿し、語り口や自然な会話、掲載先に合ったテンポを整えます。
中国历史|Chinese history|中国史
核对历史制度、称谓、器物、社会关系和时代语感。|Check institutions, titles, artifacts, social ties and language against the historical period.|当時の制度、呼称、道具、人間関係、時代に合う言葉遣いを確認します。
日本历史|Japanese history|日本史
核对朝廷、武家、官职和不同时代的叙事习惯。|Check court life, warrior households, official ranks and narrative conventions across eras.|朝廷や武家、官職、時代ごとの語り方を確認します。
西方历史|Western history|西洋史
检查欧洲历史题材中的政治宗教、军制、物质条件与礼仪。|Check European historical settings for politics, religion, military organization, material culture and etiquette.|欧州の歴史を扱う作品の政治・宗教・軍制・物質文化・礼儀作法を確認します。
中式仙侠|Chinese cultivation fantasy|中国仙侠小説
校准修炼、道法、节气和术语，核对法术与时间线边界。|Check cultivation, Taoist arts, seasonal markers and terminology against magical limits and the timeline.|修行・道術・節気・用語を整え、術の限界や時系列と矛盾しないか確認します。
冰火世界设定|World of Ice and Fire|氷と炎の世界設定
参考既有世界观中的地理、势力关系与人物行为边界。|Check established geography, faction relationships and the limits of character behavior.|既存の世界設定をもとに地理、勢力関係、人物の行動範囲を確認します。
Helium 中文语感|Helium Chinese style|Helium の中国語表現
针对 Helium 的中文搭配、对白和句法偏差提供纠偏参考，不切换模型。|Correct common Helium issues in Chinese phrasing, dialogue and syntax while retaining the current model.|モデルは切り替えず、Helium の中国語に見られる語の組み合わせ、会話、構文の癖を補正します。
分步审改策略|Step-by-step editing|段階的な推敲
借鉴分镜、起草和局部精修的分步安排，由当前宿主独立执行。|Use the current client for scene planning, drafting and targeted revisions in separate steps.|現在のクライアントで場面割り、下書き、部分的な推敲を順に進めます。
章节分镜与审校|Chapter scenes and review|章の場面割りと校閲
提炼章节推进、分镜交接和校准原则，不调度其他模型。|Check chapter progression, scene transitions and consistency using the current model alone.|他のモデルを呼び出さず、章の進み方、場面のつながり、整合性を点検します。
小说影视改编|Screen adaptation|小説の映像化
评估小说开篇的改编潜力，提取场景、节拍和镜头设计。只作文字参考。|Assess the opening’s screen potential and outline scenes, beats and shots as text only.|冒頭の映像化の可能性を検討し、場面、展開の節目、カット案を文章で整理します。
短帖与推介文|Short posts and book pitches|短文と作品紹介
改写中日英短帖、连帖和推介文字，不会发布。|Revise posts, threads and pitches in Chinese, Japanese or English. Nothing is published.|中国語・日本語・英語の短文や連続投稿、紹介文を推敲します。投稿は行いません。
中文小说创作|Write Chinese fiction|中国語小説の執筆
参考已安装的小说创作说明，组织章节、情节与正文。|Use the installed fiction-writing guidance to organize chapters, plot and prose.|インストール済みの創作ガイドに沿って、章立て、プロット、本文を整えます。
`)
addWords(`
反重力 Hooks 配置格式异常，已保留原文件。|Invalid Antigravity Hooks configuration. The original file is unchanged.|Antigravity Hooks の形式が正しくありません。元のファイルは変更していません。
反重力中已有不同的同名连接，未覆盖原配置。|A different Antigravity connection uses this name. Its settings were preserved.|同名の別の連携があります。元の設定は変更していません。
反重力 Hooks 使用了链接路径，无法安全修改。|Cannot safely change Antigravity Hooks through a linked path.|Antigravity Hooks のパスがリンクのため、安全に変更できません。
请使用不含命令行特殊字符的本机安装目录。|Use a local installation folder without shell metacharacters.|コマンド用の特殊文字を含まないローカルフォルダに配置してください。
反重力 Hooks 配置过大，已保留原文件。|Antigravity Hooks configuration is too large. The original is unchanged.|Antigravity Hooks の設定が大きすぎるため、元のファイルを保持しました。
反重力 Hooks 正在变动，请重试。|Antigravity Hooks settings changed. Try again.|Antigravity Hooks の設定が変更されました。もう一度お試しください。
桌宠事件路径异常。|Invalid companion event path.|マスコットのイベントパスが無効です。
桌宠事件文件格式异常。|Invalid companion event file.|マスコットのイベントファイルの形式が正しくありません。
已暂停，请切换到反重力部署。|Paused. Switch to Antigravity to resume.|一時停止中です。Antigravity に切り替えてください。
请先部署到反重力。|Switch to Antigravity first.|先に Antigravity に切り替えてください。
需要 Windows 桌宠程序。|Requires the Windows desktop companion.|Windows 版のマスコットが必要です。
此连接已被反重力停用。可断开后重新连接。|Antigravity disabled this connection. Disconnect and reconnect.|Antigravity 側で連携が無効です。一度解除して再接続してください。
连接状态缺失，请断开后重新连接。|Connection status is missing. Disconnect and reconnect.|連携状態が見つかりません。一度解除して再接続してください。
无法读取反重力 Hooks 配置。|Cannot read Antigravity Hooks settings.|Antigravity Hooks の設定を読み込めません。
请指定连接或断开。|Choose whether to connect or disconnect.|接続または解除を選んでください。
无法更新连接，请检查反重力和写作室目录是否可写。|Cannot update the connection. Check write access to the Antigravity and Writing Room folders.|連携を更新できません。Antigravity と執筆室のフォルダに書き込めるか確認してください。
请选择已支持的客户端|Choose a supported client.|対応クライアントを選んでください。
电脑上未找到所选客户端|The selected client was not found on this computer.|パソコンに選択したクライアントが見つかりません。
未连接该本地模型|Could not connect to that local model.|このローカルモデルに接続できません。
请先暂停正在执行的任务，再切换部署。未完成的任务仍需原宿主继续。|Pause running tasks before switching. Resume unfinished tasks with their original client.|実行中のタスクを一時停止してから切り替えてください。未完了のタスクは元の接続先で再開します。
请选择是否联动|Choose whether to link the companion.|マスコットと連携するか選んでください。
请先打开 Windows 版写作室|Open Writing Room for Windows first.|先に Windows 版の執筆室を開いてください。
请先在桌宠设置中开启 Windows 悬浮窗|Enable the Windows overlay in companion settings first.|先にマスコット設定で Windows のデスクトップ表示をオンにしてください。
未检测到桌面悬浮窗，请检查桌宠版本|Desktop overlay not found. Check your companion version.|デスクトップ表示を検出できません。マスコットのバージョンを確認してください。
无效模型名|Invalid model name.|モデル名が正しくありません。
请指定已安装的本地模型|Choose an installed local model.|インストール済みのローカルモデルを選んでください。
导出失败，请检查独立目录和剩余空间|Export failed. Check the destination folder and free space.|書き出しに失敗しました。保存先フォルダと空き容量を確認してください。
部分源稿有变化，请重新扫描确认|Some source files changed. Scan again to review them.|一部の原稿に変更があります。再検索してご確認ください。
发现未完成，原文件未改动，请稍后重试|Scan incomplete. Source files are unchanged. Try again later.|検索が完了しませんでした。元ファイルはそのままです。あとでもう一度お試しください。
源文件已失效，请重新扫描|Source file unavailable. Scan again.|元ファイルが見つかりません。再検索してください。
文件变化或不再可读，请重新扫描|The file changed or is unreadable. Scan again.|ファイルが変更されたか読み込めません。再検索してください。
源稿已变化，请重新扫描后核对|The source changed. Scan again to check it.|原稿が変更されました。再検索してご確認ください。
找不到这份书稿，请刷新|Manuscript not found. Refresh to try again.|原稿が見つかりません。再読み込みしてください。
请先检查书稿状态|Check the manuscript status first.|先に原稿の状態を確認してください。
书稿状态已变化，请重新检查|The manuscript status changed. Check it again.|原稿の状態が変わりました。再度ご確認ください。
此书不是未改动的导入副本，已保留全部内容|This is no longer an unedited import. All content has been preserved.|取り込み直後の状態と異なるため、内容はすべて保持しました。
请在部署电脑上操作本机书稿|Manage local manuscripts on the host computer.|ローカル原稿は接続先のパソコンで管理してください。
请选择是否自动发现|Choose whether to scan automatically.|自動検索を有効にするか選んでください。
请选择书库中的作品|Choose a book from the library.|書庫から作品を選んでください。
书稿状态已变化，不能进行此操作|The manuscript status changed. This action is no longer available.|原稿の状態が変わったため、この操作はできません。
最多选择 6 个技能|Select up to 6 skills.|選択できるスキルは6件までです。
技能名称无效|Invalid skill name.|スキル名が正しくありません。
所选技能已不可用，请重新搭配技能|A selected skill is no longer available. Update your selection.|使用できないスキルがあります。選び直してください。
请选择目标语言|Choose a target language.|翻訳先の言語を選択してください。
请填写简短的目标语言名称|Enter a short name for the target language.|翻訳先の言語名を短く入力してください。
宿主或作品已变更，请刷新后重试|The host or manuscript changed. Refresh and try again.|接続先または作品が変更されました。再読み込みしてお試しください。
当前部署的模型服务不可用|The selected model service is unavailable.|選択中のモデルサービスを利用できません。
本书已有未结束的任务，请先处理|Finish the current task for this book first.|この作品の未完了タスクを先に処理してください。
请先添加正文章节|Add a chapter first.|先に本文を追加してください。
调用上限应为 1 至 200 次|Set the call limit between 1 and 200.|呼び出し上限を1～200回で設定してください。
翻译要求请控制在 8000 字以内|Keep translation instructions within 8,000 characters.|翻訳の指示は8,000文字以内にしてください。
`)
addWords(`
技能语言 · {0}|Skill language · {0}|スキル言語・{0}
已自动换版 {0} 项|Auto-switched · {0}|自動切替 {0} 件
无匹配版本，已停用 {0} 项|No matching version · {0} inactive|対応版なし・{0}件無効
保存会替换原组合并移除 {0} 项停用技能。取消可保留原选择。|Saving replaces your selection and drops {0} inactive skills. Close without saving to keep them.|保存すると元の組み合わせを置き換え、無効なスキル{0}件を外します。残すには保存せず閉じてください。
保存后将以当前语言的组合替换原选择。|Saving replaces the original selection with this language’s versions.|保存すると、元の選択を現在の言語の組み合わせに置き換えます。
未改动时保留原选择。切换语言会重新匹配。|Your original selection is kept until you edit it. Versions follow your interface language.|変更しない限り元の選択を保持します。表示言語に応じて対応版に切り替わります。
{0} · 非当前语言|{0} · Switch language to use|{0}・言語切替で利用可
已保留原选择，当前启用 {0} 个技能。|Original selection kept. Active skills · {0}.|元の選択を保持しました。有効なスキルは{0}件です。
当前没有可用版本，本次使用基础翻译指令。|No version is available in this language. Standard translation instructions will apply.|この言語に対応する版がないため、標準の翻訳指示を使います。
`)
addWords(`
保存并移除停用项|Save and drop inactive skills|無効な項目を外して保存
已停用：{0}|Inactive · {0}|無効・{0}
`)
addWords(`
所选技能的语言版本已更改，请重新选择|A selected skill changed language. Choose your skills again.|選択したスキルの言語が変わりました。選び直してください。
只能选择当前语言的技能|Choose skills in the current interface language.|現在の表示言語に対応するスキルを選んでください。
技能列表已更改，请刷新后重试|The skill list changed. Refresh and try again.|スキル一覧が変わりました。再読み込みしてお試しください。
`)
