---
id: bilingual-subtitles
title: 双语字幕
title_en: Bilingual subtitles
topic: text
tags: [双语, 字幕, 翻译]
sources: [nexu-io/openmotion, Vincentwei1021/video-shotcraft, OpenMontageInc/OpenMontage]
---
双语字幕是两种语言同时上屏，通常一种语言一行。它让一条视频同时照顾两拨观众，但屏幕上的字也翻了一倍，排得不好就谁都读不完。

## 什么时候用
- 适合：要同时给中文和英文观众看的内容；外语采访、演讲；学语言的内容。
- 先想一想分开做是不是更好：给海外观众单做一版英文字幕或英文配音，给国内观众单做一版中文，常常比一版双语传得更远。

## 哪种语言在上面
- 默认：大多数观众读的语言在上面、字更大。给中文观众看英文演讲，中文在上，英文在下、小一号（字幕组的常见做法）。
- 原话很重要的时候（采访、名人原话、学这门语言）：说出来的那种语言在上，翻译在下。
- 全片顺序不变。

## 大小和长度
- 下面那行是上面那行的 70%~80% 大，或者字重细一档、颜色灰一点，主次一眼分得出。
- 每种语言只占一行：中文 13~16 字以内，英文 32~42 个字母以内，竖屏再短一点（30~35 个）。一共两行，绝不出四行。
- 翻译比原文长就压缩，字幕是意思的浓缩，不是逐字转写。例：「我当时真的是完全没有想到会变成这样」对应的英文不写成一整句长的，写「I never saw this coming」。

## 时间
- 两行一起出、一起收，跟着说的那一句走，在意群的地方换下一组。
- 两组之间空 2~3 帧；停顿超过 1 秒就把字幕清掉。
- 可以让下面那行比上面晚 0.1~0.25 秒淡入，引导眼睛先读上面。
- 检验：用正常速度播放，每一组都能从头到尾读两遍。

## 样式
- 用一个两种文字都齐全的字体家族（比如思源黑体，自带英文），避免缺字（见 [[fonts-for-video]]）。
- 背景花的时候，两行放在同一块底框里，当成一个整体。
- 竖屏两行字幕更高，整块要放在安全区里（见 [[safe-zones]]），不压在嘴上。

## 翻译
- 翻意思，不逐字翻；人名、品牌、术语全片统一，用户要保留原文的就不翻。
- 数字、单位、货币核对一遍。
- 机器翻译一定让用户或懂这门语言的人看一遍。

## 常见错误
- 每种语言两行，一屏四行。
- 两种语言一样大，分不出主次。
- 两种语言上下位置中途换了。
- 翻译比原文晚出现，或者比原文多停很久。

## 在开拍里
- `captions: "auto"` 只出说出来的那一种语言。另一种语言要自己写：用 `transcribe` 拿到每句的起止时间，逐句翻译，然后手写 `captions`：`[{"start": 3.2, "end": 5.6, "text": "这家店开了三十年\nThis shop has been here 30 years"}]`，`\n` 让第二种语言另起一行。
- 双语用 `caption_style: "plain"` 或 `"box"`，竖屏 `caption_size: "s"`、横屏 `"m"`。不要用 `karaoke`、`typewriter`，它们会把两行当成一句来逐词计时。竖屏 `s` 号一行英文大约放得下 33 个字母，更长会被自动折成两行，所以英文要先压缩。
- 字幕里的两行字号是一样大的（一种字幕只有一个字号）。要分出大小，就拆成两层：下面那行（第二语言）放进字幕，`caption_size: "s"`（约为画面短边的 4.6%）；上面那行（主语言）每句做一个文字叠加层，`style: "caption"`（5.8%），`fade: 0`，`start`、`dur` 和那一句一样，用 `x`、`y` 放在字幕正上方（竖屏字幕用 `lower` 时，`y` 约 0.68）。说的正好是第二语言时，下面那行直接用 `captions: "auto"`。
- 面向外语观众时，也可以用 `ai_voice`（会说中、英、日、韩等十种语言）配一版译文旁白，只出那一种语言的字幕。字幕样式见 [[caption-styles]]，主次层级见 [[typography-hierarchy]]，停留时间见 [[text-timing-readability]]。

<!-- en -->
Bilingual subtitles put two languages on screen at once, usually one line each. One video can then serve two audiences, but the amount of text doubles too, and if it's badly set out, nobody finishes reading.

## When to use them
- For content meant for Chinese- and English-speaking viewers at once, foreign-language interviews and talks, and language-learning content.
- First ask whether separate versions would do better: an English-subtitled or English-dubbed cut for overseas viewers and a Chinese one for viewers in China often travel further than one bilingual version.

## Which language goes on top
- By default, the language most of your audience reads goes on top, in larger type. For English viewers of a Chinese interview, English on top and Chinese below, one size smaller (the same convention Chinese fansub groups use the other way round).
- When the original words matter (interviews, famous quotes, learning the language), the spoken language goes on top and the translation below.
- Keep the order fixed for the whole video.

## Size and length
- The lower line is 70–80% of the upper one's size, or a lighter weight and a greyer colour, so the hierarchy is obvious.
- One line per language: English within about 32–42 characters, shorter on vertical (30–35); Chinese within 13–16 characters. Two lines in total, never four.
- When the translation runs longer, condense it: subtitles carry the meaning, not a transcript. "At the time I really had absolutely no idea it was going to turn out like this" becomes "I never saw this coming".

## Timing
- Both lines appear and leave together, follow the spoken phrase, and change at phrase boundaries.
- Leave 2–3 frames between pairs; clear the subtitles during pauses over a second.
- You can fade the lower line in 0.1–0.25 s after the upper one to guide the eye to read the top first.
- Test: at normal speed, every pair can be read through twice.

## Style
- Use one font family that covers both scripts (Noto Sans CJK includes Latin), so no glyphs go missing ([[fonts-for-video]]).
- On busy backgrounds, put both lines in one backing box so they read as a unit.
- Two lines take more height on vertical video; keep the whole block in the safe area ([[safe-zones]]) and off the mouth.

## Translation
- Translate the meaning, not word for word; keep names, brands and terms consistent across the video, and leave untranslated whatever the user wants kept.
- Double-check numbers, units and currencies.
- Always have the user, or someone who knows the language, check a machine translation.

## Common mistakes
- Two lines per language, four on screen.
- Both languages the same size, with no lead.
- The languages swapping places partway through.
- The translation appearing later than the original, or lingering long after it.

## In 开拍
- `captions: "auto"` only covers the spoken language. Write the other language yourself: take each sentence's start and end from `transcribe`, translate line by line, and pass `captions` by hand: `[{"start": 3.2, "end": 5.6, "text": "This shop has been here 30 years\n这家店开了三十年"}]`, where `\n` puts the second language on its own line.
- For bilingual subtitles use `caption_style: "plain"` or `"box"`, with `caption_size: "s"` on vertical and `"m"` on horizontal. Don't use `karaoke` or `typewriter`: they time both lines word by word as one sentence. At size `s` on vertical, an English line fits about 33 characters; longer lines wrap onto a second line automatically, so condense the English first.
- Both lines inside captions are the same size (captions have one size). To size them differently, split them into two layers: the lower line (the second language) goes in the captions with `caption_size: "s"` (about 4.6% of the frame's short side); the upper line (the main language) becomes one text overlay per sentence with `style: "caption"` (5.8%), `fade: 0`, and the same `start` and `dur` as that sentence, placed with `x` and `y` just above the captions (`y` about 0.68 with `lower` captions on vertical). When the spoken language is the second language, the lower line can simply be `captions: "auto"`.
- For a foreign audience you can also dub the translation with `ai_voice` (it speaks ten languages including Chinese, English, Japanese and Korean) and caption only that language. Caption looks: [[caption-styles]]; hierarchy: [[typography-hierarchy]]; how long text stays: [[text-timing-readability]].
