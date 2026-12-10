---
id: transitions
title: 转场
title_en: Transitions
topic: edit
tags: [转场, 叠化, 硬切]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage, kurbaitaev/ghost-editor]
---
转场是一个镜头怎么变成下一个。硬切是默认，好的短视频里绝大多数剪点都是硬切；其他转场都带着意思（时间过去了、换地方了、情绪变了），只在需要这个意思时用。

## 每种转场在说什么
| 转场 | 意思 | 常用长度 |
|---|---|---|
| 硬切 | 连续、同时、干脆 | 0 |
| 叠化（交叉溶解） | 时间过去、回忆、柔和 | 0.3~1 秒；0.2~0.3 秒只是把剪点变软 |
| 黑场（渐黑再渐亮） | 一大段结束、时间跳很远、沉重 | 0.5~1 秒 |
| 白场 | 闪回、梦、强光、冲击 | 0.2~0.5 秒 |
| 甩镜 | 能量、同一时刻的另一处、换地方 | 0.2~0.4 秒 |
| 匹配剪辑 | 两样东西有联系 | 0（硬切） |
| 遮挡转场 | 东西挡住镜头，挪开已是新场景 | 0（硬切） |

## 规则
1. **默认硬切**。一条短视频里非硬切的转场一般 1~3 个，最多一两种。
2. **时间上连续的两个镜头不要叠化**，看起来像出了错。
3. **叠化长度跟着节奏**：快 0.3~0.5 秒，中 0.5~1 秒，慢 1~1.5 秒。
4. **用转场修 AI 镜头的不连贯**：小的不一致用 0.5~1 秒叠化；差得多就过黑场，当成新的段落（见 [[continuity]]）。
5. **转场要有声音**：甩镜配一个「嗖」，叠化配声音桥（声音先进或后出，见 [[j-and-l-cuts]]）。没有声音的花式转场显得空。
6. **不要套预设特效**：立方体翻转、翻页、故障闪烁，除非就是要那种复古或玩梗的风格。

## 甩镜转场
A 的结尾镜头快速横甩（画面糊掉），B 的开头从同一方向甩进来，剪在两边最糊的地方。生成时 A 的提示词写「最后半秒镜头快速向右甩，运动模糊」，B 写「镜头从左边快速甩入，停在……」，方向必须一致（见 [[whip-pan]]）。

## 常见错误
- 每个剪点都加叠化，片子变「软」、变慢。
- 一条片子里五种转场轮着用。
- 转场比两边的镜头还抢眼。
- 结尾随手渐黑，结果循环播放时一闪黑（见 [[loop-endings]]）。

## 在开拍里
- 转场写在**前一段**上：`trans` 取 `"cut"`（默认）、`"fade"`（叠化）、`"black"`（过黑场）、`"white"`（过白场）；`trans_dur` 默认 0.5 秒，最短 0.1 秒，最长 2 秒且不超过下一段 `dur` 的一半。
- 转场会多用前一段出点之后 `trans_dur` 秒的画面，叠在下一段开头上；剪点和片长都不变。素材不够长就停在最后一帧，所以出点后要留够余量。
- 最后一段的 `trans` 决定片子怎么结束：`"fade"` / `"black"` 渐黑，`"white"` 渐白，声音也在 `trans_dur` 内一起淡出。要循环的片子，最后一段用 `"cut"`。
- 转场处声音不做交叉（每段原声头尾只有 15 毫秒的淡入淡出）；要声音也慢慢过渡，就用 `sounds` 做声音桥。
- 动效类转场见 [[motion-transitions]]，用相同元素接镜头见 [[match-cut]]。

<!-- en -->
A transition is how one shot becomes the next. The hard cut is the default: in good short-form videos nearly every cut is a hard cut. Every other transition carries a meaning (time has passed, the place has changed, the mood has shifted); use it only when you want that meaning.

## What each transition says
| Transition | Meaning | Typical length |
|---|---|---|
| Hard cut | Continuous, simultaneous, crisp | 0 |
| Dissolve (crossfade) | Time passing, memory, softness | 0.3–1 s; 0.2–0.3 s only softens the cut |
| Dip to black | A big section ends, a long time jump, weight | 0.5–1 s |
| Dip to white | Flashback, dream, bright light, impact | 0.2–0.5 s |
| Whip pan | Energy, somewhere else at the same moment, a change of place | 0.2–0.4 s |
| Match cut | The two things are linked | 0 (hard cut) |
| Wipe by an object | Something blocks the lens; when it clears, a new scene | 0 (hard cut) |

## Rules
1. **Default to the hard cut.** A short usually has 1–3 transitions that aren't hard cuts, of one or two kinds at most.
2. **Never dissolve between two shots that are continuous in time**; it looks like a mistake.
3. **Match dissolve length to pace**: fast 0.3–0.5 s, medium 0.5–1 s, slow 1–1.5 s.
4. **Use transitions to repair generated shots that don't match**: a small mismatch gets a 0.5–1 s dissolve; a large one gets a dip to black, treated as a new section (see [[continuity]]).
5. **Transitions need sound**: a whoosh on a whip pan, a sound bridge under a dissolve (sound arriving early or staying late, see [[j-and-l-cuts]]). A fancy transition without sound feels empty.
6. **No preset effects**: cube spins, page turns, glitches, unless that retro or meme style is the point.

## Whip-pan transitions
Shot A ends with a fast pan that blurs the picture; shot B starts with a pan in the same direction; cut at the blurriest point of each. When generating, write in A's prompt "in the last half second the camera whips fast to the right, motion blur", and in B's "the camera whips in from the left and settles on…". The direction must match (see [[whip-pan]]).

## Common mistakes
- A dissolve on every cut, making the video soft and slow.
- Five kinds of transition taking turns in one video.
- Transitions that draw more attention than the shots around them.
- Fading to black at the end out of habit, so the loop flashes black (see [[loop-endings]]).

## In 开拍
- The transition belongs to the **outgoing** segment: `trans` is `"cut"` (default), `"fade"` (dissolve), `"black"` (dip to black) or `"white"` (dip to white); `trans_dur` defaults to 0.5 s, at least 0.1 s, at most 2 s and at most half the next segment's `dur`.
- The transition uses `trans_dur` seconds of the outgoing source beyond its out-point and lays them over the start of the next segment; cut points and total length don't change. If the source runs out, its last frame holds, so leave enough footage after the out-point.
- The last segment's `trans` sets the ending: `"fade"` / `"black"` fade to black, `"white"` fades to white, and the sound fades out over the same `trans_dur`. For a video meant to loop, end with `"cut"`.
- Sound isn't crossfaded at transitions (each segment's own sound has only 15 ms fades at its ends); for a gradual audio change build a sound bridge in `sounds`.
- Motion-graphic transitions are in [[motion-transitions]]; joining shots through a shared element in [[match-cut]].
