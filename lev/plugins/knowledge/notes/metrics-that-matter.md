---
id: metrics-that-matter
title: 看懂数据
title_en: Metrics that matter
topic: platform
tags: [数据分析, 完播率, 复盘]
sources: [JuneYaooo/social-account-doctor, AgriciDaniel/claude-youtube, Jakeschincariol/youtube-agent-skill, ScrapeCreators/social-media-research-skills, vyralcontent/content-skills]
---
后台数字很多，真正要看的是一条漏斗：**有没有人看到**（曝光）→ **点不点**（点击率，有封面墙的平台）→ **前几秒留不留**（3 秒、5 秒留存，或「观看 vs 划走」）→ **看多久**（完播、平均观看时长、留存曲线）→ **有没有动作**（评论、收藏、转发）→ **关不关注**。哪一层漏得最多，就修哪一层。

## 各平台最看重的
| 平台 | 先看 |
|---|---|
| 抖音、TikTok | 5 秒完播、完播率、复看、转发 |
| 小红书 | 封面点击率、收藏和点赞的比例、评论、搜索流量 |
| B 站 | 三连率（点赞 + 投币 + 收藏）、弹幕 |
| 视频号 | 转发、朋友点赞 |
| YouTube | 点击率 × 平均观看时长；Shorts 看「观看 vs 划走」 |
| Instagram Reels | 观看时长、点赞 / 触达、私信转发 / 触达 |

各平台的经验阈值见 [[douyin]]、[[xiaohongshu]]、[[bilibili]]。这些都是行业经验，平台没有公布硬标准（2026 年的情况）。

## 从症状找原因
| 症状 | 多半是 | 怎么改 |
|---|---|---|
| 曝光很少 | 没过第一轮测试；搬运、水印、违规被限 | 先查原创和规则，再改开头 |
| 曝光多、点击低 | 封面和标题 | 换封面、改标题（见 [[covers-and-thumbnails]]） |
| 点击高、开头就走 | 封面许的诺，首帧没兑现 | 首帧直接给结果（见 [[hook-first-3-seconds]]） |
| 中间某一秒断崖 | 那里拖了、跑题了、插了广告 | 回去看那一秒，剪掉或提前 |
| 一路缓慢下滑 | 整体节奏慢 | 剪紧，加变化（见 [[pacing-and-shot-length]]） |
| 看完了，没人评论 | 没给开口的理由 | 结尾抛一个好回答的问题 |
| 有赞没收藏 | 没有「留着用」的东西 | 加步骤、清单、资源 |
| 有播放，不涨粉 | 一次性的题材，看不出账号做什么 | 做系列，结尾说清下一期 |

留存曲线的读法见 [[retention-curve]]。

## 怎么比才准
1. **和自己的中位数比**：拿最近 20 条以上的中位数当基准，播放是中位数的 2~5 倍算明显跑赢，5 倍以上是爆款；少于 10 条，结论都不太可靠。
2. **分平台、分形式比**：口播和剧情、短的和长的，各算各的基准。
3. **等两三天再下结论**：刚发出的数据波动大，一条也说明不了什么。
4. **按顺序修**：先修完播，再修互动，最后修涨粉；一次只改一个地方，才知道是哪个改动起了作用（见 [[versions-and-ab]]）。

## 常见错误
- 只看播放量和点赞，不看留存和收藏。
- 拿别人的爆款数字和自己比，忽略粉丝量和赛道的差别。

## 在开拍里
- 用户把后台截图或数字发过来，按上面的漏斗逐层读，只指出漏得最多的一处和一个改法。
- 学到的东西用 `kb_save(topic="platform")` 存成笔记，下个项目先 `kb_search` 找出来用（见 [[retrospective]]）。

<!-- en -->
Analytics dashboards are full of numbers; the ones that matter form a funnel: **did anyone see it** (impressions) → **did they tap** (click-through rate, on platforms with a wall of covers) → **did they stay past the first seconds** (3- or 5-second retention, or "viewed vs swiped away") → **how long did they watch** (completion, average view duration, the retention curve) → **did they act** (comments, saves, shares) → **did they follow**. Fix the layer that leaks the most.

## What each platform weighs first
| Platform | Look first at |
|---|---|
| Douyin, TikTok | 5-second retention, completion, rewatches, shares |
| Xiaohongshu | cover click-through, saves relative to likes, comments, search traffic |
| Bilibili | the triple rate (likes + coins + favourites), danmaku |
| WeChat Channels | forwards, friends' likes |
| YouTube | click-through × average view duration; for Shorts, viewed vs swiped away |
| Instagram Reels | watch time, likes per reach, sends per reach |

For each platform's rule-of-thumb thresholds see [[douyin]], [[xiaohongshu]] and [[bilibili]]. All of them are industry experience; no platform publishes hard standards (as of 2026).

## From symptom to cause
| Symptom | Usually | Fix |
|---|---|---|
| Few impressions | didn't pass the first test; limited for reposting, watermarks or rule breaks | check originality and rules first, then the opening |
| Many impressions, low clicks | cover and title | change the cover, rewrite the title (see [[covers-and-thumbnails]]) |
| High clicks, gone at the start | the first frame didn't deliver the cover's promise | open on the result (see [[hook-first-3-seconds]]) |
| A cliff at one second mid-video | a slow patch, a detour, an ad read | watch that second; cut it or move it later |
| A steady slide | the whole thing is slow | cut tighter, add changes (see [[pacing-and-shot-length]]) |
| Watched to the end, no comments | no reason to speak up | end on a question that's easy to answer |
| Likes but no saves | nothing worth keeping | add steps, a list, resources |
| Views but no follows | a one-off topic; unclear what the account is about | make a series and say what's next at the end |

For reading the retention curve itself see [[retention-curve]].

## Comparing fairly
1. **Against your own median**: take the median of your last 20 or more posts as the baseline; 2–5 times the median is a clear outperformer, 5 times or more a breakout; with fewer than 10 posts, no conclusion is very reliable.
2. **Per platform and per format**: talking heads and skits, short and long videos each get their own baseline.
3. **Wait two or three days before judging**: early numbers swing, and one video proves little.
4. **Fix in order**: completion first, then engagement, then follows; change one thing at a time so you know which change worked (see [[versions-and-ab]]).

## Common mistakes
- Watching only views and likes, never retention or saves.
- Comparing yourself to someone else's hit without allowing for their follower count and niche.

## In 开拍
- When the user sends dashboard screenshots or numbers, read them layer by layer down the funnel and name only the biggest leak and one fix.
- Save what you learn with `kb_save(topic="platform")`, and look it up with `kb_search` at the start of the next project (see [[retrospective]]).
