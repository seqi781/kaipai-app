---
id: sound-for-motion
title: 动效配音效
title_en: Sound for motion graphics
topic: sound
tags: [动效, 音效, 关键帧]
sources: [dannyjpwilliams/ui-sound-design-skill, Moessif/code-video-showcase, nateherkai/herk-edit-kit, kurbaitaev/ghost-editor, openfilm/openfilm]
---
动效（标题、字卡、图表、界面）本身是没有声音的。给它的关键帧配上声音，画面才有分量，观众的视线也会被带到该看的地方。

## 什么时候用
- 标题落定、要点一条条出现、数字滚动、图表长高、界面演示、Logo 出现。
- 讲解类保持轻；只是淡入淡出的文字不用配。

## 怎么做
1. **列出关键帧**：每一个「到达、落定、变化」的时刻（第几帧）。不是每个都配，只配重要的节点。
2. **按动作选声音**（时长参考界面音效的常见做法）：

| 动作 | 声音 | 时长 |
|---|---|---|
| 元素弹入（放大回弹） | 弹出：正弦音、音高往下滑 | 30~80 毫秒 |
| 滑入、擦除 | 轻的呼声 | 100~400 毫秒 |
| 标题、Logo 落定 | 低沉的「咚」或轻敲，带一点尾音 | 0.2~0.5 秒 |
| 打勾、成功 | 往上走的两个音 | 0.2~0.5 秒 |
| 打叉、错误 | 往下走、有点沙 | 0.15~0.4 秒 |
| 点击、开关 | 短促的「嗒」 | 10~200 毫秒 |
| 数字滚动 | 很轻的连续「嗒嗒」，或者一个上升音停在最终数字上 | 跟滚动一样长 |

3. **时间**：声音的起音对准「落定」的那一帧，不是动作开始的那一帧；呼声提前 1~3 帧开始，在动得最快的那一帧最响；减速落地的动作（见 [[easing]]），声音放在停住的时候。
4. **错开进场的一组元素**（比如每行间隔 6 帧，见 [[staggered-choreography]]）：不用每个都响，可以只给第一个配，或者每个配很轻的「嗒」并换着用不同文件；间隔小于 6 帧时，整组配一个呼声就够了。
5. **音量（相对旁白，经验值）**：界面音 −14 ~ −20 dB，呼声 −12 ~ −18 dB，落定的一声 −8 ~ −12 dB。「专业」的界面音短、轻、偏正弦。
6. **一个家族**：整条片子用同一类声音（都偏轻、偏合成）；「叮」这种提示音一条片子最多 3 次，只放在信息节点上，彼此至少隔一拍。
7. **跟音乐对上**：动效的落点放在节拍上（见 [[beats-and-bpm]]），音乐、音效、画面三者互相加强。

## 在开拍里
- Remotion 渲染出来的动效是**静音**的，所有配给动效的声音都放进 `sounds`，时间按成片算：`start` = 动效段（或动效叠加层）的开始时间 + 元素在动效里落定的时间。
- 模板大致的时间（30 帧）：
  - `title`：字从第 4 帧起逐个弹入，每个字间隔 1~3 帧；最后一个字开始弹入后 3~5 帧，下划线开始画出，副标题再晚 6 帧。
  - `lower-third`：底条第 0 帧开始弹入，文字晚 6 帧，结尾前 14 帧开始退场。
  - `ending`：各行从第 14 帧起，每行间隔 6 帧。
  - `key-points`：标题在前 16% 的时间里出现；第 i 行（从 0 数，共 n 行）在 20% + 55% × i ÷ n 的位置开始进场，用 14% 的时间进完。
- 例子：`key-points` 段从成片 12.0 秒开始、`dur` 6.0、3 行。标题进场配一个轻呼声 `start` 12.0；三行在 13.2、14.3、15.4 秒开始进场，各配一声轻「嗒」。
- 拿不准就用 `remotion_still(template, props, aspect, seconds, at)` 渲染几个时刻（`at` 是秒）看元素是否已经落定（模板和主题见 [[remotion-templates-and-themes]]）。
- 挪动动效段时，它的音效要一起挪同样的秒数：音效的时间是成片上的绝对时间，不会跟着走。
- 简单的界面音可以用 Bash 合成：`mkdir -p media/sfx && ffmpeg -f lavfi -i "aevalsrc=exprs='sin(2*PI*t*(1400-6000*t))*exp(-45*t)':d=0.08:s=48000" media/sfx/pop.wav`（弹出声）；`ffmpeg -f lavfi -i "sine=frequency=1320:duration=0.7:sample_rate=48000" -af "afade=t=out:st=0.02:d=0.68" media/sfx/ding.wav`（叮）。
- 音效的通用规则见 [[sound-effects]]。

<!-- en -->
Motion graphics (titles, cards, charts, UI) are silent. Sound on their keyframes gives them weight and leads the viewer's eye to the right place.

## When to use it
- A title landing, key points appearing one by one, numbers counting up, a chart growing, a UI demo, a logo reveal.
- Keep it light in explainers; text that simply fades doesn't need a sound.

## How
1. **List the keyframes**: every moment something arrives, lands or changes (by frame). Don't sound them all; pick the important ones.
2. **Choose sound by movement** (lengths follow common UI sound design practice):

| Movement | Sound | Length |
|---|---|---|
| Element pops in (scale with overshoot) | Pop: a sine with falling pitch | 30–80 ms |
| Slide-in, wipe | Soft whoosh | 100–400 ms |
| Title or logo lands | A low thump or soft tap with a little tail | 0.2–0.5 s |
| Check mark, success | Two rising notes | 0.2–0.5 s |
| Cross, error | Falling, slightly buzzy | 0.15–0.4 s |
| Click, toggle | A short tick | 10–200 ms |
| Number counting | Very soft repeated ticks, or a riser ending on the final number | As long as the count |

3. **Timing**: the sound's attack goes on the frame where the element lands, not where its movement starts; a whoosh starts 1–3 frames early and peaks on the fastest frame; for movements that decelerate into place (see [[easing]]) put the sound where they stop.
4. **Staggered groups** (rows 6 frames apart, say; see [[staggered-choreography]]): they don't all need a sound; sound only the first, or give each a very soft tick and rotate files; when they are less than 6 frames apart, one whoosh for the group is enough.
5. **Levels (relative to the voice-over, rules of thumb)**: UI sounds −14 to −20 dB, whooshes −12 to −18 dB, a landing −8 to −12 dB. "Professional" UI sound is short, soft and sine-based.
6. **One family**: one kind of sound across the video (soft, synthetic); a notification-style ding at most 3 times per video, only on information nodes, at least a beat apart.
7. **Lock to the music**: put the motion's landings on the beat (see [[beats-and-bpm]]) so music, effects and picture reinforce each other.

## In 开拍
- Remotion renders are **silent**, so every sound for a motion graphic goes in `sounds`, timed on the video's timeline: `start` = the motion segment's (or motion overlay's) start + the moment the element lands inside it.
- Rough template timings (30 fps):
  - `title`: characters spring in from frame 4, 1–3 frames apart; the underline starts 3–5 frames after the last character starts, the subtitle 6 frames after that.
  - `lower-third`: the bar springs in from frame 0, the text 6 frames later, and it starts leaving 14 frames before the end.
  - `ending`: lines from frame 14, 6 frames apart.
  - `key-points`: the title appears over the first 16% of the duration; row i (counting from 0, n rows) starts entering at 20% + 55% × i ÷ n and takes 14% of the duration to arrive.
- Example: a `key-points` segment starting at 12.0 s, `dur` 6.0, 3 rows. A soft whoosh at `start` 12.0 for the title; the rows start entering at 13.2, 14.3 and 15.4 s, each with a soft tick.
- When unsure, render a few moments with `remotion_still(template, props, aspect, seconds, at)` (`at` in seconds) and check whether the element has landed (templates and themes in [[remotion-templates-and-themes]]).
- When you move a motion segment, move its sounds by the same number of seconds: sound times are absolute on the video's timeline and don't follow the segment.
- Simple UI sounds can be synthesised with Bash: `mkdir -p media/sfx && ffmpeg -f lavfi -i "aevalsrc=exprs='sin(2*PI*t*(1400-6000*t))*exp(-45*t)':d=0.08:s=48000" media/sfx/pop.wav` (a pop); `ffmpeg -f lavfi -i "sine=frequency=1320:duration=0.7:sample_rate=48000" -af "afade=t=out:st=0.02:d=0.68" media/sfx/ding.wav` (a ding).
- General rules for effects: [[sound-effects]].
