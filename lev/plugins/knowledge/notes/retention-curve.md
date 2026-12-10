---
id: retention-curve
title: 留存曲线与完播率
title_en: Retention curves
topic: story
tags: [完播率, 留存, 数据]
sources: [JuneYaooo/social-account-doctor, vyralcontent/content-skills, Jakeschincariol/youtube-agent-skill, Alisa0808/vox-director]
---
留存曲线画的是：视频播到每一秒，还剩多少人在看。完播率是看到最后的比例，抖音常看的「5 秒完播率」是撑过前 5 秒的比例。平台把流量给留得住人的视频，所以这条曲线是最直接的诊断书：人在哪一秒走，就去改哪一秒。

## 什么时候用
- 发布后：用户拿来后台数据或截图，问「为什么没量」。
- 剪之前：预判哪里会掉，提前安排再钩一次。
- 没有数据就不做诊断，只说要看哪几个数，不要凭感觉编原因。

## 曲线的形状和改法
| 形状 | 通常的原因 | 改法 |
|---|---|---|
| 开头 3~5 秒断崖 | 钩子没抓住，或和封面标题对不上 | 重写开头，把结果画面放到第 1 帧，砍掉前 1.5 秒的铺垫（见 [[hook-first-3-seconds]]） |
| 中段缓慢下滑 | 很久没有新东西 | 每 5~8 秒给一次变化：新信息、换画面、一个转折（见 [[pattern-interrupts]]）；重复的话直接剪，不用重写 |
| 某一秒突然断崖 | 那一秒出了事：换话题、插广告、长铺垫、静止镜头 | 剪掉或挪走那一段 |
| 结尾前断崖 | 回报来得太晚，或者观众感觉要结束了（片尾、「谢谢观看」） | 把回报提前，删掉片尾（见 [[payoff-and-twist]]） |
| 中间有尖峰 | 观众倒回去重看的地方 | 那就是大家要看的东西，下一条多给、拿它做钩子 |
| 结尾超过 100% | 有人重播 | 很短的视频这是好事，做成循环（见 [[loop-endings]]） |

## 时长和完播率
越长越难完播，所以按信息量定时长：曲线每次都在 20 秒掉光，就做 20 秒的视频（各平台见 [[length-by-platform]]）。下面是多方运营经验的参考区间，不是平台公布的标准，品类差别很大（剧情类偏低、干货类偏高）（2026 年的情况）：
- 抖音 5 秒完播率：低于 40% 偏低，40%~55% 合格，高于 55% 优秀。
- 抖音完播率：30 秒以内 35%~55% 合格；30~60 秒 20%~35%；1~3 分钟 12%~25%；3 分钟以上 8%~15%。
- TikTok、Shorts 平均观看比例：30 秒以内六成以上算好，30~60 秒五成左右，更长的四成左右；15 秒以内最好靠循环超过 100%。
- 横屏长视频：前 30 秒流失不到四分之一算健康。

## 诊断的规矩
- 和同一个账号自己的爆款比，不和别人比。
- 先看前 5 秒，再看中段，最后看结尾：开头没过，后面救不回来。
- 开头就掉，先查封面、标题和第一帧是不是在说同一件事。

## 剪之前就防
- 把全片第二强的画面放到 3~8 秒，接住刚被钩子留下的人。
- 中段不留 5 秒以上没变化的镜头（刻意的停顿除外）。
- 30 秒以上的视频，在 40%~60% 处安排一次再钩（见 [[open-loops]]）。

## 在开拍里
- 开拍拿不到平台后台数据：请用户发留存曲线截图，或者 5 秒完播率、完播率、平均播放时长这几个数，再用 `cut_read` 把掉人的秒数对到具体片段。
- 用 `cut_edit` 改：掉人的片段删掉（`{"op": "delete", "id": "c7"}`）或缩短 `dur`；回报片段往前挪（`{"op": "move", "id": "c9", "after": "c2"}`）；平的地方给片段加推近（`"move": "in"`）、插一条空镜或一行字。
- 改完做成新版本，让用户发出去对比（见 [[versions-and-ab]]）；这个账号的规律用 `kb_save` 记下来。更多指标见 [[metrics-that-matter]]。

<!-- en -->
A retention curve shows how many viewers are still watching at each second. Completion rate is the share who reach the end; Douyin creators also watch the "5-second completion rate", the share who make it past second 5. Platforms push videos that hold people, so this curve is the most direct diagnosis there is: find the second people leave, and fix that second.

## When to use it
- After publishing, when the user brings analytics or a screenshot and asks why a video flopped.
- Before cutting, to predict where people will drop and plan a re-hook.
- With no data, don't diagnose: say which numbers you need instead of inventing reasons.

## Curve shapes and fixes
| Shape | Usual cause | Fix |
|---|---|---|
| Cliff in the first 3–5 s | The hook failed, or doesn't match the thumbnail and title | Rewrite the opening, put the result in frame 1, cut the first 1.5 s of warm-up ([[hook-first-3-seconds]]) |
| Slow bleed through the middle | Nothing new for too long | Change something every 5–8 s: new information, a new picture, a turn ([[pattern-interrupts]]); cut repetition rather than rewriting it |
| A sudden cliff at one second | Something happened there: a topic change, a sponsor read, a long setup, a static shot | Cut or move that part |
| A cliff just before the end | The payoff came too late, or the video signals it's ending (outro, "thanks for watching") | Move the payoff earlier, delete the outro ([[payoff-and-twist]]) |
| A spike in the middle | Viewers rewinding to rewatch | That's what they came for: give more of it next time and use it as a hook |
| Over 100% at the end | People replaying | Good for very short videos: make it loop ([[loop-endings]]) |

## Length and completion
Longer videos complete less, so let the information set the length: if the curve empties at 20 seconds every time, make 20-second videos (per platform: [[length-by-platform]]). These are working ranges from creators and agencies, not published platform standards, and they vary a lot by category (as of 2026):
- Douyin 5-second completion: under 40% is weak, 40–55% fine, over 55% strong.
- Douyin completion: under 30 s, 35–55% is fine; 30–60 s, 20–35%; 1–3 min, 12–25%; over 3 min, 8–15%.
- TikTok and Shorts average percentage viewed: under 30 s, 60% or more is good; 30–60 s, around 50%; longer, around 40%. Under 15 s, aim to loop past 100%.
- Horizontal long-form: losing less than a quarter in the first 30 s is healthy.

## Rules for a diagnosis
- Compare with the same account's best videos, not someone else's.
- Look at the first 5 seconds, then the middle, then the end: if the opening fails, nothing later can save it.
- If people leave at once, first check that the thumbnail, title and first frame are about the same thing.

## Prevent drops before cutting
- Put the second-strongest moment at 3–8 s to catch the people the hook just kept.
- No shot in the middle runs over 5 s without a change (unless the pause is deliberate).
- In videos over 30 s, plan a re-hook at 40–60% of the runtime ([[open-loops]]).

## In 开拍
- 开拍 can't see platform analytics: ask the user for a screenshot of the retention graph, or the 5-second completion rate, completion rate and average watch time, then use `cut_read` to map the drop seconds onto segments.
- Fix with `cut_edit`: delete the segment where people leave (`{"op": "delete", "id": "c7"}`) or shorten its `dur`; move the payoff earlier (`{"op": "move", "id": "c9", "after": "c2"}`); liven a flat stretch with a push-in on the segment (`"move": "in"`), a cutaway or a line of text.
- Make the fix a new version the user can post and compare ([[versions-and-ab]]), and record what you learn about this account with `kb_save`. More metrics in [[metrics-that-matter]].
