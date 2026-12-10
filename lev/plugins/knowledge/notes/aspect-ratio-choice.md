---
id: aspect-ratio-choice
title: 画幅选择
title_en: Choosing the aspect ratio
topic: color
tags: [画幅, 竖屏, 横屏]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, haidrrrry/claude-remotion-skill, charlie947/motion-graphics-skills]
---
画幅决定视频能发在哪、画面怎么构图。先想清楚**主要发在哪个平台**，再定画幅；同一个内容要发多个平台时，按最重要的那个拍或生成，其余的另出版本。

## 按平台（2026 年的情况）
| 画幅 | 像素 | 主要去处 | 适合 |
|---|---|---|---|
| 9:16 竖屏 | 1080×1920 | 抖音、快手、视频号、小红书视频、TikTok、Reels、Shorts | 人物、口播、单个主体、手机原生内容 |
| 16:9 横屏 | 1920×1080 | B站、YouTube、官网、电视 | 风景、多人、录屏教程、长视频 |
| 1:1 方形 | 1080×1080 | 朋友圈和各类信息流、电商商品视频 | 产品、图文、横竖都要兼顾 |
| 4:5、3:4 | 1080×1350、1080×1440 | Instagram 信息流（4:5）、小红书图文笔记（3:4 常见） | 在信息流里多占屏幕 |
| 2.39:1 宽银幕 | 约 1920×803（在 16:9 里加黑边） | 电影感短片、预告 | 史诗感、风景、情绪片 |
各平台多长合适，见 [[length-by-platform]]。

## 按内容
- 一个人对着镜头说话：9:16。
- 风景、多人、大动作、电脑录屏：16:9。
- 信息流里的产品、左右对比：1:1。
- 有电影野心的情绪短片：2.39:1 放在 16:9 里（电影感的其他要素见 [[film-looks]]）。

## 每种画幅怎么构图
- **9:16**：一个主体，放中间或上三分之一，眼睛在上三分之一线附近；多用纵向的动作（人朝镜头走、上下摇）。底部约五分之一和右侧一列会被平台的标题、按钮挡住，字放在中间区域（见 [[safe-zones]]）。
- **16:9**：三分法、横向运动、双人镜头、留白（见 [[composition-basics]]）。
- **1:1**：居中、对称。
- **2.39:1**：大面积留白、水平线条、大景里的小人物。

## 一份素材，多个版本
- 从 16:9 裁 9:16，只剩中间约 32% 的宽度：主体必须在中间三分之一，否则会被裁掉。
- 开拍生成的视频是 720p：16:9 的生成画面裁成 9:16 只剩约 405×720，放大到 1080×1920 会很糊。**要竖屏就直接按 9:16 生成。**
- 生成时提示词里的画面描述不要和画幅打架（见 [[aspect-ratio-in-prompts]]）。
- 多个版本怎么管理、怎么比较效果，见 [[versions-and-ab]]。

## 常见错误
- 横屏视频直接发抖音：上下大黑边，画面只剩一小条。
- 竖屏视频发在 B站、YouTube 长视频区：左右大黑边。
- 横屏素材裁成竖屏，主体被裁出画。
- 字幕、标题压在平台按钮下面。
- 竖屏加宽银幕黑边，浪费屏幕。

## 在开拍里
- 剪辑单的 `aspect` 只有三种：`"9:16"`（1080×1920）、`"16:9"`（1920×1080）、`"1:1"`（1080×1080）。
- 生成时 `ai_image`、`ai_video` 的 `aspect_ratio` 和剪辑单一致；它们支持 13 种：16:9、9:16、1:1、4:3、3:4、3:2、2:3、5:4、4:5、21:9、9:21、2:1、1:2。
- 横屏素材放进竖屏：`"fit": "cover"`（默认，裁满）配 `focus` 保住主体，主体会移动就写随时间变化的关键帧；或者 `"fit": "blur"`（完整画面放中间，上下是模糊背景，适合录屏、风景）。
- 宽银幕：`ai_video` 用 21:9 生成，放进 16:9 的剪辑单，段上写 `"fit": "contain"`。整条片子有 look 时，黑边也会被调色（`film` 会把它抬成深灰）。
- 要 4:5 或 3:4：先出 9:16，再用 Bash 里的 ffmpeg 居中裁成 1080×1350 或 1080×1440（`crop=1080:1350`）。默认位置的字幕离底边只有 10%，会被裁掉；出 9:16 时把 `caption_pos` 设成 `"lower"`（离底边 26%）或 `"middle"`。
- 每个平台一个版本：用同样的片段另做一份不同 `aspect` 的剪辑单。

<!-- en -->
The aspect ratio decides where a video can be posted and how it's composed. First settle **the main platform**, then the ratio; when the same content goes to several platforms, shoot or generate for the most important one and make other versions from it.

## By platform (as of 2026)
| Ratio | Pixels | Main destinations | Fits |
|---|---|---|---|
| 9:16 vertical | 1080×1920 | TikTok, Reels, Shorts, Douyin, Xiaohongshu video | people, talking heads, a single subject, phone-native content |
| 16:9 horizontal | 1920×1080 | YouTube, Bilibili, websites, TV | landscapes, groups, screen-recorded tutorials, long-form |
| 1:1 square | 1080×1080 | social feeds, shop product videos | products, text-and-picture posts, a compromise between both |
| 4:5, 3:4 | 1080×1350, 1080×1440 | Instagram feed (4:5), Xiaohongshu photo notes (3:4 is common) | taking more of the screen in a feed |
| 2.39:1 widescreen | about 1920×803 (letterboxed in 16:9) | cinematic shorts, trailers | epic scale, landscapes, mood pieces |
Lengths per platform: [[length-by-platform]].

## By content
- One person talking to camera: 9:16.
- Landscapes, groups, big action, screen recordings: 16:9.
- Products in a feed, side-by-side comparisons: 1:1.
- A mood piece with cinematic ambitions: 2.39:1 inside 16:9 (other ingredients of the look: [[film-looks]]).

## Composing for each ratio
- **9:16**: one subject, centred or in the upper third, eyes near the upper-third line; favour vertical movement (people walking toward camera, tilts). The bottom fifth and a column on the right sit under the platform's caption and buttons, so keep text in the middle zone (see [[safe-zones]]).
- **16:9**: rule of thirds, horizontal movement, two-shots, negative space (see [[composition-basics]]).
- **1:1**: centred, symmetrical.
- **2.39:1**: wide negative space, horizontal lines, small figures in big landscapes.

## One source, several versions
- Cropping 9:16 out of 16:9 keeps only the middle 32% or so of the width: the subject must sit in the central third or it's gone.
- 开拍's generated video is 720p: a 16:9 generation cropped to 9:16 leaves about 405×720, which turns very soft when scaled to 1080×1920. **For vertical, generate in 9:16.**
- Don't let the picture described in the prompt fight the ratio (see [[aspect-ratio-in-prompts]]).
- Managing and comparing versions: [[versions-and-ab]].

## Common mistakes
- Posting a horizontal video to TikTok: big bars above and below, the picture a thin strip.
- Posting vertical video as long-form on YouTube: big bars on both sides.
- Cropping horizontal footage to vertical and losing the subject.
- Captions and titles under the platform's buttons.
- Widescreen bars on a vertical video, wasting the screen.

## In 开拍
- The cut's `aspect` has three options: `"9:16"` (1080×1920), `"16:9"` (1920×1080), `"1:1"` (1080×1080).
- When generating, match `ai_image` / `ai_video` `aspect_ratio` to the cut; they support 13: 16:9, 9:16, 1:1, 4:3, 3:4, 3:2, 2:3, 5:4, 4:5, 21:9, 9:21, 2:1, 1:2.
- Horizontal footage in a vertical cut: `"fit": "cover"` (the default, fills by cropping) with `focus` to keep the subject, using keyframes over time if the subject moves; or `"fit": "blur"` (the whole picture in the middle over a blurred copy, good for screen recordings and landscapes).
- Widescreen: generate with `ai_video` at 21:9, put it in a 16:9 cut with `"fit": "contain"` on the segment. If the cut has a look, the bars get graded too (`film` lifts them to dark grey).
- For 4:5 or 3:4: export 9:16, then centre-crop to 1080×1350 or 1080×1440 with ffmpeg through Bash (`crop=1080:1350`). Captions in the default position sit only 10% above the bottom edge and get cut off, so set `caption_pos` to `"lower"` (26% up) or `"middle"` for that export.
- One version per platform: make another cut with the same segments and a different `aspect`.
