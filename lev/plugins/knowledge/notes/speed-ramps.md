---
id: speed-ramps
title: 变速
title_en: Speed ramps
topic: edit
tags: [变速, 慢动作, 节奏]
sources: [maxazure/video-editing-skill]
---
变速：改变画面播放的速度。慢动作把一个瞬间拉长（冲击、情绪、产品细节），加速把一个过程压短；变速（speed ramp）是在一个动作里先快后慢再快，让最关键的那一下被看清。

## 什么时候用
- 动作的顶点：起跳、落地、水花、甩头发、球进网。
- 产品的高光：液体倒出、东西落下、揭开盖子。
- 压缩过程：做饭、搭建、化妆，加速 2~4 倍。
- 不用：说话的画面（人声不加速也不减速）；帧率低的素材大幅慢放（会一卡一卡）；处处都用（就不特别了）。

## 怎么做
1. **能生成慢动作，就别在剪辑里放慢**：生成的片段是 24 帧，在提示词里写「慢动作」，模型会生成每一帧都完整的慢动作，比后期放慢顺滑得多（见 [[motion-description]]）。
2. **后期放慢会少帧**：24 帧素材放到 0.5 倍，每秒只有 12 张不同的画面，短时间还行；0.25 倍只剩 6 张，明显卡顿，只适合极短的「定格感」。30 帧素材 0.5 倍是每秒 15 张。
3. **结构**：正常速度进入动作 → 顶点处慢下来 0.5~1.5 秒 → 回到正常或加速离开。慢下来的那一下最好落在鼓点或重音上（见 [[cut-to-the-beat]]）。
4. **加速**：1.5~2 倍看着还算自然；3~4 倍明显是快进；还要更快，就改成跳剪式延时（每隔一段取一小截）。
5. **声音**：慢放后的原声会被拉长，听着怪。慢放段把原声压低，换成音效：进入前一个「嗖」，顶点一记重击（见 [[sound-effects]]），音乐照常走。
6. **定格冲击**：接近定格（0.25 倍）0.4~1 秒，再稍微放大一点（约 108%），适合搞笑或强调的一下。

## 例子：滑板起跳（同一条 24 帧素材）
| 段 | in | dur | speed | 用掉的素材（秒） |
|---|---|---|---|---|
| c1 | 2.0 | 1.5 | 1 | 2.0~3.5 |
| c2 | 3.5 | 0.5 | 0.6 | 3.5~3.8 |
| c3 | 3.8 | 1.0 | 0.4 | 3.8~4.2 |
| c4 | 4.2 | 0.8 | 1.5 | 4.2~5.4 |

成片 3.8 秒：起跳正常速度，腾空时慢下来，最高点最慢，落地后加速离开。

## 常见错误
- 把一整段 24 帧片段放到 0.25 倍，画面像幻灯片。
- 慢动作里还留着被拉长的原声。
- 变速点不在动作上，看不出为什么慢下来。
- 口播加速「省时间」。

## 在开拍里
- 每段一个 `speed`（0.25~4，超出范围会被改回范围内并提示）。用掉的素材是 `in` 到 `in + dur × speed`，**下一段的 `in` = 上一段的 `in + dur × speed`**，同一个 `src` 这样接起来就是连续的动作，剪点看不出来。
- 开拍的变速一段一档，没有平滑曲线；用 2~3 档（1 → 0.6 → 0.4 → 1.5）模拟渐变。
- 放慢时靠重复帧，不会插帧；声音会被拉长但音高不变。慢放段多时把 `keep_audio` 调低，用 `sounds` 放音效。
- 想要真正顺滑的慢动作，用 `ai_video` 在提示词里写「慢动作」重新生成；产品高光的拍法见 [[product-shots-ai]]。

<!-- en -->
A speed change alters how fast the picture plays. Slow motion stretches a moment (an impact, an emotion, a product detail); speeding up compresses a process; a speed ramp goes fast, then slow, then fast again within one action so the key instant can be seen.

## When to use it
- The peak of an action: a jump, a landing, a splash, a hair flip, the ball hitting the net.
- A product's hero moment: liquid pouring, something dropping, a lid coming off.
- Compressing a process: cooking, building, make-up at 2–4×.
- Not on people talking (never speed speech up or slow it down), not for big slow-downs of low-frame-rate footage (it stutters), and not everywhere (it stops being special).

## How
1. **Generate slow motion rather than slowing in the edit**: generated clips are 24 fps; write "slow motion" in the prompt and the model renders slow movement with every frame complete, far smoother than slowing it afterwards (see [[motion-description]]).
2. **Slowing in the edit loses frames**: 24 fps footage at 0.5× has only 12 distinct images per second, acceptable briefly; at 0.25× only 6, a visible stutter, fit only for a very short near-freeze. 30 fps footage at 0.5× gives 15.
3. **Shape**: enter the action at normal speed → slow down for 0.5–1.5 s at the peak → back to normal or faster on the way out. Land the slow moment on a beat or an accent (see [[cut-to-the-beat]]).
4. **Speed-ups**: 1.5–2× still looks fairly natural; 3–4× is clearly fast-forward; for anything faster, switch to a jump-cut time-lapse (a short piece every so often).
5. **Sound**: slowed sound is stretched and sounds odd. Pull the clip's own sound down in slow sections and use effects instead: a whoosh going in, a hit at the peak (see [[sound-effects]]), with the music running on.
6. **Freeze punch**: near-freeze (0.25×) for 0.4–1 s, plus a slight enlargement (about 108%), for a comic or emphatic beat.

## Example: a skateboard jump (one 24 fps clip)
| Seg | in | dur | speed | Source used (s) |
|---|---|---|---|---|
| c1 | 2.0 | 1.5 | 1 | 2.0–3.5 |
| c2 | 3.5 | 0.5 | 0.6 | 3.5–3.8 |
| c3 | 3.8 | 1.0 | 0.4 | 3.8–4.2 |
| c4 | 4.2 | 0.8 | 1.5 | 4.2–5.4 |

3.8 seconds of video: take-off at normal speed, slowing in the air, slowest at the top, then speeding away after the landing.

## Common mistakes
- Playing a whole 24 fps clip at 0.25×, so it looks like a slideshow.
- Leaving the stretched original sound under slow motion.
- Changing speed where nothing happens, so the slow-down has no reason.
- Speeding up a talking head to save time.

## In 开拍
- Each segment has one `speed` (0.25–4; values outside are pulled into range with a warning). It uses the source from `in` to `in + dur × speed`, so **the next segment's `in` = the previous `in + dur × speed`**; chained like this on the same `src`, the action is continuous and the cuts can't be seen.
- Speed changes in steps, one per segment, with no smooth curve; use 2–3 steps (1 → 0.6 → 0.4 → 1.5) to fake a ramp.
- Slowed video repeats frames rather than interpolating; slowed sound is stretched with its pitch kept. With several slow segments, lower `keep_audio` and put sound effects in `sounds`.
- For truly smooth slow motion, regenerate with `ai_video` and "slow motion" in the prompt; product hero moments in [[product-shots-ai]].
