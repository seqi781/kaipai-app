---
id: rough-to-fine-cut
title: 粗剪到精剪
title_en: From rough cut to fine cut
topic: edit
tags: [剪辑流程, 粗剪, 精剪]
sources: []
---
粗剪到精剪：剪辑分几遍做，每一遍只管一件事，从大到小：先让故事讲通，再抠节奏，再做声音、字幕、调色和收尾。结构没定就抠细节，后面一改全白做。

## 每一遍做什么
| 遍 | 目标 | 只看这些 | 先不管 |
|---|---|---|---|
| 0 选素材 | 挑出能用的 | 最好的条、最好的瞬间 | 顺序 |
| 1 粗剪 | 故事讲得通 | 开头钩子、顺序、缺什么镜头 | 长度、音乐、字幕、颜色 |
| 2 精剪 | 节奏 | 每段长短、剪点、废话和停顿 | 声音细节 |
| 3 声音 | 听着舒服 | 人声清楚、配乐、音效、闪避 | 字幕 |
| 4 文字 | 看得懂 | 字幕、标题、安全区 | 颜色 |
| 5 颜色 | 统一 | 调色、前后一致 | — |
| 6 收尾 | 能发出去 | 结尾、循环、响度、封面 | — |

## 规则
1. **粗剪可以长**：目标长度的 1.5~2 倍很正常，内容齐、顺序对就行，难看没关系。
2. **一口气看完**：像观众一样从头看到尾，不暂停；想划走的地方，就是要剪的地方。
3. **最强的放前面**：前 3 秒是不是全片最抓人的？不是，就把最好的那一刻往前挪（见 [[hook-first-3-seconds]]）。
4. **舍得删**：再好看的镜头，不服务故事就删。
5. **精剪**：每段掐头去尾（从动作开始，在动作松下来之前离开），收紧停顿（见 [[cutting-dead-air]]），检查长短有没有变化（见 [[pacing-and-shot-length]]）。
6. **画面定了再做音乐和字幕**：画面一改，卡点和字幕都得重做。
7. **每一遍存一个版本**，方便比较和退回（见 [[versions-and-ab]]）。

## 例子：60 秒口播
粗剪 95 秒（所有要点按顺序排好）→ 精剪 62 秒（删掉一个重复的例子，去停顿和重说，开头换成结论）→ 声音、字幕 → 59 秒（结尾的行动号召缩短）。

## 常见错误
- 一上来就调色、做花字、配音效。
- 粗剪就按 15 秒剪，重要的内容从一开始就没进来。
- 边剪边改结构，同一段剪了五遍。
- 只在编辑器里一段段看，从没完整看过一遍。

## 在开拍里
- 粗剪：口播先 `transcribe` + `talk_cut`，其他素材直接排成段，用 `cut_propose` 出小样。把小样给用户看，结构上的意见这时候改最便宜。
- 精剪：`cut_edit` 改 `in` / `dur`、删段、挪段；每次都存成新版本（v1、v2……），`note` 写清这一版改了什么，网页上可以对比。
- 每段写上 `why`（这段为什么在这儿），删的时候一眼看出哪段可有可无。
- 然后依次加 `music` / `sounds`，`captions: "auto"` 和字幕样式，`look`；最后 `cut_export` 出 1080p 成片，按 [[review-checklist]] 过一遍。
- 片子按什么单位组织，见 [[sequence-structure]]。

<!-- en -->
Going from rough cut to fine cut means editing in passes, each about one thing, from large to small: first make the story work, then the rhythm, then sound, text, colour and finishing. Polishing details before the structure is settled means redoing them when it changes.

## What each pass does
| Pass | Goal | Look only at | Ignore for now |
|---|---|---|---|
| 0 Selects | Find what's usable | The best takes, the best moments | Order |
| 1 Rough cut | The story works | The hook, the order, missing shots | Length, music, captions, colour |
| 2 Fine cut | Rhythm | Each shot's length, the cut points, filler and pauses | Sound details |
| 3 Sound | Pleasant to hear | Clear voice, music, effects, ducking | Captions |
| 4 Text | Easy to follow | Captions, titles, safe zones | Colour |
| 5 Colour | Consistent | Grade, shots matching | — |
| 6 Finish | Ready to post | Ending, loop, loudness, cover | — |

## Rules
1. **A rough cut can run long**: 1.5–2× the target length is normal; it needs all the content in the right order, not good looks.
2. **Watch it in one go**: start to finish like a viewer, without pausing; wherever you'd swipe away is where to cut.
3. **Strongest first**: are the first 3 seconds the most gripping in the video? If not, move the best moment forward (see [[hook-first-3-seconds]]).
4. **Be ruthless**: a beautiful shot that doesn't serve the story goes.
5. **Fine cut**: trim every head and tail (start on movement, leave before it winds down), tighten pauses (see [[cutting-dead-air]]), and check the lengths vary (see [[pacing-and-shot-length]]).
6. **Lock the picture before music and captions**: change the picture and both have to be redone.
7. **Save a version per pass**, so you can compare and go back (see [[versions-and-ab]]).

## Example: a 60-second talking head
Rough cut 95 s (every point in order) → fine cut 62 s (one repeated example removed, pauses and retakes taken out, the conclusion moved to the opening) → sound and captions → 59 s (the closing call to action shortened).

## Common mistakes
- Grading, styling text and adding sound effects first.
- Rough-cutting straight to 15 seconds, so important material never made it in.
- Restructuring while trimming, cutting the same section five times.
- Only ever looking at one segment at a time, never at the whole.

## In 开拍
- Rough cut: for a talking head run `transcribe` + `talk_cut`; lay other footage out as segments; render a preview with `cut_propose`. Show the preview to the user: structural feedback is cheapest now.
- Fine cut: `cut_edit` to change `in` / `dur`, delete and move segments; every edit saves a new version (v1, v2…), its `note` says what changed, and versions can be compared on the web page.
- Give each segment a `why` (why it is there); when cutting down you see at a glance which ones are expendable.
- Then add `music` / `sounds`, `captions: "auto"` with caption styling, and `look`; finally `cut_export` renders the 1080p video; go through [[review-checklist]].
- How to organise the video into units: see [[sequence-structure]].
