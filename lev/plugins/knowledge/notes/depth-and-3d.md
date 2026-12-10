---
id: depth-and-3d
title: 3D 与纵深
title_en: Depth and 3D
topic: motion
tags: [3D, 视差, 纵深]
sources: [Leonxlnx/cinetic, LottieFiles/motion-design-skill, haidrrrry/claude-remotion-skill, charlie947/motion-graphics-skills, BusyBee3333/animated-explainer-skills]
---
纵深让平的画面像有空间：前后几层以不同速度移动（视差），远的层更小、更虚，近的层更大、更快。再往前一步是真 3D：挤出厚度的文字、Logo、转台上的产品、立体图表，有灯光、材质和会动的镜头。画面里的纵深线条怎么拍，见 [[depth-and-leading-lines]]。

## 什么时候用
- 适合：品牌和发布片的关键时刻、片头、产品主视觉、让一张静态照片「活」起来。
- 不适合：信息密集的画面（3D 降低可读性）、每一个镜头（又重又慢）、需要精确比较大小的数据（透视会骗人）。

## 2.5D 视差：用平面图层做出纵深
- **三层**：背景移动速度是镜头的 0.2~0.3 倍，中景 0.5~0.6 倍，前景 1 倍。
- **远处虚**：远层更小，加 4~8 像素模糊。
- **缓慢推进**：每 20 帧放大 0.6%~0.9%，或每帧漂移 0.5~2 像素；停着的镜头也在呼吸。
- **差异缩放**：同样 20 帧，文字层放大到 1.16 倍、卡片层只到 1.08 倍，眼睛读出前后关系。
- **反向推拉**（强烈的吸入感）：背景 38 帧从 1 倍缩到 0.84 倍，同时文字从 0.63 倍长到 1 倍。
- 镜头推进、拉远的用法见 [[push-in-pull-out]]。

## 真 3D：文字、Logo、产品
- **材质**按调性选：金、银、玫瑰金显得贵；玻璃、霓虹显得科技；哑光、塑料显得年轻、友好。
- **灯光**：主光 + 轮廓光；文字转向镜头时让一道高光扫过，只扫一次。
- **动作**：轻轻摆动最稳；整圈旋转只给产品（约 6 秒一圈）；绕着产品转的镜头见 [[orbit-shot]]。
- **厚度**：文字挤出适中，停住时正对镜头，保证读得出。
- **电影感 3D 标题**：8~15 秒，一个缓慢的推镜，标题在最后三分之一落定。
- **去掉 CG 味**：加一点颗粒和暗角，别用满屏光效（见 [[texture-and-polish]]）。

## 常见错误
- 所有东西都在转。
- 厚重的倒角和铬金属，一股 2000 年代的味道。
- 停住时还歪着，字读不出来。
- 每一层以同样速度移动：没有纵深，只是在平移。
- 文字层也被景深虚掉了。

## 在开拍里
- `text-3d`（3~6 秒）：`text`（每行约 8 个字，最多 3 行，用 \n 换行）、`material`（gold 默认、silver、rose-gold、glass、neon、matte、plastic）、`motion`（swing 默认、spin、rise、fly、still）、`font`（sans、serif）、`depth`（0.05~1，默认 0.28）。
- `logo-3d`（3~6 秒）：`logo` 写 `media/` 里的 SVG 最好；透明 PNG 会沿透明边切出形状，不透明的图变成一块牌子；`material` 默认 original 保留原色；`depth` 0.02~0.5。
- `product-3d`（4~8 秒）：`model`（.glb，≤20 MB，不能用 Draco、KTX2 压缩）或 `image`（抠好的透明 PNG，只摆动不整圈转）、`motion`（spin、sway、still）、`pedestal`（round、none）、`color` 是轮廓光颜色。
- `chart-3d`：立体柱状或环形图，见 [[remotion-templates-and-themes]]。
- 没有显卡的服务器上 3D 是软件渲染，4 秒 1080p 要一到几分钟。放进剪辑单前看三张 `remotion_still`：`at` 为 0.3、时长的一半、时长 − 0.2，查字、变形、空白。
- 照片段的 `move`（in、out、left……）只是整体推拉，不是视差。要真视差，就写自己的组件，把背景和抠好的主体分别作为图片参数（`"media/bg.jpg"`、`"media/subject.png"`）传进去，按上面的速度比分别移动。
- 没有实物素材时，用 `ai_video` 生成带镜头运动的产品镜头（见 [[product-shots-ai]]）。

<!-- en -->
Depth makes a flat frame feel like a space: layers move at different speeds (parallax), far layers are smaller and softer, near ones bigger and faster. One step further is real 3D: extruded text, logos, a product on a turntable, 3D charts, with lights, materials and a moving camera. Shooting depth in live footage: [[depth-and-leading-lines]].

## When to use it
- Good for: key moments in brand and launch films, opening titles, product hero shots, bringing a still photo to life.
- Not for: dense information (3D hurts readability), every shot (heavy and slow), data that must be compared exactly (perspective lies).

## 2.5D parallax: depth from flat layers
- **Three layers**: background moves at 0.2–0.3× the camera, midground 0.5–0.6×, foreground 1×.
- **Far is soft**: far layers are smaller, with 4–8 px of blur.
- **Slow creep**: scale up 0.6–0.9% every 20 frames, or drift 0.5–2 px a frame; even a held shot breathes.
- **Differential scale**: over the same 20 frames the text layer grows to 1.16× while the card layer reaches only 1.08×; the eye reads front and back.
- **Counter-zoom** (a strong pull-in): the background shrinks from 1× to 0.84× over 38 frames while the text grows from 0.63× to 1×.
- When to push in or pull out: [[push-in-pull-out]].

## Real 3D: text, logos, products
- **Material** by tone: gold, silver and rose gold read as expensive; glass and neon as tech; matte and plastic as young and friendly.
- **Light**: a key plus a rim; as the text turns to camera, sweep one highlight across it, once.
- **Motion**: a gentle swing is the safest; full spins are for products (about one turn every 6 s); orbiting camera moves: [[orbit-shot]].
- **Depth**: moderate extrusion, and the hold faces the camera so the text reads.
- **Cinematic 3D title**: 8–15 s, one slow dolly, the title landing in the last third.
- **Lose the CG look**: a little grain and vignette, no full-screen glow (see [[texture-and-polish]]).

## Common mistakes
- Everything spinning.
- Heavy bevels and chrome: a 2000s look.
- The hold still at an angle, so the text can't be read.
- Every layer moving at the same speed: no depth, just a pan.
- The text layer blurred by depth of field too.

## In 开拍
- `text-3d` (3–6 s): `text` (about 14 letters a line, up to 3 lines, `\n` between them), `material` (gold by default, silver, rose-gold, glass, neon, matte, plastic), `motion` (swing by default, spin, rise, fly, still), `font` (sans, serif), `depth` (0.05–1, default 0.28).
- `logo-3d` (3–6 s): `logo` is best an SVG in `media/`; a transparent PNG is cut out along its transparency, an opaque picture becomes a plaque; `material` defaults to `original`, keeping the logo's colours; `depth` 0.02–0.5.
- `product-3d` (4–8 s): `model` (.glb, up to 20 MB, no Draco or KTX2 compression) or `image` (a cut-out transparent PNG, which sways but never turns fully), `motion` (spin, sway, still), `pedestal` (round, none), `color` for the rim light.
- `chart-3d`: 3D bars or a donut; see [[remotion-templates-and-themes]].
- Without a GPU, 3D renders in software: a 4-second 1080p clip takes one to a few minutes. Before it goes into the cut, look at three `remotion_still` frames, `at` 0.3, half the length, and length − 0.2: check the text, distortion and blank frames.
- A photo segment's `move` (in, out, left…) pushes or pans the whole picture; it is not parallax. For real parallax write your own component, pass the background and the cut-out subject as separate picture props (`"media/bg.jpg"`, `"media/subject.png"`) and move them at the speed ratios above.
- With no real footage of the product, generate shots with camera moves using `ai_video` (see [[product-shots-ai]]).
