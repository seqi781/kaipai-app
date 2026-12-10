---
id: visual-style-bible
title: 视觉风格圣经
title_en: The visual style bible
topic: color
tags: [风格, 一致性, 前期]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, charlie947/motion-graphics-skills, Alisa0808/vox-director, iart-ai/motion-skills, Moh4696/cinematic-skill]
---
视觉风格圣经是**一条视频一页纸**：配色、光、镜头、质感、构图、人物、字体、动效、声音、禁止项，外加一段固定的「风格句」，每条生图、生视频的提示词都原样带上它。AI 生成每个镜头都会自己发挥，风格圣经就是把所有镜头拴在一起的锚（见 [[style-consistency]]）。它在动手生成之前写（见 [[pre-production]]），让用户先认可方向，再花钱生成。

和品牌包的关系：品牌包（见 [[brand-kit]]）是整个账号不变的东西；风格圣经是这一条视频在品牌包里做的选择。

## 模板
| 项 | 写什么 |
|---|---|
| 一句话气质 | 「清晨的、安静的、有点旧」 |
| 画幅 | 9:16 或 16:9 |
| 配色 | 主色、辅色、强调色，色值加名字；不许出现的颜色（见 [[color-palettes]]） |
| 光 | 时间、方向、冷暖、反差 |
| 镜头 | 焦段、景深、机位高度、运动方式（见 [[lens-and-depth-of-field]]） |
| 质感 | 胶片还是数码、颗粒、光晕、look 或查色表 |
| 构图 | 主体放哪、留白多少、对称还是不对称 |
| 人物、服装 | 长相要点、衣服颜色和材质 |
| 场景、道具 | 地点、年代、反复出现的物件 |
| 文字 | 标题字体、字幕样式和位置 |
| 动效 | 主题、强调色、转场家族 |
| 声音 | 音乐类型、速度 |
| 禁止 | 最容易跑偏的 3~5 条 |
| 风格句 | 1~3 句，每条提示词原样放在同一个位置（见 [[image-prompt-anatomy]]） |

## 例子：旅行 vlog「大理的慢早晨」
- 气质：慢、暖、有生活气。画幅 9:16。
- 配色：奶油白 #F3EFE4，苍山蓝 #3E6E8E，土陶橙 #C8553D；不要高饱和的蓝天。
- 光：清晨柔光和傍晚侧逆光，暖主光、冷阴影，反差中等。
- 镜头：35mm，浅景深，平视，缓慢推或固定。
- 质感：Portra 400 查色表，细颗粒。
- 文字：标题用宋体，字幕朴素白字。动效：paper 主题，强调色 #C8553D。
- 声音：原声吉他，约 90 BPM。
- 禁止：航拍延时的套路、青橙调色、广角大畸变。
- 风格句：「35 毫米胶片照片，清晨柔和的侧光，暖色主光、冷色阴影，奶油白、苍山蓝、土陶橙的低饱和配色，细腻颗粒，浅景深，平视机位。」

## 流程
1. 简报 → 2. 收集 3~6 张参考图 → 3. 写风格圣经 → 4. 先生成 3~4 张测试图 → 5. 按结果改 → 6. 用户认可 → 7. 所有镜头都带风格句生成 → 8. 做完把有效的写回去，系列下一集接着用。

## 常见错误
- 只写形容词（「高级、有氛围」），没有一个能照着做的具体值。
- 写得太长，没人用；一页纸够了。
- 写了风格句却每次换个说法改写：措辞一变，画面就漂。
- 做到一半改了风格圣经，前面的镜头不重做。
- 自相矛盾：「明亮通透」加「低调黑色电影」。

## 在开拍里
- 用 Bash 把风格圣经写成项目里的一个文件（例如 `style.md`），每批提示词之前读一遍。系列视频用 `kb_save` 存成用户自己的笔记，下一集 `kb_search` 就能找到。
- 风格句放进每一条 `ai_image`、`ai_video` 提示词；参考图通过 `ai_image` 的 `reference_images`、`ai_video` 的 `images` 传进去。
- 画幅同时写进剪辑单的 `aspect` 和生成的 `aspect_ratio`；look 写进剪辑单的 `look`；主题和强调色写进每个动效的 props。

<!-- en -->
A visual style bible is **one page per video**: palette, light, lens, texture, composition, characters, type, motion, sound and things to avoid, plus a fixed "style sentence" pasted unchanged into every image and video prompt. AI generation improvises on every shot; the style bible is the anchor that ties all the shots together (see [[style-consistency]]). Write it before generating anything (see [[pre-production]]), so the user approves the direction before money is spent on generations.

How it relates to the brand kit: the brand kit (see [[brand-kit]]) holds what never changes across the account; the style bible records the choices this one video makes within it.

## Template
| Item | What to write |
|---|---|
| Mood in one line | "early-morning, quiet, slightly worn" |
| Aspect ratio | 9:16 or 16:9 |
| Palette | main, secondary and accent colours, hex plus a name; colours that must not appear (see [[color-palettes]]) |
| Light | time of day, direction, warmth, contrast |
| Lens | focal length, depth of field, camera height, how the camera moves (see [[lens-and-depth-of-field]]) |
| Texture | film or digital, grain, halation, the look or LUT |
| Composition | where the subject sits, how much empty space, symmetric or not |
| Characters, wardrobe | key features, clothing colours and materials |
| Locations, props | place, era, recurring objects |
| Type | title font, caption style and position |
| Motion | theme, accent colour, transition family |
| Sound | genre, tempo |
| Never | the 3–5 most likely ways to drift |
| Style sentence | 1–3 sentences, pasted unchanged in the same place in every prompt (see [[image-prompt-anatomy]]) |

## Example: travel vlog "Slow mornings in Dali"
- Mood: slow, warm, lived-in. Aspect 9:16.
- Palette: cream #F3EFE4, mountain blue #3E6E8E, clay orange #C8553D; no saturated blue skies.
- Light: soft early-morning light and late-afternoon side backlight, warm key, cool shadows, medium contrast.
- Lens: 35mm, shallow depth of field, eye level, slow push-ins or locked off.
- Texture: a Portra 400 LUT, fine grain.
- Type: serif titles, plain white captions. Motion: paper theme, accent #C8553D.
- Sound: acoustic guitar, about 90 BPM.
- Never: drone-hyperlapse clichés, teal-and-orange grading, wide-angle distortion.
- Style sentence: "35mm film photograph, soft early-morning side light, warm key and cool shadows, muted palette of cream, mountain blue and clay orange, fine grain, shallow depth of field, eye-level camera."

## Process
1. Brief → 2. collect 3–6 reference images → 3. write the bible → 4. generate 3–4 test frames → 5. revise from the results → 6. user approval → 7. generate every shot with the style sentence → 8. afterwards, write back what worked so the next episode starts from it.

## Common mistakes
- Adjectives only ("premium, atmospheric") with nothing concrete anyone could follow.
- Too long, so nobody uses it; one page is enough.
- Rephrasing the style sentence each time: change the words and the pictures drift.
- Changing the bible halfway without redoing earlier shots.
- Contradictions: "bright and airy" plus "low-key noir".

## In 开拍
- Use Bash to write the bible as a file in the project (for example `style.md`) and read it before every batch of prompts. For a series, save it with `kb_save` as the user's own note so the next episode finds it with `kb_search`.
- Put the style sentence into every `ai_image` and `ai_video` prompt; pass reference pictures through `ai_image`'s `reference_images` and `ai_video`'s `images`.
- Write the aspect ratio into both the cut's `aspect` and the generations' `aspect_ratio`; the look into the cut's `look`; the theme and accent into every motion's props.
