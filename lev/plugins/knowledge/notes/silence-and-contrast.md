---
id: silence-and-contrast
title: 静音与反差
title_en: Silence and contrast
topic: sound
tags: [静音, 反差, 节奏]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
静音与反差：把声音拿掉，比如音乐突然停、只剩一点环境声，接下来那一下就更重。响和静、满和空的反差，才让重要的时刻显得大；从头到尾铺满的声音会变成墙纸。

## 什么时候用
- 揭晓、包袱、关键一句、drop 之前。
- 一个情绪很重的反应镜头下面（见 [[reaction-shots]]）。
- 故事转折的地方。
- 喜剧里尴尬的停顿。
- 不要常用：一条短视频一两次就够；不要长时间纯数字静音（像坏了）；超过 2 秒的完全静音，观众会以为声音出了问题。

## 静多久（经验值）
| 时长 | 效果 |
|---|---|
| 4~12 帧（0.13~0.4 秒） | 标点：顿一下，有节奏感 |
| 0.5~1 秒 | 冲击：后面那一下更重 |
| 1~2 秒 | 沉重、尴尬、悬念 |
| 超过 2 秒的完全静音 | 像出了故障；要留环境声或房间底噪 |

## 怎么做
1. **揭晓前抽空**：在关键句或揭晓前 0.5~1 秒把音乐停掉，揭晓时让一记重音或副歌、drop 回来。
2. **留一层底**：「静」的时候留着房间底噪或环境声，比原来的音乐低约 15 dB，听起来是「安静了」，而不是「断了」（见 [[ambience-and-room-tone]]）。
3. **整条片子的起伏**：安静开头 → 铺垫 → 顶点 → 静 → 释放。响之前先静，密之前先疏。
4. **配上画面**：静的那一拍通常是一个停住的镜头，比如反应、慢推。
5. **大的静一条片子一次**；0.2~0.4 秒的小停顿可以多次用。
6. **静里的一点声音**：一声呼吸、一下点击、一个单音，会让紧张感更强。

## 例子
| 时间（秒） | 画面 | 声音 |
|---|---|---|
| 0~12.0 | 准备、尝试（快剪） | 音乐 + 音效 |
| 12.0 | 按下按钮 | 音乐突然停 |
| 12.0~12.8 | 特写：等结果 | 只有房间底噪 + 一声呼吸 |
| 12.8 | 结果揭晓 | 重击 + 音乐从副歌进 |

## 在开拍里
- `music` 是连续播放的（只在头尾淡入淡出），`duck` 也只是压低约 13 dB，做不出真正的抽空。要抽空，就不用 `music`，把歌拆成两条 `sounds`，中间留出空档：
  `{"src": "media/song.mp3", "in": 0, "start": 0, "dur": 12.0}` 和 `{"src": "media/song.mp3", "in": 28.4, "start": 12.8}`（第二条从副歌开始，接到片尾）。每条头尾只淡 0.05 秒。注意：放在 `sounds` 里的歌不会给人声让路，有旁白时把它的 `volume` 手动调低（见 [[ducking]]）。
- 揭晓的重击是另一条 `sounds`，`start` 12.8。
- 静的时候留底：`keep_audio` 0.1~0.2 保留片段的环境声，或者加一条环境声。
- 口播里的停顿：`talk_cut` 会把 0.5 秒以上的停顿剪掉。想留住包袱前的那一顿，就在 `talk_cut` 之后把包袱前那一段的 `dur` 加长 0.4~0.6 秒，多出来的就是原素材里的停顿；之后的 `sounds` 和叠加层按成片时间放，要一起往后挪同样的秒数。
- 喜剧的节奏见 [[comedy-skit]]；揭晓本身怎么设计见 [[payoff-and-twist]]。

<!-- en -->
Silence and contrast: take the sound away, with the music suddenly stopping and only a little ambience left, and the next moment hits harder. Contrast between loud and quiet, full and empty, is what makes important moments feel big; sound laid wall to wall from start to finish becomes wallpaper.

## When to use it
- Before a reveal, a punchline, the key line, a drop.
- Under a heavy emotional reaction shot (see [[reaction-shots]]).
- At a turn in the story.
- For an awkward pause in comedy.
- Not often: once or twice in a short is enough; no long stretches of pure digital silence (it sounds broken); past 2 seconds of total silence, viewers think the audio has failed.

## How long (rules of thumb)
| Length | Effect |
|---|---|
| 4–12 frames (0.13–0.4 s) | Punctuation: a hitch, a sense of rhythm |
| 0.5–1 s | Impact: the next moment lands harder |
| 1–2 s | Weight, awkwardness, suspense |
| Total silence over 2 s | Sounds like a fault; keep ambience or room tone |

## How
1. **Drop out before the reveal**: stop the music 0.5–1 s before the key line or reveal, and bring back a hit, the chorus or the drop on the reveal itself.
2. **Keep a floor**: during the "silence" keep room tone or ambience about 15 dB below where the music was, so it sounds like quiet, not a dropout (see [[ambience-and-room-tone]]).
3. **The whole video's contour**: quiet start → build → peak → silence → release. Quiet before loud, sparse before dense.
4. **Pair it with the picture**: the silent beat is usually a held shot, such as a reaction or a slow push.
5. **One big silence per video**; small 0.2–0.4 s pauses can repeat.
6. **One small sound inside the silence**: a breath, a click, a single note raises the tension.

## Example
| Time (s) | Picture | Sound |
|---|---|---|
| 0–12.0 | Preparation, attempts (fast cuts) | Music + effects |
| 12.0 | The button is pressed | The music stops dead |
| 12.0–12.8 | Close-up: waiting | Only room tone + a breath |
| 12.8 | The result | A hit + the music returns at the chorus |

## In 开拍
- `music` plays continuously (it only fades at the start and the end), and `duck` only dips it by about 13 dB, so neither gives a real drop-out. For one, don't use `music`; split the song into two `sounds` entries with a gap:
  `{"src": "media/song.mp3", "in": 0, "start": 0, "dur": 12.0}` and `{"src": "media/song.mp3", "in": 28.4, "start": 12.8}` (the second starts at the chorus and runs to the end of the video). Each has only 0.05 s fades. Note that a song in `sounds` doesn't make way for a voice; with narration, lower its `volume` by hand (see [[ducking]]).
- The hit on the reveal is another `sounds` entry with `start` 12.8.
- Keep a floor during the silence: `keep_audio` 0.1–0.2 keeps the clips' ambience, or add an ambience entry.
- Pauses in a talking head: `talk_cut` removes pauses of 0.5 s or more. To keep the beat before a punchline, lengthen the `dur` of the segment before the punchline by 0.4–0.6 s after `talk_cut`; the added time is the pause in the original footage; `sounds` and overlays after it sit on the video's timeline, so move them later by the same amount.
- Comic timing: [[comedy-skit]]; designing the reveal itself: [[payoff-and-twist]].
