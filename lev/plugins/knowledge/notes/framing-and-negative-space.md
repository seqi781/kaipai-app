---
id: framing-and-negative-space
title: 框架与留白
title_en: Framing and negative space
topic: camera
tags: [构图, 留白, 字幕位置]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, Emily2040/seedance-2.0]
---
框中框是用画面里的门、窗、镜子、拱门、车窗把主体再框一次；留白是故意空着的区域。两者都在告诉观众：看这里，以及这个人处在什么处境。短视频里留白还有一个很实际的用途：给标题和字幕留位置。

## 框中框
- **用途**：集中视线（外框把眼睛压向主体）；表达束缚和隔离（人被门框、窗格关住）；偷看和监视（从门缝、车窗、窗帘缝看进去）；把两个世界分开（屋里暖、窗外冷）。
- **规则**：里面那个框要真的框住主体，不能只是装饰；框的边最好清楚、平直，主体在框里有一点呼吸的空间。
- **常用的框**：门洞、窗、走廊尽头、镜子、后视镜、拱桥、树枝、手指比出的框、手机屏幕。

## 留白
留白要有意思：孤独、规模、等待、威胁、安静。空的部分要有质感（天空的渐变、墙的纹理、雾），一块死平的灰色只会看起来像没拍满。人物朝空白那边看，画面在等什么出现；人物背对着大片空白，空间压着他。

## 给文字留位置
- 规划镜头时就决定标题和字幕放哪，在那里留一块干净、细节少、亮度均匀的地方（天空、墙、桌面），字才读得清（见 [[typography-hierarchy]]）。
- 竖屏：字放在画面中间约 60% 的高度里，顶部约 10%、底部约 20% 常被平台界面挡住（2026 年的情况，见 [[safe-zones]]）。所以竖屏的留白多在主体上方或下方，不在左右。
- 横屏：主体放在一侧的三分线上，另一侧留给标题或数据。
- 别把字压在脸上、手上或主要动作上。

## 生成时
生成的画面里不要带字，模型会写错（见 [[no-text-in-generations]]）。要的是一块空地方，字在剪辑里加：
- 中文：「人物站在画面下方三分之一，上方三分之一是干净的阴天天空，没有飞鸟和电线，画面中不要任何文字。」
- 英文：「The figure stands in the bottom third; the top third is clean overcast sky with no birds or wires. No text anywhere in the frame.」
框中框也写成具体的东西和位置：
- 中文：「从半开的门缝看进去，门框占满画面左右两侧，她在门缝中间的厨房里切菜。」
- 英文：「Seen through a half-open door: the door frame fills both sides of the frame, and in the gap she chops vegetables in the kitchen.」
只写「留白」两个字，模型往往还是会塞满东西；要写清那块地方里「没有」什么。

## 常见错误
- 留白在错的一边：人脸贴着他看的那一侧画框。
- 留了位置，字却放在了别处。
- 框太复杂，主体在里面太小，竖屏里尤其明显。
- 空的部分是一块没有质感的灰，像没拍好。

## 在开拍里
- 标题：段上的 `text` 配 `text_style: "title"`（居中大字），或者用叠加层的 `pos`、`x`/`y` 把字放进留白；开头的大字怎么写见 [[on-screen-text-hooks]]。
- 字幕：`caption_pos` 用 `"lower"` 抬高一些、躲开底部按钮，或者 `"middle"` 放在中间。
- 构图的基本规则见 [[composition-basics]]，前景和纵深见 [[depth-and-leading-lines]]。

<!-- en -->
A frame within a frame uses doors, windows, mirrors, arches or car windows inside the picture to frame the subject a second time; negative space is an area left empty on purpose. Both tell the viewer where to look and what situation this person is in. In short-form, negative space has a very practical job as well: it is where titles and captions go.

## Frames within frames
- **What they do.** Concentrate attention (the outer frame pushes the eye onto the subject); express confinement and isolation (a person boxed in by a doorway or window bars); voyeurism and surveillance (looking in through a door gap, a car window, a parted curtain); split two worlds (warm inside, cold beyond the window).
- **The rule.** The inner frame must actually bound the subject, not decorate; its edges should be clean and straight, and the subject needs a little breathing room inside it.
- **Common frames.** Doorways, windows, the end of a corridor, mirrors, rear-view mirrors, arched bridges, branches, a frame made with fingers, a phone screen.

## Negative space
Empty space should mean something: loneliness, scale, waiting, threat, calm. The empty part needs texture (a sky gradient, a wall's grain, fog); a flat dead grey just looks underfilled. A character looking into the empty side makes the frame wait for something to arrive; a character with their back to a large void is pressed by it.

## Room for text
- Decide where titles and captions go while planning the shot, and keep that area clean, low in detail and even in brightness (sky, wall, table top) so the words read (see [[typography-hierarchy]]).
- Vertical: keep text within the middle 60% or so of the height; roughly the top 10% and bottom 20% are often covered by the app's interface (as of 2026; see [[safe-zones]]). So in 9:16 the empty space usually sits above or below the subject, not beside it.
- Horizontal: put the subject on one third line and leave the other side for a title or numbers.
- Never lay text over faces, hands or the main action.

## When generating
Keep text out of generated frames; models garble it (see [[no-text-in-generations]]). Ask for an empty area and add the words in the cut:
- English: "The figure stands in the bottom third; the top third is clean overcast sky with no birds or wires. No text anywhere in the frame."
- Chinese: 「人物站在画面下方三分之一，上方三分之一是干净的阴天天空，没有飞鸟和电线，画面中不要任何文字。」
Describe frames within frames as concrete things in concrete places:
- English: "Seen through a half-open door: the door frame fills both sides of the frame, and in the gap she chops vegetables in the kitchen."
- Chinese: 「从半开的门缝看进去，门框占满画面左右两侧，她在门缝中间的厨房里切菜。」
Writing just "negative space" usually still gets a full frame; say what the empty area does not contain.

## Common mistakes
- Space on the wrong side: the face pressed against the edge it looks toward.
- Leaving space for text and then putting the text somewhere else.
- A frame so busy that the subject inside it is tiny, especially in vertical.
- Empty space that is a textureless grey and looks like a mistake.

## In 开拍
- Titles: the segment's `text` with `text_style: "title"` (large, centred), or an overlay placed with `pos` or `x`/`y` inside the empty area; writing opening text: [[on-screen-text-hooks]].
- Captions: `caption_pos: "lower"` lifts them clear of the bottom buttons, `"middle"` puts them mid-frame.
- Composition rules: [[composition-basics]]; foreground and depth: [[depth-and-leading-lines]].
