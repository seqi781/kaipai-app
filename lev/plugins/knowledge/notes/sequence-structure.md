---
id: sequence-structure
title: 段落结构
title_en: Sequences
topic: edit
tags: [段落, 结构, 剪辑]
sources: [wuwangzhang1216/DirectorSKILL]
---
段落（sequence）是一组共同完成一件事的镜头：一场戏、一个步骤、一个观点。一条视频就是一串段落。每个段落有开头（交代）、中间（展开）和收尾（一个「落点」），并且把整条片子往前推一步。

## 什么时候想这件事
- 超过约 15 秒的片子都要想：60 秒的短视频一般 3~6 个段落；清单类一项一个段落；剧情一个情节点一个段落。
- 粗剪时先按段落排，再排段落里的镜头（见 [[rough-to-fine-cut]]）。

## 怎么做
1. **一个段落只做一件事**，用一句话写下它的任务：「展示问题」「第一个方法」「结果」。
2. **晚进早出**：段落尽量从事情已经在发生的地方开始，意思一到就离开。
3. **经典镜头顺序**：交代（全景，见 [[establishing-shot]]）→ 展开（中景、近景）→ 细节或情绪（特写）→ 落点。短视频常常省掉或压短交代镜头（0.5~1 秒），甚至先给细节、再揭示环境。
4. **落点**：每个段落收在一个清楚的点上，比如一个反应、一句包袱、一个结果、一个停住的镜头、一声重音，再进下一段（见 [[payoff-and-twist]]）。
5. **段落之间要有明显的变化**：换地点、音乐换段、景别大变、一张章节字卡、一个声音桥，让观众感到「新的一章」；段落内部保持连贯。
6. **段落之间的节奏要交替**：快、慢、快；各段长度也不要一样。
7. **交叉剪辑**：两条线交替推进（A/B），越接近交汇，交替得越快（3 个镜头对 3 个 → 2 对 2 → 1 对 1），最后在同一个画面或同一个声音上汇合。

## 例子：约 42 秒的去污笔广告，4 个段落
| 段落 | 任务 | 镜头 | 时长 | 落点 |
|---|---|---|---|---|
| 1 钩子 | 提出问题 | 特写：咖啡洒在白衬衫上 | 4 秒 | 「又毁了一件。」+ 一声叹气 |
| 2 解决 | 产品出场 | 拿笔 → 涂 → 擦 → 污渍消失 | 12 秒 | 污渍消失后停 1 秒 |
| 3 证明 | 三种污渍 | 红酒、油渍、圆珠笔各一组 | 18 秒 | 三件干净衬衫并排 |
| 4 行动 | 价格和号召 | 产品 + 价格 + 字 | 8 秒 | 价格落定的一声 |

整体结构的套路见 [[three-act-short]]；清单类见 [[listicle-structure]]。

## 常见错误
- 一个段落塞好几件事，观众不知道这段在说什么。
- 段落没有落点，镜头就这么流到下一段。
- 每段都从全景交代开始，又慢又像。
- 段落之间没有变化，十几个镜头糊成一大段。

## 在开拍里
- 剪辑单没有「段落」这一级，用段的 `id` 顺序和 `why` 标出来，比如 `why` 写「段落 2 解决：涂上去」。
- 用 `cut_edit` 的 `move` 整体挪动一个段落里的段（一段一段挪，顺序保持）。
- 段落开头可以用 Remotion 的 `chapter-card` 或一个文字叠加层；段落之间的音乐变化，可以把第二段音乐放进 `sounds`。
- 段落之间的转场见 [[transitions]]。

<!-- en -->
A sequence is a group of shots that together do one job: a scene, a step, a point. A video is a chain of sequences. Each one has an opening (orientation), a middle (development) and an ending (a "button"), and moves the whole video one step forward.

## When to think about it
- In anything longer than about 15 seconds: a 60-second short usually has 3–6 sequences; a list video one per item; a story one per plot beat.
- In the rough cut, order the sequences first, then the shots inside them (see [[rough-to-fine-cut]]).

## How
1. **One job per sequence**, written down in a sentence: "show the problem", "first method", "the result".
2. **Enter late, leave early**: start the sequence where things are already happening and leave as soon as its point is made.
3. **The classic shot order**: establish (wide, see [[establishing-shot]]) → develop (medium, closer) → detail or emotion (close-up) → button. Shorts often skip or shorten the establishing shot (0.5–1 s), or even start on a detail and reveal the setting later.
4. **The button**: end every sequence on a clear point, such as a reaction, a punchline, a result, a held shot, an accent in the sound, before moving on (see [[payoff-and-twist]]).
5. **Change clearly between sequences**: a new location, a new music section, a big change in shot size, a chapter card, a sound bridge, so viewers feel a new chapter; keep continuity inside a sequence.
6. **Alternate the energy**: fast, slow, fast, and don't make the sequences all the same length.
7. **Cross-cutting**: two lines alternate (A/B) and the alternation speeds up as they converge (3 shots against 3 → 2 against 2 → 1 against 1), until they meet in one shared image or sound.

## Example: a stain-remover pen ad, about 42 seconds, 4 sequences
| Sequence | Job | Shots | Length | Button |
|---|---|---|---|---|
| 1 Hook | State the problem | Close-up: coffee spills on a white shirt | 4 s | "Ruined another one." + a sigh |
| 2 Solution | Introduce the product | Pen out → apply → wipe → stain gone | 12 s | Hold 1 s on the clean spot |
| 3 Proof | Three kinds of stain | Wine, grease, ballpoint, one set each | 18 s | Three clean shirts side by side |
| 4 Action | Price and call | Product + price + text | 8 s | A sound as the price lands |

Overall story shapes are in [[three-act-short]]; list videos in [[listicle-structure]].

## Common mistakes
- One sequence trying to do several things, so viewers can't tell what it's about.
- No button: the shots just drift into the next sequence.
- Every sequence opening on a wide establishing shot, slow and repetitive.
- No change between sequences, so a dozen shots blur into one long stretch.

## In 开拍
- The cut has no "sequence" level; mark sequences with the order of segment `id`s and their `why`, e.g. a `why` of "Sequence 2, solution: applying the pen".
- Move a whole sequence with `cut_edit`'s `move` op, one segment at a time, keeping their order.
- Open a sequence with Remotion's `chapter-card` or a text overlay; for a change of music between sequences, put the second piece of music in `sounds`.
- Transitions between sequences: [[transitions]].
