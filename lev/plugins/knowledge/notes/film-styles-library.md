---
id: film-styles-library
title: 电影风格库
title_en: A library of film styles
topic: color
tags: [电影风格, 配方, 提示词]
sources: [XiaoyeCodes/code-animation-prompts, dacnay816y62-hub/cinema-dna-21x9x3, lemomo-ai/lemo-opuscar, YahiaAngelo/Film-Luts]
---
有名字的电影风格是一套现成的配方：光怎么打、颜色怎么配、镜头怎么摆、质感怎么做。挑一个和故事合拍的，照配方写进视觉风格圣经（见 [[visual-style-bible]]），每个镜头都按它来。电影感的通用要素见 [[film-looks]]。

## 配方
| 风格 | 光和颜色 | 镜头和构图 | 开拍里的调色 |
|---|---|---|---|
| 黑色电影 | 黑白或接近黑白；硬的低调侧光，脸上一个伦勃朗三角光，百叶窗投影，湿街反光，烟雾 | 低机位，斜构图，大片阴影 | `bw`，或 `bw/kodak_tri-x_400.cube` |
| 对称粉彩（韦斯·安德森式） | 柔和平均的光；粉 #F4A9A8、薄荷 #BFE3D6、奶黄 #FFD98A、淡紫 #B9A7D6 | 绝对居中对称，正面平视，人物像摆在橱窗里，快速横摇换场 | `none` 或 `warm`，饱和度别推高 |
| 赛博朋克雨夜 | 冷青打底，红粉招牌和街尽头的一团橙光当主光；越远越被雾吞掉；湿地面倒影占半个画面 | 一点透视的窄街，招牌竖排 | `cool`；别用 `vivid`，霓虹本身已经够艳 |
| 东方赛博 | 纸色的天、墨分浓淡做远近，颜色只有墨、纸、朱红，霓虹只点一点青 | 水边楼阁、远处淡墨高楼，竖排题字和印章收住画面 | `none`，靠生成时的配色 |
| 纪录片写实 | 现场自然光，不补光；自然、略低饱和 | 35mm，手持但稳，跟拍 | `film`，或 `fujixtransiii/fuji_xtrans_iii_classic_chrome.cube` |
| 日系清新 | 略过曝，低反差，阴影带一点青，空气感 | 大留白，逆光，浅景深 | `negative_new/fuji_400h.cube` |
| 90 年代港风 | 钨丝灯暖黄加绿、红霓虹，烟雾，夜 | 特写多，慢门拖影，手持 | `warm`，或 `print/kodak_2383_constlmap.cube` |
| 史诗大片 | 逆光、黄金时刻、扬尘；青橙分离（见 [[teal-and-orange]]） | 2.39:1 宽银幕，大景小人，缓慢推轨 | `film` |
| 70 年代胶片 | 暖、褪色、黄褐，颗粒明显 | 变焦推拉，长焦压缩 | `vintage`，或 `colorslide/kodak_kodachrome_64.cube` |
| 1920 年代默片 | 黑白、暗角、画面闪烁，字幕卡 | 固定机位，圆形遮罩开合 | `bw`；字幕卡用 `title` 动效，深色背景 |
查色表的路径都在 Film-Luts 的 `luts/` 下，拷进 `media/luts/` 再用（见 [[luts]]）。光怎么带情绪，见 [[light-and-mood]]。

## 写成提示词
描述特征，不要只写导演或电影的名字：名字太笼统，模型常常只学到表面，有的还会拒绝。
- 黑色电影：「1940 年代黑色电影，黑白，硬的低调侧光，百叶窗的影子横在脸上，雨夜湿街，香烟的烟雾」
- 对称粉彩：「绝对对称的正面构图，粉色、薄荷绿、奶黄的柔和配色，平均柔光，人物站在画面正中，像一个精致的立体模型」
- 赛博朋克雨夜：「一点透视的雨夜窄街，两侧竖排霓虹招牌，青色雾气越远越浓，街尽头一团暖橙光，湿地面倒影」
插画、动漫类的风格怎么写，见 [[stylized-and-anime]]；纯代码画的风格（白板、像素、水墨动画）见 [[code-video-styles]]。

## 去哪找更多
- 用 `kb_search`（`where="sources"`）搜片名或风格名，比如「卡萨布兰卡」：开源风格库里整理了 98 部奥斯卡最佳影片的画面风格，每部写了光、构图、质感。例如《卡萨布兰卡》：1940 年代棚拍黑白，短光位（主光照亮离镜头远的半边脸）加伦勃朗三角，每只眼两个高光点，百叶窗的影子。
- 这些整理只当风格参考：学配方，自己重新描述，不整段照抄。

## 常见错误
- 风格和故事不搭：美食探店用黑色电影。
- 只调了颜色，光和构图还是原来的样子。
- 一条片子混三种风格。
- 只写一个名字当提示词。

<!-- en -->
A named film style is a ready-made recipe: how the light falls, how colours are chosen, where the camera sits, what the texture is. Pick one that suits the story, write its recipe into the visual style bible (see [[visual-style-bible]]), and make every shot follow it. The general ingredients of a film look: [[film-looks]].

## Recipes
| Style | Light and colour | Lens and composition | Grading in 开拍 |
|---|---|---|---|
| Film noir | black and white or nearly; hard low-key side light, a Rembrandt triangle on the face, venetian-blind shadows, wet reflective streets, smoke | low angles, tilted frames, large areas of shadow | `bw`, or `bw/kodak_tri-x_400.cube` |
| Symmetrical pastel (Wes Anderson-like) | soft even light; pink #F4A9A8, mint #BFE3D6, butter yellow #FFD98A, lavender #B9A7D6 | dead-centre symmetry, frontal and eye-level, people placed like a shop-window display, whip pans between scenes | `none` or `warm`, no extra saturation |
| Cyberpunk rain | a cold cyan base, red-pink signs and an orange glow at the end of the street as the key light; fog swallowing the distance; wet reflections filling half the frame | one-point perspective down a narrow street, vertical signs | `cool`; avoid `vivid`, the neon is loud enough |
| Eastern cyberpunk | paper-coloured sky, ink layered light to dark for depth, colours limited to ink, paper and vermilion, a single touch of cyan neon | a pavilion by the water, ink-wash towers far behind, vertical calligraphy and a seal closing the frame | `none`; the palette comes from generation |
| Documentary realism | available light, no fill; natural, slightly desaturated | 35mm, handheld but steady, following the action | `film`, or `fujixtransiii/fuji_xtrans_iii_classic_chrome.cube` |
| Japanese airy | slightly overexposed, low contrast, a hint of cyan in the shadows, airy | lots of negative space, backlight, shallow depth of field | `negative_new/fuji_400h.cube` |
| 90s Hong Kong | warm tungsten with green and red neon, smoke, night | many close-ups, slow-shutter smears, handheld | `warm`, or `print/kodak_2383_constlmap.cube` |
| Epic blockbuster | backlight, golden hour, dust; teal-and-orange separation (see [[teal-and-orange]]) | 2.39:1 widescreen, small figures in big landscapes, slow dolly moves | `film` |
| 70s film | warm, faded, yellow-brown, visible grain | zooms in and out, compressed telephoto | `vintage`, or `colorslide/kodak_kodachrome_64.cube` |
| 1920s silent film | black and white, vignette, flicker, intertitles | locked-off camera, iris in and out | `bw`; intertitles with the `title` motion on a dark background |
LUT paths are relative to Film-Luts' `luts/` folder; copy the file into `media/luts/` before using it (see [[luts]]). How light carries mood: [[light-and-mood]].

## Turning a recipe into a prompt
Describe the traits instead of writing only a director's or a film's name: names are vague, models often pick up only the surface, and some refuse them.
- Noir: "1940s film noir, black and white, hard low-key side light, venetian-blind shadows across the face, rain-wet street at night, cigarette smoke."
- Symmetrical pastel: "perfectly symmetrical frontal composition, soft pastel palette of pink, mint and butter yellow, even soft light, the character standing dead centre like a figure in an exquisite diorama."
- Cyberpunk rain: "one-point perspective down a narrow rainy street at night, vertical neon signs on both sides, cyan fog thickening with distance, a warm orange glow at the far end, wet reflections on the ground."
For illustration and anime styles, see [[stylized-and-anime]]; for styles drawn purely in code (whiteboard, pixel, ink-wash animation), see [[code-video-styles]].

## Where to find more
- Use `kb_search` with `where="sources"` on a film title or style name, e.g. "Casablanca": an open-source style library describes the look of 98 Best Picture winners, each with light, composition and texture. Casablanca, for instance: 1940s studio black and white, short lighting (the key on the far side of the face) with a Rembrandt triangle, two catchlights in each eye, venetian-blind shadows.
- Treat these write-ups as style references only: learn the recipe and describe it in your own words; don't copy them wholesale.

## Common mistakes
- A style that fights the story: film noir for a cheerful food review.
- Grading only, with light and composition unchanged.
- Three styles mixed in one video.
- A single name as the whole prompt.
