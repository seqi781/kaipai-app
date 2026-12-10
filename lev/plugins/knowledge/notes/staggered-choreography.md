---
id: staggered-choreography
title: 错落编排
title_en: Staggered choreography
topic: motion
tags: [动效, 错落, 编排]
sources: [Tejashmakwana/motionmaxxing, LottieFiles/motion-design-skill, iart-ai/motion-skills, haidrrrry/claude-remotion-skill]
---
一组元素（字、列表、卡片、柱子）同时出现，读起来是「一下子刷出来」；每个错开几帧，就成了一个有节奏的动作，眼睛也知道先看哪。错落编排决定**谁先动、隔几帧、从哪来**。

## 隔几帧（30 fps）
| 元素 | 间隔 | 备注 |
|---|---|---|
| 单个字母、小方块、网格 | 1~3 帧 | 间隔略不均匀（3,2,2,2…）更自然 |
| 整词（标题逐词出） | 2~5 帧 | 快节奏开头 2~4，普通标题 4~6 |
| 跟着旁白逐词出 | 8~12 帧 | 词落在念到它的那一刻（见 [[kinetic-typography]]） |
| 列表行、卡片 | 3~6 帧 | 大块内容 6 帧 |
| 片尾一组按钮和文字 | 约 8 帧 | 收尾放慢 |

- **总长封顶**：一组错落整体在 15~24 帧（0.5~0.8 秒）内铺完。条数 × 间隔超了，就缩小间隔，或者按离起点的距离错开。
- **重叠**：每个元素的动作时长约为间隔的 2 倍，前一个还没停稳后一个就开始，读起来是一个连贯的动作；等前一个完全停了再动下一个，像在加载。
- 例外：要读的长句列表，按读的速度一条一条来，不封顶（见 [[timing-and-spacing]]）。

## 谁先动
- 每一拍只有一个焦点。主角的动作最大、最慢、缓动最明显；配角更小、更快，让路。
- 同时最多三分之一的元素在动，其余停着。
- 方向有含义：从下方进 = 到来，从右进 = 前进，从左进 = 回顾，从上落 = 权威。一组元素来自同一个方向或同一个起点，方向混乱就是乱。
- 同一组用同一条缓动曲线，只错开起始时间；最后一个可以带一点点过冲当句号。

## 常用阵型
| 阵型 | 用在 |
|---|---|
| 按阅读顺序（上到下、左到右） | 列表、网格、要点 |
| 从中心向外 | 主视觉、Logo 组装 |
| 波浪（正弦错开） | 柱状图、连续的条 |
| 反向（下到上、最后进的先走） | 出场 |
| 随机 | 粒子、有机的东西 |

## 例子：4 条要点（30 fps）
第 1 条在第 10 帧开始，之后每条晚 4 帧（10、14、18、22），每条 12 帧减速滑入 40 像素；每条的下划线比文字晚 5 帧；第 34 帧全部到位，停 1.5 秒以上读完；出场反向，每条间隔 2 帧，8 帧加速离开。

## 常见错误
- 全部一起出现，或一起消失。
- 机械的等间隔（像网页加载列表），而且每个都等前一个停稳。
- 错落总长太长，最后一条出来时观众已经看完了第一条在发呆。
- 文字在观众读的时候还在动。
- 方向东一个西一个。

## 在开拍里
内置模板已经按这些规矩错开（见 [[remotion-templates-and-themes]]）：
- `title`：逐字跳出，字数少间隔 3 帧，字数多 1 帧（间隔 ≈ 18 ÷ 字数，限 1~3 帧）。
- `key-points`：标题先进，各条从 20% 时长处开始、均匀铺在 55% 的时长里，下划线跟在后面。
- `ending`：标题先落，下面每行从第 14 帧起、间隔 6 帧。
- 自己写组件时（[[remotion-basics]]）：`spring({frame: frame - start - i * 4, fps, config: {damping: 200}})`，`i` 是第几个元素。缓动见 [[easing]]，姓名条的进出场见 [[lower-thirds]]。

<!-- en -->
When a group of elements (letters, list rows, cards, bars) appears all at once, it reads as "the screen loaded". Offset each by a few frames and it becomes one rhythmic gesture, and the eye knows where to look first. Staggering decides **who moves first, how many frames apart, and from where**.

## How many frames apart (30 fps)
| Elements | Offset | Notes |
|---|---|---|
| Letters, small tiles, grids | 1–3 frames | slightly uneven gaps (3, 2, 2, 2…) look natural |
| Whole words (a headline building) | 2–5 frames | fast hooks 2–4, normal headlines 4–6 |
| Words following a voice-over | 8–12 frames | each word lands as it's spoken (see [[kinetic-typography]]) |
| List rows, cards | 3–6 frames | big blocks 6 |
| A closing stack of buttons and text | about 8 frames | endings slow down |

- **Cap the total**: a staggered group should finish arriving within 15–24 frames (0.5–0.8 s). If count × offset runs over, shrink the offset or stagger by distance from an origin point.
- **Overlap**: run each element's move for about twice the offset, so the next starts before the previous has settled; it reads as one gesture. Waiting for each to stop before starting the next looks like loading.
- Exception: a list of sentences people must read comes in at reading pace, not capped (see [[timing-and-spacing]]).

## Who moves first
- One focal point per beat. The hero gets the biggest, slowest, most clearly eased move; supporting elements are smaller and quicker, and get out of the way.
- At most a third of the elements in motion at once; the rest hold.
- Direction carries meaning: from below = arriving, from the right = forward, from the left = looking back, from above = authority. Bring a group from one direction or one origin; mixed directions read as chaos.
- One easing curve per group, vary only the start times; the last item may carry a tiny overshoot as a full stop.

## Patterns
| Pattern | Use for |
|---|---|
| Reading order (top-down, left-right) | lists, grids, key points |
| Centre out | hero visuals, logo builds |
| Wave (sine offsets) | bar charts, continuous rows |
| Reverse (bottom-up, last in first out) | exits |
| Random | particles, organic things |

## Example: four key points (30 fps)
Point 1 starts at frame 10 and each next one 4 frames later (10, 14, 18, 22); each slides 40 px in 12 frames with an ease-out; each underline follows its text 5 frames later; by frame 34 all are in place and hold at least 1.5 s to be read; they leave in reverse, 2 frames apart, accelerating out over 8 frames.

## Common mistakes
- Everything appears, or disappears, at once.
- Mechanical equal gaps (a web loading list), with each item waiting for the previous to stop.
- A cascade so long the viewer has finished reading the first item and is waiting for the last.
- Text still moving while it's being read.
- Elements coming from every direction.

## In 开拍
The built-in templates already stagger this way (see [[remotion-templates-and-themes]]):
- `title`: characters pop one by one, 3 frames apart for short titles, 1 for long ones (about 18 ÷ characters, limited to 1–3).
- `key-points`: the title first, then the points start at 20% of the length and spread over 55% of it, each underline following.
- `ending`: the title lands, then the lines below from frame 14, 6 frames apart.
- In your own component ([[remotion-basics]]): `spring({frame: frame - start - i * 4, fps, config: {damping: 200}})`, where `i` is the element's index. Curves: [[easing]]; name straps in and out: [[lower-thirds]].
