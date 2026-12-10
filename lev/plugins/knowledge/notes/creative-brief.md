---
id: creative-brief
title: 需求单
title_en: The creative brief
topic: workflow
tags: [需求, 沟通, 立项]
sources: [OpenMontageInc/OpenMontage, talsiach/take-one, vyralcontent/content-skills]
---
需求单是开工前和用户对齐的一页纸：做给谁看、发在哪、多长、要观众做什么。它很短，但决定了后面所有的选择。需求没问清楚就生成，是最常见的浪费。

## 七个问题
| 问题 | 例子 | 决定了什么 |
|---|---|---|
| 目的 | 卖货、涨粉、教会、记录、宣传活动 | 结尾要观众做什么 |
| 受众 | 25~35 岁租房的上班族 | 语气、例子、节奏 |
| 平台 | 抖音、小红书、B 站、视频号 | 画幅、时长、封面（见 [[platform-overview]]） |
| 语气 | 专业、轻松、搞笑、温暖 | 配音、音乐、字体 |
| 参考 | 一条链接、一个账号、一张图 | 风格和结构 |
| 结果 | 看完收藏、去下单、去评论 | 行动号召 |
| 限制 | 预算、截止时间、必须出现的（Logo、价格）、不能出现的 | 做法和花费 |

时长和画幅跟着平台和形式走：见 [[length-by-platform]]、[[aspect-ratio-choice]]、[[format-overview]]。

## 怎么问
- 像聊天一样问，**先问最重要的缺口**，一次两三个问题，别甩一张表。
- 用户没说的，用合理的默认值补上并**说出来**（「我先按竖屏 30 秒做」），而不是默默猜。
- 确实没信息的写「未指定」，不要编。
- 用户给了参考视频，只需要再问四件事：主题、时长、要不要配音、预算。
- 用户说「你看着办」：照默认值做一个小样，比追问十个问题更快。

## 开工前的概念检查
1. **三句话复述**：用三句话讲出这条片子；讲不出来，就还没想清楚。
2. **静音三问**：关掉声音，观众能不能看懂这是什么、对他有什么用、下一步做什么？
3. **字幕占比**：如果超过三分之一的时间是纯色背景上的字，那是幻灯片，不是视频。
4. **那一个画面**：看完最可能被记住的画面是哪一个？
5. **陌生人读一遍**：没有上下文的人能看懂吗？

## 需求单示例
> 目的：新品除螨仪带货｜受众：有小孩的家庭｜平台：抖音 9:16｜时长：30 秒｜语气：真实、不夸张｜必须：产品正面、价格 ¥199、「宝妈实测」｜不能：医疗功效｜参考：用户给的一条同类视频｜预算：¥10 以内｜交付：成片 + 发布文案

## 常见错误
- 一上来就生成，做完才发现平台、时长不对。
- 一口气问十几个问题，用户不想答。
- 把自己猜的当成用户说的。

## 在开拍里
- 在对话里用几行复述需求单，让用户确认后再动手；后面每次改版都回头对照。
- 用户从「玩法」（idea）开始做的，项目会记住这个玩法，它的要求就是需求单的底子。
- 预算换算成生成量告诉用户（见 [[budget-and-cost]]）；交给后台任务时，把需求单完整写进 `task_start` 的 `brief`，并设 `max_cost_usd`。
- 下一步：[[pre-production]]。开头怎么抓人，确认需求时就要想到，见 [[hook-first-3-seconds]]。

<!-- en -->
A creative brief is one page agreed with the user before work starts: who it's for, where it goes, how long it is, what the viewer should do. It is short, but every later choice depends on it. Generating before the brief is clear is the most common waste.

## Seven questions
| Question | Example | Decides |
|---|---|---|
| Purpose | Sell, grow followers, teach, document, promote an event | What the ending asks for |
| Audience | Renters aged 25–35 with office jobs | Tone, examples, pace |
| Platform | TikTok, Reels, Shorts, YouTube, Douyin, Bilibili | Aspect ratio, length, cover (see [[platform-overview]]) |
| Tone | Expert, casual, funny, warm | Voice, music, fonts |
| References | A link, an account, an image | Style and structure |
| Outcome | Save it, buy, comment | The call to action |
| Constraints | Budget, deadline, must-haves (logo, price), must-avoids | Method and spending |

Length and aspect ratio follow the platform and the format: see [[length-by-platform]], [[aspect-ratio-choice]] and [[format-overview]].

## How to ask
- Ask conversationally, **the most important gap first**, two or three questions at a time rather than a form.
- Fill what the user didn't say with sensible defaults and **say so** ("I'll go with vertical, 30 seconds"), instead of guessing silently.
- Where there's truly no information, write "not specified"; don't invent.
- If the user gave a reference video, only four things remain to ask: topic, length, voice-over or not, budget.
- If the user says "up to you", a preview made on defaults is faster than ten more questions.

## Concept check before starting
1. **Retell it in three sentences**; if you can't, it isn't thought through yet.
2. **Three questions with the sound off**: can viewers tell what it is, what it does for them, what to do next?
3. **Words-off test**: if more than a third of the runtime is words on a plain background, it's a slideshow, not a video.
4. **The one image**: which image will people remember afterwards?
5. **Cold read**: would someone without context understand it?

## Example brief
> Purpose: sell a new dust-mite vacuum | Audience: families with small children | Platform: TikTok 9:16 | Length: 30 s | Tone: real, not over the top | Must: product front view, price $29, "tested by a mum" | Must not: medical claims | Reference: a similar video from the user | Budget: under ¥10 | Deliver: video + publishing copy

## Common mistakes
- Generating straight away and only then finding the platform or length is wrong.
- Firing off a dozen questions the user doesn't want to answer.
- Treating your own guesses as what the user said.

## In 开拍
- Restate the brief in a few lines in the conversation and start once the user confirms it; check every revision against it.
- When the user started from an idea, the project remembers it, and the idea's request is the core of the brief.
- Translate the budget into an amount of generation for the user (see [[budget-and-cost]]); when handing work to a background agent, write the whole brief into `task_start`'s `brief` and set `max_cost_usd`.
- Next step: [[pre-production]]. Think about how the video opens while confirming the brief; see [[hook-first-3-seconds]].
