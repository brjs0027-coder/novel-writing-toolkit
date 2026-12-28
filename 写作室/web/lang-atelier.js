'use strict'
addWords(`
仅这次|Just this once|今回だけ
重复换词 · 请核对|Repeated word change · Review|繰り返した言い換え・要確認
同样的语境下，优先用「{1}」代替「{0}」，人物有自己的说法时除外。|In similar contexts, prefer “{1}” to “{0}” unless it would change a character’s voice.|同じ文脈では「{0}」より「{1}」を優先する。人物特有の言い回しは残す。
选依据 {0}/{1}|Examples {0}/{1}|修正例 {0}/{1}
只发送勾选的片段。更改选择后单独对话。|Only checked excerpts are sent. Changing the selection starts a separate conversation.|選択した箇所だけを送信します。選択を変えると会話も切り替わります。
请至少选择一处改稿依据|Select at least one edit.|修正例を一つ以上選んでください
为什么这么改|Why edit?|修正の意図
找出例外|Exceptions|例外を探す
怎么改 Skill|Refine Skill|スキルを改善
结合选中的修改和批注，判断我为什么这么改，引用段号解释。|Explain the reasoning behind the edits I selected. Cite the paragraphs and my notes.|選んだ修正例とメモから意図を読み取り、段落番号を挙げて説明してください。
这些改动里，哪些只适合当前人物或场景，不能写成全书通用规则？|Which changes only suit this character or scene and should stay out of the general rules?|この人物や場面にだけ当てはまり、作品全体のルールにはしないほうがいい修正はどれですか？
请指出我的改法和所选 Skill 的差别。写一条可以补进 Skill 的规则，并说明什么时候不适用。|Compare my edits with the selected Skills. Suggest one rule I could add and explain when it should not apply.|選択したスキルと実際の直し方の違いを挙げ、追加できるルールを一つ、適用しない場面と合わせて提案してください。
查看本次参考|View guidance|参照内容
这次没有启用额外的 Skill 或习惯。|No extra Skills or style rules are active.|今回はスキルも文体ルールも適用していません。
人物动机|Motivation|人物の動機
这一章里，哪个人的行为最缺铺垫？请结合原句解释。|Which action in this chapter lacks motivation? Quote the line and explain.|この章で、動機が伝わりにくい行動はありますか？ 本文を引用して説明してください。
试改一句|Rewrite a line|一文を推敲
找出一句最值得改的对白，解释原因，给我一版替换稿。|Pick one line of dialogue that could be better. Explain why and suggest a rewrite.|特に気になるせりふを一つ選び、その理由と書き換え案を教えてください。
想把这句改成什么感觉？|How should this line feel?|どんな雰囲気に変えますか？
想先看看这一章的哪里？|Where shall we start?|この章のどこから見ていきましょう？
从修改和批注里找共性，建议由你决定是否记住。|Look for patterns in edits and notes. You choose what to remember.|修正とメモの共通点を探します。どの提案を残すかは自分で選べます。
聊完可以先对照改动，再保存或记为批注。|Compare rewrites and save an edit or a note.|書き換え案と原文を見比べて、本文やメモに残せます。
直接问，或点下面的选项。只想改一句，在正文选中它再问。|Type a question or pick an idea below. To work on one line, select it in the editor first.|自由に質問するか、下から選んでください。一文だけ直すなら、先に本文で選択できます。
额外发送改前、改后原文样例给 AI（本书习惯默认在本机学习）|Also send before-and-after excerpts to AI. Book style already learns on this computer.|修正前後の原文も AI に送る（作品別の文体は標準でパソコン上で学習します）
已保存的规则|Saved rules|保存したルール
上次改写|Last rewrite|前回の書き換え
补充你的想法，或问问原因…|Add your thoughts or ask why…|考えを補足したり、理由を尋ねたり…
想聊聊这一章的哪件事？|What would you like to discuss about this chapter?|この章のどこを相談しますか？
本书习惯 · 观察 {0}|Book style · {0} pending|作品別の文体 · 候補 {0}
AI 建议 · 请核对|AI suggestion · Review first|AI の提案 · 要確認
本书习惯|Book style|作品別の文体
对话助手|Writing chat|執筆チャット
和 AI 聊聊|Discuss with AI|AI に相談
聊本章|Ask about this chapter|章について相談
本章全文|This chapter|この章の全文
选中这句|Selection|選択した一文
看法和建议|Suggestions|気づきと提案
章内对话|Chapter chat|章の相談
本书正在学习|Learning from edits|推敲から学習中
习惯学习已暂停|Learning paused|学習を一時停止中
本书习惯 · {0} 条|Book style · {0} active|作品別の文体 · {0} 件
本书习惯 · 学习中|Book style · Learning|作品別の文体 · 学習中
本书习惯 · 已暂停|Book style · Paused|作品別の文体 · 停止中
内置 · 自动学习|Built in · Learns automatically|標準機能 · 自動学習
随本书使用，不占 Skill 名额|Applied to this book without using a Skill slot|この本に適用。スキル枠は使いません
本书的写作习惯|This book’s style|この本の執筆スタイル
写下你的偏好，例如“争吵时少解释，让对话短一点”|Try “Shorter lines, less explanation during arguments”|例「口論では説明を減らし、短いせりふで」　
记住这条|Remember|覚えておく
暂停学习|Pause learning|学習を休止
继续学习|Resume learning|学習を再開
学习与使用都已暂停，旧规则仍然保留。|Learning and application are paused. Saved rules are kept.|学習と適用を一時停止しています。ルールは残ります。
保存改稿时在本机分析。两处独立段落有同样倾向，下一次写作和对话就会参考。|Edits are analyzed locally when saved. A pattern in two different passages guides future writing and chat.|保存時に端末で分析します。別々の段落で同じ傾向が出ると、次の執筆や相談に反映します。
下次会用|In use|適用中
再观察|Watching|観察中
已忽略|Ignored|対象外
学习记录|Edit evidence|学習の記録
第一次改稿，从这里开始|Your first edit starts here|最初の推敲から
试着把一句客套的对白改短，或给一句话加上“对白不像活人”的批注。|Shorten a formal line or tag a sentence as “Stilted talk.”|丁寧すぎるせりふを短くするか、「硬い台詞」のメモを付けてみましょう。
这一栏暂时没有内容|Nothing here yet|ここにはまだ何もありません
已固定|Pinned|固定
自动生效|Automatic|自動で適用
先不应用|Not applied yet|まだ適用しません
为什么这样判断|Why this rule?|判断の根拠
看修改依据|See evidence|根拠を見る
第 {0} 章 · 全章|Ch. {0} · Chapter note|第{0}章 · 章全体
来自 {0} 处修改|Edits reviewed · {0}|{0} か所の推敲から
你写下的规则|Your instruction|自分で決めたルール
改写前|Before|変更前
改写后|After|変更後
修改规则|Edit rule|ルールを編集
现在就用|Use now|今から使う
先忽略|Ignore|対象外にする
恢复自动判断|Back to automatic|自動判定に戻す
移除规则|Remove rule|削除
撤销上次调整|Undo last change|変更を取り消す
保存这条|Save rule|ルールを保存
已记入本书习惯|Saved to this book|作品別の文体に追加しました
已更新本书习惯|Style updated|好みを更新しました
更多管理|More options|その他の設定
清除本书学习记录|Clear learning data|学習記録を消去
清除本书全部习惯、修改依据和撤销记录？正文、批注和手动 Skill 不受影响。|Clear this book’s style, evidence and undo history? Manuscript, notes and manual Skills stay intact.|作品別の文体・根拠・取り消し履歴をすべて消去しますか？本文・メモ・手動のスキルは残ります。
已清除学习记录|Learning data cleared|学習記録を消去しました
优化我的 Skill|Improve my Skill|スキルを調整
另存为 Skill|Save as Skill|スキルに保存
导出当前规则|Export rules|ルールを書き出す
让 AI 分析|Review with AI|AI で分析
分析我的改稿|Review my edits|推敲を振り返る
把近 16 处改动和批注交给当前 AI，找出习惯的原因和例外。|Send up to 16 recent edits and notes to your AI to identify intent and exceptions.|直近16か所までの修正とメモを今の AI に送り、意図や例外を探ります。
只自动附上生效的规则。原文样例仅在创作偏好中另行开启或主动分析时提供。|Only active rules are included automatically. Samples require separate consent or an explicit review.|自動で渡すのは適用中のルールのみ。原文の例は別途許可した場合や分析を依頼した場合に限ります。
请分析我为什么这么改，结合批注和选用的 Skill，提出一条能复用的规则，说明适合什么情况，什么时候例外。|Explain the intent behind my edits. Use my comments and selected Skills to propose one reusable rule with an exception.|メモと選択中のスキルを踏まえ、直した意図を読み取り、使い回せるルールを一つ、適用場面と例外とともに提案してください。
请填写一条写作习惯|Enter a writing rule.|ルールを入力してください
写作习惯已更新，请重新打开|Style changed elsewhere. Reopen to refresh.|好みが更新されました。開き直してください
这条习惯已存在|This rule is already saved.|すでに登録されたルールです
个人规则已满，请先移除不再用的规则|Remove an old rule before adding another.|使わないルールを削除してから追加してください
请在电脑确认清除本书习惯|Confirm this action on your computer.|パソコンで消去を確認してください
本章超过 3 万字，请选一段再聊|Over 30,000 characters. Select a passage instead.|3万字を超えています。段落を選んでください
本书已暂停学习|Learning is paused.|学習は休止中です
还没有改稿记录|No edits recorded yet.|まだ推敲の記録がありません
补充到已有 Skill|Add to an existing Skill|既存のスキルに追加
选择要优化的 Skill|Select a Skill to improve|更新するスキルを選択
选择后先预览。自己的 Skill 可直接编辑，外部 Skill 会另存副本。|Review before saving. Edit your own Skill or make a copy of an external one.|保存前に確認できます。自作スキルは編集、外部のスキルはコピーして保存します。
本书积累的修改偏好|This book’s editing preferences|この本の推敲ルール
这里改过的习惯会在下次发给 AI 时生效。|These preferences will guide the next request.|ここで決めた好みは、次の AI への依頼から反映されます。
让角色按当下关系和情绪说话。删去多余的客套，给对白留一点潜台词。|Fit dialogue to the relationship and mood. Cut needless politeness and leave room for subtext.|人物の関係と感情に合うせりふに。余分な遠慮を削り、行間で伝える。
能用动作或停顿让读者看出来的情绪，少用旁白再解释一次。|Let gestures or pauses reveal emotion without explaining it twice.|しぐさや間から伝わる感情は、地の文で重ねて説明しない。
删掉重复解释和空泛的修饰，留住推动情节的细节。|Cut repetition and empty modifiers. Keep details that move the plot.|重複や曖昧な修飾を削り、物語を動かす細部を残す。
长句可以在动作转折处断开，让紧张时的语气更利落。|Break long sentences at shifts in action for a sharper rhythm under pressure.|動きが変わるところで長文を切り、緊迫した場面は歯切れよく。
保留有辨识度的原句、口头禅和刻意的停顿，避免把人物改成同一种语气。|Keep distinctive lines, catchphrases and deliberate pauses. Avoid flattening character voices.|印象的な言葉、口癖、意図した間を残し、人物ごとの声を大切にする。
核对动作、时间和人物已知信息，缺少因果时补一个必要的过渡。|Check actions, timing and character knowledge. Bridge missing causal links.|動作・時間・人物が知っていることを確認し、因果の抜けに必要なつなぎを加える。
按人物当时的动机和立场决定反应，避免突然改变性格。|Ground reactions in each character’s motives and position at that moment.|その場の動機と立場に沿った反応にし、性格が急に変わらないようにする。
选符合时代与叙述视角的具体用词，少用生硬的搭配。|Use concrete, idiomatic words that fit the period and viewpoint.|時代と視点に合う具体的な言葉を選び、不自然な組み合わせを避ける。
先写清谁在做什么，理顺指代和动作先后。|Clarify who acts, pronoun references and the order of events.|誰が何をするかを明確にし、指示語と動作の順番を整える。
重要场面补一个能看见或听见的具体细节，让读者自己感受。|Add a sight or sound to a key scene and let readers feel the moment.|大切な場面に目や耳に残る細部を加え、読者に感じ取ってもらう。
保留现场感，删去不必要的感知过滤词，直接写眼前的事。|Bring the reader closer by removing unnecessary filtering verbs.|余分な知覚表現を省き、目の前の出来事をそのまま描く。
检查对白|Check dialogue|せりふを確認
改得短些|Make it tighter|短くする
给个改法|Suggest a rewrite|書き直し案
找逻辑问题|Check the logic|矛盾を探す
这一句像这个人说的话吗？哪里不自然？|Does this sound like the character? What feels off?|この人物らしいせりふですか？不自然なところは？
删去多余的解释，保留原意，给我一个更短的版本。|Give me a shorter version without losing the meaning.|余分な説明を削り、意味を変えず短くしてください。
按人物处境改写这句，给我可以直接替换的版本。|Rewrite the line for this character’s situation.|人物の状況に合わせて、そのまま差し替えられる一文を提案してください。
这一章的时间、动机或因果有哪里接不上？请引用原句。|Check timing, motives and logic. Quote the problem.|時間・動機・因果のつながりを確認し、気になる箇所を引用してください。
下一章怎么写|What comes next?|次の章を考える
根据这一章的结尾，给我两个不同的下一章开场。|Give me two different openings based on this ending.|この章の結末を受けて、次章の書き出しを二つ提案してください。
你想和我聊什么？|What shall we work on?|どこから話しましょうか？
问问这句话，或直接说你想怎么改…|Ask about this line or describe a change…|気になる点や、直したい内容をどうぞ…
本次会带上本章、设定和已选 Skill，可能使用云端额度。|Includes this chapter, book rules and selected Skills. Cloud usage may apply.|章の本文・設定・選択したスキルを送ります。クラウド利用料が発生する場合があります。
发送选中依据、提问、作品设置与 Skill，可能使用云端额度。|Sends selected edits, your question, story settings and Skills. Cloud usage may apply.|選んだ修正例、質問、作品設定、スキルを送信します。クラウド利用料がかかる場合があります。
用这个版本|Use this version|この案を使う
放入修改稿|Add to draft|修正案に反映
保存到正文|Apply to manuscript|本文に反映
放入批注|Add to note|メモに追加
一句话记住偏好|Remember a preference|好みを一つ覚える
从这次对话里记住|Remember from this chat|相談から覚える
先核对再保存|Review before saving|確認してから保存
已放入修改稿，保存后生效|Added to the draft. Save to apply.|修正案に反映しました。保存すると本文に反映されます
撤回这次改写|Undo rewrite|書き直しを取り消す
原句已变，请重新选中后再改|Select the updated line again.|原文が変わりました。選び直してください
修改稿里有你的改动，请先保存或恢复|Save or revert your draft first.|先に修正案を保存するか元に戻してください
本章对话|Chapter chat|章の相談
清空对话|Clear chat|会話を消去
你的问题|Your question|質問
本次建议|Suggestion|提案
建议里含本书禁用词，未提供替换|Banned words in suggestion. Replacement withheld.|禁止語が含まれるため、置き換え案は表示しません
已保存，原稿可在版本记录找回|Saved. Find the original in history.|保存しました。元の原稿は履歴から戻せます
以选段为准，连同前后文、当前意见和所选 Skill 发送。可能使用云端额度。|Includes the passage, nearby text, your current note and active Skills. Cloud usage may apply.|選択箇所・前後の文・入力中のメモ・スキルを送ります。クラウド利用料が発生する場合があります。
先存批注，也可以继续聊|Save a note or keep chatting|メモを保存するか、相談を続けてください
保存批注到本章|Save chapter note|この章にメモを保存
写给 AI 的要求|Instructions for AI|AI への依頼
批注内容|Note text|メモの内容
转为后台任务|Open task settings|タスク設定を開く
需先连接 AI|Connect your AI first|AI を接続してください
`)

