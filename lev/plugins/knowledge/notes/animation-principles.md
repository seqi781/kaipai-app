---
id: animation-principles
title: 动画原则
title_en: Animation principles
topic: motion
tags: [动效, 原则, 节奏]
sources: [LottieFiles/motion-design-skill, iart-ai/motion-skills, Tejashmakwana/motionmaxxing]
---
迪士尼的 12 条动画原则原本是给角色动画的，放到图文动效里一样管用：它们决定一个标题、一张卡片、一个数字「动得像真的」还是「像 PPT」。先定三件事再动手：观众该有什么感觉（情绪）、这一拍讲什么（叙事）、动作怎么可信（手艺）。

## 12 条原则，换成动效的说法（30 fps）
| 原则 | 在动效里的意思 | 参考数值 |
|---|---|---|
| 挤压与拉伸 | 落地瞬间压扁再弹回，体现重量 | 压 2~4 帧、回弹 4~8 帧；高端品牌不用 |
| 预备动作 | 正式动作前先反向一点 | 3~6 帧，幅度是主动作的 10%~20% |
| 布局（舞台感） | 一拍只有一个主动作，其余压暗 | 非主角降到 40%~60% 不透明度 |
| 连续动作与关键帧 | 标题、界面用关键帧；粒子、烟雾用连续模拟 | — |
| 跟随与重叠 | 主体停了，附属物晚一点才停 | 晚 2~5 帧 |
| 慢入慢出 | 进场减速、出场加速，见 [[easing]] | 空间移动永远不用匀速 |
| 弧线 | 移动走一点弧，不走死直线 | 路径中点偏 10~20 像素 |
| 次要动作 | 卡片落下，影子跟着变 | 幅度为主动作 30%~50%，晚 2~3 帧 |
| 时间 | 越重越大越慢，越轻越快，见 [[timing-and-spacing]] | 小元素 6~10 帧，整屏 15~24 帧 |
| 夸张 | 俏皮可以过冲，严肃不过冲 | 俏皮 10%~20%，商务 0~5%，高端 0 |
| 体积感 | 缩放旋转保持比例，影子跟光源一致 | — |
| 吸引力 | 同一条片子同一种性格 | — |

## 三层动作
画面要「活」，同时有三层：**主动作**（眼睛跟着的那一个）、**次要动作**（影子、标签、下划线跟着反应）、**环境动作**（背景缓慢漂移，几乎察觉不到）。只有主动作在动，画面就是平的。

## 三分之一规则
- 距离：一个元素一口气移动不超过画面的 1/3，更远就中途加变化（变速、变向、缩放）。
- 同时：3 个以上元素时，同一时刻最多 1/3 在动，其余停着或只有环境动作。多个元素怎么错开见 [[staggered-choreography]]。

## 例子：价签弹出（共 18 帧）
第 0~3 帧价签略缩小到 96%（预备）→ 第 3~12 帧放大到 104% 再回到 100%（过冲，只用一次）→ 第 6 帧阴影开始变大（次要动作）→ 第 9~14 帧「¥39」数字滚到位（跟随）。前后各停住，留给观众读。

## 常见错误
- 所有元素一起动、一起停：没有焦点，像加载动画。
- 每个元素都弹一下：AI 动效的通病，弹性只留给最重要的那一拍。
- 大小元素用同一时长：大的显得轻飘，小的显得拖沓。
- 严肃、财经内容加过冲和弹跳，显得像玩具。

## 在开拍里
- 内置模板（见 [[remotion-templates-and-themes]]）已经按这些原则做好了，先用模板。
- 自己写组件时（[[remotion-basics]]）：用 `spring` 做落地和跟随，`interpolate` 加缓动做位移；动完用 `remotion_still` 在开头、中间、结尾三个时刻（`at`）各看一张。
- 质感层面的打磨见 [[texture-and-polish]]。

<!-- en -->
Disney's 12 principles were written for character animation, but they work just as well for motion graphics: they decide whether a title, a card or a number moves like a real thing or like a slide deck. Settle three things before animating: what the viewer should feel (emotion), what this beat says (story), and how the motion stays believable (craft).

## The 12 principles, in motion-graphics terms (30 fps)
| Principle | What it means in motion graphics | Starting values |
|---|---|---|
| Squash and stretch | Squash on impact, spring back: weight | squash 2–4 frames, recover 4–8; skip for premium brands |
| Anticipation | A small move the other way before the action | 3–6 frames, 10–20% of the main move |
| Staging | One main action per beat, the rest dimmed | non-hero elements at 40–60% opacity |
| Straight ahead vs pose to pose | Keyframes for titles and UI; simulation for particles and smoke | — |
| Follow-through and overlap | The main body stops, attached parts settle later | 2–5 frames later |
| Slow in, slow out | Decelerate into place, accelerate away; see [[easing]] | never linear for spatial moves |
| Arcs | Paths curve slightly instead of running dead straight | 10–20 px offset at the midpoint |
| Secondary action | A card lands, its shadow reacts | 30–50% of the main amplitude, 2–3 frames later |
| Timing | Heavier and bigger = slower; see [[timing-and-spacing]] | small items 6–10 frames, full-frame moves 15–24 |
| Exaggeration | Playful pieces may overshoot, serious ones don't | playful 10–20%, corporate 0–5%, premium 0 |
| Solid drawing | Proportions hold through scale and rotation; shadows match the light | — |
| Appeal | One personality for the whole piece | — |

## Three layers of motion
A frame feels alive when three layers run at once: the **primary** action (what the eye follows), **secondary** reactions (a shadow, a label, an underline responding), and **ambient** motion (a background drifting so slowly you barely notice). When only the primary moves, the frame looks flat.

## The one-third rules
- Distance: no element travels more than a third of the frame in one unbroken move; break longer paths with a change of speed, direction or scale.
- Simultaneity: with three or more elements, at most a third are in motion at any moment; the rest hold or only drift. How to offset them: [[staggered-choreography]].

## Example: a price tag pops in (18 frames)
Frames 0–3 the tag dips to 96% (anticipation) → frames 3–12 it grows to 104% and settles at 100% (the one overshoot) → from frame 6 its shadow grows (secondary) → frames 9–14 the "$5.99" rolls into place (follow-through). Hold still before and after so it can be read.

## Common mistakes
- Everything starts and stops together: no focal point, it reads as a loading animation.
- Every element bounces: the classic AI-made look. Save springiness for the one beat that matters.
- Small and large elements share one duration: the big ones look weightless, the small ones sluggish.
- Overshoot and bounce on serious or financial content: it looks like a toy.

## In 开拍
- The built-in templates (see [[remotion-templates-and-themes]]) already follow these principles: start with them.
- When you write your own component ([[remotion-basics]]): use `spring` for landings and follow-through, `interpolate` with easing for travel; then look at `remotion_still` at three moments (`at`): start, middle, end.
- Finish and texture: [[texture-and-polish]].
