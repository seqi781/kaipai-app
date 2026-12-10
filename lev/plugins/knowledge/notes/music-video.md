---
id: music-video
title: MV
title_en: Music videos
topic: format
tags: [MV, 音乐, 卡点]
sources: [talsiach/take-one, wuwangzhang1216/DirectorSKILL, guigulaoshi/music-video-director-skill]
---
MV 是给一首歌配画面：歌是骨架，画面跟着歌的结构走。它有三种做法：**表演**（歌手唱）、**叙事**（讲一个故事）、**概念**（一个视觉想法贯穿全曲）。多数 MV 是表演加另一种交替。

## 先画歌曲地图
把歌拆成段落并记下时间：前奏、主歌、预副歌、副歌、桥段、尾奏。再给整首歌定一条情绪弧线：从哪里开始，在哪个副歌到顶，桥段怎么收。

| 段落 | 画面 | 平均镜头长度（经验值） |
|---|---|---|
| 主歌 | 亲密：近景、慢、少运动 | 2~4 秒 |
| 副歌 | 打开：大景别、更快、新画面 | 0.5~1.5 秒 |
| 桥段 | 剥离：最简单的画面，留白 | 4~8 秒 |

- 后面的副歌要**升级**：新的场景、新的元素，不要重复用第一遍副歌的镜头。
- 副歌换一套色调（更亮、更饱和，或者换主色），观众会感到「打开了」（见 [[color-palettes]]）。

## 剪在音乐上
- 切点落在拍子上：每拍秒数 = 60 ÷ BPM，120 BPM 一拍 0.5 秒、四拍一小节 2 秒（见 [[beats-and-bpm]]）。
- 不是每一拍都切：主歌按小节切，副歌可以按拍；运镜从重拍开始。
- 段落交界处（主歌进副歌）是最大的切点，画面要一起变（见 [[music-structure-editing]]）。

## 歌词和口型
- 副歌的金句可以大字动起来（见 [[kinetic-typography]]）；主歌用一行卡拉 OK 字幕，或者不放。同一句不要两种都上。
- 口型：大部分对上就行，不必每句都对；生成的唱歌正脸特写最容易穿帮，用侧面、背影、远景、剪影代替（见 [[dialogue-and-lipsync]]）。

## 交付
- 完整版（横版或竖版）+ 一条 15~30 秒的副歌版给短视频平台。
- 同一个素材不要用超过全片切点的四分之一左右，不然显得素材不够。

## 常见错误
- 画面和歌没关系，只是漂亮镜头的堆砌。
- 从头到尾一个能量，副歌没有打开。
- 第二遍副歌重复第一遍的画面。
- 口型越来越不同步。

## 在开拍里
- 歌放在 `music`：`volume` 1，不设 `duck`；片段自带的声音（生成的片段多半有）用 `keep_audio: 0` 关掉；`music.start` 是从歌的第几秒开始放，用来截一段副歌。
- 开拍不会自动找节拍：问用户 BPM，或者用 Bash 里的 ffmpeg 看音量起伏估出来；然后让每段 `dur` 是一拍或一小节的整数倍。
- 歌词字幕：`transcribe` 这首歌，用 `transcript_fix(script=歌词)` 对齐，再把句子写成 `captions` 列表（`start`、`end`、`text`），`caption_style: "karaoke"`。
- 表演部分用用户拍的素材；概念、叙事部分可以生成：首帧 `ai_image`，`ai_videos` 一批出，每条 2~5 秒，副歌的新画面单独一批。
- 15~30 秒的副歌版：在完整版上用 `cut_edit` 删掉其他段落、改 `music.start`，导出后用 `works_update` 的 `group` 标成「副歌版」。

<!-- en -->
A music video puts pictures to a song: the song is the skeleton and the pictures follow its structure. There are three approaches: **performance** (the artist sings), **narrative** (a story), **concept** (one visual idea through the whole song). Most music videos alternate performance with one of the other two.

## Map the song first
Break the song into sections with their times: intro, verse, pre-chorus, chorus, bridge, outro. Then give the whole song one emotional arc: where it starts, which chorus is the peak, how the bridge pulls back.

| Section | Picture | Average shot length (rule of thumb) |
|---|---|---|
| Verse | Intimate: close, slow, little movement | 2–4 s |
| Chorus | Open up: wider, faster, new images | 0.5–1.5 s |
| Bridge | Strip down: the simplest images, space | 4–8 s |

- Later choruses **escalate**: new places, new elements, never the first chorus's shots again.
- Change the palette at the chorus (brighter, more saturated, or a new main colour) so it feels like it opens up (see [[color-palettes]]).

## Cutting to the music
- Cuts land on beats: seconds per beat = 60 ÷ BPM; at 120 BPM a beat is 0.5 s and a four-beat bar 2 s (see [[beats-and-bpm]]).
- Don't cut on every beat: cut on bars in verses, on beats in choruses if you like; start camera moves on a downbeat.
- Section changes (verse into chorus) are the biggest cut points: everything changes there together (see [[music-structure-editing]]).

## Lyrics and lip sync
- The chorus's hook line can come in big and animated (see [[kinetic-typography]]); verses get a one-line karaoke strip or nothing. Never both for the same line.
- Lip sync: most lines in sync is enough; frontal close-ups of generated singing are the first to give themselves away, so use profiles, backs, wides and silhouettes instead (see [[dialogue-and-lipsync]]).

## Delivery
- The full video (horizontal or vertical) + a 15–30 s chorus cut for short-video platforms.
- No single source should supply more than about a quarter of the cuts, or it looks short of material.

## Common mistakes
- Pictures unrelated to the song, just pretty shots piled up.
- One energy level throughout; the chorus never opens up.
- The second chorus reusing the first one's shots.
- Lip sync drifting further and further off.

## In 开拍
- The song goes in `music`: `volume` 1, no `duck`; mute the clips' own sound (generated clips usually have some) with `keep_audio: 0`; `music.start` is the second of the song where playback begins, which is how you take just the chorus.
- 开拍 doesn't find beats by itself: ask the user for the BPM, or estimate it with ffmpeg in Bash from the loudness; then make each segment's `dur` a whole number of beats or bars.
- Lyric captions: `transcribe` the song, align it with `transcript_fix(script=<lyrics>)`, then write the lines as a `captions` list (`start`, `end`, `text`) with `caption_style: "karaoke"`.
- Performance from the user's footage; concept and narrative parts can be generated: starting frames with `ai_image`, a batch of `ai_videos` of 2–5 s each, the new chorus images in a batch of their own.
- The 15–30 s chorus cut: `cut_edit` the full version to delete the other sections and change `music.start`, export, and tag it with `works_update`'s `group` ("chorus cut").
