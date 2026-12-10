---
id: cut-to-the-beat
title: 卡点剪辑
title_en: Cutting to the beat
topic: edit
tags: [卡点, 音乐, 节拍]
sources: [chanlyccc/VibeFilming, guigulaoshi/music-video-director-skill, wuwangzhang1216/DirectorSKILL]
---
卡点：把剪点和画面里的动作放在音乐的节拍上，让画面和声音合成一件事。卡得好，观众会跟着点头；卡得机械，一会儿就腻。

## 什么时候用
- 蒙太奇、旅行、穿搭、产品展示、照片配乐、音乐视频、预告片。
- 不用：口播下面不要按节拍剪，话有自己的节奏，剪在句子上（见 [[jump-cut]]）。

## 几个单位
- **拍**：数「1、2、3、4」的一下；**小节**：4/4 拍里 4 拍；**乐句**：通常 4 或 8 小节，音乐在这里换段。
- **强拍**：每小节第 1 拍，最重；第 2、4 拍常是军鼓，干脆；还有重音、鼓点和 drop（音乐突然炸开的地方）。
- 拍长 = 60 ÷ BPM 秒，小节 = 240 ÷ BPM 秒（对照表见 [[beats-and-bpm]]）。

## 怎么做
1. **按段落定剪的密度**：平缓段每小节一刀，铺垫段每 2 拍一刀，高潮每拍一刀；半拍只用在 4~8 刀的「快闪」里。不是每拍都要切，连着每拍切超过 8 刀就成了节拍器。
2. **大的变化放在强拍上**；最大的（换段、揭晓）放在乐句第一拍或 drop 上。
3. **动作也卡点**：落地、关门、甩头、扔东西落在拍上，比只把剪点卡在拍上好看得多。
4. **提前 1~2 帧**：画面变化被看到要慢一点，剪点比鼓点早 0.03~0.07 秒，看起来刚好。
5. **偶尔不卡**：连续卡拍之后，放一刀在反拍上，或者空几拍不切，制造意外。
6. **按绝对时间算，不要累加**：每个剪点算 Tₙ = n × 拍长 × 每刀拍数，换成帧（× 30 取整），用相邻两个剪点的帧差当这一段的时长。把四舍五入过的时长一段段加起来，误差会越积越大。

## 例子：128 BPM，每小节一刀（1 小节 = 1.875 秒）
| 段 | 开始（秒） | 开始帧 | dur |
|---|---|---|---|
| 1 | 0 | 0 | 1.87 |
| 2 | 1.867 | 56 | 1.87 |
| 3 | 3.733 | 112 | 1.90 |
| 4 | 5.633 | 169 | 1.87 |
| 5 | 7.500 | 225 | 1.87 |
| 6 | 9.367 | 281 | 1.90 |
| 7 | 11.267 | 338 | 1.87 |
| 8 | 13.133 | 394 | 1.87 |

8 段正好 15.000 秒（450 帧）。如果每段都写 1.88，按帧是 56 帧 = 1.867 秒，8 小节后慢 2 帧，32 小节后慢 8 帧，越往后越不卡。

## 常见错误
- 从头到尾每拍都切。
- 只卡了剪点，画面里的动作和节拍对着干。
- 歌的第一个强拍没对准成片 0 秒，整条都差半拍。
- 结尾停在乐句中间，被配乐的淡出硬生生收掉。

## 在开拍里
1. 拿到 BPM 和歌里第一个强拍的位置 D（秒）：用 `viral_beats` 测（爆款拆解插件），它直接列出每一拍和每小节第一拍的时间；没装这个插件时，曲库页面常写 BPM，没写就用 Bash 测（方法见 [[beats-and-bpm]]）。
2. `music.start` = D − 0.05：这个强拍落在成片 0.05 秒处，后面所有剪点都比鼓点早约 1.5 帧。
3. 按上面的方法算每段 `dur`；照片配乐可以轮流用不同的 `move`。
4. `keep_audio` 设 0~0.2，别让片段原声抢节奏。
5. 配乐开头淡入 0.15 秒，最后 1.5 秒自动淡出：片长定在某个乐句结束后约 1~1.5 秒，让淡出落在尾音上（见 [[music-structure-editing]]）。
6. 开拍自带的玩法「照片配乐成片」就是这个思路；成段的做法见 [[montage]]。

<!-- en -->
Cutting to the beat means placing cuts, and the actions inside the shots, on the music's beats so picture and sound become one thing. Done well, viewers nod along; done mechanically, it gets tiresome within seconds.

## When to use it
- Montages, travel, outfits, product showcases, photo slideshows, music videos, trailers.
- Not under a talking head: speech has its own rhythm, so cut on sentences there (see [[jump-cut]]).

## The units
- **Beat**: one count of "1, 2, 3, 4"; **bar**: 4 beats in 4/4 time; **phrase**: usually 4 or 8 bars, where the music moves to a new section.
- **Downbeat**: beat 1 of each bar, the heaviest; beats 2 and 4 often carry the snare and feel snappy; then there are accents, hits and the drop (where the music bursts open).
- Beat length = 60 ÷ BPM seconds, bar = 240 ÷ BPM seconds (table in [[beats-and-bpm]]).

## How
1. **Set the cutting density per section**: one cut per bar in calm sections, every 2 beats in a build, every beat at the peak; half-beats only in a flurry of 4–8 cuts. Not every beat needs a cut; more than 8 cuts in a row on every beat turns into a metronome.
2. **Put big changes on downbeats**, and the biggest (a new section, a reveal) on the first beat of a phrase or the drop.
3. **Put actions on the beat too**: a landing, a door slam, a head turn, a throw on the beat looks far better than cuts on the beat alone.
4. **Cut 1–2 frames early**: a picture change is perceived slightly late, so cutting 0.03–0.07 s before the hit looks exactly on time.
5. **Break the pattern now and then**: after a run on the beat, put one cut on an off-beat, or let a few beats pass uncut.
6. **Work from absolute times, never by adding up**: compute each cut as Tₙ = n × beat length × beats per cut, turn it into frames (× 30, rounded), and use the frame difference between neighbouring cuts as each segment's length. Adding up rounded lengths lets the error grow.

## Example: 128 BPM, one cut per bar (bar = 1.875 s)
| Segment | Starts (s) | Start frame | dur |
|---|---|---|---|
| 1 | 0 | 0 | 1.87 |
| 2 | 1.867 | 56 | 1.87 |
| 3 | 3.733 | 112 | 1.90 |
| 4 | 5.633 | 169 | 1.87 |
| 5 | 7.500 | 225 | 1.87 |
| 6 | 9.367 | 281 | 1.90 |
| 7 | 11.267 | 338 | 1.87 |
| 8 | 13.133 | 394 | 1.87 |

Eight segments, exactly 15.000 s (450 frames). Writing 1.88 for every segment gives 56 frames = 1.867 s each, so the cuts fall 2 frames behind after 8 bars and 8 frames behind after 32.

## Common mistakes
- Cutting on every beat from start to finish.
- Cuts on the beat while the action inside the shots fights it.
- The song's first downbeat not lined up with 0 s of the video, so everything is half a beat off.
- Ending mid-phrase, chopped off by the music's fade-out.

## In 开拍
1. Get the BPM and the time D (in seconds) of the song's first downbeat you want: measure it with `viral_beats` (the viral breakdown plugin), which lists every beat and every bar start; without that plugin, music library pages often list the BPM, and if not, measure it with Bash (method in [[beats-and-bpm]]).
2. Set `music.start` = D − 0.05: that downbeat lands at 0.05 s in the video, and every cut computed from 0 falls about 1.5 frames ahead of the beat.
3. Compute each segment's `dur` as above; for photo slideshows vary `move` from photo to photo.
4. Set `keep_audio` to 0–0.2 so the clips' own sound doesn't fight the rhythm.
5. The music fades in over 0.15 s and fades out over the last 1.5 s automatically: end the video about 1–1.5 s after a phrase ends, so the fade lands on the decay (see [[music-structure-editing]]).
6. 开拍's built-in idea "Photos to music" works this way; whole sequences in [[montage]].
