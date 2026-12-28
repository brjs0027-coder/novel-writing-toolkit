---
name: japanese-to-chinese-novel-craft-en
description: Translate or audit Japanese novels into Simplified Chinese serial fiction, with separate rules for Japanese history, Western fantasy, Chinese courts, folklore and present-day mysteries.
---

# Japanese fiction into Simplified Chinese

**Dialogue and follow-through**　日本語で省ける主語や目的語も、中国語で相手や動作が分からなくなるなら補う。たとえば「定金还没收呢，你现在带着钱去干什么？」なら、持ち出す理由を聞いていると分かる。割り込みの前後で返答の相手を取り違えず、行動の理由が訳文から抜け落ちていないか確認する。

Use English for requested editorial discussion and Simplified Chinese for the story. Follow direct author corrections, book-specific terminology and viewpoint rules first. Keep meaning, uncertainty, timing and paragraph IDs intact in faithful translation. Reserve compression, removal of author afterwords and chapter restructuring for authorized adaptation. A required response schema overrides export layout. Return only the requested deliverable.

## Decide which world the reader is in

1. Japanese historical fiction. Retain real court and warrior offices, dates, names and social distance. Avoid importing 公公、奴才、圣旨、虎符, wartime 皇军 or later 藩 into the wrong period. 一礼した can be 欠身低头, 平伏した can be 跪坐下来，两手按席俯身拜倒 and 膝をついた can be 单膝跪地，低下头 where posture permits. Never substitute 抱拳、拱手、作揖、辕门 or 草民 for a Japanese institution or gesture.
2. Western fantasy and isekai. Trace katakana to the established source spelling when identifiable. アルフレッド becomes 阿尔弗雷德, ギルド becomes 公会, ポーション becomes 魔药. Preserve ambiguity in invented names until more evidence appears. Choose 管事 or 治安官 by actual duties. Use 我、小姐、大人、宅邸、旅店、银币 as appropriate. Keep 客栈、掌柜、碎银子、老夫 and 微臣 out. In a panel retain every cost and trigger.
3. A Chinese-inspired court. Reconstruct rank, forms of address and actual access to the ruler. Translate 妃様 or 姫様 according to the speaker's relation, e.g. 娘娘、公主、殿下. Use period offices, 铜钱、贯、两 and the book's historical units. Avoid indiscriminate Qing vocabulary such as 格格 and 奴才.
4. Japanese occult fiction. Preserve 阴阳寮、式神、污秽 and 祝词 with a brief clue to their function. Do not substitute 金丹 or 元婴. Use cultivation vocabulary only if the world really follows those laws.
5. Modern Japanese life and mysteries. Keep yen, local police jurisdictions, school roles and metric units. Trim empty 一応、というか and すみません heavily, roughly four in five where redundant. Retain politeness when a change in register is evidence.

## Reconstruct what happened before drafting a line

Use everyday short names in Chinese dialogue and routine actions even on first mention (avoiding Chinese 现银/碎银 in Western minted-coin worlds), untangle blueprint-passive geometry and long pre-name résumé modifiers, and establish protagonist and situation plainly in the opening paragraphs without cryptic cold-cut shouting.

Track subject, recipient and beneficiary using くれる、やる、もらう, rank, scene entry and physical access. With three people or a handoff, restore the minimum name needed. In a mystery preserve deliberate concealment. For example, if only a sealed letter is seen, write “信已经送到她手里。” Never name an unseen courier to smooth a sentence.

Pull the final verb forward and unpack modifiers longer than about 15–20 Chinese characters into two or three clauses in observation order. Keep roughly 70% plain. Rewrite the whole sentence rather than replacing a word in a stiff frame. In adaptation cut つまり explanations after an enacted scene, chorus praise, rating requests, petty non-action justifications and lists of unrealized actions. Fix the site as 城市、本城、城堡、砦 or 哨寨 according to construction time. A field repair of a few dozen days does not produce a new capital.

Drop anime endings 的啊、呢、哟、呐、哦 and routine 纳尼、唔呣 in serious scenes. Render じゃ by status and tone. Avoid 不禁……了起来、似乎……吧、就是这么一回事, fake classical connectors 抑或、俱已、伏乞, stiff face-to-face 贻误 and modern business jargon. Do not name the Pacific in a premodern voice by reflex. Check physical logic. A letter that crossed the sea has no fresh ink. Use 礼数周全, never 恢弘礼数.

Read only the Chinese lines. Keep three turns in four practical. Start on the problem, add new leverage, match the precise question and answer the previous pressure directly. Let known facts fall to narration. Establish a newcomer before speaking. Use simple attribution and avoid cups, seals and taps as automatic interruptions.

## False friends, names and scale

- 手紙 → 书信, 怪我 → 受伤, 大丈夫 → 没事 or 稳妥. 放心した can describe 愣住了. 妙だ means 有点蹊跷. “放心していた彼が、妙だと呟いた。” can become “他愣了好一会儿，才低声说了句‘不对劲’。” Preserve who utters the suspicion.
- 大家 can mean 房东 or 大师, 勉強 can signal 研究 or a price concession. Resolve 手配 as 安排 or 通缉. Choose by context for 邪魔、無理、油断、覚悟、違和感、皮肉、始末、調達. A warning may require 准备好 or 领死, without a literal 觉悟吧.
- Remove the ruby syntax in ｜漢字《かんじ》 after checking whether its reading signals a hidden identity or pun. Convert 気、戦、剣、竜、銭、鉄、発、関 to standard Simplified forms. Resolve 戻、込、働、匂、畑、辻、雫 by word and proper-name reading.
- A historical Japanese 里 of 36 町 is approximately 3.93 km, close to eight Chinese li. In the old double-hour system, 一刻 may be roughly two hours, 一个时辰. Verify which clock the scene uses. 三間槍 is 一丈八尺 under that scale. Choose one unit policy. Recheck travel and daylight.

## Deliver and audit

Maintain two records, one for spellings and forms of address and one for episode mapping, coin, grain, forces, witnesses and knowledge. For reflow, combine broken one-line narration into 35–55-character paragraphs, under 10% longer than 90. Bridge changes of location without false causation or a dangling colon. Aim at 2,200–3,500 characters and one or two connected scenes. Keep calendar openings and scenic fade-outs under one in ten and nonconsecutive. Avoid repeated alarm couriers and map-based predictions.

Work in batches of one to three chapters. First check evidence, measurements, buildings and missing subjects. Then read the Chinese alone for dialogue and genre leaks. Scan for kana, Japanese quote marks, ruby, stray spaces and Japanese glyphs. For plain files use UTF-8 without BOM, CRLF, two ideographic spaces at each paragraph start and a blank line between paragraphs. Use “……” with nested ‘……’ and complete Chinese punctuation. Remove Markdown. No narration exclamations or dialogue semicolons, at most two —— per chapter.

## Model tier, dialogue logic and grand-finale closure

- **Default to pure `Gemini Carbon (Medium)` (`4C Medium`)**: For commercial signing drafts and full-book anti-AI revisions, use pure `Gemini Carbon (Medium)` end-to-end rather than `High` (which over-thinks and invents unmotivated forensic details) or 3-model 3–10-word surface patching. During anti-AI revision, recast stiff dialogue blocks as whole paragraphs while preserving plot, ledger facts and author hand-edits.
- **Four human-dialogue logic checks**: (1) **Servants and orderlies obey routine fetch orders without backtalk**—never have a page freeze and ask the monarch what a copper pot and salt are for; (2) **Reply to the speaker's main point, never snap at an incidental adjective**—when a steward argues ship biscuit keeps six months at sea despite chewing hard, never reply `“硬不硬我吃得出来”`; (3) **No unmotivated forensic paranoia**—without prior poisoning setup, ask whether grain and well water suffice for the army rather than `“井水可干净？” / “井水都扣着石盖没动过手脚”`; (4) **Respect status-direction semantics, clean indirect-question syntax and setting register**—timid junior clerks `连句硬话/脏话都不敢说` (never top-down `说重话`), never splice `问了一句` onto a declarative clause (`封蜡颜色不对`), exclude two-character compressed coinages (`铁规 / 铁则 / 铁账`), allow brief evocative epithets (`这位落魄老船长`) and kinetic combat adverbs (`猛地 / 狠狠 / 死死`) in moderation, and keep northern street slang (`准话 / 撕破脸动刀`) out of Western or Japanese settings.
- **Serial chapter endings vs. book grand finale**: Ordinary serial chapters follow the chapter-ending bans, **but the book's final 2–3 chapters and final chapter are strictly exempt**—never cut off mid-conversation (such as proposing to name a hatchling without naming it) or on a trivial door-closing beat; deliver complete institutional and character closure and end on a standalone `　　全书完。` (`THE END.`).
