---
id: composition-basics
title: 构图基础
title_en: Composition basics
topic: camera
tags: [构图, 竖屏, 镜头语言]
sources: [wuwangzhang1216/DirectorSKILL, Leonxlnx/cinetic, masonmosen/muse-video-prompt-skill]
---
构图决定观众的眼睛先看哪里。眼睛会先落在最亮、最清楚、最大、最孤立的东西上，人脸和眼睛更是第一眼。好构图让主体一眼就能找到，画面有方向；坏构图让观众在画面里找人，等找到了，镜头已经切走了。

## 基本规则
- **三分法**：横竖各画两条线，主体放在线上或交点上，眼睛放在上面那条线附近。自然、有呼吸，人物有地方动。
- **居中**：对着镜头说话（口播）、只有一个主体、需要仪式感和秩序感，以及竖屏，都适合居中。两个人地位不一样、人物被画外的东西吸引时，别居中。
- **对称**：秩序、权力、荒诞感（韦斯·安德森式）。约束越具体，模型还原得越好：写清中轴，以及两侧一一对应的东西。
- **头顶空间**：中景头顶留画高的 5% 到 10%；特写把眼睛放在上三分线，头顶可以出画。头顶空太多，人像沉下去了。
- **视线空间**：人朝哪边看，哪边多留空。正脸不用留；四分之三侧脸大约六比四；纯侧面鼻子前留到三分之二。运动的主体，前进的方向多留空。
- **一个画面一个重点**：只该有一个要被看的东西，别的都是背景、光和层次。

## 两个人的画面
观众觉得谁更有分量，看五样：占的面积更大、在画面里更高、焦点更清楚、视线空间更多、被挡得更少。改一样，权力就变了；改三样，就是一场戏。

## 竖屏 9:16
- 一个主体，放大，居中或略偏；眼睛在离顶部三分之一处。
- 两个人别左右并排（会变成两条窄条），改成前后站：近的人在下方、大，远的人在上方、小；机位略高于眼睛，让地面露出来。
- 脸、手和要读的字放在画面中间约 60% 的高度里，顶部约 10%、底部约 20% 常被平台的界面挡住（2026 年的情况，见 [[safe-zones]]）。
- 地平线放在上三分之一或下三分之一，别横穿正中间。

横屏 16:9 左右空间多，三分法最好用，两人对话可以各占一边。画幅怎么选见 [[aspect-ratio-choice]]。

## 写进提示词
写画面里的位置，不写「构图优美」：
- 中文：「9:16。她站在画面中央偏下，头和肩在上三分之一，眼睛离顶部约三分之一；画面下方四分之一是虚化的湿栏杆；身后亮着灯的高楼占满画面上部。上下边缘不放重要内容。」
- 英文：「9:16. She stands centred, slightly low; head and shoulders in the upper third, eyes about a third from the top; a soft, wet railing fills the bottom quarter; a lit tower fills the top of the frame behind her. Nothing important near the top or bottom edge.」
画幅参数和提示词里写的画幅要一致（见 [[aspect-ratio-in-prompts]]）。

## 常见错误
- 在关节处切人：脖子、膝盖、手腕正好被画框切掉。
- 背景里的电线杆、地平线正好穿过头顶。
- 人脸贴着他所看那一边的画框，像拍错了（除非故意表现压迫）。
- 横屏构图直接裁成竖屏，脸被切掉一半。

## 在开拍里
- 横屏素材放进竖屏的剪辑单，用段上的 `focus` 指定保留哪里（如 `{"x": 0.3, "y": 0.4}`）；人在动，就写几个时间点让裁切跟着走。实在不能裁，用 `fit: "blur"`。
- 生成时直接用目标画幅（`aspect_ratio: "9:16"`），比事后裁切清楚得多。
- 留白和框中框见 [[framing-and-negative-space]]，纵深和引导线见 [[depth-and-leading-lines]]。

<!-- en -->
Composition decides where the eye goes first. It lands on whatever is brightest, sharpest, largest and most isolated, and on faces and eyes before anything else. Good composition lets the viewer find the subject instantly and gives the frame a direction; bad composition makes them search, and by the time they find it the shot has cut away.

## The basic rules
- **Rule of thirds.** Two lines each way; put the subject on a line or an intersection and the eyes near the upper line. Natural, with room to breathe and move.
- **Centre.** Direct address to camera (talking heads), a single subject, ritual and order, and vertical video all suit the centre. Don't centre when two people have unequal power or a character is pulled toward something off screen.
- **Symmetry.** Order, power, absurdity (the Wes Anderson look). The more specific the constraint, the better models follow it: name the central axis and what mirrors what on each side.
- **Headroom.** In a medium shot leave 5 to 10% of the frame height above the head; in a close-up put the eyes on the upper third line and let the top of the head leave frame. Too much headroom and the person seems to sink.
- **Lead room.** Leave space on the side the person looks toward. None for a frontal face, about 60/40 for three-quarters, up to two thirds in front of the nose for a profile. Moving subjects get space ahead of them.
- **One point of interest per frame.** One thing to look at; everything else is ground, light and depth.

## Two people in a frame
Viewers give weight to whoever has more of the frame, sits higher in it, is in sharper focus, has more lead room and is less blocked. Change one of these and power shifts; change three and you have a scene.

## Vertical 9:16
- One subject, large, centred or a little off; eyes about a third from the top.
- Don't stand two people side by side (two thin slivers); stage them in depth: the near one low and large, the far one high and small, camera slightly above eye level so the floor shows.
- Keep faces, hands and anything to be read in the middle 60% or so of the height; roughly the top 10% and bottom 20% are often covered by the app's interface (as of 2026; see [[safe-zones]]).
- Put the horizon on the upper or lower third, not across the middle.

16:9 has room on both sides; thirds work best there, and two people in dialogue can each take a side. Choosing the ratio: [[aspect-ratio-choice]].

## In the prompt
Describe positions in the frame, not "beautiful composition":
- English: "9:16. She stands centred, slightly low; head and shoulders in the upper third, eyes about a third from the top; a soft, wet railing fills the bottom quarter; a lit tower fills the top of the frame behind her. Nothing important near the top or bottom edge."
- Chinese: 「9:16。她站在画面中央偏下，头和肩在上三分之一，眼睛离顶部约三分之一；画面下方四分之一是虚化的湿栏杆；身后亮着灯的高楼占满画面上部。上下边缘不放重要内容。」
The ratio parameter and any ratio named in the prompt must agree (see [[aspect-ratio-in-prompts]]).

## Common mistakes
- Cropping people at the joints: the frame edge cuts exactly at the neck, knee or wrist.
- A pole or the horizon running straight through someone's head.
- A face pressed against the edge it looks toward, which reads as an error (unless pressure is the point).
- A 16:9 composition cropped to 9:16, cutting faces in half.

## In 开拍
- When landscape footage goes into a vertical cut, set the segment's `focus` to what must stay (e.g. `{"x": 0.3, "y": 0.4}`); if the person moves, give several time points so the crop follows. If nothing can be cropped, use `fit: "blur"`.
- Generate in the target ratio (`aspect_ratio: "9:16"`); it is far sharper than cropping later.
- Negative space and frames within frames: [[framing-and-negative-space]]; depth and leading lines: [[depth-and-leading-lines]].
