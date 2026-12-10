---
id: voiceover-writing
title: 口播与旁白写法
title_en: Writing voice-over
topic: story
tags: [旁白, 口播, 语速]
sources: [liuhaisi2026212-maker/taishang-laojun, eternityspring/shuohao-skills, zenstory-ai/drama-skills, feicaiclub/video-spec-builder, Jakeschincariol/instagram-agent-skill]
---
旁白和口播是写给耳朵的：观众只听一遍，跟着说话人的速度走，不能回头重读。所以要短句、口语、有节奏。写得像文章，念出来就像在念稿。

## 语速和字数（经验值）
- 中文正常讲述每秒 4~5 字（每分钟 240~270 字）；快节奏、吵架戏每秒 5~7 字；抒情、慢讲每秒 3~3.5 字。
- 英文每分钟约 150 词（每秒 2.5 词）；平稳的讲述约 130 词。

| 时长 | 中文 | 英文 |
|---|---|---|
| 15 秒 | 60~75 字 | 35~40 词 |
| 30 秒 | 120~150 字 | 70~80 词 |
| 60 秒 | 240~300 字 | 140~150 词 |

这是满打满算的上限。靠画面撑的视频要给镜头留呼吸，全片平均下来每秒 2~3 字就够了。

## 怎么写
1. **先说，再改**：让用户（或者你自己）像跟朋友聊天一样把事情说一遍，转成文字，再在他的原话上改。先写后念的稿子，听起来就是在念。
2. **一句一个意思**：一口气的长度 12~18 字，重点句 3~6 字，金句 8~12 字，超过 25 字中间一定要有停顿。长短交替才有节奏。
3. **删六种废话**：画饼（「学会它你就能……」）、自问自答的设问、旁白腔（「接下来我分三点讲」「聊到这儿肯定有人问」）、多余的连接词（「那么」「其实呢」「所以说」）、文艺比喻、说完金句后的补充。转折直接说：「但是，这不违法吗？」
4. **用说话的词**：「购买」改「买」，「进行清洁」改「擦」，多用「你」。
5. **重点放句尾**：一句话最后几个字最重。
6. **不复述画面**：画面已经看得见的别再说，旁白讲看不见的：为什么、怎么做到的、当时怎么想的（见 [[show-dont-tell]]）。
7. **念出来计时**：拿秒表念一遍，超时就删字。在要停顿的地方用逗号、句号、省略号标出来。
8. **说完就停**：最好的一句之后不要再补，见 [[payoff-and-twist]]。

## 改写示例
- 改前（25 字，约 6 秒，没有信息）：「接下来我将为大家介绍三种能够有效改善睡眠质量的方法。」
- 改后（15 字，约 3.5 秒）：「睡不着？先把手机放到够不着的地方。」

## 常见错误
- 照着书面稿念：长定语、成语堆砌、「的的的」。
- 一句话塞三个信息，听完一个都没记住。
- 写满每一秒，画面没有喘气的地方。
- 让不是演员的人背一整段稿：给他要点，让他用自己的话说（见 [[talking-head]]）。

## 在开拍里
- `ai_voice(text, voice)` 不能调语速：节奏靠标点控制，要停顿就把旁白拆成几段，分别放进 `sounds`，中间空 0.3~0.6 秒。音色按内容挑：Cherry 明快（默认），Elias 讲解，Neil 新闻播报，Ryan 有冲劲，Jennifer、Aiden 美式英语，Dylan 北京话、Sunny 和 Eric 四川话、Rocky 和 Kiki 粤语。
- 要调语速或者想免费，用本机的 `kokoro_speak`（`speed` 0.5~2.0，`voice` 50 或 80 是不错的起点）或 `piper_speak`。录音怎么处理见 [[voiceover-production]]。
- 生成后用 `transcribe` 转写，再用 `transcript_fix(file, script=原稿)` 对齐，字幕的每个字和标点就都来自原稿；然后 `captions: "auto"`（见 [[word-by-word-captions]]）。
- 以旁白的实际长度为准调整画面的 `dur`，不要硬把旁白塞进事先定好的时长。字数怎么排进表格见 [[two-column-script]]。

<!-- en -->
Voice-over and talking-head lines are written for the ear: viewers hear them once, at the speaker's pace, and can't go back and reread. So they need short sentences, spoken words and rhythm. Write it like an essay and it will sound like someone reading.

## Speaking rate and word budget (rules of thumb)
- English runs about 150 words a minute (2.5 words a second); calm narration about 130.
- Chinese narration runs 4–5 characters a second; fast talk and arguments 5–7; slow, emotional delivery 3–3.5.

| Length | English | Chinese |
|---|---|---|
| 15 s | 35–40 words | 60–75 characters |
| 30 s | 70–80 words | 120–150 characters |
| 60 s | 140–150 words | 240–300 characters |

These are ceilings. In picture-led videos, leave the shots room to breathe: averaged over the whole video, much less is plenty.

## How to write it
1. **Say it first, then edit.** Have the user (or yourself) tell it as if to a friend, transcribe that, and edit their own words. Scripts written first and read later sound read.
2. **One idea per sentence.** A breath runs about 8–12 words, a punch line 2–4, a quotable line 5–8; anything past about 15 words needs a pause in the middle. Alternate long and short for rhythm.
3. **Cut six kinds of filler**: empty promises ("once you learn this, you'll..."), questions you answer yourself, presenter-speak ("today I'll walk you through three points", "now some of you might be asking"), spare connectives ("so", "basically", "actually"), literary metaphors, and anything after the best line. Make turns directly: "But wait, isn't that illegal?"
4. **Use spoken words**: "buy", not "purchase"; "wipe", not "perform cleaning". Say "you" a lot.
5. **Put the key word last**: the end of a sentence carries the stress.
6. **Don't narrate the picture**: say what the viewer can't see, such as why, how, what you were thinking ([[show-dont-tell]]).
7. **Read it aloud against a stopwatch**: if it runs over, cut words. Mark pauses with commas, full stops and ellipses.
8. **Stop when you're done**: add nothing after the best line ([[payoff-and-twist]]).

## Before and after
- Before (20 words, about 8 seconds, no information): "Today I'm going to be sharing with you three methods that can effectively help improve the quality of your sleep."
- After (10 words, about 4 seconds): "Can't sleep? Put your phone where you can't reach it."

## Common mistakes
- Reading written prose: long clauses, stacked idioms, nested "which" and "that".
- Three facts in one sentence, so none of them sticks.
- Filling every second, leaving the picture no room.
- Making a non-actor recite a full script: give them bullet points and let them say it their way ([[talking-head]]).

## In 开拍
- `ai_voice(text, voice)` can't change speed: shape the pace with punctuation, and for a real pause split the voice-over into pieces placed as separate `sounds` with 0.3–0.6 s gaps. Pick the voice by content: Cherry bright (the default), Elias explainer, Neil newsreader, Ryan punchy, Jennifer and Aiden American English, plus Chinese dialect voices such as Dylan (Beijing), Sunny and Eric (Sichuan), Rocky and Kiki (Cantonese).
- For speed control or a free voice, use the local `kokoro_speak` (`speed` 0.5–2.0; voices 50 or 80 are good starting points) or `piper_speak`. Treating the recording: [[voiceover-production]].
- After generating, run `transcribe`, then `transcript_fix(file, script=the script)` so every word and punctuation mark in the subtitles comes from your script; then set `captions: "auto"` ([[word-by-word-captions]]).
- Fit the pictures' `dur` to the voice-over's real length, not the other way round. Budgeting words into a table: [[two-column-script]].
