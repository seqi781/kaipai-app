---
id: dolly-zoom
title: 希区柯克变焦
title_en: Dolly zoom
topic: camera
tags: [运镜, 希区柯克变焦, 特效镜头]
sources: [wuwangzhang1216/DirectorSKILL, dacnay816y62-hub/cinema-dna-21x9x3]
---
希区柯克变焦（滑动变焦）是摄影机朝一个方向移动，同时镜头朝相反方向变焦：主体在画面里大小不变，身后的空间却被拉长或压扁。观众会感到一阵眩晕，好像脚下的世界在动。它属于「恍然大悟」「恐惧袭来」的那一刻。

## 两个方向
- **机位前进、镜头拉远（变焦到广角）**：人不变，背景向远处退、越来越宽。像世界在离开他：孤立、失重、眩晕。
- **机位后退、镜头推近（变焦到长焦）**：人不变，背景向前压过来、越来越大。像什么东西在逼近：压迫、恐惧、意识到危险。

## 什么时候用
- 一个人突然明白了什么：真相、背叛、中奖。
- 眩晕、恐高、惊慌失措。
- 喜剧里的夸张：一个很小的事被当成天塌了，在短视频的梗里很常见。
一条片子里最多用一次，多了就成了杂耍。经验值：慢的 3 到 4 秒让人发毛，快的 1 到 2 秒是一记重击。

## 拍得出来的条件
- 背景要有很强的纵深：走廊、长街、楼梯、远处的山。背景是一面墙，变焦什么也看不出来。
- 人在画面中央，站着不动，表情就是那一刻的反应。

## 生成时
模型对这个运镜很不熟，提示词资料里也很少见，只写「希区柯克变焦」或 vertigo effect，多半得到普通的推镜或变焦。写清楚它的机制：
- 中文：「镜头向她推近的同时变焦拉远，两者速度相同：她在画面里的大小始终不变，身后的走廊被拉长、向远处退去。她站在画面中央一动不动，睁大眼睛。」
- 英文：「The camera moves toward her while the lens zooms out at the same rate, so she stays the same size in the frame while the corridor behind her stretches away. She stands still in the centre, eyes widening.」
- 成功率低：一次生成几条，挑一条（见 [[prompt-iteration]]）；首帧用一张纵深很强的图（见 [[starting-frame-first]]）。

## 做不出来时，在剪辑里合成
道理很简单：变焦和剪辑里的数码放大是一回事。所以「真实的机位移动」加「剪辑里反方向的数码缩放」就是一个希区柯克变焦：
1. 生成一条很慢、幅度很小的推镜或拉镜，人居中不动，整条下来人只变大或变小一成多。
2. 机位后退的那条，剪辑里加 `move: "in"`（放大到 1.15 倍），抵消人的变小，背景就会压过来。
3. 机位前进的那条，加 `move: "out"`（从 1.15 倍缩回 1 倍），抵消人的变大，背景就会退远。
4. `move` 只有 15%，而且是匀速的，和生成片段的速度不一定完全对上，人可能有一点「呼吸」。在 540p 预览里看，不对就换一条。

还不行，就用一次快速推近到脸加一个音效代替，冲击力差不多（见 [[punch-in-zoom]]）。

## 竖屏和横屏
竖屏选纵向有纵深的背景：往远处延伸的走廊、长街、楼梯，人在中央。横屏背景两侧的变化更明显，效果更强。

## 常见错误
- 没有理由地用，或者一条里用好几次。
- 背景太平，看不出变化。
- 人在动，观众分不清是人在动还是空间在动。
- 只写名字不写机制，生成出来是普通推镜。

## 在开拍里
剪辑单的 `move` 能补上「变焦」那一半（见上面的合成办法），「机位移动」那一半要生成。推和拉本身见 [[push-in-pull-out]]，焦段为什么会改变空间感见 [[lens-and-depth-of-field]]，运镜的写法见 [[camera-terms-in-prompts]]。

<!-- en -->
A dolly zoom moves the camera one way while the lens zooms the other, so the subject stays the same size in the frame while the space behind stretches or squashes. The viewer feels a lurch of vertigo, as if the world had moved underfoot. It belongs to the moment of sudden realisation or fear.

## Two directions
- **Camera moves in, lens zooms out (toward wide):** the person holds, the background recedes and widens. The world seems to pull away from them: isolation, weightlessness, vertigo.
- **Camera moves out, lens zooms in (toward long):** the person holds, the background looms forward and grows. Something seems to close in: pressure, dread, sensing danger.

## When to use it
- Someone suddenly understands: a truth, a betrayal, a win.
- Dizziness, fear of heights, panic.
- Comic exaggeration: a tiny thing treated as the end of the world, a familiar short-form meme.
Use it at most once per piece, or it becomes a party trick. Rules of thumb: slow, over 3 to 4 seconds, is unsettling; fast, over 1 to 2 seconds, is a punch.

## What it needs
- A background with strong depth: a corridor, a long street, stairs, distant mountains. Against a wall, nothing visibly changes.
- The person centred and still, with the reaction on their face.

## When generating
Models barely know this move, and it rarely appears in prompt collections. Write only "dolly zoom" or "vertigo effect" and you'll usually get a plain push or zoom. Describe the mechanics:
- English: "The camera moves toward her while the lens zooms out at the same rate, so she stays the same size in the frame while the corridor behind her stretches away. She stands still in the centre, eyes widening."
- Chinese: 「镜头向她推近的同时变焦拉远，两者速度相同：她在画面里的大小始终不变，身后的走廊被拉长、向远处退去。她站在画面中央一动不动，睁大眼睛。」
- The hit rate is low: generate several and pick one (see [[prompt-iteration]]); use a starting frame with strong depth (see [[starting-frame-first]]).

## When it fails, build it in the cut
The idea is simple: a zoom and a digital enlargement in the cut are the same thing. So a real camera move plus an opposite digital scale in the cut is a dolly zoom:
1. Generate a very slow, very small push-in or pull-back, the person centred and still, growing or shrinking by just over a tenth across the clip.
2. On the pull-back, add `move: "in"` in the cut (scaling up to 1.15×) to cancel the shrinking; the background looms forward.
3. On the push-in, add `move: "out"` (scaling from 1.15× back to 1×) to cancel the growing; the background recedes.
4. `move` covers only 15% and runs at an even speed, which may not match the generated move exactly, so the person may "breathe" a little. Check the 540p preview and swap in another clip if it's off.

If that still fails, a fast push to the face plus a sound hit lands almost as hard (see [[punch-in-zoom]]).

## Vertical and horizontal
In 9:16, choose a background with depth running up the frame: a corridor, a long street, stairs receding, the person centred. In 16:9 the change along the side edges is more visible, so the effect is stronger.

## Common mistakes
- Using it for no reason, or several times in one piece.
- A flat background where nothing visibly changes.
- A moving subject, so viewers can't tell whether the person or the space is moving.
- Naming the effect without describing it, and getting an ordinary push.

## In 开拍
The cut's `move` can supply the zoom half (see the method above); the camera-move half has to be generated. Pushes and pulls themselves: [[push-in-pull-out]]; why focal length changes how space feels: [[lens-and-depth-of-field]]; wording for moves: [[camera-terms-in-prompts]].
