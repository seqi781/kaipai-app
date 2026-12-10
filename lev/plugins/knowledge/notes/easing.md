---
id: easing
title: 缓动曲线
title_en: Easing
topic: motion
tags: [动效, 缓动, 弹簧]
sources: [iart-ai/motion-skills, LottieFiles/motion-design-skill, Tejashmakwana/motionmaxxing, haidrrrry/claude-remotion-skill, buainoai/remotion-skills]
---
缓动决定一个动作在每一帧走多远：同样 12 帧、同样的距离，匀速看起来像机器，减速落地看起来像有重量的真东西。它是动效里最便宜、效果最大的一个旋钮。

## 方向规则
| 动作 | 曲线 | 原因 |
|---|---|---|
| 进场、落地 | 减速（ease-out） | 快速到达、轻轻停稳，显得确定 |
| 出场、离开 | 加速（ease-in） | 慢慢起步、全速离开，干净利落 |
| 画面内移动 | 先加速后减速（ease-in-out） | 起止都柔和 |
| 循环呼吸 | 正弦 | 首尾无缝 |
| 旋转、进度条、计时器、年份 | 匀速（linear） | 只有这几种用匀速 |

## 常用数值（cubic-bezier）
| 用途 | 数值 |
|---|---|
| 进场（强减速，类 expo-out） | (0.16, 1, 0.3, 1) |
| 出场（加速） | (0.7, 0, 0.84, 0) |
| 画面内移动、慢推 | (0.65, 0, 0.35, 1) |
| 高端、克制 | (0.4, 0, 0.2, 1)，不过冲 |
| 干脆、商务 | (0.2, 0, 0, 1)，过冲 0~3% |
| 俏皮回弹 | (0.34, 1.56, 0.64, 1)，过冲约 10% |
| iOS 面板 | (0.32, 0.72, 0, 1) |

一条片子最多两条主曲线：一条进场用，一条出场用。第三条要有理由。

## 弹簧
弹簧不用定时长，由质量、刚度、阻尼决定。Remotion 默认 `{mass: 1, damping: 10, stiffness: 100}` 会弹一下。常用：
- 平滑无弹跳：`{damping: 200}`（字幕、下划线、面板）
- 干脆小回弹：`{damping: 20, stiffness: 200}`（按钮、标签）
- 明显弹跳：`{damping: 8}`（只给俏皮的一拍）
- 沉重：`{damping: 15, stiffness: 80, mass: 2}`

开拍的片头模板：每个字用 `{damping: 14, mass: 0.6}` 跳出来，下划线用 `{damping: 200}` 在 18 帧内画完。

## 实测的分寸
对专业发布片逐帧测量的结果（经验值）：落地动作 58% 用减速；离开画面的动作约 4 成是加速；带过冲的动作不到 9%，而且过冲出现在动作后段（约 65%~70% 处），幅度小。一条片子最多一个「看得见的弹簧」。

## 按性格选
| 性格 | 时长 | 曲线 | 过冲 |
|---|---|---|---|
| 高端 | 10~18 帧 | (0.4, 0, 0.2, 1) | 0 |
| 商务、科技 | 6~12 帧 | (0.2, 0, 0, 1) | 0~3% |
| 俏皮、生活 | 5~9 帧 | 回弹曲线 | 10%~20% |
| 燃、运动 | 3~8 帧 | expo-out | 15%~30%，只在重拍上 |
时长细节见 [[timing-and-spacing]]，多元素错开时同一组用同一曲线，只错开起始帧（[[staggered-choreography]]）。

## 常见错误
- 位移用匀速：最像机器的那一种。
- 浏览器默认的 `ease`：力度不够，看起来软。
- 到处都弹：弹性只留给最重要的一拍，见 [[animation-principles]]。
- 大幅缩放（超过约 1.5 倍）线性插值：开头冲、结尾拖，要在对数空间里插值。
- 数字计数匀速：见 [[data-visualization]]，读数要减速停住。

## 在开拍里
自己写 Remotion 组件时（[[remotion-basics]]）：
```tsx
const x = interpolate(frame, [0, 12], [60, 0], {
  easing: Easing.bezier(0.16, 1, 0.3, 1),
  extrapolateLeft: "clamp", extrapolateRight: "clamp" });
```
内置模板的行进场用 `Easing.out(Easing.cubic)`，面板擦入擦出用 `Easing.inOut(Easing.cubic)`。剪辑单里片段的 `move` 是整段匀速推拉 15%，对慢推来说没问题。

<!-- en -->
Easing decides how far a move travels on each frame. Same 12 frames, same distance: linear looks mechanical, a decelerating landing looks like a real object with weight. It is the cheapest, most effective dial in motion design.

## Direction rules
| Move | Curve | Why |
|---|---|---|
| Entering, landing | ease-out | arrives fast, settles gently: reads as certain |
| Exiting, leaving | ease-in | starts slow, leaves at full speed: clean |
| Moving within the frame | ease-in-out | soft at both ends |
| Breathing loops | sine | seamless |
| Rotation, progress bars, timers, year counters | linear | the only places linear belongs |

## Values that work (cubic-bezier)
| Use | Value |
|---|---|
| Entrance (strong decel, expo-out-like) | (0.16, 1, 0.3, 1) |
| Exit (accelerate) | (0.7, 0, 0.84, 0) |
| On-screen move, slow push | (0.65, 0, 0.35, 1) |
| Premium, restrained | (0.4, 0, 0.2, 1), no overshoot |
| Snappy, corporate | (0.2, 0, 0, 1), 0–3% overshoot |
| Playful back-out | (0.34, 1.56, 0.64, 1), about 10% overshoot |
| iOS sheet | (0.32, 0.72, 0, 1) |

Use at most two main curves per video: one for entrances, one for exits. A third needs a reason.

## Springs
A spring has no set duration; mass, stiffness and damping decide it. Remotion's default `{mass: 1, damping: 10, stiffness: 100}` bounces. Common configs:
- Smooth, no bounce: `{damping: 200}` (captions, underlines, panels)
- Snappy, small bounce: `{damping: 20, stiffness: 200}` (buttons, tags)
- Bouncy: `{damping: 8}` (only for a playful beat)
- Heavy: `{damping: 15, stiffness: 80, mass: 2}`

开拍's opening title template pops each character with `{damping: 14, mass: 0.6}` and draws the underline with `{damping: 200}` over 18 frames.

## What professionals actually do
Frame-by-frame measurements of pro launch films (a rule of thumb, not a law): 58% of landings ease out; about four in ten exits accelerate; fewer than 9% of moves overshoot, and when they do the peak comes late (around 65–70% of the move) and small. One visible spring per film at most.

## Pick by personality
| Personality | Duration | Curve | Overshoot |
|---|---|---|---|
| Premium | 10–18 frames | (0.4, 0, 0.2, 1) | 0 |
| Corporate, tech | 6–12 frames | (0.2, 0, 0, 1) | 0–3% |
| Playful, lifestyle | 5–9 frames | back-out | 10–20% |
| Hype, sport | 3–8 frames | expo-out | 15–30%, on downbeats only |
Durations in detail: [[timing-and-spacing]]. In a staggered group, keep one curve and offset only the start frames ([[staggered-choreography]]).

## Common mistakes
- Linear travel: the most robotic look there is.
- The browser's default `ease`: too weak, looks soft.
- Bounce everywhere: keep springiness for the beat that matters ([[animation-principles]]).
- Big zooms (beyond about 1.5×) interpolated linearly: they rush at the start and crawl at the end; interpolate in log space.
- Counters running at constant speed: a number the viewer reads should decelerate and land (see [[data-visualization]]).

## In 开拍
In your own Remotion component ([[remotion-basics]]):
```tsx
const x = interpolate(frame, [0, 12], [60, 0], {
  easing: Easing.bezier(0.16, 1, 0.3, 1),
  extrapolateLeft: "clamp", extrapolateRight: "clamp" });
```
The built-in templates bring rows in with `Easing.out(Easing.cubic)` and sweep panels with `Easing.inOut(Easing.cubic)`. A segment's `move` in the cut is a linear 15% push or pan across the segment, which is fine for a slow drift.
