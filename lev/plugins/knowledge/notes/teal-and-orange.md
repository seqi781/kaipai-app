---
id: teal-and-orange
title: 青橙色调
title_en: Teal and orange
topic: color
tags: [青橙, 调色, 电影感]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, sarpstar/cinecode]
---
青橙色调：暗部和背景推向青色（蓝绿），皮肤和高光推向橙色。从 2000 年代的好莱坞大片开始流行，现在是「电影感」最常见、也最容易用俗的做法。

## 为什么好看
- **皮肤本来就在橙色范围**：不同肤色的人，色相都落在橙色附近，深浅不同而已。
- **青是橙的对面**：色轮上青和橙差不多相对，青色背景用互补对比把皮肤「推」出来，主体和背景自然分开。
- **符合真实的光**：暖的阳光、钨丝灯照在人身上，冷的天光、阴影、夜色在背景里。观众觉得自然，因为生活里本来就是这样（见 [[light-and-mood]]）。
- 互补色为什么带情绪，见 [[color-psychology]]。

## 什么时候合适
- 动作、大片感的叙事、运动。
- 旅行：日落加大海，黄昏的城市（暖色路灯对蓝调时刻的天空）。
- 夜景：暖色招牌、室内灯对冷色街道。
- 暖色材质的产品（皮革、木头、铜）放在冷色背景前。

## 什么时候变俗
- 什么都刷成青橙，不管题材。
- 所有暗场都是青色，所有复古都是黄色。
- 画面里没有暖光源，皮肤却是橙的；没有冷光源，背景却是青的：光没有来由。
- 皮肤被调成青色，白色被调成橙色，绿叶变成青绿。
- 美食偏青，看着没食欲；自然风光的绿色变怪。

## 怎么做得克制
1. **先在光里做**：脸上一盏暖的主光，环境是冷的（窗外蓝调天光、月光、屏幕光）。生成画面时直接写：「她脸上是暖色钨丝灯的主光，窗外进来冷蓝的环境光」。
2. **再轻轻调**：暗部往青推一点，高光往暖推一点，饱和度适中（基础见 [[color-grading-basics]]）。
3. **护住肤色**：调完看人脸，像健康的皮肤才行。
4. **护住白和绿**：白墙仍接近白，树叶仍是绿的。
5. **按经验**，在生成提示词里只写「电影感」，模型常会自己加上青橙；不想要就写「自然色彩，不要青橙调色」。

## 在开拍里
- `"look": "film"` 就是一个温和的青橙：阴影少红多蓝，高光多红少蓝，饱和度 −12%，黑位抬到 5%。大多数时候这个强度就够了。
- 想更强：剪辑单不接受自定义滤镜，用 Bash 里的 ffmpeg 先把调色烧进素材再放进 `media/`，例如 `colorbalance=rs=-0.08:gs=0.02:bs=0.08:rh=0.06:bh=-0.06`；或者挑一张偏这个方向的 .cube 查色表（见 [[luts]]），先出静帧对比。
- 整条片子一个强度，别每段一个；整条的 look 也会给动效片段调色，片头卡不想变色就把 look 写在素材段上。
- 青橙之外的选择：琥珀加深蓝（城市夜）、红加青（紧张）、整片单一暖色（怀旧），挑和故事有关的那一对，见 [[film-looks]]。

<!-- en -->
Teal and orange: shadows and backgrounds pushed toward teal (blue-green), skin and highlights toward orange. It spread with Hollywood blockbusters in the 2000s and is now the most common, and most easily overused, way to make footage look "cinematic".

## Why it works
- **Skin already lives in the orange range**: across ethnicities, skin hues sit near orange and differ mainly in lightness.
- **Teal is orange's opposite**: on the colour wheel teal sits roughly across from orange, so a teal background pushes skin forward by complementary contrast, and subject and background separate naturally.
- **It matches real light**: warm sun or tungsten on people, cool skylight, shade and night behind them. Viewers accept it because life looks like that (see [[light-and-mood]]).
- Why complementary colours carry mood: [[color-psychology]].

## When it fits
- Action, blockbuster-style storytelling, sport.
- Travel: sunsets over the sea, cities at dusk (warm street lights against a blue-hour sky).
- Night scenes: warm signs and interiors against cool streets.
- Products in warm materials (leather, wood, copper) in front of a cool background.

## When it becomes a cliché
- Everything gets teal and orange, whatever the subject.
- Every dark scene is teal, every retro scene yellow.
- Skin is orange with no warm light in the frame, the background teal with no cool source: the light has no motivation.
- Skin pushed teal, whites pushed orange, leaves turned cyan.
- Food with a teal cast looks unappetising; greens in nature turn strange.

## Doing it with restraint
1. **Build it in the light first**: a warm key on the face, a cool environment (blue hour through the window, moonlight, screen glow). When generating, say it directly: "warm tungsten key light on her face, cool blue ambient light from the window".
2. **Then grade gently**: shadows a little toward teal, highlights a little warmer, moderate saturation (basics: [[color-grading-basics]]).
3. **Protect skin**: after grading, faces must still look like healthy skin.
4. **Protect whites and greens**: white walls stay close to white, leaves stay green.
5. **In our experience**, writing only "cinematic" in a generation prompt often brings teal and orange by itself; if you don't want it, write "natural colour, no teal-and-orange grading".

## In 开拍
- `"look": "film"` is a gentle teal and orange: less red and more blue in the shadows, more red and less blue in the highlights, saturation −12%, blacks lifted to 5%. Most of the time that strength is enough.
- Stronger: the cut accepts no custom filters, so bake the grade into the footage with ffmpeg through Bash before putting it in `media/`, for example `colorbalance=rs=-0.08:gs=0.02:bs=0.08:rh=0.06:bh=-0.06`; or pick a .cube LUT leaning this way (see [[luts]]) and compare stills first.
- One strength for the whole video, not one per segment; a cut-wide look also grades motion segments, so put the look on the footage segments if title cards should keep their colours.
- Beyond teal and orange: amber with deep blue (city nights), red with cyan (tension), one warm tone overall (nostalgia). Choose the pair that has something to do with the story; see [[film-looks]].
