---
id: one-shot-per-clip
title: 一条一个镜头
title_en: One shot per clip
topic: prompt
tags: [分镜, 剪辑, 视频生成]
sources: [masonmosen/muse-video-prompt-skill, wuwangzhang1216/DirectorSKILL]
---
一条生成的片段只拍**一个镜头**，提示词里不写「切到」「镜头切换」。要几个镜头，就生成几条，在剪辑单里剪起来。

## 为什么
- 片段里的硬切不可靠：切过去以后脸可能换了一个人，衣服和光也跟着变。开拍用的 Muse 模型就有这个问题（见 [[model-notes-muse]]）。
- 切点的时机和长度由模型决定，没法对准音乐和台词。
- 一条里镜头越多，每个镜头分到的时间越少，动作做不完。
- 分开生成，每个镜头都能单独重做，不用整条重来。

## 怎么拆
1. 从镜头表出发（见 [[shot-list]]）：一行一个镜头，一个镜头一条提示词。
2. 拆在转折点：动作方向、情绪、地点变化的地方。
3. 相邻两个镜头要有明显差别：景别差两级（中景到特写），或机位角度变 30 度以上。差得太少，接起来像跳帧。
4. 每条都写完整的环境、人物和风格：模型不知道「上一条」是什么。人物描述和风格块逐字复用。
5. 连续动作分成两个镜头时（伸手拿杯子 → 手握住杯子的特写），上一条的结束状态就是下一条的开始，剪的时候切在动作中间（见 [[cut-on-action]]）。

例：「她走到门前，犹豫，然后转身离开。」
| 镜头 | 时长 | 景别和运镜 | 内容 |
|---|---|---|---|
| 1 | 4 秒 | 中景，固定 | 她走到门前停下，右手抬起，停在门把前 |
| 2 | 3 秒 | 手部特写，固定 | 手指碰到门把，停住，慢慢缩回 |
| 3 | 4 秒 | 远景，固定 | 她转身，沿着走廊走远 |

三条各自是一个完整的提示词，一次发出去。

## 例外
- 不需要人物一致的快速蒙太奇（几个物件的细节一闪而过）：可以试一条里写「快速切换的几个细节特写」，但做好重来的准备。
- 一镜到底本身就是目的：写「一个连续镜头，不切换画面」，并减少动作。
- Seedance 这类原生支持多镜头的模型可以在一条里写几个镜头（见 [[model-notes-seedance]]），但开拍现在用的 Muse 不适合。

## 常见错误
- 一条 10 秒写四个镜头、三个场景。
- 拆开以后，每条只写「她继续走」，没有环境和人物描述。
- 两个镜头景别差不多，接起来像卡了一下。

## 在开拍里
- 先出所有首帧，再用 `ai_videos` 一次发出去（最多 12 条，同时生成 8 条）。
- 在剪辑单里按顺序排 `segs`，用 `in` 和 `dur` 剪掉每条开头和结尾多余的部分；镜头之间默认 `trans: "cut"`，需要时才用 `"fade"` 等（见 [[transitions]]）。
- 镜头之间的连贯检查见 [[continuity]]，整个流程见 [[ai-generation-pipeline]]，长动作怎么分段见 [[timeline-prompting]]。

<!-- en -->
Each generated clip holds **one shot**. Don't write "cut to" or "the camera switches to" into a prompt. If the scene needs several shots, generate several clips and cut them together in the cut.

## Why
- Hard cuts inside a clip are unreliable: after the cut the face may belong to someone else, and the clothes and light change too. The Muse model 开拍 uses behaves this way (see [[model-notes-muse]]).
- The model decides where the cut falls and how long each part runs, so you can't line cuts up with music or lines.
- The more shots in one clip, the less time each gets, and actions don't finish.
- Separate clips can be redone one at a time instead of regenerating everything.

## How to split
1. Start from the shot list (see [[shot-list]]): one row per shot, one prompt per shot.
2. Split at turning points: where the direction of action, the emotion or the place changes.
3. Make neighbouring shots clearly different: two steps in shot size (medium to close-up) or at least 30° of camera angle. Smaller changes look like a skipped frame.
4. Write each prompt complete with place, person and style; the model has no idea what "the previous clip" was. Paste the identity string and the style block word for word.
5. When one continuous action spans two shots (reaching for the cup → close-up of the hand closing on it), the end state of the first is the start of the second, and you cut in the middle of the motion (see [[cut-on-action]]).

Example: "She walks to the door, hesitates, then turns away."
| Shot | Length | Size and camera | Content |
|---|---|---|---|
| 1 | 4 s | Medium, locked | She reaches the door and stops, right hand raised short of the handle |
| 2 | 3 s | Insert on the hand, locked | Her fingers touch the handle, pause, slowly draw back |
| 3 | 4 s | Wide, locked | She turns and walks away down the corridor |

Three complete prompts, sent in one batch.

## Exceptions
- Fast montages where nobody has to stay the same (flashes of object details): you can try "a quick series of detail close-ups" in one clip, but be ready to redo it.
- A one-take is the point of the shot: write "one continuous shot, no cuts" and cut down the action.
- Models built for multi-shot clips, such as Seedance, can take several shots in one prompt (see [[model-notes-seedance]]); the Muse model in 开拍 can't do that well.

## Common mistakes
- Four shots and three locations in one 10 s clip.
- After splitting, prompts that just say "she keeps walking" with no place or person.
- Two shots at nearly the same size, so the join looks like a stutter.

## In 开拍
- Make all the starting frames, then send the clips in one `ai_videos` call (up to 12, 8 generating at once).
- Lay them out in order as `segs` in the cut, trimming the head and tail of each with `in` and `dur`; use the default `trans: "cut"` between shots and `"fade"` and the rest only when needed (see [[transitions]]).
- Continuity between shots: [[continuity]]; the whole pipeline: [[ai-generation-pipeline]]; splitting long actions into beats: [[timeline-prompting]].
