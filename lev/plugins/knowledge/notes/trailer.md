---
id: trailer
title: 预告片
title_en: Trailers
topic: format
tags: [预告片, 节奏, 字卡]
sources: [wuwangzhang1216/DirectorSKILL]
---
预告片卖的是一个故事，但**不把故事讲完**：交代前提，抬高赌注，用一串越来越快的镜头冲到片名，最后再补一个小彩蛋。它也适合给系列内容、活动、产品发布、长视频做「预告」。

## 三段式结构
| 段落 | 占比 | 内容 | 平均镜头长度 |
|---|---|---|---|
| 第一段：前提 | 0~35% | 平常的世界，一个打破平常的事件 | 3~6 秒 |
| 第二段：升级 | 35~80% | 冲突、赌注、对手、字卡 | 1.5~3 秒 |
| 第三段：冲刺 | 80~95% | 快速混剪，最强的画面 | 0.4~1 秒 |
| 片名和彩蛋 | 最后 5% | 片名，一个笑点或惊吓 | 3~5 秒 |

（镜头长度是经验值，见 [[pacing-and-shot-length]]。）

## 30 秒竖版怎么排
| 秒 | 内容 |
|---|---|
| 0~3 | 冷开场：一个抓人的画面或一句台词 |
| 3~10 | 前提：「她以为这只是一份普通的工作」 |
| 10~20 | 升级：2~3 张字卡穿插，镜头越来越短 |
| 20~21 | 一整拍的安静 |
| 21~26 | 冲刺混剪，卡在音乐的重拍上 |
| 26~28 | 片名 |
| 28~30 | 彩蛋：最后一句台词或一个反应 |

## 音乐和声音
- 音乐分三段：氛围铺底 → 逐渐加速的节奏 → 全力的高潮。
- 切点上配「重击」音效，切点前用上升音效推上去（见 [[sound-effects]]）。
- 第三段前停一整拍的完全安静，反差最大（见 [[silence-and-contrast]]）。
- 彩蛋放在片名之后，音乐停了再来。

## 画面
- 每段只用一个大的运镜；景别比正片紧一档。
- 手机上看，主体至少占画面高度的四分之一。
- 每个角色固定一个最有辨识度的造型。
- 绝不放结局和第三幕的关键画面。

## 字卡
2~4 张，每张 1~1.5 秒，一句短语拆成几张（「这个夏天」/「一个秘密」/「将改变一切」），黑底白字，放在段落之间。

## 常见错误
- 把剧情讲完了。
- 音乐从头到尾一个强度，没有安静。
- 字卡太多、太长。
- 片名之后拖太久，彩蛋不好笑也不惊悚。

## 在开拍里
- 用户已有正片或长素材：先看 `.lev/index/<文件>.json` 的镜头切换和画面描述、`transcribe` 找台词，挑出最强的画面和三四句台词。
- 没有素材：按 [[ai-short-film]] 的流程生成；预告片的镜头可以很短，`ai_video` 用 2~4 秒就够，省钱。
- 字卡：用 ffmpeg 生成一张黑色图片放进 `media/`，做成片段加 `text`、`text_style: "title"`；或者用 Remotion 的 `title` 模板。片名用 `title` 或 `text-3d`。
- 段落之间用 `trans: "black"`；冲刺段每段 `dur` 0.4~1 秒；音效放 `sounds`，音乐 `volume` 1 左右，片里有台词时设 `duck: true`。
- 音乐的结构怎么剪见 [[music-structure-editing]]，混剪见 [[montage]]，三段式见 [[three-act-short]]。

<!-- en -->
A trailer sells a story **without telling all of it**: set up the premise, raise the stakes, race through ever-faster shots to the title, then add one small button. It also works to announce a series, an event, a product launch or a long video.

## Three-part structure
| Part | Share | What | Average shot length |
|---|---|---|---|
| Act one: premise | 0–35% | The normal world, an event that breaks it | 3–6 s |
| Act two: escalation | 35–80% | Conflict, stakes, the antagonist, text cards | 1.5–3 s |
| Act three: barrage | 80–95% | A fast montage of the strongest images | 0.4–1 s |
| Title and button | last 5% | The title, then a joke or a scare | 3–5 s |

(Shot lengths are rules of thumb; see [[pacing-and-shot-length]].)

## A 30-second vertical layout
| Seconds | What |
|---|---|
| 0–3 | Cold open: a gripping image or line |
| 3–10 | Premise: "She thought it was just an ordinary job" |
| 10–20 | Escalation: 2–3 text cards woven in, shots getting shorter |
| 20–21 | A full beat of silence |
| 21–26 | The barrage, cut on the music's hits |
| 26–28 | Title |
| 28–30 | Button: a last line or a reaction |

## Music and sound
- Music in three stages: an atmospheric bed → a building pulse → the full climax.
- Hits on the cuts, risers leading into them (see [[sound-effects]]).
- A full beat of total silence before act three gives the biggest contrast (see [[silence-and-contrast]]).
- The button comes after the title, once the music has stopped.

## Picture
- One big camera move per act; frame one size tighter than the film would.
- On a phone, the subject should fill at least a quarter of the frame's height.
- Give each character one most recognisable look and keep it.
- Never show the ending or the key images of the third act.

## Text cards
Two to four cards, 1–1.5 s each, one phrase split across them ("This summer" / "one secret" / "changes everything"), white on black, between the acts.

## Common mistakes
- Telling the whole plot.
- Music at one intensity throughout, no silence.
- Too many cards, or cards that are too long.
- Dragging on after the title; a button that is neither funny nor scary.

## In 开拍
- When the user has the film or long footage: read the shot changes and frame descriptions in `.lev/index/<file>.json` and `transcribe` it for lines; pick the strongest images and three or four lines.
- Without footage: generate it the way [[ai-short-film]] does; trailer shots are short, so 2–4 s `ai_video` clips are enough and cheaper.
- Text cards: make a black image with ffmpeg into `media/` and use it as a segment with `text` and `text_style: "title"`, or use Remotion's `title` template. The title itself can be `title` or `text-3d`.
- Use `trans: "black"` between acts; barrage segments `dur` 0.4–1 s; effects in `sounds`; music at about `volume` 1 with `duck: true` when the trailer has lines.
- How to edit to the music's structure is in [[music-structure-editing]], montage in [[montage]], the three-part shape in [[three-act-short]].
