---
id: travel-video
title: 旅行视频
title_en: Travel videos
topic: format
tags: [旅行, 风景, 攻略]
sources: [wuwangzhang1216/DirectorSKILL]
---
旅行视频里**地方是主角**。要么让人「想去」（氛围片），要么让人「知道怎么去」（攻略），要么跟着一个人去（旅行 Vlog）。先定是哪一种，三种的结构完全不同。

## 三种做法
| 类型 | 目标 | 结构 | 时长 |
|---|---|---|---|
| 氛围片 | 想去 | 最美的画面 → 节拍上的混剪 → 一个安静的收尾镜头 | 15~30 秒 |
| 攻略 | 会去 | 承诺（「3 天 2000 元玩遍……」）→ 按路线逐站：地名、花费、一条提示 → 总结卡（预算、季节、避坑）→ 收藏引导 | 30~90 秒 |
| 旅行 Vlog | 跟着去 | 见 [[vlog-day-in-life]]：一条线（一个目标、一个意外）串起行程 | 1~15 分钟 |

## 氛围片 15 秒怎么排
| 秒 | 内容 |
|---|---|
| 0~2 | 最震撼的一个镜头（航拍、日出、全景） |
| 2~10 | 6~8 个镜头卡在节拍上：远景、人、细节交替 |
| 10~13 | 一个「声音时刻」：音乐降下去，留海浪或街声 |
| 13~15 | 地名和一句话，最后的画面能接回开头 |

## 镜头怎么拍、怎么排
- **先交代、再进入**：远景定位置（[[establishing-shot]]），中景看人和街，近景看细节（招牌、食物、纹理）。
- **运动感**：走路跟拍、车窗外、缓慢推进或横移；一个镜头里有一种运动就够了（见 [[camera-movement]]）。
- **转场靠运动**：甩镜接甩镜（[[whip-pan]]），同方向的运动接在一起，遮挡物（人走过镜头前）切换。
- **节奏**：混剪里每镜 1~2 秒；值得看的风景给 3~5 秒；快慢交替，别一个速度到底。
- **人在画面里**：风景里放一个小小的人，才有尺度和代入感。

## 声音、文字和地图
- 环境声（海浪、市场、钟声）比音乐更能把人带到现场；音乐选和当地气质相符的。
- 地名、日期、花费用小标签，一站一个。攻略的数字要是真的，日期和价格注明是什么时候的。
- 地图：用用户的截图或真实地图图片叠上去；不要让模型生成地图，生成的地理和文字都是错的（见 [[no-text-in-generations]]）。

## 常见错误
- 全是空镜，没有人也没有细节。
- 攻略没有信息，只有画面。
- 每个地方都放一样长，重点不突出。
- 音乐太满，现场声全没了。
- 横拍素材直接塞进竖屏，主体被切掉。

## 在开拍里
- 素材多半是用户的：长视频看 `.lev/index/<文件>.json` 里的镜头切换时间和画面描述挑片段；照片给 `move`（全景用 `"left"`/`"right"` 横移）。
- 竖屏用横拍素材：`fit: "cover"` 加 `focus` 对准主体，或 `fit: "blur"` 保留整个画面。
- 走路、车窗等平淡段落 `speed` 1.5~2；`look` 整条统一（`"film"`、`"vivid"`）。
- 地名、花费用片段 `text` 配 `text_style: "label"`；攻略的总结用 Remotion 的 `key-points`。
- 缺航拍或远景时可以用 `ai_video` 生成意境镜头，但攻略里不能用生成的画面冒充真实景点；用了要说明。

<!-- en -->
In a travel video **the place is the hero**. Either it makes people want to go (a mood film), shows them how to go (a guide), or takes them along with a person (a travel vlog). Decide which first: the three are built completely differently.

## Three ways to make it
| Kind | Goal | Structure | Length |
|---|---|---|---|
| Mood film | Want to go | The most striking shot → a montage on the beat → one quiet closing shot | 15–30 s |
| Guide | Know how to go | Promise ("3 days in X for $300") → stop by stop: name, cost, one tip → summary card (budget, season, pitfalls) → "save this" | 30–90 s |
| Travel vlog | Go along | See [[vlog-day-in-life]]: one thread (a goal, a surprise) through the trip | 1–15 min |

## A 15-second mood film
| Seconds | What |
|---|---|
| 0–2 | The single most impressive shot (aerial, sunrise, panorama) |
| 2–10 | 6–8 shots on the beat, alternating wide, people and detail |
| 10–13 | A "sound moment": the music dips, waves or street sound come up |
| 13–15 | The place name and one line; the last frame can loop into the first |

## Shooting and ordering shots
- **Establish, then go in**: a wide for location ([[establishing-shot]]), mediums for people and streets, close-ups for details (signs, food, textures).
- **Motion**: walking follow shots, views from a train window, slow push-ins or slides; one kind of movement per shot is enough (see [[camera-movement]]).
- **Transitions through motion**: whip into whip ([[whip-pan]]), movements in the same direction cut together, a passer-by wiping the lens.
- **Pacing**: 1–2 s per shot in montages; 3–5 s for a view worth looking at; alternate fast and slow rather than one speed throughout.
- **A person in the frame**: a small figure in the landscape gives scale and lets viewers imagine being there.

## Sound, text and maps
- Ambience (waves, a market, bells) takes people there better than music; pick music that matches the place.
- Place names, dates and costs as small labels, one per stop. A guide's numbers must be real, with prices and dates marked as of when.
- Maps: lay the user's screenshot or a real map image over the picture; don't have the model generate a map: its geography and lettering will be wrong (see [[no-text-in-generations]]).

## Common mistakes
- Only empty scenery: no people, no details.
- A guide with pictures but no information.
- Every place gets the same time, so nothing stands out.
- Wall-to-wall music, no natural sound left.
- Horizontal footage dropped into a vertical frame with the subject cut off.

## In 开拍
- The footage is usually the user's: for long clips use the shot-change times and frame descriptions in `.lev/index/<file>.json` to pick moments; photos get a `move` (`"left"`/`"right"` slides for panoramas).
- Horizontal footage in a vertical video: `fit: "cover"` with `focus` on the subject, or `fit: "blur"` to keep the whole picture.
- Walking and train-window stretches at `speed` 1.5–2; one `look` for the whole video (`"film"`, `"vivid"`).
- Names and costs as segment `text` with `text_style: "label"`; a guide's summary as Remotion's `key-points`.
- When aerials or wides are missing, `ai_video` can make a mood shot, but a guide must never pass generated scenery off as the real place; say when a shot is generated.
