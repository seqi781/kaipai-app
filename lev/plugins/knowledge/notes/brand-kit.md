---
id: brand-kit
title: 品牌包
title_en: Brand kits
topic: motion
tags: [品牌, 规范, 一致性]
sources: [charlie947/motion-graphics-skills, nexu-io/openmotion, iart-ai/motion-skills, LottieFiles/motion-design-skill]
---
品牌包是一页纸（一个文件），定下一个品牌在视频里**长什么样、怎么动**：颜色、字体、Logo 的用法、动效语言、质感、文案。它让一个账号的每条视频在一秒内就被认出来，也让 AI 每次生成、每个动效都落在同一套规矩里。它是视觉风格圣经（见 [[visual-style-bible]]）里固定不变的那部分：风格圣经跟着一条视频走，品牌包跟着整个账号走。

## 写什么
| 项 | 写法 | 例子 |
|---|---|---|
| 颜色 | 每个色值写清用途；只写 3~5 个 | 底 #0E1116；正文 #F5F7FA；强调 #FFC93C 只用于关键词和按钮；警示 #FF6A3D |
| 字体 | 标题、正文、数字各一种，加备用字体和字号 | 标题 思源黑体 Heavy，正文 思源黑体 Regular，数字用等宽 |
| Logo | 版本（彩色、单色、反白）、四周留白、最小尺寸、禁止的用法 | 留白至少为 Logo 高度的一半（常见做法）；不拉伸、不换色、不加阴影 |
| 动效语言 | 一条主曲线、基础时长、转场家族、错开节奏、幅度上限 | 见下 |
| 质感 | 圆角、阴影、颗粒、光效 | 圆角 3%，不发光 |
| 文案 | 产品名的写法、口号、禁用词、事实 | 「开拍」不写成「开拍 App」 |
| 素材 | 文件在哪、能不能用 | Logo 源文件、产品图、授权 |
| 不能改 / 可以改 | 哪些死守，哪些可以按视频变 | 强调色不能改；背景明暗可以改 |
| 五条「绝不」 | 最容易犯的错 | 绝不用渐变字…… |
颜色和配色方法见 [[color-palettes]]，字体选择见 [[fonts-for-video]]。

## 动效语言
先定动效语言再做动效：
- 一条主曲线，例如 (0.22, 1, 0.36, 1)，最多再配一条出场用的。
- 一个基础时长，例如 12 帧（0.4 秒），大元素是它的 1.5~2 倍。
- 一个转场家族、一个错开节奏（例如 4 帧）。
- 幅度：位移不超过 24 像素、缩放 0.96→1、过冲不超过 2%，落定后至少停 0.3 秒。

性格对应的时长（小 / 中 / 大元素，30 fps，经验值）：
| 性格 | 帧数 |
|---|---|
| 俏皮 | 5 / 8 / 12 |
| 高端 | 10 / 15 / 24 |
| 商务 | 6 / 9 / 14 |
| 燃 | 3 / 5 / 9 |

## 常见错误
- 从截图或压缩过的图片里吸取色值：会偏，要从品牌手册或源文件拿。
- 拿不准时自己猜。不确定的地方写「待确认」，问用户。
- 品牌包写成愿景（「高级、有温度」），没有一个能照做的数字。品牌包定的是样子，不是口号。
- 每条视频「稍微换换」颜色，半年后账号没有统一的样子（见 [[style-consistency]]）。

## 在开拍里
- 选最接近品牌的主题（dark、tech、light、paper），把品牌强调色作为 `color` 写进**每一个**动效；品牌有固定底色时才写 `background`（见 [[remotion-templates-and-themes]]）。
- Logo 放进 `media/`（SVG 最好），用 `logo-3d`（`material` 默认 original，保留原色）或图片叠加层：`{"kind": "image", "src": "media/logo.png", "pos": "top-right", "w": 0.15}`。
- 动效渲染只能用这台电脑上的字体（思源黑体 / Noto Sans CJK、思源宋体 / Noto Serif CJK）；品牌字体没装时用最接近的，并在品牌包里写明备用字体。
- 品牌包用 `kb_save` 存成用户自己的笔记，以后每个项目 `kb_search` 都能找到；生图提示词里的颜色、质感描述也从它抄。

<!-- en -->
A brand kit is one page (one file) that fixes how a brand **looks and moves** in video: colours, fonts, logo rules, motion language, texture, wording. It makes every video on an account recognisable within a second, and keeps every AI generation and every motion inside the same rules. It is the fixed part of the visual style bible (see [[visual-style-bible]]): the style bible belongs to one video, the brand kit to the whole account.

## What goes in
| Item | How to write it | Example |
|---|---|---|
| Colours | each hex with its job; only 3–5 | background #0E1116; text #F5F7FA; accent #FFC93C for key words and buttons only; alert #FF6A3D |
| Fonts | one each for titles, body, numbers, with fallbacks and sizes | titles Inter Black, body Inter Regular, numbers in tabular figures |
| Logo | versions (colour, mono, reversed), clear space, minimum size, forbidden uses | clear space at least half the logo's height (a common convention); no stretching, recolouring or drop shadows |
| Motion language | one main curve, base duration, transition family, stagger rhythm, amplitude limits | see below |
| Texture | corner radius, shadows, grain, glow | 3% corners, no glow |
| Wording | how the product name is written, slogans, banned words, facts | "Kaipai", never "the Kaipai App" |
| Assets | where files are and whether they may be used | logo source files, product photos, licences |
| Must keep / may change | what never moves, what can vary per video | the accent never changes; dark or light background may |
| Five nevers | the most likely mistakes | never gradient text… |
Building palettes: [[color-palettes]]; choosing type: [[fonts-for-video]].

## Motion language
Define the motion language before animating anything:
- One main curve, e.g. (0.22, 1, 0.36, 1), plus at most one for exits.
- One base duration, e.g. 12 frames (0.4 s); large elements get 1.5–2× that.
- One transition family and one stagger rhythm (e.g. 4 frames).
- Amplitude: travel no more than 24 px, scale 0.96→1, overshoot no more than 2%, at least 0.3 s of stillness after landing.

Durations by personality (small / medium / large elements, 30 fps, rules of thumb):
| Personality | Frames |
|---|---|
| Playful | 5 / 8 / 12 |
| Premium | 10 / 15 / 24 |
| Corporate | 6 / 9 / 14 |
| Energetic | 3 / 5 / 9 |

## Common mistakes
- Sampling hex codes from screenshots or compressed images: they drift. Take them from the brand guide or the source files.
- Guessing when unsure. Write "to confirm" and ask the user.
- A brand kit written as aspirations ("premium, warm") without a single number anyone can follow. The kit sets the look, not the ambition.
- Nudging the colours "just a little" in each video until, six months on, the account has no look at all (see [[style-consistency]]).

## In 开拍
- Pick the theme closest to the brand (dark, tech, light, paper) and pass the brand accent as `color` to **every** motion; set `background` only if the brand has a fixed backdrop colour (see [[remotion-templates-and-themes]]).
- Put the logo in `media/` (SVG is best) and use `logo-3d` (`material` defaults to `original`, keeping its colours) or an image overlay: `{"kind": "image", "src": "media/logo.png", "pos": "top-right", "w": 0.15}`.
- Motion renders can use only fonts installed on this computer (Noto Sans CJK, Noto Serif CJK and the like); if the brand font isn't installed, use the closest one and note the fallback in the kit.
- Save the brand kit with `kb_save` as the user's own note so every later project finds it with `kb_search`; copy its colour and texture wording into image prompts too.
