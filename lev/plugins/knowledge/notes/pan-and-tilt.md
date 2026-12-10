---
id: pan-and-tilt
title: 摇镜
title_en: Pans and tilts
topic: camera
tags: [运镜, 摇镜, 揭示]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, Leonxlnx/cinetic, OpenMontageInc/OpenMontage]
---
摇镜是机位不动、镜头原地转向：左右转是横摇，上下转是纵摇（上摇、下摇）。观众的感觉像自己转头去看。因为机位没动，近处和远处一起移动，没有视差；有视差的是横移（见 [[tracking-and-dolly]]）。

## 用来做什么
- **揭示**：从人物摇到他看见的东西；从脚摇到脸，是人物登场；从地面摇到塔顶，是规模。
- **跟随**：跟着驶过的车、跑过的人转。
- **扫视**：在一个地方慢慢看一圈，交代环境（见 [[establishing-shot]]）。
- **联系**：从 A 摇到 B，说明两者有关：一封信，摇到窗外站着的人。

## 速度和起止
- 经验值：24 帧的画面，不到 5 秒左右就扫过一整个画宽，会出现一顿一顿的抖动；栏杆、楼的竖线这种硬边抖得更早。跟着运动的主体摇可以快一些，眼睛盯着主体，背景的抖不明显。
- 起点和终点都要是能单独成立的画面。开头稳一下再动，最后缓缓停住，不要硬停。
- 只摇一次，有去处：来回摇，像拿着水管乱浇。
- 生成的片段是 24 帧，开拍按 30 帧出片，匀速的摇镜可能透出一点不匀，宁可摇慢一点。

## 写进提示词
只写「摇镜头」，模型不知道往哪摇，也可能做成横移或升高。写清方向、轴、起点和终点：
- 中文：「镜头原地向右横摇（机位不移动），从窗边的她缓缓摇到门口，停在推门进来的男人身上。」
- 英文：「The camera stays in place and pans right, slowly, from her at the window to the doorway, settling on the man pushing the door open.」
- 中文：「镜头原地从她的白色球鞋缓慢向上摇到她的脸，机位高度不变。」
- 英文：「The camera stays in place and tilts up slowly from her white sneakers to her face; the camera height does not change.」
「上摇不是机位上升」：只写「向上」，模型常把机位一起升起来，变成升降镜头（见 [[crane-and-drone]]）。摇镜露出来的新东西，模型只能照提示词去编，终点那个画面写具体。

## 竖屏和横屏
竖屏最好用的是纵摇：高楼、瀑布、人从头到脚，都是竖向的揭示，在开头特别有效。竖屏横向窄，同样的横摇速度边缘扫得更快，横摇要更慢。横屏适合横摇风景、扫视房间、跟随横穿画面的车。

## 常见错误
- 摇了一圈，什么也没揭示。
- 摇得太快，画面一顿一顿；要快，就干脆做甩镜（见 [[whip-pan]]）。
- 一条里又摇又推，模型乱漂（见 [[camera-movement]]）。
- 起点或终点是半个画面：没有构图的地方停不住。

## 在开拍里
- 剪辑单的 `move: "left"`、`"right"`、`"up"`、`"down"` 在放大 1.15 倍的画面里匀速平移，是一次小幅的摇：`"left"` 是镜头往左看过去（画面内容往右移），`"up"` 是往上看。用在图片上就是常说的「肯·伯恩斯」效果。
- 想摇得更远：把一条横向很宽的视频（16:9 或 21:9）放进 9:16 的剪辑单，`fit: "cover"`，`focus` 写成随时间变化，比如 `[{"t": 0, "x": 0}, {"t": 6, "x": 1}]`，裁切窗口就会从最左扫到最右。竖向的同理：9:16 素材放进 16:9，用 `y` 做纵摇。代价是放大得多、画面偏软，适合做背景和压字的空镜，不适合人脸。
- 这一招只对视频有效：图片只认 `focus` 的第一个点，图片要动只能用 `move`。

<!-- en -->
A pan or tilt keeps the camera in place and rotates it: left and right is a pan, up and down is a tilt. It feels like the viewer turning their head. Because the camera doesn't travel, near and far things move together and there is no parallax; parallax comes from trucking (see [[tracking-and-dolly]]).

## What they're for
- **Reveal.** Pan from a person to what they see; tilt from feet to face for an entrance, from the ground to the top of a tower for scale.
- **Follow.** Turn with a passing car or a runner.
- **Scan.** Look slowly around a place to set it up (see [[establishing-shot]]).
- **Connect.** Pan from A to B to say they're related: a letter, then the person standing outside the window.

## Speed, start and end
- A rule of thumb: in 24 fps footage, crossing a full frame width in less than about 5 seconds starts to strobe; hard edges such as railings and the vertical lines of buildings strobe sooner. Panning with a moving subject can go faster, because the eye tracks the subject and the background judder matters less.
- The first and last frames should each work as a picture. Hold a moment before moving and ease into the stop at the end; don't stop dead.
- Pan once, toward something. Panning back and forth looks like hosing down a garden.
- Generated clips are 24 fps and 开拍 exports at 30 fps, so an even pan may show slight unevenness; err on the slow side.

## In the prompt
"Pan" on its own leaves the direction to the model, which may also turn it into a sideways move or a rise. Name the direction, the axis, the start and the end:
- English: "The camera stays in place and pans right, slowly, from her at the window to the doorway, settling on the man pushing the door open."
- Chinese: 「镜头原地向右横摇（机位不移动），从窗边的她缓缓摇到门口，停在推门进来的男人身上。」
- English: "The camera stays in place and tilts up slowly from her white sneakers to her face; the camera height does not change."
- Chinese: 「镜头原地从她的白色球鞋缓慢向上摇到她的脸，机位高度不变。」
A tilt up is not the camera rising: with only "up", models often lift the camera too and make a crane shot (see [[crane-and-drone]]). Whatever the pan reveals, the model invents from the prompt, so describe the end frame concretely.

## Vertical and horizontal
In 9:16 the most useful move is the tilt: towers, waterfalls, a person from head to toe are vertical reveals and work especially well as openers. A vertical frame is narrow, so at the same pan speed its edges sweep faster: pan more slowly. 16:9 suits panning across landscapes, scanning rooms and following cars across the frame.

## Common mistakes
- A full sweep that reveals nothing.
- Panning so fast the picture stutters; if you want speed, make it a whip pan (see [[whip-pan]]).
- A pan and a push in one clip, so the model drifts (see [[camera-movement]]).
- Starting or ending on half a picture: a move can't settle where there is no composition.

## In 开拍
- In the cut, `move: "left"`, `"right"`, `"up"` and `"down"` slide steadily across a picture enlarged 1.15×, a small pan: `"left"` looks toward the left (the content drifts right), `"up"` looks upward. On a still this is the familiar Ken Burns effect.
- To pan further, put a wide video (16:9 or 21:9) into a 9:16 cut with `fit: "cover"` and give `focus` points over time, for example `[{"t": 0, "x": 0}, {"t": 6, "x": 1}]`: the crop window sweeps from the far left to the far right. Tilts work the same way with `y`, a 9:16 source in a 16:9 cut. The cost is a big enlargement and a softer picture, fine for backgrounds and shots under text, not for faces.
- This only works on video: images use only the first `focus` point, so a still can only move with `move`.
