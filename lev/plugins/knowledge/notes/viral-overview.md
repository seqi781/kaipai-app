---
id: viral-overview
title: 爆款拆解总览
title_en: Breakdowns: overview
topic: viral
tags: [爆款拆解, 复刻, 总览]
sources: [JuneYaooo/rea-video, kelano86/reverse-video, raojiacui/prompt-lens, edenfunf/reelmimic]
---
开拍拆爆款，是为了学会它的做法，再用用户自己的内容做一条新的，而不是把它再发一遍。整个过程是一个循环：

1. **挑**：从对标账号里挑出明显跑赢的那几条（见 [[benchmark-accounts]]）。
2. **测**：开拍的拆解工具（`viral_breakdown`）下载视频，找出每个镜头和剪切点，测节奏、音乐节拍和响度，抽帧、转写口播。
3. **看**：智能体看每个镜头的帧，写下画面、动作、镜头和「怎么做的」。
4. **解释**：钩子、节奏、为什么火，都要有证据。
5. **记下来**：填进拆解模板，存进知识库。
6. **复刻**：保留结构和节奏，画面、声音、文字全部换成用户的，为每个镜头写新的提示词。
7. **对比**：把新片的数字和原片放在一起看，差得多的地方再改。

原片只用来分析，从不进剪辑单。

## 按顺序读
1. [[breakdown-method]]：拉片的步骤，先测数字、再看、最后才下判断。
2. [[breakdown-template]]：拆解笔记的固定格子和填写示例。
3. [[hook-analysis]]：开头逐层看、逐层打分。
4. [[pacing-analysis]]：镜头时长、剪切密度、卡点和响度怎么读。
5. [[why-it-works]]：爆款原因清单，找出承重的那一项。
6. [[reverse-prompting]]：把一个镜头写成提示词，再换成用户的内容。
7. [[remake-not-copy]]：可以借什么、不能拿什么，开拍怎么复刻。

从拆解到出片的完整流程见 [[remake-workflow]]；平台和数据见 [[platform-overview]]。

## 在开拍里
拆完用 `kb_save(topic="viral")` 存成笔记；下次做同类视频，先用 `kb_search` 找出以前的拆解。

<!-- en -->
开拍 breaks down viral videos to learn how they work and then make a new one from the user's own content, never to post them again. The process is a loop:

1. **Pick**: choose the clear outperformers from a benchmark account (see [[benchmark-accounts]]).
2. **Measure**: 开拍's breakdown tool (`viral_breakdown`) downloads the video, finds every shot and cut, measures pacing, music beats and loudness, takes frames and transcribes the speech.
3. **Look**: the agent looks at each shot's frames and writes down the picture, the action, the camera and how it was made.
4. **Explain**: the hook, the pacing and why it took off, each backed by evidence.
5. **Write it down**: fill in the breakdown template and save it to the knowledge base.
6. **Remake**: keep the structure and pacing, replace all footage, sound and words with the user's, and write a new prompt for each shot.
7. **Compare**: put the new video's numbers next to the original's and fix where they differ a lot.

The original is only analysed and never goes into the cut.

## Reading order
1. [[breakdown-method]]: the steps of a breakdown: numbers first, eyes second, opinions last.
2. [[breakdown-template]]: the fixed slots of a breakdown note, with a filled-in example.
3. [[hook-analysis]]: the opening, layer by layer, with a score for each.
4. [[pacing-analysis]]: how to read shot lengths, cut density, beat sync and loudness.
5. [[why-it-works]]: a checklist of why hits work, and finding the load-bearing item.
6. [[reverse-prompting]]: writing a shot down as a prompt, then switching in the user's content.
7. [[remake-not-copy]]: what's free to borrow, what isn't, and how 开拍 remakes.

For the whole process from breakdown to finished video see [[remake-workflow]]; for platforms and numbers see [[platform-overview]].

## In 开拍
Save each breakdown with `kb_save(topic="viral")`; the next time you make a similar video, look up earlier breakdowns with `kb_search` first.
