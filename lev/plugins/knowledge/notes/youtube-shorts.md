---
id: youtube-shorts
title: YouTube Shorts
title_en: YouTube Shorts
topic: platform
tags: [YouTube, Shorts, 循环]
sources: [vyralcontent/content-skills, AgriciDaniel/claude-youtube]
---
Shorts 是 YouTube 里单独的竖屏信息流，有自己的一套推荐：一条 Short 好不好，先看观众有没有在开头划走（「观看 vs 划走」，Viewed vs Swiped Away），再看平均观看比例。频道大小对单条 Short 帮助不大，每条都要自己过关。

## 什么时候看这篇
做 YouTube 的竖屏短片，或者想用短片给长视频引流时。

## 格式（2026 年的情况）
- 竖屏或方形，最长 3 分钟；16:9 横屏不会进 Shorts 信息流。
- 信息流里自动播放，缩略图作用很小，首帧就是门面。
- 标题大约只露出前 40 个字符：4~6 个词，关键词放前面。
- 2025 年起，每次开始播放和每次重播都算一次「观看」；看真实表现、算分成要看「有效观看」（Engaged Views）。

## 怎么做
1. **时长**：多数题材 30~45 秒最好（经验）；15 秒以下即使看完，总观看时长也太少；拉到 3 分钟要有理由（见 [[length-by-platform]]）。
2. **前 3 秒**：第一帧就要有内容，第一句说出具体的好处——划不划走全在这里（见 [[hook-first-3-seconds]]）。
3. **5~8 秒处**：来一次转折或抬高赌注，把人带进中段。
4. **结尾接回开头**：平均观看比例超过 100% 说明观众在循环看，这是很强的信号（见 [[loop-endings]]）。
5. **接长视频**：Shorts 和长视频的推荐是分开的，两边观众重叠不大，要主动搭桥——片中一句「完整版在我频道」、给 Short 关联相关视频、置顶评论放链接。喊「去看完整版」比喊「订阅」管用（见 [[youtube-long-form]]）。
6. **音乐**：用了授权音乐，这条 Short 的分成会分出去一部分；原声或自己的音乐全归自己。

## 数据怎么看
创作者的经验值（非官方）：「观看 vs 划走」低于 60% 先换开头，70%~90% 的容易起量。看留存曲线：前 3 秒就断崖是开头的问题，后面的断崖是回报来得太晚（见 [[metrics-that-matter]]、[[retention-curve]]）。

## 常见错误
- 带着 TikTok 或剪映的水印上传，会被压流量。
- 字幕放在最上面或最下面被界面挡住（大约上 20%、下 25% 是界面区，见 [[safe-zones]]）。
- 横屏加黑边上传，被当成普通视频。

## 在开拍里
- `aspect: "9:16"`（或 `"1:1"`），最后一帧和第一帧接得上（见 [[loop-endings]]）。
- 从长视频切 Short：挑一个能单独成立的「原来如此」时刻，保留钩子和回报，用 `works_update` 归到 `group: "Shorts"`。

<!-- en -->
Shorts is YouTube's separate vertical feed with its own recommendations. Whether a Short works depends first on whether viewers swipe it away at the start ("Viewed vs Swiped Away"), then on the average percentage viewed. Channel size does little for a single Short: each one is judged on its own.

## When to use this
Making vertical shorts for YouTube, or using shorts to send viewers to long videos.

## Format (as of 2026)
- Vertical or square, up to 3 minutes; a 16:9 horizontal upload never enters the Shorts feed.
- The feed autoplays, so the thumbnail barely matters: the first frame is the storefront.
- Only about the first 40 characters of the title show: 4–6 words, keyword first.
- Since 2025 every start and every replay counts as a "view"; for real performance and revenue, read Engaged Views.

## How
1. **Length**: 30–45 s suits most topics (a rule of thumb); under 15 s even a full watch adds too little watch time; going to 3 minutes needs a reason (see [[length-by-platform]]).
2. **First 3 seconds**: something on screen from frame one and a first line that names a specific payoff; this is the whole swipe decision (see [[hook-first-3-seconds]]).
3. **Around 5–8 s**: a turn or a raise in stakes to carry people into the middle.
4. **End where it began**: an average percentage viewed above 100% means people are looping it, a strong signal (see [[loop-endings]]).
5. **Bridge to long form**: Shorts and long videos are recommended separately and their audiences overlap little, so build the bridge on purpose: a line in the video ("full version on my channel"), the related-video link on the Short, a pinned comment with the link. "Watch the full video" outperforms "subscribe" (see [[youtube-long-form]]).
6. **Music**: a licensed track takes a share of the Short's revenue; original sound or your own music keeps all of it.

## Reading the numbers
Creator rules of thumb (not official): under 60% viewed vs swiped away, change the opening first; 70–90% tends to break out. On the retention curve, a cliff in the first 3 seconds is the opening; a later cliff means the payoff came too late (see [[metrics-that-matter]], [[retention-curve]]).

## Common mistakes
- Uploading with a TikTok or CapCut watermark, which gets suppressed.
- Captions at the very top or bottom, under the interface (roughly the top 20% and bottom 25%; see [[safe-zones]]).
- A horizontal video with black bars, treated as a regular upload.

## In 开拍
- `aspect: "9:16"` (or `"1:1"`), with the last frame flowing into the first (see [[loop-endings]]).
- Cutting a Short from a long video: pick one "aha" moment that stands on its own, keep its hook and payoff, and file it with `works_update` under `group: "Shorts"`.
