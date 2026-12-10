---
id: breakdown-template
title: 拆解模板
title_en: Breakdown template
topic: viral
tags: [拆解模板, 爆款拆解, 复刻]
sources: [JuneYaooo/rea-video, kelano86/reverse-video, bkingfilm/lapian-notes, raojiacui/prompt-lens]
---
一篇拆解笔记照固定的格子填，下次找得到、能对比，复刻时也知道该留什么、换什么。按 [[breakdown-method]] 的步骤拆，结果填进下面的模板。测得的数字由开拍的拆解工具给出，其余靠看帧和听。每一条后面标来源：（测得）（听到）（看到 0:03）（推断）。

## 模板

```markdown
## 基本信息
- 来源：链接、平台、账号（没核实的写「待核实」）
- 时长 / 画幅 / 发布时间：
- 数据：播放、点赞、收藏、转发；是这个账号播放中位数的几倍
- 一句话：讲了什么，给谁看，属于哪种形式

## 钩子（0~3 秒）
首帧：　第一句和开口时间：　屏幕文字：　第一次剪切：　承诺：　评分：

## 节拍
| 时间 | 功能 | 发生了什么 |

## 镜头表
| # | 时间 | 时长 | 景别、角度、运动 | 画面 | 屏幕文字 | 怎么做的（把握） |

## 字和声音
字幕样式、每行字数、停留时长；口播语速；音乐节拍和变化；
音效对齐的画面；响度；哪里安静

## 节奏
镜头数、每分钟剪切数、镜头时长中位数、最快和最慢的段落、剪在拍点上的比例

## 结尾
怎么收；要观众做什么；能不能循环

## 为什么有效
最关键的 2~3 条，各附证据

## 复刻要点
保留：　替换：　每个节拍的新内容和新提示词：
```

## 怎么填
- **钩子**按 [[hook-analysis]] 逐层打分；**节奏**的数字和读法见 [[pacing-analysis]]。
- **为什么有效**只写能找到证据的，打分用 [[why-it-works]]。
- **复刻要点**是给下一步用的：哪些是结构（可以留），哪些是别人的东西（必须换），见 [[remake-not-copy]]；每个镜头的新提示词按 [[reverse-prompting]] 写。
- 分析和改写分开写：上面几格只记原片，「复刻要点」才写新的。

## 例子（虚构，只示范怎么填）
- 一句话：28 秒的「新手剪辑三个坑」，口播加录屏，给刚开始剪视频的人。
- 钩子：首帧就是剪坏的画面，配大字「别再这样剪了」；0.2 秒开口；1.8 秒第一次剪切。（测得）
- 节拍：0~3 秒钩子；3~6 秒承诺「三个坑，最后一个最常见」；6~24 秒三个坑各约 6 秒；24~28 秒回报，再问一句引评论。
- 复刻：保留「错误示范开场、三段等长、最重要的放最后」的结构；画面、口播、音乐全部换成用户自己的。

## 常见错误
- 格子空着不写原因：没测到写「未测」，看不出写「待确认」。
- 把原片的字幕原文抄进「复刻要点」。

## 在开拍里
填好后用 `kb_save(title, text, topic="viral", title_en, text_en, tags, sources)` 保存，`sources` 里写原视频链接；要更新自己存过的同一篇，传同一个 `id`。

<!-- en -->
A breakdown note filled into fixed slots can be found again, compared with others, and makes clear at remake time what to keep and what to replace. Break the video down following [[breakdown-method]] and fill in the template below. The measured numbers come from 开拍's breakdown tool; the rest comes from looking at frames and listening. Tag every line with where it comes from: (measured), (heard), (seen at 0:03), (inferred).

## Template

```markdown
## Basics
- Source: link, platform, account ("unverified" for anything not checked)
- Length / aspect / posted:
- Numbers: views, likes, saves, shares; how many times the account's median views
- One line: what it's about, who it's for, which format

## Hook (0-3 s)
First frame:  First line and when it starts:  On-screen text:  First cut:  Promise:  Score:

## Beats
| Time | Job | What happens |

## Shot list
| # | Time | Length | Size, angle, movement | Picture | On-screen text | How it was made (confidence) |

## Text and sound
Caption style, words per line, time on screen; speaking rate; music beats and changes;
which picture each sound effect is tied to; loudness; where it goes quiet

## Pacing
Number of shots, cuts per minute, median shot length, fastest and slowest stretches, share of cuts on the beat

## Ending
How it closes; what it asks the viewer to do; whether it loops

## Why it works
The 2-3 things that matter most, each with its evidence

## Remake notes
Keep:  Replace:  New content and new prompt for each beat:
```

## Filling it in
- Score the **hook** layer by layer following [[hook-analysis]]; for the **pacing** numbers and how to read them see [[pacing-analysis]].
- Under **why it works**, write only what you can back with evidence, scored with [[why-it-works]].
- **Remake notes** are for the next step: which parts are structure (keep them) and which belong to someone else (replace them), see [[remake-not-copy]]; write each shot's new prompt following [[reverse-prompting]].
- Keep the analysis and the rewrite apart: the slots above record only the original; new material goes only under "Remake notes".

## Example (made up, only to show how to fill it in)
- One line: a 28-second "three beginner editing mistakes", talking head plus screen recording, for people just starting to edit.
- Hook: the first frame is a badly cut shot under the big words "Stop cutting like this"; first word at 0.2 s; first cut at 1.8 s. (measured)
- Beats: 0–3 s hook; 3–6 s promise, "three mistakes, and the last one is the most common"; 6–24 s the three mistakes, about 6 s each; 24–28 s payoff, then a question to draw comments.
- Remake: keep the structure (open on the mistake, three equal parts, the most important last); replace all of the footage, voice-over and music with the user's own.

## Common mistakes
- Leaving a slot empty without saying why: write "not measured" when there's no number, "unconfirmed" when you can't tell.
- Copying the original's caption text into the remake notes.

## In 开拍
Save the filled template with `kb_save(title, text, topic="viral", title_en, text_en, tags, sources)`, with the original video's link in `sources`; to update a note of your own, pass the same `id`.
