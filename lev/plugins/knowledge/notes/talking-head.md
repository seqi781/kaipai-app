---
id: talking-head
title: 口播
title_en: Talking head
topic: format
tags: [口播, 跳剪, 字幕]
sources: [kurbaitaev/ghost-editor, vyralcontent/content-skills, OpenMontageInc/OpenMontage, maxazure/video-editing-skill]
---
一个人对着镜头说话：观点、知识、经验、个人品牌都靠它。内容在话里，剪辑的任务是把话变紧、把画面变活，让人听得进、看得住。

## 什么时候用
- 适合：观点、答疑、经验分享、知识点、人设账号。
- 不适合：要「看见」才懂的东西（操作、变化、地方），那就改成 [[tutorial-howto]] 或 [[explainer]]，口播只做串联。

## 结构和字数
| 时长 | 结构 | 中文字数 |
|---|---|---|
| 15 秒 | 结论钩子 → 一个理由 → 一句收尾 | 60~75 字 |
| 30 秒 | 钩子（0~3 秒）→ 交代（3~8 秒）→ 2 个要点各带例子 → 回报 → 行动号召 | 120~150 字 |
| 60 秒 | 钩子 → 交代 → 3 个要点 → 回报 → 行动号召 | 250~300 字 |

按每秒 4~5 个字估（经验值），见 [[voiceover-writing]]。第一句就是结论或冲突，不要「大家好，我是……」，见 [[hook-first-3-seconds]]。

## 选条和去停顿
- 同一句说了好几遍：留后面那遍（人越说越顺），一口气说完的几句整段保留，不要每句拆开挑。
- 停顿 0.5 秒以上剪掉，更短的留着，那是说话的呼吸；口播绝不加速。
- 跳剪是这种形式的常态（见 [[jump-cut]]）。接缝处交替用原景别和推近一档（约 110%~120%），重点句、包袱再推近一些（见 [[punch-in-zoom]]）。

## 画面要一直有变化
- 每 2~4 秒换一次东西：推近、B-roll、字卡、要点卡（见 [[pattern-interrupts]]）。
- B-roll 放在说到的那个名词上，1~3 秒，盖住跳剪（见 [[b-roll]]）；但人脸要占大部分时间，观众是来看这个人的。
- 竖屏构图：眼睛在画面上方三分之一处，头顶留白少；字幕不能压脸，也不能落进平台按钮区（见 [[safe-zones]]）。

## 字幕和声音
- 字幕必加，大字、两行以内，重点词可以逐词高亮（见 [[word-by-word-captions]]）。屏幕上只出现他说过的话。
- 人声清楚第一；配乐压在人声下面并自动闪避，整体响度交给出片统一。

## 常见错误
- 开头先自我介绍、先铺背景。
- 一个景别撑到底，5 秒以上画面没变化。
- 把说话加速「省时间」，声音变尖、观众出戏。
- B-roll 和话无关，或者多到看不见人。
- 字幕压脸、被平台按钮挡住；错别字和人名没校。

## 在开拍里
1. `transcribe` 转写素材（`hint` 填人名、术语），再用 `transcript_fix` 改错字。
2. 按内容挑要留的句子：最好的那遍、去掉口误和重来，得到 `keep` 时间段，调用 `talk_cut(file, keep, pause=0.5)`。
3. 把返回的 `segs` 原样按顺序放进 `cut_propose`：`aspect: "9:16"`，`captions: "auto"`，`caption_size: "l"`，`caption_pos: "lower"`；横拍素材竖着出用 `fit: "cover"` 加 `focus` 对准脸。
4. 开拍没有「固定放大」的参数：推近用 `move: "in"`（整段从 1.0 慢慢推到 1.15），放在重点句、包袱上。B-roll 用叠加层 `{"kind": "video", "src": …, "start", "dur", "w": 1}` 盖在人上面，说话声照常继续（竖拍的 B-roll 在竖屏里才能盖满）。姓名条用 Remotion 的 `lower-third`，要点用 `key-points` 叠加层（同一条片子用同一个 `theme`）。
5. 配乐 `music` 设 `duck: true`，音量放低。这种形式开拍有现成的玩法「口播精剪」。

<!-- en -->
One person talking to the camera: the format behind opinions, advice, expertise and personal brands. The content is in the words; editing makes the speech tight and the picture lively so people keep listening and watching.

## When to use it
- Good for opinions, Q&A, lessons learned, explainers by an expert, personality-led accounts.
- Not for things that have to be seen to be understood (a process, a change, a place): make those a [[tutorial-howto]] or an [[explainer]] and use the talking head only to connect the parts.

## Structure and word counts
| Length | Structure | English words |
|---|---|---|
| 15 s | Hook with the conclusion → one reason → a closing line | 35–45 |
| 30 s | Hook (0–3 s) → context (3–8 s) → two points with an example each → payoff → call to action | 75–90 |
| 60 s | Hook → context → three points → payoff → call to action | 150–180 |

Estimate about 2.5–3 spoken words per second (a rule of thumb; see [[voiceover-writing]]). The first sentence is the conclusion or the conflict, never "Hi guys, I'm…"; see [[hook-first-3-seconds]].

## Choosing takes and cutting pauses
- When a sentence was said several times, keep the later take (people warm up); keep sentences spoken in one breath as one piece rather than picking each separately.
- Cut pauses of 0.5 s or more and keep shorter ones: they are the speaker's breathing. Never speed up speech.
- Jump cuts are normal in this format (see [[jump-cut]]). At the joins alternate the original framing with a push-in of about 110–120%, a little more on the key line or punchline (see [[punch-in-zoom]]).

## Keep the picture changing
- Change something every 2–4 seconds: a push-in, B-roll, a text card, a key-points card (see [[pattern-interrupts]]).
- Put B-roll on the noun being said, 1–3 s, covering a jump cut (see [[b-roll]]); but keep the face on screen most of the time: viewers came for the person.
- Vertical framing: eyes about a third of the way down the frame, little headroom; captions never over the face and never in the area the app's buttons cover (see [[safe-zones]]).

## Captions and sound
- Always caption: big type, two lines at most, key words can light up word by word (see [[word-by-word-captions]]). Nothing appears on screen that the speaker didn't say.
- A clear voice comes first; music sits under it and ducks; leave overall loudness to the export.

## Common mistakes
- Opening with an introduction or background.
- One framing for the whole video, nothing changing for five seconds or more.
- Speeding up speech "to save time": the voice goes thin and viewers notice.
- B-roll unrelated to the words, or so much of it that the speaker disappears.
- Captions over the face or under the app's buttons; typos and misspelled names.

## In 开拍
1. `transcribe` the footage (put names and terms in `hint`), then fix misheard words with `transcript_fix`.
2. Decide what to keep by content (the best take, no slips or restarts) and call `talk_cut(file, keep, pause=0.5)`.
3. Put the returned `segs` into `cut_propose` as they are and in order: `aspect: "9:16"`, `captions: "auto"`, `caption_size: "l"`, `caption_pos: "lower"`; for horizontal footage in a vertical video use `fit: "cover"` with `focus` on the face.
4. 开拍 has no fixed-zoom setting: a push-in is `move: "in"` (a slow zoom from 1.0 to 1.15 across the segment); use it on the key line or the punchline. B-roll goes in an overlay `{"kind": "video", "src": …, "start", "dur", "w": 1}` over the speaker while the voice carries on (only vertical B-roll covers a vertical frame completely). A name strap is Remotion's `lower-third`, key points the `key-points` overlay (one `theme` for the whole video).
5. Music with `duck: true` at a low volume. 开拍 has a ready-made idea for this format, the talking-head cut.
