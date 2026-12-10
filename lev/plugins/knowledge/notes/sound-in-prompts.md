---
id: sound-in-prompts
title: 提示词里的声音
title_en: Sound in prompts
topic: prompt
tags: [声音, 音效, 提示词]
sources: [Emily2040/seedance-2.0, rediumvex/ai-video-generator-claude, masonmosen/muse-video-prompt-skill, zenstory-ai/drama-skills, LearnPrompt/awesome-seedance]
---
开拍用的视频模型生成的片段**通常自带声音**：环境声、动作的音效，有时还有音乐和人声。写不写、怎么写，决定了这条声音能不能直接用，还是剪辑时要全部关掉。

## 写进提示词的
- **环境声**：2~3 个具体的声源，如「冰柜的嗡嗡声、远处的车流、偶尔一声狗叫」，不写「有氛围的声音」（见 [[ambience-and-room-tone]]）。
- **动作音效**：跟着动作、按发生顺序写，如「杯子放到木桌上的一声轻响」「拉链拉开」。声音和画面对得上，片段才可信（见 [[sound-effects]]）。
- **有没有音乐**：后期要配乐的，写「无音乐」；不写，模型可能自己加一段，剪辑时还得关掉原声。
- **台词**：原话放引号里，写谁说、什么语气、什么语言；不说话就写「无台词」（见 [[dialogue-and-lipsync]]）。
- 可以分层写：「环境声：…… 音效：……（约第 3 秒） 音乐：无。台词：无。」
- 安静也要写：「只有很轻的房间底噪和她的呼吸声」，比什么都不写好（见 [[silence-and-contrast]]）。

## 留给剪辑的
- **背景音乐**：每条片段生成的音乐都不一样，剪在一起会断。整条片子的配乐在剪辑里统一加（见 [[choosing-music]]）。
- **卡点**：模型对鼓点、重拍不可靠，节奏由剪辑决定（见 [[cut-to-the-beat]]）。
- **旁白**：用配音工具单独做，比片段里的人声稳定。
- **连续的环境声**：同一场景的几条片段，环境声会忽大忽小。剪辑时铺一条完整的环境声，片段原声压低。

## 例子
- 弱：「温馨的声音，好听的音乐。」
- 强：「声音：小雨打在雨棚上的沙沙声，远处一辆电动车经过，她把钥匙丢进碗里，叮的一声（约第 4 秒）。无音乐，无台词。」
- 产品开场的分层（2 秒内）：先是近乎安静，然后一声清脆的开盖声，音乐在 1~2 秒后才进来。

## 常见错误
- 写「史诗级配乐」：每条片段一段不同的「史诗」，剪不到一起。
- 有台词的镜头又写「背景音乐很响」，台词被盖住。
- 生成后不听：偶尔片段根本没有声音，或者冒出不该有的人声。

## 在开拍里
- 结果里出现 `"sound": false`，说明这条没有声音：需要它自己的声音就重新生成，否则在剪辑单的 `sounds` 里补环境声和音效。
- 剪辑单的 `keep_audio`（0~1）是所有片段原声的音量，整条片子一个值：片段里有台词、靠原声讲事情的，设 0.5 以上（有台词设 1）；原声只当底、主要听配乐和旁白的，设 0.2~0.4；完全不要原声，设 0。
- 某一条的环境声最好、想铺满整场戏，可以把这条片段再作为一条 `sounds` 放进来（`src` 用它，`in`、`dur` 选需要的那段）。
- 配乐用 `music`，加 `duck: true`：旁白和音效出现时压低；`keep_audio` 在 0.5 以上时，片段里有人说话也会压低（见 [[ducking]]）。

<!-- en -->
The video model 开拍 uses **usually generates sound with the picture**: ambience, the sounds of actions, sometimes music and voices. Whether and how you prompt it decides if that audio is usable or has to be muted in the edit.

## What to prompt
- **Ambience**: 2–3 specific sources, e.g. "fridge hum, distant traffic, a dog barking once", not "atmospheric sound" (see [[ambience-and-room-tone]]).
- **Action sounds**: tied to actions, in the order they happen: "a cup set down on a wooden table", "a zip pulled open". Sound that matches the picture is what makes a clip believable (see [[sound-effects]]).
- **Music or not**: if music comes later, write "no music". Leave it out and the model may add some, and you'll have to mute the clip.
- **Dialogue**: the exact words in quotes, who says them, the tone, the language; "no dialogue" when nobody speaks (see [[dialogue-and-lipsync]]).
- Layers help: "Ambience: … SFX: … (around 3 s). Music: none. Dialogue: none."
- Write quiet too: "only a faint room tone and her breathing" beats saying nothing (see [[silence-and-contrast]]).

## What to leave to the edit
- **Score**: every clip generates different music, so cutting them together breaks it. Add the video's music once, in the cut (see [[choosing-music]]).
- **Beat sync**: models are unreliable with drum hits and downbeats; the edit sets the rhythm (see [[cut-to-the-beat]]).
- **Voice-over**: record it separately with a voice tool; it is steadier than a voice inside a clip.
- **Continuous ambience**: clips of one scene come with ambience at different levels. Lay one continuous bed in the cut and turn the clips' own audio down.

## Examples
- Weak: "cozy sound, nice music."
- Strong: "Sound: light rain on the awning, a scooter passing in the distance, her keys clink into a bowl at around 4 s. No music, no dialogue."
- A layered product opening (first 2 s): near silence, then a crisp lid click, music only entering after one or two seconds.

## Common mistakes
- "Epic soundtrack": a different epic in every clip, impossible to cut together.
- A shot with a spoken line that also asks for loud music, burying the line.
- Not listening after generation: now and then a clip has no sound at all, or a voice nobody asked for.

## In 开拍
- `"sound": false` in the result means the clip came without audio: generate it again if it needs its own sound, otherwise add ambience and effects with `sounds` in the cut.
- The cut's `keep_audio` (0–1) is the volume of all the clips' own sound, one value for the whole video: 0.5 or more when the clips carry lines or the story (1 for dialogue); 0.2–0.4 when their sound is only a bed under music and voice-over; 0 to drop it.
- If one clip has the best ambience and you want it under a whole scene, add that clip again as a `sounds` entry (`src` the clip, `in` and `dur` for the stretch you need).
- Put the score in `music` with `duck: true`: it dips under voice-over and effects, and under people talking in the clips when `keep_audio` is 0.5 or more (see [[ducking]]).
