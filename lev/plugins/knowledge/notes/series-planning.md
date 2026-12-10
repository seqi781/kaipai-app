---
id: series-planning
title: 系列化选题
title_en: Planning a series
topic: story
tags: [选题, 系列, 账号]
sources: [liuhaisi2026212-maker/taishang-laojun, vyralcontent/content-skills, Jakeschincariol/youtube-agent-skill, lixiaoxiao9888-create/short-drama-factory]
---
系列化就是把一条条单独的视频变成观众会追的东西：固定的选题方向、固定的形式、编号，以及一集接一集的钩子。观众知道下一条大概是什么、愿意回来；制作也变得可重复；账号一眼就能被认出来。

## 先定选题支柱
支柱是账号长期反复做的 3~5 个方向：少于 3 个显得单调，多于 5 个观众和算法都不知道你是做什么的（经验之谈）。好的支柱有三个特点：
- **从观众的问题出发**，不是从你的爱好出发：「第一次买房要做的决定」是支柱，「我喜欢的东西」不是。
- **窄到能反复做**：能不费劲地想出 20 个以上的角度。
- **彼此不重叠**：两个支柱能想出的选题差不多，就合成一个。

把支柱当行、表达方式（教程、观点、实测、故事、盘点……）当列，排成一张表，每一格就是一个选题。

## 常见的系列形式
| 形式 | 做法 | 例子 |
|---|---|---|
| 判断型 | 每集给一个结论 | 「这个值不值」测评 |
| 现场型 | 每集去一个地方 | 「县城早餐」探店 |
| 事件型 | 跟着一件正在发生的事 | 装修日记、备考倒计时 |
| 串联型 | 下一集回答上一集留下的问题 | 「100 块改造出租屋」 |
| 上手型 | 每集上手试一样东西 | 「新出的 AI 工具，我替你试了」 |

## 开一个系列前问自己
1. 现在能不能马上列出 5 集具体的选题？列不出来，就还不是系列。
2. 按计划的频率，一个人做得下来吗？宁可每周 3 条稳定更新，也不要每天一条做到一半断掉（经验之谈）。
3. 会吸引来哪些人？是你想要的那些人吗？
4. 有没有一两个固定、好认的元素：同一句开场白、同一张标题卡、同一个配色、同一段音乐。
5. 标题里有没有固定的系列名和编号，方便搜索和连着看？

## 一集接一集的钩子
- 每集开头用 2 秒回顾上一集，马上接这一集的新钩子：「上一期还剩 23 块，这期要搞定窗帘。」
- 每集结尾留下一集要回答的问题（见 [[open-loops]]），结尾怎么说见 [[call-to-action]]。
- 每一集都要能单独看懂：总有人从第 7 集进来。
- 某一集爆了：续集也要单独成立，重新亮一次那个钩子，别急着把上一集的留白说破；去评论区找被问得最多的问题，做成下一集。
- 短剧系列：情绪的路数不变（先憋屈再出气），冲突每集换（见 [[character-and-conflict]]）。

## 例子：「100 块改造出租屋」
固定元素：开场一句「预算还剩 X 块」、右上角一直显示剩余预算、同一首音乐、同一套主题。第 1 集门口，第 2 集灯，第 3 集窗帘，第 4 集收纳，第 5 集墙，第 6 集前后总对比。每集结尾：「下一集，只剩 23 块，窗帘怎么办？」

## 常见错误
- 只有系列名，每集的形式和看点都不一样。
- 每集都要看过前面的才看得懂。
- 开场白一成不变，钩子也一成不变，观众审美疲劳。

## 在开拍里
- 系列的固定元素写清楚：用同一个 Remotion 主题和同一个标题模板（满意的样式用 `remotion_template_save` 存下来，见 [[remotion-templates-and-themes]]）、同一首音乐、同样的 `caption_style` 和 `caption_pos`。
- 形式定下来、用户同意后，用 `workflow_save` 存成工作流，以后每集换素材就能照着做；系列的规矩也可以用 `kb_save` 记下来。
- 一个项目里做好几集时，导出后用 `works_update` 的 `group` 标上「第 3 集」。
- 系列的封面和标题保持同一个格式，见 [[title-and-cover-copy]]；更新频率见 [[posting-cadence]]。

<!-- en -->
A series turns one-off videos into something people follow: fixed topic areas, a fixed format, numbering, and hooks that carry from one episode to the next. Viewers know roughly what's coming and come back for it; production becomes repeatable; the account becomes recognisable at a glance.

## Start with pillars
Pillars are the 3–5 topic areas an account returns to again and again. Fewer than three feels repetitive; more than five and neither viewers nor the algorithm can tell what you're about (a rule of thumb). Good pillars share three traits:
- **Shaped by the audience's problems**, not your hobbies: "decisions first-time home buyers face" is a pillar; "stuff I like" isn't.
- **Narrow enough to recur**: you can find 20+ angles without straining.
- **Distinct from each other**: if two pillars produce the same ideas, merge them.

Put pillars as rows and formats (tutorial, opinion, test, story, list...) as columns: every cell is a video idea.

## Common series formats
| Format | How it works | Example |
|---|---|---|
| Verdict | Each episode reaches a conclusion | "Is it worth it?" reviews |
| On location | Each episode goes somewhere | Small-town breakfast spots |
| Follow the story | Tracks something as it happens | A renovation diary, an exam countdown |
| Chained | Each episode answers the question the last one left | "Fix up a rental for $100" |
| Hands-on | Each episode tries one new thing | "I tested the new AI tool so you don't have to" |

## Before starting a series, ask
1. Can you list five concrete episodes right now? If not, it isn't a series yet.
2. Can one person keep up the planned pace? Three steady videos a week beat a daily plan that dies halfway (a rule of thumb).
3. Who will it attract? Are they the people you want?
4. Is there one fixed, recognisable element or two: the same opening line, title card, colours, music?
5. Does every title carry the series name and number, for search and binge-watching?

## Hooks that carry over
- Open each episode with a 2-second recap, then straight into the new hook: "Last time we had $23 left. This time: curtains."
- End each episode on the question the next one answers ([[open-loops]]); how to phrase the ending: [[call-to-action]].
- Every episode must stand alone: someone will always arrive at episode 7.
- When one episode takes off: make the follow-up stand on its own, show that hook again, don't rush to explain what the last one left unsaid, and turn the most-asked question in the comments into the next episode.
- Short-drama series: keep the emotional pattern (wound up first, then the release) and change the conflict every episode ([[character-and-conflict]]).

## Example: "Fix up a rental for $100"
Fixed elements: the opening line "Budget left: $X", the remaining budget always in the top-right corner, the same song, the same theme. Episode 1 the entrance, 2 the lighting, 3 curtains, 4 storage, 5 the walls, 6 the full before/after. Every ending: "Next time: $23 left. What about the curtains?"

## Common mistakes
- A series in name only, with a different format and draw every episode.
- Episodes that only make sense if you've seen the earlier ones.
- The same opening line and the same hook every time until viewers tire of it.

## In 开拍
- Pin down the fixed elements: one Remotion theme and one title template (save a look you like with `remotion_template_save`; see [[remotion-templates-and-themes]]), one song, the same `caption_style` and `caption_pos`.
- Once the format is settled and the user agrees, save it as a workflow with `workflow_save`, so each new episode follows it with new material; the series rules can also be recorded with `kb_save`.
- When one project holds several episodes, mark each export with `works_update`'s `group`, e.g. "Episode 3".
- Keep covers and titles in one format across the series ([[title-and-cover-copy]]); how often to post: [[posting-cadence]].
