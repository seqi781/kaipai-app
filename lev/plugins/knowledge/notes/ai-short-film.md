---
id: ai-short-film
title: AI 短片
title_en: AI short films
topic: format
tags: [AI 短片, 概念, 风格]
sources: [Shanyin-ai/shanyin-screenwriting-master, wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, talsiach/take-one]
---
AI 短片是用生成的镜头拍出来的 1~3 分钟小电影。它成不成立，看两件事：**一个让人记住的概念**和**一套从头到尾不跑偏的风格**。好看的镜头拼在一起，不是短片。

## 先有概念
- **What-If（如果……会怎样）**：把两个不相干的东西嫁接；把东西放错地方；把一个比喻变成物理规则（「说谎的人会变轻」）；把规则反过来。
- **换个讲法**：一个大家都知道的故事，用新的视角或形式讲。
- 观众要在前 5 秒看懂这个世界的规则；人物用原型（老人、孩子、陌生人），不用花时间立人设。
- 手法只用一两种；不要用台词解释概念，让画面演出来（见 [[show-dont-tell]]）。
- 结尾要有转折或回报（见 [[payoff-and-twist]]）。

## 流程
1. 一句话梗概 + 结尾的转折。
2. 风格圣经：色调、光、镜头、质感、年代、画幅，写成每条提示词都带的一段话（见 [[visual-style-bible]]）。
3. 角色和场景的参考图。
4. 分镜表：每镜一个动作、2~10 秒、景别、运镜、声音（见 [[shot-list]]）。60 秒大约 12~20 个镜头。
5. 首帧 → 检查 → 分批生成 → 挑 → 只重做失败的 → 剪辑 → 声音 → 调色。

## 连续性
- 拍出来的结果优先于计划：某个镜头里人物的状态（衣服湿了、拿着东西）被采用了，后面的镜头就要跟着它改。
- 要接着上一个镜头往下拍，就用上一个镜头**看过的最后一帧**做首帧。
- 每个镜头用自己的首帧；同一张首帧出两条，剪在一起像同一个镜头放了两遍。
- 生成时颜色保持中性，统一的调色放到剪辑里做（见 [[style-consistency]]）。

## 声音设计
生成的片段多半自带声音，但每条不一样。按场景铺一层环境声，关键动作配音效，音乐只在需要情绪的地方进；高潮前留一段安静（见 [[silence-and-contrast]]）。对白是最难生成的部分，能用画面和旁白就少用对白。

## 常见错误
- 没有概念，只有一串漂亮镜头。
- 风格中途漂移，人物换脸。
- 剧本靠大段对白推进。
- 技巧堆太多，没有结尾。

## 在开拍里
- 首帧用 `ai_image`（`muse-image` ¥0.03，画幅和成片一致），角色参考放 `reference_images`。
- 镜头用 `ai_videos` 批量（一次最多 12 条），先 `ai_balance` 并告诉用户花费：15 个镜头各 4 秒约 ¥3 一遍，加上重做和首帧大约 ¥6~10（经验值）。
- 最后一帧可以用 Bash 里的 ffmpeg 截出来存进 `media/`，当下一个镜头的首帧。
- 剪辑：整条片子的 `look`（如 `"film"`），环境声和音效放 `sounds`，片名用 Remotion 的 `title`，片尾字幕用 `ending`。
- 整个生成流程见 [[ai-generation-pipeline]]。

<!-- en -->
An AI short film is a 1–3 minute film made of generated shots. Whether it works depends on two things: **a concept people remember** and **one look that holds from start to finish**. Pretty shots strung together are not a short film.

## Concept first
- **What if**: graft two unrelated things together; put something in the wrong place; turn a metaphor into a physical law ("liars get lighter"); reverse a rule.
- **A new way to tell it**: a story everyone knows, from a new angle or in a new form.
- Viewers should grasp the world's rules within the first 5 s; use archetypes (an old man, a child, a stranger) so no time goes on introducing characters.
- Use one or two devices only; never explain the concept in dialogue: let the pictures act it out (see [[show-dont-tell]]).
- End with a turn or a payoff (see [[payoff-and-twist]]).

## Process
1. A one-line logline plus the ending's turn.
2. A style bible: palette, light, lenses, texture, era, aspect ratio, written as a paragraph every prompt carries (see [[visual-style-bible]]).
3. Reference images for characters and locations.
4. A shot list: one action per shot, 2–10 s, shot size, camera move, sound (see [[shot-list]]). A 60 s film runs about 12–20 shots.
5. Starting frames → check → generate in batches → pick → regenerate only the failures → edit → sound → grade.

## Continuity
- What was shot overrides the plan: once a take with a character's new state is accepted (wet clothes, holding something), later shots follow it.
- To continue straight on from a shot, use **its reviewed last frame** as the next starting frame.
- Give every shot its own starting frame; two clips from one frame cut together look like the same shot played twice.
- Generate in neutral colour and do the grade in the edit (see [[style-consistency]]).

## Sound design
Generated clips usually come with sound, but every clip's is different. Lay an ambience bed per location, add effects on key actions, bring music in only where emotion needs it, and leave a silence before the climax (see [[silence-and-contrast]]). Dialogue is the hardest thing to generate: where pictures and voice-over can carry it, use less dialogue.

## Common mistakes
- No concept, only a string of beautiful shots.
- The look drifting halfway, characters changing faces.
- A script driven by long dialogue.
- Too many devices and no ending.

## In 开拍
- Starting frames with `ai_image` (`muse-image` ¥0.03, the same aspect ratio as the film), character references in `reference_images`.
- Shots in batches with `ai_videos` (up to 12 per call); check `ai_balance` first and tell the user the cost: fifteen 4-second shots are about ¥3 per pass, about ¥6–10 with retakes and frames (a rule of thumb).
- A last frame can be grabbed with ffmpeg in Bash and saved in `media/` as the next shot's starting frame.
- Editing: one `look` for the whole film (e.g. `"film"`), ambience and effects in `sounds`, the title with Remotion's `title`, credits with `ending`.
- The full generation process is in [[ai-generation-pipeline]].
