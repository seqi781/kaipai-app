---
id: prompt-iteration
title: 迭代与重生成
title_en: Iterating and regenerating
topic: prompt
tags: [返修, 重生成, 预算]
sources: [wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, masonmosen/muse-video-prompt-skill]
---
生成的片子不对时，最常见的错误是原样再抽一次，或者把提示词改得面目全非。正确的做法像修 bug：**先说清错在哪、从第几秒开始，再只改一处。**

## 第一步：看清楚
- 从片段里均匀抽 16~20 帧拼成一张联系表来看；有台词的用 `transcribe` 核对说了什么。
- 把感觉翻译成现象：「看着假」→ 东西没有重量、动作发飘、光在变；「AI 感」→ 形状在融化、手和眼睛坏了；「廉价」→ 速度不对、光太平。「无聊」不是生成的问题，是镜头设计的问题。
- 记下从第几秒开始坏：一开始就错，多半是首帧或构图；后半段才错，是片子太长、模型撑不住；正好在某个切点出错，是片内切镜。

## 第二步：找原因，只改一处
| 现象 | 常见原因 | 改什么 |
|---|---|---|
| 几乎不动，只有慢慢推近 | 形容词多、动作少 | 写具体的动作和结尾状态 |
| 动作没做完就结束 | 没写结尾，动作太多 | 加结尾状态，减动作或加时长 |
| 换脸、换衣服 | 片子太长、转头、提示词又描述了一遍外貌 | 缩到 3~5 秒，删外貌描述让首帧做主，转头幅度改小 |
| 形状融化、手坏了 | 动作快、人多、手上的细活 | 景别推近一级，只留一个动作，镜头固定 |
| 镜头乱动、漂 | 两种运镜，或者没写运镜 | 只留一种，或写「镜头完全不动」 |
| 多出人或东西 | 没写数量 | 「画面里只有她一个人」 |
| 出现字和 Logo | 场景里有招牌、屏幕、包装 | 写成空白，或重做首帧（见 [[no-text-in-generations]]） |
| 颜色、方向不对 | 词太含糊 | 写死：「深灰，不偏蓝」「从画左走到画右」 |
| 动作挤在前面 | Muse 会提前 | 关键时刻往后写，结尾留 1 秒（见 [[model-notes-muse]]） |

一次只改一处，并记下改了什么，不然分不清是哪一处起的作用。一条片子同时有两三种问题，通常是同一个上游原因（太长、太满、景别太远），先改那个。

## 第三步：下结论
1. **留用**：观众注意不到的小问题，就用。
2. **剪辑里修**：坏的只是头尾几帧，用 `in`、`dur` 剪掉；边上的问题用 `focus` 裁掉；节奏不对用 `speed`；用插入镜头盖住（见 [[b-roll]]）。剪掉半秒比再生成一次划算。
3. **原样重抽**：问题时有时无（偶尔一只手坏了）。最多抽 2 次；两次错得一样，说明是提示词或首帧的问题，再抽也没用。
4. **改提示词**：问题是确定的，按上表改一处。
5. **改拍法**：同一个设计失败 3 次，就别再改措辞，换镜头：时长缩短一半、推近一级、只留一个动作、拆成两条、用反应镜头或插入镜头代替、让动作发生在画外只拍结果。
6. **删掉这个镜头**：一个镜头花掉的钱和时间明显超过它的分量（比如超过整批预算的一成，经验值），而且别的镜头能讲清这一拍，就删。

## 省钱
- 先用 3~5 秒的短片段试动作（¥0.15~0.25），行了再做 10 秒的。
- 先修首帧再修视频：图 ¥0.03，视频 ¥0.25 起（见 [[starting-frame-first]]）。
- 每个镜头记一行：第几次、改了什么、结果、结论。用户问花了多少，也能答上来（见 [[budget-and-cost]]）。

## 在开拍里
- 看片：`mkdir -p .lev/review && ffmpeg -v error -i media/s03.mp4 -vf "fps=4,scale=240:-1,tile=5x4" -frames:v 1 .lev/review/s03.jpg`（5 秒的片段抽 20 帧），再用 Read 看图。
- 被拒绝时：`upstream_rejected` 改提示词或图，`content_policy_violation` 不重试、告诉用户（见 [[constraints-and-negatives]]）。
- 镜头之间接不上的检查见 [[continuity]]；交付前的整体检查见 [[review-checklist]]。

<!-- en -->
When a clip comes back wrong, the usual mistakes are re-rolling the same prompt or rewriting it beyond recognition. Treat it like a bug: **say what is wrong and from which second, then change one thing.**

## Step 1: look properly
- Pull 16–20 evenly spaced frames into one contact sheet and look at it; for clips with dialogue, check what was said with `transcribe`.
- Turn feelings into observations: "looks fake" → no weight, floaty motion, light that changes; "looks like AI" → melting shapes, broken hands or eyes; "looks cheap" → wrong speed, flat light. "Boring" is not a generation failure; it is a shot-design problem.
- Note when it goes wrong: wrong from the first frame usually means the starting frame or composition; going wrong late means the clip is too long for the model to hold; going wrong at a cut means a cut inside the clip.

## Step 2: find the cause, change one thing
| Symptom | Usual cause | Change |
|---|---|---|
| Barely moves, just a slow zoom | Many adjectives, few actions | Write concrete actions and an end state |
| Ends before the action finishes | No end state, too many actions | Add an end state; fewer actions or a longer clip |
| Face or clothes change | Clip too long, head turns, looks re-described in the prompt | Cut to 3–5 s, drop appearance words so the frame leads, smaller head turns |
| Shapes melt, hands break | Fast motion, many people, fine hand work | One size closer, one action only, locked camera |
| Camera wanders or drifts | Two moves, or no camera instruction | Keep one, or write "the camera does not move at all" |
| Extra people or objects | No count given | "She is the only person in frame" |
| Text or logos appear | Signs, screens, packaging in the scene | Make them blank, or remake the frame (see [[no-text-in-generations]]) |
| Wrong colour or direction | Vague words | Pin it: "dark grey, no blue cast", "walks from frame left to frame right" |
| Actions bunched early | Muse runs early | Write key moments later, leave a second at the end (see [[model-notes-muse]]) |

Change one thing per attempt and write down what changed, or you won't know what worked. When a clip shows two or three problems at once, they usually share one upstream cause (too long, too busy, too wide); fix that first.

## Step 3: decide
1. **Keep**: a flaw the viewer won't notice is fine.
2. **Fix in the cut**: if only the first or last frames are bad, trim with `in` and `dur`; crop away edge problems with `focus`; fix pacing with `speed`; cover it with an insert (see [[b-roll]]). Trimming half a second beats another generation.
3. **Re-roll unchanged**: for intermittent problems (a hand that sometimes breaks). Twice at most; if both fail the same way, the prompt or the frame is at fault and further rolls won't help.
4. **Rewrite**: for a consistent problem, change one thing from the table.
5. **Restage**: after three failures of the same shot design, stop rewording and change the shot: halve the duration, go one size closer, keep one action, split it into two clips, replace it with a reaction or an insert, or let the action happen off-screen and show only the result.
6. **Cut the shot**: when it has clearly eaten more than its share of money and time (say more than a tenth of the batch budget, a rule of thumb) and other shots can carry the beat, drop it.

## Saving money
- Test an action with a 3–5 s clip first (¥0.15–0.25); make the 10 s version once it works.
- Fix the starting frame before the video: a still costs ¥0.03, a clip from ¥0.25 (see [[starting-frame-first]]).
- Keep one line per attempt: which try, what changed, the result, the verdict. When the user asks what it cost, you can answer (see [[budget-and-cost]]).

## In 开拍
- Watching a clip: `mkdir -p .lev/review && ffmpeg -v error -i media/s03.mp4 -vf "fps=4,scale=240:-1,tile=5x4" -frames:v 1 .lev/review/s03.jpg` (20 frames from a 5 s clip), then look at the image with Read.
- Refusals: on `upstream_rejected` change the prompt or the image; on `content_policy_violation` don't retry, tell the user (see [[constraints-and-negatives]]).
- When shots don't match each other: [[continuity]]; the full check before delivery: [[review-checklist]].
