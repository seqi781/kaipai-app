---
id: light-and-mood
title: 光线与氛围
title_en: Light and mood
topic: camera
tags: [光线, 氛围, 时段]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0]
---
什么都还没发生，光已经告诉观众这是一个什么样的时刻：傍晚的暖光是怀念，深夜的霓虹是孤独，阴天是平静或低落。每一种光在生成时都有自己的坑，写法比形容词重要。

## 常用的几种光
| 光 | 光在做什么 | 读作 | 提示词要点（中 / 英） |
|---|---|---|---|
| 黄金时刻 | 太阳很低，暖色，影子很长 | 怀念、浪漫、希望 | 低角度的太阳，长而清晰的影子，暖色主光，天空的冷色补光，不要橙色雾霾 / low sun, long hard shadows, warm key, cool sky fill, no orange haze |
| 蓝调时刻 | 日落后，天空深蓝，灯刚亮 | 安静、惆怅、城市感 | 日落后不久，天空深蓝，路灯和窗户已经亮起 / just after sunset, deep blue sky, street lights and windows already on |
| 正午 | 太阳在头顶，影子短而硬 | 炎热、刺眼、真实 | 正午太阳在头顶，影子很短，眼窝发暗 / sun overhead, short hard shadows, dark eye sockets |
| 阴天 | 软，均匀，几乎没有影子 | 平静、低落、日常 | 阴天的柔光，没有明显影子 / overcast soft light, no visible shadows |
| 夜晚、霓虹 | 一块块光，中间是黑的 | 城市、孤独、赛博 | 没有环境补光，光和光之间是黑的，潮湿地面反射霓虹 / no ambient fill, black between pools of light, wet pavement reflecting neon |
| 烛光、火光 | 暖，闪动，掉得很快 | 亲密、秘密 | 一支蜡烛，脸亮，两米外的墙是黑的 / one candle, her face bright, the wall two metres behind black |
| 窗光 | 一侧柔光 | 自然、沉思 | 左侧窗户的柔光，屋里其他地方暗 / soft window light from the left, the rest of the room dim |

生成时的坑：「黄金时刻」被用得太多，模型常给一层橙色的雾，要写清楚影子和不要的东西；「魔幻时刻」（magic hour）不知道是日出还是日落，写具体时间；月光是一种约定俗成的冷蓝色主光，写「冷色的月光从窗外照进来」。

## 高调和低调
- **高调**：整体明亮、反差小、影子少。广告、喜剧、美妆、清爽的生活方式。容易像广告，画面里放一个深色的东西压一压。
- **低调**：大部分是暗的，一个主光，影子很深。悬疑、剧情、奢侈品、夜戏。写出那一个光源：「唯一的光是桌上的一盏台灯」。
- **剪影**：人比背景暗很多（四档以上），只看轮廓。别总用夕阳剪影，太常见。

## 颜色按光源写
用光源说颜色比用形容词准：钠灯的琥珀色、钨丝灯的暖黄、日光灯的青白、手机屏幕的蓝白、霓虹的品红和青色。一个画面里的冷暖对比最有力：屋里暖、窗外冷。调色词最多写两个；「电影感」「氛围感」「高级感」「大片感」这类词换成具体的光。体积光（丁达尔光）要有雾、烟或灰尘，写清在哪：「晨光穿过厨房里的蒸汽，形成一道道光束」。

## 一场戏里光要连得上
同一场戏的时段和光不能跳：上一个镜头是黄金时刻，下一个镜头不能是正午。把这一场的光写成一句话，原样贴进每一条提示词。阴天最容易保持连贯（见 [[color-continuity]]）。

## 竖屏和横屏
竖屏的上半部分常常是天空，天空的颜色和渐变很显眼：黄金时刻和蓝调时刻的天空放进竖屏上方，比横屏更抓眼。竖屏夜景找竖向的光源：亮着灯的高楼、一串灯笼、霓虹招牌（招牌上的字后期加，见 [[no-text-in-generations]]）。

## 常见错误
- 只写「氛围感拉满」。
- 一条片子里每个镜头一个时段。
- 夜戏到处是均匀的补光，看起来像白天调暗。
- 调色想把正午变成黄昏：影子的长短和方向改不了。

## 在开拍里
剪辑单的 `look` 能统一颜色：`"warm"`、`"cool"`、`"film"`、`"vintage"`、`"bw"`、`"vivid"`，或者一个 `media/xxx.cube` 查色表；段上的 `look` 只改那一段（比如回忆用 `"bw"`）。它只改颜色，正午变不成黄昏，光要在生成时定。布光的基本功见 [[lighting-basics]]，调色见 [[color-grading-basics]]，颜色和情绪见 [[color-psychology]]。

<!-- en -->
Before anything happens, the light tells viewers what kind of moment this is: warm evening light is nostalgia, late-night neon is loneliness, an overcast sky is calm or low. Every kind of light has its own traps in generation, and the wording matters more than adjectives.

## The usual kinds of light
| Light | What it does | Reads as | Prompt essentials (en / zh) |
|---|---|---|---|
| Golden hour | Low, warm sun, long shadows | Nostalgia, romance, hope | low sun, long hard shadows, warm key, cool sky fill, no orange haze / 低角度的太阳，长而清晰的影子，暖色主光，天空的冷色补光，不要橙色雾霾 |
| Blue hour | After sunset, deep blue sky, lights just on | Quiet, wistful, urban | just after sunset, deep blue sky, street lights and windows already on / 日落后不久，天空深蓝，路灯和窗户已经亮起 |
| Midday | Sun overhead, short hard shadows | Heat, glare, realism | sun overhead, short hard shadows, dark eye sockets / 正午太阳在头顶，影子很短，眼窝发暗 |
| Overcast | Soft and even, almost no shadows | Calm, low, everyday | overcast soft light, no visible shadows / 阴天的柔光，没有明显影子 |
| Night, neon | Pools of light with black between | City, loneliness, cyberpunk | no ambient fill, black between pools of light, wet pavement reflecting neon / 没有环境补光，光和光之间是黑的，潮湿地面反射霓虹 |
| Candle, firelight | Warm, flickering, fast falloff | Intimacy, secrets | one candle, her face bright, the wall two metres behind black / 一支蜡烛，脸亮，两米外的墙是黑的 |
| Window light | Soft light from one side | Natural, reflective | soft window light from the left, the rest of the room dim / 左侧窗户的柔光，屋里其他地方暗 |

Traps in generation: "golden hour" is so overused that models often add an orange haze, so describe the shadows and say what you don't want; "magic hour" doesn't say sunrise or sunset, so name the time; moonlight is a convention, a cool blue key, so write "cool moonlight falling through the window".

## High key and low key
- **High key:** bright overall, low contrast, few shadows. Ads, comedy, beauty, clean lifestyle. It easily looks like advertising; put one dark object in the frame to anchor it.
- **Low key:** mostly dark, one key, deep shadows. Thrillers, drama, luxury, night scenes. Name the single source: "the only light is a desk lamp on the table".
- **Silhouette:** the person far darker than the background (four stops or more), only the outline reads. Skip the sunset silhouette; it's everywhere.

## Name colour by its source
Sources describe colour better than adjectives: the amber of sodium street lamps, the warm yellow of tungsten bulbs, the green-white of fluorescent tubes, the blue-white of a phone screen, neon magenta and cyan. A warm-cool contrast within one frame is the strongest: warm inside, cold beyond the window. Use at most two grading words, and replace vague ones like "cinematic", "moody", "premium" or "epic" with concrete light. Volumetric light needs haze, smoke or dust, so say where it is: "morning light cuts through the steam in the kitchen in visible beams".

## Light has to carry across a scene
The time of day and the light can't jump within a scene: a golden-hour shot can't cut to midday. Write the scene's light as one sentence and paste it verbatim into every prompt. Overcast is the easiest to keep consistent (see [[color-continuity]]).

## Vertical and horizontal
The top of a vertical frame is often sky, so its colour and gradient stand out: golden-hour and blue-hour skies at the top of a 9:16 frame grab more attention than in 16:9. For vertical night scenes, look for vertical light sources: lit towers, a string of lanterns, neon signs (add any lettering afterwards; see [[no-text-in-generations]]).

## Common mistakes
- Writing only "max vibes".
- A different time of day in every shot of one video.
- Night scenes with even fill everywhere, which look like a darkened day.
- Trying to grade midday into dusk: the length and direction of shadows don't change.

## In 开拍
The cut's `look` unifies colour: `"warm"`, `"cool"`, `"film"`, `"vintage"`, `"bw"`, `"vivid"`, or a `media/xxx.cube` LUT; a segment's own `look` changes just that segment (a flashback in `"bw"`, say). It only changes colour, so midday can't become dusk; decide the light at generation. Lighting fundamentals: [[lighting-basics]]; grading: [[color-grading-basics]]; colour and emotion: [[color-psychology]].
