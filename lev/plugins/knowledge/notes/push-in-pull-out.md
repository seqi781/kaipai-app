---
id: push-in-pull-out
title: 推镜与拉镜
title_en: Push in and pull out
topic: camera
tags: [运镜, 推镜, 拉镜]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, Moh4696/cinematic-skill, dacnay816y62-hub/cinema-dna-21x9x3]
---
推镜是摄影机朝主体前进，画面越来越紧；拉镜是往后退，画面越来越宽。推，是让观众更靠近一个人的内心；拉，是让观众看清这个人处在什么地方。两者是最常用、也最容易用滥的运镜。

## 什么时候推
- 人物有变化的时候：意识到、下决心、听到一句重话。推镜放大的是变化，脸上什么都没发生就推，是空推。
- 一句话说到关键词时开始推，在下一个节拍前停住。
- 讲解和口播里，说到重点时慢慢推近一点，比加特效更自然。
- 慢推：一条 5 到 8 秒的镜头从近景推到特写，几乎察觉不到，却越来越紧。快推：1 到 2 秒推近一级，是重音，用多了像综艺。

## 什么时候拉
- **揭示**：从一个细节拉开，让新的环境改变意思（手里的车票拉开，是空无一人的站台）。拉之前先想好：拉开后露出的东西是什么，它改变了什么。
- **收尾**：一段或整条视频结束时慢慢拉远，人物变小，情绪放下。
- **孤立**：人越来越小、周围越来越空。
- 别在这一刻还没落地时就开始拉：话还没说完就拉开，像镜头先走了。

## 推镜不是变焦
推镜时机位真的往前走：近处的人比身后的墙放大得快，空间有纵深。变焦是机位不动、镜头放大，整个画面一起变大，更平、更像新闻。提示词里不写清楚，模型常常给你变焦。

## 写进提示词
- 中文：「近景。镜头缓慢向前移动推近她（不是变焦），她比身后的墙放大得更快；她读完信抬起头时，镜头停在眼睛的特写上。镜头只有这一种运动。」
- 英文：「Medium close-up. The camera slowly moves forward toward her (not a zoom); she grows faster than the wall behind her. As she finishes the letter and looks up, it settles on a close-up of her eyes. One camera move only.」
- 拉镜揭示：「镜头从她手里的车票缓慢后拉，露出她坐在空荡荡的站台长椅上，四周没有别人，最后停在全景。」/「The camera pulls back slowly from the ticket in her hand to reveal her alone on a bench on an empty platform, settling on a full shot.」
拉镜露出来的东西，模型只能照提示词去编，所以要写清楚露出什么；也可以在 `ai_video` 的 `images` 里，首帧之后再放一张地点的参考图试试。

## 竖屏和横屏
竖屏推近人脸时，推向眼睛，而不是画面正中：结束时眼睛在上三分之一。竖屏拉镜多露出的是上下（天空、地面、楼层），揭示的内容最好也是竖向的。横屏拉镜露出的是左右，适合揭示人群、风景、两个人之间的距离。

## 常见错误
- 每个镜头都推，推镜不再有意义。
- 生成时推得太快：脸和手开始变形。超过「较快」就拆成剪辑里的一次切换（见 [[shot-sizes]]）。
- 推镜和环绕、横摇写在同一条里，模型乱漂（见 [[camera-movement]]）。
- 推到最后停在一片空白上：终点要是一个东西。

## 在开拍里
- 剪辑单的 `move: "in"` 是从 1 倍匀速放大到 1.15 倍，`"out"` 反过来，整段都在动。5 到 8 秒的段落是很慢的推，适合口播和图片；2 到 3 秒就是一次明显的推。
- 数码推镜总是推向画面正中。横屏素材放进竖屏时，先用 `focus` 把人脸放到画面中间，推起来才是推向人；两边画幅相同时 `focus` 不起作用。
- 它没有视差，看起来像变焦；要真实的推镜，就生成。生成的片段里已经在推，`move` 用 `"none"`。
- 同一条素材切到更紧的裁切（不是慢慢推）是另一种手法，见 [[punch-in-zoom]]；推镜加变焦的反向组合见 [[dolly-zoom]]。

<!-- en -->
A push-in moves the camera toward the subject so the frame keeps tightening; a pull-out moves it away so the frame keeps widening. Pushing in brings the viewer closer to what a person feels; pulling out shows where that person is. They are the most common moves, and the easiest to overuse.

## When to push in
- When the character changes: a realisation, a decision, hearing something heavy. A push magnifies change; pushing in on a face where nothing happens is an empty push.
- Start the push as the line reaches its key word and stop before the next beat.
- In explainers and talking heads, a slow push as the speaker hits the main point feels more natural than an effect.
- A slow push: a 5 to 8 second shot moving from medium close-up to close-up, barely noticeable, steadily tighter. A fast push: one size in 1 to 2 seconds, an accent; overused, it looks like reality TV.

## When to pull out
- **Reveal.** Start on a detail and widen until the setting changes its meaning (the ticket in her hand, then the empty platform). Decide first what the wider frame shows and what it changes.
- **Ending.** Pull back slowly as a sequence or the whole video ends; the person shrinks and the feeling settles.
- **Isolation.** The person gets smaller, the space around them emptier.
- Don't start pulling before the moment lands: widening before the line is finished feels like the camera left early.

## A push is not a zoom
In a push-in the camera really travels forward: the near person grows faster than the wall behind, and the space has depth. In a zoom the camera stays put and the lens magnifies, so everything grows together; it looks flatter, more like news. If the prompt doesn't say which, models often give you a zoom.

## In the prompt
- English: "Medium close-up. The camera slowly moves forward toward her (not a zoom); she grows faster than the wall behind her. As she finishes the letter and looks up, it settles on a close-up of her eyes. One camera move only."
- Chinese: 「近景。镜头缓慢向前移动推近她（不是变焦），她比身后的墙放大得更快；她读完信抬起头时，镜头停在眼睛的特写上。镜头只有这一种运动。」
- A pull-out reveal: "The camera pulls back slowly from the ticket in her hand to reveal her alone on a bench on an empty platform, settling on a full shot." / 「镜头从她手里的车票缓慢后拉，露出她坐在空荡荡的站台长椅上，四周没有别人，最后停在全景。」
Whatever a pull-out reveals, the model has to invent from the prompt, so say what appears. You can also try adding a reference image of the location after the starting frame in `ai_video`'s `images`.

## Vertical and horizontal
When pushing in on a face in 9:16, push toward the eyes rather than the frame centre, ending with the eyes on the upper third. A vertical pull-out reveals more above and below (sky, ground, floors), so pick something vertical to reveal. A 16:9 pull-out reveals the sides: crowds, landscapes, the distance between two people.

## Common mistakes
- Pushing in on every shot until pushing means nothing.
- Generating too fast a push: faces and hands start to warp. Anything beyond "brisk" should become a cut instead (see [[shot-sizes]]).
- Writing a push together with an orbit or pan in one clip, so the model drifts (see [[camera-movement]]).
- Ending the push on empty space: the end point should be something.

## In 开拍
- In the cut, `move: "in"` scales steadily from 1× to 1.15× and `"out"` does the reverse, across the whole segment. On a 5 to 8 second segment it is a very slow push, good for talking heads and stills; on 2 to 3 seconds it is clearly visible.
- The digital push always heads for the frame centre. When landscape footage goes into a vertical cut, use `focus` to put the face in the middle first, so the push goes toward the person; when the source and the cut have the same shape, `focus` does nothing.
- It has no parallax and looks like a zoom; for a real push, generate it. If a generated clip already pushes, keep `move` at `"none"`.
- Cutting the same clip to a tighter crop (rather than easing in) is a different technique: [[punch-in-zoom]]; the push combined with an opposite zoom: [[dolly-zoom]].
