---
id: sound-overview
title: 声音与音乐总览
title_en: "Sound & music: overview"
topic: sound
tags: [声音, 音乐, 总览]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
声音是视频的一半。画面一般，观众还能忍；声音差（听不清、忽大忽小、刺耳），观众马上走。声音还告诉观众该怎么感受、该往哪里看。一条片子的声音按重要性分层：人声（口播、旁白、对白）第一，然后是音乐、音效、环境声；最后整体混在一起，统一响度。

## 各层的大致音量（以人声为 0 dB，经验值）
| 层 | 相对人声 |
|---|---|
| 人声 | 0 dB（基准） |
| 音乐，有人在说话时 | −15 ~ −20 dB |
| 音乐，没人说话时 | −6 ~ −10 dB |
| 音效 | −6 ~ −16 dB |
| 环境声 | −18 ~ −28 dB |
| 房间底噪 | −30 ~ −40 dB |

## 在开拍里
- 片段原声：`keep_audio`（0~1，整条片子一个值）。
- `sounds`：旁白、音效、环境声、第二首歌，按成片时间放，最多 30 条。
- `music`：一首歌，太短会循环，头尾自动淡入淡出，`duck: true` 时给其他声音让路。
- 视频叠加层的 `volume`：叠加视频自己的声音（默认静音）。
- 出片时整体统一到 −14 LUFS、真峰值 −1.5 dBTP；你只需要调好各层之间的比例。

## 按这个顺序读
1. [[choosing-music]]：按情绪、速度、能量曲线和版权选配乐。
2. [[beats-and-bpm]]：BPM 换算成秒和帧，怎么测节拍。
3. [[music-structure-editing]]：按前奏、主歌、副歌、drop 截取和收尾。
4. [[ducking]]：有人说话时配乐让路，压多少。
5. [[loudness-targets]]：各平台的响度标准，`volume` 和 dB 怎么换算。
6. [[voiceover-production]]：选声音、生成旁白、停顿和语速。
7. [[sound-effects]]：呼声、弹出、重击、上升音，放在哪、放多响。
8. [[sound-for-motion]]：给动效的关键帧配音效。
9. [[ambience-and-room-tone]]：环境声和房间底噪，把镜头缝在一起。
10. [[silence-and-contrast]]：静音和反差，让重点更重。
11. [[trending-sounds]]：平台热门音频怎么用、版权怎么办。

另见：生成视频时怎么写声音（[[sound-in-prompts]]），旁白怎么写（[[voiceover-writing]]），画面怎么卡点（[[cut-to-the-beat]]）。

<!-- en -->
Sound is half the video. Viewers put up with average pictures; with bad sound (hard to hear, jumping in level, harsh) they leave at once. Sound also tells viewers how to feel and where to look. A video's sound comes in layers by importance: the voice (talking head, narration, dialogue) first, then music, sound effects and ambience; finally everything is mixed and brought to one loudness.

## Rough levels per layer (voice = 0 dB, rules of thumb)
| Layer | Relative to the voice |
|---|---|
| Voice | 0 dB (reference) |
| Music while someone talks | −15 to −20 dB |
| Music with nobody talking | −6 to −10 dB |
| Sound effects | −6 to −16 dB |
| Ambience | −18 to −28 dB |
| Room tone | −30 to −40 dB |

## In 开拍
- The clips' own sound: `keep_audio` (0–1, one value for the whole video).
- `sounds`: voice-over, sound effects, ambience, a second song, placed on the video's timeline; at most 30.
- `music`: one song that loops if too short, fades in and out automatically, and with `duck: true` makes way for other sounds.
- A video overlay's `volume`: the overlaid clip's own sound (silent by default).
- Export brings the whole mix to −14 LUFS with a −1.5 dBTP true peak; your job is only the balance between layers.

## Read in this order
1. [[choosing-music]]: choosing music by mood, tempo, energy curve and licence.
2. [[beats-and-bpm]]: turning BPM into seconds and frames, and measuring the beat.
3. [[music-structure-editing]]: cutting and ending on intros, verses, choruses and drops.
4. [[ducking]]: how far music dips while someone talks.
5. [[loudness-targets]]: platform loudness targets, converting between `volume` and dB.
6. [[voiceover-production]]: choosing a voice, generating narration, pauses and pace.
7. [[sound-effects]]: whooshes, pops, hits and risers, where and how loud.
8. [[sound-for-motion]]: sound for motion-graphics keyframes.
9. [[ambience-and-room-tone]]: ambience and room tone that stitch shots together.
10. [[silence-and-contrast]]: silence and contrast that make key moments hit.
11. [[trending-sounds]]: using platform trending audio and dealing with rights.

See also: writing sound into video prompts ([[sound-in-prompts]]), writing narration ([[voiceover-writing]]), cutting picture to the music ([[cut-to-the-beat]]).
