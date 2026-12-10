---
id: lighting-basics
title: 布光基础
title_en: Lighting basics
topic: camera
tags: [布光, 光比, 提示词]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0]
---
光决定脸和东西的形状、观众先看哪里、画面是什么情绪。生成画面时，光是构图之外最能拉开质量的一项，而且要写「光从哪来」，不写「氛围好」。

## 光的几个角色
| 角色 | 做什么 | 不写会怎样 |
|---|---|---|
| 主光 | 最亮的那盏，决定方向和影子 | 模型给一个哪儿都亮的平光 |
| 辅光 | 把暗面提亮一点，决定光比 | 暗面一片死黑或者完全没有暗面 |
| 轮廓光（逆光） | 从背后勾出头发和肩膀，把人和背景分开 | 人糊在背景里，画面发闷；模型很少自己加 |
| 背景光 | 照亮背景的一块，拉开层次 | 背景一片黑或一片灰 |
| 实用光 | 画面里看得见的灯：台灯、屏幕、霓虹 | 光没有来源，像打了虚假的光 |
| 眼神光 | 眼睛里的反光点 | 眼神是死的 |

单一光源（一扇窗、一盏灯）最自然，也是生成时最稳的默认做法。三点布光（主光、辅光、轮廓光）适合采访、产品，以及要保持同一张脸的系列镜头；用它时每条提示词都写上轮廓光。

## 方向
- **正面光**：平，皮肤干净，美妆和广告常用。
- **45 度侧前方**：最常用，脸有立体感。
- **90 度侧光**：半张脸在暗处，戏剧、矛盾、两面性。
- **侧逆光、逆光**：轮廓发亮，唯美；完全逆光就是剪影。
- **顶光**：正午、审讯室，眼窝发黑。
- **底光**：恐怖、诡异，一个项目最多一次。
方向按画面写，不按人物写：「光从画面左侧来，照亮画面左边那半张脸」比「照亮她的右脸」不容易错。

## 光比
亮面和暗面的亮度比，经验值：1:1 很平（喜剧、新闻、美妆）；2:1 自然（电视剧、口播）；4:1 有戏（剧情）；8:1 以上很暗很硬（悬疑、黑色电影）。生成特写时模型常把光比拉回 2:1 左右，要的光比要重复写清，最好写成看得见的样子：「右半边脸暗下去，几乎看不清细节」。

## 硬光和软光
- **硬光**：光源小或远（直射的太阳、裸灯泡、聚光灯），影子边缘清晰，有质感，有戏剧性。提示词写影子：「影子边缘清晰锐利」。
- **软光**：光源大或近（阴天、隔着纱帘的窗、反光板、柔光箱），明暗过渡柔和，显皮肤好。写「没有明显的影子边缘」。
- **衰减**：光离得越近，掉得越快。「一支蜡烛，脸是亮的，两米外的墙是黑的」比「烛光房间」管用得多。

## 写进提示词
- 中文：「单一光源：左侧一扇大窗的阴天柔光照亮她的脸，右半边脸柔和地暗下去（光比约 4:1）；身后一盏暖色台灯勾出头发的轮廓；眼睛里能看到窗户的反光。」
- 英文：「One source: soft overcast light from a large window on the left lights her face; the right side falls off gently into shadow (about 4:1); a warm desk lamp behind her rims her hair; the window shows as a catchlight in her eyes.」

## 同一场戏的光要一致
每一场写一句光的设定（光源在房间的哪边、什么颜色、软还是硬），原样贴进这场的每一条提示词；再给每个镜头加一句从机位看过去的光（光从画面哪边来）。正反打时机位转了 180 度，窗户光在画面里会换到另一边（见 [[shot-reverse-shot]]）。

## 竖屏和横屏
竖屏口播里脸占的面积大，光比、眼神光最显眼。手机拍的话，面对窗户坐，让窗当主光，别站在吸顶灯正下方。环形灯会在眼睛里留下圆环反光，是一眼能认出的「博主感」。

## 常见错误
- 只写「电影感光线」「氛围感」，等于没写。
- 没有轮廓光，人和背景糊在一起。
- 同一场里光一会儿从左一会儿从右。
- 每个镜头都是 1:1 的平光，什么情绪都没有。

## 在开拍里
剪辑里没法重新打光：`look` 只改颜色（暖、冷、胶片、黑白等），改不了光的方向和影子。光要在生成时定，最好先用 `ai_image` 把光做进首帧（见 [[starting-frame-first]]）。时段和氛围见 [[light-and-mood]]，口播怎么布光见 [[talking-head]]，产品的光见 [[product-shots-ai]]。

<!-- en -->
Light shapes faces and objects, decides where the eye goes first and sets the mood. In generated images it is the biggest quality lever after composition, and it works when you say where the light comes from, not that the atmosphere is "nice".

## The roles of light
| Role | What it does | Leave it out and |
|---|---|---|
| Key | The brightest source; sets direction and shadow | the model gives flat light from everywhere |
| Fill | Lifts the shadow side; sets the ratio | shadows go dead black, or there are none |
| Back / rim | Outlines hair and shoulders from behind, separating person and background | the person sinks into the background and the frame looks muddy; models rarely add it |
| Background | Lights part of the background to separate layers | the background is flat black or grey |
| Practical | A visible lamp: desk lamp, screen, neon | the light has no source and looks fake |
| Eye light | The catchlight in the eyes | dead eyes |

A single source (one window, one lamp) is the most natural and the safest default for generation. Three-point lighting (key, fill, rim) suits interviews, products and series of shots that must keep the same face; when you use it, write the rim light into every prompt.

## Direction
- **Front.** Flat, clean skin; common in beauty and ads.
- **45 degrees to the side.** The workhorse; gives the face shape.
- **90-degree side light.** Half the face in shadow: drama, conflict, duality.
- **Three-quarter back and back light.** Glowing edges, romantic; full back light is a silhouette.
- **Top.** Midday sun, interrogation rooms, dark eye sockets.
- **Under.** Horror and the uncanny; once per project at most.
Describe direction by the frame, not the character: "light from frame left, lighting the half of her face on the left of the frame" is harder to get wrong than "lighting her right cheek".

## Ratio
The brightness of the lit side against the shadow side. Rules of thumb: 1:1 is flat (comedy, news, beauty); 2:1 natural (TV, talking heads); 4:1 dramatic (story); 8:1 and beyond dark and hard (thrillers, noir). On close-ups models tend to drift back toward about 2:1, so restate the ratio you want, ideally as something visible: "the right side of her face drops into shadow, its details barely visible".

## Hard and soft
- **Hard light** comes from a small or distant source (direct sun, a bare bulb, a spotlight): crisp shadow edges, texture, drama. Describe the shadow: "shadows with crisp, sharp edges".
- **Soft light** comes from a large or close source (overcast sky, a window with a sheer curtain, a bounce board, a softbox): gentle transitions, flattering skin. Write "no visible shadow edges".
- **Falloff.** The closer the source, the faster the light drops away. "One candle: her face is bright, the wall two metres behind is black" works far better than "a candlelit room".

## In the prompt
- English: "One source: soft overcast light from a large window on the left lights her face; the right side falls off gently into shadow (about 4:1); a warm desk lamp behind her rims her hair; the window shows as a catchlight in her eyes."
- Chinese: 「单一光源：左侧一扇大窗的阴天柔光照亮她的脸，右半边脸柔和地暗下去（光比约 4:1）；身后一盏暖色台灯勾出头发的轮廓；眼睛里能看到窗户的反光。」

## Keep light consistent within a scene
Write one lighting sentence per scene (which side of the room the source is on, its colour, hard or soft) and paste it verbatim into every prompt for that scene; then add one sentence per shot saying where the light falls from the camera's point of view (which side of the frame it comes from). In a shot / reverse shot the camera turns 180 degrees, so the window light switches to the other side of the frame (see [[shot-reverse-shot]]).

## Vertical and horizontal
In a vertical talking head the face fills more of the frame, so the ratio and catchlights show most. On a phone, sit facing a window and let it be the key; don't stand right under a ceiling light. A ring light leaves round catchlights in the eyes, an instantly recognisable "creator" look.

## Common mistakes
- Writing only "cinematic lighting" or "moody", which says nothing.
- No rim light, so the person merges with the background.
- Light that comes from the left in one shot and the right in the next, within the same scene.
- Flat 1:1 light on every shot, carrying no feeling at all.

## In 开拍
The cut can't relight: `look` changes colour only (warm, cool, film, black and white and so on), not the direction of light or the shadows. Decide the light at generation, ideally by baking it into a starting frame with `ai_image` first (see [[starting-frame-first]]). Time of day and mood: [[light-and-mood]]; lighting a talking head: [[talking-head]]; light for products: [[product-shots-ai]].
