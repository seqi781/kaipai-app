---
id: pov-video
title: POV 视频
title_en: POV videos
topic: format
tags: [POV, 代入感, 情景]
sources: [vyralcontent/content-skills, wuwangzhang1216/DirectorSKILL]
---
POV 视频用画面上的一句「POV：你是……」把观众放进一个角色里，表演的人演「另一边」。它短、好拍、容易引起共鸣，评论区常常是「这就是我」。

## 两种 POV
- **对镜表演式**（最常见）：镜头就是「你」，表演者看着镜头对你说话、对你做出反应。
- **第一人称式**：镜头就是「你的眼睛」，画面里能看到你的手，机位在眼睛的高度，晃动像头在转（见 [[pov-shot]]）。

## 前提怎么写
- 具体的角色 + 具体的情境：「POV：你第一次带对象回家，你妈已经在门口等了」比「POV：见家长」强得多（见 [[specificity]]）。
- 一句话，最好 15 个字以内，第一帧就出现，一直留在屏幕上。
- 前提里藏着冲突或尴尬：观众一读就预感要发生什么。
- 面向一个群体的共同经历：上班族、学生、当妈的、养猫的。

## 结构（10~25 秒）
| 秒 | 内容 |
|---|---|
| 0~1 | 前提文字上屏，表演者已经在动作中 |
| 1~8 | 交代场景：第一句台词或第一个反应 |
| 8~18 | 升级：2~3 个越来越夸张（或越来越真实）的节拍 |
| 最后 2~5 秒 | 转折：一个让人会心一笑的结尾，或者能接回开头的循环 |

## 表演、镜头和声音
- 表演要小：微表情和停顿，给「你」留出回答的空当；太夸张就变成小品了，那是 [[comedy-skit]]。
- 对镜式：机位和眼睛平齐，轻微手持；第一人称式：手入画，动作要慢一点，不然看着晕。
- 声音：热门音频或自己的台词；台词要加字幕，静音看的人也能懂。

## 常见错误
- 前提太泛（「POV：你在上学」），没有冲突。
- 文字太长、出来太晚，或者被平台按钮挡住（见 [[safe-zones]]）。
- 没有转折，演完就停。
- 第一人称镜头晃得厉害。

## 在开拍里
- 用户的素材：前提写成叠加层 `{"kind": "text", "text": "POV：……", "start": 0, "dur": 片长, "style": "title", "x": 0.5, "y": 0.25}` 一直留着（画面上部四分之一处，避开平台顶部和底部的按钮）；台词 `transcribe` 后 `captions: "auto"`、`caption_pos: "lower"`，和前提文字错开。
- 第一个片段 `dur` 1~2 秒，直接从动作中开始。
- 生成第一人称 POV：先用 `ai_image` 出一张「从观众眼睛看出去」的首帧（能看见自己的手），再放进 `ai_video` 的 `images`；这样观众本人不会出现在画面里。提示词写清楚手在做什么、对面的人做什么。
- 生成对镜式 POV：人物看着镜头说话，台词写进提示词（见 [[dialogue-and-lipsync]]），风格像手机自拍（见 [[ugc-style-ai]]）。
- 结尾设计成循环，见 [[loop-endings]]。

<!-- en -->
A POV video puts the viewer in a role with one line on screen ("POV: you're…"), and the performer plays the other side. It is short, easy to shoot and very relatable; the comments are often "this is literally me".

## Two kinds of POV
- **Acted to camera** (the most common): the lens is "you"; the performer looks into it, talks to you and reacts to you.
- **First-person camera**: the lens is your eyes; your hands are in the frame, the camera sits at eye height and moves like a turning head (see [[pov-shot]]).

## Writing the premise
- A specific role plus a specific situation: "POV: you bring your partner home for the first time and your mum is already waiting at the door" beats "POV: meeting the parents" (see [[specificity]]).
- One line, ideally under about ten words, on screen from the first frame and staying there.
- Hide a conflict or an awkwardness in it: reading it, viewers already sense what's coming.
- Aim at a shared experience of a group: office workers, students, parents, cat owners.

## Structure (10–25 s)
| Seconds | What |
|---|---|
| 0–1 | The premise on screen, the performer already in motion |
| 1–8 | Set the scene: the first line or the first reaction |
| 8–18 | Escalate: 2–3 beats, each more absurd (or more true to life) |
| Last 2–5 s | The turn: an ending that makes people smile in recognition, or a loop back to the start |

## Acting, camera and sound
- Act small: micro-expressions and pauses that leave room for "your" answer; go big and it becomes a sketch, which is a [[comedy-skit]].
- Acted to camera: lens at eye level, slight handheld; first person: hands in frame, movements a bit slower or it gets dizzying.
- Sound: a trending audio or your own lines; caption the lines so sound-off viewers follow.

## Common mistakes
- A generic premise ("POV: you're at school") with no conflict.
- Text too long, too late, or under the app's buttons (see [[safe-zones]]).
- No turn: it just stops.
- A first-person camera that shakes too much.

## In 开拍
- The user's footage: put the premise in a text overlay `{"kind": "text", "text": "POV: …", "start": 0, "dur": <length>, "style": "title", "x": 0.5, "y": 0.25}` that stays for the whole video (a quarter of the way down, clear of the app's top bar and bottom buttons); `transcribe` the lines and use `captions: "auto"` with `caption_pos: "lower"`, clear of the premise.
- The first segment `dur` 1–2 s, starting mid-action.
- Generating first-person POV: make a starting frame with `ai_image` "seen from the viewer's eyes" (their own hands visible) and put it in `ai_video`'s `images`; that keeps the viewer out of the picture. Say in the prompt what the hands do and what the other person does.
- Generating acted-to-camera POV: the character speaks into the lens with the line written in the prompt (see [[dialogue-and-lipsync]]), styled like a phone selfie (see [[ugc-style-ai]]).
- Build the ending as a loop; see [[loop-endings]].
