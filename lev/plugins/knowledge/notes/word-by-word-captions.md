---
id: word-by-word-captions
title: 逐词字幕
title_en: Word-by-word captions
topic: text
tags: [字幕, 逐词, 口播]
sources: [OpenMontageInc/OpenMontage, nexu-io/openmotion, Vincentwei1021/video-talkcraft, vyralcontent/content-skills]
---
逐词字幕跟着说话一个词一个词走：要么整行先出来、说到哪个词哪个词亮（卡拉 OK），要么说一个词出一个词（打字机）。竖屏上常做成一行只有一到四个词的大字。观众的眼睛被声音带着走，口播类视频的注意力更容易留住。

## 什么时候用
- 适合：竖屏口播、语速快的讲述、歌词、节奏感强的剪辑。
- 不适合：平静的长旁白、纪录片、观众需要读完整句的教程（用普通整行字幕），以及双语字幕（两种语言的时间对不上）。

## 怎么做
1. **时间来自声音**：每个词的起止时间要从转写里来，不能平均分。平均分的卡拉 OK 会越走越偏，一眼就看出不对。
2. **先改错再出字**：人名、术语、同音字最容易听错；有原稿就按原稿对齐。
3. **在哪断行**：句子结束、明显的停顿、到了每行的字数上限。断在意群上，不要把一个词拆到两行。
4. **一行多长**：冲击型的竖屏字幕一行一到四个词（中文 2~7 个字）；普通卡拉 OK 一行最多六个词左右（中文 13 字以内）。
5. **对得准**：词亮起的时刻和说出的时刻相差不超过 3 帧（约 0.1 秒）；前后两行之间空 2 帧左右，眼睛才看得出换了一行。
6. **颜色**：白字配一种强调色（黄色最常见），全片不变；背景发黄发白时换背景或换样式，保证看得清。
7. **位置**：冲击型的大字放中间，普通的放下方安全区（见 [[safe-zones]]），都不要压在嘴上。

## 手写一行的格式
```
[{"start": 0.0, "end": 1.1, "text": "别再这样",
  "words": [ [0.0, 0.3, "别"], [0.3, 0.55, "再"], [0.55, 0.8, "这"], [0.8, 1.1, "样"] ]}]
```
时间是成片时间轴上的秒数；中文每个字算一个「词」。

## 常见错误
- 时间平均分，字和嘴对不上。
- 字比声音快，观众先读到了包袱。
- 名字、术语听错了没改，满屏错别字。
- 卡拉 OK 一屏两行十几个词，眼睛找不到亮的那个。
- 三分钟的平静讲述也用逐词跳字，看得人累。

## 在开拍里
- 流程：配音（`ai_voice` 或用户的录音）→ `transcribe(file, hint=原稿)` → `transcript_fix(file, script=原稿)`，没有原稿就用 `replace={"错": "对"}` → 剪辑单里设 `captions: "auto"` 和 `caption_style: "karaoke"`（或 `"typewriter"`）。之后重新剪，字幕也会跟着词走，不会错位。
- 一行一到四个词的冲击型：`caption_size: "xl"` + `caption_pos: "middle"`，竖屏上自动断行每行约 7 个汉字；普通口播用 `"l"` + `"lower"`（每行约 9 个汉字）。
- 自动字幕在标点处、停顿超过 1 秒处断行，每行至少显示 0.8 秒，说完再停 0.3 秒（不压到下一行）；两个人同时说话会同时出两行。素材原声的 `keep_audio` 低于 0.5 时算背景声，不出字幕。
- 想要更短、更有节奏的断行，就自己写 `captions` 列表，每行带 `words`；不带 `words` 时间会被平均分，卡拉 OK 不要这样用。
- 样式的选择见 [[caption-styles]]，旁白怎么写得适合逐词出字见 [[voiceover-writing]]，更花哨的文字动画见 [[kinetic-typography]]，口播剪辑见 [[talking-head]]。

<!-- en -->
Word-by-word captions follow the speech one word at a time: either the whole line appears and each word lights up as it's said (karaoke), or each word appears as it's spoken (typewriter). On vertical video they're often big, with just one to four words per line. The viewer's eye gets pulled along by the voice, which helps talking-head videos hold attention.

## When to use them
- For vertical talking heads, fast speech, lyrics and rhythmic edits.
- Not for long calm narration, documentary, tutorials where viewers need whole sentences (use plain line captions), or bilingual subtitles (two languages don't share word timings).

## How
1. **Timing comes from the audio.** Each word's start and end must come from a transcription, never spread evenly. Evenly spread karaoke drifts further and further and looks wrong at a glance.
2. **Fix errors before rendering.** Names, technical terms and similar-sounding words are misheard most; if there's a script, align to it.
3. **Where to break**: at the end of a sentence, at a clear pause, or at the per-line limit. Break between phrases, never inside one.
4. **Line length**: punchy vertical captions carry one to four words per line; regular karaoke up to about six.
5. **Tight sync**: a word should light up within 3 frames (about 0.1 s) of being spoken; leave about 2 frames between consecutive lines so the eye registers the change.
6. **Colour**: white plus one accent (yellow is the usual), the same throughout; if the background turns yellow or white, change the background or the style so it stays readable.
7. **Position**: big punchy words in the middle, regular lines in the lower safe area ([[safe-zones]]), never over the mouth.

## Writing a line by hand
```
[{"start": 0.0, "end": 1.2, "text": "Stop washing",
  "words": [ [0.0, 0.5, "Stop"], [0.5, 1.2, "washing"] ]}]
```
Times are seconds on the video's timeline; in Chinese, each character counts as one "word".

## Common mistakes
- Evenly spread timing, so the words and the mouth don't match.
- Text running ahead of the voice, so viewers read the punchline first.
- Misheard names and terms left in, a screen full of typos.
- Karaoke with two lines and a dozen words, where the eye can't find the lit word.
- Word-by-word popping on three minutes of calm narration, which is tiring to watch.

## In 开拍
- The pipeline: voice (`ai_voice` or the user's recording) → `transcribe(file, hint=the script)` → `transcript_fix(file, script=the script)`, or `replace={"wrong": "right"}` without a script → in the cut, `captions: "auto"` with `caption_style: "karaoke"` (or `"typewriter"`). When you re-cut later, the captions follow the words and stay in sync.
- For the punchy one-to-four-words style: `caption_size: "xl"` with `caption_pos: "middle"` (auto lines then hold about 7 Chinese characters, or a couple of English words); for regular talking heads `"l"` with `"lower"`.
- Auto captions break at punctuation and at pauses over 1 s; each line shows for at least 0.8 s and stays 0.3 s after the last word (without overlapping the next line); two people talking at once get two lines at once. Clip sound with `keep_audio` under 0.5 counts as background and gets no captions.
- For shorter, more rhythmic breaks, write the `captions` list yourself with `words` on every line; without `words` the time is spread evenly, which karaoke should never use.
- Choosing a style: [[caption-styles]]; writing voice-over that suits word-by-word captions: [[voiceover-writing]]; fancier animated text: [[kinetic-typography]]; cutting talking heads: [[talking-head]].
