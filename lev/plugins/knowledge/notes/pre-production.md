---
id: pre-production
title: 前期准备
title_en: Pre-production
topic: workflow
tags: [分镜, 脚本, 筹备]
sources: [wuwangzhang1216/DirectorSKILL, zenstory-ai/drama-skills, OpenMontageInc/OpenMontage]
---
前期准备就是**在纸上把片子拍一遍**：稿子、分镜表、素材清单、风格圣经。纸上改一个镜头不花钱，生成完再改要花钱花时间。需求单定了（见 [[creative-brief]]）就做这一步，做完给用户看，确认了再生成。

## 四样东西
1. **稿子**：两栏写，左边画面、右边声音（台词、旁白、音效），见 [[two-column-script]]。按中文每秒约 4 字算时长，超了就删。
2. **分镜表**：每个镜头一行，见 [[shot-list]]。
3. **素材清单**：哪些要用户给（产品照、Logo、实拍、指定的歌）、哪些生成、哪些用动效做。用户的真实素材（产品、人、地方）不能用生成的代替。
4. **风格圣经**：色调、光、镜头感、质感、年代、画幅，写成一段每条提示词都带的话；角色和场景各一张参考图；动效统一一个主题（见 [[visual-style-bible]]）。

## 分镜表示例（15 秒产品广告的前 4 镜）
| 镜 | 秒 | 景别和运镜 | 画面里发生什么（一个动作） | 来源 | 声音和字 |
|---|---|---|---|---|---|
| 1 | 0~1.5 | 特写，固定 | 咖啡洒在白衬衫上 | `ai_video`，首帧先出 | 「啪」的一声 |
| 2 | 1.5~3 | 中景，慢推 | 产品放进画面，光扫过 | 首帧用产品照做参考 | 字：「10 秒去渍」 |
| 3 | 3~5 | 微距，固定 | 泡沫在污渍上化开 | `ai_video` | 泡沫声 |
| 4 | 5~7 | 中景，固定 | 同一件衬衫，干净了 | 和镜 1 同构图 | 叮 |

## 给每个镜头打难度分
每个镜头按六项打 0~3 分：动作复杂度、画面里几个人、运镜、时长、物理接触、连续性要求（要和前后镜头对上）。总分 0~5 直接批量出；6~11 先出首帧、一次只改一个地方、最先试；12 以上先拆成两个镜头或换个拍法（把难的动作放到画外，用反应镜头和声音交代）。一个人和道具有接触、同时另一项也是满分的，一律按最难算。这是规划用的经验分级，不是成功率。

## 定稿前检查
- 每个镜头只有一个动作，2~10 秒（见 [[one-shot-per-clip]]）。
- 最难的那个镜头标出来，第一个试。
- 角色的衣服、道具、伤痕、站在哪一边，每个镜头都写清楚，不靠模型记（见 [[character-consistency]]）。
- 估一下花费（见 [[budget-and-cost]]）。

## 常见错误
- 没有分镜，边生成边想。
- 一个镜头里塞好几个动作或硬切。
- 风格只写在第一条提示词里，后面的镜头漂了。
- 先把整片都生成完，才发现关键镜头出不来。

## 在开拍里
- 先读 `.lev/media.md` 看用户已经有哪些素材，再定哪些要生成。
- 分镜表直接写在对话里给用户看；确认后，每个镜头用 `ai_image` 出首帧（画幅和成片一致，参考图放 `reference_images`），首帧也给用户看过再出视频（见 [[storyboard]]）。
- 剪辑单里每段的 `why` 可以写这个镜头在分镜表里的作用，用户在时间线上能看到。
- 下一步：[[ai-generation-pipeline]]。

<!-- en -->
Pre-production means **shooting the film on paper first**: script, shot list, asset list, style bible. Changing a shot on paper is free; changing it after generation costs money and time. Do this once the brief is settled (see [[creative-brief]]), show it to the user, and generate only after they agree.

## Four things
1. **Script**: two columns, picture on the left, sound on the right (lines, voice-over, effects); see [[two-column-script]]. Time it at about 2.5 English words or 4 Chinese characters per second and cut if it runs long.
2. **Shot list**: one row per shot; see [[shot-list]].
3. **Asset list**: what the user must supply (product photos, logo, real footage, a specific song), what gets generated, what is made as motion graphics. The user's real things (product, people, places) are never replaced by generated ones.
4. **Style bible**: palette, light, lens feel, texture, era, aspect ratio, written as a paragraph every prompt carries; one reference image per character and location; one theme for all motion graphics (see [[visual-style-bible]]).

## Example shot list (the first four shots of a 15-second product ad)
| Shot | Seconds | Size and move | What happens (one action) | Source | Sound and text |
|---|---|---|---|---|---|
| 1 | 0–1.5 | Close-up, locked | Coffee splashes onto a white shirt | `ai_video`, starting frame first | A splash |
| 2 | 1.5–3 | Medium, slow push | The product is set down, light sweeps over it | Starting frame made with the product photo as reference | Text: "Stains out in 10 s" |
| 3 | 3–5 | Macro, locked | Foam spreads over the stain | `ai_video` | Fizz |
| 4 | 5–7 | Medium, locked | The same shirt, clean | Same framing as shot 1 | A chime |

## Score every shot's difficulty
Score each shot 0–3 on six things: how complex the action is, how many people are in frame, camera movement, duration, physical contact, and continuity (must it match the shots around it). A total of 0–5: generate directly in a batch. 6–11: starting frame first, change one thing per version, test it early. 12 or more: split it into two shots or restage it (move the hard action off-screen and tell it with a reaction shot and sound). A shot where a person handles a prop, with any other dimension at full marks, counts as the hardest band. This is a planning rule of thumb, not a success rate.

## Before locking the plan
- One action per shot, 2–10 s each (see [[one-shot-per-clip]]).
- Mark the hardest shot and test it first.
- Write each character's clothes, props, injuries and which side they stand on into every shot instead of trusting the model to remember (see [[character-consistency]]).
- Estimate the cost (see [[budget-and-cost]]).

## Common mistakes
- No shot list: making it up while generating.
- Several actions or hard cuts crammed into one shot.
- The style written only into the first prompt, so later shots drift.
- Generating the whole film before finding out the key shot can't be made.

## In 开拍
- Read `.lev/media.md` first to see what the user already has, then decide what to generate.
- Write the shot list in the conversation for the user; once agreed, make each shot's starting frame with `ai_image` (same aspect ratio as the video, references in `reference_images`) and show the frames too before making video (see [[storyboard]]).
- Each segment's `why` in the cut can say what the shot does in the plan; the user sees it on the timeline.
- Next: [[ai-generation-pipeline]].
