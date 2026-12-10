---
id: titles-tags-seo
title: 标题标签与搜索
title_en: Titles, tags and search
topic: platform
tags: [标题, 话题标签, 搜索]
sources: [trustfuture/simon-skills, AgriciDaniel/claude-youtube, Jakeschincariol/youtube-agent-skill, JuneYaooo/social-account-doctor, vyralcontent/content-skills]
---
标题、话题和简介要同时写给两个读者：刷到的人（点不点）和搜索（找不找得到）。小红书、抖音、B 站、YouTube 的搜索量都很大，一条被搜到的视频能持续带来流量很久。现在的平台还会读口播转写和画面上的字（2026 年的情况），所以关键词不只写在标题里。

## 标题怎么写
1. **先找搜索词**：目标观众会搜什么？看平台搜索框的下拉联想、「相关搜索」、同类爆款的标题。核心词放最前面——小红书前 10 个字，YouTube 前 40 个字符左右（手机上只露出这么多）。
2. **一个具体的承诺**：数字、人群、时间、结果，比形容词有力。「新手 3 天学会剪辑」好过「超实用剪辑教程」（见 [[specificity]]）。
3. **按平台换口吻**：抖音直接有冲击，B 站像 UP 主聊天，小红书像朋友分享，视频号口语化，YouTube 好处清楚（见 [[title-and-cover-copy]]）。
4. **不说视频里没有的**：标题党点击高、留存低，会被平台识别后压下去。可以留悬念，但答案必须在片里（见 [[curiosity-gap]]）。
5. **多写几个再挑**：一次写 10 个，留 2 个，和封面搭着看，避免两边说同一句话（见 [[covers-and-thumbnails]]）。

## 长度参考（2026 年的情况，以发布页为准）
| 平台 | 标题 |
|---|---|
| 小红书 | 不超过 20 字 |
| 抖音、视频号 | 30 字左右为宜 |
| B 站 | 上限 80 字，卡片只露出前一两行 |
| YouTube | 上限 100 字符，手机上约显示 40~50 个 |
| TikTok、Reels | 说明文字的前 100~150 个字符最重要 |

## 话题和标签
- 小红书 5 个左右：1 个大词、2 个细分词、1 个人群词、1 个时效词（经验，见 [[xiaohongshu]]）。
- 抖音、TikTok、Reels：3~5 个具体的话题，比 20 个泛泛的好（见 [[tiktok]]）。
- YouTube：话题标签 3~5 个，超过 15 个会全部失效；后台的「标签」作用已经很小，只对拼写变体有点用。
- B 站：标签写满相关的词。

## 简介
前一两行写清这条讲什么，带上关键词；长视频写章节时间戳；需要时注明素材来源和授权署名。置顶评论可以放来源说明和结尾抛出的问题。

## 常见错误
- 堆砌关键词，读起来像机器写的；蹭和内容无关的热门话题。
- 用「最」「第一」「100% 有效」这类绝对化用语，或者留联系方式导流（见 [[platform-rules]]）。
- 所有平台用同一个标题。

## 在开拍里
- `cut_export` 之后要写发布文案：标题、一小段简介、几个话题，存成 `output/` 里和视频同名的 `.md`。每个平台版本各写一份，按上面的长度和口吻。
- 剪辑单的 `title` 决定导出的文件名；`captions: "auto"` 会把口播里说出的关键词也放上屏幕。

<!-- en -->
Titles, hashtags and descriptions have two readers at once: the person scrolling (do they tap?) and search (can they find it?). Xiaohongshu, Douyin, Bilibili and YouTube all get heavy search traffic, and a video that ranks keeps bringing viewers for a long time. Platforms now also read the voice-over transcript and the words on screen (as of 2026), so keywords don't live only in the title.

## Writing the title
1. **Find the search words first**: what would the target viewer type? Look at the search box's suggestions, "related searches" and the titles of hits in the niche. Put the core term first: within the first 10 characters on Xiaohongshu, the first 40 or so on YouTube (all a phone shows).
2. **One specific promise**: a number, an audience, a time, a result beats an adjective. "Learn to edit in 3 days as a beginner" beats "super useful editing tutorial" (see [[specificity]]).
3. **Match each platform's voice**: punchy on Douyin, a creator chatting on Bilibili, a friend sharing on Xiaohongshu, conversational on WeChat Channels, a clear benefit on YouTube (see [[title-and-cover-copy]]).
4. **Never promise what isn't there**: clickbait gets high clicks and low retention, and platforms learn to hold it back. Leave a question open, but the answer must be in the video (see [[curiosity-gap]]).
5. **Write several, then choose**: write ten, keep two, and judge them next to the cover so the two never say the same sentence (see [[covers-and-thumbnails]]).

## Length guide (as of 2026; check the upload page)
| Platform | Title |
|---|---|
| Xiaohongshu | 20 characters or fewer |
| Douyin, WeChat Channels | about 30 characters works best |
| Bilibili | up to 80 characters; cards show only the first line or two |
| YouTube | up to 100 characters; phones show about 40–50 |
| TikTok, Reels | the first 100–150 characters of the caption matter most |

## Hashtags and tags
- Xiaohongshu: about five: one broad, two niche, one audience, one timely (a rule of thumb; see [[xiaohongshu]]).
- Douyin, TikTok, Reels: 3–5 specific hashtags beat twenty broad ones (see [[tiktok]]).
- YouTube: 3–5 hashtags; more than 15 and all of them are ignored. The "tags" field barely matters now, except for misspellings.
- Bilibili: fill the tags with relevant words.

## Description
The first line or two says what the video is about, with the keywords; long videos list chapter timestamps; credit sources and licences where needed. A pinned comment can hold the source note and the question the video ends on.

## Common mistakes
- Keyword stuffing that reads like a machine wrote it; riding trending hashtags unrelated to the video.
- Absolute claims like "best", "No. 1", "100% effective", or contact details that pull viewers off the platform (see [[platform-rules]]).
- One title for every platform.

## In 开拍
- After `cut_export`, write the publishing copy (a title, a short description, a few hashtags) into `output/` as a `.md` file with the same name as the video. Write one for each platform version, following the lengths and voices above.
- The cut's `title` names the exported file; `captions: "auto"` also puts the keywords said in the voice-over on screen.
