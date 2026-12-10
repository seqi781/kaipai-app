---
id: open-loops
title: 开环与悬念
title_en: Open loops and suspense
topic: story
tags: [悬念, 开环, 留存]
sources: [vyralcontent/content-skills, Jakeschincariol/youtube-agent-skill, yaxeen/storytelling-skills, lixiaoxiao9888-create/short-drama-factory, Shanyin-ai/shanyin-screenwriting-master]
---
开环是一个先打开、答应稍后再关上的问题或线索。[[curiosity-gap]] 讲的是一个缺口，开环讲的是怎么把好几个缺口接起来：旧的关上之前，新的已经打开，观众手里永远攥着一个没解开的问题。悬念则是观众知道某件事可能发生、在等它发生。

## 什么时候用
- 20 秒以上的视频都用得上：故事、讲解、测评、长视频、短剧每一集的结尾。
- 7~10 秒的循环短视频只需要一个缺口，不用叠。

## 怎么做
1. **永远留一个开着的**：关一个环之前（或同时）打开下一个。所有环都关了，视频也该结束了。
2. **往前指**：「但这还不是最怪的」「先说一个前提」。「先说……」拖延答案，拖延的这段本身必须好看，不能拿来凑时长。
3. **先闪一下结果**：开头给 0.5~1 秒的结局画面，再回到开始，观众等着看「怎么变成那样」。前后对比类就是这么做的。
4. **中段再钩一次**：视频进行到 40%~60% 是最容易流失的地方，在这里开一个新环（「问题来了……」）。60 秒的视频大约在 25~28 秒。
5. **按时关上**：小环开了之后 10~20 秒内关，主环留到最后 10~15 秒（经验值）。开太久不关，观众觉得被耍。
6. **首尾呼应**：最后一句或最后一个画面回到开头，主环正式关上。

## 悬念的三种做法
- **连环扣**：解开一个，马上冒出下一个，一个接一个往下拽。
- **先蓄力再放**：揭晓前铺三层，例如三个人试过都失败，第四个才成功。
- **让观众知道主角不知道的事**：先给观众看桌子底下的炸弹，再让人物在桌边聊天，观众比人物还紧张。

短剧每集结尾的常用卡点：真相揭开前一秒、危险发生的那一刻、一句 5~11 字的反差狠话、一个二选一。卡完直接黑场结束。

## 例子：60 秒，二手相机
| 秒 | 发生什么 | 环 |
|---|---|---|
| 0~3 | 「300 块收的二手相机，卖家说坏了。」 | 开 A：能修好吗？ |
| 3~10 | 拆开机身，「里面有个不该有的东西。」 | 开 B：是什么？ |
| 10~20 | 拆出一卷没取出的胶卷 | 关 B，开 C：拍了什么？ |
| 20~28 | 修快门，「问题来了：这卷胶卷过期 20 年了。」 | 中段再钩 |
| 28~50 | 送去冲洗，修好镜头，一步步推进 | 给进展 |
| 50~57 | 冲出 6 张照片；相机按下快门，响了 | 关 C，关 A |
| 57~60 | 用这台相机拍下第一张新照片 | 首尾呼应 |

## 常见错误
- 开了不关：评论区会问「所以后来呢？」，下一条也不信你了。
- 同时开三个以上互不相关的环，观众乱了。
- 用「先说……」「看到最后」凑时长，最后什么都没有。
- 前半段把环全关完，后半段一马平川。

## 在开拍里
- 剪之前在方案里列一张环表（环、第几秒开、第几秒关），每一行对应到片段 id；对照 [[retention-curve]] 看中段有没有再钩一次。
- 先闪结果：把结局镜头剪成 0.5~1 秒的第一个片段，后一个片段加 `text: "3 小时前"`、`text_style: "label"`。
- 短剧和系列每集的结尾，最后一个片段用 `trans: "cut"` 硬切结束，或者 `trans: "black"` 配很短的 `trans_dur`（0.1~0.2 秒）切黑；不要慢慢淡出，那会把悬念放掉。人物冲突怎么写见 [[character-and-conflict]]，揭晓怎么给见 [[payoff-and-twist]]。

<!-- en -->
An open loop is a question or thread you open now and promise to close later. [[curiosity-gap]] is about a single gap; open loops are about chaining several: the next one is already open before the last one closes, so the viewer is always holding an unanswered question. Suspense is the viewer knowing something might happen and waiting for it.

## When to use it
- In anything over about 20 seconds: stories, explainers, reviews, long-form, and the end of every short-drama episode.
- A 7–10 second loop video needs one gap, not a stack.

## How
1. **Always keep one open.** Open the next loop before (or as) you close one. When every loop is closed, the video should end.
2. **Point forward.** "But that's not even the strange part." "First, one thing you need to know." A "but first" delays the answer, so the delay itself must be worth watching, never padding.
3. **Flash the result.** Show 0.5–1 s of the ending up front, then go back to the start; viewers wait to see how it got there. Before/after videos work this way.
4. **Re-hook in the middle.** Around 40–60% of the runtime is where people leave most; open a new loop there ("Here's the problem..."). In a 60-second video that's about 25–28 s.
5. **Close on time.** As a rule of thumb, close small loops within 10–20 s of opening them and keep the main loop for the last 10–15 s. A loop left open too long feels like a con.
6. **Bookend.** Let the last line or image return to the opening, which formally closes the main loop.

## Three ways to build suspense
- **Chain them**: each answer immediately raises the next question.
- **Build before the release**: stack three layers before the reveal, e.g. three people try and fail, the fourth succeeds.
- **Tell the audience what the character doesn't know**: show the bomb under the table, then let the characters chat beside it. The audience is tenser than the people on screen.

Common end-of-episode cliffhangers in short drama: one second before the truth comes out, the instant danger hits, one sharp reversal line of a few words, a forced choice between two. Then cut straight to black.

## Example: 60 seconds, a second-hand camera
| Seconds | What happens | Loop |
|---|---|---|
| 0–3 | "Got this camera for $40. The seller says it's broken." | Open A: can it be fixed? |
| 3–10 | Body opened: "There's something in here that shouldn't be." | Open B: what is it? |
| 10–20 | A roll of film that was never taken out | Close B, open C: what's on it? |
| 20–28 | Fixing the shutter: "Problem: this film expired 20 years ago." | Mid-video re-hook |
| 28–50 | Film sent off, lens repaired, step by step | Progress |
| 50–57 | Six photos come back; the shutter clicks | Close C, close A |
| 57–60 | The first new photo taken with the camera | Bookend |

## Common mistakes
- Opening loops and never closing them: the comments ask "so what happened?" and viewers stop trusting your next video.
- Three or more unrelated loops open at once: viewers get lost.
- Using "but first" or "stay till the end" as filler, with nothing at the end.
- Closing every loop in the first half and leaving the second half flat.

## In 开拍
- Before cutting, put a loop table in the plan (loop, second it opens, second it closes) and tie each row to segment ids; check against [[retention-curve]] that there's a re-hook in the middle.
- Flash the result: cut the ending shot into a 0.5–1 s first segment, and give the next segment `text: "3 hours earlier"` with `text_style: "label"`.
- For short-drama and series episodes, end the last segment with `trans: "cut"` (a hard stop) or `trans: "black"` with a very short `trans_dur` (0.1–0.2 s); never a slow fade, which lets the suspense out. For writing the conflict see [[character-and-conflict]]; for delivering the reveal, [[payoff-and-twist]].
