---
id: ambience-and-room-tone
title: 环境声
title_en: Ambience and room tone
topic: sound
tags: [环境声, 底噪, 连贯]
sources: [wuwangzhang1216/DirectorSKILL, appariciojunior/video-editor-skills, kajisho5/ffmpeg-skill]
---
环境声是一个地方的背景声音（街道、风、咖啡馆、鸟叫）；房间底噪（room tone）是一个房间「安静」时的声音。它们让地方显得真实，把镜头缝在一起，并填满空隙。完全的数字静音听起来像出了故障。

## 什么时候用
- 一组应该发生在同一个地方的镜头下面。
- 纪录、旅行、Vlog 的旁白下面。
- 口播去掉停顿以后的缝隙里。
- 换地点时，让新地方的声音先进来（见 [[j-and-l-cuts]]）。
- 可以少用：音乐已经铺满、风格化的动效片或卡点片；但即使这样，B-roll 下面带一点环境声也会更真实。

## 怎么做
1. **一个地方一条连续的环境声**：整段铺一条，而不是用每个片段自带的声音。片段的声音每一刀都重新开始，音量、音色一跳一跳的。
2. **换地方就换环境声**：用 0.4~0.8 秒的交叉过渡，或者让新地方的声音提前 0.3~1 秒进来。
3. **音量（相对人声为 0 dB，经验值）**：房间底噪 −30 ~ −40 dB；环境声 −18 ~ −28 dB；没人说话的 B-roll 里可以抬到 −10 ~ −15 dB。
4. **真实的优先**：片段自己的声音干净的话，比素材库里的好。
5. **填缝**：口播去掉停顿后，每个接缝处底噪会跳。在整段口播下面铺一条稳定的房间底噪，接缝就听不出来。底噪从同一段录音里没人说话的地方取 5~10 秒。
6. **远近感**：全景的环境声大一点，近景说话时人声在前、环境在后。
7. **别把环境声标准化到说话的响度**：很轻的文件被拉响，就成了「沙沙」的噪音。

## 生成片段的声音
`ai_video` 生成的片段通常带声音（环境、一些动作声），质量不一，而且每条都是各自的声音。挑声音最好的一条当整段的底，其余压低。也可以专门生成一条只为声音的片段，提示词写清楚（见 [[sound-in-prompts]]）：

「清晨的海边，海浪一阵阵拍上沙滩，远处有海鸥，微风；只有环境声，没有音乐，没有人说话」

## 例子：一段 12 秒的海边 Vlog
| 时间（秒） | 画面 | 声音 |
|---|---|---|
| 0~12 | 5 个海边镜头 | 一条连续的海浪声，音量不变 |
| 3~9 | 同上 | 旁白，海浪声在旁白下面 |
| 11.5~12 | 最后一个镜头 | 下一场的咖啡馆声音提前进来 |

## 在开拍里
- 把 `keep_audio` 调低（0~0.2），让每段从头开始的原声变轻；再加一条 `sounds` 环境声铺满整段，`volume` 约 0.1~0.3（看文件本身多响，先测，见 [[loudness-targets]]）。视频文件可以直接当声音来源，用 `in`、`dur` 取其中一段。
- 一个文件不够长，就首尾相接放几条，每条和前一条重叠约 0.1 秒（每条头尾各有 0.05 秒的淡入淡出）。
- **注意闪避**：`sounds` 里的环境声也会让 `duck: true` 的配乐一直压着。有配乐时二选一：环境声走原声（片段自带的声音好，就用 `keep_audio` 0.2~0.4，0.5 以下不会触发闪避）；或者关掉 `duck`，配乐音量手动调低。
- 来源：用户自己的录音、生成片段的声音、`web_download` 下载的 CC0 / CC BY 环境声。
- 和画面连贯的关系见 [[continuity]]；什么时候干脆让声音空掉，见 [[silence-and-contrast]]。

<!-- en -->
Ambience is the background sound of a place (a street, wind, a café, birdsong); room tone is the sound of a room when it is "silent". They make a place feel real, stitch shots together and fill the gaps. True digital silence sounds like a fault.

## When to use it
- Under a group of shots meant to be in one place.
- Under narration in documentaries, travel videos and vlogs.
- In the gaps left after pauses are cut from a talking head.
- When changing location, to let the new place's sound arrive first (see [[j-and-l-cuts]]).
- Less needed when music fills everything in stylised motion graphics or beat edits; even there, a touch of ambience under B-roll adds realism.

## How
1. **One continuous bed per place**: lay one ambience under the whole sequence rather than using each clip's own sound, which restarts at every cut and jumps in level and colour.
2. **New place, new ambience**: crossfade over 0.4–0.8 s, or let the new place's sound arrive 0.3–1 s early.
3. **Levels (voice = 0 dB, rules of thumb)**: room tone −30 to −40 dB; ambience −18 to −28 dB; in B-roll with nobody speaking it can rise to −10 to −15 dB.
4. **Real beats library**: a clip's own sound, if clean, is better than a library file.
5. **Fill the joins**: after pauses are cut from a talking head, the background noise jumps at every join. Lay a steady room tone under the whole talk and the joins disappear. Take 5–10 s of it from a moment in the same recording when nobody speaks.
6. **Perspective**: in wide shots the ambience is a little louder; in close shots of someone talking, the voice is in front and the place behind.
7. **Don't normalise ambience up to speech loudness**: a very quiet file pushed up turns into hiss.

## Sound from generated clips
`ai_video` clips usually come with sound (ambience, some action sounds), of varying quality, and each clip's sound is its own. Use the best one as the bed for the sequence and turn the others down. You can also generate a clip just for its sound, with a prompt that says so (see [[sound-in-prompts]]):

"A beach at dawn, waves washing up the sand in sets, gulls in the distance, a light breeze; ambience only, no music, no voices"

## Example: a 12-second beach vlog
| Time (s) | Picture | Sound |
|---|---|---|
| 0–12 | Five beach shots | One continuous wave bed at a steady level |
| 3–9 | Same | Narration, with the waves underneath |
| 11.5–12 | Last shot | The next scene's café sound arrives early |

## In 开拍
- Turn `keep_audio` down (0–0.2) so each segment's restarting sound is faint, then add one ambience entry in `sounds` across the sequence at `volume` around 0.1–0.3 (it depends on the file's own level; measure first, see [[loudness-targets]]). Video files work directly as sound sources; take a stretch with `in` and `dur`.
- If one file isn't long enough, lay several entries end to end, each overlapping the previous by about 0.1 s (every entry has 0.05 s fades at both ends).
- **Mind the ducking**: ambience in `sounds` also keeps `duck: true` music pressed down the whole time. With music, choose one: carry the ambience through the clips' own sound (if it's good, `keep_audio` 0.2–0.4; below 0.5 it doesn't trigger the duck), or turn `duck` off and lower the music by hand.
- Sources: the user's recordings, generated clips' sound, CC0 / CC BY ambience downloaded with `web_download`.
- How this ties into visual continuity: [[continuity]]; when to let the sound drop away entirely: [[silence-and-contrast]].
