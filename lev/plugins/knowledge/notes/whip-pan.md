---
id: whip-pan
title: 甩镜
title_en: Whip pans
topic: camera
tags: [运镜, 甩镜, 转场]
sources: [Vincentwei1021/video-talkcraft, Moh4696/cinematic-skill, wuwangzhang1216/DirectorSKILL]
---
甩镜是极快的摇镜，快到画面糊成一片拖影。它最常用来当转场：上一个镜头甩出去，下一个镜头甩进来，切点藏在拖影里，观众只觉得镜头「甩」到了另一个地方。它带来速度、能量和喜剧节奏。

## 用来做什么
- **转场**：换地点、换衣服、换时间，旅行混剪里最常见。
- **并列**：「这是 A，那是 B」，两个人、两种选择、使用前后（见 [[before-after]]）。
- **揭示和笑点**：甩向一个意外，比如说完「我一点都不紧张」，甩到他发抖的腿。
- **表达速度**：生成视频里快速运动容易糊坏，与其让人飞奔，不如一个短甩镜加一刀切。

## 时间和方向（经验值）
- 拖影本身 0.25 到 0.6 秒：短于 0.25 秒，看不出往哪甩；长于 0.6 秒，看起来像一次普通的摇。加上起步加速和最后停稳，整个甩镜约 1 秒。
- 切点放在最糊的那一帧。
- 两边方向一致：A 向右甩出，B 也是向右甩进来、再停稳。方向一反，像撞墙。
- 一条视频里方向要有规矩，比如故事往前推进都向右、回忆向左；随意乱甩看起来很乱。
- 加一点倾斜（1 到 2 度）更有劲，超过 3 度像翻滚。
- 配一个「嗖」的音效，从切点前一点开始（见 [[sound-effects]]）。

## 生成时
一条片段里做「甩过去再停在别的地方」，停在哪很难控制；硬切在一条片段里也不可靠。做转场时分开生成两条：
- A 的结尾：
  - 中文：「……她把行李箱合上，最后镜头快速向右甩出，画面糊成横向的拖影。」
  - 英文：「…she snaps the suitcase shut, then the camera whips fast to the right and the frame smears into horizontal blur.」
- B 的开头：
  - 中文：「开头是向右甩镜的横向拖影，随后镜头停稳在海边的她身上，中景。」
  - 英文：「It opens on the horizontal blur of a fast whip pan to the right, then settles on her at the seaside, medium shot.」
- 一条里甩向一个东西：「快速甩镜向右，拖影之后停在门口」/「a fast whip pan right, blurring through, settling on the doorway」。

## 竖屏和横屏
竖屏横向窄，左右甩很快就扫过画面，拖影短；上下甩（从天空甩到人、从人甩到脚下的菜）在竖屏里也很好用。横屏左右甩最经典，拖影长，更有冲击力。

## 常见错误
- 每个转场都甩，节奏单调。
- 两边方向相反，或者一边快一边慢。
- 切点不在最糊处，露出半张清楚的画面。
- 拖影里还看得清人，像摇得不够快。

## 在开拍里
- 剪辑单的 `trans` 只有 `"cut"`、`"fade"`、`"black"`、`"white"`，没有甩镜和模糊转场，拖影要在素材里。
- 两段之间用 `"cut"`：A 段的 `in` 和 `dur` 让它正好停在最糊的一帧，B 段的 `in` 从它最糊的那一帧开始。看帧图找这一帧。
- 甩的那一小段可以单独切出来，`speed` 设 1.5 到 2，更利落；`move` 用 `"none"`。
- 音效放进 `sounds`，`start` 比切点早 0.1 到 0.2 秒。
- 画面做不出来时，用动效转场代替（见 [[motion-transitions]]）；各种转场的意义见 [[transitions]]，普通的摇见 [[pan-and-tilt]]。

<!-- en -->
A whip pan is a pan so fast the picture smears into motion blur. It is most often used as a transition: one shot whips out, the next whips in, and the cut hides inside the blur, so the viewer feels the camera has swung to another place. It brings speed, energy and comic timing.

## What it's for
- **Transitions.** New place, new outfit, new time; the staple of travel montages.
- **Pairs.** "This is A, that is B": two people, two options, before and after (see [[before-after]]).
- **Reveals and punchlines.** Whip to a surprise: after "I'm not nervous at all", whip to his shaking leg.
- **Speed.** Fast motion in generated video tends to break; rather than have someone sprint, use a short whip and a cut.

## Timing and direction (rules of thumb)
- The blur itself lasts 0.25 to 0.6 seconds: shorter and the direction is unreadable, longer and it reads as an ordinary pan. With the acceleration out and the settle at the end, the whole whip is about a second.
- Cut on the blurriest frame.
- Keep both sides going the same way: A whips out to the right, B comes in still moving right and then settles. Reverse the direction and it feels like hitting a wall.
- Give direction a rule across the video, for example moving forward in the story whips right and memories whip left; random directions look chaotic.
- A slight roll (1 to 2 degrees) adds punch; past 3 degrees it reads as a tumble.
- Add a whoosh starting just before the cut (see [[sound-effects]]).

## When generating
Within one clip, "whip away and land somewhere else" is hard to control: where it lands is a gamble, and hard cuts inside a clip are unreliable. For a transition, generate two clips:
- The end of A:
  - English: "…she snaps the suitcase shut, then the camera whips fast to the right and the frame smears into horizontal blur."
  - Chinese: 「……她把行李箱合上，最后镜头快速向右甩出，画面糊成横向的拖影。」
- The start of B:
  - English: "It opens on the horizontal blur of a fast whip pan to the right, then settles on her at the seaside, medium shot."
  - Chinese: 「开头是向右甩镜的横向拖影，随后镜头停稳在海边的她身上，中景。」
- A whip to something inside one clip: "a fast whip pan right, blurring through, settling on the doorway" / 「快速甩镜向右，拖影之后停在门口」.

## Vertical and horizontal
A vertical frame is narrow, so a sideways whip crosses it quickly and the streak is short; up-and-down whips (from the sky down to the person, from the person down to the dish at their feet) work well in 9:16 too. In 16:9 the sideways whip is the classic, with a longer streak and more impact.

## Common mistakes
- Whipping into every transition until the rhythm goes flat.
- Opposite directions on the two sides, or one fast and one slow.
- Cutting away from the blurriest frame, so half a sharp picture shows.
- A "whip" in which people are still recognisable: it wasn't fast enough.

## In 开拍
- The cut's `trans` offers only `"cut"`, `"fade"`, `"black"` and `"white"`: there is no whip or blur transition, so the blur has to be in the footage.
- Join the two segments with `"cut"`: set A's `in` and `dur` so it ends on its blurriest frame, and B's `in` so it starts on its blurriest frame. Find them in the frame images.
- You can cut the whip itself out as a short segment and set its `speed` to 1.5 or 2 for extra snap; keep `move` at `"none"`.
- Put the whoosh in `sounds`, with `start` 0.1 to 0.2 seconds before the cut.
- When the footage can't deliver it, use a motion-graphics transition instead (see [[motion-transitions]]); what each transition means: [[transitions]]; ordinary pans: [[pan-and-tilt]].
