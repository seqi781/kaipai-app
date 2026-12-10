---
id: aspect-ratio-in-prompts
title: 画幅与构图提示
title_en: Aspect ratio and framing in prompts
topic: prompt
tags: [画幅, 构图, 竖屏]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0]
---
画幅不只是一个参数，它决定画面里东西怎么摆。用 `aspect_ratio` 参数生成，提示词里的构图按这个画幅来写，两者不能打架。

## 三条硬规则
1. 首帧图片、视频片段、剪辑单，三处画幅一致。
2. 提示词里写了画幅，就必须和参数一致。参数是 9:16，提示词却写「16:9 宽银幕」，请求会被拒绝。最省事的做法：提示词里不写画幅，交给参数。
3. 直接按成片画幅生成，不要先出横的再裁竖的。从 16:9 裁 9:16 只剩约三分之一的宽度：720p 的片段裁完只有 405 像素宽，画面会糊，构图也会被切掉。

## 竖屏 9:16
- 主体放在中间、略偏上，人物多用中景和近景（胸部以上）。远景里的人在手机上太小。
- 运动多用前后和上下：走向镜头、从脚摇到脸。左右横穿很快就出画了。
- 上下留空：上面给标题，下面给字幕和平台的按钮（见 [[safe-zones]]）。可以在提示词里写「人物头顶上方留出一片干净的白墙」。
- 关键的动作、产品、表情不要放在最边上，会被界面挡住。

## 横屏 16:9 和更宽
- 适合环境、人物关系、横向运动（走过画面、车开过去）。
- 人物放在三分线上，看的方向一侧留出空间（见 [[framing-and-negative-space]]）。
- 21:9 宽银幕：脸会变小，多用近景；适合片头和氛围镜头。

## 方形和 4:5
1:1、4:5 适合产品、平铺、对称构图，主体居中，四周留出一样的空。

## 例子
- 竖屏：「竖构图。她站在画面中央，镜头从她的鞋慢慢向上摇到脸，头顶上方留出一片干净的白墙。」
- 横屏：「宽构图。她在画面左三分之一处，看向画右的窗户，窗外的城市占满右半边。」

## 画幅混用时
素材和成片画幅不一样（比如用户的横屏素材放进竖屏片子），在剪辑单的片段上用 `fit`：`"cover"` 裁满画面（用 `focus` 指定保留哪里，可以随时间移动，让人脸一直在中间）；`"blur"` 用模糊的同一画面铺满背景；`"contain"` 完整放进去，上下加边。

## 常见错误
- 首帧是 1:1，视频是 9:16。
- 提示词写「宽银幕电影感」，参数却是 9:16。
- 竖屏里拍大远景，人只有几个像素高。
- 竖屏的字幕区正好是人物的嘴或产品。

## 在开拍里
- `ai_image(aspect_ratio: "9:16")` → `ai_video(aspect_ratio: "9:16")` → 剪辑单 `aspect: "9:16"`。生成支持 13 种画幅，剪辑单只有 `"9:16"`、`"16:9"`、`"1:1"` 三种，按剪辑单选。
- 选哪个画幅见 [[aspect-ratio-choice]]；构图基础见 [[composition-basics]]；首帧做法见 [[starting-frame-first]] 和 [[image-prompt-anatomy]]。

<!-- en -->
Aspect ratio is not just a parameter; it decides how things are arranged in the frame. Generate with the `aspect_ratio` parameter and write the composition for that ratio, so the two never disagree.

## Three hard rules
1. Starting frame, video clip and cut all share one ratio.
2. If the prompt names a ratio, it must match the parameter. A 9:16 request whose prompt says "16:9 widescreen" is refused. Simplest: leave the ratio out of the prompt and let the parameter carry it.
3. Generate at the delivery ratio; don't make a landscape picture and crop it vertical. A 9:16 crop of 16:9 keeps only about a third of the width: a 720p clip ends up 405 pixels wide, soft, with the composition cut away.

## Vertical 9:16
- Keep the subject in the middle, a little above centre, and people at medium or medium close-up (chest up). In a wide shot a person is too small on a phone.
- Move along the depth and the vertical: walking towards camera, tilting from the feet up to the face. Sideways movement leaves the frame quickly.
- Keep space top and bottom: the top for a title, the bottom for captions and the platform's buttons (see [[safe-zones]]). You can write it into the prompt: "clean white wall above her head".
- Keep key actions, products and faces away from the edges, where the interface covers them.

## Landscape 16:9 and wider
- Good for surroundings, relationships between people, lateral motion (walking across frame, a car passing).
- Put people on a third, with space on the side they look towards (see [[framing-and-negative-space]]).
- 21:9: faces get small, so favour closer shots; suits openings and mood shots.

## Square and 4:5
1:1 and 4:5 suit products, flat lays and symmetrical frames: subject centred, even space around it.

## Examples
- Vertical: "Vertical composition. She stands centre frame; the camera tilts slowly up from her shoes to her face, leaving a clean white wall above her head."
- Landscape: "Wide composition. She stands on the left third, looking towards a window on the right; the city outside fills the right half."

## Mixing ratios
When footage and delivery differ (the user's landscape footage in a vertical video), set `fit` on the segment in the cut: `"cover"` fills the frame by cropping (`focus` sets what to keep, and can move over time to keep a face centred); `"blur"` fills the background with a blurred copy; `"contain"` fits the whole picture with bars.

## Common mistakes
- A 1:1 starting frame for a 9:16 clip.
- "Cinematic widescreen" in the prompt with a 9:16 parameter.
- Extreme wide shots in vertical video, with people a few pixels tall.
- The caption area of a vertical frame landing right on the speaker's mouth or the product.

## In 开拍
- `ai_image(aspect_ratio: "9:16")` → `ai_video(aspect_ratio: "9:16")` → cut `aspect: "9:16"`. Generation supports 13 ratios; the cut has only `"9:16"`, `"16:9"` and `"1:1"`, so choose from those.
- Which ratio to choose: [[aspect-ratio-choice]]; composition basics: [[composition-basics]]; making frames: [[starting-frame-first]] and [[image-prompt-anatomy]].
