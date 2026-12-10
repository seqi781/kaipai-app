---
id: montage
title: 蒙太奇
title_en: Montage
topic: edit
tags: [蒙太奇, 节奏, 音乐]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
蒙太奇（这里指段落蒙太奇）：用一串短镜头，通常配着音乐，把很长的时间压缩成十几秒，或者堆出一种情绪、一个结论，比如一段练习、旅行的一天、一样东西从无到有、一段感情。

## 什么时候用
- 过程和进步：学一项技能、做一件东西、装修。
- 丰富：一个产品的十种用法、一座城市的很多角落。
- 高潮前蓄力，或者结尾回顾。
- 不用：观众要看清每一步细节时（那是教程，见 [[tutorial-howto]]）；没有主线时，蒙太奇只会变成幻灯片。

## 怎么做
1. **一个在推进的变量**：每个镜头都让某样东西往前走一点，技术变好、太阳落下、箱子装满、地图上的线变长。没有它，就只是一堆好看的镜头。
2. **统一的东西**：一条连续的音乐；同一种调色和风格（见 [[style-consistency]]）；开头和结尾用同一个机位或构图，首尾呼应。
3. **节奏递进**：开头稍慢；中段每个镜头 1.2~2.5 秒；高潮 0.4~1 秒；最后的结果镜头停 2~4 秒。剪点落在节拍或小节上（见 [[cut-to-the-beat]]）。
4. **变化**：景别交替（全景、中景、特写），运动方向有变化，不要连着两个静止镜头，每个镜头里都要有东西在动。
5. **三段**：起点（从哪里开始）→ 过程（尝试、变化、多样）→ 到达（结果），结果停得最久。
6. 一段蒙太奇在短视频里一般 8~20 秒；更长就要加新元素（文字、口播、音乐换段）。

## 例子：「咖啡店的一天」，15 秒，音乐 120 BPM（1 拍 0.5 秒，1 小节 2 秒）
| 镜头 | 内容 | 景别 | 时长（秒） |
|---|---|---|---|
| 1 | 清晨拉起卷帘门 | 全景 | 2.0 |
| 2~4 | 磨豆、拉花、第一位客人 | 特写、特写、中景 | 各 1.0 |
| 5~8 | 排队、点单、递杯、笑脸 | 混合 | 各 0.5 |
| 9 | 午后阳光里的空座位 | 全景 | 2.0 |
| 10~13 | 擦桌子、数零钱、关咖啡机、摘围裙 | 特写 | 各 1.0 |
| 14 | 门口的灯熄灭，和镜头 1 同一机位 | 全景 | 2.0 |

5~8 这四个一拍一换的镜头是最忙的午市；第 9 个慢下来喘口气；第 14 个和第 1 个呼应。

## 常见错误
- 没有推进的变量，镜头顺序随便换都一样。
- 每个镜头一样长，和音乐没关系。
- 镜头之间加各种转场。蒙太奇用硬切，只有梦幻、慢节奏的蒙太奇才用叠化。
- 带歌词的歌压在口播下面。

## 在开拍里
- `ai_videos` 一次最多生成 12 条片段，正好够一段蒙太奇；每条提示词写同一句风格和光线描述。
- 每条片段通常只用 1~2 秒，用 `in` 挑动作最多的那一截；照片用 `move` 轮流 `"in"`、`"out"`、`"left"`、`"right"`，让静图也动起来（见 [[photo-slideshow]]）。
- 一首 `music`，原声 `keep_audio` 设 0~0.2；每段 `dur` 按节拍算（算法见 [[cut-to-the-beat]]）。
- 旅行类蒙太奇的具体做法见 [[travel-video]]。

<!-- en -->
A montage (here: a montage sequence) is a run of short shots, usually over music, that compresses a long stretch of time into a dozen seconds or builds up a feeling or a conclusion: a training period, a day of travel, something being made from nothing, a relationship.

## When to use it
- Process and progress: learning a skill, building something, renovating.
- Variety: ten uses of a product, many corners of one city.
- Building energy before a climax, or a recap at the end.
- Not when viewers need to see each step in detail (that's a tutorial, see [[tutorial-howto]]), and not without a through-line, or the montage becomes a slideshow.

## How
1. **One variable that advances**: every shot moves something a little further: the skill improves, the sun goes down, the box fills up, the line on the map grows. Without it you only have a pile of nice shots.
2. **Something that unifies**: one continuous piece of music; one grade and style (see [[style-consistency]]); the same camera position or composition at the start and the end, so the montage closes like a bracket.
3. **Accelerate**: start a little slower; 1.2–2.5 s per shot in the middle; 0.4–1 s at the peak; hold the final result for 2–4 s. Cut on beats or bar lines (see [[cut-to-the-beat]]).
4. **Vary**: alternate shot sizes (wide, medium, close-up) and the direction of movement, never put two static shots in a row, and keep something moving in every shot.
5. **Three phases**: the starting point → the process (attempts, changes, variety) → the arrival (the result), with the result held longest.
6. A montage in a short usually runs 8–20 seconds; longer than that, bring in something new (text, a voice-over, a change in the music).

## Example: "A day at the coffee shop", 15 s, music at 120 BPM (beat 0.5 s, bar 2 s)
| Shot | Content | Size | Seconds |
|---|---|---|---|
| 1 | Shutter rolls up at dawn | Wide | 2.0 |
| 2–4 | Grinding, latte art, first customer | Close-up, close-up, medium | 1.0 each |
| 5–8 | Queue, ordering, handing over a cup, a smile | Mixed | 0.5 each |
| 9 | An empty seat in afternoon sun | Wide | 2.0 |
| 10–13 | Wiping tables, counting change, switching off the machine, apron off | Close-ups | 1.0 each |
| 14 | The light over the door goes out, same camera position as shot 1 | Wide | 2.0 |

Shots 5–8, one beat each, are the lunch rush; shot 9 slows down for a breath; shot 14 echoes shot 1.

## Common mistakes
- No advancing variable: the shots could be shuffled and nothing would change.
- Every shot the same length, unrelated to the music.
- Transitions between montage shots. Use hard cuts; dissolves only for dreamy, slow montages.
- A song with lyrics under a voice-over.

## In 开拍
- `ai_videos` generates up to 12 clips at once, enough for one montage; put the same style and lighting sentence in every prompt.
- Usually use only 1–2 s of each clip, choosing the busiest stretch with `in`; give photos alternating `move` values (`"in"`, `"out"`, `"left"`, `"right"`) so the stills move (see [[photo-slideshow]]).
- One song in `music`, the clips' own sound at `keep_audio` 0–0.2, and each segment's `dur` computed from the beat (method in [[cut-to-the-beat]]).
- Travel montages in particular: see [[travel-video]].
