---
id: continuity
title: 连贯性
title_en: Continuity
topic: edit
tags: [连贯, 一致性, AI 镜头]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
连贯性：剪点两边的东西要对得上，方向、视线、光线、道具、服装、天气、颜色、位置都一致，观众才会相信这些镜头发生在同一个连续的世界里。连贯一断，观众就出戏；对 AI 视频来说，这是最大的弱点。

## 什么时候讲究
- 想表现同一时间、同一地点的一组镜头。
- 产品镜头：产品在每个镜头里必须一模一样。
- 同一个角色跨多个片段。
- 不那么讲究：蒙太奇、风格化跳剪、梦境段落。

## 要对上的东西
脸、发型、服装；道具（拿在哪只手、放在哪、杯子里还剩多少）；湿、脏、伤；光的方向和时间；天气；空间关系（什么东西在哪边）；运动方向；视线方向；机位高度；颜色和调色；镜头的广角或长焦感。

## 规则
1. **运动方向**：人从画面右边出去，下一个镜头就从左边进来；保持在轴线同一侧（见 [[axis-180-rule]]）。
2. **视线对上**：对话里 A 往右看，B 就往左看。
3. **光**：同一场戏主光方向和色温一致；从暖色夕阳直接切到冷色正午，时间就断了。
4. **道具和状态**：前一个镜头杯子满着，下一个镜头不能空着，除非时间过去了。
5. **颜色**：一组镜头一起调色，一个段落一个色调（见 [[color-continuity]]）。
6. **断了怎么办**：插一个特写或反应镜头盖住；景别差很多，让差别读成时间过去；或者干脆当成时间跳跃，用叠化或黑场。

## AI 镜头的连贯
- 先把角色生成一张参考图（脸、发型、衣服），每个镜头都把它当参考图或开始帧（见 [[character-consistency]]）。
- 把同一句描述（服装、发型、颜色、光线、时间）原封不动写进每条提示词（见 [[style-consistency]]）。
- 动作连续的两个镜头，用 A 的最后一帧当 B 的开始帧（见 [[starting-frame-first]]）。
- 去掉模型自带的声音：每条片段的声音各自从头开始，一切就断；换成一条连续的环境声（见 [[ambience-and-room-tone]]）。
- 把相邻镜头的画面并排看，不一致就重新生成，或者用插入镜头盖住。

## 例子：每条提示词共用的一句
「同一个女孩：齐肩黑发，米色风衣，红色围巾；傍晚，暖色侧光从画面左边来；街道刚下过雨，地面反光。」

## 常见错误
- 片段之间衣服变了、发型变了。
- 光从左边换到右边。
- 产品的 Logo、颜色在不同镜头里漂移。
- 对话越轴，两个人看起来朝同一个方向说话。
- 每条 AI 片段一个色调。

## 在开拍里
- 整条片子用一个 `look`；个别镜头偏色，就在那一段单独设 `look` 往回拉。
- 竖屏裁切时用 `focus` 让主体在相邻镜头里处在差不多的位置。
- 用 Bash 取 A 的最后一帧：`ffmpeg -sseof -0.1 -i media/a.mp4 -frames:v 1 -update 1 media/a-last.jpg`，再把它放在 `ai_video` 的 `images` 第一张（开始帧）。
- 角色、产品的参考图放进 `ai_image` 的 `reference_images` 或 `ai_video` 的 `images`（第一张之后的是参考）。
- 小的不连贯用 0.5~1 秒叠化盖住（见 [[transitions]]）。

<!-- en -->
Continuity means that what sits on either side of a cut matches: direction, eyelines, light, props, wardrobe, weather, colour, position. Only then do viewers believe the shots happen in one continuous world. When continuity breaks, viewers drop out of the story; for AI video it is the biggest weakness.

## When it matters
- A group of shots meant to show one time and one place.
- Product shots: the product must look identical in every shot.
- One character across several clips.
- Less important in montages, stylised jump cuts and dream sequences.

## What has to match
Face, hair, wardrobe; props (which hand, where it was put down, how full the cup is); wet, dirt, injuries; direction of light and time of day; weather; geography (what is on which side); direction of movement; eyelines; camera height; colour and grade; the wide or telephoto feel of the lens.

## Rules
1. **Screen direction**: someone who leaves the frame on the right enters the next shot from the left; stay on one side of the line (see [[axis-180-rule]]).
2. **Eyelines**: in dialogue, if A looks right, B looks left.
3. **Light**: within a scene keep the key light's direction and colour temperature; cut from a warm sunset straight to a cold noon and time breaks.
4. **Props and state**: a full cup in one shot can't be empty in the next unless time has passed.
5. **Colour**: grade a group of shots together, one look per sequence (see [[color-continuity]]).
6. **When it breaks**: cover it with a close-up or a reaction shot; change the shot size a lot so the difference reads as time passing; or treat it as a time jump with a dissolve or a dip to black.

## Continuity in generated shots
- Generate a reference image of the character first (face, hair, clothes) and use it as the reference or starting frame of every shot (see [[character-consistency]]).
- Write the same description (wardrobe, hair, colours, light, time of day) word for word into every prompt (see [[style-consistency]]).
- For two shots of one continuous action, use A's last frame as B's starting frame (see [[starting-frame-first]]).
- Drop the model's own sound: each clip's sound starts afresh and breaks the illusion at every cut; lay one continuous ambience instead (see [[ambience-and-room-tone]]).
- Look at neighbouring shots side by side; regenerate whatever doesn't match, or cover it with an insert.

## Example: one sentence shared by every prompt
"The same girl: shoulder-length black hair, beige trench coat, red scarf; early evening, warm side light from frame left; the street wet after rain, reflections on the ground."

## Common mistakes
- Clothes or hair changing between clips.
- Light switching from left to right.
- A product's logo or colour drifting from shot to shot.
- Crossing the line in a dialogue so both people seem to face the same way.
- A different grade on every generated clip.

## In 开拍
- Use one `look` for the whole video; for a shot that's off, set its own `look` on that segment to pull it back.
- When cropping to vertical, use `focus` to keep the subject in about the same place across neighbouring shots.
- Take A's last frame with Bash: `ffmpeg -sseof -0.1 -i media/a.mp4 -frames:v 1 -update 1 media/a-last.jpg`, then put it first in `ai_video`'s `images` (the starting frame).
- Put character and product references in `ai_image`'s `reference_images` or in `ai_video`'s `images` (after the first one they are references).
- Hide small mismatches with a 0.5–1 s dissolve (see [[transitions]]).
