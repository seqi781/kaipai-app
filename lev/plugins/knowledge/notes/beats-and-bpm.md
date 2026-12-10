---
id: beats-and-bpm
title: 节拍与 BPM
title_en: Beats and BPM
topic: sound
tags: [节拍, BPM, 卡点]
sources: [wuwangzhang1216/DirectorSKILL, chanlyccc/VibeFilming, kajisho5/ffmpeg-skill]
---
BPM（每分钟拍数）是音乐的速度。知道它，就能算出一拍、一小节、一个乐句各有多长，这就是剪点和动作落点的网格。有了这些数，「卡点」就变成了算术。

## 公式
- 一拍 = 60 ÷ BPM 秒；一小节（4/4 拍）= 4 拍 = 240 ÷ BPM 秒；一个乐句通常 4 或 8 小节。
- 30 帧的成片里，一拍 = 1800 ÷ BPM 帧。

| BPM | 一拍（秒） | 一拍（帧，30 fps） | 1 小节 | 2 小节 | 4 小节 | 8 小节 |
|---|---|---|---|---|---|---|
| 60 | 1.000 | 30 | 4.00 | 8.00 | 16.00 | 32.00 |
| 70 | 0.857 | 25.7 | 3.43 | 6.86 | 13.71 | 27.43 |
| 80 | 0.750 | 22.5 | 3.00 | 6.00 | 12.00 | 24.00 |
| 90 | 0.667 | 20 | 2.67 | 5.33 | 10.67 | 21.33 |
| 100 | 0.600 | 18 | 2.40 | 4.80 | 9.60 | 19.20 |
| 110 | 0.545 | 16.4 | 2.18 | 4.36 | 8.73 | 17.45 |
| 120 | 0.500 | 15 | 2.00 | 4.00 | 8.00 | 16.00 |
| 128 | 0.469 | 14.1 | 1.88 | 3.75 | 7.50 | 15.00 |
| 140 | 0.429 | 12.9 | 1.71 | 3.43 | 6.86 | 13.71 |
| 160 | 0.375 | 11.3 | 1.50 | 3.00 | 6.00 | 12.00 |
| 174 | 0.345 | 10.3 | 1.38 | 2.76 | 5.52 | 11.03 |

60、90、120 这几个速度一拍是整数帧，最好算；128 BPM 一拍 14.06 帧，必须按绝对时间算剪点（见 [[cut-to-the-beat]]）。

## 各种片子用多快（经验值）
| 速度 | BPM | 适合 |
|---|---|---|
| 慢 | 60~80 | 情绪、回忆、氛围 |
| 中 | 90~110 | Vlog、生活、口播垫乐 |
| 快 | 110~130 | 产品、旅行、卡点 |
| 很快 | 130~175 | 运动、燃、预告片高潮 |

140~175 的歌也可以按一半的速度感受（70~87），每 2 拍或每小节切一刀，快歌也能托住慢镜头。按任务挑歌见 [[choosing-music]]，一段蒙太奇怎么排镜头见 [[montage]]。

## 剪在哪
- **小节线（每小节第 1 拍）**：最不显眼、最稳的剪点，换镜头放这里。
- **第 2、4 拍**：军鼓的位置，剪起来干脆、有劲。
- **乐句的开头**（每 4 或 8 小节）：放大的变化，换段落、揭晓。
- **不在拍上**：会显得剪错了，除非是故意的反拍。

## 测不准的情况
- 测出来的 BPM 可能是实际的一半或两倍（60 还是 120？）。跟着鼓数一下，或者按片子的感觉选。
- 现场演奏、摇摆节奏、有渐快渐慢的歌没有固定网格，只能按一个个鼓点（起音）剪。
- 没有鼓的氛围音乐、纯钢琴，节拍检测很容易失败。
- 歌中途变速，每一段要分别测。

## 在开拍里
装了爆款拆解插件时，用 `viral_beats("media/<歌>.mp3")` 测：它给出 BPM、稳不稳、每一拍的时间、每小节的第一拍，以及音量突然变大的地方（爆点）；视频里的声音也能测。没装这个插件时，BPM 先看曲库页面；没有就用 Bash 测：
1. 取低频的音量包络，每 10 毫秒一个值：
   `ffmpeg -i media/song.mp3 -t 60 -af "aresample=44100,lowpass=f=150,asetnsamples=n=441:p=0,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=/tmp/rms.txt" -f null -`
2. 把下面几行存成 `/tmp/bpm.py`，运行 `python3 /tmp/bpm.py /tmp/rms.txt`：
```python
import re, sys
v = [10 ** (float(x) / 20) for x in re.findall(r"RMS_level=(\S+)", open(sys.argv[1]).read())]
on = [max(0.0, b - a) for a, b in zip(v, v[1:])]  # how much louder each 10 ms got
score = lambda L: sum(on[i] * on[i + L] for i in range(len(on) - L)) / (len(on) - L)
lag = max(range(30, 101), key=score)  # 30-100 x 10 ms = 200-60 BPM
ph = max(range(lag), key=lambda p: sum(on[p::lag]))
print(f"~{6000 / lag:.1f} BPM (or half / double); a beat at {ph / 100:.2f} s, then every {lag / 100:.2f} s")
```
3. 结果精度约 ±1 BPM（10 毫秒一格），取最近的整数（大多数歌是整数 BPM）。它给出的是「某一拍」，不一定是强拍；强拍一般是鼓最重、或者新段落开始的那一拍，算一下从那里往后每 4 拍。
4. 鼓点不明显的歌，把 `lowpass=f=150` 去掉再测一次。
5. 算出的网格放进剪辑单：`music.start` 对准强拍，剪点按拍算（见 [[cut-to-the-beat]]）；歌的段落位置见 [[music-structure-editing]]。

<!-- en -->
BPM (beats per minute) is the music's tempo. From it you get the length of a beat, a bar and a phrase: the grid on which cuts and actions land. With these numbers, cutting to the beat becomes arithmetic.

## Formulas
- One beat = 60 ÷ BPM seconds; one bar (4/4) = 4 beats = 240 ÷ BPM seconds; a phrase is usually 4 or 8 bars.
- In a 30 fps video, one beat = 1800 ÷ BPM frames.

| BPM | Beat (s) | Beat (frames, 30 fps) | 1 bar | 2 bars | 4 bars | 8 bars |
|---|---|---|---|---|---|---|
| 60 | 1.000 | 30 | 4.00 | 8.00 | 16.00 | 32.00 |
| 70 | 0.857 | 25.7 | 3.43 | 6.86 | 13.71 | 27.43 |
| 80 | 0.750 | 22.5 | 3.00 | 6.00 | 12.00 | 24.00 |
| 90 | 0.667 | 20 | 2.67 | 5.33 | 10.67 | 21.33 |
| 100 | 0.600 | 18 | 2.40 | 4.80 | 9.60 | 19.20 |
| 110 | 0.545 | 16.4 | 2.18 | 4.36 | 8.73 | 17.45 |
| 120 | 0.500 | 15 | 2.00 | 4.00 | 8.00 | 16.00 |
| 128 | 0.469 | 14.1 | 1.88 | 3.75 | 7.50 | 15.00 |
| 140 | 0.429 | 12.9 | 1.71 | 3.43 | 6.86 | 13.71 |
| 160 | 0.375 | 11.3 | 1.50 | 3.00 | 6.00 | 12.00 |
| 174 | 0.345 | 10.3 | 1.38 | 2.76 | 5.52 | 11.03 |

At 60, 90 and 120 BPM a beat is a whole number of frames, which is easiest; at 128 BPM a beat is 14.06 frames, so cut points must be computed from absolute times (see [[cut-to-the-beat]]).

## Tempo by kind of video (rules of thumb)
| Pace | BPM | Fits |
|---|---|---|
| Slow | 60–80 | Emotion, memories, atmosphere |
| Medium | 90–110 | Vlogs, lifestyle, music under a talking head |
| Fast | 110–130 | Products, travel, beat edits |
| Very fast | 130–175 | Sport, hype, trailer climaxes |

Songs at 140–175 can also be felt at half tempo (70–87): cut every 2 beats or every bar and a fast song can carry slow shots. Choosing a song for its job: [[choosing-music]]; laying out the shots of a montage: [[montage]].

## Where to cut
- **Bar lines (beat 1 of each bar)**: the least noticeable, steadiest cuts; change shots here.
- **Beats 2 and 4**: where the snare sits; cuts here feel crisp and punchy.
- **The start of a phrase** (every 4 or 8 bars): big changes, new sections, reveals.
- **Off the grid**: looks like a mistake, unless it is a deliberate off-beat.

## When measuring goes wrong
- The BPM found may be half or double the real one (60 or 120?). Count along with the drums, or choose by the feel the video needs.
- Live playing, swing, songs that speed up or slow down have no fixed grid; cut on individual hits (onsets).
- Ambient tracks without drums and solo piano easily defeat beat detection.
- A song that changes tempo has to be measured section by section.

## In 开拍
With the viral breakdown plugin installed, measure it with `viral_beats("media/<song>.mp3")`: it gives the BPM, how steady it is, every beat's time, the likely bar starts and where the loudness jumps (the drop); a video's sound works too. Without the plugin, check the music library page for the BPM first; if it isn't there, measure it with Bash:
1. Get the low-frequency loudness envelope, one value per 10 ms:
   `ffmpeg -i media/song.mp3 -t 60 -af "aresample=44100,lowpass=f=150,asetnsamples=n=441:p=0,astats=metadata=1:reset=1,ametadata=mode=print:key=lavfi.astats.Overall.RMS_level:file=/tmp/rms.txt" -f null -`
2. Save these lines as `/tmp/bpm.py` and run `python3 /tmp/bpm.py /tmp/rms.txt`:
```python
import re, sys
v = [10 ** (float(x) / 20) for x in re.findall(r"RMS_level=(\S+)", open(sys.argv[1]).read())]
on = [max(0.0, b - a) for a, b in zip(v, v[1:])]  # how much louder each 10 ms got
score = lambda L: sum(on[i] * on[i + L] for i in range(len(on) - L)) / (len(on) - L)
lag = max(range(30, 101), key=score)  # 30-100 x 10 ms = 200-60 BPM
ph = max(range(lag), key=lambda p: sum(on[p::lag]))
print(f"~{6000 / lag:.1f} BPM (or half / double); a beat at {ph / 100:.2f} s, then every {lag / 100:.2f} s")
```
3. The result is good to about ±1 BPM (10 ms steps); round to the nearest whole number (most songs use whole-number tempos). It reports "a beat", not necessarily the downbeat; the downbeat is usually the beat with the heaviest drum or where a new section begins, so count every 4 beats from there.
4. For songs without a clear kick, remove `lowpass=f=150` and measure again.
5. Put the grid into the cut: line `music.start` up with a downbeat and compute the cuts from the beat (see [[cut-to-the-beat]]); where the song's sections are: [[music-structure-editing]].
