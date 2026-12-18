---
name: japanese-to-chinese-novel-craft
description: >-
  Translate, localize, rewrite, and audit Japanese-language novels, web serials
  (小説家になろう / カクヨム / ハーメルン / アルファポリス), historical war chronicles
  (歴史・時代小説・戦記), Western-style isekai/fantasy (異世界戦記・西洋風ファンタジー),
  Sino-historical court fiction (中華風ファンタジー・後宮), Japanese occult/folklore
  (和風あやかし・退魔), and modern suspense/drama into native, zero-translationese
  commercial Chinese web-novel prose (for 番茄小说 and 起点中文网). Routes by genre to
  pair with existing craft Skills while purging Japanese SOV calques, omitted
  subjects, ruby tags, measurement traps, kanji false friends, Chinese-wuxia
  etiquette leaks, and anime translationese. Activate ONLY when converting or
  auditing Japanese source texts into Chinese novels. Do NOT activate when
  writing in Japanese or English.
---

# 日文小说分类型转中文商业网文重铸工艺（`japanese-to-chinese-novel-craft`）

面向日文网文（カクヨム／小説家になろう／アルファポリス／ハーメルン）与日文文库小说转写为**地道中文商业网文（番茄／起点标准）**的总控与分类型重铸母库，与 `japanese-webnovel-craft` 构成双向互转闭环，底层单向减法、活人对话六铁律与标点底线全面协同 `web-novel-prose-craft`。

---

## 零、裁决优先级、「五类题材分流路由」与最高重铸四律

### 1. 生效优先级
**作者亲改与明确指令 > 单书 `GEMINI.md` 与本地专属 Skill > 本技能及分类型 `references/` 模块 ＋ 对应中文题材 Skill ＋ 主角风格插件 > 通用 `web-novel-prose-craft`**。

### 2. 开译第一步：判定原书赛道并加载分类型转译模块
不同类型的日文书转中文时，称谓体系、度量衡换算、专名还原与串味禁区截然不同，动笔前必读对应 `references/` 模块：

| 原书类型 | 典型日文标签／特征 | 必读分类型转译细则（按需加载） | 协同本机中文题材 Skill |
| :--- | :--- | :--- | :--- |
| **A. 日本历史／时代战记** | `歴史・時代・伝奇 / IF戦記 / 幕末` | [`references/type-a-japanese-historical.md`](./references/type-a-japanese-historical.md) | `japanese-historical-craft` |
| **B. 日系西幻／异世界领主战记** | `異世界転生・転移 / 西洋風戦記・領地経営` | [`references/type-b-western-fantasy-isekai.md`](./references/type-b-western-fantasy-isekai.md) | `western-historical-craft` / `asoiaf-shared-writing` |
| **C. 日系中华风历史／后宫权谋** | `中華風後宮 / 架空中華戦記 / 薬師・官吏` | [`references/type-c-sino-fantasy-court.md`](./references/type-c-sino-fantasy-court.md) | `chinese-historical-craft` |
| **D. 和风神怪退魔／东方仙侠** | `和風ファンタジー / 陰陽師・退魔 / 仙侠風` | [`references/type-d-occult-xianxia-modern.md`](./references/type-d-occult-xianxia-modern.md)（前半） | `chinese-xianxia-craft`（仅仙侠改写时） |
| **E. 现代都市／悬疑推理／日常** | `現代ドラマ / ミステリー / ラブコメ` | [`references/type-d-occult-xianxia-modern.md`](./references/type-d-occult-xianxia-modern.md)（后半） | `web-novel-prose-craft` |

### 3. 跨语种“拆场面重铸”与最高减法四律（严禁顺句直译）
- **先拆场面利害，再按中文 SVO 整句重铸**：甩开日语 SOV 动词置尾与连体长定语外壳，提取在场人物、动作先后、筹码数字与潜台词，用七成松弛平实的中文短分句从头顺写；修稿清禁词**必须整句重写，禁原地抠字打补丁**。
- **狠砍三类水字与“未发生琐事自证旁白”**：① 前文已演完的事，日文后文常跟一段 `つまり〜ということだった` 复盘解释，转中文**整句直删**；② 严禁写“看见小卒拌嘴没去管，因为主将管这事天黑都走不了”的自证废话与 `既没有A也没有B只是C` 凑字句；③ 砍掉配角瞪眼复述主角计策的捧哏解说与前后记求评分寒暄。
- **建筑与器物体量一词锁死**：同一据点按真实工期严分 `城市 / 城堡·本城（数年工期） / 石堡·砦·哨寨（数十日抢修）` 并全章一词锁死，严禁在`城堡`与`垒墙`之间换词漂移。

---

## 一、五大“日翻腔”根除与中文活人对话落地规程

1. **拆解前置套娃长定语**：超过 15–20 字的多层“的”字定语一律按中文观察先后拆成两三个短分句顺推；背景器物直呼通称，禁连挂三四重工艺定语。
2. **补齐省略主语与受话人（严禁摸道具腰斩中毒与幽灵插话）**：
   - 三人以上在场或授受关系切换时自然补清主语；补引导语只用极简 `某人道` 或真实大动作，**严禁每两句劈开台词插`端茶碗 / 摩挲印章 / 点桌面`**，清零台词前后导演概括标签，严禁背后石阶幽灵半截插话登场。
3. **洗净句尾黏着腔、委婉泡沫与二次元语尾**：
   - 清零 `……的啊 / 就是这么一回事 / 不禁……了起来 / 不由得被…… / 似乎……吧` 与 `不是A，而是B` 对仗排比；
   - 历史与正剧彻底清零句尾 `……呢 / ……哟 / ……呐 / ……哦`、`“纳尼？！” / “唔呣”`，以及把 `〜じゃ` 硬翻成满嘴 `老夫……呐` 的舞台腔。
4. **活人说话水位测试（防“刚出日翻坑，又掉半文言、`惜力`书面词或武侠抱拳坑”）**：
   - **口语日常水位**：既禁 `抑或 / 岂非 / 俱已 / 俱定 / 便可 / 便罢 / 实因 / 唯闻 / 话毕 / 伏乞` 等半文半白虚词，**也严禁退进`惜力 / 畏战 / 轻慢 / 怠慢 / 贻误`等面对面谈事绝不会说的书面双字词**，禁北方胡同儿化音刷屏与现代职场包工头黑话（`办事糙了 / 掉链子 / 白手套 / 抓手`）；
   - **75% 朴素务实 ＋ 纯增量零常识 ＋ 咬尾直顶**：75% 台词就事论事（禁硬抖反常识烂机灵），内行之间绝不把“修堡把水井圈进墙里”这类废话常识塞进台词，接话咬尾直顶（删掉`就算[复述上句]……`垫话）；
   - **日本史转中文严禁串入中式武侠礼**：日文 `一礼した / 平伏した / 膝をついた` 必须译为**`欠身低头 / 跪坐两手按席平伏 / 单膝折跪俯首`**，**绝对禁止翻成中式武侠`抱拳 / 拱手 / 作揖`，军门严禁翻成`辕门`，百姓严禁自称`草民`**！

---

## 二、伪友汉字词、卢比注音剥离与 8 倍度量衡生死线

1. **核心日汉伪友词排雷**：`手紙→书信`、`怪我→受伤`、`大丈夫→没事/稳妥`、**`放心（ほうしん）→愣神呆住（切勿反译成放心！）`**、**`妙だ→古怪蹊跷（切勿译成妙啊！）`**、`大家→房东/大师`、`邪魔→打扰/碍事`、`勉強→钻研/算便宜`、`無理→办不到/硬来`、`油断→大意`、`覚悟→做好准备/领死（禁刷觉悟吧）`、`違和感→不对劲/蹊跷`、`皮肉→讽刺`、`始末→收拾善后`、`手配→安排/通缉`、`調達→筹措采买`、`屋敷/宿屋→宅邸/旅店（按题材分流）`。
2. **卢比与日式字形清零**：彻底剥除 `｜漢字《かんじ》` 的竖线与 `《》` 假名注音，只留规范简体字；彻底转写日式新字体（`気→气 / 戦→战 / 剣→剑 / 竜→龙 / 鉄→铁 / 銭→钱 / 関→关 / 図→图 / 発→发 / 変→变 / 実→实 / 応→应 / 覚→觉 / 証→证 / 払→拂 / 抜→拔 / 歩→步 / 辺→边 / 澤→泽 / 國→国`）与和制字（`戻 / 込 / 働 / 匂 / 畑 / 辻 / 雫`）。
3. **`里` 与 `一刻` 的 8 倍换算生死线**：`1 日本里（36町 ≈ 3.93km）≈ 8 华里`、`日本一刻 ≈ 2 小时 ≈ 中文一个时辰`、`三间枪 = 一丈八尺（绝非三丈！）`，必须按目标题材单轨度量衡准确换算，严禁原数照抄或同书公制华里混炖！

---

## 三、中文商业网文排版归正、首尾三禁与动态账本

1. **物理版式一键归正**：`UTF-8 无 BOM + CRLF`，零 Markdown；`「」/『』` 全转中文弯引号 `“”/‘’` 并补齐句末标点；清除日文单格缩进与 `！？　` 空格，统一为**每段首行双全角空格 `　　` ＋ 段间单空行**；旁白**零感叹号**、对话内**零分号**、破折号 `——` 单章 **`≤ 2 处`**。
2. **段落呼吸与首尾三禁**：捏合轻小说一句一行碎段为 **`35–55 字` 自然弹性段**（`>90 字` `<10%`，切换对象必补顺承搭桥），按 `2,200–3,500 字/章` 弹性合切章（聚焦 1–2 场连续戏）；日常章首日历天气头 `< 10%`；**章末三禁“冲进急报尾”、“眺望传令预告尾”及“风雪水汽＋余烬刀光文艺空镜尾”（`< 10%` 且不连用）**。
3. **双区《译改动态交接账本》**：常驻锁定唯一专名译表与称谓关系；滚动记录话章映射、钱粮兵力实账与配角在场知情边界。

---

## 四、1–3 章双遍精审与分类型自动体检脚本

每次严格限审 **1–3 章**（第一遍核换算、砍水字补主语、锁建筑通称；第二遍忘掉日文，遮住旁白出声裸读全部中文台词查日常水位与咬尾快接），定稿前运行以下体检脚本：

```python
import argparse, pathlib, re

JP_KANA = re.compile(r"[\u3040-\u309f\u30a0-\u30ff]")
JP_PUNCT_RUBY = re.compile(r"[「」『』・｜]|――|…{1}(?!…)|!\?|\?!|！！|！？|[！\?？]　")
JP_SHINJITAI = re.compile(r"[気戦剣竜鉄銭関駅図読訳発変実応覚証払抜歩戻込働匂畑辻雫辺斎桜澤邊齋廣國氣體戰劍龍]")
TRANSLATIONESE = re.compile(
    r"(?:呢|哟|呐|哦)[”！？」]|违和感|做好觉悟|觉悟吧|屋敷|宿屋|手配|调达|"
    r"不禁[^。！？\n]{1,12}了起来|就是这么一回事|也就是说|不由得被"
)
SEMI_CLASSICAL = re.compile(r"抑或|岂非|俱已|俱定|便可|便罢|实因|唯闻|话毕|伏乞|惜力")

GENRE_BANS = {
    "jp_hist": re.compile(r"皇军|太君|八嘎|哟西|大佐|公公|奴才|圣旨|虎符|某家|洒家|掌柜|客官|碎银子|抱拳|拱手|揖手|作揖|辕门|草民|兵部忠烈簿"),
    "west_fantasy": re.compile(r"掌柜|客栈|店小二|碎银子|铜钱|抱拳|拱手|老夫|老朽|微臣|末将|奴才|圣旨|清君侧|走火入魔|丹田"),
    "cn_hist": re.compile(r"银货|铜货|大小姐|骑士团|公会|魔药|米|公里|公斤"),
    "xianxia": re.compile(r"初期|中期|后期|大圆满|被动技能|面板|米|公里|公斤"),
    "modern": re.compile(r"老夫|在下|阁下(?!.*外交)|羁绊"),
}

ap = argparse.ArgumentParser()
ap.add_argument("--genre", choices=list(GENRE_BANS), default="jp_hist")
ap.add_argument("files", nargs="+")
args = ap.parse_args()

for f in args.files:
    p = pathlib.Path(f)
    txt = p.read_text(encoding="utf-8")
    paras = [ln for ln in txt.splitlines() if ln.strip()]
    narration = re.sub(r"“[^”\n]*”", "", txt)
    issues = []
    if m := JP_KANA.findall(txt):
        issues.append(f"假名残留({len(m)}处): {''.join(m[:10])}")
    if m := JP_PUNCT_RUBY.findall(txt):
        issues.append(f"日式引号/卢比/空格标点残留({len(m)}处): {set(m)}")
    if m := JP_SHINJITAI.findall(txt):
        issues.append(f"日式新字体/和制字残留: {set(m)}")
    if m := TRANSLATIONESE.findall(txt):
        issues.append(f"日轻翻译腔/伪友词({len(m)}处): {m[:8]}")
    if m := SEMI_CLASSICAL.findall(txt):
        issues.append(f"半文半白/生硬书面词({len(m)}处): {m[:8]}")
    if m := GENRE_BANS[args.genre].findall(txt):
        issues.append(f"[{args.genre}]跨题材串味禁词({len(m)}处): {set(m)}")
    bad_indent = [i + 1 for i, ln in enumerate(paras) if not ln.startswith("　　")]
    if bad_indent:
        issues.append(f"首行非双全角空格缩进(共{len(bad_indent)}段, 首处第{bad_indent[0]}段)")
    narr_excl = narration.count("！") + narration.count("!")
    if narr_excl:
        issues.append(f"旁白感叹号({narr_excl}处)")
    dashes = txt.count("——")
    if dashes > 2:
        issues.append(f"破折号超标({dashes}处 > 2)")
    print(f"[{'WARN' if issues else 'OK'}] {p.name}: " + (" | ".join(issues) if issues else "全部通过"))
```