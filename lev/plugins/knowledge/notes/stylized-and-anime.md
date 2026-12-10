---
id: stylized-and-anime
title: 风格化与动漫
title_en: Stylized and anime looks
topic: prompt
tags: [动漫, 3D卡通, 风格化]
sources: [Emily2040/seedance-2.0, LearnPrompt/awesome-seedance, zenstory-ai/drama-skills, freestylefly/awesome-gpt-image-2, dacnay816y62-hub/cinema-dna-21x9x3]
---
动漫、3D 卡通、水彩、黏土、剪纸这类画面，模型最容易滑回写实，或者几种风格混成一锅。写法的关键：**第一句先说媒介，把风格拆成参数，每条提示词重复同一句风格定义。**

## 先说媒介
- 第一句就是媒介：「2D 赛璐璐动画」「3D 卡通渲染」「定格黏土动画」「水彩手绘动画」「剪纸动画」。写在后面的话，模型先按写实理解了整个画面，风格只剩一层滤镜。
- 「动漫风」太宽，要说清是哪一类：日系电视动画、美式卡通、国风水墨、像素游戏……描述技法、年代和色彩，不写工作室和在世画师的名字（见 [[film-styles-library]]）。

## 把风格拆成参数（2D）
- 线条：细的彩色轮廓线，或粗黑描边，或无描边。
- 阴影：两到三阶的硬边赛璐璐阴影，不要柔和渐变。
- 高光：头发上分层的块状高光，眼睛里的高光点。
- 背景：手绘背景，比人物暗一级、细节少一级，让人物跳出来。
- 角色标志色：每个角色一个（她的红围巾、他的黄雨衣），每个镜头都写。
- 不写焦段和景深（「85mm、f/1.4、浅景深」），这些词会把画面拉向照片。用「前景、中景、背景分层，背景层缓慢横移」代替。
- 写清不要的邻近风格：「不是 3D 渲染，不是写实照片」。

## 3D 卡通
- 把「像某某动画电影」换成渲染设定：柔和的全局光、带次表面散射的皮肤、略夸张的头身比、圆润的造型、细腻的材质（毛衣的绒毛）。写「动画电影的质量，但不模仿任何现有角色」。
- 角色的识别特征逐项列出，每个场景都再写一次标志性的物件。

## 动作
- 2D 可以写顿挫的「一拍二」节奏、夸张的预备动作和回弹、冲击帧、速度线；镜头像在拍台上，横移背景层、推拉画面。
- 情绪用夸张但清楚的身体动作：肩膀垮下来、整个人跳起来。
- 声音也可以风格化：卡通音效、夸张的脚步声（见 [[sound-in-prompts]]）。

## 一致性
- 风格定义句（媒介、线条、阴影、色彩）冻结，每条提示词逐字放在最前面（见 [[style-consistency]]）。
- 先用 `ai_image` 出一张风格和角色都满意的图，作为后面镜头的首帧或参考（见 [[character-consistency]]）。
- 一部片子里不混用 2D 和 3D 的词（「赛璐璐阴影」加「光线追踪反射」）。
- 快速运动的镜头再强调一次线条和阴影：动作一快，最容易变回写实。
- 招牌、书本写成空白，或用图形代替（见 [[no-text-in-generations]]）。

## 例子
- 弱：「动漫风格，一个女孩在雨中奔跑，好看，高清。」
- 强：「2D 赛璐璐电视动画，细的彩色轮廓线，两阶硬边阴影，头发上块状高光；手绘的雨夜街道背景，比人物暗一级。20 岁女大学生，黑色短发，深蓝色风衣，红色围巾。她在雨里向画右奔跑，围巾向后飘，脚下溅起水花，最后在公交站台下停住，弯腰喘气。镜头跟着她横移，背景层比人物移得慢。声音：雨声，踩水的脚步声，远处公交车的刹车声，无音乐。所有招牌都是空白的。不是 3D 渲染，不是写实照片。」

## 常见错误
- 「动漫风」「二次元」一个词了事。
- 风格词放在最后，前面全是写实的描写。
- 写实的镜头参数（85mm、f/1.4）和 2D 风格混用。

## 在开拍里
- 每条 `ai_image` 和 `ai_videos` 的提示词都以同一句风格定义开头；角色先出定妆图。
- 讲解类的图形动画也可以用 Remotion 动效来做（见 [[explainer-animation]]）；代码风格的视频见 [[code-video-styles]]；整部片子的视觉设定见 [[visual-style-bible]]。

<!-- en -->
Anime, 3D toon, watercolour, clay and paper-cut looks are where models slide back to photorealism or blend several styles into mush. The keys: **name the medium first, break the style into parameters, and repeat the same style line in every prompt.**

## Medium first
- Open with the medium: "2D cel animation", "3D toon render", "stop-motion clay animation", "hand-painted watercolour animation", "paper cut-out animation". Put it later and the model has already read the scene as live action; the style becomes a filter on top.
- "Anime style" is too broad. Say which kind: Japanese TV anime, American cartoon, Chinese ink wash, pixel-art game… Describe technique, era and palette; don't name studios or living artists (see [[film-styles-library]]).

## Style as parameters (2D)
- Line: thin coloured outlines, or heavy black ink, or no outlines.
- Shading: two or three hard-edged cel steps, no soft gradients.
- Highlights: layered block highlights in the hair, catchlights in the eyes.
- Background: hand-painted, a step darker and less detailed than the characters, so they pop.
- Signature colours: one per character (her red scarf, his yellow raincoat), written in every shot.
- No focal lengths or depth-of-field words ("85mm, f/1.4, shallow depth of field"); they pull the image towards photography. Write layers instead: "foreground, midground and background layers; the background layer slides slowly."
- Exclude the neighbouring styles: "not a 3D render, not a photograph".

## 3D toon
- Replace "like (a famous animated film)" with render settings: soft global illumination, skin with subsurface scattering, slightly exaggerated proportions, rounded forms, fine material detail (fuzz on a sweater). Write "feature-animation quality without copying any existing character".
- List the character's identifying features item by item, and name the signature object again in every scene.

## Motion
- For 2D you can ask for animation "on twos", big anticipation and overshoot, impact frames, speed lines; the camera behaves like a rostrum, sliding background layers and pushing in.
- Emotion as clear, exaggerated body action: shoulders slump, the whole body jumps.
- Sound can be stylized too: cartoon effects, exaggerated footsteps (see [[sound-in-prompts]]).

## Consistency
- Freeze the style line (medium, line, shading, palette) and put it word for word at the start of every prompt (see [[style-consistency]]).
- Make one still with `ai_image` where style and character are both right, and use it as the starting frame or reference for later shots (see [[character-consistency]]).
- Don't mix 2D and 3D vocabulary in one video ("cel shading" with "ray-traced reflections").
- Restate line and shading in fast-moving shots: speed is when the look slips back to realism.
- Make signs and books blank, or use symbols (see [[no-text-in-generations]]).

## Example
- Weak: "anime style, a girl running in the rain, beautiful, HD."
- Strong: "2D cel-animated TV anime, thin coloured outlines, two-step hard cel shading, block highlights in the hair; a hand-painted rainy street at night, a step darker than the character. A 20-year-old university student, short black hair, navy trench coat, red scarf. She runs to frame right through the rain, scarf streaming behind her, water splashing at her feet, and stops under a bus shelter, bent over, catching her breath. The camera trucks with her; the background layer moves slower than she does. Sound: rain, splashing footsteps, a bus braking in the distance, no music. All signs are blank. Not a 3D render, not a photograph."

## Common mistakes
- One word, "anime", and nothing else.
- The style words at the end, after a fully photographic description.
- Live-action lens settings (85mm, f/1.4) mixed with a 2D style.

## In 开拍
- Start every `ai_image` and `ai_videos` prompt with the same style line; make the character sheet first.
- Explainer-style graphic animation can also be built as Remotion motion graphics (see [[explainer-animation]]); code-style videos: [[code-video-styles]]; the visual rules of the whole video: [[visual-style-bible]].
