---
id: retrospective
title: 复盘
title_en: Retrospectives
topic: workflow
tags: [复盘, 数据, 经验]
sources: [JuneYaooo/social-account-doctor, vyralcontent/content-skills]
---
复盘是发布之后回头看：数据卡在哪一层，下一条改什么，把学到的东西存下来。不复盘，每条视频都是从零开始；复盘了，经验会一条一条攒起来。

## 什么时候看
按经验在发布后约 24 小时、72 小时、7 天各看一次：24 小时看开头和推荐有没有起来，7 天看长尾和涨粉。

## 按漏斗找卡点
| 层 | 看什么 | 卡在这层说明 | 改什么 |
|---|---|---|---|
| 曝光 | 推荐量、展示次数 | 题材、账号定位、发布节奏 | 选题、垂直度（见 [[posting-cadence]]） |
| 点击 | 封面和标题的点击率（信息流平台） | 封面没吸引力、标题没钩子 | 封面、标题（见 [[covers-and-thumbnails]]） |
| 留存 | 3 秒留存、完播率、平均观看时长 | 开头没抓住、中段塌了 | 开头、节奏、长度（见 [[retention-curve]]） |
| 互动 | 点赞、评论、收藏、转发 | 内容价值或情绪不够 | 内容、行动号召 |
| 关注 | 看完关注的比例 | 账号定位不清、没有系列感 | 系列、人设 |

一次只修卡住的那一层；前面的层没过，后面的数据不用细看。

## 怎么判断好坏
- 和**自己最近十条的中位数**比，不和别人的爆款比（见 [[metrics-that-matter]]）。
- 播放量容易受偶然影响；收藏、转发、完播、重看更能说明内容好不好（经验之谈）。
- 一条的起伏不算规律，同样的现象出现两三次再下结论。
- 方法是稳定的，数字会变：「算法刚改了」这类说法先存疑，以平台官方信息为准。
- 同类账号做得好的，可以拿来对照（见 [[benchmark-accounts]]），拆解方法见 [[hook-analysis]]。

## 复盘写什么
1. 这次试了什么（一句话的假设：「开头先给结果，3 秒留存会更高」）。
2. 结果是什么（数字，和基线比）。
3. 为什么这么认为（证据有多硬：数据看到的、评论里说的、还是猜的）。
4. 下次改什么（只改一样）。

例：「多版本测试：开头 B（先给结果）3 秒留存比基线高一截，开头 A 持平；评论多在问价格。下次：先给结果的开头保留，价格放进前 10 秒。」

## 常见错误
- 只看播放量。
- 一条不火就全盘否定，或者一条火了就以为找到了公式。
- 一次改了五样，下次又不知道是哪样起作用。
- 复盘只在脑子里，下一条照旧。

## 在开拍里
- `works_list` 看这个项目出过哪些成片、各属于哪个版本分组，对照着记数据（数据要用户提供，开拍看不到平台后台）。
- 一条经验用 `kb_save` 存成笔记：`title`、`text`（Markdown，可以用双方括号加笔记 id 链接其他笔记）、`topic: "workflow"`（流程上的经验）或 `"viral"`（拆解和爆款规律），有英文就填 `title_en`、`text_en`，`sources` 写项目名。以后做同类视频，`kb_search` 能找到它。
- 视频是工作流做的：把用户的意见用 `workflow_feedback` 写进工作流的步骤，下次运行自动照做。
- 同一种做法反复成功，和用户一起用 `workflow_save` 存成工作流。下一条要试的变量见 [[versions-and-ab]]。

<!-- en -->
A retrospective is looking back after publishing: which layer the numbers got stuck at, what to change next time, and saving what you learned. Without one, every video starts from zero; with one, lessons pile up video by video.

## When to look
As a rule of thumb, look at about 24 hours, 72 hours and 7 days after posting: at 24 hours, whether the opening and distribution took off; at 7 days, the long tail and follower growth.

## Find where the funnel sticks
| Layer | What to read | Stuck here means | What to change |
|---|---|---|---|
| Impressions | Reach, times shown | Topic, account focus, posting rhythm | Topic choice, consistency (see [[posting-cadence]]) |
| Clicks | Click-through on cover and title (feed-based platforms) | A weak cover, a title without a hook | Cover, title (see [[covers-and-thumbnails]]) |
| Retention | 3-second hold, completion, average watch time | The opening didn't land or the middle sagged | Opening, pacing, length (see [[retention-curve]]) |
| Engagement | Likes, comments, saves, shares | Not enough value or feeling | Content, call to action |
| Follows | Share of viewers who follow | Unclear positioning, no sense of a series | Series, persona |

Fix only the layer that's stuck; while an earlier layer fails, the later numbers aren't worth studying.

## Judging good and bad
- Compare against **the median of your own last ten videos**, not against someone else's hit (see [[metrics-that-matter]]).
- Views swing with chance; saves, shares, completion and rewatches say more about the content (a rule of thumb).
- One video's ups and downs are not a pattern; draw conclusions once something happens two or three times.
- The method is stable, the numbers move: treat "the algorithm just changed" claims with suspicion and go by the platform's official information.
- Compare with similar accounts that do well (see [[benchmark-accounts]]); for how to break down their openings see [[hook-analysis]].

## What to write
1. What you tried (a one-line hypothesis: "showing the result first will raise the 3-second hold").
2. What happened (numbers, against the baseline).
3. Why you think so (how solid the evidence is: seen in data, said in comments, or a guess).
4. What changes next time (one thing).

Example: "Version test: hook B (result first) held clearly better at 3 s than the baseline, hook A was flat; most comments asked about price. Next: keep the result-first opening, move the price into the first 10 seconds."

## Common mistakes
- Looking only at views.
- Writing off a direction after one flop, or thinking one hit means you've found the formula.
- Changing five things at once, so next time you still don't know what worked.
- Keeping the retrospective in your head, so the next video is made the same way.

## In 开拍
- `works_list` shows which finished videos the project made and which version group each belongs to; record the numbers against them (the user has to provide the numbers: 开拍 can't see the platforms' dashboards).
- Save a lesson as a note with `kb_save`: `title`, `text` (Markdown, linking other notes by putting their id in double square brackets), `topic: "workflow"` (process lessons) or `"viral"` (breakdowns and what makes hits), `title_en` and `text_en` if you have an English version, and the project in `sources`. Next time a similar video comes up, `kb_search` finds it.
- If a workflow made the video, fold the user's comments into its steps with `workflow_feedback` so the next run follows them.
- When the same method keeps working, save it as a workflow with the user via `workflow_save`. What to test next: [[versions-and-ab]].
