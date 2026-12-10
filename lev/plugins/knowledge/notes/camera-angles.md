---
id: camera-angles
title: 机位角度
title_en: Camera angles
topic: camera
tags: [机位, 角度, 镜头语言]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage, Vincentwei1021/video-shotcraft]
---
机位角度是摄影机从什么高度、朝什么方向看主体。同一个人，平视是普通人，仰拍像英雄，俯拍显得弱小。角度不用一句台词，就说出了人物的地位和观众的态度。

## 常用角度
| 角度 | 读作 | 常用于 | 提示词 |
|---|---|---|---|
| 平视 | 真实、中立、平等 | 口播、对话、大多数镜头 | 平视，机位与眼睛同高 / eye level |
| 仰拍（低机位） | 力量、威胁、高大 | 人物登场、权威、建筑、运动员 | 低机位仰拍 / low angle |
| 俯拍（高机位） | 弱小、被审视、孤立 | 失败、无助、人群里的一个人 | 高机位俯拍 / high angle |
| 顶拍 | 布局、规律、仪式 | 美食、桌面、手部操作、棋盘 | 正上方垂直俯拍 / top-down overhead |
| 虫视角 | 压迫、巨大 | 摩天楼、巨物、孩子或宠物的视角 | 贴地仰视 / worm's-eye view |
| 荷兰角 | 失衡、不安、梦境 | 危机、醉酒、心理崩溃 | 画面倾斜 / Dutch angle |

还有两种常和角度一起用：过肩（对话，见 [[shot-reverse-shot]]）和侧面（克制、不和观众对视）。「鸟瞰」专指正上方往下看；无人机在高处斜着往下拍，是高处的俯拍，不是顶拍。

## 怎么用
- **先定高度，再定倾角**：机位放低一点、镜头保持水平，人物就有分量，观众却不觉得是导演在表态；大角度仰拍是明显的态度。经验值：俯仰 15 到 30 度已经很明显，荷兰角 10 到 20 度，再大就像失误或特效。
- **角度要配得上人物**：普通人用夸张的仰拍会显得滑稽；观众该同情的人，在他最强的时刻别用俯拍。
- **荷兰角少用**：一段里超过两次，就不再有意思。
- **对话的高度**：拍坐着的人用站着那个人的视线高度（略俯），拍站着的人用坐着那个人的视线高度（略仰）。两边都放在中性高度，视线是对的，情绪是死的。
- **讲解和产品**：有文字、界面、商标的镜头用正面平视；侧斜和大仰角会让字读不清。顶拍是美食和教程最好用的角度（见 [[food-video]]）。

## 竖屏和横屏
竖屏天然是高的：仰拍人物或建筑会显得更高，顶拍桌面时手从画面下方伸进来很自然。自拍感的竖屏视频通常是略高于眼睛的平视。横屏的俯拍更容易把周围环境带进来。

## 生成时
模型很少照数字摆机位（「机位高 1.2 米」基本没用），要写成看得见的结果：
- 中文：「低机位，几乎贴着地面向上拍，桌沿横在画面最下方，能看到他身后的天花板。」
- 英文：「Camera low, near floor level, looking up; the table edge cuts across the bottom of the frame and the ceiling shows behind him.」
- 中文：「正上方垂直俯拍，木桌铺满画面，一双手从画面下方伸进来揉面团。」
- 英文：「Straight top-down shot: the wooden table fills the frame and two hands enter from the bottom edge to knead dough.」
角度最好先放进首帧（见 [[starting-frame-first]]）：视频模型会沿用首帧的机位，只靠文字时常常回到平视。

## 常见错误
- 所有镜头都是平视，人物之间的地位一点没表现出来。
- 为了「电影感」到处斜拍、仰拍，内容反而读不清。
- 正反打两边的高度对不上，两人像一样高却互相看不到。

## 在开拍里
角度在剪辑里改不了，只能生成或者拍出来。`move: "up"` 放在一张仰拍建筑的图上，相当于向上摇一小段，能加一点高度感（见 [[pan-and-tilt]]）。角度和景别一起写进分镜表，相邻镜头换角度时至少换 30 度（见 [[shot-sizes]]）。角度的中英词表见 [[camera-terms-in-prompts]]。

<!-- en -->
Camera angle is the height and direction the camera looks at the subject from. The same person reads as ordinary at eye level, heroic from below, small from above. Without a word of dialogue, the angle states a character's status and the viewer's attitude.

## The main angles
| Angle | Reads as | Typical use | Prompt words |
|---|---|---|---|
| Eye level | Real, neutral, equal | Talking heads, dialogue, most shots | eye level, camera at eye height / 平视 |
| Low angle | Power, threat, size | Hero entrances, authority, buildings, athletes | low angle / 低机位仰拍 |
| High angle | Weakness, being judged, isolation | Defeat, helplessness, one person in a crowd | high angle / 高机位俯拍 |
| Top-down | Layout, pattern, ritual | Food, desks, hands at work, board games | straight top-down overhead / 正上方垂直俯拍 |
| Worm's-eye | Overwhelming scale | Skyscrapers, giant things, a child's or pet's view | worm's-eye view / 贴地仰视 |
| Dutch angle | Imbalance, unease, dream | Crisis, drunkenness, breakdown | Dutch angle, horizon tilted / 画面倾斜 |

Two more often go with these: over-the-shoulder (dialogue; see [[shot-reverse-shot]]) and profile (withheld, no contact with the viewer). "Bird's-eye" means straight down; a drone looking down at 45 degrees from altitude is a high angle, not a top-down shot.

## Using them
- **Set the height first, then the tilt.** A slightly low camera with a level lens gives a character weight without the viewer noticing a directorial gesture; a steep low angle is an obvious statement. Rules of thumb: 15 to 30 degrees up or down already reads strongly; a Dutch tilt of 10 to 20 degrees; more looks like a mistake or an effect.
- **Match the angle to the character.** An exaggerated low angle on an ordinary person looks comic; don't shoot the person the audience should root for from above in their strongest moment.
- **Ration the Dutch angle.** More than twice in a sequence and it stops meaning anything.
- **Heights in dialogue.** Shoot the seated person from the standing person's eye height (slightly down) and the standing one from the seated person's eye height (slightly up). Parking both at a neutral height gives correct eyelines and dead emotion.
- **Explainers and products.** Shots with text, interfaces or logos go straight on at eye level; tilted and steep angles make text hard to read. Top-down is the most useful angle for food and tutorials (see [[food-video]]).

## Vertical and horizontal
Vertical frames are tall by nature: low angles make people and buildings taller still, and in a top-down shot of a table, hands entering from the bottom feel natural. Selfie-style vertical video is usually eye level from slightly above. High angles in 16:9 take in more of the surroundings.

## When generating
Models rarely honour a number ("camera at 1.2 m" does little). Describe the visible consequence:
- English: "Camera low, near floor level, looking up; the table edge cuts across the bottom of the frame and the ceiling shows behind him."
- Chinese: 「低机位，几乎贴着地面向上拍，桌沿横在画面最下方，能看到他身后的天花板。」
- English: "Straight top-down shot: the wooden table fills the frame and two hands enter from the bottom edge to knead dough."
- Chinese: 「正上方垂直俯拍，木桌铺满画面，一双手从画面下方伸进来揉面团。」
Bake the angle into the starting frame where you can (see [[starting-frame-first]]): the video model keeps the camera position of its first frame, while text alone often drifts back to eye level.

## Common mistakes
- Every shot at eye level, so nothing about status comes across.
- Tilting and looking up everywhere "for a cinematic feel", until nothing is readable.
- Mismatched heights in a shot / reverse shot, so two people seem the same height yet never meet each other's eyes.

## In 开拍
Angles can't be changed in the cut; they come from generation or the camera. `move: "up"` on a low-angle still of a building tilts up a little and adds some height (see [[pan-and-tilt]]). Write angle and size into the shot list together, and when the angle changes between adjacent shots, change it by at least 30 degrees (see [[shot-sizes]]). The bilingual word list: [[camera-terms-in-prompts]].
