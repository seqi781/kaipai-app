---
id: timeline-prompting
title: 分秒时间轴提示词
title_en: Timeline prompts
topic: prompt
tags: [时间轴, 节拍, 提示词]
sources: [LearnPrompt/awesome-seedance, masonmosen/muse-video-prompt-skill, Emily2040/seedance-2.0, songguoxs/seedance-prompt-skill, liyue-aigc/seedance-2-5-video-director]
---
时间轴提示词把一条片段按秒分成几段，每段写一个主要动作：「0~3 秒……3~6 秒……」。它告诉模型动作的先后和大致节奏，适合动作多、有转折的镜头。

## 什么时候用
- 用：6 秒以上、3 个以上动作或一个情绪转折的镜头；某件事要在大致的时刻发生（台词说完后的反应）；10 秒的表演镜头（见 [[performance-prompts]]）。
- 不用：2~5 秒、只有一个动作的镜头。一句话加结束状态就够了，时间轴反而让它显得急。

## 规则
1. 时间段首尾相接，加起来正好等于时长：10 秒就写到 10 秒。只写到 8 秒，模型会拉长最后一段或者自己加戏。
2. 每段 2~4 秒，只放一个主要动作，写到这一段结束时的状态，下一段从这个状态接着写。两个动作挤在一段，往往两个都只做一半。
3. 10 秒写 3~5 段。15 秒的故事塞不进 10 秒的片段，模型会压缩、跳过（测试里就发生过），要拆成两条。
4. **Muse 会提前**：动作往往比写的时间早一点发生（见 [[model-notes-muse]]）。关键时刻写得稍晚一点，最后留约 1 秒收尾（动作停住、保持），不要把最重要的事放在最后一秒。
5. 秒数精度大约半秒，不要写到小数（「2.3 秒」）。
6. 外貌和服装只在开头写一次，每段不再重复。每段都重写外貌，人物容易在段与段之间换装、换脸。
7. 镜头在开头交代一次；中途的变化只能是同一种运动的开始和停止：「4 秒时开始极慢推近，8 秒时停住。」

## 例子（10 秒，竖屏）
「深夜出租屋，28 岁男子坐在床边，旁边一个吃完的外卖盒。中近景，平视，固定机位。
0~3 秒：他低头看手机，拇指往上划了两下，停住。
3~6 秒：他的眼睛慢慢睁大，身体前倾，把手机拿近到脸前。
6~9 秒：他把手机扣在床上，双手捂住脸，肩膀抖了一下，然后笑出声。
9~10 秒：他抬头看着天花板，嘴角还带着笑，保持不动。
声音：楼下隐约的车声，手机扣在床上的一声闷响，他的笑声，无音乐。」

## 不同模型对秒数的反应不同
Seedance 2.5 认整数秒的时间码，2.0 更认「镜头 1、镜头 2」的顺序（见 [[model-notes-seedance]]）；有的模型完全不数秒，只认先后。遇到不认秒数的模型，用「先……接着……最后停在……」加上清楚的结束状态，一样能控制顺序。

## 常见错误
- 时间段不连续、加起来不等于时长。
- 每段写两三个动作，或者每段都换一种运镜。
- 把一个 20 秒的故事压在 10 秒里。

## 在开拍里
- `ai_video(prompt, duration: 10)`：时间轴总长等于 `duration`。
- 要和音乐卡点时，不要指望生成的片段正好落在重拍上：让动作在片段里自然发生，剪辑时用片段的 `in` 和 `dur` 对齐（见 [[cut-to-the-beat]]）。
- 一条放不下的动作拆成几条，一条一个镜头（见 [[one-shot-per-clip]]）；每个动作怎么写见 [[motion-description]]。

<!-- en -->
A timeline prompt splits one clip into timed beats, one main action each: "0–3 s … 3–6 s …". It tells the model the order and the rough rhythm of what happens, which helps shots with several actions or a turn in them.

## When to use it
- Use it for clips of 6 s or more with three or more actions or an emotional turn; when something should happen at a rough moment (a reaction after a spoken line); for 10 s performance shots (see [[performance-prompts]]).
- Skip it for 2–5 s clips with one action. One sentence plus an end state is enough; a timeline makes them feel rushed.

## Rules
1. Beats are contiguous and add up exactly to the duration: a 10 s clip is written to 10 s. Stop at 8 s and the model stretches the last beat or improvises.
2. 2–4 s per beat, one main action each, written to the state it ends in; the next beat starts from that state. Two actions in one beat tend to both come out half-done.
3. 3–5 beats for 10 s. A 15-second story won't fit a 10-second clip; the model compresses or skips (it happened in tests). Split it into two clips.
4. **Muse runs early**: things tend to happen a little before the time written (see [[model-notes-muse]]). Put key moments slightly later and leave about a second at the end for the action to settle and hold. Don't put the most important thing in the last second.
5. Timing resolves to about half a second; don't write decimals ("2.3 s").
6. Describe looks and wardrobe once, at the top, not in each beat. Re-describing them per beat invites outfit and face changes between beats.
7. State the camera once at the top. Mid-clip changes can only start or stop that same move: "at 4 s a very slow push-in begins; at 8 s it stops."

## Example (10 s, vertical)
"A rented room late at night. A 28-year-old man sits on the edge of the bed next to an empty takeaway box. Medium close-up, eye level, locked-off camera.
0–3 s: he looks down at his phone, thumbs up twice, stops.
3–6 s: his eyes slowly widen; he leans forward and brings the phone up close to his face.
6–9 s: he drops the phone face-down on the bed, covers his face with both hands, his shoulders jerk once, then he laughs out loud.
9–10 s: he looks up at the ceiling, still smiling, and holds still.
Sound: faint traffic below, a soft thud as the phone lands, his laugh, no music."

## Models read timings differently
Seedance 2.5 follows whole-second timestamps; 2.0 responds better to shot order ("Shot 1, Shot 2") than to seconds (see [[model-notes-seedance]]); some models don't count seconds at all and only follow order. For those, "first… then… finally ending with…" plus a clear end state controls the sequence just as well.

## Common mistakes
- Beats with gaps, or not adding up to the duration.
- Two or three actions per beat, or a different camera move in every beat.
- A 20-second story squeezed into 10 seconds.

## In 开拍
- `ai_video(prompt, duration: 10)`: the timeline adds up to `duration`.
- For cutting to music, don't expect the clip to land on the downbeat. Let the action happen naturally and line it up in the cut with the segment's `in` and `dur` (see [[cut-to-the-beat]]).
- When the actions don't fit one clip, split them, one shot per clip (see [[one-shot-per-clip]]); how to write each action: [[motion-description]].
