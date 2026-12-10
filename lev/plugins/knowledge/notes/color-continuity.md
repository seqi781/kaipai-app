---
id: color-continuity
title: 镜头间色彩统一
title_en: Color continuity
topic: color
tags: [色彩统一, 匹配, AI 镜头]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, Alisa0808/vox-director, sarpstar/cinecode]
---
相邻的镜头要看起来是同一个地方、同一时间、同一台机器拍的，除非故事本身换了时间或地点。白平衡、亮度、饱和度忽冷忽热，观众会出戏，和穿帮是一回事（见 [[continuity]]）。

## AI 镜头为什么特别容易乱
每次生成都自己决定光线、色温、对比；换模型、换种子、文生视频和图生视频混用，颜色都会跳。所以 AI 片子的色彩统一，**主要靠生成之前，而不是生成之后**。

## 先防：生成之前定好「色彩母体」
1. 定一个色彩基础：配色、光的方向和冷暖、一天中的时间、对比、饱和度、质感，写进风格描述，每条提示词原样带上（见 [[style-consistency]]）。
2. 先出起始画面（见 [[starting-frame-first]]）：所有关键帧先用图片生成，排在一起比，偏得厉害的重做，再拿通过的图去做视频。
3. 把已经通过的画面当参考图，让下一张跟着它（见 [[reference-images]]）。
4. 同一场戏尽量用同一个模型、同一个时间段和光线；要换时间，就有意地换，让观众看得出是换了。

## 再修：生成之后对颜色
1. 选一个「主镜头」（最好看、最重要的那个）当标准。
2. 按顺序对：亮度（人脸亮部）→ 白平衡（白色、灰色的东西）→ 对比 → 饱和度（方法见 [[color-grading-basics]]）。
3. 重点看肤色：同一个人在不同镜头里，肤色差一点观众就会察觉。
4. 每个镜头都对齐之后，整条片子再套一个 look 或一张查色表（见 [[luts]]）。
5. 顺序不能反：look 会放大差异，盖不住差异。

## 怎么检查
- 看小样时专门盯着剪辑点：切过去的那一下颜色有没有跳。
- 做一张缩略图拼图一眼对比：`ffmpeg -i 小样.mp4 -vf "fps=1/2,scale=320:-1,tile=6x3" -frames:v 1 sheet.jpg`，读图看哪几格偏了。

## 常见错误
- 每段各用一个 look，想靠它掩盖差异。
- 混用不同来源的照片和视频，不做校正。
- 一个素材库镜头颜色明显不同，夹在中间。
- 没有理由地白天、夜晚来回跳。

## 在开拍里
- 整条片子一个 look：剪辑单顶层写 `"look": "film"` 或 `"look": "media/luts/<文件>.cube"`。
- 剪辑单没有单段的曝光、白平衡调节。偏了的镜头两种修法：用 `ai_image` 或 `ai_video` 以主镜头为参考重新生成（`ai_video` 的 `images` 第一张是起始画面）；或者用 Bash 里的 ffmpeg（`eq=brightness=0.03:saturation=0.95`、`colortemperature=temperature=5500`）修好另存进 `media/`。
- 段上的 `look` 是给有意的变化用的（回忆、梦境），不是用来修差异的；而且段上写 `none` 取消不了整条的 look。
- 整条的 look 也会给动效片段调色，动效和画面一起变色；不想要就把 look 写在素材段上。动效之间的统一靠同一个主题（见 [[remotion-templates-and-themes]]）。

<!-- en -->
Neighbouring shots should look as if they were filmed in the same place, at the same time, on the same camera, unless the story itself moves in time or place. White balance, brightness or saturation jumping around pulls viewers out, just like a continuity error (see [[continuity]]).

## Why AI shots drift so easily
Every generation decides its own light, colour temperature and contrast; switching models or seeds, or mixing text-to-video with image-to-video, makes colours jump. So colour continuity in AI films comes **mostly from before generation, not after it**.

## Prevent: set a colour base before generating
1. Decide the colour base: palette, light direction and warmth, time of day, contrast, saturation, texture. Write it into the style description and paste it unchanged into every prompt (see [[style-consistency]]).
2. Make starting frames first (see [[starting-frame-first]]): generate all key frames as images, lay them side by side, redo the outliers, and only then turn the approved images into video.
3. Use frames you've already approved as reference images so the next one follows them (see [[reference-images]]).
4. Within one scene, keep one model, one time of day and one light; if time changes, change it deliberately so viewers can see it changed.

## Fix: match colour after generation
1. Pick a hero shot (the best-looking, most important one) as the standard.
2. Match in order: brightness (the lit side of faces) → white balance (white and grey objects) → contrast → saturation (method: [[color-grading-basics]]).
3. Watch skin above all: the same person with slightly different skin in two shots is noticed at once.
4. Once every shot is matched, put one look or one LUT over the whole cut (see [[luts]]).
5. Never the other way round: a look magnifies differences, it doesn't hide them.

## How to check
- Watching the preview, stare at the cuts: does the colour jump at the moment of the cut?
- Make a contact sheet to compare at a glance: `ffmpeg -i preview.mp4 -vf "fps=1/2,scale=320:-1,tile=6x3" -frames:v 1 sheet.jpg`, then read the image and spot the cells that drift.

## Common mistakes
- A different look on each segment, hoping it hides the differences.
- Mixing photos and clips from different sources without correcting them.
- One stock shot with clearly different colour sitting in the middle.
- Jumping between day and night for no reason.

## In 开拍
- One look for the whole video: `"look": "film"` or `"look": "media/luts/<file>.cube"` at the top level of the cut.
- The cut has no per-segment exposure or white balance. Two ways to fix an outlier: regenerate it with `ai_image` or `ai_video` using the hero shot as reference (the first of `ai_video`'s `images` is the starting frame); or correct it with ffmpeg through Bash (`eq=brightness=0.03:saturation=0.95`, `colortemperature=temperature=5500`) and save the result in `media/`.
- A segment `look` is for deliberate changes (flashbacks, dreams), not for fixing mismatches; and `none` on a segment can't cancel the cut's look.
- A cut-wide look also grades motion segments, so graphics shift with the footage; if you don't want that, put the look on the footage segments. Motion stays consistent through one theme (see [[remotion-templates-and-themes]]).
