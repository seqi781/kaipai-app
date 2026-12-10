---
id: loop-endings
title: 循环结尾
title_en: Loop endings
topic: edit
tags: [循环, 完播率, 结尾]
sources: [AgriciDaniel/claude-youtube, Jakeschincariol/youtube-agent-skill, vyralcontent/content-skills, kurbaitaev/ghost-editor]
---
循环结尾：让结尾无缝接回开头，自动重播时观众察觉不到哪里是头、哪里是尾，不知不觉又看了一遍。短视频平台会把重看计入观看时长和完播，权重不低（2026 年的情况）。

## 什么时候用
- 20 秒以内、很可能被重播的短视频。
- 解压、ASMR、视觉把戏、一个梗的短片、音乐卡点、产品循环展示。
- 不太适合：长教程；有明确结局的故事（但最后一句仍然可以呼应开头）。

## 四种循环
| 类型 | 做法 | 例子 |
|---|---|---|
| 画面循环 | 最后一帧接回第一帧 | 结尾门关上 → 开头门打开 |
| 话语循环 | 最后一句接到第一句上 | 结尾「所以我每次出门前都会做一件事：」→ 开头「检查这三样东西。」 |
| 动作循环 | 动作首尾相接 | 转一整圈回到原位 |
| 声音循环 | 接缝处音乐、环境声连着 | 同一个节拍延续，接缝听不出来 |

## 怎么做
1. **在写脚本时就设计好**：最后一句让第一句接得上，最后一个镜头和第一个镜头构图对得上（见 [[open-loops]]）。
2. **结尾不放片尾卡、不渐黑、不放「关注我」**：接缝必须是硬切回开头。要行动号召，就放在片中的文字或文案里（见 [[call-to-action]]、[[end-cards]]）。
3. **对得上**：同样的构图、主体在同样的位置、运动方向一致、光线一样；跨过接缝还在动的画面，比静止的画面更容易接。
4. **声音**：结尾的声音要能流进开头。不要让音乐淡出；结尾落在一个拍子上，开头接着下一拍；环境声保持一致。
5. **话语循环**：最后一句断在半句，开头那句在语法上把它补完。
6. **别留黑尾巴**：结尾哪怕一帧黑场，循环时都会闪一下；宁可停在最后一帧。

## 例子：画面循环
开头：空桌面，一只手把杯子推进画面。结尾：手把杯子拿出画面，最后一帧又是空桌面，和第一帧完全一样。

## 常见错误
- 习惯性地给结尾加渐黑或者片尾 Logo。
- 配乐在结尾淡出，接回开头时音乐突然满音量。
- 第一帧和最后一帧光线、位置差很多，接缝一眼看出来。

## 在开拍里
- 最后一段的 `trans` 用 `"cut"`；`"fade"`、`"black"`、`"white"` 都会让画面和声音在结尾淡掉。
- `music` 结尾 1.5 秒一定淡出、开头 0.15 秒淡入，会破坏声音的循环。要无缝，就别用 `music`，把歌放进 `sounds`：`{"src": "media/song.mp3", "in": 歌里的起点, "start": 0}`，`dur` 不写就放到片尾；它头尾只淡 0.05 秒。片长定在一个小节结束的地方，循环时节拍就接上了。这样配乐不会自动闪避人声，有口播时把它的 `volume` 手动调低（见 [[music-structure-editing]]）。
- 画面首尾对上：`ai_video` 只能定开始帧，所以先生成结尾的镜头，取它的最后一帧（`ffmpeg -sseof -0.1 -i media/end.mp4 -frames:v 1 -update 1 media/end-last.jpg`），再拿它当开头镜头的开始帧（`images` 第一张）生成开头。开头从结尾停下的地方开始，正好接上。
- 素材不够长时，开拍停在最后一帧，不会补黑。
- 为什么循环能提高完播，见 [[retention-curve]]；解压类内容的做法见 [[satisfying-asmr]]。

<!-- en -->
A loop ending flows seamlessly back into the opening, so when the video replays automatically, viewers can't tell where it ends and begins and watch it again without noticing. Platforms count rewatches toward watch time and completion, and weigh them noticeably (as of 2026).

## When to use it
- Shorts under about 20 seconds that are likely to replay.
- Satisfying/ASMR clips, visual tricks, one-joke clips, music edits, product loops.
- Less suited to long tutorials or stories with a clear ending (though the last line can still echo the first).

## Four kinds of loop
| Kind | How | Example |
|---|---|---|
| Picture loop | The last frame leads back into the first | The door closes at the end → it opens at the start |
| Line loop | The last line runs into the first | End: "So before I leave the house I always do one thing:" → start: "check these three things." |
| Action loop | The action's end meets its start | A full spin back to the starting position |
| Sound loop | Music and ambience continue across the seam | The beat carries on and the seam can't be heard |

## How
1. **Design it in the script**: the last line must lead into the first, and the last shot must match the first shot's composition (see [[open-loops]]).
2. **No end card, no fade to black, no "follow me" at the end**: the seam must be a hard cut back to the opening. If you need a call to action, put it in on-screen text mid-video or in the caption (see [[call-to-action]], [[end-cards]]).
3. **Match**: same framing, subject in the same place, same direction of motion, same light; motion that continues across the seam joins more easily than stillness.
4. **Sound**: the ending's sound must flow into the opening's. Don't fade the music; end on a beat so the opening carries on with the next one; keep the ambience consistent.
5. **Line loops**: break the last sentence off halfway so the opening sentence completes it grammatically.
6. **No black tail**: even one black frame at the end flashes on every loop; hold the last frame instead.

## Example: a picture loop
Opening: an empty table, a hand pushes a cup into frame. Ending: the hand takes the cup out of frame, and the last frame is the empty table again, identical to the first.

## Common mistakes
- Adding a fade to black or an end logo out of habit.
- Music fading out at the end, then slamming back in at full level on the replay.
- First and last frames with different light or positions, so the seam is obvious.

## In 开拍
- Give the last segment `trans: "cut"`; `"fade"`, `"black"` and `"white"` all fade picture and sound at the end.
- `music` always fades out over the last 1.5 s and fades in over the first 0.15 s, which breaks a sound loop. For a seamless loop don't use `music`; put the song in `sounds` instead: `{"src": "media/song.mp3", "in": where in the song to start, "start": 0}`, leaving out `dur` so it runs to the end of the video, with only 0.05 s fades. Make the video end on a bar line and the beat carries across the loop. The song then won't duck under speech automatically, so lower its `volume` by hand under a voice-over (see [[music-structure-editing]]).
- Matching the frames: `ai_video` can only set a starting frame, so generate the closing shot first, take its last frame (`ffmpeg -sseof -0.1 -i media/end.mp4 -frames:v 1 -update 1 media/end-last.jpg`), and generate the opening shot from it (first in `images`). The opening then starts exactly where the ending stops.
- If a source runs short, 开拍 holds its last frame rather than adding black.
- Why loops help completion: [[retention-curve]]; satisfying content in [[satisfying-asmr]].
