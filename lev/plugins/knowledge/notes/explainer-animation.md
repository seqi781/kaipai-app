---
id: explainer-animation
title: 讲解动画
title_en: Explainer animation
topic: motion
tags: [讲解, 动画, 视觉比喻]
sources: [iart-ai/motion-skills, Alisa0808/vox-director, BusyBee3333/animated-explainer-skills, XiaoyeCodes/code-animation-prompts, lemomo-ai/lemo-opuscar]
---
讲解动画用画面把一个抽象的道理讲明白：利率、算法、历史事件、身体怎么运作。它不是「旁白配插图」，而是每一句话都有一个画面在**演**这句话（见 [[show-dont-tell]]）。讲解视频的整体写法见 [[explainer]]，这篇讲动画怎么做。

## 结构：问题 → 答案 → 机制 → 回报
| 部分 | 占比 | 60 秒里 |
|---|---|---|
| 问题：一个反常、具体的问题 | 20% | 0~12 秒 |
| 一句话答案 | 15% | 12~21 秒 |
| 机制：怎么回事，一步一步 | 45% | 21~48 秒 |
| 回报：这和你有什么关系 | 20% | 48~60 秒 |
开头 3 秒内抛出问题；开头的画面最好和高潮的画面呼应。

## 选一种画风，全片不换
| 画风 | 样子 | 适合 |
|---|---|---|
| 白板手绘 | 白底黑线，线条一笔一笔画出来 | 流程、概念、教学 |
| 纸片拼贴（Vox 式） | 老照片、报纸、撕边纸、手写圈注 | 新闻、历史、社会话题 |
| 扁平插画（Kurzgesagt 式） | 鲜艳扁平、圆润小人、深色背景 | 科学、宏大话题 |
| 数学图形（3Blue1Brown 式） | 黑底、图形连续变形 | 数学、算法 |
| 火柴人 | 极简线条 | 轻松讲道理 |
更多纯代码画风见 [[code-video-styles]]，生图生视频怎么定画风见 [[stylized-and-anime]]。

## 视觉比喻
- **全片一个比喻**：利率是水龙头，带宽是高速公路，免疫系统是保安。换来换去观众会乱。
- 抽象的东西变成看得见的物件；人群用小人表示，「一个小人 = 100 万人」。
- 数字用数据卡，一拍一个数。

## 节奏
- 旁白定节奏：中文每秒约 4~5 个字（经验值），英文约 2.3 词；每个画面时长 ≈ 这句话的时长 + 0.4 秒。没有旁白的画面至少停 1 秒。
- 每个镜头 3~6 秒，别超过约 7 秒；30 秒片子 6~8 拍，60 秒 10~12 拍，一拍两个镜头。
- 旁白念出一个名词的前后 1.5 秒内，画面上就要出现它；超过 4 秒画面没变化就是观众离开的地方（见 [[retention-curve]]）。
- 镜头动作要变化：推、拉、横移、静止交替，不要每个都慢推。
- 主体占画面宽度约 80%；一屏最多 6 个字左右的关键词。

## 常见错误
- 旁白在讲 A，画面在放 B，或者画面只是装饰。
- 一个片子里三种画风。
- 每个画面都塞满文字，等于把稿子贴上屏幕。
- 比喻太多、太跳。
- 没先看静帧就把每张图都做成视频，钱花了画风却不一致。

## 一次实测学到的（2026-12-10）
照一条 578 万播放的 3D 人体科普短片，做了一条中文的「切洋葱为什么会流泪」：
- **看不见的东西给颜色，每张首帧都写同样的颜色**。比如原料是金色、酶是蓝色、催泪气是黄绿色，观众一下就能跟上。同一个结构（同一个细胞）用参考图保持一样。
- **先配音，再按每个字的时间切画面**：一个节拍一条生成片段。11 条一次都能用，视频花了 2.65 元。
- **动作要落在某个字上**：同一条片段拆成两段，前段慢放憋住，后段原速爆发。
- **拆这类片子，镜头数会偏少**：它们多半靠连续推拉、在身上「开窗」穿进去、变形来换场景，这些不算换镜头。看节奏要出每秒 4 帧的接触表，自己数画面节拍（那条片子测出 7 个镜头，实际约 12 拍）。

## 在开拍里
1. 先写旁白（见 [[voiceover-writing]]），用 `ai_voice` 或本地的 `kokoro_speak`、`piper_speak` 配音，再 `transcribe` 拿到每句话的时间。
2. 定画风：一句固定的风格描述放进每条 `ai_image` 提示词；有吉祥物就用 `reference_images` 保持长相一致。先出全部静帧，看过再用 `ai_video`（2~10 秒，`images` 第一张是起始画面，每秒 ¥0.05）让需要动的镜头动起来。
3. 剪辑单：每句话一段，照片段用 `move`（in、out 交替）加运镜；旁白放 `sounds`；`"captions": "auto"` 自动出字幕。
4. 结构和数据：`chapter-card` 分段，`key-points` 列要点，`data-bars` 放数字，`compare-card` 做对比；同一个主题（人文话题用 paper，科普用 dark 或 light）。复杂图解写自己的 Remotion 组件。

<!-- en -->
Explainer animation makes an abstract idea clear with pictures: interest rates, an algorithm, a historical event, how the body works. It isn't narration over illustrations: every line of the script has a picture **acting it out** (see [[show-dont-tell]]). How to write the explainer as a whole: [[explainer]]; this note is about the animation.

## Structure: problem → answer → mechanism → payoff
| Part | Share | In 60 seconds |
|---|---|---|
| Problem: a surprising, specific question | 20% | 0–12 s |
| The answer in one sentence | 15% | 12–21 s |
| Mechanism: how it works, step by step | 45% | 21–48 s |
| Payoff: why it matters to you | 20% | 48–60 s |
State the problem within 3 s; ideally the opening picture rhymes with the climax.

## Pick one style and keep it
| Style | Look | Fits |
|---|---|---|
| Whiteboard | black lines on white, drawn stroke by stroke | processes, concepts, teaching |
| Paper collage (Vox-like) | archive photos, newsprint, torn paper, hand-drawn circles | news, history, society |
| Flat illustration (Kurzgesagt-like) | bright flat shapes, rounded little figures, dark backdrops | science, big-picture topics |
| Math graphics (3Blue1Brown-like) | black background, shapes morphing continuously | maths, algorithms |
| Stick figures | minimal lines | light-hearted ideas |
More styles drawn purely in code: [[code-video-styles]]; setting a style for generated images and video: [[stylized-and-anime]].

## Visual metaphors
- **One metaphor per film**: interest rates as a tap, bandwidth as a highway, the immune system as security guards. Switching metaphors loses people.
- Turn the abstract into objects you can see; show populations as little figures, "one figure = one million people".
- Numbers go on data cards, one per beat.

## Pacing
- The voice sets the pace: English narration runs about 2.3 words a second, Chinese about 4–5 characters (rules of thumb); each picture lasts about as long as its line plus 0.4 s. A beat without voice holds at least 1 s.
- Shots of 3–6 s, never beyond about 7 s; a 30-second film has 6–8 beats, a 60-second one 10–12, two shots per beat.
- When the narrator names something, it appears on screen within 1.5 s; more than 4 s without a visual change is where viewers leave (see [[retention-curve]]).
- Vary the camera: push, pull, pan and hold in turn, not a slow push on every shot.
- The subject fills about 80% of the frame width; no more than about six key words on screen at once.

## Common mistakes
- The voice says A while the picture shows B, or the picture is mere decoration.
- Three styles in one film.
- Screens full of text: the script pasted onto the picture.
- Too many metaphors, jumping between them.
- Animating every image before reviewing the stills: money spent, and the style still drifts.

## What one real run taught (2026-12-10)
Remaking a 3D body explainer with 5.8M views as a Chinese short on why cutting onions makes you cry:
- **Give invisible things a colour, and write the same colours into every starting frame**: raw material gold, enzyme blue, tear gas yellow-green, and viewers follow at once. Keep one structure (the same cell) the same with a reference image.
- **Voice first, then cut the pictures on the word timings**: one generated clip per beat. All 11 were usable on the first try; the clips cost ¥2.65.
- **To land an action on a word**, split one clip into two segments: the first slowed down, holding, the second at normal speed, bursting.
- **Breaking down films like this, the shot count comes out low**: they change scene mostly with continuous pushes, "windows" into the body and morphs, which aren't shot changes. For the pace, make a contact sheet at 4 frames a second and count the visual beats yourself (that film measured 7 shots; it has about 12 beats).

## In 开拍
1. Write the voice-over first (see [[voiceover-writing]]); voice it with `ai_voice` or the local `kokoro_speak` / `piper_speak`, then `transcribe` it to get each line's timing.
2. Set the style: one fixed style sentence in every `ai_image` prompt; for a mascot, keep it consistent with `reference_images`. Make all the stills first, review them, then bring the shots that need to move to life with `ai_video` (2–10 s; the first of `images` is the starting frame; ¥0.05 a second).
3. The cut: one segment per line; photo segments get `move` (alternate `in` and `out`); the voice goes in `sounds`; `"captions": "auto"` adds subtitles.
4. Structure and data: `chapter-card` between sections, `key-points` for lists, `data-bars` for numbers, `compare-card` for comparisons, all in one theme (paper for culture and history, dark or light for science). Write your own Remotion component for complex diagrams.
