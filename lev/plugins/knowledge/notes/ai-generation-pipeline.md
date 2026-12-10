---
id: ai-generation-pipeline
title: AI 生成管线
title_en: The AI generation pipeline
topic: workflow
tags: [AI 生成, 首帧, 批量]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, OpenMontageInc/OpenMontage, zenstory-ai/drama-skills]
---
生成镜头的顺序是固定的：**首帧 → 检查 → 分批出片段 → 挑 → 只重做失败的 → 剪**。图便宜、快，视频贵、慢，所以能在图上解决的问题都在图上解决。分镜表和风格圣经要先有（见 [[pre-production]]）。

## 七步
1. **锁定参考**：角色、产品、场景各一张定稿的参考图。用户的产品照、人像直接用。
2. **出首帧**：每个镜头一张，画幅和成片一致，参考图带上。看脸、手、产品、构图、有没有乱字；不对就重出，一张才 ¥0.03（见 [[starting-frame-first]]）。
3. **先试最难的**：最难的那个镜头先出一条短的（2~4 秒）试试动作能不能成，别等全部做完才发现它出不来。
4. **分批出片段**：一个镜头一条，按镜头写提示词（见 [[video-prompt-anatomy]]）：一条里只有一个镜头、10 秒内 3~5 个动作、物体会怎样按顺序写清、写出声音；提示词里不要写和设置冲突的画幅。
5. **逐条看**：动作对不对、脸和衣服有没有变、结尾有没有提前做完（模型常常比提示词快一点，尾巴要剪）、有没有声音。每条记一行：哪条 / 能不能用 / 好在哪 / 坏在哪 / 下次只改什么。
6. **只重做失败的**：一次只改一个地方（见 [[prompt-iteration]]）。脸、衣服不对，改首帧，不要在动作提示词里补；同样的提示词连续两次坏在同一处，说明问题是固定的，再抽也没用，换写法或换拍法。
7. **挑和剪**：挑好的放进剪辑单，用 `in` 和 `dur` 裁掉开头的起势和提前结束的尾巴。

## 按难度分配次数（经验值）
| 难度 | 做法 | 首帧次数 | 每个镜头的片段次数 | 止损 |
|---|---|---|---|---|
| 简单 | 一批直接出几条，挑最好的 | 1~3 | 2~4 | 两批都没有能用的，说明它不简单，重新评估 |
| 中等 | 首帧先定，一条一条改 | 3~8 | 3~6 | 超过 12 条还不行，换镜头设计 |
| 困难 | 先拆成两个镜头或换拍法 | — | — | 拆了还不行，删掉这一拍，或用反应镜头和声音带过 |

难度怎么打分见 [[pre-production]]。一个 20 个镜头、中等难度的场景，规划时按 60~120 次生成准备，而不是 20 次。

## 连续性
- 要接着上一个镜头拍，就用上一个镜头**确认过的最后一帧**做首帧。
- 拍出来并采用了的状态（衣服湿了、杯子换了手）优先于计划，后面的镜头跟着它写（见 [[character-consistency]]）。

## 在开拍里
- 首帧：`ai_image(prompt, aspect_ratio, reference_images, name)`，`muse-image` ¥0.03 一张；一组首帧用 `ai_images` 一次做完（最多 12 张，同时生成，不用一张一张等）。
- 片段：`ai_videos(clips)` 一次最多 12 条、同时生成 8 条，一条失败不影响别的；单条用 `ai_video(prompt, duration 2~10, aspect_ratio, images)`，`images` 第一张是首帧（画幅相同），其余是参考。720p、24 帧，¥0.05/秒，每条 1~3 分钟。
- 动手前先 `ai_balance`，把预计花费告诉用户（见 [[budget-and-cost]]）。
- 返回 `"sound": false` 的片段没有声音：要声音就重出或配音效。
- 最后一帧用 Bash 里的 ffmpeg 截出来存进 `media/`。
- 生成很多镜头又不想等：可以用 `task_start` 把「某几个镜头」交给后台助手（`deliver: "part"`），做好的文件在 `media/parts/` 里。
- 出完片段，按 [[review-checklist]] 检查成片。

<!-- en -->
Generated shots always go in the same order: **starting frames → check → clips in batches → pick → regenerate only the failures → cut**. Images are cheap and fast, video is expensive and slow, so fix everything you can at the image stage. The shot list and the style bible come first (see [[pre-production]]).

## Seven steps
1. **Lock the references**: one approved reference image each for characters, products and locations. Use the user's product photos and portraits as they are.
2. **Make starting frames**: one per shot, in the video's aspect ratio, with the references attached. Check faces, hands, product, composition, stray lettering; regenerate if anything is off, since a frame costs only ¥0.03 (see [[starting-frame-first]]).
3. **Test the hardest shot first**: make a short clip (2–4 s) of the hardest shot to see whether the action is possible at all, rather than discovering at the end that it can't be done.
4. **Generate clips in batches**: one clip per shot, the prompt written per shot (see [[video-prompt-anatomy]]): one shot per clip, 3–5 actions per 10 s, what happens to objects spelled out in order, the sound described; never name an aspect ratio in the prompt that contradicts the setting.
5. **Review every clip**: is the action right, did faces or clothes change, did it finish early (models tend to run a little ahead of the prompt, so the tail needs trimming), is there sound? Write one line per clip: which take / usable or not / what worked / what broke / the one thing to change next.
6. **Regenerate only the failures**: change one thing at a time (see [[prompt-iteration]]). Wrong face or clothes: fix the starting frame, not the motion prompt. If the same prompt fails the same way twice in a row, the failure is built in and another pull won't help: rewrite or restage.
7. **Pick and cut**: put the keepers in the cut and use `in` and `dur` to trim the wind-up at the start and the early finish at the end.

## Attempts by difficulty (rules of thumb)
| Difficulty | Approach | Frame attempts | Clip attempts per shot | Stop rule |
|---|---|---|---|---|
| Easy | One batch of several takes, pick the best | 1–3 | 2–4 | Two batches without a keeper: it isn't easy, re-score it |
| Medium | Lock the frame first, then revise one clip at a time | 3–8 | 3–6 | Past 12 clips, change the shot's design |
| Hard | Split into two shots or restage first | — | — | Still failing after the split: drop the beat or cover it with a reaction shot and sound |

Scoring difficulty is described in [[pre-production]]. Plan a 20-shot medium-difficulty scene as 60–120 generations, not 20.

## Continuity
- To continue straight on from a shot, use **its approved last frame** as the next starting frame.
- A state that was shot and accepted (wet clothes, the cup in the other hand) overrides the plan; write the following shots to match it (see [[character-consistency]]).

## In 开拍
- Starting frames: `ai_image(prompt, aspect_ratio, reference_images, name)`, `muse-image` ¥0.03 each; a set goes to `ai_images` in one call (up to 12, made at the same time instead of one by one).
- Clips: `ai_videos(clips)` takes up to 12 per call and generates 8 at a time; one failure doesn't stop the others. A single clip is `ai_video(prompt, duration 2–10, aspect_ratio, images)`, where the first image is the starting frame (same aspect ratio) and the rest are references. 720p, 24 fps, ¥0.05 per second, 1–3 minutes each.
- Check `ai_balance` first and tell the user the estimated cost (see [[budget-and-cost]]).
- A clip that returns `"sound": false` has no audio: regenerate it or add effects if it needs sound.
- Grab last frames with ffmpeg in Bash and save them in `media/`.
- Many shots and no wish to wait: hand a group of shots to a background helper with `task_start` (`deliver: "part"`); its files appear in `media/parts/`.
- Once the clips are in, check the video against [[review-checklist]].
