---
id: storyboard
title: 故事板
title_en: Storyboards
topic: camera
tags: [故事板, 首帧, 前期]
sources: [wuwangzhang1216/DirectorSKILL, eternityspring/shuohao-skills, lemomo-ai/lemo-opuscar, dacnay816y62-hub/cinema-dna-21x9x3]
---
故事板是一格一格的画面，一个镜头一格，在拍之前就让人看到这条视频：构图、景别、角度、谁在哪。用 AI 做视频时，它不只是计划：每一格可以直接当视频的首帧，故事板做完，生成就完成了一半。

## 为什么先画再生成
- **便宜**：一张图 ¥0.03，一条 5 秒的视频 ¥0.25（2026 年的价格）。构图、人物、连贯性的问题，在图上改最省钱。
- **视频修不好首帧的错**：首帧里的手多了一根指头、人站错了边，生成的视频只会让这个错误动起来。图不对，就别往下走。
- **一眼看完整条**：把所有格子排在一起，景别是否单调、方向是否连得上、颜色是否统一，比读文字清楚得多。

## 每一格画什么
- 格子要当首帧，就画这个镜头**开始**的样子，不是高潮：视频从这一帧开始动。想要的高潮要在格子里「正要发生」：手已经伸向门把、人已经转过一半。
- 一格只做一件事：动作前的一瞬、动作后的一瞬、一次揭示、一个人占上风、一条线索。
- 写清每个人此刻的位置和朝向（谁在左、看向哪），下一格接得上（见 [[axis-180-rule]]）。

## 两种故事板
- **草图版**：只为看构图和节奏，快。提示词如「松散的铅笔分镜草图，灰色淡彩，没有颜色，没有文字、箭头和边框」/「loose graphite storyboard drawing, grey wash, no colour, no text, no arrows, no panel border」。草图不能当首帧，否则视频也会是草图。
- **成片版**：直接按成片的样子画，用和视频一样的画幅，可以直接当首帧。大多数时候直接做这一种。

## 保持一致
- 每一格都带上同一组参考图：人物、地点、关键道具（见 [[reference-images]]）。
- 人物外貌、服装、光、风格写成固定的句子，原样贴进每一格的提示词（见 [[character-consistency]]、[[style-consistency]]）。
- 同一场戏里，把上一格放进下一格的参考图，一格接一格。
- 每一格的提示词最后都加：「画面中不要文字、水印、边框，一张完整的满版画面。」/「No text, no watermark, no borders: a single clean full-bleed frame.」
- 先做前三四格给人看，确认了风格再做剩下的。

## 检查清单
- 是不是同一个世界、同一张脸、同样的大小关系？
- 有没有多出来的人、多出来的手指？
- 画幅对不对？字要放的地方是不是空着（见 [[safe-zones]]）？
- 相邻两格景别、角度有没有变化？

## 竖屏和横屏
直接按成片的画幅出图：首帧必须和视频的画幅一样。别把横屏的格子裁成竖屏，构图会坏，也不清楚。6 到 9 格排成一张总览，每格下面写号、景别、时长、台词，适合给人一次看完。

## 在开拍里
1. **出格子**：分镜表每一行一张 `ai_image`，`aspect_ratio` 和剪辑单一样，`reference_images` 放人物和场景图（最多 10 张），`name` 用行号（见 [[shot-list]]）。竖屏要用 `muse-image`，`codex-image` 只有 1:1、3:2、2:3。
2. **做动态预览**：用这些图先出一版剪辑单，每段的 `src` 是一张格子，`dur` 照分镜表，`move` 暗示运镜，`text` 放台词，看 540p 预览，节奏不对先在这里改。
3. **生成视频**：确认过的格子放进 `ai_videos` 每条的 `images` 第一张，当首帧（见 [[starting-frame-first]]）。
4. **换成视频**：用 `cut_edit` 把每段的 `src` 换成生成好的视频，段的 id 不变，时间线的结构原样保留。

<!-- en -->
A storyboard is a run of frames, one per shot, that lets people see the video before it is made: composition, size, angle, who is where. When making video with AI it is more than a plan: each frame can serve directly as a clip's starting frame, so a finished storyboard is half the generation done.

## Why draw before generating
- **It's cheap.** An image costs ¥0.03, a 5-second clip ¥0.25 (as of 2026). Problems with composition, characters and continuity are cheapest to fix on an image.
- **Video can't fix a bad starting frame.** If the first frame has an extra finger or someone on the wrong side, the video just animates the mistake. If the frame is wrong, don't go on.
- **You see the whole video at once.** Laid side by side, frames show whether sizes are monotonous, directions connect and colours agree far more clearly than text.

## What each frame shows
- If a frame will be a starting frame, draw the shot's **start**, not its climax: the video moves on from this frame. The climax should be "about to happen" in the frame: the hand already reaching for the door handle, the person already half turned.
- Each frame does one job: the instant before a move, the instant after, a reveal, someone gaining the upper hand, a clue.
- Note each person's current position and facing (who's on the left, looking where) so the next frame follows on (see [[axis-180-rule]]).

## Two kinds of storyboard
- **Sketch boards**, fast, for judging composition and rhythm only. A prompt like "loose graphite storyboard drawing, grey wash, no colour, no text, no arrows, no panel border" / 「松散的铅笔分镜草图，灰色淡彩，没有颜色，没有文字、箭头和边框」. Sketches can't be starting frames, or the video comes out as a sketch too.
- **Final-look boards**, drawn as the finished video will look and in the same aspect ratio, ready to use as starting frames. Most of the time, go straight to these.

## Keeping it consistent
- Give every frame the same set of reference images: characters, location, key props (see [[reference-images]]).
- Write appearance, wardrobe, light and style as fixed sentences and paste them verbatim into every frame's prompt (see [[character-consistency]], [[style-consistency]]).
- Within a scene, add the previous frame to the next frame's references, chaining one to the next.
- End every frame's prompt with "No text, no watermark, no borders: a single clean full-bleed frame." / 「画面中不要文字、水印、边框，一张完整的满版画面。」
- Show the first three or four frames for approval, and make the rest once the style is settled.

## Checklist
- Same world, same face, same size relationships?
- Any extra people or extra fingers?
- The right aspect ratio, with space kept clear where text will go (see [[safe-zones]])?
- Do adjacent frames change size or angle?

## Vertical and horizontal
Make the frames in the final aspect ratio from the start: a starting frame must match the video's aspect ratio. Don't crop 16:9 frames to 9:16; the composition breaks and the image goes soft. Six to nine frames tiled on one overview sheet, each with its number, size, duration and line underneath, let someone review everything in one look.

## In 开拍
1. **Make the frames.** One `ai_image` per shot-list row, with the cut's `aspect_ratio`, character and location images in `reference_images` (up to 10) and the row number as `name` (see [[shot-list]]). Vertical needs `muse-image`; `codex-image` offers only 1:1, 3:2 and 2:3.
2. **Build an animatic.** Make a first cut from the frames: each segment's `src` is a frame, `dur` follows the shot list, `move` hints at the camera and `text` carries the lines. Watch the 540p preview and fix the rhythm here.
3. **Generate the video.** Put each approved frame first in its clip's `images` in `ai_videos` as the starting frame (see [[starting-frame-first]]).
4. **Swap in the clips.** With `cut_edit`, replace each segment's `src` with its generated clip; segment ids stay the same, so the timeline keeps its structure.
