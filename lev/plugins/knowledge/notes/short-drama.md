---
id: short-drama
title: 短剧
title_en: Short drama
topic: format
tags: [短剧, 漫剧, 钩子]
sources: [lixiaoxiao9888-create/short-drama-factory, zenstory-ai/drama-skills, eternityspring/shuohao-skills, zhanghao123vip/ai-manju-skills]
---
竖屏短剧是一集一两分钟的连续剧：每集开头接住上一集的钩子，中间一次压迫和反击，结尾停在揭晓前一秒。它靠的是**爽点和悬念的节奏**，不是画面有多精致。AI 做的漫剧、仿真人短剧也是同一套规矩，只是多了「人物要保持一致」这道难关。

## 一集的长度和密度
- 真人竖屏短剧一集 90~120 秒、AI 漫剧 60~90 秒比较常见（经验值，2026 年的情况）；一集最多两个场景。
- 台词占大部分时间：中文每秒约 4.5 字，一集大约 300~500 字。
- 每 15~30 秒必须有一个看得见的变化：新信息、反转、身份暴露、打脸。

## 一集 90~120 秒的节拍
| 秒 | 内容 |
|---|---|
| 0~15 | 接上集钩子，画面上的冲突，带具体数字的赌注（「三天内还不上 50 万……」） |
| 15~45 | 压迫和第一次反击 |
| 45~85 | 证据或底牌亮出，对手付出代价 |
| 85~110 | 爽点兑现 + 更大的危机，在揭晓的瞬间切黑 |

## 结尾钩子的五种写法
1. 身份揭晓前一秒（「你知道我是谁吗？」切黑）。
2. 肉身危险定格（车冲过来、刀举起）。
3. 一句短台词落地，5~11 个字。
4. 二选一（救谁、签不签）。
5. 情绪反差（刚刚还在笑，下一秒看到了那张照片）。

付费卡点：在反击之前约 0.5 秒切；下一集前 15 秒内必须兑现。

## 前三集和人物
- 第一集：主角失去什么 + 主角的态度（不认命）；第二集：升级；第三集：冲突公开化。
- 人物少而鲜明：每个人一个想要的东西，一眼能认出的造型（见 [[character-and-conflict]]）。
- 用物件当证据（合同、录音、戒指），用内心独白交代想法。
- 整季规划见 [[series-planning]]，钩子写法见 [[open-loops]]。

## AI 短剧的流程
剧本 → 视觉设定（每个角色和场景的参考图，加「锁定词」：衣服、伤口、道具、站在轴线哪一边）→ 分镜，每镜写首帧提示词 → 视频提示词 → 先出几个镜头试看 → 确认 → 批量生产 → 剪辑 → 复查。只做三视图不够：服装、伤、道具、站位都要在每一镜里写明，见 [[character-consistency]]。对话场景按正反打拍（见 [[shot-reverse-shot]]）。

## 常见错误
- 第一集先讲身世背景。
- 人物太多，观众记不住谁是谁。
- 镜头之间脸、衣服在变。
- 钩子含糊（「事情没那么简单」），或者在本集里就把悬念全解了。

## 在开拍里
- 角色：`ai_image`（`muse-image`，¥0.03）出每个角色的定妆图，之后每个镜头的首帧都把定妆图放进 `reference_images`。
- 每个镜头：首帧 → 看过没问题 → `ai_video`（`images` 第一张是首帧，后面放角色参考），2~10 秒，一条只拍一个镜头。台词写进提示词让人物开口（见 [[dialogue-and-lipsync]]），或者用 `ai_voice` 给每个角色固定一个声音（如 Ryan、Serena、Ethan）配音。
- 批量：`ai_videos` 一次最多 12 条，先 `ai_balance` 并告诉用户大概花费。一集 18 个镜头各 5 秒约 ¥4.5 一遍，算上重做通常要两三倍（经验值，见 [[ai-generation-pipeline]]）。
- 剪辑：`captions: "auto"`，结尾最后一段 `trans: "black"`；每集导出后用 `works_update` 的 `group`（「第 3 集」）归到一起。

<!-- en -->
A vertical short drama is a serial with episodes of a minute or two: each opens by catching the last episode's hook, has one round of pressure and counterattack in the middle, and stops one second before the reveal. It runs on **the rhythm of payoffs and suspense**, not on polished pictures. AI-made animated and live-action-style dramas follow the same rules, with one extra hurdle: keeping the characters consistent.

## Episode length and density
- Live-action vertical drama episodes of 90–120 s and AI animated ones of 60–90 s are common (a rule of thumb, as of 2026); at most two locations per episode.
- Dialogue fills most of the time: Chinese runs about 4.5 characters per second, roughly 300–500 per episode.
- Something visible must change every 15–30 s: new information, a reversal, an identity exposed, someone humiliated.

## Beats of a 90–120-second episode
| Seconds | What |
|---|---|
| 0–15 | Catch last episode's hook; a visible conflict; stakes with a concrete number ("pay back half a million in three days…") |
| 15–45 | Pressure and the first counterattack |
| 45–85 | Evidence or the trump card comes out; the antagonist pays |
| 85–110 | Payoff delivered + a bigger crisis; cut to black at the moment of the reveal |

## Five ways to end an episode
1. One second before an identity reveal ("Do you know who I am?" cut to black).
2. A frozen moment of physical danger (a car speeding in, a raised knife).
3. A short line landing, five to eleven characters in Chinese, a few words in English.
4. A choice between two (whom to save, sign or not).
5. An emotional swing (laughing one second, seeing that photo the next).

For a paywall: cut about 0.5 s before the counterattack, and pay it off within the first 15 s of the next episode.

## The first three episodes and the characters
- Episode 1: what the protagonist loses + their stance (they won't accept it); episode 2: escalation; episode 3: the conflict goes public.
- Few, vivid characters: each wants one thing and has a look you recognise instantly (see [[character-and-conflict]]).
- Objects as evidence (a contract, a recording, a ring); inner monologue in voice-over for thoughts.
- Plan the season with [[series-planning]]; for hooks see [[open-loops]].

## The AI drama pipeline
Script → visual settings (reference images for every character and location, plus continuity locks: clothes, wounds, props, which side of the axis they stand on) → storyboard with a starting-frame prompt per shot → video prompts → a few test shots → confirm → produce in batches → edit → review. A three-view character sheet isn't enough: clothes, wounds, props and positions must be written into every shot; see [[character-consistency]]. Shoot conversations as [[shot-reverse-shot]].

## Common mistakes
- Opening episode 1 with backstory.
- Too many characters to keep track of.
- Faces and clothes changing from shot to shot.
- Vague hooks ("it's not that simple"), or resolving all the suspense inside the episode.

## In 开拍
- Characters: one look image per character with `ai_image` (`muse-image`, ¥0.03); then put it in `reference_images` for every shot's starting frame.
- Each shot: starting frame → checked → `ai_video` (`images`: the starting frame first, then character references), 2–10 s, one shot per clip. Put the line in the prompt to have the character speak (see [[dialogue-and-lipsync]]), or voice it with `ai_voice` using one fixed voice per character (Ryan, Serena, Ethan…).
- Batches: `ai_videos` takes up to 12 clips per call; check `ai_balance` first and tell the user the rough cost. Eighteen 5-second shots are about ¥4.5 per pass, and retakes usually make it two or three times that (a rule of thumb; see [[ai-generation-pipeline]]).
- Editing: `captions: "auto"`, the last segment `trans: "black"`; after each export, group the episodes with `works_update`'s `group` ("Episode 3").
