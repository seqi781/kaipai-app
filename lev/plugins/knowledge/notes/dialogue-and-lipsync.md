---
id: dialogue-and-lipsync
title: 对白与口型
title_en: Dialogue and lip sync
topic: prompt
tags: [对白, 口型, 配音]
sources: [LearnPrompt/awesome-seedance, Emily2040/seedance-2.0, liyue-aigc/seedance-2-5-video-director, masonmosen/muse-video-prompt-skill, zenstory-ai/drama-skills]
---
生成的片段可以让人物开口说话、口型跟着动，但这也是最容易出问题的部分：台词被改、口型对不上、说着说着换了脸。**能不让画面里的人开口，就用旁白。**

## 什么时候让人物开口
- 用：真人感的种草和街头采访、短剧里一两句关键台词，必须看到嘴在动的镜头。
- 不用：讲解、长段口播、名字和数字很多的内容。用配音做旁白，画面放人物的反应或空镜。

## 台词怎么写
1. **短**：一句话，中文 12 个字以内，英文 8 个词以内。按每秒 3~5 个汉字（英文 2~3 个词）估时长，再加上说话前后的反应时间。
2. **一条一个人说**：两个人对话就拆成两条，听的一方单独拍反应（见 [[reaction-shots]]）。
3. **原话放在引号里**，写清谁说、语气、语言：「她轻声用普通话说：『我就知道是你。』」不写语言，可能说成别的语言或口音。
4. 写说完之后的样子：「说完她抿了一下嘴，移开视线。」
5. 镜头要稳：固定的中近景，人物正面或四分之三侧，不转头、不走动。口型在侧脸和运动中最容易坏。
6. 不说话的镜头写明「无台词，嘴不动」，否则人物可能自己念叨。

## 容易坏的
- 人名、数字、品牌名：常被念错或改掉。放到字幕和画面文字里说。
- 连续对白中间突然安静，或者冒出画外音：写「对白连续，没有画外音」。
- 台词太长：口型对不上，或者话没说完片子就结束了。
- 情绪写成形容词：写「脸红」，可能整个画面变成粉色滤镜。写成动作：「她低头笑了一下，用手背碰了碰脸。」（见 [[performance-prompts]]）

## 例子
- 弱：「两个人在咖啡馆聊天，聊得很开心。」
- 强：「中近景，固定机位。30 岁男子坐在咖啡馆靠窗的位置，看着画外的人，停了半秒，笑着用普通话说：『你怎么一点没变？』说完低头搅了一下咖啡。环境声：杯碟轻碰，低声交谈，无音乐。」

## 替代办法
- **旁白**：用 `ai_voice` 或本地的 `kokoro_speak` 做配音，画面里的人不开口：背影、走路、手部、看向远处。最稳，也最便宜（见 [[voiceover-production]]，写法见 [[voiceover-writing]]）。
- **画外音**：说话的人不在画面里，画面拍听的人的反应。
- **真人口播**：用户自己拍，用 `talk_cut` 剪（见 [[talking-head]]）。

## 在开拍里
- 生成后核对：结果里是不是 `"sound": false`；用 `transcribe(file, language, hint: 原台词)` 把片段里说的话转成文字，对照原台词看有没有被改、被截断。台词错了就重做或改用旁白，不要用字幕去「纠正」嘴里说的话。
- 有台词的片子，剪辑单的 `keep_audio` 设到 0.5 以上（通常是 1），配乐加 `duck: true`；字幕用 `"captions": "auto"`（先 `transcribe` 这些片段），或者按实际说出口的话自己写 `captions`。
- 短剧里成段的对话见 [[short-drama]]；声音的整体写法见 [[sound-in-prompts]]。

<!-- en -->
Generated clips can make people talk with moving lips, but this is where things go wrong most: the line gets changed, the lips drift out of sync, the face changes mid-sentence. **Whenever the person on screen doesn't have to speak, use voice-over.**

## When to let them speak
- Yes: UGC-style reviews and street interviews, one or two key lines in a short drama, any shot where we must see the mouth move.
- No: explanations, long monologues, anything heavy with names and numbers. Do those as voice-over over reactions or B-roll.

## Writing the line
1. **Short**: one sentence, at most 8 English words (12 Chinese characters). Budget about 2–3 English words per second (3–5 Chinese characters), plus time to react before and after.
2. **One speaker per clip**: split a two-person exchange into two clips and shoot the listener's reaction on its own (see [[reaction-shots]]).
3. **The exact words in quotes**, with speaker, tone and language: "she says softly, in English: 'I knew it was you.'" Without a language, the line may come out in another language or accent.
4. Write what happens after the line: "afterwards she presses her lips together and looks away."
5. Keep the camera still: a locked medium close-up, the speaker frontal or three-quarter, no head turns, no walking. Lip sync breaks first in profile and in motion.
6. When nobody speaks, write "no dialogue, mouth closed", or the person may mutter on their own.

## What breaks
- Names, numbers, brands: often mispronounced or replaced. Put them in captions and on-screen text instead.
- A sudden silence or an unwanted narrator in the middle of continuous dialogue: write "continuous dialogue, no voice-over".
- Lines too long for the clip: the lips fall out of sync or the clip ends mid-sentence.
- Emotion written as an adjective: "she blushes" may tint the whole frame pink. Write the action: "she looks down with a quick smile and touches her cheek with the back of her hand" (see [[performance-prompts]]).

## Example
- Weak: "Two people chatting happily in a café."
- Strong: "Medium close-up, locked-off. A 30-year-old man at a café window seat looks at someone off-screen, pauses half a second, then says in English with a small laugh: 'You haven't changed at all.' Afterwards he looks down and stirs his coffee. Ambience: cups on saucers, low chatter, no music."

## Alternatives
- **Voice-over**: make the voice with `ai_voice` or the local `kokoro_speak`, and keep the person's mouth out of it: from behind, walking, hands, looking into the distance. Steadiest and cheapest (see [[voiceover-production]]; writing it: [[voiceover-writing]]).
- **Off-screen speech**: the speaker is out of frame; the picture shows the listener reacting.
- **Real talking head**: the user films it and `talk_cut` edits it (see [[talking-head]]).

## In 开拍
- Check after generating: is the result `"sound": false`? Run `transcribe(file, language, hint: the line)` on the clip and compare what was said with the script: changed, cut off? If the line is wrong, regenerate or switch to voice-over; never use captions to "correct" what the mouth says.
- In a video with dialogue, set the cut's `keep_audio` to 0.5 or more (usually 1) and give the music `duck: true`; for subtitles use `"captions": "auto"` (after running `transcribe` on those clips), or write the `captions` yourself from what is actually said.
- Longer conversations in short dramas: [[short-drama]]; sound in prompts overall: [[sound-in-prompts]].
