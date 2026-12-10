---
id: loudness-targets
title: 响度标准
title_en: Loudness targets
topic: sound
tags: [响度, LUFS, 混音]
sources: [OpenMontageInc/OpenMontage, kajisho5/ffmpeg-skill, nateherkai/herk-edit-kit, kurbaitaev/ghost-editor, appariciojunior/video-editor-skills]
---
响度（LUFS，一段时间里平均听起来有多响）和真峰值（dBTP，波形最高的那一点）决定了一条视频在信息流里听起来和别人一样响、又不破音。平台会把响度统一，做得更响不会占便宜；但太小显得没劲，峰值太高会在转码后爆音。

## 目标值（2026 年的情况，经验值）
| 用途 | 整体响度 | 真峰值 |
|---|---|---|
| TikTok、Reels、Shorts、YouTube | −14 LUFS | −1 ~ −1.5 dBTP |
| 抖音、小红书、B 站、视频号 | 没有公开的统一标准，按 −14 LUFS 做是常见做法 | −1 dBTP 以下 |
| 播客、纯人声 | −16 LUFS（Apple 播客的建议值） | −1 dBTP |
| 广播电视（EBU R128） | −23 LUFS | −1 dBTP |

## 规则
1. **先调比例，最后统一一次**：以人声为基准排好各层（见 [[sound-overview]] 的表），最后把整个混音拉到目标值。不要把每个文件分别标准化到 −14，环境声被拉到 −14 就成了噪音。
2. **测最终的成片文件**：编码成 AAC 后峰值会变一点，以导出后的文件为准。
3. **动态范围别太大**：手机常在嘈杂环境里外放，响度范围（LRA）在 11 LU 以内比较稳，轻的地方别轻到听不见。
4. **看真峰值，不只看 LUFS**：−14 LUFS 但峰值过了 −1 dBTP，转码后会破音。
5. **几乎无声的文件不要往上拉**：底噪会跟着放大成「沙沙」声。
6. **最后一个字别被淡出吃掉**：结尾的淡出从最后一个字的尾音之后开始。

## 在开拍里
- 出片（小样和成片）时开拍自动把整个混音统一到 **−14 LUFS、真峰值 −1.5 dBTP、LRA 11**（两遍测量、线性增益：整体一起升降，不压缩动态），AAC 192 kbps、48 kHz。所以不用管绝对响度，只要调好各层的比例。
- 比例用 `volume` 调：`sounds` 和 `music` 0~2，`keep_audio` 0~1，视频叠加层 0~2。它们都是乘在文件本身音量上的倍数，dB = 20 × log10(volume)：

| volume | 2.0 | 1.4 | 1.0 | 0.7 | 0.5 | 0.35 | 0.25 | 0.2 | 0.125 | 0.1 | 0.063 | 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dB | +6 | +3 | 0 | −3 | −6 | −9 | −12 | −14 | −18 | −20 | −24 | −26 |

- 文件之间响度差得多，先测：`ffmpeg -nostats -i media/x.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"`，`I` 是整体响度，`Peak` 是真峰值。
- 例子：旁白测出 −20 LUFS，一个音效 −12 LUFS，想让音效比旁白低 12 dB（−32 LUFS）：要降 20 dB → `volume` 0.1。
- 导出后检查：对 `output/` 里的成片跑同一条命令，`I` 应在 −14 左右，`Peak` 不超过 −1.5。
- 某个地方要求 −16（比如当播客发），用 Bash 另存一份：`ffmpeg -i output/x.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 output/x-16.mp4`。
- 有配乐和人声时的比例见 [[ducking]]；旁白本身的音量见 [[voiceover-production]]；交付规格见 [[delivery-specs]]。

<!-- en -->
Loudness (LUFS: how loud something sounds on average over time) and true peak (dBTP: the highest point of the waveform) decide whether a video sounds as loud as everything else in the feed without distorting. Platforms normalise loudness, so a louder master doesn't win; but a quiet one sounds weak, and peaks that are too high distort after transcoding.

## Targets (as of 2026, rules of thumb)
| Use | Integrated loudness | True peak |
|---|---|---|
| TikTok, Reels, Shorts, YouTube | −14 LUFS | −1 to −1.5 dBTP |
| Douyin, Xiaohongshu, Bilibili, WeChat Channels | No published single standard; −14 LUFS is the common practice | below −1 dBTP |
| Podcasts, speech only | −16 LUFS (Apple Podcasts' recommendation) | −1 dBTP |
| Broadcast (EBU R128) | −23 LUFS | −1 dBTP |

## Rules
1. **Balance first, normalise once at the end**: set the layers relative to the voice (table in [[sound-overview]]), then bring the whole mix to the target. Don't normalise each file to −14 on its own; ambience pushed up to −14 turns into noise.
2. **Measure the final file**: encoding to AAC changes the peaks slightly; the exported file is what counts.
3. **Don't let the dynamic range grow too wide**: phones often play in noisy places; a loudness range (LRA) within 11 LU is safe, and quiet parts shouldn't drop out of hearing.
4. **Watch the true peak, not just LUFS**: −14 LUFS with peaks above −1 dBTP will distort after transcoding.
5. **Don't boost near-silent files**: their noise floor rises with them into hiss.
6. **Don't fade the last word**: start the closing fade after the tail of the final word.

## In 开拍
- On export (preview and final), 开拍 automatically brings the whole mix to **−14 LUFS, −1.5 dBTP true peak, LRA 11** (measured in two passes, linear gain: everything moves up or down together, no compression), AAC 192 kbps at 48 kHz. So you don't manage absolute loudness, only the balance between layers.
- Set the balance with `volume`: `sounds` and `music` 0–2, `keep_audio` 0–1, video overlays 0–2. Each multiplies the file's own level, and dB = 20 × log10(volume):

| volume | 2.0 | 1.4 | 1.0 | 0.7 | 0.5 | 0.35 | 0.25 | 0.2 | 0.125 | 0.1 | 0.063 | 0.05 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| dB | +6 | +3 | 0 | −3 | −6 | −9 | −12 | −14 | −18 | −20 | −24 | −26 |

- Files differ a lot in loudness, so measure them: `ffmpeg -nostats -i media/x.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"`; `I` is the integrated loudness, `Peak` the true peak.
- Example: the voice-over measures −20 LUFS and an effect −12 LUFS; to sit the effect 12 dB under the voice (−32 LUFS) it needs to come down 20 dB → `volume` 0.1.
- After exporting, run the same command on the video in `output/`: `I` should be about −14 and `Peak` no higher than −1.5.
- Where −16 is required (posting as a podcast, say), save another copy with Bash: `ffmpeg -i output/x.mp4 -c:v copy -af loudnorm=I=-16:TP=-1.5:LRA=11 -c:a aac -b:a 192k -ar 48000 output/x-16.mp4`.
- The balance between music and voice is in [[ducking]]; the voice-over's own level in [[voiceover-production]]; delivery formats in [[delivery-specs]].
