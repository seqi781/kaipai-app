---
id: shot-list
title: 分镜表
title_en: The shot list
topic: camera
tags: [分镜表, 前期, 生成计划]
sources: [wuwangzhang1216/DirectorSKILL, eternityspring/shuohao-skills, lemomo-ai/lemo-opuscar]
---
分镜表是一张表，一行一个镜头。用 AI 做视频时，一行就是一条要生成、要找或要拍的素材。它把脚本变成能检查的画面：景别够不够丰富、运镜是不是太多、总时长对不对、哪几条最难生成、大概要花多少钱，都在动手前看得清清楚楚。

## 列
| 列 | 写什么 |
|---|---|
| 号 | s01、s02……；一行拆成两行时用 s04a、s04b，别的号不变 |
| 秒 | 这个镜头在成片里多长 |
| 作用 | 观众看完这个镜头知道了什么、感到了什么 |
| 景别 / 角度 | 见 [[shot-sizes]]、[[camera-angles]] |
| 运镜 | 只写一种（见 [[camera-movement]]） |
| 画面 | 谁在哪、做什么，从开始的样子到结束的样子 |
| 声音 | 台词、音效、音乐的变化 |
| 来源 | 生成、素材库、自己拍、动效 |
| 风险 | 低、中、高：难生成的要提前改 |

简化版只要三列：号、画面、动作（从开始到结束）。

## 规则
- **每一行都有作用**：说不出来，删掉这一行。
- **一行一种运镜**：一行里写了两种，拆成两行。
- **上一行的结束就是下一行的开始**：人站在哪、拿着什么、光从哪来，接得上。
- **相邻两行景别至少差两级，或者角度差 30 度以上**；别让两个同景别的固定镜头挨着。
- **先处理高风险的行**：复杂的手部动作、人群、360 度环绕、希区柯克变焦，在纸上就拆开或换个拍法；静物、航拍、细节最稳（见 [[insert-and-detail-shots]]）。
- **时长要加得起来**：短视频的镜头大多 1 到 3 秒。生成的片段是 2 到 10 秒，动作常比写的早一点发生，所以每条比镜头多生成 1 到 2 秒，剪的时候挑最好的那段。
- **算一算钱**：`ai_video` 每秒 ¥0.05（2026 年的价格），十条 5 秒的片段一轮约 ¥2.5；高风险的行按两三轮算（见 [[budget-and-cost]]）。

## 例：30 秒竖屏《凌晨四点的面包店》（9:16）
| 号 | 秒 | 作用 | 景别 / 角度 | 运镜 | 画面（开始 → 结束） | 声音 |
|---|---|---|---|---|---|---|
| s01 | 2 | 钩子 | 特写 / 顶拍 | 固定 | 一双手把面团摔在案板上 → 面粉扬起 | 「啪」 |
| s02 | 2 | 在哪、几点 | 大远景 / 高机位 | 固定 | 黑着的街上只有一家店亮灯，窗里一个人影 | 风声 |
| s03 | 3 | 他是谁 | 近景 / 平视 | 慢推 | 师傅揉面 → 抬头看墙上的钟 | 揉面声 |
| s04 | 1 | 时间 | 大特写 | 固定 | 钟面，指针在四点（数字后加） | 嘀嗒 |
| s05 | 4 | 过程 | 特写 / 侧面 | 横移 | 托盘上一排面团，近处托盘边缘掠过 | 音乐进 |
| s06 | 3 | 转场 | 中景 | 甩镜出 | 推托盘进烤箱 → 向右甩出 | 「嗖」 |
| s07 | 3 | 回报 | 微距 | 甩入后停稳 | 向右的拖影 → 停在出炉的面包上，表皮裂开、冒热气 | 噼啪声 |
| s08 | 4 | 反应 | 近景 | 轻微手持 | 第一位客人推门 → 师傅笑了 | 门铃 |
| s09 | 4 | 产品 | 特写 / 顶拍 | 固定 | 面包被掰开，冒着热气 | 酥皮碎裂声 |
| s10 | 4 | 收尾 | 远景 | 慢拉 | 门口排起小队，天亮了；上方三分之一留给店名 | 音乐收 |

## 竖屏和横屏
画幅写在表的最上面，每一行的构图都按它来。竖屏的表里多写一句字放哪：比如上方三分之一留空给标题（见 [[framing-and-negative-space]]）。

## 在开拍里
- 每一行对应 `ai_videos` 里的一条，`name` 用行号（如 `"s03"`），`aspect_ratio` 和剪辑单的 `aspect` 一致；一次最多 12 条。
- 每一行对应剪辑单里的一段：`dur` 是「秒」，`move`、`trans` 照「运镜」列，「作用」写进段的 `why`，时间线上就能看到每一刀为什么在那里。
- 动手生成前，先把每行的画面做成故事板，看一遍再花钱（见 [[storyboard]]）。从脚本到分镜表见 [[two-column-script]]，镜头长短和节奏见 [[pacing-and-shot-length]]。

<!-- en -->
A shot list is a table with one row per shot. When making video with AI, each row is one clip to generate, find or film. It turns the script into pictures you can check: whether sizes vary enough, whether there's too much camera movement, whether the total length works, which rows will be hardest to generate and roughly what it will cost, all before you start.

## Columns
| Column | What goes in it |
|---|---|
| No. | s01, s02…; when a row splits in two, use s04a and s04b and leave the other numbers alone |
| Sec | How long the shot lasts in the finished video |
| Function | What the viewer knows or feels after this shot |
| Size / angle | See [[shot-sizes]], [[camera-angles]] |
| Move | One move only (see [[camera-movement]]) |
| Picture | Who is where doing what, from how it starts to how it ends |
| Sound | Dialogue, effects, music changes |
| Source | Generated, stock, filmed, motion graphics |
| Risk | Low, medium, high; fix the hard ones in advance |

The compact version has three columns: number, picture, and action from start to end.

## Rules
- **Every row has a function.** If you can't name it, delete the row.
- **One move per row.** If a row has two, split it.
- **Each row ends where the next begins.** Where people stand, what they hold, where the light comes from all carry over.
- **Adjacent rows differ by at least two sizes or 30 degrees of angle.** Don't put two locked shots of the same size side by side.
- **Deal with high-risk rows first.** Complex hand work, crowds, 360-degree orbits and dolly zooms get split or restaged on paper; still objects, aerials and details are the safest (see [[insert-and-detail-shots]]).
- **Make the times add up.** Most short-form shots run 1 to 3 seconds. Generated clips run 2 to 10 seconds and actions tend to happen a little earlier than written, so generate each clip 1 to 2 seconds longer than its shot and pick the best stretch in the edit.
- **Do the sums.** `ai_video` costs ¥0.05 per second (as of 2026), so ten 5-second clips cost about ¥2.5 a round; budget two or three rounds for high-risk rows (see [[budget-and-cost]]).

## Example: a 30-second vertical "The bakery at 4 a.m." (9:16)
| No. | Sec | Function | Size / angle | Move | Picture (start → end) | Sound |
|---|---|---|---|---|---|---|
| s01 | 2 | Hook | Close-up / top-down | Locked | Two hands slam dough onto the board → flour puffs up | Slap |
| s02 | 2 | Where and when | Extreme wide / high | Locked | A dark street with one lit shop, a figure in the window | Wind |
| s03 | 3 | Who he is | Medium close-up / eye level | Slow push | The baker kneads → looks up at the clock | Kneading |
| s04 | 1 | The time | Extreme close-up | Locked | The clock face at four (numbers added later) | Ticking |
| s05 | 4 | Process | Close-up / side | Truck | A row of dough on trays, a tray edge sliding past close to the lens | Music in |
| s06 | 3 | Transition | Medium | Whip out | Pushes the tray into the oven → whips right | Whoosh |
| s07 | 3 | Payoff | Macro | Whip in, settle | Rightward blur → settles on the fresh loaf, crust splitting, steaming | Crackle |
| s08 | 4 | Reaction | Medium close-up | Subtle handheld | The first customer opens the door → the baker smiles | Door bell |
| s09 | 4 | Product | Close-up / top-down | Locked | The loaf is torn open, steaming | Crust crunch |
| s10 | 4 | Ending | Wide | Slow pull | A small queue outside, day breaking; top third left for the shop name | Music resolves |

## Vertical and horizontal
Write the aspect ratio at the top of the list; every row is framed for it. A vertical list should also say where text goes, for example the top third kept clear for the title (see [[framing-and-negative-space]]).

## In 开拍
- Each row is one clip in `ai_videos`, with the row number as its `name` (like `"s03"`) and an `aspect_ratio` matching the cut's `aspect`; up to 12 clips per call.
- Each row is one segment in the cut: `dur` is the Sec column, `move` and `trans` follow the Move column, and the Function goes in the segment's `why`, so the timeline shows why every cut is there.
- Before generating, turn each row's picture into a storyboard frame and look through them before spending money (see [[storyboard]]). From script to shot list: [[two-column-script]]; shot length and rhythm: [[pacing-and-shot-length]].
