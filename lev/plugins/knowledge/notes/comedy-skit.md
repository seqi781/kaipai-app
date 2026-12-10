---
id: comedy-skit
title: 段子与搞笑
title_en: Comedy skits
topic: format
tags: [搞笑, 段子, 节奏]
sources: [wuwangzhang1216/DirectorSKILL, vyralcontent/content-skills]
---
段子是一个建立在一个笑点上的短场景：**铺垫 → 停顿 → 包袱 → 反应**。好不好笑一半在剧本，一半在剪辑的时机：早几帧、晚半秒，效果完全不同。

## 结构（15~30 秒；梗图式 5~15 秒）
| 节拍 | 时长 | 做什么 |
|---|---|---|
| 前提 | 0~2 秒 | 一句话或一行字交代情境，观众立刻知道「这是什么场面」 |
| 铺垫 | 到结尾前 5 秒左右 | 用「三」的规律：两次正常，第三次打破 |
| 包袱 | 一句或一个动作 | 越短越好，最后一个词才是笑点 |
| 反应 | 1~2 秒 | 另一个人的脸，观众跟着他笑（见 [[reaction-shots]]） |
| 补刀 | 可选 | 一个更小的笑点，或接回开头的循环 |

## 拍法
- **大景别、固定机位、景深够、光平**：笑点要看得清楚，包袱期间镜头不动。
- 能放在一个画面里的反应，就放在同一个画面（说的人和听的人同框），比切过去更准。
- 一人分饰两角：换衣服、换站位，第一次出场用字幕标「老板」「我」。

## 时机（剪辑决定的）
- 包袱说完**早 4~8 帧**切走，笑点更响；多停半秒，就变成尴尬的笑——两种都可以用，但要是故意的。
- 包袱前的停顿要留：那是观众「预感」的时间（见 [[silence-and-contrast]]）。
- 包袱下面不垫音乐；音效放在包袱**之后**，不要压在台词上。
- 字幕跟着说话出现，不能提前把包袱亮出来。

## 常见错误
- 铺垫太长，观众没耐心等到包袱。
- 音乐盖住了包袱那句话。
- 包袱时镜头在动、在推。
- 解释笑点，或者反应停太久。
- 字幕提前剧透。

## 在开拍里
- 用户的素材：`transcribe` 后用 `talk_cut` 去掉多余的停顿，但包袱前的停顿要留：`pause` 设到 0.8~1，或者剪完后用 `cut_edit` 把包袱前那段的 `dur` 加长一点（见 [[cutting-dead-air]]）。
- 包袱后切到反应镜头；反应段 1~2 秒。
- `captions: "auto"`：字幕按说话的时间出现，不会提前剧透。音效放 `sounds`，`start` 放在包袱说完之后。
- 包袱那一段可以 `move: "in"` 推近，但要在包袱说出之前或之后，不要在说的时候推。
- 生成：把整个场景的大全景作为**一条**生成，时机交给剪辑来做；不要让模型生成摔倒、撞头这类肢体笑料（动作会坏）。台词写进提示词（见 [[dialogue-and-lipsync]]），或者用 `ai_voice` 配音。
- POV 形式的段子见 [[pov-video]]；包袱和反转的写法见 [[payoff-and-twist]]。

<!-- en -->
A skit is a short scene built on one joke: **setup → pause → punchline → reaction**. Half of the laugh is the writing and half is the timing of the cut: a few frames early or half a second late changes everything.

## Structure (15–30 s; meme-style 5–15 s)
| Beat | Length | What |
|---|---|---|
| Premise | 0–2 s | One line or one caption sets the situation; viewers instantly know what kind of scene it is |
| Setup | until about 5 s from the end | The rule of three: twice normal, the third time breaks |
| Punchline | one line or one action | The shorter the better; the laugh is on the last word |
| Reaction | 1–2 s | The other person's face; viewers laugh with them (see [[reaction-shots]]) |
| Tag | optional | A smaller extra joke, or a loop back to the start |

## Shooting
- **Wide, locked off, deep focus, flat light**: the joke must read clearly, and the camera doesn't move during it.
- If the reaction can be in the same frame (speaker and listener together), keep it there: it lands more precisely than cutting to it.
- One person playing two roles: change clothes and sides, and label them on first appearance ("Boss", "Me").

## Timing (decided in the edit)
- Cut away **4–8 frames early** after the punchline and the laugh is bigger; hold half a second longer and it turns into an awkward laugh. Both are usable, as long as it's on purpose.
- Keep the pause before the punchline: that is when the audience senses it coming (see [[silence-and-contrast]]).
- No music under the punchline; put a sound effect **after** it, never over the line.
- Captions appear with the speech and never give the punchline away early.

## Common mistakes
- A setup so long that viewers leave before the punchline.
- Music burying the punchline.
- The camera moving or pushing in during the joke.
- Explaining the joke, or holding the reaction too long.
- Captions spoiling the punchline.

## In 开拍
- The user's footage: `transcribe`, then `talk_cut` to remove extra pauses, but keep the one before the punchline: set `pause` to 0.8–1, or afterwards use `cut_edit` to lengthen the `dur` of the segment before the punchline a little (see [[cutting-dead-air]]).
- Cut to the reaction after the punchline; reaction segments 1–2 s.
- `captions: "auto"`: captions appear with the speech, so they can't spoil the joke. Effects go in `sounds` with `start` after the punchline is said.
- The punchline segment can push in with `move: "in"`, but put that before or after the line, not while it's said.
- Generation: make the whole scene's wide as **one** clip and build the timing in the edit; don't ask the model for pratfalls or head bumps (physical gags break). Put the lines in the prompt (see [[dialogue-and-lipsync]]) or voice them with `ai_voice`.
- For skits in POV form see [[pov-video]]; for writing punchlines and twists see [[payoff-and-twist]].
