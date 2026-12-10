---
id: punch-in-zoom
title: 数字推镜
title_en: Punch-in zooms
topic: edit
tags: [推镜, 口播, 强调]
sources: [appariciojunior/video-editor-skills, kurbaitaev/ghost-editor, nateherkai/herk-edit-kit]
---
数字推镜：把同一段画面裁切放大，做出「更近的一个镜头」。可以一刀切进去突然推近，也可以在一句话里慢慢推进。口播里它让一台机器像两台：强调重点、盖住跳剪、制造笑点。

## 什么时候用
- 重点句、包袱、数字、行动号召、情绪最重的一句。
- 跳剪的接缝，让剪点读成「换了机位」（见 [[jump-cut]]）。
- 不用：每一刀都推（像在抽搐）；裁掉了脸或字幕；低分辨率素材（720p 放大 1.3 倍就糊了）。

## 放大多少（经验值）
| 用途 | 放大 |
|---|---|
| 跳剪交替，像换了一台机器 | 107%~115% |
| 强调一句话 | 115%~130% |
| 搞笑、惊讶的一下 | 130%~160% |
| 整句慢推 | 从 100% 推到 110%~115% |

## 怎么做
1. **在这句话的第一个字切进去，最后一个字后切回来**。不切回来，推近会一直挂到后面不相干的话上。
2. **围绕脸裁，不是围绕画面中心**：裁完以后眼睛仍在画面上方三分之一附近。
3. **频率**：短视频里最多每 5~10 秒一次，搞笑推近一条片子不超过 3 次；长视频里重点推近大约两三分钟一次。
4. **两种手感**：突然推近用于强调和喜剧；慢推用于情绪和认真的话。
5. **分辨率**：成片是 1080p。1080p 素材放大到约 120% 还看不出糊，4K 素材可以到 200%；720p 的 AI 片段本身已经被放大，别再大幅推近，改成生成一个更近的镜头。
6. **配声音**：搞笑推近配一声轻的「嗖」或者低音一下；严肃的推近不要音效。

## 例子
| 台词 | 画面 |
|---|---|
| 「这件事我只说一次——」 | 100% |
| 「别把钱都放在活期里。」 | 125%，在「别」切入，「里」之后切回 |
| 「为什么？」 | 100% |

## 常见错误
- 推近以后一直不回来。
- 推近对着画面中心，人偏在一边，被裁掉半张脸。
- 推近、推远轮流来，每一刀都在动，观众晕。

## 在开拍里
- `move: "in"`：这一段里从 100% 慢慢推到 115%（以画面中心为准），适合整句慢推。
- `move: "out"`：一切进来就是 115%，再慢慢松回 100%，在剪点上就像一下推近，适合强调。
- 剪辑单没有「静态放大」参数。要一直停在放大的画面上，先用 Bash 做一份裁切副本，推近的那几段把 `src` 换成它，`in`、`dur` 不变（时间完全一样）：
  `ffmpeg -i media/talk.mp4 -vf "crop=iw/1.2:ih/1.2:(iw-ow)/2:(ih-oh)*0.4,scale=1080:1920" -c:a copy media/talk-tight.mp4`
  这是竖屏 1080×1920、放大 120%（1.2），裁切框稍微偏上（0.4）以保住脸；人偏左或偏右时，把 `(iw-ow)/2` 改成 `(iw-ow)*0.3` 这类比例；横屏把 scale 改成 1920:1080。
- 一段里只有一句要推近：把它拆成两三段，后一段的 `in` = 前一段的 `in + dur`（`speed` 为 1 时）。
- 实拍的推拉镜头见 [[push-in-pull-out]]；口播整体做法见 [[talking-head]]；推近作为画面变化的一种，见 [[pattern-interrupts]]。

<!-- en -->
A punch-in enlarges (crops into) the same footage to create a "closer shot", either as a sudden cut or as a slow push during a line. On a talking head it turns one camera into two: emphasis, cover for jump cuts, comic timing.

## When to use it
- The key line, the punchline, a number, the call to action, the most emotional sentence.
- At jump-cut joins, so the cut reads as a change of camera (see [[jump-cut]]).
- Not on every cut (the speaker seems to twitch), not when it crops through the face or the captions, and not on low-resolution footage (720p enlarged 1.3× goes soft).

## How much (rules of thumb)
| Purpose | Scale |
|---|---|
| Alternating at jump cuts, like a second camera | 107–115% |
| Emphasising one line | 115–130% |
| A comic or surprised beat | 130–160% |
| A slow push through a sentence | 100% → 110–115% |

## How
1. **Punch in on the line's first word and back out right after its last word.** Without the second cut, the punch-in hangs over the unrelated lines that follow.
2. **Crop around the face, not around the frame's centre**: after the crop the eyes should still sit about a third of the way down.
3. **Frequency**: at most one every 5–10 seconds in a short, no more than 3 comic punch-ins per video; in long-form, an emphasis punch-in every two or three minutes.
4. **Two feels**: a sudden punch-in for emphasis and comedy; a slow push for emotional or serious lines.
5. **Resolution**: the video is exported at 1080p. 1080p footage takes about 120% without visible softness, 4K footage up to 200%; 720p generated clips are already upscaled, so don't punch in hard on them; generate a closer shot instead.
6. **Sound**: a comic punch-in can take a light whoosh or a low hit; a serious one takes no effect.

## Example
| Line | Picture |
|---|---|
| "I'm only going to say this once—" | 100% |
| "Don't keep all your money in a current account." | 125%, in on "Don't", out after "account" |
| "Why?" | 100% |

## Common mistakes
- Punching in and never coming back.
- Punching in on the frame's centre when the speaker sits off to one side, cutting off half the face.
- Alternating in and out on every cut until viewers feel dizzy.

## In 开拍
- `move: "in"`: a slow push from 100% to 115% across the segment, centred on the frame; good for a slow push through a line.
- `move: "out"`: the segment starts at 115% and eases back to 100%, so at the cut it reads as a punch-in; good for emphasis.
- The cut has no static zoom parameter. To hold an enlarged frame, make a cropped copy once with Bash and point the punch-in segments' `src` at it, keeping `in` and `dur` (the timing is identical):
  `ffmpeg -i media/talk.mp4 -vf "crop=iw/1.2:ih/1.2:(iw-ow)/2:(ih-oh)*0.4,scale=1080:1920" -c:a copy media/talk-tight.mp4`
  This is for vertical 1080×1920 at 120% (1.2), with the crop slightly above centre (0.4) to keep the face; if the speaker sits left or right, change `(iw-ow)/2` to a ratio such as `(iw-ow)*0.3`; for horizontal video use scale 1920:1080.
- When only one line inside a segment should be punched in, split it into two or three segments, each `in` = the previous `in + dur` (with `speed` 1).
- Real camera push-ins are in [[push-in-pull-out]]; the talking-head format in [[talking-head]]; punch-ins as one kind of picture change in [[pattern-interrupts]].
