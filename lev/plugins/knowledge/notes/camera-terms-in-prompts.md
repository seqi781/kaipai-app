---
id: camera-terms-in-prompts
title: 提示词里的运镜
title_en: Camera words in prompts
topic: prompt
tags: [运镜, 镜头语言, 提示词]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, masonmosen/muse-video-prompt-skill]
---
模型对运镜词的理解比人想的粗：「推近」可能被做成变焦，「摇镜头」不知道往哪摇，两种运镜写在一起就变成漂。规则只有一条：**一条片段只用一种运镜**，写清起点、方向、速度和终点，其余的运动点名禁止。

## 一条一种
「镜头只有一种运动：缓慢推近。镜头不摇、不升降、不环绕、不晃动。」禁止的是动作，不是东西，所以不会把被禁止的东西「召唤」出来，可以放心写。

不要运镜也要写明：「固定机位，镜头完全不动」。不写，模型常常自己加一个慢推或者漂移。

## 常用写法对照
| 想要 | 中文写法 | English | 注意 |
|---|---|---|---|
| 固定 | 固定机位，镜头不动 | the camera is locked off and does not move | 不写就会漂 |
| 推 | 镜头向前移动，推到近景 | the camera moves forward to a close-up | 推镜是机身移动，变焦推近只是镜头变焦 |
| 拉 | 镜头向后拉开，露出整个房间 | the camera pulls back, revealing the room | |
| 横摇 | 机位不动，镜头向左摇到门口 | the camera stays put and pans left to the door | 只写「摇镜头」，方向由模型随便选 |
| 纵摇 | 机位不动，从她的手摇到脸 | tilts up from her hands to her face | |
| 横移 | 镜头沿着墙平行向左移动 | the camera trucks left along the wall | 前景比背景移得快 |
| 跟拍 | 镜头在她身后齐肩高度跟随 | follows behind her at shoulder height | 写清前、后、侧 |
| 环绕 | 绕她顺时针转约 30 度，她保持在画面中央 | orbits her clockwise about 30 degrees | 写角度，少写「360 度」 |
| 升降 | 镜头垂直升起约一米，保持水平 | rises straight up about a metre, staying level | 写「无人机」会带来航拍感 |
| 手持 | 手持，轻微自然的晃动，没有甩动 | handheld, slight natural sway, no whips | 写「晃动镜头」会晃过头 |
| 移焦 | 焦点从前景的杯子移到后面她的脸，构图不变 | focus shifts from the cup to her face | |

每种运镜什么时候用，见 [[camera-movement]]、[[push-in-pull-out]]、[[orbit-shot]]、[[handheld]]。

## 速度和终点
- 速度词只能互相比较：几乎察觉不到 < 极慢 < 缓慢 < 平稳 < 较快 < 快。到了「较快」以上，脸和手容易糊；又要快又要看清脸，就拆成两条：一条快的拍身体，一条慢的拍脸。
- 一定写终点：「推到近景后停住」「摇到门口停下」。没有终点，镜头会一直走，或在结尾乱动。
- 给运镜一个原因：她站起来，镜头跟着升；有人进门，镜头摇过去。没有原因的运镜像在炫技。

## 景别和角度
用通用的词：大远景、远景、中景、近景（胸部以上）、特写、大特写；平视、仰拍、俯拍、顶拍、过肩（见 [[shot-sizes]]、[[camera-angles]]）。「长镜头」是一个镜头拍很久，「长焦镜头」才是焦段，别写混。

## 难做的
- 滑动变焦（希区柯克变焦）、一镜到底穿过几个房间、360 度环绕：成功率低，换个拍法或留给剪辑（见 [[dolly-zoom]]）。
- 运镜、人物大动作、环境大变化同时发生：太满，模型顾此失彼。人物动得多，镜头就固定；镜头动得多，人物就少动（见 [[motion-description]]）。

## 在开拍里
- 写在 `ai_video` / `ai_videos` 的 `prompt` 里，一条一种运镜。
- 简单的慢推、慢拉、平移，也可以生成一条固定镜头，再在剪辑单里用片段的 `move`（`"in"`、`"out"`、`"left"`、`"right"`、`"up"`、`"down"`）做出来：更可控，也不用重新生成。

<!-- en -->
Models understand camera words more coarsely than people expect: "push in" may come out as a zoom, "pan" without a direction goes wherever it likes, and two moves in one prompt blend into drift. One rule covers most of it: **one camera move per clip**, with its start, direction, speed and end, and every other move forbidden by name.

## One move per clip
"Camera: one move only, a slow push-in. The camera does not pan, tilt, rise, orbit or shake." Forbidding operations (pan, shake) is safe: it names an action, not an object, so it doesn't summon anything into the frame.

Say so when you want no move: "the camera is locked off and does not move". Left unsaid, the model often adds a slow push or a drift on its own.

## Phrases that work
| You want | Write | Note |
|---|---|---|
| Static | the camera is locked off and does not move | unspecified means drift |
| Push in | the camera moves forward to a close-up | a dolly moves the camera; "zoom in" only changes the lens |
| Pull out | the camera pulls back, revealing the whole room | |
| Pan | the camera stays put and pans left to the door | "pan" without a direction is a coin toss |
| Tilt | the camera tilts up from her hands to her face | |
| Truck | the camera trucks left along the wall | foreground passes faster than background |
| Follow | the camera follows behind her at shoulder height | say behind, ahead or beside |
| Orbit | the camera orbits her clockwise about 30 degrees, keeping her centred | give an angle; avoid "360" |
| Pedestal | the camera rises straight up about a metre, staying level | "drone" brings an aerial look |
| Handheld | handheld, slight natural sway, no whips | "shaky cam" overshoots |
| Rack focus | focus shifts from the cup in front to her face behind it; framing unchanged | |

When to use each move: [[camera-movement]], [[push-in-pull-out]], [[orbit-shot]], [[handheld]].

## Speed and end point
- Speed words only work relative to each other: almost imperceptible < very slow < slow < steady < brisk < fast. From "brisk" up, faces and hands smear; if a shot needs speed and a readable face, split it into a fast clip of the body and a slower one of the face.
- Always give an end point: "pushes in to a close-up and holds", "pans to the door and stops". Without one, the camera keeps going or wanders at the end.
- Give the move a reason: she stands, the camera rises with her; someone enters, the camera pans to them. Unmotivated moves look like showing off.

## Sizes and angles
Use standard words: extreme wide, wide, medium, medium close-up (chest up), close-up, extreme close-up; eye level, low angle, high angle, top-down, over the shoulder (see [[shot-sizes]], [[camera-angles]]). In Chinese prompts, 长镜头 means a long take and 长焦镜头 a long lens; don't mix them up.

## Hard moves
- Dolly zoom, a one-take through several rooms, a full 360° orbit: low success rates. Stage it differently or build it in the edit (see [[dolly-zoom]]).
- A camera move, a big body action and a big environmental change at once: too much, and the model drops something. If the person moves a lot, lock the camera; if the camera moves a lot, keep the person still (see [[motion-description]]).

## In 开拍
- Camera words go in the `prompt` of `ai_video` / `ai_videos`, one move per clip.
- Simple slow push-ins, pull-outs and pans can also be made from a locked-off clip with the segment's `move` in the cut (`"in"`, `"out"`, `"left"`, `"right"`, `"up"`, `"down"`): more controllable, and no new generation.
