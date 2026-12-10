---
id: remotion-templates-and-themes
title: 开拍的动效模板与风格
title_en: 开拍's motion templates and themes
topic: motion
tags: [Remotion, 模板, 主题]
sources: [Tejashmakwana/motionmaxxing, heygen-com/hyperframes]
---
开拍的 remotion 插件自带 12 个动效模板和 4 个主题。每个模板都跟着主题走（颜色、字体、背景），所以同一条视频里的片头、要点、数据卡、片尾看起来是一套。用动效之前先调 `remotion_templates`：它列出全部模板和参数、主题、用户的模板库，以及怎么写自己的组件。

## 主题：一条视频一个
| 主题 | 样子 | 适合 | 关键色 |
|---|---|---|---|
| `dark`（默认） | 近黑底加柔光，粗黑体标题 | 大多数视频 | 底 #0E1116，字 #F5F7FA，强调暖黄 #FFC93C，次强调 #FF6A3D |
| `tech` | 黑底点阵，银色金属渐变标题，直角，等宽小字 | 科技、AI、产品发布 | 底 #050607，字 #E9ECEF，强调电光蓝 #4D8DFF，次强调 #35E0C9 |
| `light` | 浅灰底白卡片，深色字，柔和阴影 | 知识、数据、教程、商务 | 底 #EEF0F4，卡片 #FFFFFF，字 #111827，强调 #2F6BFF，次强调 #F5A524 |
| `paper` | 暖色纸张加细颗粒，深棕宋体标题 | 故事、历史、人文、慢 vlog | 底 #F2EBDD，字 #2B2420，强调赭红 #C8553D，次强调 #2F6F6A |

按题材和用户口味选一个，剪辑单里**每个**动效的 props 都写同一个 `"theme"`；不写就是 dark。`color`（强调色）和 `background`（背景色或 `"transparent"`）只改这一个动效：除非用户要品牌色，否则别写；要品牌色就每个动效都给同一个 `color`（见 [[brand-kit]]）。叠在画面上的文字一律白字加阴影。

## 12 个内置模板
| 模板 | 用法、时长 | 主要参数 | 样子 |
|---|---|---|---|
| `title` 片头 | 片段 3~5 秒 | title（≤12 字）、subtitle | 逐字升起，下划线画出，副标题淡入；`background: "transparent"` 可叠在画面上 |
| `lower-third` 姓名条 | 叠加层 3~6 秒 | name、role、side | 强调色竖条滑入、名字展开，结尾滑出 |
| `ending` 片尾 | 最后一段 3~6 秒 | title、lines（≤6 行） | 标题落定，下面逐行进，最后 0.6 秒渐黑 |
| `tech-title` 科技片头 | 片段 3~5 秒或叠加层 | title、subtitle、tag、chapter | 取景框角标、等宽标签、跑动的时间码和电平表；配 tech 主题 |
| `key-points` 要点 | 片段或叠加层 3~6 秒 | title、points（1~5 条，每条 ≤12 字） | 编号要点逐条滑入、下划线扫过；叠在口播上时自动加暗底 |
| `data-bars` 数据柱 | 片段或叠加层 4~6 秒 | items（≤8 个 {label, value}）、headline、unit、highlight | 柱子依次长高并计数，大数字计数到位，highlight 用次强调色 |
| `compare-card` 对比卡 | 片段或叠加层 4~6 秒 | left、right（各 {label, points ≤4}）、title、verdict | 左灰右亮，中间 VS，最后出结论条（原样显示） |
| `chapter-card` 章节卡 | 片段 2.5~4 秒；叠加层当擦除转场 | title（≤8 字）、kicker（如 PART 02）、subtitle | 面板扫入、标题升起、背后淡淡的大号数字，再扫出 |
| `text-3d` 3D 文字 | 片段或叠加层 3~6 秒 | text（每行 ≤8 字，最多 3 行）、material、motion、font、depth | 材质 gold/silver/rose-gold/glass/neon/matte/plastic；动作 swing/spin/rise/fly/still |
| `logo-3d` 3D Logo | 片段或叠加层 3~6 秒 | logo（media/ 里的 SVG 最好，或透明 PNG，≤5 MB）、material、motion | material 默认 original，保留 Logo 原色 |
| `product-3d` 3D 产品台 | 片段 4~8 秒 | model（.glb ≤20 MB，不能用 Draco/KTX2 压缩）或 image（抠好的透明 PNG）、title、subtitle、pedestal | 模型约 6 秒转一圈；照片只轻轻摇摆 |
| `chart-3d` 3D 图表 | 片段或叠加层 5~8 秒 | items、kind（bars ≤10 / donut ≤8）、unit、highlight | 柱子依次长高或环形块依次飞入；donut 不给单位时显示百分比 |

各类用法见 [[title-sequences]]、[[end-cards]]、[[data-visualization]]、[[lower-thirds]]、[[depth-and-3d]]；章节卡当转场见 [[motion-transitions]]。

## 模板库和自己的组件
- 用户存过的模板（`remotion_template_save`）在每个项目里都能按名字用，`remotion_templates` 会列出来。
- 都不合适就写 `.lev/motion/<Name>.tsx`（见 [[remotion-basics]]），颜色字体取 `__theme`。
- 从别处导入模板：只收 MIT、Apache-2.0、BSD、ISC、CC0、CC BY、Unlicense；不可商用、禁止演绎、付费、许可不明的只能当风格参考，自己从头写。

## 流程
1. 调 `remotion_templates` → 2. 定主题 → 3. 文字长或颜色要紧时先 `remotion_still`；3D 模板必须看开头（`at` 0.3）、中间、结尾（时长 − 0.2）三张：字和数字对不对、Logo 和产品有没有变形、有没有空白 → 4. 放进剪辑单。3D 在没有显卡的服务器上是软件渲染，4 秒 1080p 要一到几分钟。

## 常见错误
- 一条片子混用两个主题，或每个动效各给一个 `color`。
- 标题太长：超过约 12 个字会自动缩小，不像标题了。
- 把 `lower-third` 当片段用：它是透明叠加层。
- 每条视频都用 `tech-title`：角标、时间码这类装饰多了就是 AI 味，只在科技题材开场用一次。
- 整条片子设了 `look`，动效片段也会被一起调色；不想让标题变色，就把 `look` 写在各个素材片段上（叠加层不受调色影响）。

<!-- en -->
开拍's remotion plugin ships 12 motion templates and 4 themes. Every template follows the theme (colours, fonts, backdrop), so the title, key points, data cards and ending of one video look like one set. Call `remotion_templates` first: it lists the templates and their props, the themes, and the user's own library.

## Themes: one per video
| Theme | Look | Fits | Key colours |
|---|---|---|---|
| `dark` (default) | near-black with a soft glow, bold sans titles | most videos | bg #0E1116, text #F5F7FA, accent warm yellow #FFC93C, second #FF6A3D |
| `tech` | black dot grid, silver metal titles, sharp corners, mono labels | tech, AI, launches | bg #050607, text #E9ECEF, accent electric blue #4D8DFF, second #35E0C9 |
| `light` | light grey with white cards, dark text | knowledge, data, tutorials, business | bg #EEF0F4, cards #FFFFFF, text #111827, accent #2F6BFF, second #F5A524 |
| `paper` | warm grainy paper, dark brown serif titles | stories, history, culture, slow vlogs | bg #F2EBDD, text #2B2420, accent terracotta #C8553D, second #2F6F6A |

Pick one from the subject and the user's taste and put the same `"theme"` in the props of **every** motion in the cut (without it, dark). `color` (accent) and `background` (a colour or `"transparent"`) change only that motion: leave them out unless the user wants a brand colour, and then give every motion the same `color` (see [[brand-kit]]). Text over footage is always white with a shadow.

## The 12 built-in templates
| Template | Use, length | Main props | What it does |
|---|---|---|---|
| `title` | segment, 3–5 s | title (≤ ~24 letters), subtitle | characters rise, an accent line draws, the subtitle fades in; `background: "transparent"` lays it over footage |
| `lower-third` | overlay, 3–6 s | name, role, side | name strap: an accent bar slides in, the name unrolls, it slides out |
| `ending` | last segment, 3–6 s | title, lines (≤ 6) | lines arrive one by one, the last 0.6 s fades to black |
| `tech-title` | segment 3–5 s or overlay | title, subtitle, tag, chapter | viewfinder brackets, mono labels, a running timecode; for the tech theme |
| `key-points` | segment or overlay, 3–6 s | title, points (1–5) | numbered points slide in with an underline; over a speaker a dark shade comes in behind |
| `data-bars` | segment or overlay, 4–6 s | items (≤ 8 {label, value}), headline, unit, highlight | bars grow in turn while counting; the headline number counts up |
| `compare-card` | segment or overlay, 4–6 s | left, right ({label, points ≤ 4}), title, verdict | muted left, vivid right, a VS badge, the verdict exactly as given |
| `chapter-card` | segment 2.5–4 s; as an overlay, a wipe | title, kicker (e.g. PART 02), subtitle | a panel sweeps in and out, the title rising over a faint big number |
| `text-3d` | segment or overlay, 3–6 s | text (≤ 3 lines), material, motion, font, depth | extruded lettering in gold, silver, rose-gold, glass, neon, matte or plastic |
| `logo-3d` | segment or overlay, 3–6 s | logo (an SVG in media/ is best, or a transparent PNG, ≤ 5 MB), material, motion | `material: "original"` keeps the logo's colours |
| `product-3d` | segment, 4–8 s | model (.glb ≤ 20 MB, no Draco/KTX2) or image (a cut-out PNG), title, pedestal | a model turns about once every 6 s; a photo only sways |
| `chart-3d` | segment or overlay, 5–8 s | items, kind (bars ≤ 10 / donut ≤ 8), unit, highlight | 3D bars or a donut; without a unit the donut shows percentages |

How to use each kind: [[title-sequences]], [[end-cards]], [[data-visualization]], [[lower-thirds]], [[depth-and-3d]]; the chapter card as a transition: [[motion-transitions]].

## The library and your own components
- Templates the user saved with `remotion_template_save` work by name in every project.
- When nothing fits, write `.lev/motion/<Name>.tsx` (see [[remotion-basics]]), taking colours and fonts from `__theme`.
- Importing from elsewhere: only MIT, Apache-2.0, BSD, ISC, CC0, CC BY or Unlicense. Non-commercial, no-derivatives, paid or unclear licences make it a style reference at most: write your own code.

## Workflow
Call `remotion_templates` → pick the theme → when text is long or colours matter, check a `remotion_still` → put it in the cut. For 3D templates always check three stills, `at` 0.3, half the length and length − 0.2: right words and numbers, no distortion, nothing blank. Without a GPU, a 4-second 1080p 3D clip renders in one to a few minutes.

## Common mistakes
- Two themes in one video, or a different `color` on each motion.
- Titles past about 24 letters: they shrink and stop reading as titles.
- `lower-third` used as a segment: it's a transparent overlay.
- `tech-title` in every video: brackets and timecodes as decoration read as AI-made; use it once, as a tech opener.
- A cut-wide `look` also grades motion segments; to keep titles in their true colours, put `look` on the footage segments (overlays are never graded).
