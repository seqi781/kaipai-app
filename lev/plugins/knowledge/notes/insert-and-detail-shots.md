---
id: insert-and-detail-shots
title: 插入镜头与细节
title_en: Inserts and detail shots
topic: camera
tags: [插入镜头, 细节, 节奏]
sources: [wuwangzhang1216/DirectorSKILL, LearnPrompt/awesome-seedance, Emily2040/seedance-2.0, eternityspring/shuohao-skills]
---
插入镜头是一个东西、一只手、一块质感的特写：手机屏幕亮起、钥匙转动、手指按下按钮、面料的纹路。它交代信息，制造重音，还能盖住剪辑的接缝。生成视频时，它也是最容易成功的一类镜头。

## 插入镜头和空镜不一样
插入镜头属于这场戏，拍的东西对故事有用：线索、价格、时间、那条消息。空镜和素材画面（B-roll）是给旁白配的画面，用来说明和过渡（见 [[b-roll]]）。一个和故事无关的特写，观众会当成凑时长的空镜。

## 用来做什么
- **信息**：信上的一句话、钟上的时间、价签、收到的消息。
- **过程**：教程、做饭、手工里一步步的手部动作，常用顶拍。
- **产品**：质感、走线、瓶盖「咔」一声、液体倒出来。
- **重音**：两个宽镜头之间插一个 0.5 到 1 秒的细节，节奏立刻紧了；一串细节就是蒙太奇（见 [[montage]]）。
- **盖接缝**：两条衔接不上的镜头之间，插一个细节，观众就不会注意到跳动；口播的跳剪也能这样盖。

## 多长（经验值）
- 盖接缝：0.8 到 1.5 秒。
- 做重音：0.5 到 1 秒。
- 质感微距本身就是主角时：3 到 4 秒。
- 有字要读的：留够读完的时间。

## 生成时
- 可靠程度从高到低：静止的东西（杯子、钥匙、桌上的手）、缓慢的环境动作（蒸汽、雨、烛火）、不带脸的动作细节。
- 手的动作：手一开始就放在位置上，接触的动作短（不超过 1.5 秒左右），在接触那一刻切。复杂的手指动作容易长出多余的手指。
- 一个镜头只要一种物理效果：要么倒水，要么冒热气。
- 产品：镜头和产品都不动，让光动。食物保持完整，动的是热气；液体在倒的那一刻切；面料靠移动的光显出质感；机械用两个状态之间的一刀切（开、合）来表现。
- 插入镜头的道具要和这场戏一致：同一个杯子、同样的光，不然一眼就穿帮（见 [[continuity]]）。
- 中文：「大特写，100mm 微距，镜头固定。一只手把银色钥匙插进旧木门的锁孔，转动半圈后停住；木纹和锁孔边的划痕清楚，背景完全虚化。」
- 英文：「Extreme close-up, 100mm macro, locked-off. A hand slides a silver key into the lock of an old wooden door, turns it half a turn and stops; the wood grain and the scratches around the keyhole are sharp, the background fully soft.」
- 中文：「微距特写，镜头固定。一束柔光从左向右慢慢扫过手表表盘，反光沿着金属表圈移动；表针不动，手表本身不动。」
- 英文：「Macro close-up, locked-off. A soft light sweeps slowly left to right across the watch face, the highlight travelling along the metal bezel; the hands don't move and the watch itself stays still.」

## 竖屏和横屏
竖屏特别适合细节：一个东西就能占满画面；顶拍时手从画面下方伸进来很自然。重要的细节放在画面中间，别被底部的字幕和按钮挡住。横屏的细节旁边常常留出空间放说明文字。

## 常见错误
- 拍了一堆和故事无关的特写凑时长。
- 插入镜头太长，节奏塌了。
- 东西上的字让模型生成，结果是乱码：字在剪辑里加（见 [[no-text-in-generations]]）。
- 特写里的杯子和全景里的不是同一个。

## 在开拍里
- 段的 `dur` 设 0.8 到 1.5 秒；图片细节加 `move: "in"`，慢慢推近。
- 同一场的细节，用 `ai_image` 时把这场的关键帧放进 `reference_images`，东西和光才对得上；一场三到五个细节，用 `ai_videos` 一次生成。
- 一条 8 到 10 秒的细节素材可以拆成几段用：同一个 `src`，不同的 `in`。
- 产品转台和「转光不转产品」见 [[orbit-shot]]，产品镜头的写法见 [[product-shots-ai]]，分镜表里怎么排见 [[shot-list]]。

<!-- en -->
An insert is a close shot of an object, a hand or a texture: a phone screen lighting up, a key turning, a finger pressing a button, the weave of a fabric. It delivers information, creates accents and covers edit seams. In generated video it is also the kind of shot most likely to succeed.

## An insert is not B-roll
An insert belongs to the scene, and what it shows matters to the story: a clue, a price, a time, that message. B-roll is footage laid under a voice-over to illustrate and bridge (see [[b-roll]]). A close-up with nothing to do with the story reads as filler.

## What inserts are for
- **Information.** A line in a letter, the time on a clock, a price tag, the message that just arrived.
- **Process.** Step-by-step hand work in tutorials, cooking and crafts, often shot top-down.
- **Product.** Texture, stitching, the click of a cap, a liquid pouring.
- **Accent.** Drop a 0.5 to 1 second detail between two wide shots and the rhythm tightens at once; a string of details is a montage (see [[montage]]).
- **Covering seams.** Put a detail between two shots that don't match and viewers won't notice the jump; jump cuts in a talking head can be covered the same way.

## How long (rules of thumb)
- Covering a seam: 0.8 to 1.5 seconds.
- An accent: 0.5 to 1 second.
- A texture macro that is itself the hero: 3 to 4 seconds.
- Anything with text to read: long enough to finish reading it.

## When generating
- From most to least reliable: still objects (a cup, keys, a hand resting on a table), slow ambient motion (steam, rain, a candle flame), moving details without a face.
- Hand actions: start with the hand already in place, keep the contact short (about 1.5 seconds at most), and cut on the moment of contact. Complex finger work tends to grow extra fingers.
- One physical effect per shot: pouring, or steam, not both.
- Products: keep the camera and the product still and move the light. Keep food whole and let the steam move; cut liquids on the pour; show fabric with travelling light; show mechanisms as two states either side of a cut (open, closed).
- Props in an insert must match the scene: the same cup, the same light, or it gives itself away at once (see [[continuity]]).
- English: "Extreme close-up, 100mm macro, locked-off. A hand slides a silver key into the lock of an old wooden door, turns it half a turn and stops; the wood grain and the scratches around the keyhole are sharp, the background fully soft."
- Chinese: 「大特写，100mm 微距，镜头固定。一只手把银色钥匙插进旧木门的锁孔，转动半圈后停住；木纹和锁孔边的划痕清楚，背景完全虚化。」
- English: "Macro close-up, locked-off. A soft light sweeps slowly left to right across the watch face, the highlight travelling along the metal bezel; the hands don't move and the watch itself stays still."
- Chinese: 「微距特写，镜头固定。一束柔光从左向右慢慢扫过手表表盘，反光沿着金属表圈移动；表针不动，手表本身不动。」

## Vertical and horizontal
Vertical is made for details: one object fills the frame, and in a top-down shot hands enter naturally from the bottom edge. Keep the important detail mid-frame, clear of the captions and buttons at the bottom. In 16:9, details often leave room beside them for explanatory text.

## Common mistakes
- A pile of close-ups unrelated to the story, padding the runtime.
- Inserts held so long the rhythm collapses.
- Letting the model generate text on the object and getting gibberish: add text in the cut (see [[no-text-in-generations]]).
- The cup in the close-up isn't the cup in the wide.

## In 开拍
- Set the segment's `dur` to 0.8 to 1.5 seconds; on a still detail add `move: "in"` for a slow push.
- For details from one scene, pass that scene's keyframe in `ai_image`'s `reference_images` so objects and light match; generate a scene's three to five details in one `ai_videos` call.
- One 8 to 10 second detail clip can be split into several segments: the same `src` with different `in` points.
- A product turntable and "move the light, not the product": [[orbit-shot]]; writing product shots: [[product-shots-ai]]; placing inserts in the shot list: [[shot-list]].
