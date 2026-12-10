---
id: xiaohongshu
title: 小红书
title_en: Xiaohongshu
topic: platform
tags: [小红书, 封面, 搜索]
sources: [JuneYaooo/social-account-doctor, trustfuture/simon-skills]
---
小红书是「先搜再看」的社区：很多人带着问题来搜（「通勤穿搭」「新手剪辑软件」），一篇笔记靠搜索能被持续找到很久。所以封面和标题决定点不点，**收藏和评论**比点赞更能说明内容有没有用。用户把这里当成朋友的推荐，不是广告位。

## 什么时候看这篇
做小红书的视频笔记或图文笔记时；一个选题该拍成视频还是做成图文，也看这里。

## 图文还是视频
- **图文**（多张 3:4 图）：清单、步骤、对比、资源合集——大家会存起来照着做。
- **视频**：过程、变化、氛围、vlog、口播观点——要动起来才看得明白的东西。
- 一个项目可以两样都出：视频之外，把关键几帧做成 3~6 张图文。

## 怎么做
1. **封面 3:4**：一个主体加大字，大字占封面 1/4 以上（经验值），高对比（深底亮字、黑黄、红白），写出人群或数字。全账号用同一套封面版式（见 [[covers-and-thumbnails]]）。
2. **标题不超过 20 字**（2026 年的情况）：核心搜索词放在前 10 个字里，再加一个数字、人群或情绪词。例：「通勤穿搭｜小个子 3 套不重样」，而不是「今天分享一个超好看的搭配」。
3. **正文**：第一句就给痛点或结论；核心词自然出现两三次，不堆砌；结尾抛一个能回答的问题，引出评论。
4. **话题**：5 个左右——1 个大词、2 个细分词、1 个人群词、1 个时效词（经验做法，见 [[titles-tags-seo]]）。
5. **视频**：竖屏 9:16 最常见；前 5 秒的画面要兑现封面上的承诺（见 [[hook-first-3-seconds]]）；节奏可以比抖音松一点，但不能拖。
6. **口吻**：第一人称，像跟朋友说话，好的坏的都讲；官方腔、硬广腔会被直接划走。

## 数据怎么看
经验值（平台没有公布）：收藏 / 点赞低于 0.3，说明没有「留着用」的价值；评论很少，说明没给人开口的理由；搜索流量占比低，就回头查关键词（见 [[metrics-that-matter]]）。

## 常见错误
- 封面字小、同色系、没有人群和数字，缩略图里看不清。
- 标题和封面说同一句话，浪费一个位置。
- 正文、评论区、主页留微信号或二维码；夸大功效、医疗说法（见 [[platform-rules]]）。
- 收了钱的种草没有走品牌合作报备。

## 在开拍里
- 视频剪辑单用 `aspect: "9:16"`。竖屏帧当 3:4 封面时上下各被裁掉约 1/8，大字和主体放在画面中间。
- 封面底图用 `ai_image` 出 `aspect_ratio: "3:4"`，图里不放字（模型常写错字，见 [[no-text-in-generations]]）；大字在剪辑单里用一个片段的 `text` + `text_style: "title"` 做出来，再用 `works_update` 的 `cover` 指到那一秒。
- 要发图文版，同样用 `ai_image` 出 3:4 的图，字另外加。

<!-- en -->
Xiaohongshu (RED) is a search-first community: people arrive with a question ("work outfits for short women", "video editor for beginners"), and a good note keeps being found through search for a long time. The cover and title decide whether anyone taps; **saves and comments** say more about whether the content is useful than likes do. Users treat it as recommendations from friends, not as ad space.

## When to use this
Making a video note or an image note for Xiaohongshu, or deciding whether a topic should be a video or a carousel.

## Image note or video
- **Image note** (several 3:4 pictures): lists, steps, comparisons, resource roundups, things people save and follow later.
- **Video**: processes, transformations, mood, vlogs, talking-head opinions, anything that only makes sense in motion.
- One project can do both: the video, plus 3–6 key frames turned into an image note.

## How
1. **3:4 cover**: one subject plus big text covering at least a quarter of the cover (a rule of thumb), high contrast (light on dark, black and yellow, red and white), naming the audience or a number. Use one cover layout across the whole account (see [[covers-and-thumbnails]]).
2. **Title of 20 characters or fewer** (as of 2026): the core search term inside the first 10 characters, plus a number, an audience or an emotion. "Work outfits | 3 looks for petite girls", not "Sharing a super cute outfit today".
3. **Body text**: the first sentence states the pain or the conclusion; the core term appears naturally two or three times, never stuffed; end with a question people can actually answer, to draw comments.
4. **Topics**: about five: one broad, two niche, one audience, one timely (a common practice; see [[titles-tags-seo]]).
5. **Video**: 9:16 vertical is most common; the first 5 seconds must deliver what the cover promised (see [[hook-first-3-seconds]]); the pace can be a little looser than Douyin, never slow.
6. **Voice**: first person, like talking to a friend, the good and the bad; corporate or hard-sell tones get swiped away.

## Reading the numbers
Rules of thumb (the platform publishes none): saves below 0.3× likes means nothing worth keeping; few comments means no reason to speak up; a low share of search traffic means check the keywords again (see [[metrics-that-matter]]).

## Common mistakes
- Small text, one-colour covers, no audience or number: unreadable as a thumbnail.
- Title and cover saying the same sentence, wasting one of the two slots.
- WeChat IDs or QR codes in the body, comments or profile; exaggerated or medical claims (see [[platform-rules]]).
- Paid product recommendations not registered as brand collaborations.

## In 开拍
- Cut the video with `aspect: "9:16"`. When a vertical frame becomes a 3:4 cover, about an eighth is cropped off the top and the bottom: keep the text and subject in the middle.
- Make cover backgrounds with `ai_image` at `aspect_ratio: "3:4"` and no text in the image (models garble text; see [[no-text-in-generations]]). Put the big words in the cut as a segment with `text` and `text_style: "title"`, then point `works_update`'s `cover` at that second.
- For an image note, generate 3:4 pictures with `ai_image` the same way and add the words separately.
