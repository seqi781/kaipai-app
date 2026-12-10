---
id: tutorial-howto
title: 教程
title_en: Tutorials
topic: format
tags: [教程, 步骤, 录屏]
sources: [OpenMontageInc/OpenMontage, vyralcontent/content-skills, BusyBee3333/animated-explainer-skills]
---
教程的承诺是「看完你也能做到」。观众要的是结果和每一步的关键动作，不是讲解者的思路过程。先给结果，再一步一步教，每一步都要看得见。

## 什么时候用
- 软件操作、做菜、手工、化妆、修理、学习方法——任何能复现的结果。
- 只讲「为什么」不讲「怎么做」的，是 [[explainer]]。

## 结构
**60 秒迷你教程**（经验模板）：
| 秒 | 内容 |
|---|---|
| 0~2 | 先给成品或结果 |
| 2~8 | 承诺：「3 步搞定，不用……」 |
| 8~45 | 3~5 步，每步约 8 秒，每步一次画面变化和一个步骤号 |
| 45~55 | 结果：前后对比或完整演示 |
| 55~60 | 行动号召（「先收藏」），末尾接回开头 |

15 秒只放一个技巧；30 秒放 2~3 步。长教程（5~15 分钟）分章节，开头说清能学到什么，结尾回顾。步骤超过 5 个，拆成系列（见 [[series-planning]]）。

## 怎么拍、怎么剪
- **手和操作对象同时在画面里**：俯拍或 45°，关键动作用特写，真实速度播。
- **录屏**：字要大（录的时候放大界面），鼠标别乱晃；剪的时候放大到正在操作的区域（1.5~2 倍），每次放大至少停 3 秒再移。
- **变速**：打字、加载、重复动作加速 2~3 倍或直接剪掉，只留开始和结束；关键一步用正常速度。
- **说到哪、画面就到哪**：旁白里提到的按钮、食材，前后 1.5 秒内要出现在屏幕上。
- **超过 1.5 秒的空白都剪掉**（见 [[cutting-dead-air]]）。

## 文字和声音
- 每步一个步骤标签（「2/4 调火候」），关键数值上屏：温度、克数、快捷键。
- 字幕必加；字号要在手机上看得清（字高至少约为短边的 2.6%，1080 宽时约 28 像素，见 [[text-timing-readability]]）。
- 讲解密集的地方配乐很低或不用，别跟人声抢。

## 常见错误
- 先讲半天原理才开始做。
- 跳步：讲解者觉得简单的一步，新手就卡在那。
- 步骤太多、每步都匆忙。
- 不展示最终结果，观众不知道做对没有。
- 录屏字太小、鼠标转圈、等待画面没剪。

## 在开拍里
- 用用户的录屏或操作素材。`transcribe` 后用 `talk_cut` 去停顿（只剪停顿，不加速人声）。
- 竖屏放大操作区：片段用 `fit: "cover"` 加 `focus` 关键帧跟着操作位置移动；需要强调的那一步加 `move: "in"`。
- 没有人声的等待、重复片段 `speed` 设 2~3。
- 步骤号用片段 `text` 配 `text_style: "label"`；长教程每章之间放 Remotion 的 `chapter-card`，结尾用 `key-points` 回顾要点（见 [[remotion-templates-and-themes]]）。
- 字幕 `captions: "auto"`；开头第一段放成品镜头，`dur` 1~2 秒（见 [[hook-first-3-seconds]]）。
- 一般不用生成镜头冒充操作步骤；没有素材的示意图可以用 `ai_image` 画，标明是示意。

<!-- en -->
A tutorial promises "after this, you can do it too". Viewers want the result and the key action of each step, not the teacher's train of thought. Show the result first, then teach it step by step, and make every step visible.

## When to use it
- Software, cooking, crafts, make-up, repairs, study methods: anything with a repeatable result.
- A video that explains "why" rather than "how" is an [[explainer]].

## Structure
**The 60-second mini tutorial** (a rule-of-thumb template):
| Seconds | What |
|---|---|
| 0–2 | The finished result first |
| 2–8 | The promise: "three steps, no…" |
| 8–45 | 3–5 steps of about 8 s each, a visual change and a step number for each |
| 45–55 | The result: before/after or a full demonstration |
| 55–60 | Call to action ("save this"), ending so it flows back into the start |

At 15 s teach one trick; at 30 s two or three steps. A long tutorial (5–15 min) gets chapters, says up front what you'll learn and recaps at the end. More than five steps: split it into a series (see [[series-planning]]).

## Shooting and cutting
- **Hands and the object in the same frame**: top-down or at 45°, key actions in close-up at real speed.
- **Screen recordings**: enlarge the interface while recording, keep the cursor still when it isn't doing anything; in the edit zoom to the active area (1.5–2×) and hold each zoom for at least 3 s before moving on.
- **Speed**: typing, loading and repeated actions at 2–3× or cut down to their start and end; the key step at normal speed.
- **Say it, show it**: a button or ingredient named in the voice-over appears on screen within about 1.5 s.
- **Cut every empty stretch over 1.5 s** (see [[cutting-dead-air]]).

## Text and sound
- A step label for each step ("2/4 Lower the heat"), key values on screen: temperatures, grams, shortcuts.
- Always caption; text must be readable on a phone (letters at least about 2.6% of the frame's short side, about 28 px at 1080 wide; see [[text-timing-readability]]).
- Where the explanation is dense, keep music very low or leave it out.

## Common mistakes
- Explaining the theory for ages before doing anything.
- Skipping a step the teacher finds obvious: that's exactly where beginners get stuck.
- Too many steps, each rushed.
- Never showing the final result, so viewers can't tell if they got it right.
- Tiny text in screen recordings, a circling cursor, waits left in.

## In 开拍
- Use the user's screen recording or hands-on footage. `transcribe`, then tighten with `talk_cut` (it only cuts pauses; never speed up the voice).
- To zoom into the work area in a vertical video: `fit: "cover"` with `focus` keyframes that follow the action; add `move: "in"` on the step to stress.
- Waits and repeated actions without speech: `speed` 2–3.
- Step numbers as segment `text` with `text_style: "label"`; in long tutorials put Remotion's `chapter-card` between chapters and recap with `key-points` (see [[remotion-templates-and-themes]]).
- `captions: "auto"`; the first segment shows the finished result, `dur` 1–2 s (see [[hook-first-3-seconds]]).
- Don't pass generated shots off as the real steps; a missing diagram can be drawn with `ai_image` and labelled as an illustration.
