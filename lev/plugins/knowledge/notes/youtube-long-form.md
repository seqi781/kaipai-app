---
id: youtube-long-form
title: YouTube 长视频
title_en: YouTube long form
topic: platform
tags: [YouTube, 留存, 缩略图]
sources: [AgriciDaniel/claude-youtube, Jakeschincariol/youtube-agent-skill, digitalsamba/agent-video-toolkit]
---
YouTube 长视频靠两件事走远：**有人点**（缩略图加标题的点击率）和**点了看得久**（平均观看时长和留存）。只有点击、没有留存，是标题党，会被压下去；内容好但没人点，再好也没人知道。它同时是搜索引擎，好的教程、测评能被搜好几年。

## 什么时候看这篇
做横屏教程、讲解、测评、纪录、长 vlog 时。竖屏短片看 [[youtube-shorts]]。

## 格式（2026 年的情况）
- 16:9，1080p 起。缩略图 16:9，至少 1280×720，建议 1920×1080。
- 标题上限 100 字符，但手机上大约只露出前 40~50 个字符，电脑上 60~70 个：关键信息放最前面。
- 简介上限 5000 字符，折叠前只看得到前 150~200 个，关键词和一句话总结放这里。
- 章节：从 00:00 开始，至少 3 段，每段不短于 10 秒，才会在进度条上显示。
- 片中广告要 8 分钟以上的视频才能插；片尾画面（End screen）放在最后 5~20 秒。

## 怎么做
1. **先定包装再拍**：先写 10 个标题，留 2 个；缩略图上的字不超过 3~5 个词，不和标题重复——两者合起来讲一件事。数字、名字、日期比形容词有力（见 [[covers-and-thumbnails]]、[[titles-tags-seo]]）。
2. **前 30 秒**：0~5 秒抓人（先给结果或最强的画面），5~15 秒说清承诺（看完能得到什么），15~30 秒给出赌注或证据（为什么值得看下去）。不要片头动画、不要「开始之前先订阅」（见 [[hook-first-3-seconds]]）。
3. **中段**：经验做法是大约每 30 秒有一次变化——换画面、上图表、抛问题、换景别，压住留存曲线的缓慢下滑（见 [[pattern-interrupts]]、[[retention-curve]]）。
4. **章节**：每章用 3~5 个词写这一段的承诺，而不是「第二部分」（见 [[sequence-structure]]）。
5. **把关键词说出来**：YouTube 会转写口播，说出来的词也帮助搜索。
6. **结尾**：回报一给完就收，片尾画面只推一个下一条视频（见 [[end-cards]]）。

## 数据怎么看
- 高曝光、低点击：包装的问题，换缩略图或标题。点击率 4%~8% 算健康（经验值，曝光越广越低）。
- 高点击、低时长：内容没兑现承诺，标题党。
- 低曝光、高点击：题材太窄，或者还在小范围测试。
- 留存曲线三种病：**开头漏**（前 30 秒流失超过约 25%）、**断崖**（某一点陡降，回去看那一秒）、**缓坡**（一路慢慢掉，要剪得更紧）。一次只修最大的那个漏洞（见 [[metrics-that-matter]]）。
- 「测试与比较」可以同时测最多 3 张缩略图，按观看时长份额判输赢。

## 常见错误
- 30 秒的片头和自我介绍；缩略图上的字和标题一字不差。
- 写实的 AI 人物、克隆声音没有勾选「经过修改或合成的内容」（见 [[platform-rules]]）。

## 在开拍里
- 剪辑单 `aspect: "16:9"`；章节之间用 `chapter-card`，片尾用 `ending`。
- 缩略图底图用 `ai_image` 出 `aspect_ratio: "16:9"`、不带字；大字用 `remotion_still` 渲染一张 PNG 先看效果。导出的成片用 `works_update` 归到 `group: "YouTube 版"`。

<!-- en -->
A long YouTube video travels on two things: **people clicking** (the click-through rate of thumbnail plus title) and **people staying** (average view duration and retention). Clicks without watch time is clickbait and gets held back; a great video nobody clicks goes nowhere. YouTube is also a search engine: a good tutorial or review can be found for years.

## When to use this
Making horizontal tutorials, explainers, reviews, documentaries or long vlogs. For vertical shorts see [[youtube-shorts]].

## Format (as of 2026)
- 16:9 from 1080p. Thumbnails are 16:9, at least 1280×720, 1920×1080 recommended.
- Titles can be 100 characters, but phones show only about the first 40–50 and desktops 60–70: put the key information first.
- Descriptions can be 5,000 characters, but only the first 150–200 show before "more": put the keywords and a one-line summary there.
- Chapters show on the progress bar only if they start at 00:00, number at least three and each last at least 10 seconds.
- Mid-roll ads need a video of 8 minutes or more; end screens go in the last 5–20 seconds.

## How
1. **Package before you shoot**: write ten titles and keep two. The thumbnail carries 3–5 words at most and never repeats the title; together they tell one story. A number, a name or a date beats an adjective (see [[covers-and-thumbnails]], [[titles-tags-seo]]).
2. **First 30 seconds**: 0–5 s grabs (the result or the strongest image first), 5–15 s states the promise (what you'll get by the end), 15–30 s raises the stakes or shows proof (why it's worth staying). No intro animation, no "before we start, subscribe" (see [[hook-first-3-seconds]]).
3. **Middle**: a common rule of thumb is a change about every 30 seconds (a new picture, a graphic, a question, a new shot size) to hold up the slow slide of the retention curve (see [[pattern-interrupts]], [[retention-curve]]).
4. **Chapters**: name each in 3–5 words as the promise of that section, not "Part 2" (see [[sequence-structure]]).
5. **Say the keywords**: YouTube transcribes the voice-over, and spoken words help search too.
6. **Ending**: wrap up as soon as the payoff lands; the end screen points to one next video (see [[end-cards]]).

## Reading the numbers
- High impressions, low CTR: packaging; change the thumbnail or title. A CTR of 4–8% is healthy (a rule of thumb; it falls as reach widens).
- High CTR, short watch time: the video didn't keep the title's promise; that's clickbait.
- Low impressions, high CTR: the topic is narrow, or it's still being tested on a small audience.
- Three retention problems: a **hook leak** (losing more than about 25% in the first 30 seconds), a **cliff** (one steep drop; go and watch that second), a **slide** (a steady bleed; cut tighter). Fix only the biggest leak at a time (see [[metrics-that-matter]]).
- Test & Compare runs up to three thumbnails at once and picks the winner by share of watch time.

## Common mistakes
- A 30-second intro and self-introduction; thumbnail text that repeats the title word for word.
- Realistic AI people or cloned voices without ticking "altered or synthetic content" (see [[platform-rules]]).

## In 开拍
- Cut with `aspect: "16:9"`; use `chapter-card` between chapters and `ending` at the end.
- Make the thumbnail background with `ai_image` at `aspect_ratio: "16:9"` and no text; render the big words with `remotion_still` as a PNG to check them first. File the exported video with `works_update` under `group: "YouTube version"`.
