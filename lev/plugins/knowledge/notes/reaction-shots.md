---
id: reaction-shots
title: 反应镜头
title_en: Reaction shots
topic: edit
tags: [反应镜头, 情绪, 短剧]
sources: [wuwangzhang1216/DirectorSKILL]
---
反应镜头：拍一个人对刚才的话或事的反应，比如一张脸、一个眼神、一个小动作。反应告诉观众该怎么感受；很多时候情绪的高点不在动作上，而在看着它的那张脸上。

## 什么时候用
- 对话：听的人的镜头（见 [[shot-reverse-shot]]）。
- 揭晓：揭晓前或揭晓后给一张脸。
- 喜剧：反应本身就是笑点的时候（见 [[comedy-skit]]）。
- 开箱、测评：作者看到东西那一瞬间的表情。
- 短剧：每集结尾的钩子常常是一张震惊的脸（见 [[short-drama]]）。
- 不用：反应只是把刚看到的情绪再演一遍（重复就是多余）；反应拖得太长，节奏就死了。

## 怎么做
1. **时机**：台词或事情一结束就切到反应（晚 0.2~0.5 秒），或者在台词还在说的时候就停在听的人脸上，这时那句话变成画外音。
2. **长度**：短视频里 0.8~2 秒；喜剧或情绪的顶点可以到 2~3 秒，下面不放音乐，安静会让它更重（见 [[silence-and-contrast]]）。
3. **反差更有力**：该慌的时候很平静，比预料中的反应更抓人。
4. **揭晓的顺序**：先给反应再给东西，能吊胃口（观众先看到脸，再看到他看到了什么）；先给东西再给反应，是让观众确认感受。
5. **小就是好**：眼睛睁大一点、吸一口气、咽一下口水，手机上看得清；表演过头就假。
6. **重要的台词可以落在听的人脸上**（L 剪辑，见 [[j-and-l-cuts]]）：话变成画外音，脸上的变化告诉观众这句话意味着什么。

## 例子：喜剧三拍
| 镜头 | 内容 | 时长 |
|---|---|---|
| 1 | A：「我把你的车卖了。」 | 1.5 秒 |
| 2 | B 的反应：不说话，盯着他，音乐停 | 2.0 秒 |
| 3 | B：「……卖了多少？」 | 1.2 秒 |

笑点在第 3 拍，但第 2 拍的沉默才是它响的原因。

## 用 AI 生成反应
给每个角色单独生成「在听、在反应」的片段：单人、近景、只有一种清楚的情绪、变化慢，生成到最长（10 秒），之后挑最好的一刻用。提示词例子：

「近景，女人坐在餐桌旁听对面的人说话，前 3 秒平静，然后眼睛慢慢睁大，嘴唇微微张开，屏住呼吸，不说话；固定机位；室内暖光」

表演类提示词的写法见 [[performance-prompts]]。

## 常见错误
- 每句台词后都切反应，节奏被切碎。
- 反应和台词时间对不上，晚了 1 秒才皱眉。
- 夸张的表情包式反应放在严肃内容里。

## 在开拍里
- 反应作为独立的段插在台词之后（`trans: "cut"`）；要让台词继续，就把反应镜头放成视频叠加层（`w: 1.0`、`pos: "center"`、`fade: 0`），声音还是说话的那段。
- 要从一个较宽的镜头里得到反应特写，用 Bash 做一份裁切放大的副本（做法见 [[punch-in-zoom]]）。
- 反应下面要安静：`music` 只能整体压低，做不到中途停；想真正停掉音乐，把歌拆成两条 `sounds`，中间留出反应的那 2 秒。

<!-- en -->
A reaction shot shows someone reacting to what was just said or done: a face, a look, a small gesture. The reaction tells the audience how to feel, and often the emotional peak isn't the action but the face watching it.

## When to use it
- Dialogue: the listener's shots (see [[shot-reverse-shot]]).
- Reveals: a face before or after the reveal.
- Comedy: when the reaction is the joke (see [[comedy-skit]]).
- Unboxings and reviews: the creator's face the moment they see the thing.
- Short dramas: the hook at the end of an episode is often a shocked face (see [[short-drama]]).
- Not when the reaction just replays the emotion we have already seen (repetition is redundant), and not so long that the pace dies.

## How
1. **Timing**: cut to the reaction as the line or event ends (0.2–0.5 s later), or stay on the listener while the line is still being said, so it becomes voice-over.
2. **Length**: 0.8–2 s in shorts; a comic or emotional peak can hold 2–3 s with no music underneath, where the quiet makes it land harder (see [[silence-and-contrast]]).
3. **Contrast is stronger**: calm where panic is expected grips more than the expected reaction.
4. **Order in a reveal**: reaction first, then the thing, builds suspense (we see the face before we see what they see); the thing first, then the reaction, confirms the feeling.
5. **Small is good**: eyes widening a little, a breath in, a swallow read on a phone; overacting reads as fake.
6. **Land important lines on the listener's face** (an L cut, see [[j-and-l-cuts]]): the line becomes voice-over and the face shows what it means.

## Example: the comic three-beat
| Shot | Content | Length |
|---|---|---|
| 1 | A: "I sold your car." | 1.5 s |
| 2 | B's reaction: silent, staring at him, the music stops | 2.0 s |
| 3 | B: "…for how much?" | 1.2 s |

The laugh is on beat 3, but the silence of beat 2 is why it works.

## Generating reactions with AI
Generate dedicated "listening and reacting" clips for each character: one person, close, one clear emotion, a slow change, at the maximum length (10 s), so you can pick the best moment later. An example prompt:

"Close shot, a woman at a dining table listens to someone opposite; calm for the first 3 seconds, then her eyes slowly widen, lips part slightly, she holds her breath, says nothing; locked-off camera; warm indoor light"

Writing performance prompts is covered in [[performance-prompts]].

## Common mistakes
- A reaction after every line, chopping the rhythm to pieces.
- Reactions out of sync with the line, a frown arriving a second late.
- Meme-style exaggerated reactions in serious content.

## In 开拍
- Put a reaction in as its own segment after the line (`trans: "cut"`); to let the line carry on, place the reaction as a video overlay (`w: 1.0`, `pos: "center"`, `fade: 0`) while the sound stays with the speaking segment.
- To get a reaction close-up from a wider shot, make a cropped, enlarged copy with Bash (method in [[punch-in-zoom]]).
- Quiet under a reaction: `music` can only be ducked as a whole, not stopped midway; to really stop the music, split the song into two `sounds` entries with a gap for the 2-second reaction.
