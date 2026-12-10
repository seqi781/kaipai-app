---
id: pov-shot
title: 主观镜头
title_en: POV shots
topic: camera
tags: [主观镜头, 第一人称, 提示词]
sources: [masonmosen/muse-video-prompt-skill, LearnPrompt/awesome-seedance, wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
主观镜头是让摄影机变成某个人的眼睛：观众看到的，就是他看到的。它有两种用法：一是戏里的一个镜头，先拍人在看，再给他看到的东西；二是整条视频都是第一人称，短视频里「POV：你是……」这一类（见 [[pov-video]]）。

## 戏里的主观镜头
标准的三步：**人在看 → 他看到的 → 他的反应**。没有前面那个「在看」的镜头，观众不知道这是谁的眼睛，主观镜头就成了一个普通的空镜。从人的眼神直接切到他看到的东西，叫「看的剪辑」；主观镜头那一条里不需要出现这个人。最后给反应，看到的东西才有了意义（见 [[reaction-shots]]）。经验值：主观镜头 1.5 到 3 秒。

## 几种第一人称
| 视角 | 画面里看得见什么 | 适合 |
|---|---|---|
| 眼睛高度、手持 | 自己的双手在画面下方边缘 | 生活、开箱、探店、恋爱 POV |
| 胸前固定（运动相机） | 胸口以下、双手，画面边缘略弯 | 做饭、骑行、手工 |
| 车把、头盔 | 车把和双手，或者头盔边缘 | 骑行、滑雪、驾驶 |
| 行车记录仪 | 引擎盖、前方道路 | 驾驶、公路 |

自拍不是主观镜头：观众看到的是那个人，不是他的眼睛看到的东西。

## 生成时的坑
- **「自己」跑进画面**：只用文字写第一人称，模型经常把这个人拍进去，几秒后冒出他的脸或肩膀。
- **出现第三只手**：没说清左右手各在做什么，手会多出来。
- **拍到摄影机**：镜子、玻璃里出现相机，或者画面里有人拿着相机。
- **一条里换场景**：第一人称很容易被做成几个镜头拼起来。

## 怎么写
1. **先出首帧**：用 `ai_image` 生成一张从这个人眼睛看出去的画面，双手在画面下方，作为视频的首帧。首帧已经是第一人称，模型就不会把人拍进去；只靠文字，常常会拍进去（见 [[starting-frame-first]]）。
2. **单独一段写强约束**：
   - 中文：「全程严格第一人称：镜头就是我的眼睛，我本人绝不入镜，只允许双手或前臂偶尔出现在画面下方边缘。摄像机本身永远不出现在画面中，包括镜子和玻璃的反射。」
   - 英文：「Strict first person throughout: the camera is my eyes. I never appear in the frame; only my hands or forearms may show at the bottom edge. The camera itself never appears, including in mirrors or glass.」
3. **分配左右手**：「左手拿着咖啡，右手推开玻璃门」/「left hand holds the coffee, right hand pushes the glass door open」。
4. **写清视角和机身感觉**：眼睛高度还是胸前；走路时轻微的起伏，转头时有一点模糊（见 [[handheld]]）。
5. **开头就在动作中**：第一帧已经在走、已经伸出手，而不是一个空画面。
6. 运动相机、行车记录仪这类，别加电影感的调色和浅景深，否则一眼假。

## 竖屏和横屏
竖屏是「手机里的眼睛」：低头看手里的东西、走在街上、推开门，都很自然，画面下方留给双手。横屏更像驾驶、游戏和运动相机。

## 常见错误
- 主观镜头前没有「在看」的镜头。
- 双手太大、挡住了要看的东西。
- 第一人称的画面配了第三人称的运镜（环绕、航拍）。
- 一条主观镜头太长，观众开始晕。

## 在开拍里
- `ai_image` 出首帧时用和视频一样的 `aspect_ratio`，再把它放在 `ai_video` 的 `images` 第一张；同一条视频的几段 POV 用 `ai_videos` 一次生成。
- 剪辑单里 `move` 用 `"none"`，第一人称的晃动要在素材里；开头的「POV：……」用段上的 `text` 配 `text_style: "title"`。
- 约束的写法见 [[constraints-and-negatives]]。

<!-- en -->
A POV shot turns the camera into someone's eyes: what the viewer sees is what they see. It is used two ways: as one shot within a scene, where we first see the person looking and then what they see; and as a whole first-person video, the "POV: you're…" kind in short-form (see [[pov-video]]).

## POV within a scene
The standard three steps: **someone looks → what they see → their reaction**. Without the look first, viewers don't know whose eyes these are and the POV becomes an ordinary cutaway. Cutting straight from a person's gaze to what they see is a cut on the look, and the POV clip itself doesn't need the person in it. Finish on the reaction, which gives what they saw its meaning (see [[reaction-shots]]). A rule of thumb: POV shots run 1.5 to 3 seconds.

## Kinds of first person
| View | What shows in frame | Suits |
|---|---|---|
| Eye height, handheld | Your own hands at the bottom edge | Lifestyle, unboxing, shop visits, dating POVs |
| Chest-mounted (action camera) | Below the chest, both hands, slightly curved edges | Cooking, cycling, crafts |
| Handlebar, helmet | The handlebars and hands, or the helmet's rim | Cycling, skiing, driving |
| Dashcam | The bonnet and the road ahead | Driving, road trips |

A selfie is not a POV: viewers see the person, not what their eyes see.

## Traps in generation
- **The viewer walks into the picture.** With first person described in text alone, the model often shows the person, with a face or shoulder popping up a few seconds in.
- **A third hand.** If you don't say what each hand does, extra hands appear.
- **The camera shows up.** A camera appears in a mirror or glass, or someone in the frame is holding one.
- **Scene jumps inside one clip.** First-person clips are easily turned into several shots stitched together.

## How to write it
1. **Make the starting frame first.** Use `ai_image` to generate a view out of this person's eyes, hands at the bottom of the frame, and use it as the starting frame. When the first frame is already first person, the model keeps the person out; with text alone it often doesn't (see [[starting-frame-first]]).
2. **Put a hard constraint in its own paragraph:**
   - English: "Strict first person throughout: the camera is my eyes. I never appear in the frame; only my hands or forearms may show at the bottom edge. The camera itself never appears, including in mirrors or glass."
   - Chinese: 「全程严格第一人称：镜头就是我的眼睛，我本人绝不入镜，只允许双手或前臂偶尔出现在画面下方边缘。摄像机本身永远不出现在画面中，包括镜子和玻璃的反射。」
3. **Assign the hands:** "left hand holds the coffee, right hand pushes the glass door open" / 「左手拿着咖啡，右手推开玻璃门」.
4. **Say where the eyes are and how the body moves:** eye height or chest; a slight bob while walking, a little blur on head turns (see [[handheld]]).
5. **Start mid-action:** the first frame is already walking or already reaching, not an empty picture.
6. For action-camera and dashcam looks, leave out cinematic grading and shallow focus, or it looks fake at once.

## Vertical and horizontal
Vertical is "eyes through a phone": looking down at something in your hands, walking down a street, pushing a door open all feel natural, with the bottom of the frame left for hands. 16:9 feels more like driving, games and action cameras.

## Common mistakes
- No look shot before the POV.
- Hands so large they hide what we're meant to see.
- First-person footage with third-person moves (orbits, aerials).
- A POV held so long viewers get dizzy.

## In 开拍
- When making the starting frame with `ai_image`, use the same `aspect_ratio` as the video, then put it first in `ai_video`'s `images`; generate a video's several POV clips in one `ai_videos` call.
- Keep `move` at `"none"` in the cut, since first-person sway belongs in the footage; put the opening "POV: …" in the segment's `text` with `text_style: "title"`.
- Writing constraints: [[constraints-and-negatives]].
