---
id: hook-analysis
title: 钩子分析
title_en: Analysing hooks
topic: viral
tags: [钩子, 开头, 爆款拆解]
sources: [kelano86/reverse-video, vyralcontent/content-skills, JuneYaooo/social-account-doctor]
---
拆爆款时，开头最值得细看：大多数人在前 3 秒就决定走不走，一条视频的成败多半在这里定下。钩子不是一句话，而是几层同时在起作用——首帧、第一句、屏幕文字、第一次剪切、声音、承诺。分开看每一层，才知道它到底靠什么留住人（怎么写自己的钩子见 [[hook-first-3-seconds]]）。

## 逐层看（0~3 秒，必要时看到 15 秒）
1. **首帧**：暂停在第一帧，看得懂吗？是结果、冲突、一张脸，还是空镜、Logo？画面在动吗？和封面、标题许的诺对得上吗？
2. **第一句**：几秒开口？前 3 秒说了几个字？第一句是好处、冲突、问题，还是「大家好」？
3. **屏幕文字**：几个字，几秒出现，是把口播说得更尖锐，还是原样重复（见 [[on-screen-text-hooks]]）？
4. **第一次剪切**：几秒切？前 5 秒切了几次？画面是不是一直在变？
5. **声音**：第一声是人声、一下音效、热门音频，还是安静？
6. **承诺**：看到这里，观众觉得留下来能得到什么？这个问题在哪一秒被回答（见 [[curiosity-gap]]）？

之后再看 3~8 秒：常见做法是把第二强的画面放在这里，接住刚被钩住的人。

## 打分（每层 0~2 分，经验框架）
| 层 | 0 分 | 1 分 | 2 分 |
|---|---|---|---|
| 首帧 | 黑屏、Logo、空镜 | 相关但静止 | 结果或冲突一眼可见，还在动 |
| 第一句 | 寒暄、铺垫 | 点出了主题 | 1 秒内说出好处或冲突，点名观众 |
| 屏幕文字 | 没有 | 重复口播 | 补上口播没说的 |
| 剪切 / 变化 | 5 秒不动 | 2~4 秒才变 | 2 秒内有变化 |
| 承诺 | 看不出要讲什么 | 有主题，没悬念 | 具体的承诺，答案在后面 |

满分 10 分。高分的钩子通常三层以上拿 2 分；如果手里有留存数据，对照 3 秒、5 秒留存看分数准不准（见 [[retention-curve]]）。

## 写成公式
把钩子改写成填空，用新的话写：比如「我试了（数量）个（东西），只有（一个）值得」。这样学到的是结构，不是原句（见 [[hook-formulas]]）。

## 常见错误
- 只看第一句话，不看首帧和声音。
- 把原片第一句原样搬过来。
- 只做一个开头：同一个正文，做 2~3 个不同的开头一起测（见 [[versions-and-ab]]）。

## 在开拍里
- 拆解工具给出开口时间、前几秒的帧和转写、第一次剪切的时间；逐层打分写进 [[breakdown-template]]。
- 复刻时第一个片段 `dur` 1~2 秒，钩子文字用片段的 `text` 加 `text_style: "title"`，口播字幕用 `caption_style: "karaoke"`。

<!-- en -->
When you break down a hit, the opening deserves the closest look: most viewers decide in the first 3 seconds whether to stay, so a video's fate is mostly settled there. A hook isn't one line; several layers work at once: the first frame, the first words, the on-screen text, the first cut, the sound and the promise. Look at each layer separately to see what is actually holding people (for writing your own hooks see [[hook-first-3-seconds]]).

## Layer by layer (0–3 s, up to 15 s when needed)
1. **First frame**: pause on it. Does it read? Is it a result, a conflict, a face, or an empty shot or logo? Is anything moving? Does it deliver what the cover and title promised?
2. **First words**: when does speech start? How many words in the first 3 seconds? Is the first line a payoff, a conflict, a question, or "hey guys"?
3. **On-screen text**: how many words, when do they appear, and do they sharpen the spoken line or just repeat it (see [[on-screen-text-hooks]])?
4. **First cut**: when is it? How many cuts in the first 5 seconds? Does the picture keep changing?
5. **Sound**: is the first sound a voice, a hit, a trending audio, or silence?
6. **Promise**: at this point, what does the viewer think they'll get by staying? At which second is that answered (see [[curiosity-gap]])?

Then look at 3–8 seconds: a common move is to put the second-strongest moment here, to hold the people the hook just caught.

## Scoring (0–2 per layer; a working framework)
| Layer | 0 | 1 | 2 |
|---|---|---|---|
| First frame | black, logo, empty shot | relevant but still | the result or conflict visible at a glance, and moving |
| First words | greetings, warm-up | names the topic | payoff or conflict within 1 second, naming the viewer |
| On-screen text | none | repeats the voice | adds what the voice didn't say |
| Cut / change | still for 5 s | changes after 2–4 s | changes within 2 s |
| Promise | unclear what it's about | a topic, no tension | a specific promise answered later |

The maximum is 10. Strong hooks usually score 2 on three layers or more; when you have retention data, check the score against 3- and 5-second retention to see whether it predicted well (see [[retention-curve]]).

## Turn it into a formula
Rewrite the hook as a fill-in-the-blank in new words, such as "I tried (number) (things), and only (one) was worth it". That way you learn the structure, not the sentence (see [[hook-formulas]]).

## Common mistakes
- Judging only the first line, ignoring the first frame and the sound.
- Lifting the original's first line word for word.
- Making only one opening: for the same body, make 2–3 different openings and test them together (see [[versions-and-ab]]).

## In 开拍
- The breakdown tool gives when speech starts, frames and the transcript of the first seconds, and when the first cut lands; write the layer scores into the [[breakdown-template]].
- In the remake, the first segment's `dur` is 1–2 s, the hook text goes on that segment as `text` with `text_style: "title"`, and the spoken captions use `caption_style: "karaoke"`.
