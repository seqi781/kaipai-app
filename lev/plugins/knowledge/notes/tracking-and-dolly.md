---
id: tracking-and-dolly
title: 移镜与跟拍
title_en: Tracking and dolly shots
topic: camera
tags: [运镜, 跟拍, 视差]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, Emily2040/seedance-2.0, masonmosen/muse-video-prompt-skill]
---
移镜是摄影机本身在走：沿着轨道横移，跟在人身后，或者在人前面倒退。它和摇镜最大的区别是视差：近处的东西比远处的跑得快，空间一下子变得真实。旅行、vlog、走路说话、逛店、展示一排商品，都离不开它。

## 几种走法
| 走法 | 摄影机在哪 | 读作 | 常用于 |
|---|---|---|---|
| 背后跟拍 | 人身后，同速前进 | 一起出发，前面会有什么 | 旅行、探店、第一次进门 |
| 前方倒退 | 人前面，倒着走 | 自信、到来，能看到脸 | 边走边说、人物登场 |
| 侧面跟拍 | 人侧面，平行前进 | 旅程、节奏 | 走路、骑车、跑步 |
| 横移 | 沿着静止的场景平移 | 一件件展示，有纵深 | 货架、餐桌、一排人、房间 |

推轨向前、向后就是推镜和拉镜，见 [[push-in-pull-out]]。

## 规则
- **速度跟着主体**：人快镜头快，人停镜头也缓缓停。人在画面里的位置保持不变，比如始终在画面左三分之一。
- **前进方向多留空**：人往右走，右边留空（见 [[composition-basics]]）。
- **要有前景**：近处有柱子、植物、路人经过，视差才看得出来；空旷的地方横移，看起来和摇镜差不多（见 [[depth-and-leading-lines]]）。
- **方向要接上**：上一个镜头从左往右走，下一个跟拍也从左往右，否则观众会以为人掉头了（见 [[axis-180-rule]]）。

## 生成时
- 走路是模型的弱项：腿会滑、步子会乱，人会在原地「漂」。用中景或更宽，侧面和背后比正面倒退稳。边走边说最难，经验值：控制在 3 到 4 秒，侧面中景。
- 写清镜头和人的关系：距离、速度一样、人在画面里哪里。
- 中文：「镜头在她身后约两米跟拍，与她步速相同，她始终在画面中央偏下，前方的老街慢慢展开，路边的灯笼从画面两侧掠过。」
- 英文：「The camera follows about two metres behind her at her walking pace; she stays centred, slightly low, as the old street opens up ahead and lanterns slide past both edges of the frame.」
- 中文：「镜头与货架平行向右横移，近处的柱子比后面的货架移动得快（真实视差，不是原地摇），最后停在最右边那瓶香水上。」
- 英文：「The camera trucks right parallel to the shelves; the posts in the foreground slide past faster than the shelves behind (real parallax, not a pan), settling on the last bottle of perfume on the right.」
- 要稳就写「稳定器跟拍」/ smooth gimbal follow；要有人味就写手持（见 [[handheld]]）。
- 只有一张地点图时，小幅横移最稳：一大段移动或绕到背面，模型要编出没见过的地方。写上「在露出房间另一侧之前停下」。

## 竖屏和横屏
竖屏最适合沿纵深走：背后跟拍、前方倒退，人在画面中间，路往远处延伸。侧面跟拍在竖屏里横向空间很窄，人很容易走出画面，要更慢、更居中。横屏是侧面跟拍和横移的主场：人走在左三分之一，风景从右往左掠过。

## 常见错误
- 镜头和人速度不同，人一会儿在左一会儿在右。
- 跟拍正脸太久，脸越走越不像同一个人。
- 空旷场景横移，没有前景，看不出在移动。
- 两条跟拍方向相反地接在一起。

## 在开拍里
剪辑单的 `move: "left"` / `"right"` 是把整张画面平移，近处远处一起动，看起来是摇镜，不是移镜；真正的视差只能生成。首帧里先把前景、中景、背景摆好，生成出来的视差更明显（见 [[starting-frame-first]]）。同一方向的两条跟拍，在动作中间切过去最顺（见 [[cut-on-action]]）。旅行视频里怎么用见 [[travel-video]]。

<!-- en -->
In a tracking shot the camera itself travels: along a track, behind a person, or backing up in front of them. What sets it apart from a pan is parallax: near things pass faster than far ones, and the space suddenly feels real. Travel, vlogs, walk-and-talks, shop tours and a row of products all depend on it.

## Ways to travel
| Move | Where the camera is | Reads as | Typical use |
|---|---|---|---|
| Follow from behind | Behind the person, same pace | Setting off together, what's ahead | Travel, shop visits, entering somewhere new |
| Lead | In front, moving backward | Confidence, arrival; the face is visible | Walk-and-talk, entrances |
| Side track | Beside the person, parallel | Journey, rhythm | Walking, cycling, running |
| Truck | Sliding past a still scene | One thing after another, with depth | Shelves, dinner tables, a row of people, rooms |

A dolly forward or back is a push-in or pull-out: see [[push-in-pull-out]].

## Rules
- **Match the subject's speed.** A fast subject, a fast camera; when the person stops, the camera eases to a stop. Keep the person in the same place in the frame, for example always on the left third.
- **Leave room ahead.** Walking right, leave space on the right (see [[composition-basics]]).
- **Use a foreground.** Posts, plants or passers-by close to the lens make the parallax visible; trucking through an empty space looks much like a pan (see [[depth-and-leading-lines]]).
- **Keep direction across cuts.** If one shot walks left to right, the next follow shot does too, or the viewer thinks the person turned around (see [[axis-180-rule]]).

## When generating
- Walking is a weak spot for models: legs slide, steps tangle, the person floats in place. Stay at medium or wider; side and rear views are steadier than leading shots on the face. Walk-and-talk is the hardest case; a rule of thumb is 3 to 4 seconds, profile, medium shot.
- Spell out the camera's relation to the person: distance, matched speed, where they sit in the frame.
- English: "The camera follows about two metres behind her at her walking pace; she stays centred, slightly low, as the old street opens up ahead and lanterns slide past both edges of the frame."
- Chinese: 「镜头在她身后约两米跟拍，与她步速相同，她始终在画面中央偏下，前方的老街慢慢展开，路边的灯笼从画面两侧掠过。」
- English: "The camera trucks right parallel to the shelves; the posts in the foreground slide past faster than the shelves behind (real parallax, not a pan), settling on the last bottle of perfume on the right."
- Chinese: 「镜头与货架平行向右横移，近处的柱子比后面的货架移动得快（真实视差，不是原地摇），最后停在最右边那瓶香水上。」
- For smoothness write "smooth gimbal follow" / 稳定器跟拍; for a human feel, go handheld (see [[handheld]]).
- With only one image of a place, a small truck is safest: a long move or swinging round to the far side makes the model invent places it has never seen. Add "stops before the other side of the room comes into view".

## Vertical and horizontal
Vertical suits travel along depth: following from behind or leading, the person centred and the path running into the distance. A side track in 9:16 has very little width and the person easily walks out of frame, so go slower and keep them central. 16:9 is home ground for side tracks and trucks: the person on the left third, scenery sliding right to left.

## Common mistakes
- Camera and person at different speeds, so the person drifts from left to right in the frame.
- Leading on a face for too long, until it no longer looks like the same person.
- Trucking through empty space with no foreground, so the move doesn't read.
- Two follow shots in opposite directions cut together.

## In 开拍
In the cut, `move: "left"` / `"right"` slides the whole picture, near and far together; it reads as a pan, not a track. Real parallax only comes from generation. Set up the foreground, midground and background in the starting frame first and the generated parallax will be clearer (see [[starting-frame-first]]). Two follow shots going the same way cut together best in the middle of a movement (see [[cut-on-action]]). Using them in travel videos: [[travel-video]].
