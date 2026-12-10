---
id: establishing-shot
title: 建立镜头
title_en: Establishing shots
topic: camera
tags: [建立镜头, 景别, 开场]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, eternityspring/shuohao-skills, liyue-aigc/seedance-2-5-video-director]
---
建立镜头（定场镜头）是一个宽镜头，在故事开始前告诉观众：这是哪里、什么时候、人在这个地方的什么位置。有了它，后面的近景和特写才有着落；没有它，观众看着一串脸，不知道人在哪。

## 什么时候用
- 一场新戏、一个新地点、时间跳了（第二天早上、三年后）。
- 一连串近景之后，观众搞不清谁在哪时，再给一个宽镜头重新交代（也是越轴后的补救，见 [[axis-180-rule]]）。
- 地方本身就是内容：旅行、探店、房子、风景。

不用的时候：观众已经知道在哪（同一个房间接着拍），或者地点无关紧要。这时候它只是一张明信片，拖慢节奏。

## 短视频里放在哪
长视频可以从一个慢慢的远景开场；短视频的头一两秒要给钩子（见 [[hook-first-3-seconds]]），一个和钩子无关的风景，观众直接划走。三种做法：
1. **钩子之后**：先给最抓人的那个画面或那句话，紧接着 1 到 2 秒的建立镜头交代地点。
2. **建立镜头就是钩子**：地方本身够惊人（悬崖上的房子、凌晨的鱼市），一开始就给。
3. **从细节进场**：先给一个动的主体或一个细节，再给大远景，再回到关键细节。短剧里很常用。
经验值：电影里建立镜头常有 3 到 6 秒，短视频里 1 到 2 秒就够，旅行视频的航拍 1.5 到 3 秒。

## 怎样拍好
- **要具体**：一个泛泛的城市天际线谁都能拍。放一个能说明时间、季节、气氛的细节：雨后的湿街、门口挂的灯笼、早餐铺的蒸汽。
- **人可以小，但要清楚**：人在大环境里很小，但要一眼能找到，下一个镜头才能接着靠近他。
- **画面里要有东西在动**：行人、云、雨丝、蒸汽，完全静止像一张图。
- **想清楚接下来去哪**：从远景切到他，景别至少跳两级（见 [[shot-sizes]]）。

## 写进提示词
- 中文：「大远景，傍晚的蓝调时刻。雨后的老街从画面下方一直延伸到远处，两旁的店铺亮着暖光；她撑着一把红伞，是画面中央偏下一个很小但清楚的人影。镜头固定，只有行人和雨丝在动，画面中不要任何文字。」
- 英文：「Extreme wide shot at blue hour. A rain-soaked old street runs from the bottom of the frame into the distance, shopfronts glowing warm on both sides; she is a small but clear figure with a red umbrella, centred and low. Locked-off camera; only passers-by and the rain move. No text anywhere.」
远处的人脸生成时容易糊、会多出人来，所以人只要轮廓清楚，脸留给下一个镜头。

## 竖屏和横屏
大远景在竖屏里横向很窄，人只剩几个像素。办法：找竖向的主体（高楼、瀑布、山道），在画面下三分之一放一层前景，从下往上摇来揭示（见 [[pan-and-tilt]]），或者用高机位俯拍让地面铺满画面。横屏是建立镜头的主场，左右铺开的风景最舒展。

## 常见错误
- 每条视频都用同一种航拍开头，和内容无关。
- 建立镜头太长，钩子被压到第五秒以后。
- 远景里没有人，下一个镜头的人不知道从哪来的。

## 在开拍里
- 建立镜头放在钩子之后，`dur` 1 到 2 秒；用图片时加 `move: "in"` 或 `"out"`，让它慢慢动。
- 地点和时间可以写成小标签：段上的 `text` 配 `text_style: "label"`（左上角的小字），比如「东京 · 凌晨两点」；更完整的地名条见 [[lower-thirds]]。
- 航拍的建立镜头见 [[crane-and-drone]]，旅行视频怎么开场见 [[travel-video]]。

<!-- en -->
An establishing shot is a wide shot that tells the viewer, before the story starts, where we are, when, and where the person is in this place. With it, the medium shots and close-ups that follow have somewhere to belong; without it, viewers watch a string of faces with no idea where they are.

## When to use one
- A new scene, a new place, a jump in time (the next morning, three years later).
- After a run of close shots, when viewers have lost track of who is where: a new wide resets things (and repairs a crossed line; see [[axis-180-rule]]).
- When the place is the content: travel, shop visits, homes, landscapes.

Skip it when viewers already know where they are (more of the same room) or the place doesn't matter. Then it's a postcard that slows everything down.

## Where it goes in short-form
Long-form can open on a slow wide; in short-form the first second or two belongs to the hook (see [[hook-first-3-seconds]]), and scenery unrelated to it gets swiped away. Three options:
1. **After the hook.** Lead with the strongest image or line, then 1 to 2 seconds of establishing shot to set the place.
2. **The establishing shot is the hook.** When the place itself is striking (a house on a cliff, a fish market at 4 a.m.), open on it.
3. **Enter through a detail.** A moving subject or a detail first, then the extreme wide, then back to the key detail. Common in short dramas.
Rules of thumb: films often hold an establishing shot for 3 to 6 seconds; in short-form 1 to 2 seconds is enough, 1.5 to 3 for a travel aerial.

## Making it work
- **Be specific.** Anyone can shoot a generic skyline. Include a detail that gives the time, season or mood: a wet street after rain, lanterns over a doorway, steam from a breakfast stall.
- **The person can be small, but must be clear.** Tiny in the big space, yet instantly findable, so the next shot can move in on them.
- **Something should move.** Passers-by, clouds, rain, steam; a completely still frame looks like a photo.
- **Know where you go next.** Cutting from the wide to the person, jump at least two sizes (see [[shot-sizes]]).

## In the prompt
- English: "Extreme wide shot at blue hour. A rain-soaked old street runs from the bottom of the frame into the distance, shopfronts glowing warm on both sides; she is a small but clear figure with a red umbrella, centred and low. Locked-off camera; only passers-by and the rain move. No text anywhere."
- Chinese: 「大远景，傍晚的蓝调时刻。雨后的老街从画面下方一直延伸到远处，两旁的店铺亮着暖光；她撑着一把红伞，是画面中央偏下一个很小但清楚的人影。镜头固定，只有行人和雨丝在动，画面中不要任何文字。」
Distant faces blur and extra people appear in generation, so keep the person to a clear silhouette and save the face for the next shot.

## Vertical and horizontal
An extreme wide in 9:16 is narrow, and the person shrinks to a few pixels. Fixes: find a vertical subject (towers, waterfalls, mountain paths), put a foreground layer in the bottom third, reveal with a tilt up (see [[pan-and-tilt]]), or use a high angle so the ground fills the frame. 16:9 is the establishing shot's home ground, with landscapes spreading side to side.

## Common mistakes
- The same kind of aerial opening every video, unrelated to the content.
- An establishing shot so long the hook slips past the five-second mark.
- No person in the wide, so the person in the next shot comes from nowhere.

## In 开拍
- Put the establishing shot after the hook with `dur` of 1 to 2 seconds; on a still, add `move: "in"` or `"out"` so it drifts.
- Place and time can go in a small tag: the segment's `text` with `text_style: "label"` (small, top left), such as "Tokyo · 2 a.m."; for a fuller location strap see [[lower-thirds]].
- Aerial establishing shots: [[crane-and-drone]]; opening travel videos: [[travel-video]].
