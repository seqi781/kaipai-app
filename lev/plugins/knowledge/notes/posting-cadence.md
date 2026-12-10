---
id: posting-cadence
title: 发布节奏
title_en: Posting cadence
topic: platform
tags: [发布节奏, 批量制作, 运营]
sources: [JuneYaooo/social-account-doctor, Jakeschincariol/youtube-agent-skill, Jakeschincariol/instagram-agent-skill, vyralcontent/content-skills]
---
发布节奏说的是多久发一条、什么时候发、怎么做到一直发得出来。平台每条都单独测，多发就是多几次机会；但质量差的重复内容会被识别并压低（TikTok、Instagram 都公开提过），所以**稳定比多重要**：能坚持三个月的节奏，好过猛发两周就断更。

## 定频率（经验值）
| 平台 | 常见做法 |
|---|---|
| 抖音 | 每周至少 3 条，固定时段 |
| 小红书 | 每周 2~4 篇，图文和视频可以穿插 |
| B 站 | 每周或每两周 1 条长视频，中间用动态、短视频补 |
| YouTube | 每周 1 条主力长视频，加 2~3 条从里面切出来的 Shorts |
| Instagram | 每周 4~5 条，其中至少 3 条 Reels |

这些是创作者常见的做法，不是平台要求。先按自己做得出来的量定，稳定一个月后再加。

## 定时间
1. **看自己的数据**：后台的「粉丝活跃时间」比任何「最佳发布时间表」准。
2. **新号先试**：在早上通勤、午休、晚饭后、睡前几个时段各发几条，记下前两小时的表现，挑出最好的固定下来。
3. **时间没开头重要**：发错一小时影响有限，前两秒没抓住人才是真问题（见 [[hook-first-3-seconds]]）。

## 让自己发得出来
1. **批量做**：一次定一周或一个月的选题，按「写脚本 → 生成素材 → 剪 → 导出」成批推进，比每天从零开始省力得多。
2. **留库存**：手里常备 3~5 条做好的，生病、出差也不断更。
3. **做系列**：固定栏目、固定结构、固定封面模板，每期只换内容（见 [[series-planning]]）。
4. **内容支柱**：定 3~5 个反复做的主题，轮着发；有干货、有观点、有故事，不要条条都是同一种。

## 常见错误
- 表现差就删：有的平台会让老视频重新被推，删了就没了这个机会，也打乱主页。
- 一天发很多条相似的视频，被判成低质量重复。
- 每平台同一时间发同一个文件：比例、长度、标题、水印都要按平台改（见 [[length-by-platform]]、[[titles-tags-seo]]）。
- 只管发不复盘：每周看一次数据，每月做一次总结（见 [[metrics-that-matter]]、[[retrospective]]）。

## 在开拍里
- 一批视频同时做：`task_start` 交给后台智能体，每个任务出一条（一次最多 10 个，每个有花费上限）；同一批的生成镜头用 `ai_videos` 一次出（最多 12 段）。
- 跑通的做法和用户一起存成工作流（`workflow_save`），之后用 `workflow_run` 给新素材批量出片；用户要求每天定时出片时用 `workflow_schedule(name, times)`，例如每天 `["08:00", "18:00"]`。开拍负责做视频，发布由用户自己来。
- 用 `works_update` 给每条标上 `group: "第 3 期"`，`works_list` 查看还有多少库存。

<!-- en -->
Posting cadence is how often you post, when, and how you keep it up. Platforms test every video on its own, so more posts means more chances; but low-quality repetitive posting gets spotted and held back (TikTok and Instagram have both said so publicly), so **steady beats many**: a rhythm you can keep for three months beats a two-week burst followed by silence.

## Frequency (rules of thumb)
| Platform | Common practice |
|---|---|
| Douyin | at least 3 a week, in fixed slots |
| Xiaohongshu | 2–4 notes a week, mixing image and video notes |
| Bilibili | one long video every week or two, with posts and shorts in between |
| YouTube | one anchor long video a week plus 2–3 Shorts cut from it |
| Instagram | 4–5 posts a week, at least 3 of them Reels |

These are common creator practices, not platform requirements. Start with what you can actually produce, and add more only after a steady month.

## Timing
1. **Use your own numbers**: the "when your followers are online" panel beats any "best time to post" chart.
2. **New accounts test**: post a few in each slot (morning commute, lunch, after dinner, before bed), note how each does in its first two hours, then fix on the best.
3. **Timing matters less than the opening**: an hour off costs little; failing to grab people in the first two seconds is the real problem (see [[hook-first-3-seconds]]).

## Keeping it going
1. **Work in batches**: plan a week or a month of topics at once and move them through script → footage → cut → export together; it takes far less effort than starting from zero every day.
2. **Keep a buffer**: always have 3–5 finished videos ready, so illness or travel doesn't break the streak.
3. **Make series**: a fixed slot, a fixed structure and a fixed cover template, changing only the content each episode (see [[series-planning]]).
4. **Content pillars**: pick 3–5 topics you return to and rotate them; mix useful, opinion and story posts rather than repeating one kind.

## Common mistakes
- Deleting underperformers: some platforms put old videos back into testing later, and deleting throws that chance away and leaves gaps on the profile.
- Many near-identical videos in one day, flagged as low-quality repetition.
- The same file to every platform at the same time: ratio, length, title and watermarks all need adapting (see [[length-by-platform]], [[titles-tags-seo]]).
- Posting without reviewing: look at the numbers weekly and sum up monthly (see [[metrics-that-matter]], [[retrospective]]).

## In 开拍
- Make a batch at once: `task_start` hands jobs to background agents, one video each (up to 10 at a time, each with a spending limit); generate a batch's shots with `ai_videos` in one call (up to 12 clips).
- Save a method that worked as a workflow with the user (`workflow_save`), then make videos from new material with `workflow_run`; when the user asks for videos every day at set times, use `workflow_schedule(name, times)`, e.g. `["08:00", "18:00"]`. 开拍 makes the videos; the user does the posting.
- Label each video with `works_update` as `group: "Episode 3"`, and use `works_list` to see how many are in stock.
