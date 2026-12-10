---
id: motion-description
title: 动作描写
title_en: Describing motion
topic: prompt
tags: [动作, 提示词, 物理]
sources: [wuwangzhang1216/DirectorSKILL, liyue-aigc/seedance-2-5-video-director, Emily2040/seedance-2.0, masonmosen/muse-video-prompt-skill, zenstory-ai/drama-skills]
---
模型只画得出摄影机拍得到的东西。「她很犹豫」没有任何像素信息，模型要么忽略，要么给你一个俗套。动作要写成**身体部位 + 动词 + 方向 + 幅度 + 结束状态**。

## 把抽象变成动作
1. 问一句：如果摄影机在一米外、没有声音，3 秒里会拍到什么？
2. 只选一个发生变化的身体部位或物件，给它动词、方向和幅度。
3. 删掉原来的抽象词，不要「留着当背景」，它会和你写的动作抢。

例：「她犹豫了」→「她伸向门把的手停在半空，指尖往回缩了一点，再慢慢垂到身侧。」

## 动作链
一个完整的动作按因果顺序写：**原因 → 接近 → 接触 → 受力 → 反应 → 结果**。没碰到之前，不能有反应。
- 「杯子摔碎了」→「她的手肘碰到桌边的玻璃杯，杯子滑出桌沿，落在瓷砖上碎成几块，水溅开。」
- 处理物件按步骤写，每步约 2 秒：「拿起柠檬，在案板上按住，切成两半，挤一下，尝一口。」按顺序写清楚，比一句「她做了柠檬水」稳得多。
- 手的动作写到手法：不是「把杯子翻过来」，而是「转动手腕，把杯子口朝下放在桌上」。写清左手还是右手。

## 数量和时长
- 10 秒约 3~5 个动作，5 秒 2~3 个；多了会被合并或丢掉（见 [[model-notes-muse]]）。
- 一个动作至少 2 秒，最关键的给 3 秒。
- 写结束状态：「最后她坐回椅子上，双手放在膝盖上。」没有结束状态，模型不知道停在哪，结尾会乱动或者循环。
- 必须卡在某一秒发生的，用时间轴（见 [[timeline-prompting]]）。

## 方向和物理
- 方向写绝对：「从画左走到画右」「走出房门，进入走廊」，不写「走过去」。测试里方向没写清，「走出」被做成了「走进」。
- 写重量：「沉重的木箱，他弯腰用两只手才抬起来」。不写，东西像没有重量。
- 环境动态一次只选一种（雨、烟、风吹布）；第二种必须是第一种引起的（风吹起衣角）。三种无关的动态会搅成一片闪烁。
- 画面里的其他人要有「闲着的事」：喝咖啡、看手机。只写「其他人保持不动」，会变成假人。

## 不用比喻
模型按字面画：「脸沉下来」可能真的让脸变暗变灰，「心碎」可能画出碎片。写看得见的：「他愣住，眼睛盯着门口，喉结动了一下。」（见 [[show-dont-tell]]）

## 常见错误
- 一句塞三个动作：「她站起来转身拿起包走出门」。拆成顺序清楚的短句，或拆成两条。
- 写了动作，没写结尾。
- 人物在动，镜头也在大幅移动，环境也在剧变。

## 在开拍里
- 写在 `ai_video` 的 `prompt` 里；动作超过 5 个就拆成几条，在剪辑单里按动作剪接（见 [[cut-on-action]]）。
- 表情、眼神这类细动作见 [[performance-prompts]]；运镜见 [[camera-terms-in-prompts]]。

<!-- en -->
A model can only draw what a camera could record. "She hesitates" carries no pixel information: the model ignores it or reaches for a cliché. Write motion as **body part + verb + direction + amount + end state**.

## From abstraction to action
1. Ask: if a camera sat a metre away with no sound, what would it record in three seconds?
2. Pick one body part or object that changes, and give it a verb, a direction and an amount.
3. Delete the abstract word. Don't keep it "for context": it competes with the action you wrote.

Example: "she hesitates" → "her hand stops in mid-air on the way to the door handle, the fingertips draw back a little, then the hand sinks slowly to her side."

## Action chains
Write a complete action in causal order: **cause → approach → contact → force → response → result**. Nothing reacts before contact.
- "The glass breaks" → "her elbow catches the glass at the table's edge; it slides off, hits the tiles and breaks into a few pieces, water splashing out."
- Handle objects step by step, about two seconds a step: "picks up the lemon, holds it on the board, cuts it in half, squeezes it, tastes it." Spelled out in order, this works far better than "she makes lemonade".
- Write hand actions as mechanics: not "flips the cup" but "turns her wrist and sets the cup mouth-down on the table". Say left hand or right.

## How many, how long
- About 3–5 actions in 10 s, 2–3 in 5 s; more get merged or dropped (see [[model-notes-muse]]).
- At least 2 s per action, 3 s for the key one.
- Write the end state: "she ends seated again, both hands on her knees." Without one the model doesn't know where to stop, and the clip fidgets or loops at the end.
- When something must happen at a given second, use a timeline (see [[timeline-prompting]]).

## Direction and physics
- Absolute directions: "walks from frame left to frame right", "walks out of the room into the corridor", not "walks over". In one test an unclear direction turned "walks out" into "walks in".
- Give weight: "a heavy wooden crate; he bends and needs both hands to lift it". Without it, things move as if they weigh nothing.
- One environmental motion per shot (rain, smoke, cloth in the wind); a second only if the first causes it (wind lifting a hem). Three unrelated ones melt into general shimmer.
- Other people in frame need idle business: sipping coffee, scrolling a phone. "Everyone else stays still" gives you mannequins.

## No figures of speech
Models read literally: "his face darkens" may turn the face grey, "heartbroken" may draw something breaking. Write what is visible: "he freezes, eyes fixed on the doorway, his throat moves once" (see [[show-dont-tell]]).

## Common mistakes
- Three actions in one breath: "she stands, turns, grabs her bag and walks out". Break it into short ordered sentences, or into two clips.
- An action with no ending.
- The person moving, the camera travelling and the environment changing all at once.

## In 开拍
- Motion goes in the `prompt` of `ai_video`; past five actions, split into several clips and join them on the action in the cut (see [[cut-on-action]]).
- Faces and eyes: [[performance-prompts]]; camera moves: [[camera-terms-in-prompts]].
