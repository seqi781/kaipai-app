---
id: music-structure-editing
title: 按音乐结构剪
title_en: Editing to song structure
topic: sound
tags: [音乐结构, 配乐, 卡点]
sources: [guigulaoshi/music-video-director-skill, chanlyccc/VibeFilming]
---
一首歌由几段能量不同的部分组成：前奏、主歌、导歌、副歌、drop、桥段、尾奏。短视频通常只用其中 15~60 秒。要挑出能量起伏和片子对得上的那一截，并且让音乐在音乐的边界上开始和结束。

## 歌的结构
- 流行歌：前奏（4~8 小节）→ 主歌（8~16）→ 导歌（4~8）→ 副歌（8~16）→ 主歌 → 副歌 → 桥段（约 8）→ 副歌 → 尾奏。
- 电子乐：前奏 → 铺垫（build，越来越紧）→ drop（炸开）→ 回落 → 第二次铺垫和 drop。
- 段落一般每 8 或 16 小节换一次。120 BPM 时 8 小节 = 16 秒（换算见 [[beats-and-bpm]]）。

## 怎么做
1. **先画歌的地图**：记下每段开始的秒数，特别是副歌或 drop。可以看每秒的音量（段落一换，音量常常跳一下），再对到 8 小节的网格上。
2. **挑一截**：15~30 秒的片子，常用「铺垫的最后 4~8 小节 + 副歌（或 drop）」，让 drop 正好落在片子的揭晓或高潮上。倒着算：`music.start` = drop 在歌里的时间 − 揭晓在片子里的时间。
3. **剪音乐只剪在小节线上**，最好是乐句开头；在乐句中间剪，耳朵马上听出来。两段拼接时，剪在两边都是强拍的地方，鼓的重音会盖住接缝；也可以在强拍上交叉 0.1~0.5 秒。
4. **缩短一首歌**：从中间整段删掉 8 小节的倍数，保留前奏和尾奏的样子。
5. **结尾落在乐句的结束**：最好是最后一记重音或一个长音，让尾音响 0.5~2 秒；歌在那里没结束，就用 1~3 秒淡出盖住一个乐句的最后一小节。除非故意（喜剧、突然停），不要在乐句中间硬断。
6. **片子的段落对上歌的段落**：前奏对钩子和交代，主歌对信息，副歌、drop 对回报和蒙太奇的高潮。镜头长度也跟着变：音乐视频里前奏、尾奏一个镜头 5~10 秒，主歌 3~6 秒，导歌 2~3 秒，副歌 1.5~2.5 秒（经验值，短视频整体再快一些，见 [[music-video]]）。
7. **有旁白就用没人唱的段落**，或者用纯音乐版本。

## 例子
120 BPM 的歌，drop 在歌的 48.0 秒（正好是小节线）。片子 20 秒，揭晓在 12.0 秒。
- `music.start` = 48.0 − 12.0 = 36.0：片子 0~12 秒是 drop 前 6 小节的铺垫，12 秒 drop 和揭晓同时到。
- 片子结束在 20.0 秒，对应歌的 56.0 秒，正好是 drop 后第 4 小节结束；最后 1.5 秒的自动淡出盖在第 4 小节上。

## 常见错误
- 从歌的 0 秒开始放，前奏还没走完片子就结束了。
- drop 和画面的高潮错开几秒。
- 歌在乐句中间被截断，或者被片尾的淡出吞掉最后一个音。
- 拼接两段时剪在弱拍上，节奏「瘸」了一下。

## 在开拍里
- `music.start` 是成片 0 秒对应歌里的秒数，按上面的倒推算。
- `music` 结尾 1.5 秒自动淡出、开头 0.15 秒淡入：片长定在最后一个强拍之后约 1~1.5 秒，让淡出盖住尾音。歌比片子短会从头循环，要么换更长的歌，要么用下面的拼接。
- **拼接或跳过一段**（比如跳过第二段主歌）：不用 `music`，把歌放成两条 `sounds`：`{"src": "media/song.mp3", "in": 8.0, "start": 0, "dur": 16.0}`、`{"src": "media/song.mp3", "in": 56.0, "start": 16.0}`，两个 `in` 都在强拍上；接缝处各有 0.05 秒的淡入淡出。放在 `sounds` 里的歌不会自动闪避，有旁白时把 `volume` 手动调低。
- 看每秒音量找段落，用 Bash：`ffmpeg -i media/song.mp3 -af "aresample=48000,asetnsamples=n=48000:p=0,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=/tmp/sec.txt" -f null -`，再 `grep -o "RMS_level=.*" /tmp/sec.txt | cat -n`：第 n 行是第 n−1 秒的音量（dB），突然变大的地方多半是副歌或 drop。
- 剪点怎么卡在拍上见 [[cut-to-the-beat]]；预告片怎么跟着音乐起伏见 [[trailer]]。

<!-- en -->
A song is made of sections with different energy: intro, verse, pre-chorus, chorus, drop, bridge, outro. A short usually uses 15–60 seconds of it. Choose the slice whose energy curve matches the video, and make the music start and end on musical boundaries.

## Song structure
- Pop: intro (4–8 bars) → verse (8–16) → pre-chorus (4–8) → chorus (8–16) → verse → chorus → bridge (about 8) → chorus → outro.
- Electronic: intro → build (tension rising) → drop (the release) → breakdown → a second build and drop.
- Sections usually change every 8 or 16 bars. At 120 BPM, 8 bars = 16 seconds (conversions in [[beats-and-bpm]]).

## How
1. **Map the song first**: note the start time of each section in seconds, especially the chorus or drop. The loudness per second helps (it often jumps at a new section); then snap to the 8-bar grid.
2. **Choose the slice**: for a 15–30 s video, "the last 4–8 bars of the build + the chorus (or drop)" is common, with the drop landing exactly on the video's reveal or peak. Work backwards: `music.start` = the drop's time in the song − the reveal's time in the video.
3. **Edit music only on bar lines**, ideally at phrase starts; a cut mid-phrase is heard at once. When joining two parts, cut where both sides have a downbeat so the drum hit masks the join; or crossfade 0.1–0.5 s on the downbeat.
4. **Shortening a song**: remove whole blocks of 8 bars (or multiples) from the middle, keeping the character of the intro and outro.
5. **End at the end of a phrase**: ideally on a final hit or a sustained note, letting the tail ring for 0.5–2 s; if the song doesn't end there, fade over 1–3 s across the last bar of a phrase. Don't chop it off mid-phrase unless on purpose (comedy, a sudden stop).
6. **Match the video's sections to the song's**: intro for the hook and setup, verses for information, chorus or drop for the payoff and the montage peak. Shot lengths follow: in music videos about 5–10 s per shot in intros and outros, 3–6 s in verses, 2–3 s in pre-choruses, 1.5–2.5 s in choruses (rules of thumb; shorts run faster overall, see [[music-video]]).
7. **Under narration, use sections without vocals**, or an instrumental version.

## Example
A 120 BPM song with the drop at 48.0 s (on a bar line). The video is 20 s long with the reveal at 12.0 s.
- `music.start` = 48.0 − 12.0 = 36.0: 0–12 s of the video are the 6 bars of build before the drop, and at 12 s the drop and the reveal arrive together.
- The video ends at 20.0 s, which is 56.0 s in the song, exactly the end of the 4th bar after the drop; the automatic 1.5 s fade-out covers that 4th bar.

## Common mistakes
- Starting the song from 0 s, so the video ends before the intro is over.
- The drop landing seconds away from the visual peak.
- The song cut off mid-phrase, or its last note swallowed by the closing fade.
- Joining two parts on a weak beat, so the rhythm limps.

## In 开拍
- `music.start` is the time in the song that plays at 0 s of the video; work it out backwards as above.
- `music` fades out over its last 1.5 s and in over its first 0.15 s: end the video about 1–1.5 s after the last downbeat so the fade covers the tail. A song shorter than the video loops from its start, so either pick a longer song or join parts as below.
- **Joining or skipping a part** (skipping the second verse, say): don't use `music`; place the song as two `sounds` entries, `{"src": "media/song.mp3", "in": 8.0, "start": 0, "dur": 16.0}` and `{"src": "media/song.mp3", "in": 56.0, "start": 16.0}`, with both `in` values on downbeats; each side of the join has a 0.05 s fade. A song in `sounds` doesn't duck automatically, so lower its `volume` by hand under narration.
- To find sections from the loudness per second, use Bash: `ffmpeg -i media/song.mp3 -af "aresample=48000,asetnsamples=n=48000:p=0,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=/tmp/sec.txt" -f null -`, then `grep -o "RMS_level=.*" /tmp/sec.txt | cat -n`: line n is second n−1's level in dB, and a sudden jump is usually the chorus or the drop.
- Putting cuts on the beat: [[cut-to-the-beat]]; trailers that ride the music's rises: [[trailer]].
