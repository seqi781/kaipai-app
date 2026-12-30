---
id: budget-and-cost
title: 成本控制
title_en: Budget and cost
topic: workflow
tags: [成本, 预算, 生成]
sources: [wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage]
---
在开拍里，花钱的几乎只有**生成**：视频按秒算，图片按张算，云端配音按字算；剪辑、转写、本地配音、动效、导出都在本机做，不花钱。控制成本靠三件事：先便宜后贵、先小后大、及时止损。

## 价格（2026 年 12 月，以工具说明和 `ai_balance` 为准）
| 项目 | 价格 | 例子 |
|---|---|---|
| 生成视频 `ai_video` | ¥0.10/秒 | 2 秒试拍 ¥0.20，5 秒 ¥0.50，10 秒 ¥1.00 |
| 生成图片 `ai_image`（muse-image） | ¥0.05/张 | 20 张首帧 ¥1.00 |
| 生成图片（codex-image） | ¥0.10/张 | 擅长图里有字的设计图 |
| 云端配音 `ai_voice` | ¥3/万字 | 2026 年 12 月起被服务方下架，先用本地的 `kokoro_speak` |
| 本地配音、转写、剪辑、动效、导出 | 免费 | 只花本机的时间 |

## 估一条片子（经验值）
| 片子 | 一遍的花费 | 算上重做 |
|---|---|---|
| 30 秒，8 个生成镜头各 4 秒 | 视频 ¥3.2 + 首帧 ¥0.40 | 约 ¥6~10 |
| 60 秒不露脸讲解，12 张图 + 4 段 5 秒视频 + 配音 | 约 ¥2.6 | 约 ¥4~5 |
| 15 秒产品广告，6 个镜头 | 约 ¥2.8 | 约 ¥6 |
| 90 秒短剧一集，18 个镜头各 5 秒 | 约 ¥10 | 约 ¥20~30 |

难的镜头（多人、接触、长镜头、复杂运镜）重做次数多：规划时按中等难度每个镜头 3~6 次准备（见 [[ai-generation-pipeline]]）。

## 省钱的做法
- **需求先问清**：方向错了，生成多少都白花（见 [[creative-brief]]）。
- **先出图再出视频**：首帧 ¥0.05，在图上把脸、构图、产品改对，再花 ¥0.50 让它动（见 [[starting-frame-first]]）。
- **试拍用 2 秒**：不确定动作能不能成，先出 2 秒，¥0.20。
- **先做样片**：钩子加一场戏，10~15 秒，用户点头再做全片。
- **按需的长度**：镜头在剪辑里只用 3 秒，就别生成 10 秒。
- **只重做失败的那条**，而且一次只改一个地方（见 [[prompt-iteration]]）。
- **静图加推拉**能代替很多视频镜头：讲解、盘点、故事类尤其如此。

## 及时止损
- 同一个提示词连续两次坏在同一个地方：别再抽了，改写法。
- 一个镜头超过十来次还不行：换镜头设计、拆开，或者用反应镜头和声音带过。
- 不要围绕一个还没成功的镜头去剪整条片子。

## 在开拍里
- 生成前先 `ai_balance` 看余额，把预计花费用一句话告诉用户（「8 个镜头，大约 ¥4~8」），用户同意再做；`ai_videos` 一次最多 12 条。
- 后台任务和工作流都有花费上限：`task_start` 的 `max_cost_usd`（默认 2，最多 20），工作流的 `max_cost_usd` 是每跑一次的上限。注意它们按美元算，生成价格按人民币算。
- 有本地配音插件时，草稿和试听可以先用免费的 `kokoro_speak`，定稿再用 `ai_voice`。
- 多版本怎么省着做，见 [[versions-and-ab]]；规划阶段的估算见 [[pre-production]]。

<!-- en -->
In 开拍, almost the only thing that costs money is **generation**: video is charged per second, images per picture, cloud voice-over per character. Editing, transcription, local voices, motion graphics and export all run on the machine for free. Cost control comes down to three habits: cheap before expensive, small before big, and stopping early.

## Prices (December 2026; the tool descriptions and `ai_balance` are authoritative)
| Item | Price | Example |
|---|---|---|
| Generated video `ai_video` | ¥0.10/s | 2 s probe ¥0.20, 5 s ¥0.50, 10 s ¥1.00 |
| Generated image `ai_image` (muse-image) | ¥0.05 each | 20 starting frames ¥1.00 |
| Generated image (codex-image) | ¥0.10 each | Better for designs with text in them |
| Cloud voice `ai_voice` | ¥3 per 10,000 characters | Taken down by the service since December 2026; use the local `kokoro_speak` |
| Local voices, transcription, editing, motion, export | Free | Only the machine's time |

## Estimating a video (rules of thumb)
| Video | One pass | With retakes |
|---|---|---|
| 30 s, eight generated 4 s shots | Video ¥3.2 + frames ¥0.40 | About ¥6–10 |
| 60 s faceless explainer, 12 images + four 5 s clips + voice | About ¥2.6 | About ¥4–5 |
| 15 s product ad, six shots | About ¥2.8 | About ¥6 |
| One 90 s drama episode, eighteen 5 s shots | About ¥10 | About ¥20–30 |

Hard shots (several people, contact, long takes, complex camera moves) need more retakes: plan 3–6 attempts per medium-difficulty shot (see [[ai-generation-pipeline]]).

## Ways to spend less
- **Settle the brief first**: in the wrong direction every generation is wasted (see [[creative-brief]]).
- **Image before video**: a starting frame costs ¥0.05; get the face, framing and product right there, then spend ¥0.50 to animate it (see [[starting-frame-first]]).
- **Probe with 2 seconds**: unsure an action can be done, make 2 s for ¥0.20.
- **Make a sample first**: the hook plus one scene, 10–15 s, and the full video once the user nods.
- **Generate the length you need**: if the edit uses 3 s of a shot, don't generate 10.
- **Regenerate only the failed clip**, changing one thing at a time (see [[prompt-iteration]]).
- **Stills with a move** can replace many video shots, especially in explainers, countdowns and stories.

## Stopping early
- The same prompt fails the same way twice in a row: stop pulling and rewrite it.
- A shot still failing after a dozen or so tries: redesign it, split it, or cover it with a reaction shot and sound.
- Never build the edit around a shot that hasn't worked yet.

## In 开拍
- Before generating, check `ai_balance` and tell the user the estimate in one sentence ("8 shots, about ¥4–8"), then go ahead once they agree; `ai_videos` takes up to 12 clips per call.
- Background tasks and workflows have spending caps: `task_start`'s `max_cost_usd` (default 2, at most 20) and a workflow's `max_cost_usd` per run. Note those are in US dollars while generation prices are in yuan.
- With a local voice plugin installed, drafts and test listens can use the free `kokoro_speak`, and `ai_voice` the final version.
- Saving money on several versions: [[versions-and-ab]]; estimating during planning: [[pre-production]].
