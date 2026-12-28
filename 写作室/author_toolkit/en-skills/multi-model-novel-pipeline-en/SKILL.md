---
name: multi-model-novel-pipeline-en
description: Plan a lower-cost serial production run with Carbon scene cards, targeted Helium or Neon drafting, and narrow revision patches, keeping each model's prose checks separate.
---

# Budgeted serial production

**Dialogue and follow-through**　台詞だけを切り出さず、きっかけの動作と前後のやり取りを添えて引き継ぐ。次の担当は誰の疑問にどう答える場面かを確かめ、第三者の割り込みも含めて自然な口調に整える。策が実現するまでの具体的な一手を確認し、会話全体で読み返してから返す。

Use for model combinations, chapter batches, director cards or a light correction pass. Give operating notes in English. Preserve the author’s manuscript language. Counts below are Chinese characters, so use equivalent scene density and the author's length target for other languages. Treat the original aim of roughly 80% less premium output and two to three times the drafting speed as targets. Record actual use if available. A full second rendering of a fast draft defeats that budget.

## 1. Direct a batch

Read the outline, last accepted ending, name list, locked facts, resources and open promises. If any external record is missing, reconstruct only supported facts from the supplied chapters and mark uncertainty. Have Gemini Carbon (Medium) outline 5–10 chapters per pass. For each, write a 350–450 character card with four entries.

- Opening position and a route through two or three scenes. Change ground for successive confrontations, such as a loading ramp, moving ferry, then the far landing.
- A concrete early means of executing the move and a visible payoff. Conceal a signed warrant in the ferry's receipt book before the toll collector challenges the passengers. State whose decision it changes.
- Two genuine frictions with workable answers. A low tide may force unloading midway and a damaged seal may require a witness already established on board.
- One immediate expenditure or capture and the exact outline hook reached in the final three to five paragraphs. Mark all closing inventory [handoff only, exclude from prose].

Cards contain actions, leverage and places. Omit dialogue, finished prose, ready-made metaphors and analysis words such as 底色、抓手、亮肌肉、扎穿死穴、降维打击. Write the card and continuity sections inline when no file workspace is authorized.

## 2. Draft by dominant scene

Give roughly 60–70% of mid-to-late routine chapters to a fast writer in groups of two or three, each about 3,000–3,800 Chinese characters. Supply cards and the latest handoff. Carry changes into the next chapter. Assign roughly 30–40%—including the opening 5–10 chapters that set baseline voice, decisive reversals and volume finales—directly to Carbon. Apply only the current writer's preventive checks.

- **Helium High or Extra High** suits marches, arithmetic, construction, engineering losses, tactical probes and transitions. Preserve its 47–50 character rhythm. Complete clipped phrases like 压低声 and 语声生硬, distinguish impact 闷响 from 闷声, name a garrison's location, and give pay its unit. Exclude 现钱. Remove commentary misreading an ultimatum as courtesy, sitcom threats, fragmentary evasions and abrupt switches of addressee. One listener and one matter per quote. Keep gesture interruptions at or below 12%, avoid repeated adjacent gestures and let reactions replace praise.
- **Neon High or XHigh** suits rival voices at court, in council, workshops or camps. Keep the scope of question and answer equal. Ask about the defended pass if the reply concerns troops. A whole army halts, a lone rider reins in. Name the tax gate or estate. Expand invented compounds such as 摆阵吓人、签硬契、压声道 and remove narrator verdicts. Lock one rendering of each name. In period speech use a finger's breadth or a local unit. Check what can actually be smelled or heard from the room.
- **Carbon Medium** handles spatially complex payoffs, third-party evidence and technical reversals. Where 刚A，B就… links distant unrelated events, insert a messenger or move the viewpoint. Remove impossible images, damp ink after days at sea, overheated documents, 恢弘礼数, modern policy slogans, invented medical restrictions and blunders a veteran would never make. Speak plainly about illness. Keep ranks and forms of address local to the setting. Avoid computing a payment twice. Give dialogue over 45–50 characters a natural opening for a reply. Keep turns of 60 or more below 12% and paragraphs up to 25 characters near 15–22%. Protect complete sentences and attached introductions.

## 3. Read everything and patch sparingly

Have Carbon inspect all drafts, including its own. Preserve roughly 95% of fluent text. Aim for 3–8 evidenced repairs, up to 10 for a chapter with clear faults. Never manufacture edits. Use exact local edit_file replacements when authorized or return anchored before/after patches. Never run write_file to regenerate the whole chapter.

Check natural colloquial flow first—recasting blueprint-passive geometry (由……呈三十度斜躺), twenty-character pre-name résumé modifiers (preserving brief natural epithets like 这位落魄老头), catalog/statute full names in ordinary speech or action (use everyday short names), cryptic cold-cut openings, and Chinese 现银/碎银 leaks in Western minted-coin settings—then check hybrids, modifier fit, 得 for results (逼得犯了病) versus 的 for emphasis (病是被逼出来的), vague referents, mixed imagery, implausible sensory range, modern jargon, failed transitions, duplicated names and weak closing hooks. Recast the affected sentence naturally. At an interruption, freeze the hand in the preceding line. Reaching for a hanging gun calls for a warning against touching it. Holding it allows a demand to put it down. A direction to leave it upstairs belongs after the danger passes. Adjust the lead-in as well if the physical state changes.

## Running it

For manual use, exchange only the cards, current continuity notes and chapter range for each stage. In an authorized Antigravity session with invoke_subagent, the Carbon lead can prepare a smaller 2–3 chapter batch, give an isolated Helium XHigh or Neon High worker the cards and constraints, and check the result itself. If model switching is unavailable, keep the active host and run the three passes sequentially. State which models actually ran. Never send work elsewhere on the strength of a role label.

Confirm the target hook, format and remaining continuity. Default Chinese manuscript files use UTF-8 without BOM, CRLF and two full-width indentation spaces. Update the handoff with accepted chapter, positions, quantities, setup, unresolved consequences and next entry point. Report actual edits and pending issues separately from fiction.

## Model tier, dialogue logic and grand-finale closure

- **Default to pure `Gemini Carbon (Medium)` (`4C Medium`)**: For commercial signing drafts and full-book anti-AI revisions, use pure `Gemini Carbon (Medium)` end-to-end rather than `High` (which over-thinks and invents unmotivated forensic details) or 3-model 3–10-word surface patching. During anti-AI revision, recast stiff dialogue blocks as whole paragraphs while preserving plot, ledger facts and author hand-edits.
- **Four human-dialogue logic checks**: (1) **Servants and orderlies obey routine fetch orders without backtalk**—never have a page freeze and ask the monarch what a copper pot and salt are for; (2) **Reply to the speaker's main point, never snap at an incidental adjective**—when a steward argues ship biscuit keeps six months at sea despite chewing hard, never reply `“硬不硬我吃得出来”`; (3) **No unmotivated forensic paranoia**—without prior poisoning setup, ask whether grain and well water suffice for the army rather than `“井水可干净？” / “井水都扣着石盖没动过手脚”`; (4) **Respect status-direction semantics, clean indirect-question syntax and setting register**—timid junior clerks `连句硬话/脏话都不敢说` (never top-down `说重话`), never splice `问了一句` onto a declarative clause (`封蜡颜色不对`), exclude two-character compressed coinages (`铁规 / 铁则 / 铁账`), allow brief evocative epithets (`这位落魄老船长`) and kinetic combat adverbs (`猛地 / 狠狠 / 死死`) in moderation, and keep northern street slang (`准话 / 撕破脸动刀`) out of Western or Japanese settings.
- **Serial chapter endings vs. book grand finale**: Ordinary serial chapters follow the chapter-ending bans, **but the book's final 2–3 chapters and final chapter are strictly exempt**—never cut off mid-conversation (such as proposing to name a hatchling without naming it) or on a trivial door-closing beat; deliver complete institutional and character closure and end on a standalone `　　全书完。` (`THE END.`).

- **Pure `Gemini Carbon (Medium)` (`4C Medium`) Lock & Military Command Discipline**: Default to pure `Gemini Carbon (Medium)` end-to-end (never `High`, and without artificial 3–10-edit caps during anti-AI revision). **Inside a formed campaigning army, field camp, or fleet, subordinate lords, captains, or allied vessels must never privately pull troops out of camp to wage unauthorized private battles or raids without orders** (frame local clashes only as a vanguard officer begging to attack and being held back, an authorized patrol lured across its boundary and disciplined afterward, or actual mutineers arrested under martial law).
