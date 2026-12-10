---
id: shot-reverse-shot
title: 正反打
title_en: Shot / reverse shot
topic: camera
tags: [正反打, 对话, 视线]
sources: [wuwangzhang1216/DirectorSKILL, eternityspring/shuohao-skills, liyue-aigc/seedance-2-5-video-director]
---
正反打是拍对话的基本方法：一个镜头对着 A，一个镜头对着 B，来回切。常见的是过肩镜头（前景带着对方的一点肩膀）和单人镜头。谁说话、谁在听、谁占上风，都是靠切给谁、切多近讲出来的。

## 一场对话要哪些镜头
- **双人全景**：先交代两人在哪、谁在左谁在右、离多远。
- **两个过肩**：A 的过肩和 B 的过肩，成对出现。
- **两个单人**：不带对方肩膀，更孤立、更紧。
- **反应和细节**：听的人的脸、手里的杯子。
经验值：一场戏拍六个角度（全景、两个单人、双人、两个细节），剪的时候用四个。生成视频时不用全拍，按要讲的东西挑。

## 几何关系
- 两台机位都在两人连线的同一侧（见 [[axis-180-rule]]）。
- 机位在 A 的肩后，偏离两人视线 20 到 35 度左右；拍 B 时镜像过去。
- 两边用同样的焦段、距离、头顶空间，切过去才像一场对话。
- 肩膀的位置是镜像的：拍 B 时 A 的肩膀在画面左下角，拍 A 时 B 的肩膀就在右下角。肩膀跑到同一个角，说明越轴了。

## 视线
- A 看向画面右侧，B 看向画面左侧，两人才像在对视。
- 视线高度要对：站着的人往下看，坐着的人往上看；拍坐着的人时机位放在站着那人的眼睛高度（见 [[camera-angles]]）。
- 视线离镜头越近，越亲密；直接看镜头是在对观众说话，除非故意，别用。

## 怎么切
- 谁这句话信息量大、情绪重，谁的景别更近。越紧张，景别越近；重要的话说完，留一拍不切。
- 听的人的反应往往比说话的人更重要（见 [[reaction-shots]]）。
- 先听到 B 的声音再切到 B，对话更顺（见 [[j-and-l-cuts]]）。
- 短剧经验值：一刀 2 到 5 秒，3 秒左右是常态；每刀都一样长，就成了「均匀病」。

## 生成时
- 一条片段只拍一个角度、一张脸，A 和 B 分开生成；一条里硬切不可靠。
- 每一条都写清人在画面的哪里、朝哪看：
  - 中文：「近景过肩：前景是他虚化的右肩，在画面左下角；她在画面右三分之一，四分之三侧脸，看向画面左侧的他。」
  - 英文：「Medium close-up over his shoulder: his soft right shoulder fills the bottom-left corner; she is on the right third, three-quarter profile, looking toward him at frame left.」
- 两条的焦段、距离、光的设定写成一样的句子。机位转了 180 度，窗户光在画面里会换到另一边，要写对（见 [[lighting-basics]]）。
- 每个人用同一组参考图，脸才对得上（见 [[character-consistency]]）。
- 要干净的单人，写「画面里只有她一个人，没有别人的肩膀、倒影或影子」。

## 竖屏和横屏
竖屏里两人左右并排很挤，正反打的单人镜头是竖屏短剧对话的主要语言：一次一张脸，脸在画面中间。竖屏过肩时，前景的肩膀只占一侧窄窄的一条，别挡住脸。横屏的过肩更舒展，双人镜头也放得下。

## 常见错误
- 两人都朝同一个方向看，像在背对背说话。
- A 是特写、B 是中景，又没有理由。
- 两边的光、颜色、焦段对不上。
- 一句一切，像节拍器。

## 在开拍里
- A、B 的镜头用 `ai_videos` 一次生成；对白要保留原声时 `keep_audio` 设 0.5 以上，对口型见 [[dialogue-and-lipsync]]。
- 过肩总是做不好时：生成一条横屏 16:9 的双人侧面镜头，在 9:16 的剪辑单里放两次，`fit: "cover"`，`focus` 分别设 `{"x": 0.2}` 和 `{"x": 0.8}`，就裁出了两个单人，光和动作天然一致。代价是放大得多、画面偏软。
- 短剧里怎么用见 [[short-drama]]。

<!-- en -->
Shot / reverse shot is the basic way to film a conversation: one shot on A, one on B, cutting back and forth. The usual forms are the over-the-shoulder (a sliver of the other person's shoulder in the foreground) and the single. Who is speaking, who is listening and who has the upper hand are all told by whom you cut to, and how close.

## The shots a conversation needs
- **A wide two-shot** first: where they are, who is on the left and who on the right, how far apart.
- **Two over-the-shoulders**: A's and B's, as a pair.
- **Two singles**: without the other's shoulder, more isolated and tighter.
- **Reactions and details**: the listener's face, the cup in a hand.
A rule of thumb: shoot six setups for a scene (wide, two singles, a two-shot, two details) and cut with four. When generating you needn't make them all; choose by what the scene has to say.

## Geometry
- Both camera positions stay on the same side of the line between the two people (see [[axis-180-rule]]).
- The camera sits behind A's shoulder, roughly 20 to 35 degrees off the line of their gaze; mirror it for B.
- Use the same focal length, distance and headroom on both sides so the cuts feel like one conversation.
- Shoulders mirror each other: on B's shot, A's shoulder is in the bottom-left corner; on A's shot, B's shoulder is bottom right. If both shoulders land in the same corner, you've crossed the line.

## Eyelines
- A looks toward frame right and B toward frame left, so they seem to look at each other.
- Match eyeline heights: the standing person looks down, the seated one up; shoot the seated person from the standing person's eye height (see [[camera-angles]]).
- The closer the gaze passes to the lens, the more intimate; looking straight into the lens addresses the viewer, so avoid it unless you mean it.

## How to cut
- Whoever's line carries more information or emotion gets the closer size. As tension rises, sizes tighten; after an important line, hold a beat before cutting.
- The listener's reaction often matters more than the speaker (see [[reaction-shots]]).
- Hearing B before cutting to B makes dialogue flow (see [[j-and-l-cuts]]).
- A short-drama rule of thumb: 2 to 5 seconds per cut, around 3 as the norm; give every cut the same length and the scene goes flat.

## When generating
- One angle and one face per clip: generate A and B separately; hard cuts inside a clip are unreliable.
- In every clip, say where each person is in the frame and where they look:
  - English: "Medium close-up over his shoulder: his soft right shoulder fills the bottom-left corner; she is on the right third, three-quarter profile, looking toward him at frame left."
  - Chinese: 「近景过肩：前景是他虚化的右肩，在画面左下角；她在画面右三分之一，四分之三侧脸，看向画面左侧的他。」
- Write the lens, distance and lighting in identical sentences for both clips. The camera has turned 180 degrees, so the window light moves to the other side of the frame; get that right (see [[lighting-basics]]).
- Use the same reference images for each person so faces match (see [[character-consistency]]).
- For a clean single, write "she is the only person in the frame: no one else's shoulder, reflection or shadow".

## Vertical and horizontal
Two people side by side are cramped in 9:16, so singles in shot / reverse shot are the main dialogue language of vertical short drama: one face at a time, centred. In a vertical over-the-shoulder, the foreground shoulder takes only a narrow strip at one side; don't let it cover the face. 16:9 gives the over-the-shoulder room to breathe and fits two-shots easily.

## Common mistakes
- Both people looking the same way, as if talking back to back.
- A in close-up and B in a medium shot for no reason.
- Light, colour or lenses that don't match across the two sides.
- Cutting on every line like a metronome.

## In 开拍
- Generate A's and B's shots in one `ai_videos` call; to keep spoken dialogue, set `keep_audio` to 0.5 or more; lip-sync: [[dialogue-and-lipsync]].
- When over-the-shoulders keep failing: generate a 16:9 two-shot with both in profile, put it in a 9:16 cut twice with `fit: "cover"` and `focus` set to `{"x": 0.2}` and `{"x": 0.8}`, and you have two singles with naturally matching light and action. The cost is a big enlargement and a softer picture.
- Using it in short dramas: [[short-drama]].
