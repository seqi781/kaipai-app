---
id: model-notes-muse
title: Muse 视频模型的脾气
title_en: How the Muse video model behaves
topic: prompt
tags: [Muse, 模型, 视频生成]
sources: [masonmosen/muse-video-prompt-skill]
---
开拍通过 usehooo 插件生成画面：视频用 `muse-video`，图片用 `muse-image`。写提示词之前先了解它擅长什么、会在哪里出错。下面的行为来自开拍工具说明里的测试结论和公开的 Muse 实测案例（2026 年的情况，模型会更新）。

## 基本参数
| 项 | 值 |
|---|---|
| 时长 | 2~10 秒，整数，默认 5 |
| 画幅 | 13 种：16:9、9:16、1:1、4:3、3:4、3:2、2:3、5:4、4:5、21:9、9:21、2:1、1:2 |
| 输出 | 720p、24 帧的 MP4，通常带声音 |
| 价格和用时 | ¥0.05/秒（5 秒 ¥0.25，10 秒 ¥0.50），一条 1~3 分钟；图片 ¥0.03 一张 |
| 输入 | 文字，加最多 4 张图：第一张是首帧，其余是人物、场景、风格参考；不接受视频和音频 |
| 批量 | `ai_videos` 一次最多 12 条，同时生成 8 条 |

## 擅长的
- 电影感的光影和氛围；动作密度高的镜头（实测一段竹林舞剑做得很完整）。
- 约束写得具体的风格：对称构图、限定几种颜色、极慢推近，一次就到位。
- 文字描述的环境声和动作音效会被生成出来。
- 有首帧时，人物、衣服、构图都稳。

## 脾气
1. 10 秒跟得上 **3~5 个动作**，再多会被合并或丢掉（见 [[motion-description]]）。
2. **会提前**：动作往往比写的时间早一点；关键时刻往后写一点，结尾留约 1 秒（见 [[timeline-prompting]]）。
3. **长剧情会被压缩**：15 秒的内容写进一条 10 秒的片段，会被压缩、跳过。
4. **片段内硬切不可靠**，切过去脸可能就变了：一条一个镜头（见 [[one-shot-per-clip]]）。
5. **只靠参考图锁脸很弱**：外部照片、证件照、它自己生成的人像、同一个人的四张照片，出来都是另一张「平均脸」；去掉参考图、只写文字，人物反而更自然。人物要稳，靠首帧（见 [[starting-frame-first]]）。一致性是纪律加运气，不是保证。
6. **多人同框最容易乱**：人越多，越容易换脸、串衣服。
7. **第一人称**：只靠文字，拍摄者常常入镜（实测男友的肩膀在第 5、8 秒入镜）。用眼睛视角的首帧，再单独一段强调「拍摄者绝不入镜，只有手或前臂偶尔出现在画面边缘」（见 [[pov-shot]]）。
8. **只知道提示词里的东西**：从长剧本里摘出的镜头要写年代、地点、人物；一句话的想法只会得到一条普通的片段。
9. **颜色和方向要写死**：「深灰，不偏蓝」「走出家门」。含糊的颜色会漂（灰地板变成蓝紫色），含糊的方向会做反。
10. **物件的变化按顺序写**：拿起、敲一下、切开、尝一口，比一句概括稳。
11. **偶尔没声音**：结果里会写 `"sound": false`（见 [[sound-in-prompts]]）。
12. **画幅以参数为准**：提示词里写了别的画幅，请求会被拒绝。
13. **3D 卡通风格会把人画小**：`muse-image` 的提示词写「二十多岁的中国男生，圆脸、蓬松的黑色短发」，再加「3D CGI 渲染、医学科普动画质感」，主角图出来是个十来岁的小孩。拿它做参考，后面每张都是小孩，结尾另一个成年人站在旁边就像家长（2026-12-10 实测）。要成年人，就写清楚年龄的样子（成年男性、下颌线分明、成人身材比例），别写「圆脸」「大眼睛」；成组出图前先看主角图的年龄对不对。

## 写给 Muse 的提示词
- 顺序：一句话场景 → 人物（逐字复用的描述串）→ 场景 → 节拍（10 秒以内的时间轴）→ 镜头（一种运镜，点名禁止其他）→ 声音 → 台词（原话和语言）或「无台词」→ 每张参考图管什么 → 限制。
- 中文、英文都能写；一条提示词只用一种语言，重试时也不要换。
- 同一个故事分几条生成时，每条开头写明「这是第几段，接上一段的结尾」，人物描述逐字相同，上一段的最后一帧做下一段的首帧。

## 错误和花费
- `upstream_rejected`：先看回复说的是限流、自相矛盾还是内容不行，再对症改（见 [[constraints-and-negatives]]）。图生视频被拒，常常是首帧的问题：2026-12-12 一条自拍，提示词改短了还是被拒，首帧换成领口更高的一张就过了。`content_policy_violation`：不要重试，告诉用户。`insufficient_balance`：余额用完了，告诉用户。
- **包装上的字**：`muse-image` 自己有一条「画面不出字」的规矩。提示词里写「罐身印着大字『某某』」，它可能回一句「要印字和不出字冲突，你定」，然后拒绝（`upstream_rejected`，不扣费）。2026-12-10 复刻实测里被拒了 2 次。改成「参考图包装上本来就有的字原样保留、一个字都不改」，多半就能生成；同一天的第二次实测里，这样写还是被拒了 1 次，再试一次就行。字要准、要清楚（封面标题），用 `codex-image`，或者交给剪辑里的文字层。
- `upstream_failed`：服务那边临时失败，不扣费，原样重试一次就行。
- 大批量之前先 `ai_balance`，把预计花费告诉用户（见 [[budget-and-cost]]）。

## 在开拍里
- 单条 `ai_video(prompt, duration, aspect_ratio, images, name)`，多条 `ai_videos(clips)`；首帧先用 `ai_image` 出。
- 图片模型默认 `muse-image`（约 2K，13 种画幅）；需要图里写字的封面用 `codex-image`（¥0.10，只有 1:1、3:2、2:3）。
- 整个流程见 [[ai-generation-pipeline]]。

<!-- en -->
开拍 generates pictures through the usehooo plugin: `muse-video` for clips, `muse-image` for stills. Before writing a prompt, know what it does well and where it goes wrong. The behaviour below comes from the test findings in 开拍's tool descriptions and from published Muse test cases (as of 2026; the model gets updated).

## The basics
| Item | Value |
|---|---|
| Duration | 2–10 s, whole seconds, default 5 |
| Ratios | 13: 16:9, 9:16, 1:1, 4:3, 3:4, 3:2, 2:3, 5:4, 4:5, 21:9, 9:21, 2:1, 1:2 |
| Output | 720p MP4 at 24 fps, usually with sound |
| Price and time | ¥0.05 per second (¥0.25 for 5 s, ¥0.50 for 10 s), 1–3 minutes per clip; stills ¥0.03 each |
| Input | Text plus up to 4 images: the first is the starting frame, the rest are references for people, place and style; no video or audio input |
| Batches | `ai_videos`: up to 12 clips per call, 8 generating at once |

## Strengths
- Cinematic light and atmosphere; dense action (a bamboo-forest sword dance came out complete in one test).
- Tightly specified styles: symmetrical framing, a limited palette, a very slow push-in landed on the first try.
- Ambience and action sounds described in words get generated.
- With a starting frame, people, clothes and framing hold.

## Habits
1. It follows **3–5 actions in 10 s**; more get merged or dropped (see [[motion-description]]).
2. **It runs early**: actions tend to land a little before the time written. Write key moments slightly later and leave about a second at the end (see [[timeline-prompting]]).
3. **Long stories get compressed**: 15 seconds of plot in a 10-second clip gets squeezed and skipped.
4. **Hard cuts inside a clip are unreliable**; the face may change after the cut. One shot per clip (see [[one-shot-per-clip]]).
5. **Reference images alone lock faces poorly**: an outside photo, an ID photo, a portrait Muse made itself and four photos of the same person all came back as a different, "average" face, and dropping the reference for text alone gave a more natural person. A starting frame is what holds a person (see [[starting-frame-first]]). Consistency is discipline plus luck, not a guarantee.
6. **Groups break first**: the more people, the more face swaps and swapped clothes.
7. **First person**: with text alone, the person filming often shows up (in one test, the boyfriend's shoulder at 5 s and 8 s). Use a starting frame seen through the viewer's eyes, plus a separate, emphatic paragraph: "the person filming never appears; only a hand or forearm may show at the edge of the frame" (see [[pov-shot]]).
8. **It knows only what the prompt says**: a shot lifted from a long script needs its era, place and people; a one-line idea gives a generic clip.
9. **Pin colours and directions down**: "dark grey, no blue cast", "walks out of the front door". A vague colour drifts (a grey floor came out bluish purple), a vague direction gets reversed.
10. **Spell out what happens to objects in order**: pick it up, tap it, cut it, taste it, rather than one summary.
11. **Sometimes no sound**: the result then says `"sound": false` (see [[sound-in-prompts]]).
12. **The ratio parameter rules**: a prompt that names another ratio is refused.
13. **A 3D cartoon look makes people younger**: a `muse-image` prompt for "a Chinese man in his twenties, round face, fluffy short black hair" with "3D CGI render, medical-explainer animation" came out as a boy of about ten. Used as the reference, every later frame showed a boy, and an adult standing beside him at the end looked like his parent (2026-12-10 test). For an adult, describe how the age looks (a grown man, a defined jawline, adult proportions) and leave out "round face" and "big eyes"; check the main character's age before making the set.

## Writing for Muse
- Order: one-line scene → person (the identity string, pasted word for word) → place → beats (a timeline within 10 s) → camera (one move, others forbidden by name) → sound → dialogue (exact words and language) or "no dialogue" → what each reference image is for → constraints.
- Chinese or English both work; use one language per prompt and don't switch between retries.
- When one story spans several clips, open each with "part N, continuing from the end of part N−1", keep the identity string identical, and use the last frame of one part as the starting frame of the next.

## Errors and cost
- `upstream_rejected`: see whether the reply is about rate limits, a contradiction or the content, then fix that (see [[constraints-and-negatives]]). For image-to-video the starting frame is often the cause: on 2026-12-12 a selfie clip was refused again with a shorter prompt, and went through once the starting frame showed a higher neckline. `content_policy_violation`: don't retry; tell the user. `insufficient_balance`: the balance is used up; tell the user.
- **Words on packaging**: `muse-image` keeps pictures free of text of its own accord. A prompt saying "the can is printed with the big words 'X'" may come back with "printed words and no text contradict each other, which do you want?" and be refused (`upstream_rejected`, not charged); this happened twice in the 2026-12-10 remake test. Rewording it as "keep the words already printed on the reference packaging exactly as they are" usually goes through; in a second run the same day it was still refused once, and trying again was enough. Where words must be exact and crisp (a cover title), use `codex-image` or the text layer of the cut.
- `upstream_failed`: a passing failure on the service's side, not charged; retrying once as is is fine.
- Before a big batch, check `ai_balance` and tell the user the likely cost (see [[budget-and-cost]]).

## In 开拍
- One clip: `ai_video(prompt, duration, aspect_ratio, images, name)`; several: `ai_videos(clips)`; make the starting frames first with `ai_image`.
- Stills default to `muse-image` (about 2K, 13 ratios); covers that need text in the picture can use `codex-image` (¥0.10, only 1:1, 3:2, 2:3).
- The whole pipeline: [[ai-generation-pipeline]].
