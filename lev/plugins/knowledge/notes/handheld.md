---
id: handheld
title: 手持感
title_en: Handheld
topic: camera
tags: [运镜, 手持, 真实感]
sources: [LearnPrompt/awesome-seedance, wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3, Vincentwei1021/video-shotcraft, Emily2040/seedance-2.0]
---
手持是有人拿着摄影机拍：画面有呼吸般的轻微起伏，跟着人走时会颠一点。它让观众觉得「有人在现场」：真实、即时、不加修饰。vlog、街头采访、自拍口播、纪录片和慌乱的戏，都靠这种感觉。

## 三个程度
| 程度 | 画面 | 适合 |
|---|---|---|
| 呼吸感 | 几乎固定，轻微起伏 | 采访、口播、vlog 里坐着说话 |
| 走动 | 跟着人走，步子带来的颠簸 | 纪实跟拍、探店、街头 |
| 剧烈 | 大幅晃动、快速转向 | 慌乱、追逐、打斗，只用几秒 |

大多数时候要的是第一种或第二种。剧烈晃动在生成视频里很容易把脸和手晃坏，观众也会晕。

## 什么时候用，什么时候别用
- **用**：要真实感和现场感；用户自己拍的感觉（UGC，见 [[ugc-style-ai]]）；紧张、失控；主观视角（见 [[pov-shot]]）。
- **别用**：产品广告的主角镜头、奢侈品、讲究秩序和控制的场面；画面里有要读的字；一场冷静的谈判。经验规则：在讲控制的戏里手持，等于在说「失控」。
- 同一场里，手持和三脚架的镜头别没理由地交替，像两个人拍的。

## 写进提示词
写「轻微」「自然」，并说明构图保持清楚；别写「剧烈晃动」「shaky cam」，模型会晃过头。
- 中文：「手持拍摄，与他的肩同高，随他向右走时轻微起伏，构图始终清楚，没有甩动。」
- 英文：「Handheld, level with his shoulders, drifting right with him; small natural instability, the framing stays readable, no whips.」
- 中文：「手持，镜头有轻微的呼吸感晃动，她一直在画面中央。」
- 英文：「Subtle handheld shoulder camera, small breathing sway, subject kept centred.」

## 用户自拍的感觉
真实感来自「不完美」：轻微晃动、偶尔对焦跑掉、曝光随光线变化、构图有点歪。写清是什么设备、怎么拿，再把电影感关掉：
- 中文：「手机前置摄像头自拍，手臂伸直拿着手机，画面随手臂轻微晃动，偶尔轻微失焦，普通的室内灯光，没有电影感调色，没有美颜。」
- 英文：「Selfie on a phone's front camera held at arm's length; the frame sways slightly with her arm and the focus hunts now and then; ordinary indoor light, no cinematic grading, no beauty filter.」
别同时写「电影级布光」「4K 质感」，自相矛盾；景别别比胸口以上更近，太近会暴露生成的脸。台词要短，一句一个意思，十几个字以内（见 [[realism-imperfections]]）。

## 竖屏和横屏
竖屏手持就是手机的语言，自拍、探店、开箱都是竖屏手持，观众最熟悉。横屏手持更像纪录片或电影里的紧张段落。竖屏里人离镜头近，晃动显得更大，幅度要比横屏再小一点。

## 常见错误
- 晃得太厉害，脸跟着变形。
- 每条都手持，没有一个稳的镜头让观众歇一下。
- 产品广告用手持，显得廉价。
- 手持配上精致的影棚光，观众说不清哪里不对，但不信。

## 在开拍里
- 剪辑单里没有「晃动」效果，`move` 是匀速的推和移，不像手持；手持感只能生成或者真拍。
- 晃得太厉害，开拍里没法稳定，用更轻的说法重新生成。
- 手持片段别用 `speed` 放慢：剪辑不补帧，晃动会变得一顿一顿。
- 日常 vlog 的拍法见 [[vlog-day-in-life]]，产品广告为什么要稳见 [[product-ad]]，其他运镜见 [[camera-movement]]。

<!-- en -->
Handheld means a person holds the camera: the frame breathes slightly, and bumps a little when following someone. It tells the viewer that someone is there: real, immediate, unpolished. Vlogs, street interviews, selfie talking heads, documentaries and panicked scenes all rely on it.

## Three levels
| Level | Picture | Suits |
|---|---|---|
| Breathing | Almost locked, a slight sway | Interviews, talking heads, seated vlog chat |
| Walking | Following on foot, with the bob of footsteps | Documentary follows, shop visits, street |
| Violent | Big shakes, fast turns | Panic, chases, fights, a few seconds only |

Most of the time you want the first or second. Violent shake in a generated video easily breaks faces and hands, and makes viewers queasy.

## When to use it, and when not
- **Use it** for realism and presence; the feel of something a user shot themselves (UGC; see [[ugc-style-ai]]); tension and loss of control; first-person views (see [[pov-shot]]).
- **Avoid it** for the hero shots of a product ad, luxury, scenes about order and control, shots with text to read, a calm negotiation. A rule of thumb: going handheld in a scene about control says "control is slipping".
- Within one scene, don't alternate handheld and tripod shots without a reason; it looks like two different crews.

## In the prompt
Write "slight" and "natural" and say the framing stays readable; avoid "violent shaking" or "shaky cam", which makes models overdo it.
- English: "Handheld, level with his shoulders, drifting right with him; small natural instability, the framing stays readable, no whips."
- Chinese: 「手持拍摄，与他的肩同高，随他向右走时轻微起伏，构图始终清楚，没有甩动。」
- English: "Subtle handheld shoulder camera, small breathing sway, subject kept centred."
- Chinese: 「手持，镜头有轻微的呼吸感晃动，她一直在画面中央。」

## The self-shot look
Realism comes from imperfection: a little shake, focus that hunts now and then, exposure shifting with the light, slightly crooked framing. Name the device and how it is held, then switch the cinematic polish off:
- English: "Selfie on a phone's front camera held at arm's length; the frame sways slightly with her arm and the focus hunts now and then; ordinary indoor light, no cinematic grading, no beauty filter."
- Chinese: 「手机前置摄像头自拍，手臂伸直拿着手机，画面随手臂轻微晃动，偶尔轻微失焦，普通的室内灯光，没有电影感调色，没有美颜。」
Don't also ask for "cinematic lighting" or "4K quality"; it contradicts itself. Keep framing no tighter than chest up, since closer exposes generated faces, and keep lines short: one idea per line, about eight words at most (see [[realism-imperfections]]).

## Vertical and horizontal
Vertical handheld is the language of the phone: selfies, shop visits and unboxings are all handheld 9:16, and viewers know it best. Handheld 16:9 feels more like the tense stretch of a documentary or film. In vertical the person is usually closer to the lens, so the shake looks bigger; keep it smaller than in 16:9.

## Common mistakes
- So much shake that the face warps with it.
- Handheld on every shot, with no steady shot to let the viewer rest.
- Handheld in a product ad, which looks cheap.
- Handheld with polished studio lighting: viewers can't say what's wrong, but they don't believe it.

## In 开拍
- The cut has no shake effect; `move` gives smooth pushes and slides, nothing like handheld. Handheld only comes from generation or a real camera.
- If a clip shakes too much, 开拍 can't stabilise it; regenerate with gentler wording.
- Don't slow handheld clips with `speed`: the cut doesn't interpolate frames, so the shake turns into a stutter.
- Shooting everyday vlogs: [[vlog-day-in-life]]; why product ads stay steady: [[product-ad]]; other moves: [[camera-movement]].
