---
id: voiceover-production
title: 配音制作
title_en: Voice-over production
topic: sound
tags: [配音, 旁白, AI 语音]
sources: [digitalsamba/agent-video-toolkit]
---
配音制作：选声音、把旁白生成（或录）成一段段文件、定好语速、重音和停顿、放到时间线上，让它听起来像一个人在对一个观众说话，画面跟着它走。

## 什么时候用
- 不露脸的视频、讲解、产品片、AI 短片、照片配乐。
- 拍不了人的时候。
- 不用：真人出镜更能建立信任的时候（个人品牌、经验分享）。

## 怎么做
1. **先为耳朵写**（见 [[voiceover-writing]]）：句子短，一句一个意思；数字、缩写、括号会被读错，改成读得顺的写法。
2. **语速（经验值）**：中文短视频每秒 4~5 个字（每分钟 240~300 字），英文每秒 2.5~3 个词；情绪、高端的内容放慢到每秒 3~4 个字；中文超过每秒 5.5 个字就显得赶。能放多少字 = 秒数 × 语速 − 停顿秒数 × 语速；带数字和缩写的文本会长出约两成。
3. **按内容选声音**：

| 内容 | `ai_voice` | `kokoro_speak` |
|---|---|---|
| 生活、Vlog | Cherry（阳光）、Serena（温柔） | 50 温暖女声 |
| 知识、科技、财经 | Maia（冷静知性）、Andre（低沉稳重）、Neil（新闻播音） | 80 稳重男声 |
| 年轻、活泼 | Momo（俏皮）、Kai（松弛） | 10 明亮女声 |
| 故事、悬疑 | Ryan（有张力）、Vincent（沙哑） | 95 低沉男声 |
| 英文 | Jennifer（电影感美式）、Aiden（美式） | 0~2 英文女声 |
| 地方味 | Dylan 北京话、Sunny / Eric 四川话、Rocky / Kiki 粤语、Jada 上海话 | — |

4. **一句或一段一个文件**：停顿好控制，哪句不好只重做那句，每句的时长也就知道了。
5. **停顿**：句间 0.2~0.4 秒；揭晓前、提问后 0.5~0.8 秒；1 秒以上只留给最重的一下。逗号、句号、省略号会影响生成的停顿，拆文件最准。
6. **重音靠结构**：AI 语音的重音很弱，靠写法和剪辑做出来，比如重点句写短、前面停一下、画面在这一句上变化。
7. **先有声音，再剪画面**：先生成旁白，再按它的时长剪画面。估算的时长和生成出来的可能差三成，短句尤其如此。
8. **听一遍挑错**：多音字（行、重、长、乐）、人名、中文里夹的英文词、念清单时机械的语调。改写文本（换个同义词）或者换声音。

## 在开拍里
- `ai_voice(text, voice, name)`（2026 年 12 月起被服务方下架，先用 `kokoro_speak`）：48 种声音（含方言、英文），每 1 万字 ¥3，WAV；**不能调语速**，靠标点和拆句控制节奏。文本没过安全检查就别重试，告诉用户。
- `kokoro_speak(text, voice, speed, name)`：本地免费，速度约等于时长；`voice` 3~57 中文女声、58~102 中文男声、0~2 英文女声；`speed` 0.5~2.0。中文每个逗号会停约 0.3 秒，做快节奏的科普时：`speed` 1.3，再用 ffmpeg 的 `silencedetect` 找出停顿，每处剪到约 0.16 秒，节奏才接近爆款（实测：37 秒 → 34 秒）。或者 `piper_speak(text, "zh" | "en", speed)`：很快，每种语言一个声音，中文声音读不了英文词。本地语音插件装了哪个就用哪个。
- ElevenLabs 配音插件（在插件市场里装，工具是 `text_to_speech`）：念中文用 `eleven_v3` 模型，多语言 v2 模型错字多（2026-12-10 实测：语音识别错 23%，v3 不到 2%）。免费版生成的配音不能商用，公开发布要注明 elevenlabs.io；声音库里的中文母语声音，免费版也调不了。
- 放进剪辑单：每句一条 `sounds`，`{"src": "media/vo-03.wav", "start": 6.2, "volume": 1.0}`，不写 `dur` 就放完整个文件；下一句的 `start` = 这句的 `start` + 它的时长 + 停顿。工具会返回时长，也可以用 `ffprobe -v error -show_entries format=duration -of csv=p=0 media/vo-03.wav` 查。
- 字幕：`transcribe(file, hint=原文)`，再 `transcript_fix(file, script=原文)` 让字幕每个字都来自原文，然后剪辑单写 `captions: "auto"`。
- 有配乐就开 `duck: true`（见 [[ducking]]）。
- 用户自己录的旁白：先 `transcribe`，再对这个音频文件用 `talk_cut` 去停顿，它会返回从 0 秒排好的 `sounds`（见 [[cutting-dead-air]]）。
- 不露脸账号的整体做法见 [[faceless-channel]]；响度见 [[loudness-targets]]。

<!-- en -->
Voice-over production means choosing the voice, generating (or recording) the narration as a set of files, setting pace, emphasis and pauses, and placing it on the timeline, so it sounds like one person talking to one viewer and the picture can follow it.

## When to use it
- Faceless videos, explainers, product videos, AI short films, photo slideshows.
- Whenever nobody can be filmed.
- Not when a real person on camera would build more trust (personal brands, lessons from experience).

## How
1. **Write for the ear first** (see [[voiceover-writing]]): short sentences, one idea each; numbers, abbreviations and brackets get misread, so write them the way they should be spoken.
2. **Pace (rules of thumb)**: English 2.5–3 words a second (150–180 wpm), Chinese 4–5 characters a second for shorts; slow to about 2–2.3 words a second for emotional or premium content; much past 3 words a second sounds rushed. Word budget = seconds × rate − pause seconds × rate; text full of numbers and abbreviations runs about a fifth longer.
3. **Choose the voice for the content**:

| Content | `ai_voice` | `kokoro_speak` |
|---|---|---|
| Lifestyle, vlog | Cherry (sunny), Serena (gentle) | 50, warm female |
| Knowledge, tech, finance | Maia (calm, intelligent), Andre (deep, steady), Neil (news anchor) | 80, steady male |
| Young, playful | Momo (playful), Kai (relaxed) | 10, bright female |
| Story, suspense | Ryan (punchy, dramatic), Vincent (husky) | 95, deep male |
| English | Jennifer (cinematic American), Aiden (American) | 0–2, English female |
| Local flavour (Chinese) | Dylan Beijing, Sunny / Eric Sichuan, Rocky / Kiki Cantonese, Jada Shanghainese | — |

4. **One file per sentence or paragraph**: pauses are easy to control, a bad line can be redone alone, and you get each line's length for free.
5. **Pauses**: 0.2–0.4 s between sentences; 0.5–0.8 s before a reveal or after a question; a second or more only for the heaviest beat. Commas, full stops and ellipses shape the generated pauses, but separate files are the most precise.
6. **Emphasis through structure**: AI voices stress words weakly, so build emphasis into the writing and the edit: a short sentence for the key line, a pause before it, a picture change on it.
7. **Voice first, picture second**: generate the narration, then cut the picture to its timing. Estimated and generated lengths can differ by a third, especially on short lines.
8. **Listen for mistakes**: misread words and names (in Chinese, characters with several readings), English words inside Chinese text, a robotic tone on lists. Rewrite the text (use a synonym) or change the voice.

## In 开拍
- `ai_voice(text, voice, name)` (taken down by the service since December 2026; use `kokoro_speak` first): 48 voices (Chinese dialects and English included), ¥3 per 10,000 characters, WAV; **speed can't be changed**, so control pace with punctuation and by splitting lines. If the text fails the safety check, don't retry: tell the user.
- `kokoro_speak(text, voice, speed, name)`: local and free, taking about as long as the audio; `voice` 3–57 Chinese female, 58–102 Chinese male, 0–2 English female; `speed` 0.5–2.0. In Chinese it pauses about 0.3 s at every comma; for a brisk explainer, use `speed` 1.3, then find the pauses with ffmpeg's `silencedetect` and cut each to about 0.16 s, which brings the pace close to viral explainers (measured: 37 s → 34 s). Or `piper_speak(text, "zh" | "en", speed)`: very fast, one voice per language, and the Chinese voice can't read English words. Use whichever local voice plugin is installed.
- The ElevenLabs voice plugin (from the plugin market; the tool is `text_to_speech`): for Chinese use the `eleven_v3` model; the multilingual v2 model misreads a lot (a 2026-12-10 test: 23% of characters misrecognised, under 2% with v3). Audio from the free plan can't be used commercially and must credit elevenlabs.io when published, and the library's native Chinese voices aren't available on it.
- Into the cut: one `sounds` entry per line, `{"src": "media/vo-03.wav", "start": 6.2, "volume": 1.0}`, leaving out `dur` to play the whole file; the next line's `start` = this line's `start` + its length + the pause. The tools return the length; or check it with `ffprobe -v error -show_entries format=duration -of csv=p=0 media/vo-03.wav`.
- Captions: `transcribe(file, hint=the text)`, then `transcript_fix(file, script=the text)` so every word of the captions comes from your script, then `captions: "auto"` in the cut.
- With music, turn on `duck: true` (see [[ducking]]).
- A voice-over the user recorded: `transcribe` it, then run `talk_cut` on the audio file to take out pauses; it returns `sounds` laid end to end from 0 s (see [[cutting-dead-air]]).
- Faceless channels as a whole: [[faceless-channel]]; loudness: [[loudness-targets]].
