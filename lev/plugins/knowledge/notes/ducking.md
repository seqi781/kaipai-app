---
id: ducking
title: 人声闪避
title_en: Ducking
topic: sound
tags: [闪避, 配乐, 混音]
sources: [OpenMontageInc/OpenMontage, nateherkai/herk-edit-kit, maxazure/video-editing-skill, appariciojunior/video-editor-skills, wuwangzhang1216/DirectorSKILL]
---
人声闪避（ducking）：有人说话时把配乐自动（或者手动）压低，话一停再抬回来。这样人声永远听得清，配乐在话与话之间又能把情绪和节奏带起来。

## 什么时候用
- 同时有人声（口播、旁白、对白）和配乐的片子，几乎都要。
- 不用：音乐视频、没有人说话的纯蒙太奇；或者「音乐突然停」本身就是笑点的时候，那就直接把音乐断掉（见 [[silence-and-contrast]]）。

## 压多少（经验值）
- **有人说话时**：配乐比人声低 15~20 dB。无障碍的建议更严，背景声比语音低 20 dB；讲复杂内容时宁可多压一点。
- **没人说话时**：配乐回到比人声低约 6~10 dB 的位置，填满空档。
- **压低和恢复的速度**：压下去要快（约 20~50 毫秒，不然第一个字会被盖住），回来要慢（0.3~0.8 秒，不然在字与字之间一抽一抽）。
- **关键句手动处理**：重要的一句前 0.2~0.5 秒先把音乐降下来，说完用 0.5~1 秒抬回去。
- **让频率**：把配乐 2~4 kHz（人声最清楚的频段）削几 dB，人声就能透出来，配乐不用压那么多。

## 出问题怎么改
| 现象 | 改法 |
|---|---|
| 人声还是被盖住 | 配乐基础音量调低；换一首更空的音乐 |
| 配乐一抽一抽 | 恢复慢一点、压得浅一点；音效别太密 |
| 第一个字被音乐吃掉 | 压得更快，或者提前把音乐降下来 |
| 音乐完全听不见了 | 压得太深，或者基础音量太低 |

## 在开拍里
- `music: {"src", "start", "volume", "duck": true}`。打开后，只要 `sounds` 里有声音在响（旁白、音效，全部都算），或者 `keep_audio` 在 0.5 以上时片段原声在响，配乐就被压低（压缩器：启动 20 毫秒，恢复 500 毫秒）。正常说话大约压低 13 dB（开拍实测）。
- 所以 `volume` 设的是「没人说话时」的音量，压低交给 duck。用这个算起点：
  - 开 duck：配乐 dB = （人声 LUFS − 歌的 LUFS）− 6；不开 duck：− 18。再换成 `volume` = 10^(dB ÷ 20)。
  - 例子：旁白测出来 −18 LUFS，歌 −12 LUFS。开 duck：−6 − 6 = −12 dB → `volume` 0.25（说话时再压 13 dB，约比人声低 19 dB）。不开 duck：−6 − 18 = −24 dB → `volume` 0.063。
  - 文件响度用 Bash 测：`ffmpeg -nostats -i media/x.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"`；dB 和 `volume` 对照见 [[loudness-targets]]。
- **音效也会触发闪避**：音效密的地方配乐会跟着抽。音效多就关掉 `duck`，用上面「不开 duck」的音量。
- **原声 `keep_audio` 0.5 以上算人声**：一段只有环境声的片段开到 0.6，配乐会一直被压着；环境声用 0.5 以下。
- `music` 只能整体压低，不能中途停；要在某句前真正停掉音乐，把歌拆成两条 `sounds`（见 [[music-structure-editing]]）。
- 繁忙的歌可以先用 Bash 削掉一点中高频再用：`ffmpeg -i media/song.mp3 -af "equalizer=f=3000:t=q:w=1:g=-4" media/song-eq.mp3`。
- 选一首本来就不抢人声的歌最省事（见 [[choosing-music]]）；旁白本身的做法见 [[voiceover-production]]。

<!-- en -->
Ducking lowers the music automatically (or by hand) while someone speaks and brings it back when they stop. The voice is always clear, and between lines the music still carries the mood and the rhythm.

## When to use it
- Almost any video that has both a voice (talking head, narration, dialogue) and music.
- Not in music videos or pure montages without speech, nor when the music stopping is itself the joke; then cut the music outright (see [[silence-and-contrast]]).

## How far (rules of thumb)
- **While someone talks**: music 15–20 dB below the voice. Accessibility guidance is stricter, background 20 dB below speech; for complex content, duck a bit more.
- **When nobody talks**: music comes back to about 6–10 dB below the voice level to fill the gap.
- **Speed**: duck fast (about 20–50 ms, or the first syllable gets covered) and recover slowly (0.3–0.8 s, or the music pumps between words).
- **Key lines by hand**: bring the music down 0.2–0.5 s before an important line and back up over 0.5–1 s after it.
- **Make room in frequency**: cutting a few dB of the music around 2–4 kHz (where speech is clearest) lets the voice through without ducking as deep.

## Fixing problems
| Symptom | Fix |
|---|---|
| Voice still covered | Lower the music's base level; choose a sparser track |
| Music pumps | Slower recovery, shallower duck; fewer effects |
| First word eaten by the music | Faster duck, or lower the music before the line |
| Music disappears entirely | Ducking too deep, or base level too low |

## In 开拍
- `music: {"src", "start", "volume", "duck": true}`. With it on, the music dips whenever anything in `sounds` plays (voice-over and effects alike) or, with `keep_audio` 0.5 or more, whenever the clips' own sound plays (compressor attack 20 ms, release 500 ms). Normal speech dips it by about 13 dB (measured in 开拍).
- So `volume` sets the level for "nobody talking", and the duck handles the rest. A starting point:
  - With duck: music dB = (voice LUFS − song LUFS) − 6; without duck: − 18. Then `volume` = 10^(dB ÷ 20).
  - Example: the voice-over measures −18 LUFS, the song −12 LUFS. With duck: −6 − 6 = −12 dB → `volume` 0.25 (dipping a further 13 dB under speech, about 19 dB below the voice). Without duck: −6 − 18 = −24 dB → `volume` 0.063.
  - Measure files with Bash: `ffmpeg -nostats -i media/x.wav -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"`; the dB-to-`volume` table is in [[loudness-targets]].
- **Effects trigger the duck too**: where effects are dense, the music pumps with them. With many effects, turn `duck` off and use the "without duck" level above.
- **`keep_audio` of 0.5 or more counts as speech**: a clip with only ambience at 0.6 keeps the music ducked all the time; keep ambience below 0.5.
- `music` can only be ducked as a whole, not stopped midway; to really stop the music before a line, split the song into two `sounds` entries (see [[music-structure-editing]]).
- A busy song can be thinned in the upper mids with Bash first: `ffmpeg -i media/song.mp3 -af "equalizer=f=3000:t=q:w=1:g=-4" media/song-eq.mp3`.
- Choosing a song that doesn't fight the voice in the first place is easiest (see [[choosing-music]]); the voice-over itself is covered in [[voiceover-production]].
