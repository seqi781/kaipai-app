---
id: jump-cut
title: 跳剪
title_en: Jump cuts
topic: edit
tags: [跳剪, 口播, 去停顿]
sources: [appariciojunior/video-editor-skills, kurbaitaev/ghost-editor, nateherkai/herk-edit-kit, Agentchengfeng/chengfeng-videocut-skills]
---
跳剪：同一个机位、同一景别里剪掉中间一段，人物「跳」一下。在口播里，它是去掉停顿和口误的标准做法，观众早就习惯了；当风格用时，它能表现时间流逝，或者紧张、兴奋的劲头。

## 什么时候用
- 口播、采访：去停顿、去口误、去重说（细则见 [[cutting-dead-air]]）。
- 同一机位表现时间过去：装修、收拾行李、一天里的变化，机位不动，只有东西在变。
- 喜剧、情绪：连续几下跳剪表现焦躁。
- 不用：剧情里需要连续感的地方，改用插入镜头或者换景别。

## 怎么做
1. **剪在句子或短语的边界**，绝不剪在词中间。每块保留第一个字前约 0.1 秒、最后一个字后 0.15~0.3 秒（字的尾音比转写的时间戳长）。
2. **句间留气口**：0.15~0.3 秒，不要剪到 0，太紧像机器在说话。
3. **要么坦然接受，要么换景别**：接缝处交替用 100% 和放大 107%~115% 的画面，观众会把它读成「换了一台机器」（见 [[punch-in-zoom]]）。一来一回地交替，不要每一刀都往里推。
4. **人动得多就盖住**：接缝两边头的位置差很多时跳得难看，用 B-roll 或推近盖住（见 [[b-roll]]）。
5. **时间流逝型**：机位锁死，每一步 0.5~1.5 秒，变化的东西放在画面中间。

## 例子
| 原始 | 处理 |
|---|---|
| 「今天讲三个……（停 1.4 秒）三个省钱的办法」 | 删掉前面没说完的「三个……」和停顿，留后面完整的一遍（删前保后） |
| 句间停 0.9 秒 | 留 0.2 秒 |
| 句中想词停 0.3 秒 | 留着，这是说话的节奏 |
| 第一遍说错，第二遍说对 | 留第二遍，第一遍整句删 |
| 接缝 1 → 2 → 3 | 画面 100% → 110% → 100% |

## 常见错误
- 剪在词中间，或者把字的尾音剪掉。
- 每个接缝都往里推，越推越近，像在抽搐。
- 把语气上的重复（「非常、非常重要」）当口吃剪掉。
- 为了省时间把语速加快。口播绝不加速。

## 在开拍里
- 先 `transcribe`（`hint` 填人名、术语），再按句子挑出要留的时间段，调用 `talk_cut(file, keep, pause=0.5)`：它去掉 `keep` 范围里 0.5 秒及以上的停顿（`pause` 可调），每个剪点前留 0.1 秒、后留 0.15 秒，返回能直接放进剪辑单的 `segs`。
- 交替景别：剪辑单没有「静态放大」参数，有三种做法。偶数段加 `move: "in"`（这一段里从 100% 慢推到 115%）；或者 `move: "out"`（一切进来就是 115%，再慢慢松回 100%，像推近了一下）；或者先用 Bash 做一份裁切放大的副本（命令见 [[punch-in-zoom]]），偶数段把 `src` 换成副本，`in`、`dur` 不变。
- 字幕用 `captions: "auto"`，重新剪也会跟着对上。
- 这种形式的整体做法见 [[talking-head]]。

<!-- en -->
A jump cut removes a stretch from the middle of one shot at the same framing, so the subject visibly jumps. In talking-head videos it is the standard way to take out pauses and slips, and viewers are used to it; used as a style it shows time passing, or nervous, excited energy.

## When to use it
- Talking heads and interviews: removing pauses, slips and retakes (details in [[cutting-dead-air]]).
- Time passing at one camera position: renovating, packing, a day changing; the camera stays put and only things change.
- Comedy and emotion: a run of jump cuts shows restlessness.
- Not in a scene that should feel continuous; use an insert or change the shot size instead.

## How
1. **Cut at sentence or phrase boundaries**, never inside a word. Keep about 0.1 s before the first word and 0.15–0.3 s after the last (a word's tail rings on past its transcript timestamp).
2. **Leave a breath between sentences**: 0.15–0.3 s, not zero; any tighter sounds like a machine talking.
3. **Either own the jump or change the framing**: at the joins alternate between 100% and a 107–115% enlargement, and viewers read it as a second camera (see [[punch-in-zoom]]). Go back and forth; don't push further in at every cut.
4. **Cover it when the speaker moves a lot**: if the head position differs a lot on either side of a join, the jump looks ugly; cover it with B-roll or a punch-in (see [[b-roll]]).
5. **Time-passing jumps**: lock the camera, 0.5–1.5 s per step, keep what changes in the middle of the frame.

## Example
| Raw | Edit |
|---|---|
| "Today, three… (1.4 s pause) three ways to save money" | Delete the unfinished "three…" and the pause; keep the later complete take |
| 0.9 s pause between sentences | Keep 0.2 s |
| 0.3 s pause mid-sentence while thinking | Keep it: that's the rhythm of speech |
| Wrong the first time, right the second | Keep the second take, delete the whole first sentence |
| Joins 1 → 2 → 3 | Picture 100% → 110% → 100% |

## Common mistakes
- Cutting inside a word, or clipping its tail.
- Pushing in at every join until the speaker seems to twitch.
- Cutting emphatic repetition ("really, really important") as if it were a stutter.
- Speeding the speech up to save time. Never speed up someone talking.

## In 开拍
- Run `transcribe` first (put names and terms in `hint`), choose the time spans to keep sentence by sentence, then call `talk_cut(file, keep, pause=0.5)`: it removes pauses of 0.5 s or more inside the `keep` spans (`pause` is adjustable), leaves 0.1 s before and 0.15 s after every cut, and returns `segs` ready for the cut.
- Alternating framing: the cut has no static zoom parameter, so there are three ways. Give every other segment `move: "in"` (a slow push from 100% to 115% across the segment); or `move: "out"` (it starts at 115% and eases back to 100%, so the cut reads as a punch-in); or make a cropped, enlarged copy once with Bash (command in [[punch-in-zoom]]) and point every other segment's `src` at it with the same `in` and `dur`.
- Use `captions: "auto"` for subtitles; they stay in sync when you re-cut.
- The whole format is covered in [[talking-head]].
