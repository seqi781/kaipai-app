---
id: performance-prompts
title: 表演级提示词
title_en: Performance prompts
topic: prompt
tags: [表演, 情绪, 微表情]
sources: [liyue-aigc/seedance-2-5-video-director, liangdabiao/make-prompt-seedance2, Emily2040/seedance-2.0, zenstory-ai/drama-skills, wuwangzhang1216/DirectorSKILL]
---
情绪拍不出来，拍得出来的是**眼睛、嘴、呼吸和手**在什么时候、按什么顺序动。表演级提示词像写给演员的走戏单：每 2~3 秒一个节拍，每拍一个主要变化，最大的变化放在后面。

## 情绪弧线
- 一条片段只讲一个小的情绪变化：起点 → 触发 → 最大的变化 → 落点。
- 10 秒 4~5 拍，5 秒 2 拍（写法见 [[timeline-prompting]]）。
- 最大的变化放在最后一两拍，但留约 1 秒余韵：表情停住，呼吸放慢。
- 加一个小意外（一缕头发被吹到脸上、杯子轻轻碰了一下），人就活了。

整条片子的情绪怎么走，见 [[emotion-arc]]。

## 每一拍怎么写
- **一个情绪 + 一个看得见的动作**：「她愣住，眼睛盯着门口，喉结动了一下。」不要列肌肉清单（「眉头内侧上抬，嘴角下压 2 毫米」），模型会做成抽搐。
- **顺序和延迟**：眼睛先动，头慢一点跟上，嘴再晚半拍，最后是呼吸。把停顿写出来：「停半拍」「保持约半秒」。
- **动机**：给动作一个原因，「像是听到有人叫她」「好像想起了一句话」，眼神才有方向。
- **完整的反应链**：刺激 → 停顿 → 不由自主的反应 → 有意的反应 → 余下的情绪。例：手机震了（刺激），她停住（停顿），呼吸一紧（不由自主），把手机扣过去（有意），手还压在上面（余下）。
- **克制**：真实的情绪是收着的。「眼泪在眼眶里打转，没有流下来」「笑意只出现一瞬」「只发生一次，幅度很小」。直接写「泪流满面」「放声大笑」，容易演过头。

## 可用的小动作
| 部位 | 动作 |
|---|---|
| 眼睛 | 视线落到右下方，慢眨一次，看向画外又收回来，眼眶一红 |
| 嘴 | 抿一下嘴唇，嘴角若有若无地提一下，张口又没说出来 |
| 呼吸 | 吸一口气停住，长出一口气，肩膀随呼吸起伏 |
| 手 | 手指停在杯沿，攥紧袖口，拇指摩挲手机边 |
| 头和身体 | 轻轻歪头，下巴微抬，往后靠到椅背上 |

## 例子（10 秒，中近景，固定机位）
「深夜出租车后座，27 岁女生靠着车窗，窗外的路灯一下一下扫过她的脸。
0~3 秒：她看着窗外，眼神放空，呼吸很慢。
3~5 秒：腿上的手机震了一下，屏幕的光照亮她的下巴；她的视线先落下去，头慢半拍跟着低下。
5~8 秒：她看着屏幕，停半拍，嘴角轻轻提了一下又压回去，拇指停在屏幕边上。
8~10 秒：她把手机扣在腿上，重新看向窗外，眼眶有点红，眼泪没有流下来，保持不动。
声音：车里的底噪，转向灯的滴答声，无音乐，无台词。」

## 有首帧时
脸以首帧为准，提示词里只写动作，不写长相（见 [[starting-frame-first]]）。转头幅度要小，只往首帧里已经露出的那一侧转，最后回到原来的角度。

## 常见错误
- 只写情绪形容词：「她很悲伤」「表情复杂」。
- 节拍太密，每秒一个变化，像在做表情包。
- 情绪在第一秒就到顶，后面没有可以变化的余地。

## 在开拍里
- 写在 `ai_video` 的 `prompt` 里，`duration` 给 8~10 秒，留出表演的时间；镜头固定或极慢推近（见 [[motion-description]]）。
- 有台词的表演见 [[dialogue-and-lipsync]]；剪辑里怎么用反应镜头见 [[reaction-shots]]；用动作代替形容词的道理见 [[show-dont-tell]]。

<!-- en -->
You can't film an emotion; you can film **the eyes, the mouth, the breath and the hands**, and when and in what order they move. A performance prompt reads like a blocking sheet for an actor: one beat every 2–3 seconds, one main change per beat, the biggest change near the end.

## The arc
- One clip carries one small emotional change: starting state → trigger → biggest change → landing.
- 4–5 beats in 10 s, 2 in 5 s (see [[timeline-prompting]]).
- Put the biggest change in the last one or two beats, but leave about a second of afterglow: the expression holds, the breathing slows.
- Add one small incident (a strand of hair blown across the face, a cup knocked lightly) and the person comes alive.

For the emotional line of a whole video, see [[emotion-arc]].

## Writing a beat
- **One feeling plus one visible action**: "she freezes, eyes on the doorway, her throat moves once." Don't list muscles ("inner brows raise, mouth corners drop 2 mm"); the model turns that into twitching.
- **Order and delay**: the eyes move first, the head follows a little later, the mouth half a beat after that, the breath last. Write the pauses: "half a beat", "holds for about half a second".
- **Motive**: give each move a reason, "as if someone called her name", "as if a line came back to her", so the eyes have somewhere to go.
- **The full reaction chain**: stimulus → pause → involuntary response → chosen response → what remains. E.g. the phone buzzes (stimulus), she stops (pause), her breath catches (involuntary), she turns the phone face-down (chosen), her hand stays pressed on it (what remains).
- **Restraint**: real emotion is held back. "Tears well up but don't fall", "the smile lasts only a moment", "happens once, very small". "Tears streaming down" or "bursts out laughing" tends to overact.

## Small actions to draw on
| Part | Actions |
|---|---|
| Eyes | gaze drops to lower right, one slow blink, glances off-frame and back, eyes redden |
| Mouth | presses the lips together, a barely-there lift at one corner, opens to speak and doesn't |
| Breath | inhales and holds, a long exhale, shoulders rising with the breath |
| Hands | fingers stop on the rim of the cup, grip the cuff, thumb rubs the phone's edge |
| Head and body | a slight head tilt, chin lifts a little, leans back into the seat |

## Example (10 s, medium close-up, locked-off)
"The back seat of a taxi late at night. A 27-year-old woman leans against the window; streetlights sweep across her face one after another.
0–3 s: she looks out of the window, eyes unfocused, breathing slowly.
3–5 s: the phone in her lap buzzes and its glow lights her chin; her eyes drop first, her head follows half a beat later.
5–8 s: she looks at the screen, pauses half a beat, the corner of her mouth lifts and settles back, her thumb stops at the screen's edge.
8–10 s: she turns the phone face-down on her lap and looks out of the window again, eyes a little red, the tears not falling, and holds still.
Sound: car interior rumble, the tick of the indicator, no music, no dialogue."

## With a starting frame
The face comes from the frame, so the prompt describes only actions, not looks (see [[starting-frame-first]]). Keep head turns small, only towards the side the frame already shows, and return to the starting angle.

## Common mistakes
- Only emotion adjectives: "she is sad", "a complicated expression".
- Beats too dense, a change every second, like a reaction GIF.
- The emotion peaks in the first second, leaving nothing to change.

## In 开拍
- Write it in the `prompt` of `ai_video` with a `duration` of 8–10 s so the performance has room; keep the camera locked or a very slow push-in (see [[motion-description]]).
- Performances with spoken lines: [[dialogue-and-lipsync]]; using reaction shots in the cut: [[reaction-shots]]; why actions beat adjectives: [[show-dont-tell]].
