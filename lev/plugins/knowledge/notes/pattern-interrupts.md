---
id: pattern-interrupts
title: 视觉刺激与节奏变化
title_en: Pattern interrupts
topic: edit
tags: [节奏, 留存, 画面变化]
sources: [nateherkai/herk-edit-kit, AgriciDaniel/claude-youtube, maxazure/video-editing-skill, kurbaitaev/ghost-editor]
---
视觉刺激与节奏变化：在注意力快要散掉之前，故意给画面或声音来一点变化，比如换景别、推近、插一个画面、跳出一个字、一声音效，把观众拉回来。短视频里注意力掉得很快，每隔几秒一次有内容的小变化，就是在不停地把它重置。

## 什么时候用
- 口播、讲解、教程，任何一个画面停留超过 3~4 秒的地方。
- 开头 10 秒内要更密，因为最多的人在前几秒离开（见 [[retention-curve]]、[[hook-first-3-seconds]]）。
- 不用：情绪片、氛围片、ASMR 里，安静本身就是内容；也不要几种变化同时堆在一起。

## 能用的变化
| 类型 | 例子 | 成本 |
|---|---|---|
| 景别 | 推近 110%~120%、换机位（见 [[punch-in-zoom]]） | 最低 |
| 插入 | B-roll、截图、实物特写（见 [[b-roll]]） | 要有素材 |
| 文字 | 关键词大字、数字、要点卡（见 [[kinetic-typography]]） | 低 |
| 图形 | 箭头、圈画、进度条、图表 | 要做动效 |
| 声音 | 音效、音乐停一下、音乐换段（见 [[sound-effects]]） | 低 |
| 速度 | 加速、慢动作 | 看素材 |
| 人物 | 换位置、拿出道具、走近镜头 | 拍的时候安排 |

## 规则（经验值）
1. **频率**：每 2~5 秒一次，开头 10 秒内 1.5~3 秒一次；同一个画面别超过 5~6 秒没有任何变化。
2. **一次只来一样**：不要同一时刻又推近、又加音效、又弹字、又插 B-roll；全部叠在一起只留给最大的那个揭晓。
3. **每次变化都带内容**：弹出的字是关键词，插入的画面是说到的东西，推近落在重点句上。没有理由的变化就是噪音。
4. **轮换种类**：推近 → 文字 → B-roll → 音效。同一招每 3 秒用一次，它本身又成了新的「规律」。
5. **给休息**：密集 7~8 秒之后，留 1~2 秒稳一点的画面。
6. **新段落用大变化**：讲到新的一点时，画面和声音一起变（换景别 + 音效 + 章节字）。

## 例子：30 秒口播的变化表
| 时间（秒） | 变化 |
|---|---|
| 0.0 | 开头大字 + 第一句推近 |
| 2.5 | B-roll 1.5 秒 |
| 4.0 | 回到人脸，原景别 |
| 7.0 | 弹出关键词「3 个方法」+ 一声轻音效 |
| 9.5 | 推近，说第一个方法 |
| 12.0 | B-roll 2 秒 |
| 15.0 | 要点卡叠在一侧 |
| 19.0 | 换段：音乐变化 + 推近 |
| 24.0 | B-roll，结果画面 |
| 27.0 | 推近说结论 + 行动号召文字 |

## 常见错误
- 一直在放大缩小，画面像在呼吸。
- 每个剪点都配一声「嗖」。
- 满屏贴纸、表情、花字，严肃内容被弄得像段子。

## 在开拍里
- 用 `cut_read` 看时间线，找出超过 5 秒没有变化的地方（同一段里，也没有叠加层）。
- 手段：段的 `move`（`"in"` 慢推，`"out"` 一下推近再松开）；视频叠加层插 B-roll；段的 `text` 或文字叠加层；动效叠加层（如 `key-points`、`data-bars`，一条片子用同一个 `theme`）；`sounds` 放音效；`speed` 变速。
- 叠加层最多 20 个，声音最多 30 条，要用在刀刃上。

<!-- en -->
A pattern interrupt is a deliberate change in picture or sound just before attention drifts: a new shot size, a punch-in, an insert, a word popping up, a sound effect. Attention falls away fast in short-form video, and a small, meaningful change every few seconds keeps resetting it.

## When to use it
- Talking heads, explainers, tutorials: anywhere one picture stays up longer than 3–4 seconds.
- More often in the first 10 seconds, because most viewers leave in the first few (see [[retention-curve]], [[hook-first-3-seconds]]).
- Not in emotional, atmospheric or ASMR pieces, where stillness is the content, and never several changes stacked at once.

## What you can change
| Kind | Example | Cost |
|---|---|---|
| Framing | Punch-in to 110–120%, another angle (see [[punch-in-zoom]]) | Lowest |
| Insert | B-roll, a screenshot, a close-up of the object (see [[b-roll]]) | Needs footage |
| Text | A big keyword, a number, a key-points card (see [[kinetic-typography]]) | Low |
| Graphics | Arrows, circles, a progress bar, a chart | Needs motion work |
| Sound | A sound effect, the music pausing or changing section (see [[sound-effects]]) | Low |
| Speed | Speed-up, slow motion | Depends on footage |
| Performance | Changing position, producing a prop, stepping toward the lens | Planned at the shoot |

## Rules (rules of thumb)
1. **Frequency**: one every 2–5 seconds, every 1.5–3 seconds in the first 10; never more than 5–6 seconds of one picture with no change at all.
2. **One at a time**: don't punch in, add a sound effect, pop a word and cut to B-roll on the same moment; save the full stack for the one big reveal.
3. **Every change carries content**: the word that pops is the keyword, the insert is the thing being named, the punch-in lands on the key line. A change without a reason is noise.
4. **Rotate the kinds**: punch-in → text → B-roll → sound. The same trick every 3 seconds becomes a new pattern of its own.
5. **Allow rests**: after 7–8 dense seconds, give 1–2 calmer ones.
6. **Mark new sections with bigger changes**: when a new point starts, change picture and sound together (new framing + a sound effect + a chapter title).

## Example: change plan for a 30-second talking head
| Time (s) | Change |
|---|---|
| 0.0 | Opening title + punch-in on the first line |
| 2.5 | B-roll, 1.5 s |
| 4.0 | Back to the face, original framing |
| 7.0 | Keyword pops up, "3 ways", with a soft sound |
| 9.5 | Punch-in for the first way |
| 12.0 | B-roll, 2 s |
| 15.0 | Key-points card on one side |
| 19.0 | New section: the music changes + punch-in |
| 24.0 | B-roll of the result |
| 27.0 | Punch-in on the conclusion + call-to-action text |

## Common mistakes
- Zooming in and out constantly, so the picture seems to breathe.
- A whoosh on every cut.
- Stickers, emoji and decorated text everywhere, turning serious content into a joke.

## In 开拍
- Read the timeline with `cut_read` and find any stretch over 5 seconds with no change (one segment, no overlay).
- Tools: a segment's `move` (`"in"` for a slow push, `"out"` for a punch-in that eases back); a video overlay for B-roll; a segment's `text` or a text overlay; motion overlays (such as `key-points` or `data-bars`, with one `theme` per video); sound effects in `sounds`; `speed`.
- There are at most 20 overlays and 30 sounds per cut: spend them where they count.
