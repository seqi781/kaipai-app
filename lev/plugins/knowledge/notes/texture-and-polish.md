---
id: texture-and-polish
title: 质感与打磨
title_en: Texture and polish
topic: motion
tags: [质感, 颗粒, 去模板感]
sources: [sarpstar/cinecode, Moh4696/cinematic-skill, haidrrrry/claude-remotion-skill, bangtutorial/bang-motion, Leonxlnx/cinetic, Vincentwei1021/video-shotcraft]
---
质感是动效的最后一层：运动模糊、颗粒、光晕、阴影、暗角、一道光扫过。它决定画面看起来是「做出来的」还是「套模板生成的」。廉价模板感通常来自两头：要么完全干净的扁平矢量、默认字体、默认 0.5 秒淡入；要么什么特效都往上堆（满屏发光、倒角、镜头光斑、每个元素都弹）。

## 每样手段加什么、伤什么
| 手段 | 加分 | 伤害 | 参考用量 |
|---|---|---|---|
| 运动模糊 | 速度感、真实 | 静止的文字 | 只在每帧移动超过约 30 像素的峰值 4~6 帧加 |
| 颗粒 | 胶片感、盖住色带 | 干净的界面和截图 | 不透明度约 5%，每秒换 12 次；半分辨率的颗粒经平台压缩后还在 |
| 辉光、光晕 | 梦幻、霓虹 | 文字和产品的边缘 | 只给光源和霓虹，不给文字 |
| 阴影 | 层次 | — | 柔和，方向和光源一致 |
| 暗角 | 把视线拉向中间 | 扁平、粉彩风格 | 从画面 56% 处开始，边缘暗到约 22% 黑 |
| 色差（RGB 分离） | 故障、复古 | 文字、界面 | 只在故障转场那几帧 |
| 光扫、闪光 | 贵、有质感 | — | 只扫一次，盖住 40%~60%，闪光只在角上 |
| 调色叠层 | 统一色调 | 精确的品牌色 | 柔光叠加 10%~25% |
规矩：每个场景用了哪几样，要能说出理由；说不出就去掉。

## 去掉模板感的检查
1. 每一帧只有一个主角（见 [[animation-principles]]）。
2. 时长和曲线是自己定的，不是默认的淡入淡出。
3. 有一点材质：颗粒、纸纹、点阵，完全光滑的矢量最像模板。
4. 发光、渐变、倒角、光斑只在有理由的地方出现。
5. 有一点不完美：轻微漂移、不完全均匀的错开（真实感的思路见 [[realism-imperfections]]）。
6. 所有阴影来自同一个光源方向。
7. 不加取景框、时间码、「标题 + 三个要点」幻灯片版式，除非创意本身就是它。
8. 叠在画面上的字：白字加柔和的深色阴影，或者后面垫一层暗底；不用粗描边。

## 常见错误
- 全部发光。
- 颗粒太强，平台压缩后变成一片糊；太细，压缩后完全消失。
- 文字上加色差，或粉彩画面加重暗角。
- 阴影方向各不相同。
- 每个标题都加镜头光斑。
- 质感和品牌包冲突，例如品牌规定不发光（见 [[brand-kit]]）。

## 在开拍里
- 主题自带质感：paper 有纸纹颗粒，tech 有点阵，dark 有柔光；叠在画面上的模板文字已经是白字加阴影。
- 整条片子的 `look` 设成 `film`：黑位抬起、高光压柔、饱和度降一点，是最省事的胶片质感（见 [[film-looks]]）；想要具体的胶片味就用 .cube 查色表（见 [[luts]]）。注意整条片子的 look 也会给动效片段调色。
- 自己写的 Remotion 组件只能 import `react` 和 `remotion`，运动模糊要自己做：在速度最快的几帧用 `filter: blur()` 加 4~8 像素。颗粒用 SVG 的 `feTurbulence`，`seed` 取 `Math.floor(frame / 2)`：每 2 帧换一次，每次渲染都一样（不要用 `Math.random`）。
- 生成的画面太干净、太像 CG 时，在 `ai_image`、`ai_video` 的提示词里写具体的胶片质感和瑕疵，而不是一句「复古滤镜」。

<!-- en -->
Texture is the last layer of motion design: motion blur, grain, glow, shadows, vignette, a light sweeping across. It decides whether a frame looks made or generated from a template. The cheap template look usually comes from one of two extremes: perfectly clean flat vectors with default fonts and default half-second fades, or every effect piled on (glow everywhere, bevels, lens flares, every element bouncing).

## What each device adds and what it hurts
| Device | Adds | Hurts | Starting values |
|---|---|---|---|
| Motion blur | speed, realism | still text | only on the 4–6 peak frames of moves faster than about 30 px a frame |
| Grain | film feel, hides banding | clean UI and screenshots | about 5% opacity, changing 12 times a second; half-resolution grain survives platform compression |
| Glow, bloom, halation | dreaminess, neon | the edges of text and products | for light sources and neon only, never text |
| Shadows | layering | — | soft, matching the light direction |
| Vignette | pulls the eye to the centre | flat and pastel styles | starts at 56% of the frame, edges darkened to about 22% black |
| Chromatic aberration (RGB split) | glitch, retro | text, UI | only during the frames of a glitch transition |
| Light sweeps, glints | richness | — | once, covering 40–60% of the frame; glints only at corners |
| Colour overlay | one unified tone | exact brand colours | soft-light at 10–25% |
Rule: for each scene, be able to say why each device is there; if you can't, remove it.

## Checklist against the template look
1. One hero per frame (see [[animation-principles]]).
2. Durations and curves you chose, not default fades.
3. Some material: grain, paper, a dot grid; perfectly smooth vectors look most like templates.
4. Glow, gradients, bevels and flares only where there is a reason.
5. A little imperfection: slight drift, staggers that aren't perfectly even (the realism mindset: [[realism-imperfections]]).
6. All shadows from one light direction.
7. No viewfinder brackets, timecodes or "title plus three bullets" slide layouts unless the concept is literally that.
8. Text over footage: white with a soft dark shadow, or a dark shade behind it; no thick outlines.

## Common mistakes
- Everything glows.
- Grain so strong that platform compression turns it to mush, or so fine that compression erases it.
- Chromatic aberration on text, or a heavy vignette on a pastel frame.
- Shadows falling in different directions.
- A lens flare on every title.
- Texture that contradicts the brand kit, for instance glow when the brand says no glow (see [[brand-kit]]).

## In 开拍
- The themes carry texture already: paper has paper grain, tech a dot grid, dark a soft glow; template text laid over footage is already white with a shadow.
- Set the cut's `look` to `film`: lifted blacks, softened highlights, slightly less saturation; the cheapest film finish (see [[film-looks]]). For a specific film stock, use a .cube LUT (see [[luts]]). Note that a whole-cut look also grades motion segments.
- Your own Remotion components can import only `react` and `remotion`, so build motion blur yourself: add 4–8 px with `filter: blur()` on the fastest frames. Make grain with an SVG `feTurbulence` whose `seed` is `Math.floor(frame / 2)`: it changes every 2 frames and every render is identical (never `Math.random`).
- When generated pictures look too clean or too CG, describe concrete film texture and flaws in the `ai_image` / `ai_video` prompt instead of "vintage filter".
