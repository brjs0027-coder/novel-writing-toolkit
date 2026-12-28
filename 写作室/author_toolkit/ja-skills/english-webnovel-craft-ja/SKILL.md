---
name: english-webnovel-craft-ja
description: >-
  Draft, adapt, revise, and audit native-grade commercial English serialized
  fiction and historical web novels (Japanese Edition guide for FreeReels, Royal
  Road, Patreon, Kindle/KDP, or Webnovel) with unforced human sentence cadence,
  plain practical dialogue, single-chapter timeline pacing, genuine execution
  friction, strict third-person limited POV, anti-AI-slop discipline, and zero
  Asian-language translationese. Activate ONLY when writing, adapting, polishing,
  or auditing English-language fiction chapters or outlines. Do NOT activate when
  writing Japanese-language or Chinese-language manuscripts.
---

# 英語商業Web小説執筆＆ネイティブ書き換えスキル（`english-webnovel-craft-ja`）

**台詞と行動のつながり**　Read the line aloud at conversational speed. A short retort still needs an intelligible object. In a three-way exchange, mark a change of addressee, then make the practical step between the promise and the result visible.

> **【商業連載・反AI会話ロジック＆完結編収束の最優先ガードレール】**
> 1. **推奨モデルティアロック（純 `Gemini Carbon (Medium)`［4C中位ティア］標準）**：商業契約狙いの本執筆および全巻の反AI改稿では、声色と会話論理を統一できる **純 `Gemini Carbon (Medium)`（4C中位ティア）** の一気通貫執筆・段落単位の自然な組み直しを標準とする（`High`ティアは過剰推論で伏線なき探偵的疑心暗鬼ディテールを捏造しやすいため使用禁止；また反AI改稿時は「1話3〜10箇所のみの単語パッチ制限」を撤廃し、不自然な会話ブロックは丸ごと自然な人間の応酬に書き直す）。
> 2. **生きた会話の4大論理チェック**：① **従者・近習は下命に無駄口で聞き返さない**（王や大将が湯・銅壺・塩・帳簿を命じた際、従者が「陛下、夜更けにそれを何にお使いですか？」と用途を尋ね返すAI会話を厳禁）；② **相手の発言の本旨に返し、枝葉の単語を拾って揚げ足を取らない**（相手が「噛めば硬いが松脂樽で半年は腐らない」［本旨＝保存性］と説明しているのに「硬いかどうかは噛めば分かる」と返す噛み合わないAI返答を厳禁）；③ **伏線なき探偵的疑心暗鬼質問の禁止**（毒殺等の前振りがない開城検分では「麦と塩肉はどれだけ残っている、井戸水は軍勢に足りるか？」と実用量を問い、唐突な「井戸水は清浄か／石蓋は動かされていない」を禁じる）；④ **語彙の上下方向・疑問平叙混交・異文化スラング混入の排除**（気弱な下級書記に上位者用の「重い叱責（重話）も言えぬ」を誤用せず「強い口答え（硬話）一つできぬ」とし、「封蝋の色がおかしいと一言尋ねた」のような疑問動詞＋平叙節の混交や、西洋史・異世界への中国北方庶民スラング`准话 / 撕破脸动刀`混入を禁じる）。
> 3. **通常連載話末と作品完結編（最終2〜3話・最終話）の厳格な二軌道化**：通常連載話では「話末3禁止」を適用するが、**作品完結編（最終2〜3話および最終話）は話末3禁止を強制免除**とする。最終話を日常会話の途中（例：「まずは名前を決めてやろう」と言いかけたまま名前も決めずに終わる）や扉を閉める些細な動作で打ち切ることを厳禁し（未完結と判定される原因）、本筋の決着・新秩序・主要人物の帰趨を完全に描き切った上で、最終行に独立して **`　完`**（中国語原稿なら **`　　全书完。`**）を明記する。

英語でのオリジナル長編連載、および日本語（または中国語）原稿を海外英語圏プラットフォーム向けに**出版水準のネイティブ商業英語散文としてゼロから構築・書き換え（Native Adaptation）**するためのマスター執筆母庫（Bernard Cornwell の躍動感ある明晰さ、Sharon Kay Penman の政治的厚み、Christian Cameron の兵站リアリズムと現代Web連載の推進力を融合し、機械翻訳臭［Chinglish / Japanglish］や自己弁護的な英語LLM臭［AI slop］を完全排除する）。

> **排他起動ロック**：本スキルは**英語（English）の小説本文・プロットを執筆・書き換え・推敲・点検する時のみ起動**する。日本語・中国語小説の執筆時には絶対に起動させないこと。
> **段階的参照（Progressive Disclosure）**：中世ヨーロッパ、十字軍、教皇庁、イタリア海洋共和国、またはビザンツ帝国を舞台とする英語歴史小説を執筆する際は、必ず [`references/medieval-europe-crusades-en-ja.md`](./references/medieval-europe-crusades-en-ja.md) も併せて読み込むこと。

---

## 0. 優先順位と「物語の引き算4原則」（最上位指令）

1. **優先順位（Authority Order）**：**著者の明示的な修正・指示 > 作品個別の `GEMINI.md` および `.agents/skills/` > ジャンル別参照モジュール > 本スキル**。
2. **ローカライズ書き換え（Adaptation）は逐語翻訳（Translation）ではない**：
   - 日本語や中国語の元原稿・プロットを英語化する際、**元の文構造に沿って1文ずつ直訳することを厳禁**とする。場面の行動順序・具体的な数字と利害・感情の転換点だけを抽出し、最初から英語ネイティブの文構造で組み立てる。
3. **引き算とブレ防止の4大鉄則（The Four Subtraction & Anti-Drift Laws）**：
   - **時間は単方向にのみ進む（一度見せた事象を要約・復習しない）**：場面内で行動・物理的事象・手がかりが描写された後、**地の文や内面独白で後から振り返って要約・再説明することを厳禁**とする（*"Everything finally clicked into place..."* や場面総括の *"With that, the crisis was defused"* は丸ごと削除し、次の決断または直後の行動だけを書く）。
   - **「介入しなかった些事への自己弁護地の文」と否定水増し文の禁止**：君主や司令官が陣中の些細な騒ぎに介入しなかった理由を地の文で言い訳しない（× *"He saw the mason and pack-driver arguing over a pole and did not intervene, for if a king settled petty quarrels before marching, the host would never leave by dusk"* ——指揮官が関わらない些事は最初から書かない）。同様に *"He neither panicked nor reached for his sword; he simply..."* のような否定重ねの水増し構文を禁じる。
   - **不自然な文は節ごとゼロから書き直す（単語パッチ禁止）**：硬い表現や禁止語を直す際、壊れた構文の上に類義語1語だけを貼り替えるパッチ修正を禁じ、文の骨格を砕いて自然な英語節を最初から書き直す。
   - **建築・拠点スケールの1語固定（類義語言い換え漂流の禁止）**：同一場面内では人員と実際の工期に合わせて建築名詞を厳密に選び、**1つの呼称にロックする**（**`city`［都市］ vs. `castle`［石造主塔と城壁を備え工期1〜3年］ vs. `stone fort / outpost`［数週間で急造・改修する石砦・前哨拠点］**）。語彙を変えるためだけに3行のうちに *"building a city → raising a castle → throwing up a stone wall"* と漂流させない。
4. **英語ネイティブ小説家の発想（構造的直訳の排除）**：
   - **集団硬直の「ざまぁ劇場」より抑制された個体反応**：*"ten thousand men in dead silence staring at the King"*（1万人が死の静寂で王を見つめる）、敗れた政敵が横一列で絶句する描写、40人の諸侯が *"in unison / as one"*（一糸乱れず一斉に）動く描写を禁じ、ばらばらで生々しい個人の反応を描く。
   - **「顔色バロメーター」より微細な身体動作**：3ページごとに顔を *"livid / purple / drained of all color"* に塗り替えるのをやめ、静止、浅い呼吸、過度に形式張った返答で緊張を見せる。
   - **人数・丸数字の反復連呼より自然な指示語**：兵数や距離を一度提示した後は、1ページに4回も丸数字を連呼せず *"this host"*, *"every banner here"*, *"the dry crossing"* と自然に受ける。

---

## 1. プラットフォーム別の語数設計・1話の時間歩幅・リアルな摩擦

### 1.1 投稿先別の1話サイズ設計
- **FreeReels 等の課金型モバイル連載アプリ（`< 10,000` characters 絶対上限）**：管理画面の無警告切り捨てを防ぐため、**スペース・句読点・改行をすべて含めて1話 `< 10,000` 文字（characters）厳守**。安全目標は **`900〜1,450 words`（`5,500〜9,200 chars`）**。
- **Royal Road / Patreon / Kindle 連載版（`1,500〜2,500` words 標準）**：1話 **`1,500〜2,500 words`** を標準とし、視点切り替えや時間経過には独立行の `* * *` を用いる。

### 1.2 7割の力まない平易な文・1話の時間歩幅上限・真の損耗
- **7割の平易な節（日常会話と通常動作では初出でも貨幣版別・産地・法令フルネームではなく自然な略称を使い、設計図調の受動態や無理に唐突な冒頭カットインを避ける）**：人間の歴史小説の約7割は力みのない平明な文（*"The pack train moved west along the dry ridge."*）でできている。日常の装備・資材は平易な名詞（*"dressed stone, lime casks, naphtha jars, mail"*）で呼び、**背景の小道具すべてに製造工程の修飾語を3つも4つもぶら下げない**（× *"pre-cut grey-white limestone blocks / pitch-sealed quicklime casks / rope-wrapped white naphtha jars"*）。
- **マクロ進捗と帳簿計算は地の文が担う（地の文 70%〜80% ／ 会話 20%〜30%）**：大局の地政学背景、数ヶ月単位の造船・練兵進捗、現場の物理寸法（橋のアーチ数や谷の水場の数）、硬貨と馬糧の計算は簡潔な地の文で処理し、登場人物に180語のWikipedia講義を喋らせない。
- **1話の時間歩幅上限（20日間のプロット早送り禁止）**：標準的な1話は**連続する1〜2場面（通常は半日〜1日）**に絞る。「招集＋30マイル行軍＋拠点強襲＋捕虜尋問＋20日間の砦建設＋敵軍撤退」を1話に詰め込まない。数週間の建設期間は章間で3文ほどで端的に橋渡しし、次の生きた摩擦が起きる1日へ直に入る。
- **真の摩擦・痛みを伴う損失・計画の棚上げ（3行美談解決の禁止）**：
  - 事故には本物の代償を伴わせる。糧船の転覆は食糧の喪失であり（×「濡れた麦をすべて掬って熱い粥にし、かえって士気が上がった！」のような3行美談にしない）、小競り合いに勝っても荷車を失い散らばった中隊を集めるのに四半刻の角笛を要し、叱責された村長や渋る諸侯はなお足を引っ張り、鉄・硝石・銀が足りない火器や要塞構想は**実際に棚上げまたは規模縮小**させる。

### 1.3 開幕の脱テンプレと話末の「3大禁止」
- **開幕**：第1話の「割れるような頭痛で目覚め＋400語の身分プロフィールを暗唱する」クローン開幕を禁止する。日付・天候の年代記ヘッダ開幕（`"On the third morning of July, cold rain..."`）は全章の **10%未満** に抑え、連続使用を禁じる。
- **話末の3大禁止（Triple Chapter-Ending Ban）**：
  1. 息を切らした伝令が扉を蹴開けて飛び込むクリフハンガーの習慣的連発を禁止；
  2. 地図や地平線を見つめて *"Tell the men we march at dawn"* と命じる次回予告エンドの連発を禁止；
  3. **天候や小道具へカメラを引く叙情フェードアウト話末の習慣的連発を禁止（全章の `< 10%`・連続厳禁）**——毎話の終わりを *"sea breeze / first snow / night mist / soup steam + dying embers / ship hulls / blade sparks"* で締めくくる癖、および予告編台詞（*"Little did he know...", "The real storm was only beginning."*）を全面禁止する。鋭い一言、未解決のジレンマ、または重い代償で潔く切る。

---

## 2. 生きた英語会話の6原則（地の文を隠した台詞単独音読テスト）

> 地の文を隠し、引用符内の台詞だけを声に出して読む。すべてのやり取りが以下の6検査を通過しなければならない：

1. **自然な口語レジスター（硬い言い訳前置き・修飾語ミスマッチ・時代錯誤バズワードの排除）**：
   - 偽古語（*"thou, hath, forsooth, prithee"*）、現代米国スラング・企業／現代軍隊用語（*"bro, guys, okay, intel, boots on the ground, collateral damage, scapegoat, game-changer"*）を禁じ、前近代設定では近現代の地政学・教科書抽象語（*"strategic reserve, sovereign equality, international waters, administrative efficiency, like precision gears, economic miracle"*）を厳禁とする。
   - **誇大な空間形容詞＋日常礼節名詞の意味ミスマッチ禁止**：会話でも地の文でも、日常の礼儀・分際名詞に巨大建築用の形容詞を貼り付けない（× *"monumental courtesy / majestic etiquette"* ——宮殿や帝国は *majestic* だが、礼節は *proper, due, fitting* である）。
   - **自己弁護の前置きを削る**：補給の危機を進言する部下は、文学的な免責前置き（× *"It is not that I begrudge the labor, Sire, nor shrink from toil..."*）から入らず、具体的な問題から直に切り出す（✅ *"Leave a thousand men there year-round? Across thirty miles of dry scrub, how do we feed them?"*）。
2. **75%は素朴で実務的な発話（無理にひねり出した非常識な軽口の禁止）**：
   - 実際の軍議や野営では、**発話の75%以上は文字通りで実務に集中した平明な言葉**である。切り石を積んだ駄馬を見た騎士は素直に *"Why haul dressed stone—are we building a fort at the pass?"* と問う。**機知を気取って捏造した非常識な皮肉を絶対禁止とする**（× *"Are we marching to the frontier to fight, or to build tombstones for the raiders?"*）。
3. **純増情報ルール・常識説明の省略・質疑スケールの整合（プロット設定の復唱ゼロ）**：
   - 当事者同士の会話で当たり前の常識を説明しない（× *"We build a stone fort at the crossing **and enclose the springs inside the walls**"* ——前線の砦を築いて水源を壁の外に放置する人間はいない！ × *"dressed stone **for building walls**"* も同様）。また双方が知っているプロット上の設定数（× *"those border springs"*）を台詞で復唱しない。現場の数は到着時の地の文に置き、台詞には**新しい決断・反論・取引材料だけ**を載せる。
   - **質疑スケールの整合（Match Q&A Scale）**：作戦状況を問うなら直接 *"Did the northern outwork hold?"* と訊き、返答が部隊配置（*"The vanguard captain sealed the north road with infantry at dawn"*）であるにもかかわらず局所の小道具（× *"Are the abatis stakes lashed tight?"*）を尋ねるスケール不一致を起こさない。
4. **語尾食いつき応答（*"Even if [直前の復唱]..."* クッションの禁止）**：
   - 直前の台詞にある最も衝撃的な新情報へ直接食いついて返す。王が *"We build a stone fort there and leave a thousand men year-round"* と言ったら、元帥は *"A thousand men year-round? Across thirty miles of barren hills, how do we water and feed them?"* と即座に噛みつき、決して *"Even if we get the walls built up, how do we feed..."* と復唱クッションを挟まない。
5. **「背後階段からの幽霊カットイン登場」と進行係トランジションの禁止**：
   - **先に物理的な同席・接近を確立する**：騒がしい中庭で2人の将校が話している最中、背後5歩の階段から王や司令官が幽霊のように文を引き継いで割り込む登場を厳禁とする（× *"Dump stones down a spring and their pioneers clear it in two days," a voice cut in from the steps behind them*）。最初から軍議に同席させるか、歩み寄る姿を先に描写せよ。
   - 進行係のような場面転換台詞（× *"Now that outside matters are settled, let us discuss tonight's business"*）、口頭での *"First... Second... Third..."* パワポ列挙、一息150語の統計暗唱を禁じる。
6. **クリーンな会話タグと小道具いじりスパムのゼロ化**：
   - 2〜4行の応酬はテンポよく交わさせ、1文ごとに台詞を真っ二つに割って *杯を持ち上げる・羊皮紙を叩く・印章指輪を撫でる* 動作を挟まない。タグの80%以上は平易な *"said" / "asked"* または実際の作業動作に置き、**台詞前の監督ラベル**（× *"Without preamble, he laid out the stakes:"*）**と台詞後の自画自賛**（× *"every word struck home"*）**を全面禁止する**。

---

## 3. 英語LLM臭（AI Slop）＆アジア語直訳臭（Chinglish）封鎖ロック

- **「3連並立癖（Rule of Three）」と2語スタッカート開幕の排除**：形容詞や名詞を儀式的な3連セット（× *"cold, calculating, merciless"*, *"A parry, a twist, a thrust."*）にまとめる癖、および *"Silence fell."* / *"Hours passed."* の連発をやめる。
- **em-dash 上限**：1話あたりの em-dash（`—`、前後スペースなし）は厳格に **`2箇所以下`** とする。
- **英語LLMクリシェ・時間無視の慣用句・偽因果圧縮文・対比構文の排除**：*"a tapestry of", "a testament to", "a symphony of", "a deadly dance", "a stark reminder", "palpable tension", "pregnant silence", "let out a breath he didn't know he was holding", "shiver ran down his spine", "knuckles turned white", "a ghost of a smile"*、メタ時代タグ漏出（× *"twelfth-century iron"*）、**無関係な室内の状態と遠方の屋外到着を1文に押し込む偽因果トランジション**（× *"Hardly had the treasury accounts eased when dust darkened the northern highway"* ——実際の伝令や空間の橋渡しを入れること）、**物理的に不合理な比喩や輸送日数を無視したインク慣用句**（× *"hoofprints not yet cold"*、冷たい文書や金額に触覚熱を貼る *"scalding writ / burning sum"*、何日も陸海を運ばれた書状・写本・古文書に対する *"ink still wet / smelling of fresh ink"*）、修辞対比（× *"It was not X. It was Y."*）、文末の説明的 `-ing` しっぽ（× *"He sealed the writ, ending the audience."* → *"He sealed the writ."* で止める）を一掃する。
- **直訳臭（Chinglish / 翻訳調）の排除**：*"Courting death!", "fail to see Mount Tai", "sucked in a breath of cold air", "pupils shrank", "vomited a mouthful of blood", "original host"*、西洋貴族同士の *"Big brother / Second brother"* 呼称を完全排除する。
- **英語標準組版**：`UTF-8（BOMなし） + CRLF`、**段落行頭の字下げスペース完全ゼロ**、段落間は空行1行、ストレート引用符 `"..."` と `'`、**三人称地の文の感嘆符ゼロ**、日本語・中国語文字および全角約物ゼロ。

---

## 4. 厳格な三人称単一制限視点（Limited POV）・2段階監査・自動点検スクリプト（1〜3話単位）

1. **1シーン1視点（One Head Per Scene）**：シーン途中の視点ジャンプ（Head-Hopping）はゼロ。相手の打算は、視点人物が認識できる制度的・戦術的利害として見せるか、`* * *` で視点を切り替えて描き、偽の読心術（× *"The king could tell the bishop was thinking..."*）を禁じる。隠し物資・合言葉・巡回時刻は必ず作中の手続きで獲得させる。
2. **2段階監査（1バッチ厳格1〜3話、各話の冒頭文・末尾文を並べて重複比較）**：
   - **Pass 1（ペース・物理整合・引き算）**：1話の時間幅（20日早送りなし）、`city / castle / fort` の呼称固定、通路や行軍の物理整合、3行美談ではない真の損耗を点検し、後方要約と不介入の自己弁護文を全削除する。
   - **Pass 2（台詞単独音読＆脱AI臭）**：引用符内の台詞だけを声に出して読み、硬い前置き、非常識な軽口、*"enclose the springs inside the fort"* の常識説明、*"Even if..."* の復唱クッション、背後階段の幽霊カットイン、3連並立、天候・残り火フェードアウト話末、行頭スペース漏れを一掃する。
3. **Python 英語原稿自動点検スクリプト**：

```python
import pathlib, re, sys

CHINGLISH_AND_SLOP = [
    "courting death", "fail to see mount tai", "breath of cold air", "pupils shrank",
    "original host", "a tapestry of", "a testament to", "palpable tension",
    "pregnant silence", "breath he didn't know he was holding", "shiver ran down his spine",
    "knuckles turned white", "ghost of a smile", "symphony of", "deadly dance",
    "stark reminder", "monumental courtesy", "majestic etiquette", "strategic reserve",
    "sovereign equality", "precision gears", "scalding writ", "ink still wet",
    "little did he know", "storm was only beginning",
]
METRIC_LEAKS = re.compile(r"\b(meters?|kilometers?|centimeters?|kilograms?|celsius|km|kg)\b", re.I)
CJK_OR_FULLWIDTH = re.compile(r"[\u3000-\u303f\u3040-\u30ff\u4e00-\u9fff\uff00-\uffef]")

def audit_english_chapter(path_str: str):
    txt = pathlib.Path(path_str).read_text(encoding="utf-8")
    words, chars = len(txt.split()), len(txt)
    indented = [i + 1 for i, ln in enumerate(txt.splitlines()) if ln.startswith((" ", "\t", "\u3000"))]
    cjk_hits = CJK_OR_FULLWIDTH.findall(txt)
    metric_hits = METRIC_LEAKS.findall(txt)
    slop_hits = [p for p in CHINGLISH_AND_SLOP if p in txt.lower()]
    narration = re.sub(r'"[^"\n]*"', "", txt)
    narr_excl = narration.count("!")
    em_dashes = txt.count("—")
    print(
        f"{pathlib.Path(path_str).name} | Words:{words} | Chars:{chars} | EmDash:{em_dashes}(<=2) "
        f"| NarrExcl:{narr_excl}(0) | IndentedLines:{indented[:5]} | CJK/Fullwidth:{len(cjk_hits)} "
        f"| Metric:{metric_hits[:5]} | Slop:{slop_hits}"
    )

if __name__ == "__main__":
    for arg in sys.argv[1:]:
        audit_english_chapter(arg)
```
