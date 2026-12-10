---
id: sound-effects
title: 音效
title_en: Sound effects
topic: sound
tags: [音效, 混音, 节奏]
sources: [kurbaitaev/ghost-editor, nateherkai/herk-edit-kit, OpenMontageInc/OpenMontage, appariciojunior/video-editor-skills, Moessif/code-video-showcase, digitalsamba/agent-video-toolkit]
---
音效是剪辑时加上的短声音（呼声、弹出、重击、点击、上升音），让动作有分量、让节奏更清楚、把视线引到该看的地方。克制的音效让片子显得精致；太多就显得廉价。

## 什么时候用
- 看得见的动作：镜头快速移动、东西落下、文字弹出。
- 转场、揭晓、界面演示、喜剧的点。
- 一条片子用一套风格统一的音效。
- 不用：每个剪点都加（好的短视频大部分剪点是「干」的）；严肃、动情的话下面；高端品牌内容里的卡通音效。

## 常用音效（音量相对人声，经验值）
| 音效 | 用在哪 | 长度 | 音量 |
|---|---|---|---|
| 呼声 whoosh | 快速移动、甩镜、转场 | 0.3~0.5 秒 | −12 ~ −18 dB |
| 弹出 pop | 元素、文字弹出 | 0.2 秒以内 | −12 ~ −15 dB |
| 点击 click | 界面操作、打字 | 0.1 秒以内 | −15 ~ −20 dB |
| 重击 hit | 落地、标题砸下、揭晓 | 0.3 秒以内加尾音 | −6 ~ −12 dB |
| 上升音 riser | 揭晓前的铺垫，结束在揭晓上 | 1~3 秒 | −12 ~ −18 dB |
| 叮 ding | 正确、重点 | 0.2~0.8 秒 | −12 ~ −18 dB，一条片子最多 3 次 |
| 梗音效 | 喜剧 | — | 每分钟最多 1~3 个，放在停顿里，不压在说话上 |

## 规则
1. **对准**：音效的起音（听到的那一下）落在画面发生的那一帧，误差 2 帧以内。呼声提前 10~150 毫秒开始，在画面变化最大的地方最响。
2. **对准文件里的「那一下」，不是文件开头**：很多音效文件开头有空白或铺垫，先找到重音在文件里的位置。
3. **密度**：一分钟 6~12 个轻音效是常见的精致程度；每刀一个「嗖」很快就腻。
4. **换着用**：重复出现的事件不要每次同一个文件，准备 2~3 个变体轮流用。
5. **叠出分量**：一记重击 = 低频的闷响 + 中频的「啪」+ 高频的瞬态，整体仍然要短。
6. **压在人声下面**：音效至少比人声低 6 dB，放在字与字之间，不要盖住字。
7. **和画面同一个世界**：实拍配真实的拟音，动效配合成音、界面音；同一条片子一个家族（动效配音见 [[sound-for-motion]]）。

避免：激光枪、卡通弹簧、收银机、唱片刮擦，除非就是玩梗的风格。

## 例子
| 时间（秒） | 画面 | 音效 |
|---|---|---|
| 0.9 | 标题砸下 | 重击（低频 + 瞬态） |
| 3.4 | 甩镜换场 | 呼声，3.3 秒开始 |
| 6.0 | 弹出价格 | 弹出 |
| 8.2 | 打勾 | 叮（全片第 1 次） |

## 在开拍里
- 每个音效一条 `sounds`：`{"src": "media/sfx/hit.wav", "start": 0.9, "in": 0, "volume": 0.4, "why": "标题落地"}`。重音在文件里第 h 秒时，`start` = 画面时间 − h（`in` 为 0），或者 `in` = h − 0.05、`start` = 画面时间 − 0.05，把文件前面的空白剪掉。
- `volume` 是相对文件本身的音量，文件之间响度差很多，先测一下（方法见 [[loudness-targets]]）。以旁白 `volume` 1.0 为基准的起点：界面音 0.15~0.25，呼声 0.2~0.3，重击 0.3~0.5。
- 最多 30 条 `sounds`，和旁白共用。
- 注意：`music` 设了 `duck: true` 时，**每个音效也会让配乐压低**（启动 20 毫秒、恢复 0.5 秒），音效密的地方配乐会一抽一抽。音效多就关掉 `duck`，把配乐 `volume` 手动调低（见 [[ducking]]）。
- 找音效：Openverse 的 Freesound 结果，`https://api.openverse.org/v1/audio/?q=whoosh&source=freesound&license=cc0,by`，用 `web_download` 下载（CC BY 要署名）。生成的视频片段常带动作声（关门、倒水），片段文件本身就能当 `src`。
- 简单的界面音可以用 Bash 合成，例如弹出声：`mkdir -p media/sfx && ffmpeg -f lavfi -i "aevalsrc=exprs='sin(2*PI*t*(1400-6000*t))*exp(-45*t)':d=0.08:s=48000" media/sfx/pop.wav`。
- 生成视频时怎么写声音，见 [[sound-in-prompts]]；作为画面刺激的一种，见 [[pattern-interrupts]]。

<!-- en -->
Sound effects are short sounds added in the edit (whooshes, pops, hits, clicks, risers) that give actions weight, sharpen the rhythm and pull the eye to the right place. Restrained effects make a video feel produced; too many make it feel cheap.

## When to use them
- Visible actions: a fast camera move, something landing, text popping up.
- Transitions, reveals, UI demos, comic beats.
- One coherent family of effects per video.
- Not on every cut (good shorts leave most cuts dry), not under serious or emotional speech, and no cartoon sounds in premium brand content.

## Common effects (levels relative to the voice, rules of thumb)
| Effect | Use | Length | Level |
|---|---|---|---|
| Whoosh | Fast movement, whip pans, transitions | 0.3–0.5 s | −12 to −18 dB |
| Pop | Elements or words popping in | under 0.2 s | −12 to −15 dB |
| Click | UI actions, typing | under 0.1 s | −15 to −20 dB |
| Hit / impact | Landings, a title slamming down, reveals | under 0.3 s plus tail | −6 to −12 dB |
| Riser | Build-up ending on the reveal | 1–3 s | −12 to −18 dB |
| Ding | Correct, key point | 0.2–0.8 s | −12 to −18 dB, 3 per video at most |
| Meme sounds | Comedy | — | 1–3 per minute at most, in pauses, never over speech |

## Rules
1. **Sync**: the effect's attack (the audible hit) lands on the frame where the thing happens, within 2 frames. A whoosh starts 10–150 ms early and peaks at the biggest visual change.
2. **Align the event inside the file, not the file's start**: many effect files begin with silence or a build; find where the hit sits in the file first.
3. **Density**: 6–12 subtle effects a minute is a typical "produced" level; a whoosh on every cut gets old fast.
4. **Vary them**: don't use one file for a repeated event; prepare 2–3 variants and rotate them.
5. **Layer for weight**: a hit = a low thump + a mid crack + a high transient, still short overall.
6. **Stay under the voice**: effects at least 6 dB below the voice, placed between words, never covering them.
7. **Match the world**: realistic foley for live footage, synthetic and UI sounds for motion graphics, one family per video (sound for motion graphics in [[sound-for-motion]]).

Avoid laser zaps, cartoon boings, cash registers and record scratches unless the meme style is the point.

## Example
| Time (s) | Picture | Effect |
|---|---|---|
| 0.9 | Title slams down | Hit (low thump + transient) |
| 3.4 | Whip pan to a new place | Whoosh starting at 3.3 |
| 6.0 | Price pops up | Pop |
| 8.2 | Check mark | Ding (first of the video) |

## In 开拍
- One `sounds` entry per effect: `{"src": "media/sfx/hit.wav", "start": 0.9, "in": 0, "volume": 0.4, "why": "title lands"}`. If the hit sits h seconds into the file, set `start` = picture time − h (with `in` 0), or `in` = h − 0.05 and `start` = picture time − 0.05 to trim the file's lead-in.
- `volume` is relative to the file's own level, and files differ a lot, so measure them first (method in [[loudness-targets]]). Starting points with the voice-over at `volume` 1.0: UI sounds 0.15–0.25, whooshes 0.2–0.3, hits 0.3–0.5.
- At most 30 `sounds`, shared with the voice-over.
- Note: with `duck: true` on `music`, **every effect also makes the music dip** (20 ms attack, 0.5 s release), so the music pumps where effects are dense. With many effects, turn `duck` off and set the music's `volume` lower by hand (see [[ducking]]).
- Finding effects: Openverse's Freesound results, `https://api.openverse.org/v1/audio/?q=whoosh&source=freesound&license=cc0,by`, downloaded with `web_download` (credit CC BY). Generated video clips often come with action sounds (a door, pouring water), and the clip file itself can be the `src`.
- Simple UI sounds can be synthesised with Bash, e.g. a pop: `mkdir -p media/sfx && ffmpeg -f lavfi -i "aevalsrc=exprs='sin(2*PI*t*(1400-6000*t))*exp(-45*t)':d=0.08:s=48000" media/sfx/pop.wav`.
- Writing sound into video prompts: [[sound-in-prompts]]; effects as one kind of pattern interrupt: [[pattern-interrupts]].
