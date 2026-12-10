---
id: pacing-and-shot-length
title: 节奏与镜头时长
title_en: Pacing and shot length
topic: edit
tags: [节奏, 镜头时长, 留存]
sources: [wuwangzhang1216/DirectorSKILL, nateherkai/herk-edit-kit, kurbaitaev/ghost-editor, maxazure/video-editing-skill]
---
节奏就是每个镜头放多久、长短怎么变化。镜头太长，观众划走；镜头一样长，观众麻木；短得看不清，观众累。镜头时长跟着信息走：看懂了就切，还没看懂就别切。

## 各种形式的平均镜头时长（经验值）
| 形式 | 平均每个镜头 | 最长别超过 |
|---|---|---|
| 快节奏混剪、产品展示 | 0.7~2 秒 | 3 秒 |
| 口播（有跳剪、推镜、插入） | 每 2~4 秒变化一次 | 同一画面 5~6 秒 |
| Vlog、旅行 | 1.5~3 秒 | 5 秒（交代环境） |
| 教程（要看清步骤） | 3~6 秒 | 一步做完为止 |
| 短剧对话 | 2~5 秒 | 看表演 |
| 情绪、氛围片 | 4~10 秒 | 看画面 |
| 卡点 | 1~2 小节一个镜头 | — |

抖音、Reels 这类竖屏短视频里，同一画面超过 6 秒没有任何变化就很危险，超过 10 秒基本是拖（除非停在这里就是重点）。

## 怎么排时长
1. **先算个数**：镜头数 ≈ 片长 ÷ 平均时长。15 秒、平均 1.5 秒，大约 10 个镜头。
2. **长短搭配**：1 个「锚点镜头」放到平均的 2~3 倍（揭晓、结果、情绪最重的那一下），1~2 个短到平均的 1/4~1/2；其余大约一半接近平均、一半偏短。这样中位数比平均数短，看着快，又有地方喘气。
3. **长度跟信息**：一张脸、一个产品 0.7~1.5 秒能看懂；全景、复杂画面、带字的画面要 2~4 秒，字要来得及读完（见 [[text-timing-readability]]）。
4. **越近高潮越快，然后停一下**：比如 2.0 → 1.6 → 1.2 → 0.9 → 0.7，接一个 3 秒的结果镜头。
5. **不要节拍器**：连续三个镜头长度几乎一样（差不到 0.3 秒）就显得机械；0.35 秒以下的镜头连续超过 4 个就糊成一团，只在故意的「快闪」里用。
6. **密集之后给休息**：快剪 7~8 秒后，给 1~2 秒稍慢的镜头。

## 例子：15 秒、10 个镜头
| 镜头 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| 秒 | 1.4 | 1.2 | 2.0 | 1.1 | 0.9 | 0.8 | 1.3 | 1.5 | 3.2 | 1.6 |

开头短而强，中段加速（4~6），第 9 个是锚点（结果），最后一个收尾。合计 15.0 秒。

## 常见错误
- 每个镜头一样长，尤其是 AI 片段每条都用满 5 秒。
- 快不等于好看：没有新信息的快切只会让人累。
- 动作没做完就切走，或者动作做完还停很久。
- 交代环境的空镜放太久。

## 在开拍里
- 每段的 `dur` 就是镜头时长，片长 = 各段 `dur` 相加。用 `cut_read` 看每段长度，按上面的规则检查。
- 成片 30 帧，`dur` 按帧取整，1 帧约 0.033 秒；一段最短 0.2 秒。
- 生成的 5 秒片段通常只用其中 1.5~3 秒：用 `in` 挑动作最好的那一截，跳过开头约 0.3 秒和结尾约 0.5 秒（模型起步和收尾常常不自然）。
- 要和音乐对上，见 [[cut-to-the-beat]]；画面变化的手段见 [[pattern-interrupts]]；各平台的片长见 [[length-by-platform]]；拆别人的节奏见 [[pacing-analysis]]。

<!-- en -->
Pacing is how long each shot lasts and how those lengths change. Shots that run long get swiped; shots that are all the same length numb the viewer; shots too short to read wear them out. Let information set the length: cut once the shot has been understood, not before.

## Average shot length by format (rules of thumb)
| Format | Average shot | Longest |
|---|---|---|
| Fast montage, product showcase | 0.7–2 s | 3 s |
| Talking head (with jump cuts, punch-ins, inserts) | a change every 2–4 s | 5–6 s on one picture |
| Vlog, travel | 1.5–3 s | 5 s (establishing) |
| Tutorial (steps must be seen) | 3–6 s | until the step is done |
| Short drama dialogue | 2–5 s | follow the performance |
| Mood piece | 4–10 s | follow the image |
| Cut to music | 1–2 bars per shot | — |

On TikTok, Reels and Shorts, one picture that runs past 6 seconds with nothing changing is risky, and past 10 seconds it almost always drags (unless holding there is the point).

## How to plan the lengths
1. **Count first**: number of shots ≈ length ÷ average. 15 seconds at an average of 1.5 s is about 10 shots.
2. **Mix long and short**: one "anchor" shot at 2–3× the average (the reveal, the result, the emotional peak), one or two at ¼–½ of it; the rest split roughly between near-average and short. The median ends up below the mean: it feels fast but still breathes.
3. **Length follows information**: a face or a product reads in 0.7–1.5 s; a wide, busy or text-heavy shot needs 2–4 s, and any text must be readable in time (see [[text-timing-readability]]).
4. **Accelerate toward the peak, then hold**: e.g. 2.0 → 1.6 → 1.2 → 0.9 → 0.7, then a 3-second result.
5. **No metronome**: three shots in a row of nearly equal length (within 0.3 s) feel mechanical; more than four shots under 0.35 s in a row become a blur, fine only as a deliberate flurry.
6. **Rest after density**: after 7–8 seconds of fast cutting, give 1–2 seconds of something calmer.

## Example: 15 seconds, 10 shots
| Shot | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Seconds | 1.4 | 1.2 | 2.0 | 1.1 | 0.9 | 0.8 | 1.3 | 1.5 | 3.2 | 1.6 |

A short, strong opening, acceleration in the middle (4–6), shot 9 as the anchor (the result), shot 10 to close. Total 15.0 s.

## Common mistakes
- Every shot the same length, especially using every generated clip's full 5 seconds.
- Fast is not the same as good: quick cuts with nothing new are just tiring.
- Cutting away before an action completes, or lingering long after it.
- Holding the establishing shot too long.

## In 开拍
- Each segment's `dur` is its shot length; the video's length is the sum of all `dur`. Read the lengths with `cut_read` and check them against the rules above.
- The video runs at 30 fps, `dur` is rounded to whole frames (one frame ≈ 0.033 s), and a segment lasts at least 0.2 s.
- Of a 5-second generated clip, usually use 1.5–3 s: pick the best stretch of action with `in`, skipping roughly the first 0.3 s and the last 0.5 s (the model often starts and settles awkwardly).
- To lock to music see [[cut-to-the-beat]]; ways to change the picture in [[pattern-interrupts]]; lengths per platform in [[length-by-platform]]; analysing someone else's pacing in [[pacing-analysis]].
