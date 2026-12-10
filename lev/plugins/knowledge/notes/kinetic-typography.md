---
id: kinetic-typography
title: 动态文字
title_en: Kinetic typography
topic: text
tags: [动态文字, 动效, 节奏]
sources: [bangtutorial/bang-motion, OpenMontageInc/OpenMontage, Vincentwei1021/video-shotcraft, DanteAlighieri13210914/pv-tool, nexu-io/openmotion]
---
动态文字是跟着声音或音乐动起来的字：一个词一个词砸进来、逐字升起、从遮罩后面滑出、打字机、踩着鼓点跳。字本身变成了画面。用对了，一句话会被记住；用滥了，像廉价模板。

## 什么时候用
- 适合：不露脸的视频、金句、歌词视频、开场和片头、讲解里的关键词、全片最重要的那一句。
- 不适合：口播从头到尾都在跳字（和人脸抢注意力）；长句子；信息很密、观众需要静下来读的段落。

## 常见的几种
| 做法 | 效果 | 适合 |
|---|---|---|
| 砸入、弹出 | 每个词在重音上放大落下 | 有冲击力的短句 |
| 卡拉 OK 填色 | 整句在，说到哪亮到哪 | 口播、歌词 |
| 逐字错开 | 字一个接一个升起 | 标题、片头 |
| 遮罩揭开 | 字从一条线后面滑出来 | 干净、高级的调子 |
| 打字机 | 字一个个出现 | 讲解、悬疑 |
| 节拍脉冲 | 字重或大小跟着鼓点跳 | 音乐段落，一条片子最多一段 |
| 散开、故障 | 字拆开、错位、闪 | 科技、潮流，少用 |

## 规矩（经验值）
- **跟着声音走**：词落在它的重音上，词和词之间留 4~10 帧的气口；时间要从转写里来，不要估。
- **进快出更快**：进场约 0.75~0.8 秒，用强烈的缓出（开头快、结尾慢慢停稳）；出场约 0.4 秒，用缓入；逐字错开每个字差约 0.02 秒。不要匀速动画（见 [[easing]]）。
- **动完要停够**：进场结束后，再按阅读速度停留（见 [[text-timing-readability]]）。
- **一种强调形状**：底色胶囊、下划线、马克笔、方框、变色、删除线，全片只挑一种。全大写加最粗字重只给一个强调时刻。
- **相邻两个画面换一换**：字号、方向、位置要有变化，不然像同一个模板在循环；字体家族保持不变。
- **字靠近它说的东西**：讲「这个按钮」，字就放在按钮旁边。
- **背景要暗**：白字底下的背景亮度不超过约 25%；每个标题都加发光，会显得廉价。

## 例子：一句 6 秒的金句
| 秒 | 字 | 动作 |
|---|---|---|
| 0.0 | 「我不是」 | 弹出，中等大小 |
| 0.6 | 「来参加比赛的」 | 从左滑入，接在后面 |
| 1.6 | （停顿） | 字全部收走，留 0.4 秒空画面 |
| 2.0 | 「我是来」 | 小字出现在中间偏上 |
| 2.6 | 「赢的」 | 很大，变成强调色，砸进画面中央，停到 6 秒 |

## 常见错误
- 所有东西一直在动，没有一处是静的。
- 字和声音对不上，早半拍或晚半拍。
- 严肃话题配弹跳的动画。
- 发光、抖动、故障效果全堆在一条片子里。
- 字闪得太快读不完，或者让一整段话飞来飞去。

## 在开拍里
- 最省事：字幕用 `caption_style: "karaoke"` 或 `"typewriter"`，配 `caption_size: "xl"`、`caption_pos: "middle"`，就是一屏几个大字、跟着说话走的效果（见 [[word-by-word-captions]]）。
- Remotion 模板：`title`（字一个个升起，强调线画出来，标题约 12 个汉字以内）、`tech-title`、`text-3d`（3D 立体字，`motion` 可选 `rise`、`fly`、`swing`、`spin`）、`key-points`（要点一条条出来）、`chapter-card`。可以做成整屏的片段，也可以做成透明的叠加层；先用 `remotion_still` 看关键的一帧。
- 要和旁白逐词对齐的定制动画，写一个自定义 Remotion 组件，用 `transcribe` 给出的时间点（见 [[remotion-basics]]），满意后用 `remotion_template_save` 存下来。逐字错开的节奏见 [[staggered-choreography]]，配上音效见 [[sound-for-motion]]，字体见 [[fonts-for-video]]。

<!-- en -->
Kinetic typography is text that moves with the voice or the music: words slamming in, letters rising one by one, sliding out from behind a mask, typing on, pulsing on the beat. The words become the picture. Used well, a line gets remembered; overused, it looks like a cheap template.

## When to use it
- For faceless videos, quotes, lyric videos, openers and title sequences, key terms in explainers, the single most important line of a video.
- Not for text bouncing over a talking head from start to finish (it competes with the face), long sentences, or dense passages that viewers need to read calmly.

## The usual styles
| Style | Effect | Good for |
|---|---|---|
| Slam or pop | Each word scales down into place on its stress | Short punchy lines |
| Karaoke fill | The whole line is there and lights up as it's spoken | Talking heads, lyrics |
| Letter stagger | Letters rise one after another | Titles, openers |
| Mask reveal | Text slides out from behind a line | Clean, premium tone |
| Typewriter | Letters or words appear one by one | Explainers, suspense |
| Beat pulse | Weight or size jumps with the drums | Music sections, one per video at most |
| Scatter, glitch | Text breaks apart, offsets, flickers | Tech and street styles, sparingly |

## Rules of thumb
- **Follow the voice**: a word lands on its stressed syllable, with 4–10 frames of breathing room between words; take the timing from a transcription, don't guess.
- **In fast, out faster**: entrances of about 0.75–0.8 s with a strong ease-out (quick start, gentle settle); exits of about 0.4 s with an ease-in; letter staggers about 0.02 s apart. Never linear motion ([[easing]]).
- **Hold after moving**: once the entrance ends, hold for the reading time ([[text-timing-readability]]).
- **One emphasis shape**: a pill, an underline, a marker stroke, a box, a colour change or a strike-through; pick one for the whole video. Save ALL CAPS in the heaviest weight for a single emphasis moment.
- **Vary neighbouring scenes**: change size, direction and position between consecutive scenes so it doesn't read as one template on repeat; keep the type family the same.
- **Put words near what they mean**: talking about "this button", place the text next to the button.
- **Keep the background dark**: under white text, background brightness should stay below about 25%; glow on every title looks cheap.

## Example: a 6-second quote
| Seconds | Text | Motion |
|---|---|---|
| 0.0 | "I'm not here" | Pops in, medium size |
| 0.6 | "to compete" | Slides in from the left, following on |
| 1.6 | (pause) | Everything clears; 0.4 s of empty frame |
| 2.0 | "I'm here to" | Small, just above centre |
| 2.6 | "WIN" | Huge, in the accent colour, slammed into the centre, held to 6 s |

## Common mistakes
- Everything moving all the time, with no still moment anywhere.
- Text out of sync with the voice, half a beat early or late.
- Bouncy animation on a serious subject.
- Glow, shake and glitch all piled into one video.
- Text flashing too fast to read, or a whole paragraph flying around.

## In 开拍
- The easiest route: captions with `caption_style: "karaoke"` or `"typewriter"` plus `caption_size: "xl"` and `caption_pos: "middle"` give a few big words per screen that follow the speech ([[word-by-word-captions]]).
- Remotion templates: `title` (letters rise one by one and an accent line draws in; keep the title short), `tech-title`, `text-3d` (3D lettering; `motion` can be `rise`, `fly`, `swing` or `spin`), `key-points` (points appear one after another), `chapter-card`. Use them as full-frame segments or as transparent overlays, and check the key frame with `remotion_still` first.
- For custom animation locked word by word to the voice-over, write a custom Remotion component driven by the timings from `transcribe` ([[remotion-basics]]) and save it with `remotion_template_save` once it works. Stagger rhythm: [[staggered-choreography]]; adding sound to motion: [[sound-for-motion]]; fonts: [[fonts-for-video]].
