---
id: cut-on-action
title: 动作剪辑点
title_en: Cutting on action
topic: edit
tags: [剪辑点, 动作, 连贯]
sources: [wuwangzhang1216/DirectorSKILL]
---
动作剪辑点：在一个动作进行到一半时切到下一个镜头，下一个镜头接着把这个动作做完。观众的眼睛跟着动作走，注意不到剪点。这是把两个镜头「缝」在一起最可靠的办法。

## 什么时候用
- 同一个动作跨两个镜头：全景拿起杯子 → 特写喝下去；中景推门 → 门外的人走进来。
- 做饭、开箱、运动、手部操作、转身、坐下、起身。
- 不用：想让观众「感觉到」剪点的时候（风格化跳剪、吓人的突然切换）。

## 怎么做
1. **选动作**：有明确起止的动作，如伸手、转头、开门、倒水、落地。
2. **A 切在动作约 1/3 处**：动作已经开始、正在加速的那段。不要切在动作前后的静止帧上，静止帧上的剪点最明显。
3. **B 从同一动作稍后一点开始**：比 A 结束的位置晚 2~4 帧（0.07~0.13 秒）。眼睛在新画面里找到主体要一点时间，略跳过一点反而显得连贯。B 如果从更早开始，动作就会重复一遍，只在想强调时这么做（比如一记重击放两次）。
4. **景别差两档以上，或者角度换 30° 以上**：全景接特写、中景接近景（景别见 [[shot-sizes]]）。景别太接近，接起来就成了跳剪（见 [[jump-cut]]）。
5. **运动方向一致**：A 里往右走，B 里也往右，不要越轴（见 [[axis-180-rule]]）。
6. **视觉焦点留在画面同一区域**：A 里手在画面右下，B 里手也在右下附近（差不到画面宽度的 15%），眼睛不用找。

## 例子：倒咖啡
| 镜头 | 景别 | 内容 | 剪在哪 |
|---|---|---|---|
| A | 中景 | 拿起壶，开始倾斜 | 壶嘴刚出水的那一帧 |
| B | 特写 | 咖啡落进杯子 | 从出水后约 3 帧开始，杯子快满时切 |
| C | 近景 | 端起杯子、抬头 | 从端起的动作中间开始 |

## 生成镜头时
AI 片段各自独立，要靠提示词让两条片段「演同一个动作」：
- 两条提示词写同一个动作、同一方向、同样的光线和服装（见 [[continuity]]），只换景别。
- 视频模型常常一开始就动，B 的提示词写「先静止半秒，然后……」，给自己留挑入点的余地。
- 人物靠参考图保持一致（见 [[character-consistency]]）。

## 常见错误
- 剪在动作之前或之后的静止画面上。
- B 的动作方向和 A 相反，或者换了一只手。
- 动作重叠太多，看起来像卡了一下。
- 两个镜头景别一样，接起来跳一下。

## 在开拍里
- 用 Bash 抽帧，看动作走到哪了：`mkdir -p /tmp/f && ffmpeg -ss 1.8 -i media/a.mp4 -vf fps=10 -frames:v 8 /tmp/f/a_%02d.jpg`，再用 Read 看这些图。
- A 的出点 = `in + dur × speed`；B 的 `in` 设在同一动作相位再晚 2~4 帧的位置。两段之间用 `trans: "cut"`，不要叠化。
- 再加一个动作声（杯子放下、关门）放进 `sounds`，对准 B 里的动作，剪点更「实」。
- 用一个相同元素连接两个不同镜头的做法见 [[match-cut]]。

<!-- en -->
Cutting on action means cutting in the middle of a movement and letting the next shot finish it. The eye follows the motion across the cut and doesn't notice the cut itself. It is the most reliable way to stitch two shots together.

## When to use it
- One action spanning two shots: a wide shot picks up the cup, a close-up drinks from it; a medium shot pushes the door, the next shot shows someone coming through.
- Cooking, unboxing, sport, hands at work, turning, sitting down, standing up.
- Not when you want the cut to be felt (stylised jump cuts, a shock cut).

## How
1. **Pick the action**: a movement with a clear start and end, such as reaching, turning the head, opening a door, pouring, landing.
2. **Cut shot A about a third of the way into the movement**, once it is under way and speeding up. Never cut on the still frames before or after a movement; cuts on stillness are the most visible.
3. **Start shot B slightly later in the same movement**: 2–4 frames (0.07–0.13 s) after where A left off. The eye needs a moment to find the subject in the new frame, so skipping a little reads as continuous. Starting B earlier repeats part of the action; do that only for emphasis (an impact shown twice).
4. **Change the shot size by at least two steps, or the angle by 30° or more**: wide to close-up, medium to close (sizes in [[shot-sizes]]). Sizes that are too close turn the cut into a jump cut (see [[jump-cut]]).
5. **Keep the direction of motion**: moving right in A, still moving right in B; don't cross the line (see [[axis-180-rule]]).
6. **Keep the point of interest in the same area of the frame**: if the hand is bottom right in A, keep it near bottom right in B (within about 15% of the frame width), so the eye doesn't have to search.

## Example: pouring coffee
| Shot | Size | Content | Where to cut |
|---|---|---|---|
| A | Medium | Lifts the pot, starts to tilt it | The frame the coffee first leaves the spout |
| B | Close-up | Coffee falling into the cup | Start about 3 frames after the pour begins; cut as the cup fills |
| C | Close | Lifts the cup, looks up | Start in the middle of the lift |

## With generated shots
Generated clips don't share a timeline, so the prompts have to make both clips "perform the same action":
- Write the same action, direction, light and wardrobe into both prompts (see [[continuity]]) and change only the shot size.
- The video model tends to start moving at once; in B's prompt write "holds still for half a second, then…" so you have room to choose the in-point.
- Keep the person consistent with reference images (see [[character-consistency]]).

## Common mistakes
- Cutting on the still frames before or after the action.
- B's movement running the other way, or using the other hand.
- Too much overlap, so the action looks like it stutters.
- Both shots the same size, so the cut jumps.

## In 开拍
- Pull frames with Bash to see where the action is: `mkdir -p /tmp/f && ffmpeg -ss 1.8 -i media/a.mp4 -vf fps=10 -frames:v 8 /tmp/f/a_%02d.jpg`, then look at them with Read.
- A's out-point is `in + dur × speed`; set B's `in` at the same phase of the action plus 2–4 frames. Join them with `trans: "cut"`, never a dissolve.
- Add the action's sound (a cup set down, a door closing) in `sounds`, timed to the action in B; it makes the cut land.
- Joining two different shots through one shared element is covered in [[match-cut]].
