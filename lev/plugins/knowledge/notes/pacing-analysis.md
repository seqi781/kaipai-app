---
id: pacing-analysis
title: 节奏分析
title_en: Pacing analysis
topic: viral
tags: [节奏, 镜头时长, 爆款拆解]
sources: [kelano86/reverse-video, edenfunf/reelmimic, JuneYaooo/rea-video, HeyChengC/vibe-knowledge-film]
---
节奏是观众感觉到、却说不清的东西：快不快、哪里松哪里紧、什么时候喘口气。拆解时把它变成数字，就能看出一条视频怎么控制注意力，复刻时也有了具体的目标。数字只说明「这条哪里不寻常」，读懂它为什么这样安排才是重点。

## 要测的数字
- **剪切**：镜头数、每分钟剪切数、镜头时长的中位数，以及最短的一成和最长的一成大约多长。
- **随时间的变化**：把镜头时长按时间画出来，看哪里变快、哪里变慢；同时看镜头内部的运动，AI 一镜到底的视频剪切很少，变化都在镜头里。
- **口播**：第一句几秒开口，语速多少，有没有超过 1 秒既没说话、也没动作、也没新字的空档。
- **音乐**：每分钟拍数，剪切有多少落在拍点上（差一帧以内算在拍上），剪在拍上还是拍与拍之间（见 [[beats-and-bpm]]）。
- **响度**：整体响度，音乐比人声低多少，哪里突然变响或安静（见 [[loudness-targets]]）。
- **再钩**：新信息、转折、新画面出现在全片的什么位置。

## 参考范围（经验值，用来判断，不是目标）
| 项目 | 参考 |
|---|---|
| 短视频每分钟剪切 | 10~20 平稳，20~40 快，40 以上很赶 |
| 长视频每分钟剪切 | 5~15 |
| 英文语速 | 每分钟 150 词放松，180~200 利落，220 以上很快 |
| 再钩间隔 | 大约每过全片的 15%~25% 一次 |
| 空档 | 超过 1 秒就值得注意 |

风格差别很大：有的抖音知识片几乎没有硬切，靠画面里的动画和字幕推进，三成多的时间画面是静止的，照样留得住人。所以要和同一类视频比。

## 怎么读
1. **看变化，不看平均**：一直 1.5 秒一切像节拍器，很快就腻；快、慢、快的起伏才有呼吸感（见 [[pacing-and-shot-length]]）。
2. **找长镜头**：突然出现的长镜头往往是重点或情绪点；回报前常有一段放慢或安静，制造反差（见 [[silence-and-contrast]]）。
3. **对照留存**：节奏变慢的地方和留存断崖对得上吗（见 [[retention-curve]]）？

## 测量会出错
- 叠化、慢速划像常被漏掉；闪白、快速摇镜、滚动的屏幕会被当成剪切。
- 画面帧率比文件低时有重复帧，剪切数会虚高；拿不准就看前后帧。
- 纯口播没有音乐，节拍数据没有意义；鼓点也可能被误当成音效。

## 在开拍里
- 复刻时把测得的镜头时长当成新剪辑单各片段的 `dur`，新片长度不同就按比例缩放；`cut_propose` 返回每段的开始时间，可以和原片的剪切点对照。
- 要卡点，就把剪切放在节拍时间上（见 [[cut-to-the-beat]]）。
- 预览出来后，把新片的镜头数、时长中位数、开口时间和原片放在一起比，差得多的地方再调。

<!-- en -->
Pacing is what viewers feel but can't name: how fast it moves, where it loosens and tightens, when it takes a breath. Turned into numbers during a breakdown, it shows how a video steers attention, and gives the remake concrete targets. The numbers only say what's unusual about a video; understanding why it's arranged that way is the point.

## What to measure
- **Cuts**: number of shots, cuts per minute, median shot length, and roughly how long the shortest tenth and the longest tenth of shots are.
- **Change over time**: plot shot length against time to see where it speeds up and slows down; also look at motion inside shots, because AI one-take videos have few cuts and all their change happens inside the shot.
- **Speech**: when the first word lands, the speaking rate, and any gap longer than 1 second with no speech, no motion and no new text.
- **Music**: beats per minute, how many cuts land on a beat (within one frame counts as on the beat), and whether cuts fall on the beat or between beats (see [[beats-and-bpm]]).
- **Loudness**: overall loudness, how far the music sits under the voice, and where it suddenly gets loud or quiet (see [[loudness-targets]]).
- **Re-hooks**: where in the runtime new information, turns and new pictures arrive.

## Reference ranges (rules of thumb, for judging, not targets)
| Measure | Reference |
|---|---|
| Short-form cuts per minute | 10–20 calm, 20–40 fast, 40+ frantic |
| Long-form cuts per minute | 5–15 |
| English speaking rate | 150 words a minute relaxed, 180–200 brisk, 220+ very fast |
| Re-hook spacing | roughly every 15–25% of the runtime |
| Dead air | anything over 1 second is worth a look |

Styles vary widely: some Douyin explainers have almost no hard cuts, move forward on animation and captions inside the frame, and sit on a still picture for over 30% of their runtime, yet hold viewers fine. So compare against videos of the same kind.

## Reading it
1. **Look at variation, not the average**: a cut every 1.5 seconds forever is a metronome and soon tiring; fast, slow, fast gives it breath (see [[pacing-and-shot-length]]).
2. **Find the long shots**: a sudden long shot is usually an emphasis or an emotional moment; payoffs are often preceded by a slower or quieter stretch for contrast (see [[silence-and-contrast]]).
3. **Compare with retention**: do the slow stretches line up with drops in the retention curve (see [[retention-curve]])?

## Where measurement goes wrong
- Dissolves and slow wipes get missed; white flashes, fast pans and scrolling screens get counted as cuts.
- When the footage's frame rate is lower than the file's, repeated frames inflate the cut count; when unsure, look at the frames on both sides.
- In a voice-only video with no music, beat data means nothing; drum hits can also be mistaken for sound effects.

## In 开拍
- In the remake, use the measured shot lengths as the `dur` of the new cut's segments, scaled in proportion if the new video is a different length; `cut_propose` returns where each segment starts, to compare with the original's cut points.
- To cut on the beat, put the cuts at the beat times (see [[cut-to-the-beat]]).
- After the preview, put the new video's shot count, median shot length and first-word time next to the original's, and adjust where they differ a lot.
