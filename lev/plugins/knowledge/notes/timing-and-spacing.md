---
id: timing-and-spacing
title: 时间与节奏（动效）
title_en: Timing in motion
topic: motion
tags: [动效, 时长, 帧数]
sources: [Tejashmakwana/motionmaxxing, LottieFiles/motion-design-skill, iart-ai/motion-skills, Vincentwei1021/video-shotcraft, haidrrrry/claude-remotion-skill]
---
时间（timing）是一个动作用几帧，间距（spacing）是这几帧里每帧走多远（就是缓动，见 [[easing]]）。视频动效和网页动效最大的不同：观众要**读**。动作可以快，停留必须够。

## 30 fps 换算
1 帧 ≈ 0.033 秒；3 帧 = 0.1 秒；6 帧 = 0.2 秒；10 帧 ≈ 0.33 秒；15 帧 = 0.5 秒；30 帧 = 1 秒。开拍的动效和剪辑都是 30 fps。

## 动作用几帧
对专业发布片逐帧测量的中位数（经验值，起点而非死规定）：
| 动作 | 进场 | 出场 |
|---|---|---|
| 位移、缩放 | 12 帧（0.4 秒） | 10~14 帧 |
| 透明度（只当辅助） | 6 帧 | 7 帧 |
| 模糊变清晰 | 7~8 帧 | 7 帧 |
| 整屏面板、镜头推拉 | 15~24 帧 | 12~18 帧 |
| 片尾行动号召里的小元素 | 6 帧 | 9~13 帧 |
所有动作合起来的中位数约 10 帧。全片都用 20~30 帧慢慢减速，会显得飘、拖。距离翻倍，时长加 30%~50%，保持速度感一致。

## 停多久才读得完
- 2~5 个英文词：每词约 0.2 秒；6~8 个词两行：1.7~2 秒。
- 中文屏幕文字按每秒 5~7 个字算，再加约 0.5 秒（详见 [[text-timing-readability]]）：10 个字的标题落定后至少停 1.5~2 秒。
- 单个数字：0.5~1.2 秒；关键信息、品牌字标落定后静止至少 1 秒。
- 有旁白念着同一句话时可以短一些，但不少于 0.45 秒。

## 停住时不要「死帧」
停留期间画面里要有一样东西在活：每帧 1~3 像素的漂移、0.5%~1% 的缓慢放大、光扫过、数字在跳。整帧完全不动超过约 1 秒就像卡住了。例外是有意的「呼吸」：高潮前 0.6~1.5 秒的停顿，你能说出理由。

## 和音乐对齐
每拍帧数 = 30 × 60 ÷ BPM：100 BPM ≈ 18 帧，120 BPM = 15 帧，128 BPM ≈ 14 帧。重要元素落在拍上，音效提前 2~3 帧（见 [[sound-for-motion]]、[[beats-and-bpm]]）。

## 例子：5 秒要点卡（150 帧，3 条）
| 帧 | 发生什么 |
|---|---|
| 0~24 | 标题滑入（减速） |
| 30~51 | 第 1 条滑入，第 37 帧起下划线扫过 |
| 58~79 | 第 2 条 |
| 85~106 | 第 3 条 |
| 106~150 | 全部停住，背景轻微漂移，读完 |

## 常见错误
- 第一版几乎总是太快：先整体放慢一档；开场主体动作弧至少 3 秒。
- 字还没读完就走了，或者字在动的时候让人读。
- 出场和进场一样长：出场可以更短、更干脆。
- 每个元素同一个时长，见 [[animation-principles]]。

## 在开拍里
- 动效片段的长短就是 `dur`；要点卡、数据卡等模板的节奏按时长比例走（要点从 20% 处开始，分布在 55% 的时长里），所以条数多就给长一点：3 条 4~5 秒，5 条 6 秒。
- `remotion_still` 的 `seconds` 填实际时长，`at` 填要检查的时刻（例如最后一条刚落定时）。
- 多元素错开几帧见 [[staggered-choreography]]，模板各自的建议时长见 [[remotion-templates-and-themes]]。

<!-- en -->
Timing is how many frames a move takes; spacing is how far it travels on each of those frames (that's easing, see [[easing]]). The big difference between video motion and web UI motion: viewers have to **read**. Moves can be quick; holds must be long enough.

## Frames at 30 fps
1 frame ≈ 0.033 s; 3 frames = 0.1 s; 6 = 0.2 s; 10 ≈ 0.33 s; 15 = 0.5 s; 30 = 1 s. 开拍 renders motion and cuts at 30 fps.

## How many frames per move
Medians from frame-by-frame measurements of professional launch films (rules of thumb, starting points):
| Move | Entrance | Exit |
|---|---|---|
| Translate, scale | 12 frames (0.4 s) | 10–14 frames |
| Opacity (as a helper only) | 6 frames | 7 frames |
| Blur to sharp | 7–8 frames | 7 frames |
| Full-frame panels, camera push/pull | 15–24 frames | 12–18 frames |
| Small items in a closing call to action | 6 frames | 9–13 frames |
Across all moves the median is about 10 frames. A film built on 20–30-frame slow ease-outs everywhere feels floaty and slow. When the distance doubles, add 30–50% to the duration so the perceived speed stays the same.

## How long text must hold
- 2–5 English words: about 0.2 s per word; 6–8 words on two lines: 1.7–2 s.
- Chinese on screen: 5–7 characters a second plus about 0.5 s (see [[text-timing-readability]]); a 10-character title needs 1.5–2 s after it lands.
- A single number: 0.5–1.2 s. Key information and a brand wordmark: at least 1 s of stillness after landing.
- With a voice-over saying the same words, holds can be shorter, never under 0.45 s.

## No dead frames during a hold
While something holds, keep one thing alive: a 1–3 px per frame drift, a 0.5–1% slow scale creep, a light sweep, a ticking number. A completely frozen frame for more than about a second looks stuck. The exception is a designed breath: a 0.6–1.5 s pause before a payoff that you can give a reason for.

## Sync to music
Frames per beat = 30 × 60 ÷ BPM: 100 BPM ≈ 18 frames, 120 BPM = 15, 128 BPM ≈ 14. Land important elements on the beat, with their sound effect 2–3 frames early (see [[sound-for-motion]], [[beats-and-bpm]]).

## Example: a 5-second key-points card (150 frames, three points)
| Frames | What happens |
|---|---|
| 0–24 | Title slides in (ease-out) |
| 30–51 | Point 1 slides in; its underline sweeps from frame 37 |
| 58–79 | Point 2 |
| 85–106 | Point 3 |
| 106–150 | Everything holds, background drifts slightly, time to read |

## Common mistakes
- The first version is almost always too fast: slow everything down one notch; give the opening's main action arc at least 3 s.
- Text leaves before it's read, or moves while the viewer is reading it.
- Exits as long as entrances: exits can be shorter and crisper.
- One duration for every element (see [[animation-principles]]).

## In 开拍
- A motion segment lasts its `dur`. The key-points, data and other templates scale their timing to that length (key points start at 20% and spread over 55% of it), so give more points more time: three points 4–5 s, five points 6 s.
- In `remotion_still`, set `seconds` to the real length and `at` to the moment you want to check (for example just after the last point lands).
- How many frames apart to offset elements: [[staggered-choreography]]; suggested lengths per template: [[remotion-templates-and-themes]].
