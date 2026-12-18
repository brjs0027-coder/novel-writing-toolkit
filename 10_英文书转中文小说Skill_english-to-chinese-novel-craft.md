---
name: english-to-chinese-novel-craft
description: >-
  Translate, localize, rewrite, and audit English-language novels, web serials
  (Royal Road / Patreon / Kindle / LitRPG / progression fantasy), Western
  historical/military fiction, and modern sci-fi/thrillers into natural,
  zero-translationese commercial Chinese web-novel prose (for 番茄小说 and 起点中文网).
  Routes by genre while purging English passive voice, post-nominal relative
  clause chains, "he/she/his/her" pronoun spam, Western dubbed-movie clichés
  ("哦我的上帝/耸耸肩"), English LLM slop ("tapestry/palpable tension"), and Chinese
  court/wuxia anachronisms. Activate ONLY when converting or auditing English
  source texts into Chinese novels. Do NOT activate when writing in English or
  Japanese.
---

# 英文小说分类型转中文商业网文重铸工艺（`english-to-chinese-novel-craft`）

面向英文网文（Royal Road／Patreon／Kindle／LitRPG／系统升级流）、欧美历史军事小说及科幻悬疑小说转写为**地道中文商业网文（番茄／起点标准）**的总控与分类型重铸母库，与 `english-webnovel-craft`、`japanese-to-chinese-novel-craft`、`japanese-webnovel-craft` 共同构成**中・日・英双向互转闭环**，底层叙事减法、活人对话六铁律与标点底线全面协同 `web-novel-prose-craft`。

---

## 零、裁决优先级、「四类题材分流路由」与最高重铸四律

### 1. 生效优先级
**作者亲改与明确指令 > 单书 `GEMINI.md` 与本地专属 Skill > 本技能 ＋ 对应中文题材 Skill ＋ 主角风格插件 > 通用 `web-novel-prose-craft`**。

### 2. 开译第一步：判定英文原书赛道并对齐中文目标语域
不同类型的英文小说转中文时，称谓体系、度量衡口径与串味禁区截然不同，严禁一套老译制片腔或明清评书腔通翻所有题材：

| 英文原书类型 | 典型来源／标签 | 目标中文语域与协同题材 Skill | 核心防串味红线 |
| :--- | :--- | :--- | :--- |
| **A. 西欧历史／十字军／严肃低魔战记** | `Historical / Strategy / Low Fantasy` | 协同 `western-historical-craft` / `asoiaf-shared-writing`：走《冰与火之歌》精译本式平实冷硬现代白话 | 全员口语自称 **`我`**；行礼用`单膝跪地/抚胸躬身`；**严禁**翻成中式`微臣/末将/本王/老夫/客栈/掌柜/碎银子/抱拳/清君侧`，亦禁`尊贵的居伊陛下` |
| **B. 奇幻冒险／LitRPG／系统升级流** | `Royal Road / Progression / LitRPG / Isekai` | 起点／番茄轻奇幻与西幻商业语域 | 精简冗长英文 `[System Notification]` 为利落中文面板框；专名采用国内西幻通行译名（`Guild→公会`、`Potion→魔药`、`Mana→魔力`）；洗掉美式青少年俚语 `bro / dude / awesome` |
| **C. 近代航海／边疆拓荒／工业蒸汽** | `Age of Sail / Frontier / Steampunk` | 近代早期海权商业与火器冷峻白话 | 准确区分风帆舰船、滑膛火器、汇票公债与契约行会术语（`Brig→双桅横帆船`、`Musket→滑膛燧发枪`），不混入古代冷兵器衙门词 |
| **D. 现代都市／科幻悬疑／惊悚** | `Sci-Fi / Thriller / Urban Mystery` | 现代中文悬疑／科幻利落白话 | 度量衡统一转公制（`米 / 公里 / 公斤 / 摄氏度`）；砍掉美式口语泛滥的粗口助词与耸肩摊手动作 |

### 3. 跨语种“拆场面重铸”与最高减法四律（严禁顺着英文从句直译）
- **先拆场面利害，再按中文时间先后重铸**：英文习惯**核心动作放句首、后面挂一串 `which / that / who / where` 定语从句和 `-ing` 分词状语**，且高频使用被动语态。严禁顺句硬翻成三四十字的“的字长定语”或满篇“被……”；必须先拆出**谁先做了什么、接着发生了什么、涉及多少筹码利害**，用七成松弛平实的中文短分句顺流重写；修稿清禁词**必须按原意整句重新捋顺，严禁单字打补丁**。
- **狠砍英文水字、英文 LLM 套话与“未发生琐事自证旁白”**：
  - 前文已演完的事，后文绝不回头复述总结（直删 *"Everything finally clicked into place..."*、*"With that, the crisis was defused."*）；
  - 若英文原稿本身含英文大模型套话（`a tapestry of`、`a testament to`、`palpable tension`、`pregnant silence`、`let out a breath he didn't know he was holding`、`Rule of Three` 形容词三连排比），转中文时**直接按减法砍掉或化为具体物理动作**，绝不原样翻成“交织成一幅挂毯／可触摸的紧张感／吐出一口不知道憋了多久的气”；
  - 严禁写“看见工匠争执没去管，因为主帅管这种小事天黑都走不了”的自证旁白，严禁把 *"neither A nor B, simply C"* 翻成 `既没有A，也没有B，只是C` 凑字废话。
- **建筑与工程体量一词锁死**：按真实工期严分 `城市（city） / 城堡（castle，石砌主塔数年工期） / 石堡·哨堡（fort/outpost，数周抢修）` 并全章一词锁死，严禁换词漂移。

---

## 一、五大“英美译制片腔”根除与中文活人对话落地规程

### 1. 砍掉 70% 冗余代词与被动语态（破除“他的他的”机翻病）
- **病灶**：英文语法强制每个名词带物主代词（*He put his hand on his sword hilt and narrowed his eyes at his lieutenant*），直译成 ❌ `他把他的手放在他的剑柄上，对着他的副官眯起了他的眼睛`。
- **正向出口**：中文主语明确时**彻底删去多余的`他的 / 她的 / 它的`**（✅ `他按住剑柄，眯眼看向副官`）；把英文无灵主语句（*A wave of exhaustion washed over him*）和被动句（*The gate was barred by two guards*）转为自然中文人称主语句（`他浑身涌上一阵疲乏`、`两名卫兵落锁封死了大门`）。

### 2. 清零老译制片口头禅与“耸肩摊手”肢体刷屏
- **感叹与骂街归正**：
  - ❌ 禁译：`“哦，我的上帝啊！” / “老天爷啊，杰克！” / “该死的混蛋！” / “狗娘养的！” / “见鬼去吧！” / “听着，伙计” / “好吧，好吧……”`；
  - ✅ 正向出口：中世纪基督徒按宗教语境译 `“愿主垂怜。” / “主啊……”` 或短促怒斥 `“荒唐！” / “滚下去！” / “少废话。”`；现代悬疑按人物身份译自然中文口语，绝不刷八十年代配音片腔。
- **西式高频肢体套话降频**：
  - 英文小说极高频写 `shrugged（耸了耸肩）`、`spread his hands（摊开双手）`、`rolled his eyes（翻了个白眼）`、`arched an eyebrow（挑了挑眉）`。转中文时**至少砍掉或转化其中七成**（中文古装与严肃权谋统帅绝不会动不动对着大臣耸肩翻白眼！按语境化为 `不置可否`、`随手一摆`、`冷冷瞥了他一眼` 或直接省去）。

### 3. 称谓去译制片赘词，防滑入中式古装与半文半白酸腔
- **去除多余礼貌定语与姓名直呼**：英文 `My King / Your Grace / Noble Lord / Brother` 严禁直译为 `我的国王 / 尊贵的国王陛下 / 居伊陛下 / 大哥二哥（西方贵族间）` → 当面直称 **`陛下 / 殿下 / 大人 / 爵士`** 或直呼教名；严禁把上句刚说的形容词塞进下句称呼前当顶针回声（禁 `为守信的君主效劳`）。
- **活人说话日常水位测试（双向防跑偏）**：
  - 既禁译制片腔，**也绝对禁止为了“接地气”滑入半文半白伪古风（禁 `抑或 / 岂非 / 俱已 / 俱定 / 便可 / 便罢 / 实因 / 唯闻 / 话毕 / 伏乞`）或面对面绝不会说的生硬书面双字词（禁 `惜力 / 畏战 / 轻慢 / 怠慢 / 贻误`）**，同时禁北方胡同儿化音刷屏（`这会儿 / 一块儿 / 您老 / 瞅`）与现代职场包工头黑话（`办事糙了 / 掉链子 / 白手套 / 抓手`）。
- **活人对白排布六原则**：
  - ① 删掉 *"It is not that I begrudge the labor, Sire..."* 式免责垫话，直奔难处开口；
  - ② **75% 朴素直白务实话**，严禁硬抖反常识烂机灵；
  - ③ **纯增量零常识**（不把“沙漠修堡把水井圈进墙里”塞进台词，双方皆知底数归旁白）；
  - ④ **咬尾直顶接话**（删掉 *"Even if we..."* `就算[复述上句]……` 垫话）；
  - ⑤ **禁背后石阶幽灵插话登场**、禁报幕转场词、禁口语列 `第一、第二、第三` 与单口背百字报表；
  - ⑥ **去摸道具腰斩中毒**：严禁每两句劈开台词插 `端起银杯 / 敲击羊皮纸 / 摩挲戒指`，清零台词前后导演概括标签。

---

## 二、专有名词合并减负与度量衡单轨归正

1. **降低西史／奇幻阅读门槛（同地异名合一 · 拆白族谱金融黑话）**：
   - 英文历史与西幻原书常在几段内混用同一地区的三个专名（如 *Aquitaine / Gascony / Bordeaux*）或连甩王室族谱绰号、金融法务缩略词。转中文时**首次出场用半句大白话点明归属并全书锁定最好记的核心名称**（如统一称“海峡对岸的波尔多领地”），把晦涩抵押税制直接译成手机读者一眼秒懂的白话实事（如“从羊毛关税里扣钱抵旧债的字据”）。
   - 人名中间统一使用中文规范间隔号 **`·`**（U+00B7），船名不加引号。
2. **度量衡单轨归正（同书严禁公制、英制、中式旧制三锅混炖）**：
   - **历史与奇幻题材**：全文严禁混入中式 `丈 / 尺 / 寸 / 石 / 斗 / 斤 / 两 / 时辰 / 三更 / 一炷香`；英文的 `paces / yards / feet / miles / leagues / pounds / fathoms` 按目标单书规范统一转为 **`步（或米） / 尺（仅限遵循单书规定时） / 里地（或公里，注意 1 mile ≈ 1.6 km ≈ 3.2 华里，1 league ≈ 4.8 km ≈ 10 华里，严禁把 30 miles 写成三十里地！） / 海里 / 深水浅滩 / 磅 / 袋 / 桶`**；
   - **现代都市／科幻题材**：英尺、英里、磅、华氏度统一换算为国内读者直观的 **`米 / 公里 / 公斤 / 摄氏度`**。

---

## 三、中文商业网文排版归正、单章切分与动态账本

1. **物理版式一键归正（洗净英文零缩进与斜体标记）**：
   - 统一 **`UTF-8 无 BOM + CRLF`**；清除英文 Markdown 斜体 `*word*`、粗体 `**word**` 与分隔符 `* * *`；
   - 英文直引号 `"..."` / `'...'` 全部转为中文弯引号 **`“……”`** / **`‘……’`**；
   - 英文段落“行首零缩进”全部转为中文网文标准：**每段首行双全角空格 `　　` 缩进 ＋ 段落间单空行**；
   - 英文高频破折号 `—` / `--` 绝大多数化为中文逗号、句号或短分句，全章 `——` 严控 **`≤ 2 处`**；普通旁白**零感叹号**，对话内**零分号**。
2. **段落呼吸、章幅切分与章末三禁**：
   - 英文大段（常达 150–250 words）按中文气口拆分为 **`35–65 字` 左右的自然段**，并在主视角允许范围内于关键谈判节点用 1–2 句平实点明对手现实顾忌（消除英文严苛限制视角转中文后可能出现的晦涩感），相邻段切换对象必补顺承搭桥；
   - 英文单章（`2,000–3,500 words` 折合中文常超 4,500 字）可在自然戏剧转折点切分为 **`2,200–3,500 中文字/章`**（聚焦 1–2 场连续戏），并在双区《译改动态交接账本》记录 `英文 Ch.X ↔ 中文第 Y–Z 章` 映射、专名唯一译名与配角在场知情边界；
   - **章末三禁**：禁高频信使撞门急报尾、禁望地图下令明早拔营预告尾、**禁高频“风雪海雾＋余烬刀光”文艺空镜拉远尾（`< 10%` 且不连用）**。

---

## 四、1–3 章双遍精审与 Python 自动体检脚本

每次严格限审 **1–3 章**（第一遍核里程换算、砍英文套话与冗余代词、锁建筑通称；第二遍忘掉英文原句，遮住旁白出声裸读全部中文台词），定稿前运行以下脚本：

```python
import argparse, pathlib, re

LATIN_LEAK = re.compile(r"[A-Za-z]{2,}")
EN_PUNCT_MD = re.compile(r'["\'*]|--|—(?!—)')
DUBBED_TRANSLATIONESE = re.compile(
    r"哦，?我的上帝|我的天哪|该死的混蛋|狗娘养的|见鬼去吧|听着，?伙计|"
    r"耸了耸肩|摊开双手|翻了个白眼|交织成[^。]{1,10}挂毯|可触摸的紧张|不知道憋了多久"
)
SEMI_CLASSICAL = re.compile(r"抑或|岂非|俱已|俱定|便可|便罢|实因|唯闻|话毕|伏乞|惜力")
CN_WUXIA_IN_WEST = re.compile(
    r"掌柜|客栈|店小二|碎银子|铜钱|抱拳|拱手|作揖|老夫|老朽|微臣|末将|奴才|圣旨|清君侧|走火入魔|丹田|一炷香|一盏茶|三更"
)

ap = argparse.ArgumentParser()
ap.add_argument("--west", action="store_true", default=True, help="启用西幻/西史禁中式武侠衙门词检查")
ap.add_argument("files", nargs="+")
args = ap.parse_args()

for f in args.files:
    p = pathlib.Path(f)
    txt = p.read_text(encoding="utf-8")
    paras = [ln for ln in txt.splitlines() if ln.strip()]
    narration = re.sub(r"“[^”\n]*”", "", txt)
    issues = []
    if m := LATIN_LEAK.findall(txt):
        issues.append(f"英文单词残留({len(m)}处): {m[:8]}")
    if m := EN_PUNCT_MD.findall(txt):
        issues.append(f"英文直引号/星号/单破折号残留({len(m)}处): {set(m)}")
    if m := DUBBED_TRANSLATIONESE.findall(txt):
        issues.append(f"译制片腔/英文AI直译套话({len(m)}处): {m[:8]}")
    if m := SEMI_CLASSICAL.findall(txt):
        issues.append(f"半文半白/生硬书面词({len(m)}处): {m[:8]}")
    if args.west and (m := CN_WUXIA_IN_WEST.findall(txt)):
        issues.append(f"西幻西史串入中式武侠衙门词({len(m)}处): {set(m)}")
    his_rate = (txt.count("他的") + txt.count("她的")) / max(0.1, len(txt) / 1000)
    if his_rate > 12:
        issues.append(f"物主代词“他的/她的”密度过高({his_rate:.1f}处/千字)")
    bad_indent = [i + 1 for i, ln in enumerate(paras) if not ln.startswith("　　")]
    if bad_indent:
        issues.append(f"首行非双全角空格缩进(共{len(bad_indent)}段, 首处第{bad_indent[0]}段)")
    if "！" in narration or "!" in narration:
        issues.append("旁白含感叹号")
    if txt.count("——") > 2:
        issues.append(f"破折号超标({txt.count('——')}处 > 2)")
    print(f"[{'WARN' if issues else 'OK'}] {p.name}: " + (" | ".join(issues) if issues else "全部通过"))
```
