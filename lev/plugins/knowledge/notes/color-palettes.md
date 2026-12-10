---
id: color-palettes
title: 配色方案
title_en: Color palettes
topic: color
tags: [配色, 色值, 60-30-10]
sources: [haidrrrry/claude-remotion-skill, nexu-io/openmotion, dacnay816y62-hub/cinema-dna-21x9x3, Moessif/code-video-showcase]
---
配色方案是一条视频里你**主动放进去**的那几种颜色（文字、动效、背景、道具、服装、场景），以及每种颜色负责什么。好的配色只有 3~5 个颜色：一个主色、一个辅色、一点强调色，其余都是中性色。

## 配色关系
| 类型 | 怎么取 | 感觉 | 例子 |
|---|---|---|---|
| 互补 | 色轮上相对：蓝和橙、红和绿、紫和黄 | 对比强、醒目 | 深蓝 #0E1A2B + 橙 #FF5A1F + 米白 #F2EEE6 |
| 类似 | 色轮上相邻的 2~3 个 | 和谐、柔和 | 赭红 #C8553D、土黄 #F2D27A、驼色 #9A6A47 |
| 单色 | 一个色相的深浅 | 高级、克制 | #0D1220、#3D7BFF、#8EB4FF、#EEF1F7 |
| 三色 | 一个主色加色轮上另外两个 | 活泼但不乱 | 珊瑚 #FF5A5F、海军蓝 #16213E、黄 #FFD166、青 #2EC4B6，底 #F7F1E8 |
| 品牌色 | 照品牌包 | 一眼认出 | 见 [[brand-kit]] |

## 60-30-10
- 60% 主色：背景、大面积的中性色。
- 30% 辅色：卡片、色块、正文。
- 10% 强调色：关键词、按钮、观众该看的那一个东西。**每一帧最多一个元素用强调色。**
- 文字和背景的对比度至少 4.5:1；视频在手机上小、在动、被压缩，对比再高一些更稳。
- 别用纯黑 #000000 和纯白 #FFFFFF 硬碰，用接近黑白的颜色（如 #0E1116 和 #F5F7FA）更柔和。

## 现成的配色（色值）
| 名字 | 色值 | 适合 |
|---|---|---|
| 深色科技 | 底 #0A0A0F，字 #F4F4F5，紫 #7C3AED，青 #22D3EE | AI、科技 |
| 暖色编辑 | 底 #FAF7F2，字 #1F1E1B，陶土橙 #D97757 | 知识、读书、人文 |
| 暖色高级 | 底 #1A120B，字 #F4E9DA，琥珀金 #E8A33D | 美食、高端、夜晚 |
| 干净浅色 | 底 #F7F5F2，字 #1A1A1A，加一个强调色 | 教程、商务 |
| 森林 | 深绿 #0E3B2E，米白 #F3EFE4，珊瑚 #FF6B4A | 自然、户外、健康 |
| 午夜珊瑚 | #0F1830，#F5F1E8，#FF4F6D | 情感、夜晚、音乐 |
| 粉彩 | #B9A7D6，#F8D9C4，#BFE3D6，#F4A9A8，#FFD98A | 生活方式、母婴、甜品 |
| 中国色（示例） | 墨绿 #1E3A2F，朱砂 #C23B22，雾白 #ECE9E2 | 国风、文化、节日 |
电影画面常用「一主一辅一点缀」：冷灰 + 烟蓝 + 暗黑，暗金 + 褐棕 + 深黑，海蓝 + 米白 + 暗红。颜色带来什么情绪，见 [[color-psychology]]。

## 配色从哪来
1. 品牌包里有，就用它的。
2. 从题材来：美食偏暖，科技偏冷，人文偏纸色。
3. 从素材来：强调色取画面里已有的一个颜色，图文和画面就像一套。
4. 从参考图来：挑 3~5 个颜色，写进视觉风格圣经（见 [[visual-style-bible]]）。

## 常见错误
- 彩虹配色：每个元素一个颜色，没有重点。
- 强调色到处用，等于没有强调。
- 文字和背景对比太低。
- 图文的颜色和画面毫无关系。
- 系列视频每集换一套配色（见 [[style-consistency]]）。

## 在开拍里
- 动效的四个主题就是四套现成配色：dark、tech、light、paper，色值见 [[remotion-templates-and-themes]]。
- 自定配色：每个动效写同一个 `color`（强调色）；要固定底色再写 `background`。文字叠加层的 `color` 也从这几个色值里选。
- 生图提示词里写颜色的名字（「陶土橙、奶油白、墨绿」），按经验模型对色值的理解不可靠；色值留给动效和文字。

<!-- en -->
A palette is the handful of colours you **put into** a video on purpose (text, motion graphics, backdrops, props, wardrobe, sets), plus what each one is for. Good palettes have 3–5 colours: one dominant, one secondary, a touch of accent, and neutrals for everything else.

## Colour relationships
| Type | How to pick | Feel | Example |
|---|---|---|---|
| Complementary | opposite on the wheel: blue/orange, red/green, purple/yellow | strong contrast, eye-catching | navy #0E1A2B + orange #FF5A1F + cream #F2EEE6 |
| Analogous | 2–3 neighbours on the wheel | harmonious, soft | terracotta #C8553D, ochre #F2D27A, camel #9A6A47 |
| Monochrome | shades of one hue | refined, restrained | #0D1220, #3D7BFF, #8EB4FF, #EEF1F7 |
| Triadic | one main colour plus two more around the wheel | lively but controlled | coral #FF5A5F, navy #16213E, yellow #FFD166, teal #2EC4B6 on #F7F1E8 |
| Brand | from the brand kit | instantly recognisable | see [[brand-kit]] |

## 60-30-10
- 60% dominant: backgrounds, large neutral areas.
- 30% secondary: cards, blocks of colour, body text.
- 10% accent: the key word, the button, the one thing the viewer should look at. **At most one element per frame in the accent.**
- Text-to-background contrast of at least 4.5:1; video is small, moving and compressed on phones, so more is safer.
- Avoid pure #000000 against pure #FFFFFF; near-black and near-white (such as #0E1116 and #F5F7FA) feel softer.

## Ready palettes (hex)
| Name | Colours | Fits |
|---|---|---|
| Dark tech | bg #0A0A0F, text #F4F4F5, violet #7C3AED, cyan #22D3EE | AI, tech |
| Warm editorial | bg #FAF7F2, text #1F1E1B, terracotta #D97757 | knowledge, books, culture |
| Warm premium | bg #1A120B, text #F4E9DA, amber gold #E8A33D | food, luxury, night |
| Clean light | bg #F7F5F2, text #1A1A1A, plus one accent | tutorials, business |
| Forest | deep green #0E3B2E, cream #F3EFE4, coral #FF6B4A | nature, outdoors, health |
| Midnight coral | #0F1830, #F5F1E8, #FF4F6D | emotion, night, music |
| Pastel | #B9A7D6, #F8D9C4, #BFE3D6, #F4A9A8, #FFD98A | lifestyle, parenting, desserts |
| Chinese colours (example) | ink green #1E3A2F, cinnabar #C23B22, mist white #ECE9E2 | Chinese aesthetics, culture, festivals |
Film frames often use "one main, one secondary, one accent": cold grey + smoke blue + near-black, dark gold + umber + deep black, sea blue + cream + dark red. What moods colours carry: [[color-psychology]].

## Where a palette comes from
1. The brand kit, if there is one.
2. The subject: food leans warm, tech cool, culture paper-toned.
3. The footage: take the accent from a colour already in the picture, so graphics and footage belong together.
4. A reference image: pick 3–5 colours and write them into the visual style bible (see [[visual-style-bible]]).

## Common mistakes
- Rainbow palettes: every element a different colour, no focus.
- The accent everywhere, so nothing is accented.
- Low contrast between text and background.
- Graphics colours unrelated to the footage.
- A new palette for every episode of a series (see [[style-consistency]]).

## In 开拍
- The four motion themes are four ready palettes: dark, tech, light, paper; hex codes in [[remotion-templates-and-themes]].
- A custom palette: give every motion the same `color` (the accent), and `background` only for a fixed backdrop colour. Pick text overlay `color` values from the same palette.
- In image prompts, name colours in words ("terracotta, cream, deep forest green"); in our experience models don't follow hex codes reliably. Keep hex codes for motion and text.
