---
id: product-launch-motion
title: 产品发布动效片
title_en: Product launch films
topic: motion
tags: [产品发布, 动效, 界面演示]
sources: [charlie947/motion-graphics-skills, AbubakrChan/product-launch-motion, Tejashmakwana/motionmaxxing, Vincentwei1021/video-shotcraft]
---
产品发布动效片是 30~60 秒、跟着音乐剪的「产品在干活」：软件界面在动、设备在转、功能一拍一个。它和真人带货（见 [[product-ad]]）不同：不靠人推荐，靠把产品真实的样子拍得漂亮、讲得清楚。适合新产品、新功能上线、应用商店预览、官网首屏、B站和视频号的产品介绍；抖音直接卖货通常真人口播更好。

## 结构：7 拍，30~45 秒
| 时间 | 这一拍 |
|---|---|
| 0~4 秒 | 钩子：用户的痛点，或产品最惊艳的一瞬 |
| 4~9 秒 | 证明：产品正在把这件事做成 |
| 9~17 秒 | 核心流程完整走一遍 |
| 17~22 秒 | 细节和质感 |
| 22~32 秒 | 怎么做到的：最多 3 个功能，一拍一个 |
| 32~38 秒 | 一个真实的数字 |
| 38~45 秒 | 名字 + 去哪里获取，停 3 秒以上 |
另一种是苹果发布会式：6~8 个场景，每个约 2.5 秒，一个场景一句话。

## 怎么做
- **先定音乐**：约 120 BPM（每拍 15 帧），把每一拍标出来，最大的那个画面落在音乐的爆发点上（见 [[cut-to-the-beat]]）。
- **用真界面**：录屏或真截图，光标点下去、结果出来。镜头推进到要看的那块，放大 1.3~1.8 倍，别让整个屏幕缩成一小块、字看不清。
- **一个形状贯穿到底**：同一张卡片、同一台设备从这拍变到下一拍，内容在 6~8 帧的快速模糊里换掉，比硬切更像一个整体。
- **在运动中切**，几乎不用淡入淡出；弹簧只带 2%~3% 的过冲。
- **一拍一个功能，屏幕上 3~5 个词**。让画面证明，别靠形容词（见 [[show-dont-tell]]）。
- **声音**：移动配「嗖」，点击配「咔」，落点配低频（见 [[sound-for-motion]]）。
- **品牌**：一个主题、一套品牌色贯穿全片（见 [[brand-kit]]）。

## 别做的
打字机标题、到处发光、弹来弹去、文字渐变、粒子特效、假的用户评价、编出来的数字、取景框和时间码之类的装饰、「标题 + 三个要点」的幻灯片版式、没有意义的口号、什么都不动的空档。

## 例子：AI 写周报应用，40 秒
空白文档、光标在闪，字幕「写周报要多久？」（0~4 秒）→ 输入一句话，周报逐段出现（4~9 秒）→ 完整流程：选模板、改一句、导出（9~17 秒）→ 排版细节特写（17~22 秒）→ 三个功能各一拍（22~32 秒）→ 一个真实的内测数字（32~38 秒）→ Logo + 「应用商店搜索 ××」停 3 秒（38~42 秒）。

## 常见错误
- 只放功能列表，从头到尾看不到产品真的在用。
- 屏幕录像不放大，手机上什么也看不清。
- 每个转场都不一样，镜头手持晃动（发布片里不要晃）。
- 全屏重击超过 3 次，重点就不是重点了。

## 在开拍里
- 录屏当片段：`{"src": "media/screen.mp4", "in": 12, "dur": 3, "speed": 1.5, "move": "in"}`；竖屏裁切时用 `focus` 保住要看的区域，如 `{"x": 0.7, "y": 0.3}`，或随时间移动的关键帧。
- 产品：`product-3d`（.glb 模型或抠好的透明 PNG，配 `pedestal`）；名字用 `text-3d`；结尾用 `logo-3d`（见 [[depth-and-3d]]）。主题选 tech 或 light，每个动效给同一个品牌 `color`。
- 功能文字：`key-points` 叠加层，或文字叠加层 `"style": "title"`。
- 没有实拍的产品画面时，用 `ai_image` 或 `ai_video` 以产品真图做参考（`images` 第一张是起始画面），见 [[product-shots-ai]]。
- 音乐放 `music`，调 `start` 让爆发点对上最大的画面；点击、嗖声放 `sounds`。
- 开拍的剪辑单只有 9:16、16:9、1:1 三种画幅：官网和 B站出 16:9，抖音和 Reels 另出一版 9:16。

<!-- en -->
A product launch film is 30–60 seconds of the product at work, cut to music: the software interface moving, the device turning, one feature per beat. It differs from a creator-style product ad (see [[product-ad]]): nobody vouches for it; it wins by showing the real product beautifully and clearly. It fits new products and features, app store previews, landing-page heroes, and launch posts on X, YouTube or LinkedIn; direct selling on TikTok usually works better with a person talking.

## Structure: 7 beats, 30–45 seconds
| Time | Beat |
|---|---|
| 0–4 s | Hook: the user's pain, or the product's most striking moment |
| 4–9 s | Proof: the product doing exactly that |
| 9–17 s | The core flow, start to finish |
| 17–22 s | Details and quality |
| 22–32 s | How it works: three features at most, one per beat |
| 32–38 s | One real number |
| 38–45 s | Name + where to get it, held 3 s or more |
The alternative is the keynote style: 6–8 scenes of about 2.5 s each, one sentence per scene.

## How
- **Music first**: about 120 BPM (15 frames a beat); mark the beats and land the biggest visual on the drop (see [[cut-to-the-beat]]).
- **Real interface**: screen recordings or real screenshots; a cursor clicks, the result appears. Push in on the part that matters, 1.3–1.8×; never shrink a whole screen into an unreadable thumbnail.
- **One continuous shape**: the same card or device transforms from beat to beat, its content swapping under a 6–8-frame blur; it feels like one object instead of a slideshow.
- **Cut on motion**, fade almost nothing; springs overshoot by 2–3% at most.
- **One feature per beat, 3–5 words on screen.** Let the picture prove it, not adjectives (see [[show-dont-tell]]).
- **Sound**: a whoosh for moves, a click for taps, a low hit for landings (see [[sound-for-motion]]).
- **Brand**: one theme and one set of brand colours across the film (see [[brand-kit]]).

## Never
Typewriter headlines, glow everywhere, bouncing, gradient text, particle effects, fake testimonials, invented numbers, viewfinder-and-timecode decoration, slide layouts of a title plus three bullets, empty slogans, dead time where nothing moves.

## Example: an AI status-report app, 40 seconds
An empty document with a blinking cursor, caption "How long does your weekly report take?" (0–4 s) → one sentence typed, the report appears section by section (4–9 s) → the full flow: pick a template, edit a line, export (9–17 s) → close-ups of the layout (17–22 s) → three features, one beat each (22–32 s) → one real number from the beta (32–38 s) → logo + "Search for … on the App Store", held 3 s (38–42 s).

## Common mistakes
- A list of features without ever showing the product in use.
- Screen recordings left at full size: nothing is readable on a phone.
- A different transition every time; handheld shake (launch films don't shake).
- More than three full-frame hits: the emphasis stops meaning anything.

## In 开拍
- A screen recording as a segment: `{"src": "media/screen.mp4", "in": 12, "dur": 3, "speed": 1.5, "move": "in"}`; when cropping to 9:16, keep the important area with `focus`, e.g. `{"x": 0.7, "y": 0.3}`, or keyframes that move over time.
- The product: `product-3d` (a .glb model or a cut-out transparent PNG, with `pedestal`); the name in `text-3d`; `logo-3d` for the ending (see [[depth-and-3d]]). Pick the tech or light theme and give every motion the same brand `color`.
- Feature text: a `key-points` overlay, or text overlays with `"style": "title"`.
- With no real footage of the product, use `ai_image` or `ai_video` with a real product photo as reference (the first of `images` is the starting frame); see [[product-shots-ai]].
- Put the track in `music` and set its `start` so the drop meets the biggest visual; clicks and whooshes go in `sounds`.
- Cuts come in 9:16, 16:9 and 1:1 only: make 16:9 for the website and YouTube, and a separate 9:16 version for TikTok and Reels.
