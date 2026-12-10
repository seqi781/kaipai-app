---
id: orbit-shot
title: 环绕镜头
title_en: Orbit shots
topic: camera
tags: [运镜, 环绕, 产品]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, dacnay816y62-hub/cinema-dna-21x9x3, Vincentwei1021/video-shotcraft]
---
环绕是摄影机沿着一段弧线绕主体移动，始终对着它，主体留在画面中央，背景在身后扫过。它在说「这个时刻、这个东西很重要」：主角的高光、产品亮相、一对恋人、一座雕塑。

## 什么时候用
- **产品主角镜头**：从侧面转到正面，展示形状和质感，最后停在标签上。
- **人物的高光**：变身、胜利、换上新衣服的那一刻。
- **两个人**：绕着拥抱或对视的两人转，世界只剩他们。
- **建筑和雕塑**：从几个侧面看清形体。

不适合：静止的对话（绕着两个说话的人转，会让平静显得焦虑）；从某个侧面看不清的主体；有字要读的画面（字会转走）。

## 弧度和速度
- **转一段就够了**：30 到 90 度最稳，也最好看；完整 360 度是高风险，转到背面时人脸和产品细节最容易变。提示词里写明转多少度。
- **慢**：经验值，5 秒左右转 30 到 45 度显得从容；更快就是能量，也更容易糊。
- **主体别动**：旋转是生成视频里画面糊掉、变形的头号原因。镜头在转，人就站着，只让头发、衣角、灯光动；产品更是一动不动。
- **短**：生成时 3 到 5 秒一条。
- **停在最好的那一面**：结束时正对标签、正对脸，剪辑才有落点。

## 写进提示词
- 中文：「镜头绕她顺时针缓慢环绕约 45 度，始终对着她，她在画面中央；身后的城市灯光从右向左扫过。她站着不动，只有头发被风吹动。」
- 英文：「The camera orbits her slowly clockwise about 45 degrees, always facing her and keeping her centred; the city lights behind sweep from right to left. She stands still; only her hair moves in the wind.」
- 中文：「香水瓶立在深色哑光底座上，镜头从略高于瓶身的侧斜角度开始，缓慢环绕约 60 度到正面四分之三角度，停在标签正对镜头。瓶子本身不动、不变形，一盏柔光从左侧照亮玻璃。」
- 英文：「The perfume bottle stands on a dark matte plinth. The camera starts at a slightly high side angle and orbits slowly about 60 degrees to a front three-quarter view, ending with the label facing camera. The bottle itself does not move or change shape; one soft light from the left catches the glass.」
主体的另一面模型没见过，只能编；有产品的多角度照片，放进 `ai_video` 的 `images` 作参考（第一张是首帧），或者把弧度控制在看得见的那几面。产品怎么拍见 [[product-shots-ai]]。

## 竖屏和横屏
竖屏的背景扫过的宽度窄，适合高的主体：站着的人、瓶子、高跟鞋，人用全景或中景，始终居中。横屏背景扫得更开，适合汽车、建筑、两个人。

## 常见错误
- 拿一个人转 360 度，转回来已经换了张脸（见 [[character-consistency]]）。
- 环绕加推近加上摇写在一条里。
- 转得太快，背景糊成一片，产品变形。
- 转完停在产品背面或侧面，标签看不见。

## 在开拍里
- 剪辑单的 `move` 只能推、拉和平移，改变不了角度，环绕只能生成，或者用下面这个办法。
- **产品转台**：Remotion 插件的 `product-3d` 模板是真正的 3D 转台：给一个 .glb 模型（`model`，不超过 20MB），它在圆形底座上大约每 6 秒转一整圈，不会变形；只有一张透明底的 PNG（`image`）时，产品左右轻摆，不会转到背面。`motion` 可选 `spin`、`sway`、`still`，适合 4 到 8 秒的一段（见 [[remotion-templates-and-themes]]）。
- **不转产品，转光**：镜头和产品都固定，让一束光慢慢扫过表面，反光沿着瓶身移动，生成起来比环绕稳得多（见 [[insert-and-detail-shots]]）。
- 其他运镜见 [[camera-movement]]。

<!-- en -->
An orbit moves the camera along an arc around the subject, always facing it, keeping it centred while the background sweeps behind. It says "this moment, this thing, matters": a hero beat, a product reveal, a couple, a sculpture.

## When to use it
- **Product hero shots.** From the side round to the front, showing shape and material, ending on the label.
- **A character's big moment.** A transformation, a win, the moment the new outfit is on.
- **Two people.** Circling an embrace or a long look, so the world is just them.
- **Buildings and sculpture.** Seeing the form from several sides.

Not for a still conversation (circling two people talking makes calm look anxious), subjects that don't read from every side, or frames with text to read (the text rotates away).

## Arc and speed
- **Part of a circle is enough.** 30 to 90 degrees is the most reliable and often the best-looking; a full 360 is high risk, since faces and product details change most when the camera swings round the back. Write the number of degrees into the prompt.
- **Slow.** A rule of thumb: 30 to 45 degrees over about 5 seconds feels composed; faster brings energy and more blur.
- **Keep the subject still.** Rotation is the main reason generated video turns to mush or warps. While the camera circles, the person stands still and only hair, clothes and light move; a product doesn't move at all.
- **Short.** 3 to 5 seconds per generated clip.
- **Stop on the best side.** End square to the label or the face so the edit has somewhere to land.

## In the prompt
- English: "The camera orbits her slowly clockwise about 45 degrees, always facing her and keeping her centred; the city lights behind sweep from right to left. She stands still; only her hair moves in the wind."
- Chinese: 「镜头绕她顺时针缓慢环绕约 45 度，始终对着她，她在画面中央；身后的城市灯光从右向左扫过。她站着不动，只有头发被风吹动。」
- English: "The perfume bottle stands on a dark matte plinth. The camera starts at a slightly high side angle and orbits slowly about 60 degrees to a front three-quarter view, ending with the label facing camera. The bottle itself does not move or change shape; one soft light from the left catches the glass."
- Chinese: 「香水瓶立在深色哑光底座上，镜头从略高于瓶身的侧斜角度开始，缓慢环绕约 60 度到正面四分之三角度，停在标签正对镜头。瓶子本身不动、不变形，一盏柔光从左侧照亮玻璃。」
The model has never seen the other side of the subject and must invent it. If you have photos of the product from several angles, add them to `ai_video`'s `images` as references (the first is the starting frame), or keep the arc within the sides you can show. Shooting products: [[product-shots-ai]].

## Vertical and horizontal
In 9:16 the background sweep is narrow, which suits tall subjects: a standing person, a bottle, a pair of heels; keep people at full or medium shot and centred. In 16:9 the background sweeps wider, suiting cars, buildings and couples.

## Common mistakes
- A 360 around a person who comes back with a different face (see [[character-consistency]]).
- An orbit, a push-in and a tilt in one clip.
- Orbiting so fast the background smears and the product warps.
- Finishing on the back or side of the product, with the label out of sight.

## In 开拍
- The cut's `move` only pushes, pulls and slides; it can't change the angle. Orbits come from generation, or from the option below.
- **A product turntable.** The Remotion plugin's `product-3d` template is a real 3D turntable: give it a .glb model (`model`, up to 20 MB) and it turns about once every 6 seconds on a round pedestal, without warping; with only a transparent PNG (`image`) the product sways side to side and never turns to its back. `motion` can be `spin`, `sway` or `still`; it suits a 4 to 8 second segment (see [[remotion-templates-and-themes]]).
- **Move the light, not the product.** Keep the camera and the product still and let a light travel slowly across the surface, so the highlight walks along the bottle; it generates far more reliably than an orbit (see [[insert-and-detail-shots]]).
- Other moves: [[camera-movement]].
