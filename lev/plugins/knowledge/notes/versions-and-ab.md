---
id: versions-and-ab
title: 多版本与 A/B
title_en: Versions and A/B tests
topic: workflow
tags: [多版本, A/B 测试, 开头]
sources: [vyralcontent/content-skills, maxazure/video-editing-skill]
---
同一条片子做几个版本，有两个目的：**适配**（不同平台要不同画幅、长度）和**试验**（哪个开头更留人）。试验的关键是一次只变一样东西，不然看到差别也不知道是谁带来的。

## 改什么
| 变量 | 怎么变 | 看哪个数据 |
|---|---|---|
| 开头 | 换第一句话、换第一个镜头、换开场字 | 前 3 秒留存、完播（见 [[hook-formulas]]） |
| 长度 | 15 / 30 / 60 秒 | 完播率、平均观看时长 |
| 封面和标题 | 换图、换标题句式 | 点击率（见 [[covers-and-thumbnails]]） |
| 画幅 | 9:16、16:9、1:1 | 按平台分别看（见 [[aspect-ratio-choice]]） |
| 结尾 | 不同的行动号召 | 评论、关注、收藏 |

开头的影响最大，先试开头（见 [[hook-first-3-seconds]]）；长度按平台定（见 [[length-by-platform]]）。

## 怎么试
- 先有一个基础版，所有版本都从它改出来，其他部分保持一样。
- 平台自带的测试最干净：Instagram 的试用 Reels（Trial Reels）先只推给非粉丝，约 24 小时出数据，表现好的约 72 小时内可能自动推给粉丝；要求公开账号、大约 1000 粉以上（2026 年的情况）。YouTube 可以给一条视频测几张缩略图（2026 年的情况）。
- 没有测试工具的平台：在相近的时间段分开发，和**自己最近十条的中位数**比，不和别人的爆款比（见 [[metrics-that-matter]]）。
- 一次结果不算数，同一个方向至少试两三次。
- 好几条都表现不好时，先怀疑开头或形式，不要先怀疑标签和发布时间。

## 常见错误
- 一次改了开头、音乐和长度，分不清是哪个起作用。
- 只看播放量，不看留存和完播。
- 横版直接加黑边当竖版发。
- 版本文件起名混乱，分不清哪个发在哪。

## 在开拍里
- 基础版定好后，用 `cut_edit` 改出变体：只改第一段（`{"op": "set", "id": "c1", …}`）、或删段变短、或 `{"op": "set", "id": "cut", "aspect": "16:9"}` 改画幅（再查一下 `focus`）。每次 `note` 写清改了什么。
- 每个版本 `cut_export` 一次（同名会自动加 v2、v3；改个标题更清楚，如「除螨仪-开头B」）。
- 用 `works_update` 给每条成片标 `group`（如「开头 A」「开头 B」「16:9 版」「抖音版」），要发出去测试的版本也是成片；只在内部试看、不发布的导出才设 `final: false`。`works_list` 能看到全部。
- 好几个版本要同时做，可以用 `task_start`（`where: "here"`、`deliver: "video"`）让后台助手各做一个。
- 发布后的数据记到 [[retrospective]]，赢的版本做法用 `kb_save` 存下来。

<!-- en -->
Making several versions of one video serves two purposes: **adapting** (different platforms want different aspect ratios and lengths) and **testing** (which opening holds people better). The key to testing is changing one thing at a time; otherwise you see a difference and can't tell what caused it.

## What to vary
| Variable | How | What to read |
|---|---|---|
| Opening | A different first line, first shot or opening text | 3-second hold, completion (see [[hook-formulas]]) |
| Length | 15 / 30 / 60 s | Completion rate, average watch time |
| Cover and title | Another image, another title pattern | Click-through rate (see [[covers-and-thumbnails]]) |
| Aspect ratio | 9:16, 16:9, 1:1 | Per platform (see [[aspect-ratio-choice]]) |
| Ending | A different call to action | Comments, follows, saves |

The opening matters most, so test it first (see [[hook-first-3-seconds]]); set the length by platform (see [[length-by-platform]]).

## How to test
- Start from one base version and derive every variant from it, keeping everything else the same.
- A platform's own testing is cleanest: Instagram's Trial Reels go to non-followers only, give a read after about 24 hours, and may be auto-shared to followers within about 72 hours if they do well; they need a public account with roughly 1,000+ followers (as of 2026). YouTube can test several thumbnails on one video (as of 2026).
- Where there's no test tool: post variants at similar times on different days and compare against **the median of your own last ten videos**, not against someone else's hit (see [[metrics-that-matter]]).
- One result proves nothing; try a direction at least two or three times.
- When several videos underperform, suspect the opening or the format first, before tags or posting time.

## Common mistakes
- Changing the opening, the music and the length at once, so it's unclear what worked.
- Watching views only, not retention and completion.
- Posting a horizontal video with black bars as the vertical version.
- Messy file names, so nobody knows which version went where.

## In 开拍
- Once the base version is settled, derive variants with `cut_edit`: change only the first segment (`{"op": "set", "id": "c1", …}`), delete segments for a shorter cut, or `{"op": "set", "id": "cut", "aspect": "16:9"}` for another aspect ratio (then re-check `focus`). Say in each `note` what changed.
- `cut_export` each version (the same title gets v2, v3 automatically; a distinct title is clearer, e.g. "Vacuum - hook B").
- Tag every finished video with `works_update`'s `group` ("Hook A", "Hook B", "16:9 version", "TikTok version"), Variants that will be posted are finished videos too; set `final: false` only on exports for internal viewing that won't be posted. `works_list` shows them all.
- To make several versions at once, `task_start` (`where: "here"`, `deliver: "video"`) gives one to each background helper.
- Record the numbers after posting in a [[retrospective]] and save what the winning version did with `kb_save`.
