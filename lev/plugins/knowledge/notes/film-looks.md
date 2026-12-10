---
id: film-looks
title: 电影感
title_en: Film looks
topic: color
tags: [电影感, 胶片, 宽银幕]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, Moh4696/cinematic-skill, sarpstar/cinecode, YahiaAngelo/Film-Luts]
---
「电影感」不是一个滤镜，而是一组具体的特征叠在一起：有方向的光、柔和的高光、深而不死的暗部、克制的颜色、细腻的颗粒、宽画幅、慢而稳的镜头。少了光和构图，只加滤镜，得到的是「加了滤镜的手机视频」。

## 电影感从哪来
| 方面 | 特征 | 怎么做 |
|---|---|---|
| 光 | 有来源、有方向、明暗反差；画面里有台灯、路灯这类实际光源；整体偏暗 | 曝光比「正常」低半档到一档（见 [[light-and-mood]]） |
| 影调 | 高光柔和过渡，暗部深但不死黑，饱和度克制，暖肤色和冷背景分开 | 黑位抬 3%~5%，饱和度 −10% 左右 |
| 质感 | 细颗粒；高光周围一圈红橙色光晕（halation），只在实际光源上；轻微暗角 | 颗粒不透明度约 1%~3%，暗角很轻（见 [[texture-and-polish]]） |
| 镜头 | 浅景深，35mm、50mm 的视角 | 主体清楚，背景化开 |
| 画幅 | 2.39:1 宽银幕或 1.85:1 | 见 [[aspect-ratio-choice]] |
| 运动 | 24 帧的动感、自然的运动模糊、慢而有目的的运镜 | 不乱推乱晃 |
| 节奏 | 镜头停得住 | 让一个画面多呼吸 1~2 秒 |

## 生成画面时怎么写
写具体的物理特征，而不是「电影感」「复古滤镜」这类空词：
- 「35 毫米胶片拍摄，细腻自然的颗粒，高光柔和过渡，台灯周围有轻微光晕，暗部深但不死黑，低饱和，暖色皮肤、冷色背景」
- 光写成「老旧的钨丝台灯，琥珀色但有点脏」，颗粒写成「老电影拷贝的颗粒」。
- 排除：CG 感、游戏引擎画面、油亮塑料皮肤、整片橙色、HDR、RGB 分离。
- 真实感的瑕疵怎么写，见 [[realism-imperfections]]。

## 常见的坑
- HDR 感：处处都亮、没有阴影。
- 整片刷一层橙色或青色。
- 暗部压死，手机上看不见。
- 竖屏加宽银幕黑边：上下大半个屏幕被浪费。只在刻意的风格片里用，并把黑边用来放标题、字幕。
- 只有调色，光、构图、镜头都没变。

## 在开拍里
- 调色：整条片子 `"look": "film"`（黑位 5%、白位 95%、阴影偏青、高光偏暖、饱和度 −12%）。想要具体的胶片味，用查色表：`"look": "media/luts/kodak_2383_constlmap.cube"`（电影拷贝片，暗部深）或 Portra 400（人像柔和），见 [[luts]]。
- 颗粒、暗角：剪辑单没有这两个字段。用 Bash 里的 ffmpeg 先给素材加上再放进 `media/`：`ffmpeg -i media/a.mp4 -vf "noise=c0s=6:c0f=t,vignette" -c:a copy media/a-film.mp4`（颗粒只加在亮度上，更像胶片）。
- 宽银幕：`ai_video` 用 21:9 生成，放进 16:9 的剪辑单，段上写 `"fit": "contain"`，画面约 1920×823，上下自然留黑边。剪辑单本身只有 9:16、16:9、1:1。注意 look 在加黑边之后才作用，`film` 和多数胶片 LUT 会把黑边抬成深灰；要纯黑边，就先用 ffmpeg 把调色（`lut3d`）烧进素材，剪辑单里不再写 look。
- 节奏：镜头 `dur` 给足，照片段用缓慢的 `move`（in 或 out）；转场多用 `cut`，少用花哨转场。
- 想参考具体电影的风格配方，见 [[film-styles-library]]。

<!-- en -->
A "film look" isn't a filter. It is a set of concrete traits stacked together: directional light, soft highlights, deep but not crushed shadows, restrained colour, fine grain, a wide frame, slow and steady camera work. Add a filter without fixing light and composition and you get a phone video with a filter on it.

## Where the film look comes from
| Aspect | Traits | How |
|---|---|---|
| Light | a source, a direction, contrast between light and shadow; practical lamps and street lights in frame; darker overall | expose half a stop to a stop under "normal" (see [[light-and-mood]]) |
| Tone | soft highlight roll-off, deep but not crushed blacks, restrained saturation, warm skin separated from a cool background | lift blacks 3–5%, saturation around −10% |
| Texture | fine grain; a red-orange glow around bright highlights (halation), only on practical lights; a light vignette | grain at about 1–3% opacity, a very gentle vignette (see [[texture-and-polish]]) |
| Lens | shallow depth of field, a 35mm or 50mm field of view | subject sharp, background melting away |
| Frame | 2.39:1 widescreen or 1.85:1 | see [[aspect-ratio-choice]] |
| Motion | 24 fps cadence, natural motion blur, slow purposeful moves | no random pushes or shakes |
| Rhythm | shots that hold | let a picture breathe 1–2 s longer |

## How to prompt for it
Describe physical traits, not empty words like "cinematic" or "vintage filter":
- "Shot on 35mm film, fine natural grain, soft highlight roll-off, slight halation around the desk lamp, deep but not crushed blacks, muted colours, warm skin against a cool background."
- Write the light as "aged tungsten practical light, amber but dirty"; write grain as "aged release-print grain".
- Exclude: CGI look, game-engine rendering, oily plastic skin, a global orange wash, HDR, RGB split.
- Writing believable flaws: [[realism-imperfections]].

## Traps
- The HDR look: everything bright, no shadows.
- One orange or teal wash over everything.
- Crushed shadows that vanish on a phone.
- Widescreen bars on vertical video: most of the screen wasted. Use them only in a deliberate stylized piece, and put titles and captions in the bars.
- Grading alone, with light, composition and camera unchanged.

## In 开拍
- Grade: `"look": "film"` for the whole cut (blacks at 5%, whites at 95%, teal shadows, warm highlights, saturation −12%). For a specific stock, use a LUT: `"look": "media/luts/kodak_2383_constlmap.cube"` (cinema print, deep shadows) or Portra 400 (soft portraits); see [[luts]].
- Grain and vignette: the cut has no fields for them. Add them to the footage with ffmpeg through Bash before it goes into `media/`: `ffmpeg -i media/a.mp4 -vf "noise=c0s=6:c0f=t,vignette" -c:a copy media/a-film.mp4` (grain on brightness only, which looks more like film).
- Widescreen: generate with `ai_video` at 21:9 and place it in a 16:9 cut with `"fit": "contain"` on the segment: the picture is about 1920×823 with natural bars above and below. The cut itself only comes in 9:16, 16:9 and 1:1. Note that the look is applied after the bars are added, so `film` and most film LUTs lift them to dark grey; for pure black bars, bake the grade into the footage with ffmpeg (`lut3d`) first and leave the look out of the cut.
- Rhythm: give shots enough `dur`, use a slow `move` (in or out) on stills, and mostly `cut` between shots rather than showy transitions.
- Recipes modelled on specific films: [[film-styles-library]].
