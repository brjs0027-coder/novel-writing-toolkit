'use strict'
addWords(`
短篇|Short story|短編
中篇|Novella|中編
长篇|Novel|長編
超长篇|Epic novel|超長編
系列|Series|シリーズ
逐项发起，结果由你决定。|Start one task at a time and decide what to keep.|作業を一つずつ依頼し、採用する内容を自分で決めます。
每次一章，路线、初稿、定稿均停下审阅。|Work one chapter at a time. Pause to review the direction, draft and final version.|一章ずつ進め、展開案、初稿、最終稿の各段階で確認します。
自动推演、审稿和修订，每章提交之前停下。|Simulate events, review and revise automatically. Pause before saving each chapter.|展開の検討から講評、推敲まで自動で行い、各章を保存する前に停止します。
按章推进，每逢第 5 的倍数章暂停复盘。|Write chapter by chapter. Pause for review every fifth chapter.|一章ずつ執筆し、第5章、第10章のように5章ごとに停止して振り返ります。
在限定章数和调用预算内连续推进，重大风险暂停。|Continue within the chapter and call limits. Pause for major decisions.|章数と呼び出し回数の上限内で進め、重大な判断が必要な場合は停止します。
我的书架|My bookshelf|本棚
写新书|New book|新作を書く
导入作品|Import book|作品を読み込む
作品数 · {0}|Books · {0}|作品数 · {0}
{0} 章 · {1} 字|Chapters · {0}　Characters · {1}|全{0}章 · {1}字
写一本新书|Start a new book|新作を始める
书名|Book title|書名
暂时不取名也可以|You can name it later|タイトルは後からでも設定できます
一句灵感、人物或想写的场面|An idea, a character or a scene|アイデアや登場人物、書きたい場面
篇幅|Length|作品の長さ
每章目标字数|Target characters per chapter|1章あたりの目標文字数
不可改变的设定与方向|Fixed story details and direction|変更できない設定と方向性
自主权限|AI autonomy|AIの裁量
先建书，自己写|Create and write myself|作成して自分で書く
建书并配置创作|Create and set up AI writing|作成してAI執筆を設定
上传稿件|Upload manuscript|原稿をアップロード
上传 TXT、Markdown 或写作室作品包。|Upload a TXT file, Markdown file or Studio book package.|TXT、Markdown、または執筆室の作品パッケージを読み込みます。
上传 TXT 或 Markdown。|Upload a TXT or Markdown file.|TXTまたはMarkdownファイルを読み込みます。
按「第几章」和 Markdown 标题拆章，创建独立作品。|A new book is created with chapters split at Chinese chapter labels and Markdown headings.|「第1章」などの見出しやMarkdownの見出しで章を分け、新しい作品を作成します。
作品名（可选）|Book title (optional)|作品名（任意）
也可以直接粘贴作家助手里的正文|Or paste your manuscript here from your writing app|作家助手などで書いた本文を直接貼り付けることもできます
导入到新书|Import as new book|新しい作品として読み込む
从旧书库复制|Copy from the previous library|旧ライブラリからコピー
章节数 · {0}|Chapters · {0}|全{0}章
请选择文件或粘贴正文|Choose a file or paste your manuscript.|ファイルを選択するか本文を貼り付けてください。
跳转章节|Go to chapter|章を移動
章号|Chapter number|章番号
跳转|Go|移動
新增章节|Add chapter|章を追加
章名|Chapter title|章タイトル
正文（可从作家助手粘贴）|Text (you can paste from your writing app)|本文（作家助手から貼り付け可）
开始写作|Start writing|執筆を始める
纸张与排版|Page and typography|用紙と組版
字号|Font size|文字サイズ
行距|Line spacing|行間
无衬线字体|Sans serif|ゴシック体
切换主题|Change theme|テーマを変更
切换昼夜|Toggle light and dark|ライト・ダーク切替
完成|Done|完了
作品工具|Book tools|作品ツール
找回桌宠|Find companion|デスクトップペットを呼び戻す
桌宠设置|Companion settings|ペット設定
导出全书 TXT|Export book as TXT|全編をTXTで書き出す
复制本章|Copy chapter|この章をコピー
在本章后分支|Branch after this chapter|この章から分岐
导入新书|Import new book|新作を読み込む
手机接续|Pair phone|スマホと連携
创作偏好|Writing preferences|執筆設定
导出作品包|Export book package|作品パッケージを書き出す
备份整座书库|Back up entire library|全作品をバックアップ
清除阅读缓存|Clear reading cache|閲覧キャッシュを消去
重新同步|Sync again|再同期
草稿缓存在当前浏览器。整库备份在电脑本地保存，包含所有历史版本。作品包包含本书版本、批注和任务记录，导入时新建副本并重置技能与学习授权。|Drafts are cached in this browser. Full library backups stay on your computer and include all versions. A book package includes versions, notes and task history. Importing creates a copy and resets skills and learning permissions.|下書きはこのブラウザに保存されます。ライブラリ全体のバックアップはパソコンに保存され、すべての版を含みます。作品パッケージには本作の各版、注釈、タスク履歴が含まれます。読み込むと複製が作られ、スキルと学習の許可が初期化されます。
已同步|Synced|同期しました
已清除最近阅读快照与配对凭据，未发送的草稿保留。继续使用会重新缓存。|Cleared the last reading snapshot and pairing credentials. Unsent drafts remain. A new cache will be created as you work.|直近の閲覧データとペアリング情報を消去しました。未送信の下書きは残ります。次の利用時に再びキャッシュされます。
已通过完整性校验。备份位置 {0}|Backup verified and saved to {0}|整合性を確認し、{0} にバックアップを保存しました。
创建独立分支|Create a separate branch|独立した分岐を作成
从最初灵感重写，沿用所选方向。|Start again from the original idea and follow the selected direction.|元のアイデアから、選んだ方向に沿って書き直します。
复制截至当前章的正文和记忆。两个分支此后独立保存。|Copy the text and story memory through this chapter. Each branch will be saved separately.|この章までの本文と記憶を複製し、以後は別々に保存します。
新书名|New book title|新しい書名
创建并打开|Create and open|作成して開く
已连接电脑端。请在电脑上关闭接续。|Connected. Disconnect from the computer.|パソコンと接続中です。連携の解除はパソコン側で行ってください。
在同一可信 Wi-Fi 内使用。配对设备能读写书库并发起 AI 任务。连接采用局域网 HTTP，8 小时后失效，电脑需保持运行。|Use the same trusted Wi-Fi network. Paired devices can read and edit your library and start AI tasks. This local HTTP connection expires after 8 hours. Keep the computer running.|信頼できる同じWi-Fiに接続してください。ペアリングした端末では作品の閲覧や編集、AIタスクの開始が可能です。LAN内のHTTP接続は8時間で切れます。パソコンは起動したままにしてください。
开启并生成新码|Enable and get new code|有効にして新しいコードを発行
断开所有手机|Disconnect all phones|すべてのスマホを切断
扫码接续|Scan to pair|スキャンして接続
已关闭接续|Phone pairing disabled|スマホ連携を解除しました
作品名|Book title|作品名
灵感与创作意图|Inspiration and intent|着想と執筆の意図
系列名|Series title|シリーズ名
接续的前作|Previous book|前作
不引用其他作品|No previous book|他の作品を参照しない
自主程度|AI autonomy|AIの裁量
章纲每次变更均需我审阅|Let me review every change to the chapter outline|章構成を変更するたびに確認する
新章入库前一律暂停|Always pause before saving a new chapter|新しい章を保存する前に必ず停止する
低分新章最多审改轮数|Max revision rounds for low-scoring chapters|評価の低い新章を見直す最大回数
核心设定与红线（模型语义审查）|Core rules and limits for the model to check|基本設定と禁止事項（モデルが意味を確認）
正文禁用词（每行一个，程序拦截 AI 定稿）|Banned words, one per line. Any match blocks AI finalization.|本文の禁止語（1行に1語。含まれているAI原稿の確定を防ぎます）
叙事口吻与偏好|Narrative voice and preferences|語り口と好み
学习本书的手动修改，并在后续任务引用改前、改后片段|Use my edits in this book as before-and-after examples in future tasks|この作品で手直しした箇所の修正前後を今後のタスクで参照する
最多保留最近 12 对片段。关闭并保存后清除样本。已记录 {0} 对。|The latest 12 pairs are kept. Turn this off and save to clear them. Saved pairs · {0}|直近の12組まで保存します。オフにして保存すると消去されます。現在{0}組を記録中です。
检查样本|Review examples|例を確認
清除所有样本|Clear all examples|すべての例を消去
搭配技能|Combine skills|スキルを組み合わせる
保存偏好|Save preferences|設定を保存
恢复以前的大纲与设置|Restore earlier outline and settings|以前の構成と設定を復元
偏好已保存|Preferences saved|設定を保存しました
已恢复大纲与偏好|Outline and preferences restored|構成と設定を復元しました
请在电脑端设置技能，手机会沿用本书搭配。|Choose skills on your computer. Your phone uses this book’s selection.|スキルはパソコンで設定してください。スマホでもこの作品の組み合わせが使われます。
本机共 {0} 个技能。最多选 6 个，每个取前 2,600 字符作为写作参考发送给 {1}，不执行附带脚本。|Local skills · {0}. Select up to 6. The first 2,600 characters of each will be sent to {1} as writing references. Scripts will not run.|この端末には{0}個のスキルがあります。最大6個を選べます。各スキルの冒頭2,600文字を執筆資料として{1}に送信します。付属スクリプトは実行しません。
搜索技能|Search skills|スキルを検索
保存搭配|Save selection|組み合わせを保存
最多选择 6 个|Select up to 6 skills.|選択できるのは6個までです。
故事大纲|Story outline|物語の構成
灵感|Inspiration|着想
还没有写下灵感|No idea recorded yet.|アイデアはまだありません。
续排章纲|Extend outline|章構成の続きを作る
探索三条路线|Explore three directions|3つの展開を探る
手动编排|Edit outline|手動で編集
偏好与红线|Preferences and limits|好みと禁止事項
比较故事走向|Compare story directions|物語の展開を比較
沿此方向另开分支|Branch in this direction|この方向で分岐を作る
世界规则|World rules|世界のルール
人物和关系|Characters and relationships|人物と関係
主线与结局|Main plot and ending|本筋と結末
后续调整建议|Suggested adjustments|今後の調整案
读正文|Read chapter|本文を読む
计划|Planned|予定
编排故事|Edit story outline|物語の構成を編集
人物与关系|Characters and relationships|人物と関係
每行一章，格式为 {0}|One chapter per line, formatted as {0}|1行に1章ずつ、{0} の形式で入力
情节|Plot|あらすじ
保存章纲|Save outline|章構成を保存
请检查章号和分隔符|Check the chapter numbers and separators.|章番号と区切り記号を確認してください。
世界档案|Story bible|設定資料
搜人物、地点、物品或事件|Search people, places, items or events|人物、場所、品物、出来事を検索
查历史|View history|履歴を検索
添加设定|Add fact|設定を追加
全部|All|すべて
人物|Characters|人物
知情|Who knows what|認識範囲
关系|Relationships|関係
事件|Events|出来事
规则|Rules|ルール
物品|Items|品物
伏笔|Foreshadowing|伏線
按名称显示当前状态，手动设定优先。点查历史看历次变化。|Current status is shown by name. Your entries take priority. View history to see previous changes.|名前ごとに現在の状態を表示し、手動設定を優先します。「履歴を検索」で過去の変化を確認できます。
匹配记录 · 最近 500 条|Matches · Latest 500 entries|検索結果 · 直近500件
作者标记|Author’s note|作者の記録
已回收|Resolved|回収済み
预计第 {0} 章回收|Payoff planned for chapter {0}|第{0}章で回収予定
请核对|Check|要確認
看原文|View source|原文を表示
更新状态|Update status|状態を更新
移除|Remove|削除
还没有这类档案。可手动添加，也可在写作助手里对已有章节提取记忆。|No entries yet. Add a fact or extract memories from existing chapters with the writing assistant.|該当する記録はまだありません。手動で追加するか、執筆アシスタントで既存の章から記憶を抽出できます。
标记作品事实|Record a story fact|作品の事実を記録
分类|Category|分類
名称（同名同类更新状态）|Name (same name and category updates the entry)|名前（同名・同分類の記録は更新）
内容|Details|内容
起始章，0 表示开篇前|First chapter, 0 for before the story|開始章（0は物語の開始前）
回收章，0 表示无|Payoff chapter, 0 for none|回収章（0は指定なし）
保存标记|Save fact|記録を保存
移除这条档案？|Remove this entry?|この記録を削除しますか？
会保留章节正文。同名的旧记录可能重新显示。|The chapter text will stay intact. Earlier entries with this name may reappear.|本文は残ります。同名の過去の記録が再表示される場合があります。
返回|Back|戻る
全文检索|Search entire book|全文検索
输入原文中的词句|Enter a word or phrase from the book|本文の語句を入力
查找|Find|検索
未找到匹配段落|No matching passages.|該当する段落が見つかりません。
删改前|Before edits|変更前
无|None|なし
新增或改写|Added or rewritten|追加・書き換え
另一端修改了这一章|This chapter changed on another device|別の端末でこの章が変更されました
左侧为书库当前版本，右侧为此设备的草稿。可编辑合并后的稿件，也可把草稿另存一章。|The library version is on the left and this device’s draft is on the right. Merge your edits on the right or save the draft as a new chapter.|左がライブラリの最新版、右がこの端末の下書きです。右側で内容を統合するか、下書きを別の章として保存できます。
使用书库版本|Use library version|ライブラリ版を使う
草稿另存一章|Save draft as new chapter|下書きを別の章に保存
按右侧稿保存|Save right-hand draft|右側の原稿を保存
本地校对|Local proofreading|ローカル校正
{0} 字 · {1} 段|Characters · {0}　Paragraphs · {1}|{0}字 · {1}段落
未发现禁用词、整段重复、超长段落或成对符号数量异常。|No banned words, repeated or overly long paragraphs, or mismatched punctuation found.|禁止語、重複段落、長すぎる段落、括弧の数の不一致は見つかりませんでした。
人物动机、剧情因果和文风需要结合上下文审阅。|Review character motives, cause and effect, and style in context.|人物の動機、因果関係、文体は前後の文脈と合わせて確認してください。
配置 AI 审稿|Set up AI review|AI講評を設定
还没有章节|No chapters yet.|まだ章がありません。
历史版本|Version history|変更履歴
每次保存前都会存档。点击一条记录，与当前正文对照。|A version is kept before each save. Select one to compare it with the current text.|保存のたびに直前の版が記録されます。選択して現在の本文と比較できます。
{0} 字|{0} characters|{0}字
本章还没有历史版本。|This chapter has no earlier versions.|この章にはまだ以前の版がありません。
版本对照|Compare versions|版を比較
恢复此版|Restore this version|この版を復元
查看整章|View full chapter|章全体を表示
已恢复，覆盖前的版本仍在历史中|Restored. The previous text is still in version history.|復元しました。上書き前の版は履歴に残っています。
让主角暂时离场。根据本章结束时的知识边界，推演三条幕后事件链及其进入主线的方式。可在下方指定人物、势力和时间跨度。结果作为备选，可选一路用于后续创作。|Step away from the protagonist. Explore three offstage developments based on what each character knows at the chapter’s end, and how they might affect the main plot. Specify characters, factions or a time span below. You can choose one path to develop.|主人公のいない場面を考えます。章末で各人物が知っていることをもとに、舞台裏の出来事と本筋への影響を3通り検討します。人物、勢力、期間を指定し、後の執筆に使う案を選べます。
只替换刚刚选中的文字。对照确认后才写入，保留原文版本。|Only the selected text will change, after you compare and approve it. The original stays in version history.|選択した箇所だけを、比較して承認した後に置き換えます。原文は履歴に残ります。
从灵感或全书进度出发。没有可用章纲时先规划，每章独立推演、起草、审稿、修订，再归档可核验的记忆。|Start from your idea or current progress. Create an outline if needed. For each chapter, explore events, draft, review, revise and record facts backed by the text.|アイデアや現在の進捗から始め、必要なら章構成を作ります。章ごとに展開を検討し、下書き、講評、推敲を経て、本文で確認できる事実を記録します。
比较三条因果路线，生成世界规则、人物关系和可调整的章纲。等你审阅后再合入。|Compare three possible chains of events and draft world rules, relationships and an editable chapter outline. Review them before applying.|因果関係の異なる3つの展開を比較し、世界のルール、人物関係、編集可能な章構成を作ります。確認後に反映します。
在书末新增一章，经过推演、审稿和修订。已有正文保持原样。|Plan, draft, review and revise a new chapter at the end of the book. Existing text stays intact.|物語の続きとなる一章の展開を考え、執筆、講評、推敲して末尾に追加します。既存の本文は変わりません。
从作者、编辑、普通读者和资深读者视角审阅当前章，输出具体问题和修改建议。|Review this chapter as an author, editor, casual reader and experienced reader. Get specific issues and suggestions.|作者、編集者、一般読者、読み慣れた読者の視点でこの章を読み、具体的な問題と改善案を示します。
结合当前章、批注和要求，先审后改。定稿需你确认，原文保存在历史版本中。|Review this chapter against your notes and instructions, then revise it. You approve the final text. The original stays in version history.|この章と注釈、要望を踏まえて講評し、本文を修正します。最終稿は承認後に反映され、原文は履歴に残ります。
针对本章和已有设定提问，答案留在任务记录里，正文保持原样。|Ask about this chapter and the established story details. Answers stay in task history without changing your text.|この章や既存の設定について質問できます。回答はタスク履歴に残り、本文は変わりません。
从当前章开始逐章提取有原文依据的事实。更新摘要与自动记忆，保留手动标记。|Starting here, extract facts supported by each chapter. Update summaries and automatic memory while keeping your own entries.|この章から順に、本文に根拠のある事実を抽出します。要約と自動記憶を更新し、手動の記録は残します。
请先打开正文|Open a chapter first.|先に本文を開いてください。
辅助模式|Assisted mode|補助モード
当前只执行单步任务。|Only single-step tasks are available in this mode.|現在は単発のタスクのみ実行できます。
构思与规划|Develop a plan|構想と計画
续写一章|Write next chapter|次の章を書く
调整权限|Adjust permissions|権限を変更
请选择 1 至 4200 字符|Select 1 to 4,200 characters.|1〜4,200文字を選択してください。
从全书第 {0} 章开始|Starting at chapter {0}|第{0}章から開始
{0} 个技能 · {1} 字目标|Skills · {0}　Target · {1} characters|スキル{0}個 · 目標{1}字
本章批注 · {0} 条|Chapter notes · {0}|この章の注釈 · {0}件
全章|Entire chapter|章全体
暂无批注，仍可填写修改要求。|No notes yet. You can still enter revision instructions.|注釈がなくても、修正の要望を入力できます。
你的问题|Your question|質問
本次要求（可选）|Instructions (optional)|今回の要望（任意）
本次章数|Number of chapters|今回の章数
最多调用次数|Maximum AI calls|呼び出し上限
开始时间|Start time|開始時刻
立即执行|Start now|今すぐ
15 分钟后|In 15 minutes|15分後
1 小时后|In 1 hour|1時間後
8 小时后|In 8 hours|8時間後
仅使用 {0}。|Uses only {0}.|{0}のみを使います。
使用电脑本机的模型服务。|The model runs on your computer.|パソコン上のローカルモデルを使います。
将相关书稿、要求、记忆与所选技能发送至已登录的宿主，可能使用云端额度。|Relevant text, instructions, memory and selected skills will be sent to the signed-in host. Cloud usage may apply.|関連する原稿、要望、記憶、選択したスキルをログイン中の接続先に送ります。クラウドの利用枠を消費する場合があります。
页面关闭后由电脑继续运行。暂停在当前调用结束时生效。|The computer keeps working after this page closes. Pausing takes effect after the current call finishes.|ページを閉じてもパソコンで処理が続きます。一時停止は現在の呼び出しが終わると有効になります。
权限与红线|Permissions and limits|権限と禁止事項
提交给 {0}|Send to {0}|{0}に送信
预计 {0} 次，追加审改会占用更多次数。达到上限自动暂停。|Estimated calls · {0}. Extra review and revision rounds require more calls. Work pauses at the limit.|呼び出しは約{0}回です。追加の講評や推敲で回数が増えます。上限に達すると自動で停止します。
请检查章数|Check the chapter count.|章数を確認してください。
调用次数应为 1 到 200|Set the call limit between 1 and 200.|呼び出し回数は1〜200回に設定してください。
目标语言|Target language|翻訳先の言語
译本编号|Translation ID|翻訳版ID
当前分块|Current section|現在の分割単位
分块总数|Total sections|分割数
修订后|Revised text|修正後
人物知识边界|What each character knows|各人物の認識範囲
备选事件链|Possible sequences of events|出来事の展開案
时间与行动|Timing and actions|時系列と行動
传入主线|How it reaches the main plot|本筋への影響経路
连锁影响|Ripple effects|波及効果
四方意见|Four perspectives|4つの視点
逐句审阅|Line-by-line review|一文ごとの講評
自评（满分 100）|Self-assessment (out of 100)|自己評価（100点満点）
创作机会|Story opportunities|展開の可能性
修订取舍|Revision decisions|修正の判断
下章建议|Next chapter suggestions|次章への提案
需注意|Watch for|注意点
章节正文|Chapter text|章の本文
内容提要|Summary|要約
事实与证据|Facts and evidence|事実と根拠
原文|Original text|原文
状态|Status|状態
类别|Type|種類
名称|Name|名前
回收章|Payoff chapter|回収章
人物推演|Character decisions|人物の行動予測
幕后进展|Offstage developments|舞台裏の進展
候选方向|Possible directions|展開案
冲突与代价|Conflict and cost|対立と代償
权衡|Trade-offs|得失
选择|Choice|選択
理由|Reason|理由
人物设计|Character design|人物設定
章节规划|Chapter plan|章構成
原句|Original passage|原文
问题|Issue|問題点
修改建议|Suggested revision|修正案
回复|Answer|回答
原始返回|Raw response|元の応答
是|Yes|はい
否|No|いいえ
继续审稿|Continue review|講評を続ける
确认采用|Approve|採用する
增加 3 次并继续|Add 3 calls and resume|3回追加して再開
从此步继续|Resume here|ここから再開
暂停|Pause|一時停止
创作过程 · {0}|Task progress · {0}|執筆の進行 · {0}
第 {0} / {1} 章|Chapter {0} / {1}|第{0}章 / 全{1}章
未能解析|Unrecognized response|解析できません
刷新|Refresh|更新
已完成 {0} 章|Chapters complete · {0}|{0}章完了
打开独立译本|Open translated book|翻訳版を開く
已调用 {0} / {1} 次|Calls · {0} / {1}|呼び出し · {0} / {1}回
{0} tokens（含缓存）|{0} tokens including cached tokens|{0}トークン（キャッシュ含む）
宿主未报告用量|No usage reported by host|接続先からの使用量報告なし
计划于 {0}|Scheduled for {0}|{0}に実行予定
停止任务|Stop task|タスクを停止
阅读该章|Read chapter|この章を読む
读取中…|Loading…|読み込み中…
任务已入队。可以关闭窗口，在写作助手的任务页查看。|Task queued. You can close this window and check Tasks in the writing assistant.|タスクを予約しました。この画面を閉じても執筆アシスタントのタスク一覧で確認できます。
接着问|Ask a follow-up|続けて質問
采用思路 · {0}|Use idea · {0}|この案を使う · {0}
原文与 AI 修改对比|Original vs. AI revision|原文とAI修正案を比較
查看初稿与定稿差异|Compare draft and final text|初稿と最終稿を比較
输入 {0} 字符 · 输出 {1} 字符|Input · {0} characters　Output · {1} characters|入力{0}文字 · 出力{1}文字
复制|Copy|コピー
已连接|Connected|接続中
有新版本|New version available|新しい版があります
任务{0}|Task · {0}|タスク · {0}
离线阅读|Reading offline|オフライン閲覧
提问会引用本章最近三轮对话|The last three exchanges in this chapter will be included.|この章の直近3往復の会話を参照します。
作者|Author|作者
编辑|Editor|編集者
普通读者|Casual reader|一般読者
资深读者|Experienced reader|熟練読者
自主创作|Autonomous writing|自律執筆
规划|Planning|計画
审稿|Review|講評
按批注修订|Revise with notes|注釈に沿って修正
整理记忆|Organize memory|記憶を整理
对话|Chat|対話
续写新章|Write next chapter|次の章を執筆
翻译全文|Translate book|全文翻訳
幕后推演|Offstage simulation|舞台裏のシミュレーション
选段精修|Polish selection|選択箇所を推敲
翻译|Translate|翻訳
构思与大纲|Concept and outline|構想と章構成
推演与初稿|Simulation and draft|展開の検討と初稿
多视角审稿|Multi-perspective review|複数の視点から講評
修订与归档|Revision and archiving|推敲と記録
提取记忆|Extract memories|記憶を抽出
写作对话|Writing chat|執筆チャット
手动编辑|Manual edit|手動編集
回溯前|Before restore|復元前
选段精修前|Before polishing|推敲前
AI 修订前|Before AI revision|AI修正前
AI 初稿|AI draft|AI初稿
作家助手原文|Original manuscript|作家助手の原稿
{0} · 已译 {1}/{2} 章|{0} · Translated {1}/{2} chapters|{0} · {1}/{2}章を翻訳済み
下一步为第 {0} 章第 {1}/{2} 块|Next · Chapter {0}, section {1}/{2}|次は第{0}章の{1}/{2}ブロック
独立译本已存入书架。|The translated book is on your bookshelf.|翻訳版を別の作品として本棚に保存しました。
已达调用上限。|Call limit reached.|呼び出し上限に達しました。
已暂停。|Paused.|一時停止しました。
{0} 调用失败（{1}）。请检查登录、网络、模型名称和额度。|Call to {0} failed ({1}). Check sign-in, network, model name and quota.|{0}の呼び出しに失敗しました（{1}）。ログイン、通信、モデル名、利用枠を確認してください。
本步未写入|Step not saved|この手順は未保存です
重大取舍|Decision required|重要な判断が必要です
缺少有效字段 {0}|Missing or invalid field · {0}|項目が未入力または無効です · {0}
请核对成对符号 {0}|Check paired punctuation {0}|記号 {0} の対応を確認してください
请审阅路线与章纲|Review the direction and chapter outline.|展開案と章構成を確認してください。
初稿完成，可先阅读再进入审稿|The draft is ready. You can read it before starting the review.|初稿が完成しました。講評の前に内容を確認できます。
仅替换选中段落。请核对原句与修订后采用。|Compare the revision with the original before approving. Only the selection will change.|原文と修正案を確認してから採用してください。選択範囲だけを置き換えます。
请审阅定稿，再决定是否写入|Review the final text before saving.|最終稿を確認し、保存するか決めてください。
未知任务|Unknown task.|不明なタスクです。
本书已有未结束的任务，请先处理|Finish or stop the existing task for this book first.|この作品の進行中のタスクを先に完了または停止してください。
未安装部署宿主|Host application is not installed.|接続先のアプリがインストールされていません。
调用上限应为 1 至 200 次|Set the call limit between 1 and 200.|呼び出し上限は1〜200回に設定してください。
要求及选段合计请控制在 8000 字内|Keep your instructions and selection within 8,000 characters combined.|要望と選択範囲は合わせて8,000文字以内にしてください。
辅助模式下请单步操作，或将权限调整为协作及以上|Use single steps in assisted mode or select collaborative mode or higher.|補助モードでは単発で実行するか、共同執筆以上に変更してください。
请写下问题|Enter a question.|質問を入力してください。
原句已变化，请重新选段|The text changed. Select the passage again.|原文が変わりました。もう一度選択してください。
书稿或设定已变更。已保留返回结果，请从最新版本重新执行。|The manuscript or settings changed. The response was kept. Run again from the latest version.|原稿または設定が変更されました。応答は保存済みです。最新版から再実行してください。
部署已变化，请返回原宿主或结束任务|The deployment changed. Return to the original host or stop the task.|接続先が変更されました。元の接続先に戻すかタスクを終了してください。
选段原文发生变化，请停止任务并重新选择|The selected text changed. Stop this task and select again.|選択箇所が変わりました。タスクを停止し、再選択してください。
修订稿含禁用词，不能采用|The revision contains banned words and cannot be applied.|修正案に禁止語が含まれるため採用できません。
命中禁止词，不能合入。请修正要求后重试。|Banned words prevented the merge. Adjust the instructions and try again.|禁止語のため反映できません。要望を修正して再試行してください。
章节顺序已改变|The chapter order changed.|章の順序が変更されました。
已完成阶段目标，请检查后继续|Milestone reached. Check the result before continuing.|区切りまで完了しました。確認後に再開してください。
停止后不再写入新结果|New results will not be saved after stopping.|停止後は新しい結果を保存しません。
已请求暂停，正在进行的调用可能仍计入用量|Pause requested. The current call may still count toward usage.|一時停止を依頼しました。実行中の呼び出しは使用量に含まれる場合があります。
已到调用上限，请明确增加次数|Call limit reached. Add more calls to continue.|呼び出し上限に達しました。再開には回数を追加してください。
状态已变化，请刷新|The status changed. Refresh to continue.|状態が変わりました。更新してください。
结果已保存，尚未合入|Result saved, awaiting merge.|結果を保存しました。まだ本文には反映していません。
已到调用上限，未继续消耗|Call limit reached. No further calls were made.|上限に達したため、追加の呼び出しは行っていません。
上次调用中断，请核对用量后继续|The previous call was interrupted. Check usage before resuming.|前回の呼び出しが中断されました。使用量を確認して再開してください。
本章超过 3 万字符，请拆章后处理，系统不会截断改写|This chapter exceeds 30,000 characters. Split it before revising. The text will not be truncated.|3万文字を超えているため章を分割してください。本文を途中で切って書き換えることはありません。
本次资料过多，请减少技能或拆分过长的章节|Too much context. Select fewer skills or split long chapters.|資料が多すぎます。スキルを減らすか長い章を分割してください。
缺少候选走向|Missing story directions.|展開案がありません。
路线标注缺失|Missing direction details.|展開案の詳細がありません。
无章纲|Missing chapter outline.|章構成がありません。
章纲不完整|Incomplete chapter outline.|章構成が不完全です。
稿件过短|The draft is too short.|原稿が短すぎます。
未返回具体审稿意见|No specific review feedback returned.|具体的な講評が返されませんでした。
缺少档案|Missing story records.|設定資料がありません。
记忆格式错误|Invalid memory format.|記憶の形式が正しくありません。
缺少事件链|Missing event sequences.|出来事の流れがありません。
事件链不完整|Incomplete event sequence.|出来事の流れが不完全です。
翻译已停止，已完成的章节仍在译本中。|Translation stopped. Completed chapters remain in the translated book.|翻訳を停止しました。翻訳済みの章は翻訳版に残っています。
原书或宿主已变化，保留既有译文，请重新开始。|The source book or host changed. Existing translations were kept. Start again.|原作または接続先が変更されました。翻訳済みの内容は残ります。やり直してください。
部署宿主未安装。请在电脑端安装或指定正确部署。|The host is unavailable. Install it on your computer or choose another deployment.|接続先が見つかりません。パソコンにインストールするか、別の接続先を選択してください。
Claude 拒绝请求或额度不可用|Claude declined the request or has no available quota.|Claudeがリクエストを拒否したか、利用枠がありません。
宿主未返回完整结果|The host returned an incomplete response.|接続先から完全な結果が返されませんでした。
输出应为 JSON 对象|The response must be a JSON object.|応答はJSONオブジェクトである必要があります。
禁用词|Banned word|禁止語
整段重复|Repeated paragraph|段落の重複
存在长段超过 520 字，可检查换气位置|A paragraph exceeds 520 characters. Consider splitting it.|520文字を超える段落があります。区切る位置を確認してください。
可能残留模型说明|Possible leftover model commentary|AIの説明が残っている可能性があります
分块记录不完整，已停止合并|Merge stopped because a translation section is missing.|分割データに欠落があるため結合を停止しました。
开始时间须在七天以内|Schedule within the next seven days.|7日以内の開始時刻を指定してください。
独立译本已修改，未覆盖。请停止此任务，重新建立译本。|The translated book has changed. It was left intact. Stop this task and create a new translation.|翻訳版が変更されたため上書きしませんでした。タスクを停止して新しい翻訳版を作成してください。
翻译任务状态已变化|The translation task status changed.|翻訳タスクの状態が変わりました。
译后单章超过 50 万字符，请拆章后重试|The translated chapter exceeds 500,000 characters. Split it and try again.|翻訳後の章が50万文字を超えています。章を分割して再試行してください。
译文与原文段数不符，请重试当前分块|Paragraph counts differ. Retry this section.|原文と訳文で段落数が違います。この部分を再試行してください。
译文存在空段、异常换行或异常扩写|The translation contains empty paragraphs, unusual line breaks or excessive additions.|訳文に空の段落、不自然な改行、または過度な加筆があります。
译文段落顺序错误，请重试当前分块|Translated paragraphs are out of order. Retry this section.|訳文の段落順が違います。この部分を再試行してください。
译文没有目标语言文字，请重试当前分块|The translation lacks text in the target language. Retry this section.|指定言語の文字が訳文にありません。この部分を再試行してください。
译文章名缺失或过长|The translated chapter title is missing or too long.|訳文の章タイトルが空か長すぎます。
译文长度异常，请重试当前分块|Unexpected translation length. Retry this section.|訳文の長さが不自然です。この部分を再試行してください。
译本分块长度不一致，未合入|The translated sections have inconsistent lengths and were not merged.|翻訳版の分割データの長さが一致しないため結合していません。
书目变化，请刷新再添加|The book changed. Refresh before adding a chapter.|作品が変更されました。更新してから章を追加してください。
书稿已发生变化，请载入最新版本后重试|The manuscript changed. Load the latest version and try again.|原稿が変更されました。最新版を読み込んで再試行してください。
任务与书稿不匹配|The task belongs to a different manuscript.|タスクと原稿が一致しません。
备份校验失败|Backup verification failed.|バックアップの検証に失敗しました。
宿主已更新，请重新打开页面|The host changed. Reopen this page.|接続先が変わりました。ページを開き直してください。
技能不可用或未授权，请重新选择|A skill is unavailable or unauthorized. Choose again.|使えないスキル、または許可されていないスキルがあります。選び直してください。
更换技能时请单独保存其它设置|Save other settings separately when changing skills.|スキルの変更とその他の設定を分けて保存してください。
来源章号无效|Invalid source chapter number.|参照元の章番号が無効です。
没有找到旧书库|Previous library not found.|旧ライブラリが見つかりません。
没有这部作品|Book not found.|作品が見つかりません。
章号无效|Invalid chapter number.|章番号が無効です。
章纲格式错误|Invalid chapter outline format.|章構成の形式が正しくありません。
请先给前作与本书设置相同系列名|Use the same series title for this book and the previous one.|この作品と前作に同じシリーズ名を設定してください。
请在电脑端设置技能|Choose skills on your computer.|パソコンでスキルを設定してください。
请在部署电脑上操作|Use the computer running Writing Room.|執筆室を実行中のパソコンで操作してください。
请填写名称和内容|Enter a name and details.|名前と内容を入力してください。
请选择从写作室导出的作品包|Choose a book package exported from Writing Room.|執筆室から書き出した作品パッケージを選んでください。
未知部署|Unknown deployment.|不明な接続先です。
单章请控制在 50 万字符内|Keep each chapter within 500,000 characters.|1章あたり50万文字以内にしてください。
另一端已更新，当前草稿仍保留。请比较后再保存。|Another device saved changes. Your draft is safe. Compare versions before saving.|別の端末で更新されました。下書きは残っています。比較してから保存してください。
批注格式错误|Invalid note format.|注釈の形式が正しくありません。
记录已不存在|This record no longer exists.|この記録はすでにありません。
无此操作|Unknown action.|不明な操作です。
disabled 必须是 true 或 false|The disabled setting must be true or false.|disabled には true または false を指定してください。
不支持该界面语言|Unsupported interface language.|この表示言語はサポートされていません。
主题名称、装饰或夜间模式无效|Invalid theme, decorations or dark mode.|テーマ名、装飾、またはダークモードが無効です。
主题字段不完整或包含未知字段|Theme settings contain missing or unknown fields.|テーマ設定の項目に不足または不明なものがあります。
主题配置文件异常，未更改|Invalid theme settings file. Nothing changed.|テーマ設定ファイルが不正なため変更していません。
主题颜色应使用 # 和六位十六进制数字|Use # followed by six hexadecimal digits for theme colors.|テーマ色は # と6桁の16進数で指定してください。
桌宠设置文件异常，未更改|Invalid companion settings file. Nothing changed.|ペット設定ファイルが不正なため変更していません。
缺少主题设置或包含未知字段|Theme settings are missing or include unknown fields.|テーマ設定がないか、不明な項目が含まれています。
`)
