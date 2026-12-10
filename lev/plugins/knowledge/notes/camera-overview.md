---
id: camera-overview
title: 镜头语言总览
title_en: "Shots & camera: overview"
topic: camera
tags: [镜头语言, 运镜, 分镜]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, dacnay816y62-hub/cinema-dna-21x9x3]
---
每个镜头都是几个决定叠在一起：离多近（景别）、从哪看（角度）、用什么镜头（焦段和景深）、东西摆在哪（构图）、光从哪来、摄影机动不动。先有功能，再有这些选择：说不出这个镜头要让观众知道或感到什么，就先别拍。镜头和镜头之间也有规矩：方向、视线、轴线要接得上。

AI 生成时，这些决定都要写成画面里看得见的东西，模型才会照做；剪辑单里的 `move`、`focus`、`speed` 能补一部分运镜、改变快慢，但视差、环绕、升降、手持只能生成。

## 按这个顺序读
**一个画面**
1. [[shot-sizes]]：大远景到大特写各讲什么，竖屏要再近一级。
2. [[camera-angles]]：平视、俯拍、仰拍、顶拍、荷兰角的含义。
3. [[lens-and-depth-of-field]]：广角、标准、长焦的观感，浅景深和移焦。
4. [[composition-basics]]：三分法、居中、头顶空间、视线空间，竖屏构图。
5. [[depth-and-leading-lines]]：前中后景、引导线、视差。
6. [[framing-and-negative-space]]：框中框，给标题和字幕留白。
7. [[lighting-basics]]：主光、辅光、轮廓光，光比，软光和硬光。
8. [[light-and-mood]]：黄金时刻、蓝调时刻、霓虹、高调和低调。

**让镜头动起来**
9. [[camera-movement]]：为什么动，一条一个运镜，速度词和运镜清单。
10. [[push-in-pull-out]]：推和拉，剪辑单里的 `move: "in"` / `"out"`。
11. [[pan-and-tilt]]：横摇和纵摇，速度上限。
12. [[tracking-and-dolly]]：移和跟，视差。
13. [[crane-and-drone]]：升降和航拍。
14. [[handheld]]：手持的真实感，晃多少。
15. [[orbit-shot]]：环绕，产品和主角时刻。
16. [[whip-pan]]：甩镜和甩镜转场。
17. [[dolly-zoom]]：希区柯克变焦，模型做不好时的替代办法。

**镜头和镜头之间**
18. [[establishing-shot]]：交代在哪，短视频里放在钩子之后。
19. [[insert-and-detail-shots]]：手、物件、质感，节奏的重音。
20. [[pov-shot]]：主观镜头，别把「自己」拍进去。
21. [[shot-reverse-shot]]：对话的正反打和视线。
22. [[axis-180-rule]]：轴线和运动方向。

**拍之前**
23. [[shot-list]]：分镜表，一行就是一条要生成的素材。
24. [[storyboard]]：先出分镜图当首帧，再生成视频。

提示词里运镜词的写法见 [[camera-terms-in-prompts]]；镜头接在一起多长、多快见 [[pacing-and-shot-length]]。

<!-- en -->
Every shot is a stack of decisions: how close (shot size), from where (angle), through what (focal length and depth of field), where things sit (composition), where the light comes from, and whether the camera moves. Function comes first: if you can't say what a shot should make the viewer know or feel, don't make it yet. Between shots there are rules too: direction, eyelines and the axis have to carry across the cut.

When generating, every one of these decisions has to be written as something visible in the frame or the model won't do it. In the cut, `move`, `focus` and `speed` can add some camera motion or change speed, but parallax, orbits, crane moves and handheld shake only come from generation.

## Read in this order
**One frame**
1. [[shot-sizes]]: what extreme wide to extreme close-up each say; go one size tighter in vertical.
2. [[camera-angles]]: eye level, high, low, top-down, Dutch and what they mean.
3. [[lens-and-depth-of-field]]: wide, normal and long lenses, shallow focus, rack focus.
4. [[composition-basics]]: thirds, centring, headroom, lead room, vertical composition.
5. [[depth-and-leading-lines]]: foreground, midground, background, lines, parallax.
6. [[framing-and-negative-space]]: frames within frames, room for titles and captions.
7. [[lighting-basics]]: key, fill, rim, lighting ratios, soft and hard light.
8. [[light-and-mood]]: golden hour, blue hour, neon, high key and low key.

**Making it move**
9. [[camera-movement]]: why move, one move per clip, speed words and the catalogue.
10. [[push-in-pull-out]]: push and pull, and `move: "in"` / `"out"` in the cut.
11. [[pan-and-tilt]]: pans and tilts and their speed limits.
12. [[tracking-and-dolly]]: tracking and following, parallax.
13. [[crane-and-drone]]: crane moves and aerials.
14. [[handheld]]: handheld realism and how much shake.
15. [[orbit-shot]]: orbits for products and hero moments.
16. [[whip-pan]]: whip pans and whip transitions.
17. [[dolly-zoom]]: the vertigo effect, and what to do when the model can't.

**Between shots**
18. [[establishing-shot]]: where we are; in short-form, after the hook.
19. [[insert-and-detail-shots]]: hands, objects, textures, the accents of the rhythm.
20. [[pov-shot]]: first person, without the viewer showing up.
21. [[shot-reverse-shot]]: dialogue coverage and eyelines.
22. [[axis-180-rule]]: the line and screen direction.

**Before the shoot**
23. [[shot-list]]: one row per clip to generate or find.
24. [[storyboard]]: frames first, used as starting frames, then video.

Camera wording in prompts: [[camera-terms-in-prompts]]; how long and how fast shots run once joined: [[pacing-and-shot-length]].
