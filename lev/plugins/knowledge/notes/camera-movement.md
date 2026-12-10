---
id: camera-movement
title: 运镜总览
title_en: Camera movement
topic: camera
tags: [运镜, 镜头语言, 提示词]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, eternityspring/shuohao-skills, OpenMontageInc/OpenMontage]
---
运镜是在一个镜头之内改变观众看到的东西：跟着谁走、揭示什么、靠近什么。好的运镜有理由，观众感觉不到摄影机，只觉得自己想看过去；没理由的运镜是装饰，观众会感觉到有人在晃机器。

## 为什么动
- **跟**：主体在走、在跑、在骑车，镜头跟上。
- **揭示**：从一个东西移到另一个东西，让观众得到新信息。
- **强调**：向人物推近，配合情绪或决定的变化。
- **联系**：从 A 摇到 B，说明两者有关。
- **收尾**：拉远、升高，告诉观众这一段结束了。
- **能量**：手持、甩镜，给出现场感和速度。

说不出属于哪一种，就用固定镜头。固定不是偷懒：口型、产品上的字、特效镜头都应该固定；但固定镜头里要有东西在动（人、头发、蒸汽、行人），完全静止的画面在视频里像卡住了。

## 运镜清单
| 运镜 | 摄影机在做什么 | 提示词（中 / 英） | 详见 |
|---|---|---|---|
| 固定 | 三脚架，完全不动 | 固定镜头，镜头不动 / locked-off, the camera does not move | 本篇 |
| 推、拉 | 整个机位向前或向后 | 镜头缓慢推近 / slow push in | [[push-in-pull-out]] |
| 摇 | 机位不动，原地转向 | 镜头向右横摇 / camera pans right | [[pan-and-tilt]] |
| 移、跟 | 机位横向或跟着人移动 | 镜头与她平行向右横移 / camera tracks alongside her | [[tracking-and-dolly]] |
| 升降、航拍 | 机位升高或下降 | 镜头缓缓升起 / camera cranes up | [[crane-and-drone]] |
| 手持 | 人拿着拍，自然晃动 | 手持，轻微自然晃动 / handheld, slight natural sway | [[handheld]] |
| 环绕 | 绕着主体转一段弧 | 镜头绕她顺时针转约 30 度 / camera orbits her about 30 degrees | [[orbit-shot]] |
| 甩 | 极快地摇，画面糊掉 | 快速甩镜向右 / fast whip pan right | [[whip-pan]] |
| 希区柯克变焦 | 后退同时变焦推近 | 机位后退、镜头同时拉长焦距 / dolly back while zooming in | [[dolly-zoom]] |

变焦（镜头推近、机位不动）和推镜不一样：变焦整个画面一起放大，没有视差，看起来更平、更像新闻和综艺。

## 节奏
- 大多数镜头固定或几乎不动，明显的运镜留给要强调的时刻。经验做法：推给情绪，拉给收场，跟给移动。一段里用了三种以上的运镜，像在炫技。
- 两个运动镜头相接，方向和速度最好一致；一个向左一个向右，会像撞在一起。
- 运动要有终点：停在什么构图上，写清楚，剪辑才有落点。

## 生成时
- **一条只用一种运镜**。几个动词写在一起，模型会乱漂；完全不写运镜，模型也会自己乱动。「先固定再推近」是两条，分开生成（见 [[one-shot-per-clip]]）。
- 写全五件事：起始构图、运动、速度、跟着谁或揭示什么、停在哪。
  - 中文：「近景，35mm。镜头从她的侧脸开始，缓慢推近，她读信时停在眼睛的特写上。镜头只有这一种运动，不摇、不升降、不环绕、不晃动。」
  - 英文：「Medium close-up, 35mm. The camera starts on her profile and pushes in slowly while she reads the letter, ending on her eyes. One move only: it does not pan, tilt, orbit or shake.」
- **速度词**（大约 5 秒里画面变化多少，经验值）：几乎察觉不到（5% 以下）、很慢（5–10%）、慢（10–20%）、平稳（20–35%）、较快（35–50%）、快（50% 以上）。比「较快」更快时，脸和手容易坏。
- 「缓缓停下」「整个镜头持续」这种说法模型听得懂；「持续两秒」基本不管用。

## 竖屏和横屏
同样的摇速，竖屏横向视野窄，画面边缘扫过得更快，更容易抖，所以竖屏的横向运镜要更慢。竖屏的长边在上下，纵摇、升降更能发挥。横屏适合横移和横摇。

## 在开拍里
剪辑单每段可以加 `move`：`"in"`、`"out"` 是从 1 倍到 1.15 倍的匀速放大或缩小；`"left"`、`"right"`、`"up"`、`"down"` 是在放大 1.15 倍的画面里匀速平移。整段都在动，速度取决于 `dur`：同样的 15%，2 秒是一次明显的推，6 秒几乎看不出来。它是数码的，没有视差，适合给图片和固定镜头加一点生命，代替不了真的推轨、环绕、升降。生成时已经在运动的片段，`move` 一般用 `"none"`，两种运动会打架。各运镜的写法见 [[camera-terms-in-prompts]]，动作和运镜怎么分配见 [[motion-description]]。

<!-- en -->
Camera movement changes what the viewer sees within a single shot: who we follow, what we reveal, what we move toward. Good movement has a reason; the viewer doesn't notice the camera and simply feels they wanted to look there. Movement without a reason is decoration, and the viewer feels someone waving a camera around.

## Why move
- **Follow.** The subject walks, runs or rides; the camera keeps up.
- **Reveal.** Move from one thing to another and give the viewer new information.
- **Emphasise.** Push toward a person as their emotion or decision changes.
- **Connect.** Pan from A to B to say they are related.
- **Close.** Pull back or rise to tell the viewer this part is over.
- **Energy.** Handheld and whip pans bring presence and speed.

If you can't say which of these a move is, lock the camera off. Locked-off isn't lazy: lip-sync, text on products and effects shots should be locked. But something has to move inside the frame (a person, hair, steam, passers-by); a completely still picture in a video looks frozen.

## The catalogue
| Move | What the camera does | Prompt (en / zh) | More |
|---|---|---|---|
| Locked-off | On a tripod, no movement | locked-off, the camera does not move / 固定镜头，镜头不动 | this note |
| Push / pull | The whole camera travels forward or back | slow push in / 镜头缓慢推近 | [[push-in-pull-out]] |
| Pan / tilt | Stays in place and rotates | camera pans right / 镜头向右横摇 | [[pan-and-tilt]] |
| Track / truck | Travels sideways or alongside a person | camera tracks alongside her / 镜头与她平行向右横移 | [[tracking-and-dolly]] |
| Crane / drone | Rises or descends | camera cranes up / 镜头缓缓升起 | [[crane-and-drone]] |
| Handheld | Held by a person, natural sway | handheld, slight natural sway / 手持，轻微自然晃动 | [[handheld]] |
| Orbit | Travels an arc around the subject | camera orbits her about 30 degrees / 镜头绕她顺时针转约 30 度 | [[orbit-shot]] |
| Whip pan | An extremely fast pan that blurs | fast whip pan right / 快速甩镜向右 | [[whip-pan]] |
| Dolly zoom | Moves back while zooming in | dolly back while zooming in / 机位后退、镜头同时拉长焦距 | [[dolly-zoom]] |

A zoom (the lens magnifies, the camera stays put) is not a push-in: everything grows equally and there is no parallax, so it looks flatter, more like news or reality TV.

## Rhythm
- Keep most shots locked or nearly still and save obvious moves for the moments you want to stress. A rule of thumb: push for emotion, pull for an ending, track for movement. Three or more kinds of move in one sequence looks like showing off.
- When two moving shots meet at a cut, match direction and speed; one going left into one going right feels like a collision.
- Every move needs an end: say which framing it settles on, so the edit has somewhere to land.

## When generating
- **One move per clip.** Several camera verbs make the model drift; no camera instruction at all and it wanders on its own. "Locked, then push in" is two clips, generated separately (see [[one-shot-per-clip]]).
- Cover five things: the starting composition, the move, the speed, who it follows or what it reveals, and where it stops.
  - English: "Medium close-up, 35mm. The camera starts on her profile and pushes in slowly while she reads the letter, ending on her eyes. One move only: it does not pan, tilt, orbit or shake."
  - Chinese: 「近景，35mm。镜头从她的侧脸开始，缓慢推近，她读信时停在眼睛的特写上。镜头只有这一种运动，不摇、不升降、不环绕、不晃动。」
- **Speed words** (roughly how much the frame changes over about 5 seconds; rules of thumb): almost imperceptible (under 5%), very slow (5–10%), slow (10–20%), steady (20–35%), brisk (35–50%), fast (over 50%). Beyond brisk, faces and hands tend to break.
- Models understand "decelerates to a stop" and "over the full length of the shot"; "for two seconds" mostly does nothing.

## Vertical and horizontal
At the same pan speed, a 9:16 frame is narrower, so its edges sweep past faster and judder sooner: keep sideways moves slower in vertical. The long side of a vertical frame runs up and down, so tilts and crane moves have more room. 16:9 suits trucking and panning.

## In 开拍
Each segment in the cut can take `move`: `"in"` and `"out"` scale steadily between 1× and 1.15×; `"left"`, `"right"`, `"up"` and `"down"` slide steadily across a picture enlarged 1.15×. The move runs the whole segment and its speed depends on `dur`: the same 15% is an obvious push over 2 seconds and barely visible over 6. It is digital with no parallax: good for giving stills and locked shots some life, no substitute for a real dolly, orbit or crane. On clips already generated with camera motion, keep `move` at `"none"`, or the two motions fight. Wording for each move: [[camera-terms-in-prompts]]; sharing motion between the camera and the action: [[motion-description]].
