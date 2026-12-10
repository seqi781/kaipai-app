---
id: lens-and-depth-of-field
title: 焦段与景深
title_en: Lenses and depth of field
topic: camera
tags: [焦段, 景深, 移焦]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, liyue-aigc/seedance-2-5-video-director, Emily2040/seedance-2.0]
---
焦段决定画面「看起来」离得多远、空间是被拉开还是被压扁；景深决定前后有多少是清楚的。同样是近景，24mm 贴近拍让人在空间里，85mm 远远拍让背景化成一片色块。模型会把提示词里的焦段数字当成一种「样子」来理解。

## 焦段怎么读（全画幅等效，经验值）
| 焦段 | 观感 | 常用于 |
|---|---|---|
| 14–24mm 广角 | 空间大，边缘变形，靠近时鼻子变大 | 室内全景、运动、紧张的近距离手持 |
| 28–35mm | 纪实、在场，「和他们在一起」 | 跟拍、街头、vlog、大多数叙事镜头 |
| 50mm 标准 | 接近人眼，不评论 | 对话、中景 |
| 85mm | 人像，脸好看，背景变成质感 | 特写、采访、情绪 |
| 100mm 微距 | 细节、质感 | 产品、食物、手部特写 |
| 135–200mm 长焦 | 压缩空间，像在远处观察，人被钉在背景前 | 偷看、人群里的孤独、城市背景 |

手机主摄大约相当于 24 到 28mm（各机型不同），所以手机拍的东西天然是广角、大景深。空间被「压扁」其实来自距离：长焦要站得远，远处的背景才显得又大又近。

## 景深
- 三样东西让景深变浅：光圈大（f/1.4 到 f/2）、焦段长、离得近。经验值：距离加倍，景深约变成 4 倍；焦段加倍，约变成四分之一。
- 例：离人 2 米、f/2 时，24mm 前后约 0.85 米是清楚的，50mm 约 0.19 米，85mm 只有约 7 厘米。
- 浅景深：把主体从背景里拎出来，用于特写、采访、产品主角镜头。大景深：环境就是信息时用，比如讲解、群像、交代地点的远景。
- 别用浅景深掩盖构图的问题：背景乱，先换背景。

## 移焦
焦点从一个东西移到另一个东西，画面不动，观众的注意力被「剪」了过去，等于一次没剪的剪辑。移焦要落在一个节拍上：一句话说完、门被推开、手机亮起。两个对象都要在第一帧里就看得见，否则模型会把它做成推镜。

## 写进提示词
只写「背景虚化」或 bokeh，模型常给一堆发光的圆斑，人像贴上去的。写原因和结果：
- 中文：「85mm，f/1.8，距离约 1.5 米。她的睫毛和杯沿清楚，身后 4 米的书架化成柔和的色块，不要圆形光斑。」
- 英文：「85mm at f/1.8 from about 1.5 m. Her eyelashes and the cup rim are sharp; the bookshelf 4 m behind dissolves into soft shapes; no circular highlights.」
移焦写成一个有先后的事件：
- 中文：「焦点先在她手里的戒指上，大约一半时移到门口站着的男人身上，构图不变。」
- 英文：「Focus starts on the ring in her hand, then shifts to the man standing in the doorway at about halfway; the framing does not change.」
移焦的成功率不高，多生成几条挑。互相矛盾的写法要避免：「手机随手拍」配「极浅景深」，模型只能二选一（见 [[ugc-style-ai]]）。

## 竖屏和横屏
竖屏里长焦很好用：把高楼、山、人群叠在人物身后，背景有分量又不抢位置。竖屏广角仰拍时，两侧的楼会明显向中间倒，要的就是这个夸张时再用。横屏广角更能交代空间的宽。

## 常见错误
- 每个镜头都是 f/1.4 的奶油背景，观众不知道人在哪。
- 广角贴脸拍好看的人像，脸被拉变形。
- 把「长焦镜头」写成「长镜头」：后者是一个镜头拍很久（见 [[camera-terms-in-prompts]]）。

## 在开拍里
- 景深剪辑里改不了。剪辑单的 `focus` 是 `fit: "cover"` 裁切时保留哪一块，不是对焦。
- 想要的景深先放进首帧：用 `ai_image` 出一张浅景深或大景深的图，再作为 `ai_video` 的 `images` 第一张（见 [[starting-frame-first]]）。
- 景别怎么配焦段见 [[shot-sizes]]，前中后景见 [[depth-and-leading-lines]]，产品特写的焦段和光见 [[product-shots-ai]]。

<!-- en -->
Focal length decides how far away a shot feels and whether space is stretched or squashed; depth of field decides how much is sharp from front to back. Two medium close-ups: at 24mm from close up the person sits inside the space, at 85mm from further back the background melts into colour. Models read a focal length in a prompt as a look.

## Reading focal lengths (full-frame equivalent, rules of thumb)
| Focal length | Look | Typical use |
|---|---|---|
| 14–24mm wide | Big space, edge distortion, noses grow up close | Interiors, action, tense close handheld |
| 28–35mm | Reportage, being there, "with them" | Follow shots, street, vlogs, most story shots |
| 50mm normal | Close to the eye, no comment | Dialogue, medium shots |
| 85mm | Portrait, flattering, background becomes texture | Close-ups, interviews, emotion |
| 100mm macro | Detail, texture | Products, food, hands |
| 135–200mm long | Compressed space, watched from afar, pinned against the background | Voyeurism, alone in a crowd, city backdrops |

A phone's main camera is roughly 24 to 28mm equivalent (it varies by model), which is why phone footage is naturally wide with deep focus. The "compressed" look really comes from distance: with a long lens you stand far back, so the background looks large and close.

## Depth of field
- Three things make it shallower: a wide aperture (f/1.4 to f/2), a longer lens and a closer subject. Rules of thumb: double the distance and depth of field grows about four times; double the focal length and it shrinks to about a quarter.
- Example: 2 m from a person at f/2, about 0.85 m is sharp at 24mm, about 0.19 m at 50mm and only about 7 cm at 85mm.
- Shallow focus pulls the subject out of the background: close-ups, interviews, product hero shots. Deep focus is for when the environment is the information: explainers, groups, wide shots that say where we are.
- Don't use shallow focus to hide a weak composition: if the background is messy, change it.

## Rack focus
Focus moves from one thing to another while the frame holds still, and the viewer's attention is cut across: an edit you didn't make. Land it on a beat: a line ends, a door opens, a phone lights up. Both subjects must be visible in the first frame, or the model turns it into a push-in.

## In the prompt
"Bokeh" or "blurred background" alone tends to produce glowing balls and a subject that looks pasted on. Describe cause and result:
- English: "85mm at f/1.8 from about 1.5 m. Her eyelashes and the cup rim are sharp; the bookshelf 4 m behind dissolves into soft shapes; no circular highlights."
- Chinese: 「85mm，f/1.8，距离约 1.5 米。她的睫毛和杯沿清楚，身后 4 米的书架化成柔和的色块，不要圆形光斑。」
Write a rack focus as an event with an order:
- English: "Focus starts on the ring in her hand, then shifts to the man standing in the doorway at about halfway; the framing does not change."
- Chinese: 「焦点先在她手里的戒指上，大约一半时移到门口站着的男人身上，构图不变。」
Rack focus has a low hit rate, so generate a few and pick. Avoid contradictions such as "casual phone footage" with "extremely shallow depth of field": the model can only honour one (see [[ugc-style-ai]]).

## Vertical and horizontal
Long lenses work well in 9:16: they stack towers, mountains or crowds behind the person, giving the background weight without stealing space. A wide lens tilted up in vertical makes buildings on both sides lean inward; use it when you want that exaggeration. In 16:9, a wide lens shows off the breadth of a space.

## Common mistakes
- Creamy f/1.4 backgrounds on every shot, so nobody knows where we are.
- Flattering portraits shot on a wide lens from close up, stretching the face.
- In Chinese prompts, writing 长镜头 (a long take) when you mean 长焦镜头 (a long lens) (see [[camera-terms-in-prompts]]).

## In 开拍
- Depth of field can't be changed in the cut. The cut's `focus` is which part `fit: "cover"` keeps when it crops; it is not focus.
- Bake the depth you want into the starting frame: make a shallow- or deep-focus still with `ai_image`, then pass it as the first of `ai_video`'s `images` (see [[starting-frame-first]]).
- Matching lenses to shot sizes: [[shot-sizes]]; foreground, midground and background: [[depth-and-leading-lines]]; lenses and light for product close-ups: [[product-shots-ai]].
