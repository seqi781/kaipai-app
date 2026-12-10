---
id: bilibili
title: B 站
title_en: Bilibili
topic: platform
tags: [B站, 横屏, 弹幕]
sources: [JuneYaooo/social-account-doctor]
---
B 站是横屏、偏长、看重社区的平台：观众愿意看 10 分钟，但要觉得「值」。最有分量的反馈是**三连**（点赞、投币、收藏）——投币要掏观众每天有限的硬币，最能说明内容好。弹幕让观众边看边说话，这是别的平台没有的。

## 什么时候看这篇
做知识讲解、测评、教程、vlog、剪辑作品、AI 短片的横屏版时。B 站也有竖屏短视频的入口，但主场还是横屏。

## 格式（2026 年的情况）
- 16:9 横屏，1920×1080 起；封面也是横版，按 16:9 做，大字在缩略图里要读得清。
- 时长经验：快剪、vlog 3~8 分钟；知识、测评 8~20 分钟。不到 3 分钟显得没料；30 分钟以上要很强的结构才留得住（见 [[length-by-platform]]）。
- 标题上限 80 字，但首页卡片只露出前一两行，要点放前面；简介里写分段时间戳，标签写满相关的词。

## 怎么做
1. **开头**：前 5 秒仍然要有钩子，B 站观众只是比抖音多一点耐心。固定的片头不超过 3 秒，放在钩子之后（见 [[hook-first-3-seconds]]、[[title-sequences]]）。
2. **结构**：长片按章节走，每章第一句说清这一章讲什么；章节在简介里写时间戳，从 00:00 开始（见 [[sequence-structure]]）。
3. **给弹幕留位置**：笑点、反转、「前方高能」之后停半秒到一秒；偶尔向观众抛个问题。弹幕默认从画面上方滚过，重要的字放下半部。
4. **标题口吻**：像 UP 主说话——「我把 XX 跑通了」「XX 完整教程」「真没想到 XX」，不要抖音知识腔「3 个技巧让你……」。
5. **结尾**：自然地请三连，别一开头就要。
6. **音乐**：B 站有版权识别，只用有权用的音乐。

## 数据怎么看
经验值（非官方）：三连率（点赞 + 投币 + 收藏，除以播放）3% 以下偏低，8%~10% 以上算好。投币少说明不够「值」，收藏少说明没有回头再看的价值（见 [[metrics-that-matter]]）。

## 常见错误
- 把竖屏抖音视频直接搬过来，两边大黑边。
- 开头 10 秒 Logo 动画，加上长长的自我介绍。
- 章节标题写「第一部分」「第二部分」，不说内容。

## 在开拍里
- 剪辑单 `aspect: "16:9"`；章节之间放 `chapter-card` 动效模板（2.5~4 秒），整片用一个主题（见 [[remotion-templates-and-themes]]）。
- 字幕 `caption_pos: "bottom"`，正好让开上方的弹幕。
- 用 `works_update` 把横屏版归到 `group: "B站版"`，和竖屏版放在一起。

<!-- en -->
Bilibili is horizontal, longer and community-minded: viewers will watch ten minutes, but only if it feels worth it. The feedback that counts most is the **triple** (like, coin, favourite): a coin costs the viewer one of the few they get each day, so coins are the strongest sign the content is good. Danmaku, comments that fly across the picture while people watch, exist nowhere else.

## When to use this
Making the horizontal version of an explainer, review, tutorial, vlog, edit or AI short film. Bilibili has a vertical short-video feed too, but horizontal is home ground.

## Format (as of 2026)
- 16:9 horizontal from 1920×1080; the cover is horizontal too, made at 16:9, with big text that reads as a thumbnail.
- Length rules of thumb: fast edits and vlogs 3–8 min; explainers and reviews 8–20 min. Under 3 minutes feels thin; past 30 minutes needs very strong structure (see [[length-by-platform]]).
- Titles can run to 80 characters, but home-feed cards show only the first line or two: lead with the point. Put timestamps for each section in the description and fill the tags with relevant words.

## How
1. **Opening**: you still need a hook in the first 5 seconds; Bilibili viewers are only a little more patient than Douyin's. A fixed channel intro stays under 3 seconds and comes after the hook (see [[hook-first-3-seconds]], [[title-sequences]]).
2. **Structure**: long videos run in chapters, each opening with one sentence on what it covers; list them as timestamps in the description starting at 00:00 (see [[sequence-structure]]).
3. **Leave room for danmaku**: pause half a second to a second after a joke, a twist or a big moment; now and then ask the viewers something. Danmaku scroll across the top of the frame by default, so keep important text in the lower half.
4. **Title voice**: sound like a creator talking ("I finally got X working", "The complete X tutorial", "Didn't expect X"), not Douyin's "3 tricks that will…".
5. **Ending**: ask for the triple naturally at the end, not at the start.
6. **Music**: Bilibili detects copyrighted music; use only music you have the rights to.

## Reading the numbers
Rules of thumb (not official): a triple rate ((likes + coins + favourites) ÷ views) under 3% is low; 8–10% and up is good. Few coins means it didn't feel worth it; few favourites means nothing to come back to (see [[metrics-that-matter]]).

## Common mistakes
- Uploading the vertical Douyin cut as is, with wide black bars on both sides.
- A ten-second logo animation followed by a long self-introduction.
- Chapter titles like "Part 1" and "Part 2" that say nothing about the content.

## In 开拍
- Cut with `aspect: "16:9"`; put the `chapter-card` motion template (2.5–4 s) between chapters, with one theme for the whole video (see [[remotion-templates-and-themes]]).
- Captions at `caption_pos: "bottom"`, out of the danmaku's way at the top.
- `works_update` puts the horizontal cut in `group: "Bilibili version"`, next to the vertical one.
