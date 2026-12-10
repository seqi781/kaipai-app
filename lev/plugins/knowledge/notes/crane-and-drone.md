---
id: crane-and-drone
title: 升降与航拍
title_en: Crane and drone shots
topic: camera
tags: [运镜, 航拍, 升降]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, dacnay816y62-hub/cinema-dna-21x9x3, OpenMontageInc/OpenMontage]
---
升降镜头是摄影机整个升高或降低（摇臂、升降台），航拍是摄影机在天上飞（无人机）。高度一变，观众和人物的关系就变了：升起来是放手、看清规模、告别；降下来是到达、走进这个地方。

## 什么时候用
- **规模**：广阔的风景里一个很小的人，城市、山谷、海岸线。
- **越过遮挡揭示**：从墙、树篱、山脊后面升起来，露出后面的城市或海。
- **收尾和放手**：从人物身边升起、远离，这一段结束。前提是情绪已经落地；还没到时就升起来，像镜头先离场了。
- **到达**：从高处降到人物身边，开始一段故事。
- **图案**：无人机正上方俯拍，路口、田地、人流变成图形（见 [[camera-angles]]）。

不适合：对话、产品上的小字、需要看清表情的时刻。

## 几种航拍
| 写法 | 画面 | 提示词（中 / 英） |
|---|---|---|
| 航拍定场 | 高处缓慢前进或横移，交代地点 | 无人机航拍远景，缓慢向前飞 / aerial establishing shot, flying slowly forward |
| 越过揭示 | 低空前进，越过障碍后升起 | 低空飞过礁石后升高，露出整座岛 / flies low over the rocks, then rises to reveal the island |
| 正上方俯拍 | 垂直往下看，可缓慢上升或旋转 | 无人机正上方垂直俯拍 / drone looking straight down |
| 穿越机 | 贴近地面、穿过缝隙，速度快 | FPV 穿越机视角，高速贴地飞行 / FPV drone, fast and low |

「鸟瞰」专指垂直往下；斜着往下拍的航拍是高处的俯拍。想要电影摇臂的感觉写「摇臂」「升降镜头」，只有想要无人机的感觉才写「无人机」。

## 写进提示词
写清起点高度、终点高度、升降过程中露出什么：
- 中文：「镜头从她肩后缓缓升起，越过院墙，最后俯视整个院子，她成了画面下方的一个小人。镜头只有升起这一种运动。」
- 英文：「The camera cranes up slowly from behind her shoulder, rises over the courtyard wall and ends looking down on the whole courtyard, with her small at the bottom of the frame. Rising is the only camera move.」
- 中文：「无人机航拍，从海面低空向前飞，越过礁石后慢慢升高，露出整座海岛，傍晚低角度的侧光，画面中不出现文字和招牌。」
- 英文：「Aerial drone shot flying forward low over the sea, rising slowly past the rocks to reveal the whole island in low evening side light. No text or signs anywhere.」
- 垂直升降：「镜头垂直升高约一米，保持水平」/「The camera rises straight up about one metre, staying level.」

## 生成时
- 航拍里没有近处的脸，风景的容错高，通常比人物镜头好生成。远处的小人可能变多或化掉，招牌上的字会乱，要写清不要。
- 一条只做一种运动：又升又绕，模型容易乱。升降就升降，要绕见 [[orbit-shot]]。
- 越过遮挡后露出的东西是模型编的，写具体：几座什么样的楼、海的颜色、光从哪边来。
- 穿越机的高速飞行画面变化快，容易糊和变形，先生成短的。

## 竖屏和横屏
竖屏里升降比横移更自然：镜头上下走，正好沿着画面的长边。竖屏航拍要找竖向的东西：瀑布、高塔、从画面下方蜿蜒到上方的公路和河。横屏是全景航拍的主场，海岸线、山脊横着铺开。直接用 `aspect_ratio: "9:16"` 生成竖屏航拍，比从横屏裁清楚得多。

## 常见错误
- 每条视频都用一段航拍开头，和内容没有关系。
- 一段航拍太长：短视频里钩子之后 1.5 到 3 秒的航拍交代地点通常就够了（经验值，见 [[establishing-shot]]）。
- 情绪还没到就升起来「收尾」。

## 在开拍里
剪辑单的 `move` 假不出升降：`"up"` 用在图片上是向上摇（见 [[pan-and-tilt]]），`"out"` 用在航拍照片上只能稍微有一点在升高的感觉。真的升降和航拍要用 `ai_video` 生成，先用 `ai_image` 出一张地点的首帧再动起来更可控。旅行视频里怎么用见 [[travel-video]]。

<!-- en -->
In a crane shot the whole camera rises or descends (a jib or crane); in a drone shot it flies. A change in height changes the viewer's relationship to the character: rising means letting go, showing scale, saying goodbye; descending means arriving and entering the place.

## When to use them
- **Scale.** A tiny person in a vast landscape; cities, valleys, coastlines.
- **Reveal over an obstacle.** Rise from behind a wall, hedge or ridge to show the city or the sea beyond.
- **Ending and release.** Rise away from the character as a sequence ends. Only once the emotion has landed: rising before then feels like the camera walked out early.
- **Arrival.** Descend from height to the character to begin a story.
- **Pattern.** A drone looking straight down turns crossroads, fields and crowds into shapes (see [[camera-angles]]).

Not for dialogue, small text on products, or moments that need a readable expression.

## Kinds of aerial
| Kind | Picture | Prompt (en / zh) |
|---|---|---|
| Aerial establishing | High, moving slowly forward or sideways to show the place | aerial establishing shot, flying slowly forward / 无人机航拍远景，缓慢向前飞 |
| Fly-over reveal | Low and forward, rising after an obstacle | flies low over the rocks, then rises to reveal the island / 低空飞过礁石后升高，露出整座岛 |
| Top-down | Looking straight down, perhaps rising or rotating slowly | drone looking straight down / 无人机正上方垂直俯拍 |
| FPV | Close to the ground, through gaps, fast | FPV drone, fast and low / FPV 穿越机视角，高速贴地飞行 |

"Bird's-eye" means straight down; an aerial looking down at an angle is a high angle. For the feel of a film crane, write "crane" or "jib"; write "drone" only when you want the drone look.

## In the prompt
Say where the height starts, where it ends, and what appears on the way:
- English: "The camera cranes up slowly from behind her shoulder, rises over the courtyard wall and ends looking down on the whole courtyard, with her small at the bottom of the frame. Rising is the only camera move."
- Chinese: 「镜头从她肩后缓缓升起，越过院墙，最后俯视整个院子，她成了画面下方的一个小人。镜头只有升起这一种运动。」
- English: "Aerial drone shot flying forward low over the sea, rising slowly past the rocks to reveal the whole island in low evening side light. No text or signs anywhere."
- Chinese: 「无人机航拍，从海面低空向前飞，越过礁石后慢慢升高，露出整座海岛，傍晚低角度的侧光，画面中不出现文字和招牌。」
- A straight rise: "The camera rises straight up about one metre, staying level." / 「镜头垂直升高约一米，保持水平」

## When generating
- Aerials have no faces near the lens and landscapes are forgiving, so they usually generate more easily than shots of people. Distant people may multiply or melt, and lettering on signs comes out garbled, so ask for none.
- One move per clip: rising and circling at once tends to fall apart. Rise, or orbit (see [[orbit-shot]]).
- Whatever appears over the obstacle is the model's invention, so be specific: what kind of buildings, the colour of the sea, which side the light comes from.
- FPV speed changes the picture fast and smears or warps easily; generate short ones first.

## Vertical and horizontal
In 9:16 vertical moves feel more natural than sideways ones: the camera travels along the long side of the frame. Vertical aerials need vertical subjects: waterfalls, towers, roads and rivers winding from the bottom of the frame to the top. 16:9 is home to panoramic aerials, coastlines and ridges stretched across. Generate vertical aerials directly with `aspect_ratio: "9:16"`; it is far sharper than cropping from landscape.

## Common mistakes
- Opening every video with an aerial that has nothing to do with the content.
- Aerials that run too long: in short-form, 1.5 to 3 seconds of aerial after the hook usually sets the place (a rule of thumb; see [[establishing-shot]]).
- Rising for an "ending" before the emotion has arrived.

## In 开拍
The cut's `move` can't fake a crane: `"up"` on a still is a tilt (see [[pan-and-tilt]]), and `"out"` on an aerial photo only hints at rising. Real crane and drone shots come from `ai_video`; making a starting frame of the place with `ai_image` first and animating it gives more control. Using them in travel videos: [[travel-video]].
