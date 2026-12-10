---
id: starting-frame-first
title: 先出首帧再动起来
title_en: Starting frame first
topic: prompt
tags: [首帧, 图生视频, 流程]
sources: [masonmosen/muse-video-prompt-skill, wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, zenstory-ai/drama-skills, liangdabiao/make-prompt-seedance2]
---
先用 `ai_image` 出一张和视频同画幅的**首帧**，看过没问题，再把它作为第一张图交给视频模型。首帧决定人物长相、衣服、构图和光，视频模型只负责让它动起来。一张图 ¥0.03，一条 5 秒视频 ¥0.25、10 秒 ¥0.50：问题在图上发现，比在视频上发现便宜得多。

## 什么时候用
- 必须用：同一个人物出现在两个以上镜头；产品要和实物一样；第一人称镜头（见 [[pov-shot]]）；构图有讲究（主体位置、给字幕留空）。
- 可以不用：纯氛围的空镜、风景、抽象背景，文生视频更自由；或者先用 2~3 秒的短片试一个动作能不能做出来。

## 流程
1. 先写好人物描述串和风格块（见 [[character-consistency]]），每张首帧逐字复用。
2. 每个镜头出一张首帧，画幅和视频一样；有定妆图就作为参考图放进去（见 [[reference-images]]）。写法见 [[image-prompt-anatomy]]。
3. 按下面的清单检查，不行就改提示词重出，图很便宜。
4. 全部首帧过关后，一次把所有片段发出去：每条的第一张图是首帧，提示词只写动作、运镜和声音。
5. 看片、挑片，不行的按 [[prompt-iteration]] 处理。

## 首帧检查清单
1. 脸和衣服对吗？和定妆图、和其他镜头是同一个人吗？
2. 手：手指数量、拿东西的姿势对不对？首帧里坏的手，视频里只会更坏。
3. 有没有字、Logo、乱码？有就重出（见 [[no-text-in-generations]]）。
4. 光的方向和其他镜头一致吗？
5. 姿势里有没有「下一步」：重心偏、手伸到一半、视线看向画外。
6. 画幅和视频一致，主体在安全区里（见 [[aspect-ratio-in-prompts]]）。

## 有首帧时提示词怎么写
- **只写变化**：动作、运镜、声音、结尾状态。外貌、衣服、场景都在图里，再描述一遍会让模型重画。加一句锁定：「人物的脸、发型、衣服和光线与首帧完全一致，不重新设计长相。」
- 首帧是动作开始前的一瞬，图片提示词要写成静止的画面：「她坐在桌边，手放在杯子旁」，不要写「她正要推门」，否则动作会提前发生。
- 想从动作中间开始，就把首帧做成动作中的样子，视频提示词写「片子从这一刻开始」。
- 第一人称镜头：首帧本身就是眼睛看到的画面，只露出手或前臂。只靠文字写「第一人称」，拍摄者常常会入镜。

## 接下一条
同一个动作分两条拍时，可以截上一条的最后一帧当下一条的首帧。但截出来的只有 720p，还带着上一条的偏差，连接两三次就会越来越偏：能回到原来的首帧或定妆图，就回去。

## 常见错误
- 首帧和视频画幅不一致，构图保不住。
- 首帧没看就成批生成视频，十条都带着同一个错。
- 首帧里表情已经到位，视频没有变化的余地。

## 在开拍里
- 首帧：`ai_image(prompt, aspect_ratio: "9:16", reference_images: [...], name: "s03-frame")`。一组首帧用 `ai_images` 一次发出去（最多 12 张，同时生成）；要当参考图的那张（比如产品主图）先单独做好。
- 视频：`ai_videos` 的每一条 `{"prompt", "duration", "aspect_ratio", "images": ["media/s03-frame.png", ...], "name"}`。`images` 最多 4 张，第一张永远是首帧，其余是人物、场景、风格的参考。
- 截尾帧用 Bash：`ffmpeg -v error -sseof -0.3 -i media/s03.mp4 -update 1 media/s03-last.png`。视频文件不能直接放进 `images`。
- 整个流程见 [[ai-generation-pipeline]]，花费估算见 [[budget-and-cost]]，Muse 对首帧的反应见 [[model-notes-muse]]。

<!-- en -->
Make a **starting frame** with `ai_image` at the video's aspect ratio, check it, then give it to the video model as the first image. The frame sets the face, the clothes, the composition and the light; the video model only has to make it move. A frame costs ¥0.03, a 5 s clip ¥0.25 and a 10 s clip ¥0.50: a problem caught in the still is far cheaper than one caught in the video.

## When to use it
- Always: a character who appears in two or more shots; a product that must look like the real one; first-person shots (see [[pov-shot]]); any shot whose composition matters (where the subject sits, room for captions).
- Optional: pure mood shots, landscapes, abstract backgrounds, where text-to-video is freer; or a quick 2–3 s test of whether an action works at all.

## Workflow
1. Write the identity string and the style block first (see [[character-consistency]]) and paste them word for word into every frame prompt.
2. Make one frame per shot at the clip's ratio, with the character sheet as a reference image if there is one (see [[reference-images]]). How to write it: [[image-prompt-anatomy]].
3. Check it against the list below; if it fails, change the prompt and make it again. Stills are cheap.
4. When every frame passes, send all the clips in one batch: the first image of each is its frame, and the prompt covers only action, camera and sound.
5. Watch, pick, and handle failures with [[prompt-iteration]].

## Frame checklist
1. Are the face and clothes right, and the same person as on the character sheet and in the other shots?
2. Hands: the right number of fingers, a believable grip? A hand broken in the frame gets worse in the video.
3. Any text, logos or gibberish? Make it again (see [[no-text-in-generations]]).
4. Does the light come from the same side as in the other shots?
5. Is there a "next move" in the pose: weight shifted, a hand mid-reach, eyes off-frame?
6. Same ratio as the clip, subject inside the safe area (see [[aspect-ratio-in-prompts]])?

## Prompting with a frame
- **Write only the change**: action, camera, sound, end state. Looks, clothes and place are already in the picture; describing them again makes the model redraw them. Add one lock line: "face, hair, clothes and light stay exactly as in the first frame; do not redesign her."
- The frame is the instant before the action, so write the image prompt as a still: "she sits at the table, her hand beside the cup", not "she is about to push the door", which makes the action start early.
- To open mid-action, make the frame mid-action and write "the clip begins at exactly this moment".
- First-person shots: the frame itself is what the eyes see, with at most a hand or forearm at the edge. Prompted with text alone, the person filming often appears in the picture.

## Chaining clips
When one action runs across two clips, you can grab the last frame of the first as the starting frame of the second. That grab is only 720p and carries the first clip's drift, so two or three links in a chain go visibly off. Go back to the original frame or the character sheet whenever you can.

## Common mistakes
- A frame at a different ratio from the clip: the composition doesn't survive.
- Batching ten clips from frames nobody looked at, so all ten share the same flaw.
- A frame where the expression has already arrived, leaving the clip nothing to change.

## In 开拍
- Frame: `ai_image(prompt, aspect_ratio: "9:16", reference_images: [...], name: "s03-frame")`. A set of frames goes to `ai_images` in one call (up to 12, made at the same time); make the one the others use as a reference (the product master, say) first on its own.
- Clips: in `ai_videos`, each `{"prompt", "duration", "aspect_ratio", "images": ["media/s03-frame.png", ...], "name"}`. Up to 4 `images`; the first is always the starting frame, the rest are references for people, place and style.
- Grab a last frame with Bash: `ffmpeg -v error -sseof -0.3 -i media/s03.mp4 -update 1 media/s03-last.png`. Video files can't go into `images` directly.
- The whole pipeline is in [[ai-generation-pipeline]], cost estimates in [[budget-and-cost]], and how Muse treats starting frames in [[model-notes-muse]].
