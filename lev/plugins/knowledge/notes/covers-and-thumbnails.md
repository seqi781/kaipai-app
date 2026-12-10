---
id: covers-and-thumbnails
title: 封面
title_en: Covers and thumbnails
topic: platform
tags: [封面, 缩略图, 点击率]
sources: [AgriciDaniel/claude-youtube, JuneYaooo/social-account-doctor, trustfuture/simon-skills, Jakeschincariol/youtube-agent-skill]
---
封面决定别人点不点。在小红书、B 站、YouTube 长视频上，观众是先看到一墙缩略图再选的，一秒不到就决定了；在抖音、TikTok、Shorts 的信息流里，首帧就是封面，主页和搜索结果里才显示你设的封面图。封面是一张广告，承诺要和内容对得上。

## 一张好封面
1. **一个焦点**：一张有明确表情的脸，或者一个结果、一个产品——只放一个。背景干净，留 30%~40% 的空白（经验值）。
2. **字少、字大**：3~5 个词，中文 10 个字以内；粗字体，高对比（深底亮字、黑黄、红白），加描边或阴影保证在任何背景上都读得清（见 [[typography-hierarchy]]）。
3. **和标题分工**：封面给画面和情绪，标题给信息，两边不说同一句话（见 [[title-and-cover-copy]]、[[titles-tags-seo]]）。
4. **缩小了看**：把封面缩到 240~320 像素宽，还能看清主体和字，才算合格。
5. **一个系列一个模板**：同样的字体、颜色、位置，观众在一墙缩略图里一眼认出你（见 [[brand-kit]]）。

## 常用版式（经验总结）
| 版式 | 适合 |
|---|---|
| 大字报 | 观点、清单、知识 |
| 前后对比（左右或上下分屏） | 改造、教程、效果 |
| 人脸 + 情绪 | 口播、故事、反应 |
| 产品特写 | 测评、开箱、种草 |
| 表格 / 清单 | 合集、对比、攻略 |

## 各平台比例（2026 年的情况，以发布页为准）
- 抖音：信息流看首帧；发布时可以另设 3:4 竖封面和 4:3 横封面。
- 小红书：3:4 竖封面，字占画面四分之一以上（见 [[xiaohongshu]]）。
- B 站：横版，按 16:9 做；发布页可能还要裁一个 4:3 的版本，关键内容放中间。
- YouTube 长视频：16:9，至少 1280×720，建议 1920×1080；右下角会盖上时长，别放东西（见 [[youtube-long-form]]）。
- Instagram Reels：主页网格裁成 3:4，主体放中间。
- 视频号：在聊天和朋友圈里是一张小卡片，字放正中。

## 常见错误
- 字太多、太小，或者和背景同色。
- 封面承诺的东西视频里没有：点击高、留存低，会被平台压下去。
- 伪造产品、票据、证书、金额；写实的 AI 合成封面要标明是概念图（见 [[platform-rules]]）。
- 每期换一种风格，主页一片杂乱。

## 在开拍里
- 用视频里的一帧：`works_update(video, cover=秒数)`，指到主体最清楚、大字最显眼的那一秒。
- 做设计过的封面：`ai_image` 按平台比例出一张不带字的底图（`aspect_ratio: "3:4"` 或 `"16:9"`，模型写的字常出错，见 [[no-text-in-generations]]），字用 `remotion_still` 套 `title` 模板渲染出 PNG 先看效果；或者在剪辑单开头放一个带 `text`、`text_style: "title"` 的片段，再把 `cover` 指到那一秒。

<!-- en -->
The cover decides whether anyone clicks. On Xiaohongshu, Bilibili and YouTube long form, viewers see a wall of thumbnails and pick in under a second; in the Douyin, TikTok and Shorts feeds the first frame is the cover, and the cover image you set shows on your profile and in search. A cover is an ad, and its promise has to match the video.

## A good cover
1. **One focal point**: one face with a clear emotion, or one result, one product. Only one. A clean background with 30–40% empty space (a rule of thumb).
2. **Few, big words**: 3–5 words, under 10 Chinese characters; a bold font, high contrast (light on dark, black and yellow, red and white), with an outline or shadow so it reads on any background (see [[typography-hierarchy]]).
3. **Share the work with the title**: the cover carries the image and the emotion, the title the information; they never say the same sentence (see [[title-and-cover-copy]], [[titles-tags-seo]]).
4. **Check it small**: shrink the cover to 240–320 pixels wide; if the subject and words are still clear, it passes.
5. **One template per series**: the same font, colours and layout, so viewers spot you in a wall of thumbnails (see [[brand-kit]]).

## Common layouts (from practice)
| Layout | Suits |
|---|---|
| Big text | opinions, lists, knowledge |
| Before and after (split side by side or top and bottom) | makeovers, tutorials, results |
| Face plus emotion | talking heads, stories, reactions |
| Product close-up | reviews, unboxings, recommendations |
| Table or list | roundups, comparisons, guides |

## Ratios by platform (as of 2026; check the upload page)
- Douyin: the feed shows the first frame; the upload page lets you set a 3:4 vertical and a 4:3 horizontal cover.
- Xiaohongshu: a 3:4 vertical cover, with text covering more than a quarter of it (see [[xiaohongshu]]).
- Bilibili: horizontal, made at 16:9; the upload page may also ask for a 4:3 crop, so keep the key content central.
- YouTube long form: 16:9, at least 1280×720, 1920×1080 recommended; the duration badge covers the bottom-right corner, so keep it empty (see [[youtube-long-form]]).
- Instagram Reels: the profile grid crops to 3:4; keep the subject central.
- WeChat Channels: a small card in chats and Moments; put the text dead centre.

## Common mistakes
- Too many words, too small, or the same colour as the background.
- A cover promising something the video doesn't have: high clicks, low retention, and the platform holds it back.
- Faked products, receipts, certificates or amounts; a realistic AI-made cover should say it's a concept image (see [[platform-rules]]).
- A different style every episode, leaving the profile a mess.

## In 开拍
- Use a frame from the video: `works_update(video, cover=<second>)`, pointing at the second where the subject is clearest and the big text stands out.
- For a designed cover: generate a text-free background with `ai_image` at the platform's ratio (`aspect_ratio: "3:4"` or `"16:9"`; models garble lettering, see [[no-text-in-generations]]), and render the words with `remotion_still` using the `title` template to check them as a PNG; or open the cut with a segment carrying `text` and `text_style: "title"` and point `cover` at that second.
