---
id: motion-transitions
title: 动效转场
title_en: Motion transitions
topic: motion
tags: [转场, 动效, 擦除]
sources: [Remocn/remocn, nexu-io/openmotion, haidrrrry/claude-remotion-skill, bangtutorial/bang-motion, Leonxlnx/cinetic]
---
动效转场是用图形完成的换镜头：一块面板扫过（擦除）、一个形状打开下一个画面（遮罩）、一个形状变成另一个（形变）、穿过放大、带模糊的甩、故障闪切。它们好看，但**大多数剪辑点应该是直接切**（见 [[transitions]]）。动效转场只在两种时候用：标出段落、时间、地点的变化，或者把一个动作的冲劲带到下一个镜头。

## 克制的规矩
- 一条视频一个转场家族：选擦除，就一直用擦除，方向可以交替。
- 每个段落最多一个动效转场；连续甩镜头不超过 3 次（甩镜头的拍法见 [[whip-pan]]）。
- 转场比镜头短；动作越慢的片子转场越安静。
- 能用画面本身连起来（圆形接圆形、动作接动作）就别加图形，见 [[match-cut]]。

## 常见转场的长度（30 fps，经验值）
| 转场 | 帧数 | 秒 | 性格 |
|---|---|---|---|
| 故障闪切 | 12 | 0.4 | 科技、躁动 |
| 放大模糊 | 18 | 0.6 | 有冲劲 |
| 漏光 | 20 | 0.67 | 温暖、怀旧 |
| 甩镜头 | 26 | 0.87 | 快节奏 |
| 镜头推入 | 28 | 0.93 | 进入细节 |
| 圆形遮罩打开 | 36 | 1.2 | 俏皮 |
| 撕纸 | 36 | 1.2 | 手作、拼贴 |
| 穿过推进 | 40 | 1.33 | 叙事推进 |
| 焦点转移 | 46 | 1.53 | 安静、高端 |
| 颗粒溶解 | 76 | 2.5 | 梦境、回忆 |
节奏快的剪辑把转场压到 8~20 帧；面板擦除 14~20 帧最舒服。

## 怎么做
- **面板擦除**：面板前缘带 60~120 像素的圆角，用先加速后减速的曲线（见 [[easing]]）14~20 帧扫过；下一个画面的文字比边缘晚 2~5 帧跟上；每次换方向。
- **在被盖住时换**：背景、内容都在画面被完全盖住的那几帧里换掉，观众看不到接缝。
- **甩**：6 帧里横移约 1500 像素，带 8 像素运动模糊；超过每帧 30 像素的移动都要加模糊。
- **穿过放大**：前一个镜头 15 帧推到约 1.5 倍、带模糊，在最快处切；下一个镜头从约 1.4 倍落回 1 倍。
- **形变**：一个形状贯穿两个镜头，内容在 6~8 帧的模糊里换掉。
- **光扫**：盖住画面的 40%~60%，别盖满。
- **声音**：每个动效转场都要配「嗖」，音效比画面早 2~3 帧，卡在拍子上（见 [[sound-for-motion]]）。

## 常见错误
- 每个剪辑点都换一种花哨转场（「转场包」综合征）。
- 转场比镜头还长，或者在一句话说到一半时转场。
- 没有声音的转场，看起来像卡了。
- 慢吞吞的擦除拖住了下一个画面的内容。

## 在开拍里
- 剪辑单自带的转场是段上的 `trans`：`cut`、`fade`、`black`、`white`，`trans_dur` 默认 0.5 秒，叠在下一段开头，片长不变。
- 自定义动效（包括自己写的组件）拿不到两段素材本身，所以开拍里的动效转场 = **一个铺满画面、把剪辑点盖住的叠加层**，在被盖住时换镜头。
- 现成的：`chapter-card` 当叠加层就是一次面板擦除（从左扫入、向右扫出）。`title`、`kicker` 写空字符串就只剩一块面板；`background` 给面板颜色。时长 0.8~1.2 秒，`start` = 剪辑点 − 时长的一半；1.2 秒时，剪辑点前后各约 0.34 秒画面被完全盖住。
  `{"kind": "motion", "motion": {"plugin": "remotion", "template": "chapter-card", "props": {"title": "", "kicker": "", "theme": "dark"}}, "start": 11.4, "dur": 1.2}`
- 要圆形遮罩、撕纸之类，写自己的透明组件：中间那几帧铺满，两头露出画面。先用 `remotion_still` 加 `overlay: true` 看最满的那一帧。
- 模板总览见 [[remotion-templates-and-themes]]。

<!-- en -->
A motion transition changes shots with graphics: a panel sweeps across (wipe), a shape opens onto the next picture (mask), one shape becomes another (morph), a zoom through, a whip with blur, a glitch cut. They look great, but **most cuts should be straight cuts** (see [[transitions]]). Use a motion transition for only two jobs: marking a change of section, time or place, or carrying an action's momentum into the next shot.

## Rules of restraint
- One transition family per video: if you chose wipes, keep wiping; alternate the direction.
- At most one motion transition per section; no more than three whips in a row (how to shoot a whip: [[whip-pan]]).
- Transitions are shorter than shots; the calmer the film, the quieter the transitions.
- When the pictures themselves can connect (circle to circle, action to action), skip the graphics; see [[match-cut]].

## Typical lengths (30 fps, rules of thumb)
| Transition | Frames | Seconds | Character |
|---|---|---|---|
| Glitch cut | 12 | 0.4 | techy, restless |
| Zoom blur | 18 | 0.6 | punchy |
| Light leak | 20 | 0.67 | warm, nostalgic |
| Whip pan | 26 | 0.87 | fast-paced |
| Lens zoom | 28 | 0.93 | into a detail |
| Iris wipe | 36 | 1.2 | playful |
| Paper tear | 36 | 1.2 | handmade, collage |
| Push-through | 40 | 1.33 | narrative momentum |
| Focus pull | 46 | 1.53 | calm, premium |
| Grain dissolve | 76 | 2.5 | dreams, memories |
In fast edits squeeze transitions to 8–20 frames; panel wipes feel best at 14–20.

## How
- **Panel wipe**: the panel's leading edge has a 60–120 px rounded curve and sweeps across in 14–20 frames on an ease-in-out curve (see [[easing]]); the next picture's text follows 2–5 frames behind the edge; alternate the direction each time.
- **Swap while covered**: change backgrounds and content during the frames when the picture is fully covered, so no seam shows.
- **Whip**: about 1500 px sideways in 6 frames with 8 px of motion blur; anything moving faster than 30 px a frame needs blur.
- **Zoom through**: push the outgoing shot to about 1.5× over 15 frames with blur and cut at the fastest point; the incoming shot settles from about 1.4× to 1×.
- **Morph**: one shape persists across both shots; the content swaps under a 6–8-frame blur.
- **Light sweep**: cover 40–60% of the frame, not all of it.
- **Sound**: every motion transition gets a whoosh, 2–3 frames ahead of the picture and on the beat (see [[sound-for-motion]]).

## Common mistakes
- A different flashy transition at every cut ("transition pack" syndrome).
- Transitions longer than the shots, or landing in the middle of a sentence.
- Silent transitions: they look like a glitch in playback.
- Slow wipes that hold back the next shot's content.

## In 开拍
- The cut's own transitions are the segment's `trans`: `cut`, `fade`, `black`, `white`; `trans_dur` defaults to 0.5 s and overlaps the start of the next segment without changing the length.
- Motion components (including your own) can't see the two clips, so in 开拍 a motion transition is **a full-frame overlay that covers the cut**, with the shot changing underneath while it's covered.
- Ready-made: `chapter-card` as an overlay is a panel wipe (sweeps in from the left, out to the right). With `title` and `kicker` set to empty strings only the panel remains; `background` sets its colour. Make it 0.8–1.2 s long with `start` = cut time − half its length; at 1.2 s the picture is fully covered for about 0.34 s on each side of the cut.
  `{"kind": "motion", "motion": {"plugin": "remotion", "template": "chapter-card", "props": {"title": "", "kicker": "", "theme": "dark"}}, "start": 11.4, "dur": 1.2}`
- For an iris, a paper tear and the like, write your own transparent component that fills the frame in its middle frames and reveals the picture at both ends. Check the fullest frame with `remotion_still` and `overlay: true`.
- All templates: [[remotion-templates-and-themes]].
