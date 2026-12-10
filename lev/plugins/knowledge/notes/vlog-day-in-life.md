---
id: vlog-day-in-life
title: Vlog 与「一天」
title_en: Vlogs and day-in-the-life
topic: format
tags: [Vlog, 生活记录, 环境声]
sources: [AgriciDaniel/claude-youtube, vyralcontent/content-skills, ai-boost/awesome-image-video-prompts]
---
Vlog 卖的是**人和氛围**：观众回来看的是这个人怎么过日子。所以它靠的是关系，不是信息。但「记录了很多事」不等于好看，Vlog 需要一条线把一天串起来。

## 什么时候用
- 人设账号、学生和上班族的日常、搬家、备考、旅行日、工作幕后。
- 素材很多但没有主题时，先定一条线：今天要完成的一件事、一个问题、一种情绪（见 [[open-loops]]）。

## 结构
| 长度 | 做法 |
|---|---|
| 15 秒 | 8~12 个镜头，每个 1~1.5 秒卡在节拍上，一行字定主题（「独居第 100 天」），每段配个小时间戳 |
| 30~60 秒「一天」 | 0~3 秒：这一天最有意思的瞬间，或一句前提（「辞职后的第一个周一」）；之后按时间推进，每个时段 3~6 秒、1~3 个镜头；中间一个小起伏；最后一句感受或一个回环 |
| 8~20 分钟长 Vlog（B 站、YouTube） | 从事情中间开场，前 15 秒交代这一集的目标或悬念；分章节；每隔几分钟重新抛个钩子；结尾回到开头的目标 |

起床闹钟、拉窗帘是最常见的开头，平淡；除非这一天的看点就在早上，否则从最好看的那一刻开始，再倒回去讲。

## 要哪些镜头
- 环境镜头交代地点和时间（窗外光、街道），见 [[establishing-shot]]。
- 手和动作：冲咖啡、打字、做饭，特写比全景更有生活感。
- 对着镜头说几句：这是 Vlog 和氛围片的区别，观众要见到人。
- 转场用动作：开门、走路、上车，见 [[cut-on-action]]。
- 同一件事拍「远、中、近」三个景别，剪的时候才有得换。

## 声音
- 环境声是一半的真实感：水壶、键盘、雨声、街上的人声（见 [[ambience-and-room-tone]]）。音乐整体压低，关键时刻干脆停掉音乐，只留现场声。
- 说话部分配乐自动让路（见 [[ducking]]）；旁白和对镜说话别混在一句里。
- 音乐决定整条的情绪：一条 Vlog 一种风格，别中途换三首风格不同的歌。

## 文字和调色
- 时间戳（07:40）、地点、小标签用小字，统一放在一个角落。
- 统一的调色就是账号的辨识度（见 [[color-continuity]]）：选一个就一直用。

## 常见错误
- 没有主线，像流水账。
- 无聊的部分（排队、通勤）实时播。
- 音乐盖住所有现场声。
- 所有镜头一样长，节奏平。
- 每集的调色、字幕样式都不一样。

## 在开拍里
- 素材是用户拍的：先读 `.lev/media.md` 挑出动作、表情、环境三类镜头；对镜说话的部分 `transcribe` 后用 `talk_cut`。
- 只要现场声的片段 `keep_audio` 设 0.2~0.4（算背景声，配乐不让路）；说话的片段设 1（配乐自动压低、`captions: "auto"` 才会给它出字幕）。
- 时间戳用片段 `text` 配 `text_style: "label"`；整条片子 `look: "film"` 或 `"warm"`，以后每集用同一个。
- 等待、通勤用 `speed` 2~4 一带而过；照片给 `move`。
- AI 生成的「生活片段」要像手机随手拍：手持、自然光、不完美（见 [[ugc-style-ai]]），而且要让用户知道这是生成的；虚拟人物账号先固定人物形象（见 [[character-consistency]]）。

<!-- en -->
A vlog sells **a person and a mood**: viewers come back to see how this person lives. It runs on a relationship, not on information. But "lots of things happened" isn't enough: a vlog needs a thread that strings the day together.

## When to use it
- Personality accounts, student and office-worker routines, moving house, exam prep, travel days, behind the scenes at work.
- When there's lots of footage and no theme, pick a thread first: one thing to get done today, one question, one feeling (see [[open-loops]]).

## Structure
| Length | How |
|---|---|
| 15 s | 8–12 shots of 1–1.5 s on the beat, one line of text sets the theme ("Day 100 living alone"), small time stamps |
| 30–60 s day-in-the-life | 0–3 s: the best moment of the day, or a premise ("First Monday after quitting"); then move through the day, 3–6 s and 1–3 shots per part of the day; one small rise in the middle; end on a feeling or a loop |
| 8–20 min vlog (YouTube, Bilibili) | Open in the middle of the action; the first 15 s state the episode's goal or question; chapters; a fresh hook every few minutes; end by returning to the goal |

The alarm clock and curtains opening are the most common opening and the flattest. Unless the day's highlight really is in the morning, start from the best moment and go back.

## The shots it needs
- Establishing shots for place and time (window light, the street); see [[establishing-shot]].
- Hands and actions: making coffee, typing, cooking; close-ups feel more lived-in than wides.
- A few lines to camera: that is what separates a vlog from a mood film; viewers need to see the person.
- Transitions through movement: opening a door, walking, getting in a car; see [[cut-on-action]].
- Shoot each activity wide, medium and close so the edit has something to change to.

## Sound
- Ambience is half the realism: the kettle, the keyboard, rain, voices in the street (see [[ambience-and-room-tone]]). Keep music low overall, and at key moments drop it and let the natural sound play.
- Music ducks under speech (see [[ducking]]); don't mix voice-over and talking to camera in one sentence.
- The music sets the mood of the whole piece: one style per vlog, not three songs that don't belong together.

## Text and colour
- Time stamps (07:40), places and small labels in small type, always in the same corner.
- A consistent grade is the account's signature (see [[color-continuity]]): pick one and keep it.

## Common mistakes
- No thread; it plays like a diary of chores.
- Boring parts (queues, commutes) in real time.
- Music burying every natural sound.
- Every shot the same length, so the rhythm is flat.
- A different grade and caption style every episode.

## In 开拍
- The footage is the user's: read `.lev/media.md` and pick action, face and place shots; `transcribe` the to-camera parts and tighten them with `talk_cut`.
- Segments kept only for their natural sound get `keep_audio` 0.2–0.4 (background, so the music doesn't duck); talking segments get 1 (the music ducks and `captions: "auto"` captions them).
- Time stamps as segment `text` with `text_style: "label"`; the whole cut `look: "film"` or `"warm"`, the same one every episode.
- Waits and commutes pass quickly at `speed` 2–4; photos get a `move`.
- Generated "everyday" shots should look like a phone in someone's hand: handheld, natural light, imperfect (see [[ugc-style-ai]]), and the user should know they are generated; for a virtual-character account, lock the character's look first (see [[character-consistency]]).
