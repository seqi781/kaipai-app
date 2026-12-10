---
id: shot-sizes
title: 景别
title_en: Shot sizes
topic: camera
tags: [景别, 镜头语言, 竖屏]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, eternityspring/shuohao-skills]
---
景别是主体在画面里占多大，也就是观众站得离人物多近。它决定观众看到什么、感觉多近：远景交代地方，特写抓住情绪。景别的变化本身就是剪辑的节奏。

## 七个景别
| 景别 | 画面里是什么 | 观众读到 | 提示词 |
|---|---|---|---|
| 大远景 | 人只占画高的八分之一以下 | 地点、规模、人的渺小 | 大远景 / extreme wide shot |
| 远景 | 人带着大片环境 | 人和空间的关系 | 远景 / wide shot |
| 全景 | 刚好全身，头脚都在 | 动作、走位、穿搭 | 全景 / full shot |
| 中景 | 腰部以上 | 动作和对话都看得清 | 中景 / medium shot |
| 近景 | 胸口以上 | 表演加一点环境，口播的默认 | 近景 / medium close-up |
| 特写 | 头和肩 | 想法、决定、情绪 | 特写 / close-up |
| 大特写 | 眼睛、嘴、手、物件局部 | 线索、质感、压迫感 | 大特写 / extreme close-up |

中文的「近景」是胸口以上，对应英文的 medium close-up；英文的 close-up 是「特写」。中英混写提示词时别对错位。

## 怎么选
- **先定功能，再定景别**：要观众知道「在哪」用远景，看清「在做什么」用中景，看见「在想什么」用特写。说不出这个镜头要观众知道什么，景别就还没想好。
- **景别是心理距离的梯子**：一场戏通常由远到近，越紧张越近。最近的景别留给转折；句句都给特写，真到转折时已经没有更近的了。
- **切换至少跳两级**：机位方向不变时，中景切近景只差一级，看起来像画面跳了一下；中景切特写、远景切中景才像一次剪辑。角度同时变了 30 度以上，差一级也行（见 [[axis-180-rule]]）。
- **别让景别一直不变**：连着三个同景别、同角度的镜头，观众会觉得在看一张图。短视频里大约两三个镜头换一次景别（经验值）。

## 竖屏和横屏
竖屏 9:16 横向只放得下一个人。经验做法是比横屏再近一级：横屏用全景的地方竖屏用中景，横屏用中景的地方竖屏用近景。眼睛放在离顶部约三分之一处，头顶别留太多空。大远景在竖屏里人只剩几个像素：找竖向的主体（楼梯、高楼、瀑布），或者在画面下方放一层前景，或者改成向上摇的揭示（见 [[pan-and-tilt]]）。脸和手上的动作别放进被平台按钮挡住的地方（见 [[safe-zones]]）。横屏 16:9 能左右各放一个人，远景和全景更舒展。

## 生成时
- 生成模型在中景到特写之间最稳。大远景里远处的人脸容易糊，还会多出人来；大特写容易出牙齿、眼睛、手指的毛病。最难的镜头避开两头，或者先出静帧再轻微动起来。
- 景别写在提示词开头，而且写成画面，不只写一个词。只写「特写」，模型常常拍得偏远。
  - 中文：「近景，胸口以上。一名三十岁男子坐在窗边，眼睛在画面上三分之一处，身后的书架虚化。」
  - 英文：「Medium close-up, chest up. A man in his thirties sits by a window, eyes on the upper third line, the bookshelf behind him soft.」

## 常见错误
- 整条片子都是中景，没有远近起伏。
- 一上来全是特写，观众不知道人在哪：先给一个宽一点的镜头（见 [[establishing-shot]]）。
- 把横屏习惯搬到竖屏：人太小，头顶空太多。

## 在开拍里
- 写分镜表时每一行都写景别（见 [[shot-list]]），相邻两行至少差两级或换角度。
- 剪辑单里 `move: "in"` 只是在这一段里慢慢放大 15%，不到一级景别；要明显更近，就重新生成一条特写，不要硬放大 720p 的生成素材。
- 景别和运镜的提示词写法见 [[camera-terms-in-prompts]]，竖屏构图见 [[composition-basics]]。

<!-- en -->
Shot size is how much of the frame the subject fills: how close the viewer stands. It decides what the viewer sees and how near they feel. A wide shot says where; a close-up says what someone feels. Changing size from shot to shot is itself the rhythm of the edit.

## Seven sizes
| Size | In the frame | Reads as | Prompt words |
|---|---|---|---|
| Extreme wide (EWS) | The person under 1/8 of the frame height | Place, scale, smallness | extreme wide shot / 大远景 |
| Wide (WS) | Person plus a lot of environment | Person in relation to space | wide shot / 远景 |
| Full (FS) | Whole body, head to feet | Action, blocking, outfit | full shot / 全景 |
| Medium (MS) | Waist up | Action and dialogue both readable | medium shot / 中景 |
| Medium close-up (MCU) | Chest up | Performance with a little context; the talking-head default | medium close-up / 近景 |
| Close-up (CU) | Head and shoulders | Thought, decision, emotion | close-up / 特写 |
| Extreme close-up (ECU) | Eyes, mouth, hands, part of an object | Clue, texture, pressure | extreme close-up / 大特写 |

Chinese 近景 is chest up, a medium close-up; English "close-up" is 特写. Don't swap them when a prompt mixes the two languages.

## Choosing
- **Function first, size second.** To tell the viewer where, go wide; to show what someone does, go medium; to show what they think, go close. If you can't say what the shot should tell the viewer, you haven't chosen a size.
- **Size is a ladder of psychological distance.** A scene usually moves from wide to close as tension rises. Save the closest size for the turn: a close-up on every line leaves nothing closer for the moment that needs it.
- **Jump at least two sizes at a cut.** From the same direction, medium to medium close-up is one step and looks like the picture hiccupped; medium to close-up, or wide to medium, reads as a cut. If the angle also changes by 30 degrees or more, one step is fine (see [[axis-180-rule]]).
- **Keep sizes moving.** Three shots in a row at the same size and angle read as one picture. In short-form, change size every two or three shots (a rule of thumb).

## Vertical and horizontal
A 9:16 frame holds one person across. Go one size tighter than you would in 16:9: a full shot becomes a medium, a medium becomes a medium close-up. Put the eyes about a third down from the top and keep headroom small. An extreme wide in vertical turns the person into a few pixels: find a vertical subject (stairs, towers, waterfalls), put a foreground layer in the bottom third, or make it a tilt-up reveal (see [[pan-and-tilt]]). Keep faces and hand action out of the areas the app's buttons cover (see [[safe-zones]]). A 16:9 frame has room for two people side by side, and wide shots breathe.

## When generating
- Video models are steadiest between medium and close-up. Extreme wides blur distant faces and invent extra people; extreme close-ups break teeth, eyes and fingers. Keep the hardest shots away from both ends, or make a still first and animate it gently.
- Put the size first in the prompt and describe it as a picture, not just a label: with only "close-up", models often frame too wide.
  - English: "Medium close-up, chest up. A man in his thirties sits by a window, eyes on the upper third line, the bookshelf behind him soft."
  - Chinese: 「近景，胸口以上。一名三十岁男子坐在窗边，眼睛在画面上三分之一处，身后的书架虚化。」

## Common mistakes
- A whole video at medium shot, with no near and far.
- Opening on close-ups only, so nobody knows where we are: give one wider shot first (see [[establishing-shot]]).
- Carrying 16:9 habits into 9:16: tiny people, too much headroom.

## In 开拍
- In the shot list, give every row a size (see [[shot-list]]); adjacent rows differ by two sizes or change the angle.
- In the cut, `move: "in"` is a slow 15% digital push across the segment, less than one size step. For a clearly closer shot, generate a close-up instead of blowing up a 720p generated clip.
- Wording for sizes and moves: [[camera-terms-in-prompts]]; vertical composition: [[composition-basics]].
