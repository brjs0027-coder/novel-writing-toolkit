'use strict'
addWords(`
规划大纲|Plan an outline|あらすじを作る
根据我的灵感，拟一份大纲。|Draft an outline from my idea.|私のアイデアからあらすじを作って。
写第一章|Write chapter one|第1話を書く
根据我的灵感写第一章。|Write chapter one from my idea.|私のアイデアで第1話を書いて。
交给 AI|Ask AI|AI に頼む
想让 AI 做什么？比如，按批注改这一章…|What would you like AI to do? Try “Revise this chapter using my notes.”|AI に何を頼みますか？ 例「メモに沿ってこの話を直して」
想让 AI 做什么？|What would you like AI to do?|AI に何を頼みますか？
直接说想法，AI 会选合适的 Skill。选中一句，就只改那一句。|Describe your goal. AI will pick Skills for this request. Select text to limit the edit.|やりたいことを伝えると AI が Skill を選びます。選択した部分だけの修正もできます。
正在理解要求、挑选 Skill…|Understanding your request and choosing Skills…|依頼に合う Skill を選んでいます…
正在交给当前 AI…|Sending to your current AI…|接続中の AI に依頼しています…
本次 Skill|Skills for this request|今回の Skill
按批注改稿|Apply my notes|メモに沿って修正
按我的批注改这一章，给我看对比。|Revise this chapter using my notes and show me the changes.|メモに沿ってこの話を修正し、変更点を見せて。
续写下一章|Write next chapter|次の話を書く
接着写下一章，先给我看草稿。|Write the next chapter and show me the draft.|続きを一話書いて、下書きを見せて。
翻译本章|Translate chapter|この話を翻訳
把这一章翻译成|Translate this chapter into|この話の翻訳先は
翻译所选章节|Translate selected chapters|選択した話を翻訳
按这次要求选择 Skill，处理相关章节。原稿保留，可能使用云端额度。|AI chooses Skills and works on the relevant chapters. Originals are kept. Cloud usage may apply.|依頼に合う Skill を選び、対象の話を処理します。原稿は残ります。クラウドの利用枠を消費する場合があります。
没有看懂这次要求，请换一种说法。原稿未改动。|Please rephrase your request. The original is unchanged.|依頼の内容を言い換えてください。原稿は変更されていません。
书稿、部署或技能已变化，请重新提交。|The draft, AI or Skills changed. Please send again.|原稿、接続先の AI または Skill が変わりました。もう一度送信してください。
书架|Bookshelf|本棚
可拖拽 · 可移动|Drag to move|ドラッグで移動
使用教程|How to use|使い方
返回书架|Back to bookshelf|本棚に戻る
返回目录|Chapters|目次に戻る
返回正文|Back to manuscript|本文に戻る
返回续写|Back to writing|続きの執筆に戻る
共 {0} 部作品 · {1} 字|{0} works · {1} characters|全 {0} 作品 · {1} 字
写下第一个故事，或把以前的稿子放进来。|Start a story or import a manuscript.|物語を書き始めるか、原稿を取り込んでください。
上次打开|Last opened|前回開いた作品
修改于 {0}|Edited {0}|更新 {0}
当前 AI · {0}|Current AI · {0}|接続中の AI · {0}
AI 部署|AI connection|AI 接続
重新连接|Reconnect|再接続
更多功能|More tools|その他の機能
导入书稿|Import|原稿を取り込む
全部作品|All works|すべての作品
查找书名或系列|Search by title or series|作品名・シリーズ名で検索
作品排序|Sort books|並べ替え
最近修改|Recently edited|更新日順
按书名|Title|作品名順
按字数|Length|文字数順
没有找到匹配的作品|No matching books|該当する作品がありません
清空搜索|Clear search|検索条件をクリア
还没有作品|No books yet|まだ作品がありません
修改|Edit|修正
取消|Cancel|キャンセル
这一章还是空的|This chapter is empty|この章にはまだ本文がありません
共 {0} 段|{0} paragraphs|全 {0} 段落
选一段修改原文，或写下批注。|Choose a paragraph to edit or annotate.|段落ごとに修正・コメントできます。
给第 {0} 段写批注|Note on paragraph {0}|第 {0} 段落にコメント
修改第 {0} 段|Edit paragraph {0}|第 {0} 段落を修正
同时修改原文|Edit text too|本文も修正
只写批注|Note only|コメントのみ
正文已修改，请先保存这一段。|Save your changes to this paragraph first.|先に本文の変更を保存してください。
这段还没有保存，请先点「保存」或「取消」。|Save or cancel your paragraph edits before moving on.|先にこの段落を保存するか、キャンセルしてください。
已查看|Reviewed|確認済み
写初稿|Draft|下書き
检查稿子|Check the draft|原稿の確認
修改并保存|Revise and save|修正して保存
拟大纲|Plan the outline|構成を考える
整理人物和剧情|Track cast and plot|人物と展開を整理
推演其他人物的行动|Explore other characters’ choices|脇役の行動を考える
让 AI 续写|Continue with AI|AI に続きを書いてもらう
帮我拟大纲|Plan my story|構成を相談
让 AI 写第一章|Draft the first chapter|AI に第 1 章を書いてもらう
查看正在处理的稿件|View work in progress|作業中の原稿を見る
查看正在处理的内容|View progress|進捗を見る
更改写作设置|Writing settings|執筆設定の変更
进度与结果|Progress & results|進捗と結果
回到进度与结果|Back to results|進捗と結果に戻る
让 AI 续写、改稿或翻译后，在这里看进度和结果。需要你决定时，点进去就能看稿。|After asking the AI to write, edit or translate, open an entry here to see the result or review a draft.|AI に執筆・修正・翻訳を依頼すると、ここに進捗が表示されます。項目を開くと原稿や結果を確認できます。
还没有这类档案。打开「写作助手」，点「整理人物和剧情」，让 AI 从已有章节里找。|No entries yet. Open the assistant and select “Track cast and plot” to gather details from existing chapters.|記録がありません。執筆アシスタントの「人物と展開を整理」から既存の章を読み取れます。
AI 还在处理这本书。先到「进度与结果」查看或停止，再来提交。|The AI is working on this book. Check or stop it in Progress & results before trying again.|この作品は処理中です。「進捗と結果」で完了を確認するか、停止してから送信してください。
由 {0} 分章翻译。译文会另存为一本新书，保留原稿。|{0} translates one chapter at a time. Your translation is saved separately from the original.|{0} が章ごとに翻訳します。原稿を残したまま、訳文を別の作品として保存します。
已选 {0} 章|{0} chapters selected|{0} 章を選択中
AI 会想一想，主角不在场的时候，其他人物可能做什么，又会怎样影响后面的故事。你可以挑一个方向继续写。|Explore what the other characters might do offstage and how their actions could affect the story. Choose a direction to follow.|主人公のいないところで他の人物が何をし、物語にどう影響するかを考えます。続きを書く方向を選べます。
AI 会改写你选中的句子。你点了采用，才会替换原句。|The AI rewrites your selection. The original stays until you accept the change.|選択部分を書き直します。採用するまで元の文章は変わりません。
AI 从书末往后写。缺少大纲时会先拟大纲，再写初稿、检查和修改。已有章节保持原样。|The AI continues from the end of the book. It outlines if needed, then drafts, checks and revises. Existing chapters stay as they are.|作品の末尾から続きを書きます。必要なら先に構成を考え、下書き・確認・修正を行います。既存の章は変更しません。
AI 会给出三种故事走向，再整理人物、背景和每章要写的事。你看过后再决定是否采用。|The AI proposes three directions and outlines the characters, setting and chapters. Review before accepting.|展開を 3 案出し、人物、背景、各章の内容を整理します。確認してから採用できます。
AI 直接写下一章，检查后交给你看。已有章节保持原样。|The AI drafts the next chapter and checks it for your review. Existing chapters stay as they are.|次の章を書いて見直し、確認用に提示します。既存の章は変更しません。
AI 会指出这一章哪里读不懂、哪里前后矛盾，并给出修改建议。正文保持原样。|Get suggestions for unclear or inconsistent passages. Your text stays as it is.|分かりにくい箇所や矛盾を指摘し、修正案を出します。本文は変わりません。
AI 会结合你的批注和想法改这一章。你可以逐段对比，决定保留哪一版。|The AI revises the chapter using your notes. Compare each paragraph and choose the version to keep.|コメントや希望に沿って書き直します。段落ごとに見比べて残す方を選べます。
AI 会参考本章和已有设定回答你。回答保存在「进度与结果」，不会改动正文。|The AI uses your chapter and story notes to answer. Find the reply under Progress & results. Your manuscript is unchanged.|本文と設定を参考に回答します。回答は「進捗と結果」に残り、本文は変わりません。
AI 会从你选的章节整理人物经历、剧情和伏笔，放进「世界档案」，方便以后接着写。正文保持原样。|The AI records character histories, events and clues from these chapters in your story archive. Your draft stays unchanged.|選んだ章から人物の経歴、出来事、伏線を整理し、資料に保存します。本文は変更しません。
接下来想写什么？（可选）|What happens next? (optional)|この先の展開（任意）
想写一个什么故事？（可选）|What story do you want to tell? (optional)|書きたい物語（任意）
想重点整理什么？（可选）|What should the AI track? (optional)|重点的に整理したいこと（任意）
想让 AI 重点看哪里？（可选）|What should the AI check? (optional)|重点的に見てほしい箇所（任意）
想让 AI 怎么改？（可选）|How should the AI revise it? (optional)|直してほしい点（任意）
想看看谁接下来会做什么？（可选）|Whose next move should we explore? (optional)|次の行動を考えたい人物（任意）
由 {0} 处理|Handled by {0}|担当 AI · {0}
切换 AI|Switch AI|AI を切り替える
整理几章|Chapters to read|整理する章数
往后写几章|Chapters to write|執筆する章数
AI 会收到相关书稿、设定、要求和所选 Skill，可能使用云端额度。|The AI receives the relevant manuscript, notes, instructions and selected Skills. Cloud usage may apply.|関連する原稿、設定、依頼内容、選んだ Skill を AI に送ります。クラウドの利用枠を消費する場合があります。
请保持启动写作室的 AI 对话可用。|Keep the AI chat that launched Writing Room available.|執筆室を起動した AI チャットを利用できる状態にしてください。
请保持电脑上的写作室运行。|Keep Writing Room running on your computer.|パソコンの執筆室は起動したままにしてください。
比如，让两个人在车站重逢，先别揭开失踪的原因。|For example, have them meet again at the station. Keep the reason for the disappearance a secret for now.|例として、二人を駅で再会させたい。失踪した理由はまだ明かさないで。
第 {0} 至 {1} 章|Chapters {0}–{1}|第 {0} ～ {1} 章
每章约 {0} 字|About {0} characters per chapter|各章 約 {0} 字
这一批已暂停。要继续处理剩下的内容，点「从此步继续」。|Work paused at this point. Select Resume to continue.|ここで一時停止しました。残りは再開ボタンから進められます。
已提交。关掉窗口后，点「进度与结果」就能回来查看。|Submitted. You can close this window and check Progress & results later.|送信しました。この画面を閉じても「進捗と結果」で確認できます。
只做我点的这一步|Only the step I choose|選んだ作業だけ実行
大纲、初稿和定稿都先给我看|Show the outline, draft and revision first|構成・初稿・修正稿を毎回確認
每章写好先给我看|Show me each chapter before saving|各章を保存前に確認
写到第 5、10、15 章时停下|Pause at chapters 5, 10, 15…|第 5、10、15 章…で一時停止
连续写完指定章数|Write the selected chapters in sequence|指定した章数を続けて執筆
自己安排步骤。可以单独拟大纲、写一章或改稿。|Choose one action, such as outlining, writing a chapter or editing it.|構成、1 章の執筆、修正など、頼む作業をその都度選びます。
每次写一章。先看大纲和初稿，再看改好的正文，点了采用才加入目录。|Work one chapter at a time. Review the outline, draft and revision. Only accepted chapters are added.|1 章ずつ進めます。構成、初稿、修正稿を確認し、採用した章だけを目次に追加します。
可以连写几章，每章改好后都等你确认，再写下一章。|Plan several chapters and approve each revision before moving on.|複数章を指定できます。各章の修正稿を確認してから次へ進みます。
每逢章号是 5 的倍数就暂停，你看过再继续。|Pause for review at each chapter number divisible by five.|章番号が 5 の倍数になるたびに止まり、確認後に再開できます。
按设定往后写。遇到冲突、质量问题或需要你确认的地方会停下。|Keep writing according to your settings. Stop for conflicts, quality issues or required reviews.|設定に沿って執筆し、矛盾や品質の問題、要確認の箇所で止まります。
什么时候让我看稿|When should the AI pause for review?|確認のタイミング
建书后让 AI 帮我写|Create and write with AI|作成して AI に執筆を依頼
改动大纲前先问我|Ask before changing the outline|構成の変更前に確認する
每章加入目录前先问我|Ask before adding each chapter|各章を追加する前に確認する
不能改的设定和情节|Story facts and events to keep|守りたい設定と展開
点开一项看做法|Choose a topic|項目を開いて確認
从选书开始|Start with a book|作品を選ぶ
打开写作室先到书架。点封面打开旧书，或点「写新书」填一句灵感。已有 TXT 或 Markdown 稿子，点「导入书稿」就能按章整理。|Start on the bookshelf. Open a cover, create a book from an idea or import a TXT or Markdown manuscript organized by chapter.|本棚から始めます。表紙を押して作品を開くか、新しい作品にアイデアを記入します。TXT や Markdown の原稿を章ごとに取り込むこともできます。
让 AI 接着写|Continue a story|AI に続きを頼む
点「让 AI 续写」，填下一章想发生的事，也可以留空。AI 从全书最后一章接着写，不会从你正在看的章节插入。新书会先拟大纲。|Choose “Continue with AI”. Suggest what happens next or leave the field blank. New chapters go at the end of the book, even if you’re reading an earlier one. A new story starts with an outline.|「AI に続きを書いてもらう」を押し、次の展開を入力します。空欄でも構いません。どの章を開いていても本の最後に続けて書きます。新作なら構成から始めます。
只想看一章，就用默认设置。要连写几章，在「创作偏好」里选「每章写好先给我看」或连续写作，再填章数。短篇一次写一章。|The default covers one chapter. For more, open writing settings and choose chapter-by-chapter review or continuous writing, then set the chapter count. Short stories are written one chapter at a time.|初期設定は 1 章です。複数章なら執筆設定で各章の確認か連続執筆を選び、章数を入力します。短編は 1 章ずつ執筆します。
写完去哪里看？|Where are my drafts?|どこで原稿を見る？
打开「进度与结果」，点一条记录就能读稿、暂停或继续。看到「等待审阅」时，先看内容再决定是否采用。采用的新章会出现在目录里。|Open Progress & results. Select an entry to read the work, pause or resume. If a draft awaits review, decide whether to accept it. Accepted chapters appear in the chapter list.|「進捗と結果」の項目を開くと、原稿の確認、一時停止、再開ができます。確認待ちの原稿は読んでから採用するか決められます。採用した章は目次に追加されます。
逐段修改和批注|Edit or annotate paragraphs|段落の修正とコメント
打开一章，点「逐段修改」。每段都有「修改」和「批注」。修改会改正文，批注只留下意见。保存后点「传给 AI」，可以只听建议，也可以让它改一版。|Open a chapter and use the paragraph view. Edit changes the text. A note leaves a comment. Save, then send the chapter to the AI for suggestions or a revision.|章を開いて段落別の編集に切り替えます。修正は本文を変え、コメントは意見だけを残します。保存後に AI に送ると、助言や修正稿を受け取れます。
比较两版稿子|Compare drafts|原稿を見比べる
点「对比修改」并排看原稿和改稿。每段由你选择，也可以自己再改。还没有第二版时，可以先改一段并保存。|Compare the original with the revision side by side. Pick the wording for each paragraph or edit it yourself. If you have one version, change and save a paragraph first.|比較画面で元の原稿と修正稿を並べて確認します。段落ごとに残す方を選ぶか、手直しできます。版が一つしかない場合は先に一段落を直して保存します。
记住人物和剧情|Keep track of the story|人物と展開を記録する
让 AI 读已有章节，整理谁做了什么、人物关系和没有揭晓的伏笔。结果放在「世界档案」，方便往后写。|Have the AI read existing chapters to track actions, relationships and unresolved clues. It saves the results in your story archive for later chapters.|既存の章を AI が読み、誰が何をしたか、人物関係や未回収の伏線をまとめます。資料として保存し、続きに活かせます。
选用写作 Skill|Choose writing Skills|執筆用の Skill を選ぶ
点「选择 Skill」给这本书搭配写法和规则。点「传给 AI」时，还能选择让它从你的修改和批注里总结写作习惯。|Choose Skills to set the writing style and rules for this book. When you send a chapter to the AI, you can also ask it to learn from your edits and notes.|この作品に合わせて Skill を組み合わせ、文体やルールを指定します。AI に送る際、修正やコメントから自分の書き方を分析させることもできます。
在手机上改稿|Edit from your phone|スマホで推敲する
电脑和手机连同一个可信 Wi-Fi。在电脑点「手机改稿」，展开「连接手机」生成二维码。手机扫码后选书、改稿并保存，再回电脑从「手机改稿」传给 AI。电脑要保持运行。|Connect both devices to the same trusted Wi-Fi. Open phone editing on the computer and generate a pairing QR code. Scan it, edit and save on your phone. Send the edits to the AI from the computer. Keep the computer running.|両方の端末を同じ信頼できる Wi-Fi につなぎます。パソコンのスマホ連携で QR コードを表示し、スマホで読み取って作品を選び、修正して保存します。パソコンを起動したままにし、戻ってから AI に送ります。
哪个 AI 在写？|Which AI is writing?|どの AI が書く？
写作室跟随电脑上连接的 AI。用 Codex 启动就交给 Codex，用 Claude Code 启动就交给 Claude，用反重力启动就交给反重力。在「AI 部署」也能切换到已配置的客户端或 Ollama。|The app uses the AI connected on your computer. Launch it with Codex, Claude Code or Antigravity to use that client. The AI settings let you switch to another configured client or Ollama.|パソコンで接続している AI に依頼します。Codex、Claude Code、Antigravity で起動すると、その AI が担当します。AI 設定で別のクライアントや Ollama に変更できます。
每次只发给你当前选的 AI。普通聊天网页需要先接通写作室，不能直接接收稿子。|Only the selected AI receives your manuscript. A regular web chat needs a connection to Writing Room before it can receive work.|原稿を受け取るのは選択した AI だけです。通常のチャット画面で原稿を受け取るには、先に執筆室との接続が必要です。
翻译和投稿|Translate and submit|翻訳と投稿
打开一本书，点「作品工具」就能选择翻译、投稿或导出。翻译按所选章节另存为一本书。投稿交给连接的 AI 处理，登录和提交状态在投稿页查看。|Open book tools to translate, submit or export. Selected chapters are translated into a separate book. Your connected AI handles submissions. Check sign-in and submission status in the submission view.|作品のツールから翻訳、投稿、書き出しを選べます。選択した章の訳文は別作品に保存します。投稿は接続中の AI が担当します。ログインや進捗は投稿画面で確認できます。
给 AI 的要求|Instructions for AI|AI への依頼
`)
