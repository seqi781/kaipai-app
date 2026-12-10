---
id: b-roll
title: B-roll 与空镜
title_en: B-roll
topic: edit
tags: [B-roll, 空镜, 口播]
sources: [nateherkai/herk-edit-kit, kurbaitaev/ghost-editor, appariciojunior/video-editor-skills]
---
B-roll 是配合主线（A-roll：人在说话、主要的动作）的补充画面；空镜是没有人物主体的环境、物件镜头。它们负责「说到什么就给看什么」：给证据、给细节、盖住剪点，让画面有变化。

## 什么时候用
- 口播或旁白说到看得见的东西：产品、地点、数字、动作。
- 盖住跳剪、口误、不好看的一段（见 [[jump-cut]]）。
- 段落之间交代环境、换口气（空镜）。
- 不露脸的视频（旁白 + 画面），B-roll 就是全部画面（见 [[faceless-channel]]）。
- 不用：和话无关、随手凑的素材；多到看不见说话的人。

## 怎么做
1. **落在词上**：说到那个名词、动词时出现，可以提前 0.1~0.2 秒，不能晚。
2. **时长**：短视频里每个插入 1~3 秒，至少约 1.2 秒才看得清；长视频 2~4 秒。
3. **比例（经验值）**：口播短视频里人脸占 65%~80% 的时间，全屏 B-roll 占 20%~35%，人一次离开画面不超过 3~4 秒。旁白类全是 B-roll，那每个镜头都要配得上那句话。
4. **优先级**：真实拍到的那样东西 > 屏幕录制 > 生成的具体画面 > 图库素材。每个镜头都要有动作，静图加缩放是最弱的选择。
5. **抽象的话用具体的比喻**：「烧钱」→ 一张钞票在燃烧；「时间不够」→ 沙漏里最后几粒沙。但不要编数据、不要伪造证据，生成一张「收益截图」就是造假。
6. **一个镜头在一条片子里只用一次**，重复会被看出来。
7. **人声不断**：画面换成 B-roll，人声照常继续，这就是 L 剪辑（见 [[j-and-l-cuts]]）；B-roll 自己的声音压得很低，只带一点环境感。

## 例子
| 口播 | B-roll | 时长 |
|---|---|---|
| 「我每天 6 点起床」 | 闹钟响，一只手按掉 | 1.5 秒 |
| 「先喝一杯温水」 | 倒水特写 | 1.2 秒 |
| 「然后跑 3 公里」 | 脚步踩过湿漉漉的路面 | 2.0 秒 |

生成提示词例子：「竖屏 9:16，特写，清晨窗边，一只手拿起玻璃杯倒温水，热气升起，自然光，手持轻微晃动，一个镜头」。

## 常见错误
- B-roll 比话晚半拍才出现。
- 图库味太重，和说话人的环境、光线完全不搭。
- 一段 B-roll 放到 5 秒以上，观众忘了是谁在说话。
- 生成的片段用满 5 秒，后半段开始变形。

## 在开拍里
- **盖在人声上**（推荐）：用视频叠加层，人声不断：`{"kind": "video", "src": "media/run.mp4", "start": 6.4, "dur": 2.0, "in": 0.5, "w": 1.0, "pos": "center", "fade": 0}`。叠加层默认静音（`volume` 0），想带一点环境声就设 0.1~0.2。叠加层最多 20 个。
- `start` 用转写里那个词在成片上的时间（`cut_propose` 返回每段的开始时间，加上词在这一段里的位置）。
- B-roll 按成片的画幅生成（竖屏就 9:16），`w: 1.0` 才能铺满；16:9 的素材放在竖屏上是中间一条横带，上下还能看到说话的人，也是一种版式。
- **当成一段**：只在两句话之间、需要停一下时，把 B-roll 作为独立的段，这时人声会停。
- 生成用 `ai_video`，一条一个镜头，取前面连贯的 2~3 秒（流程见 [[ai-generation-pipeline]]）。

<!-- en -->
B-roll is footage that supports the main track (the A-roll: someone talking, the main action); establishing and cutaway shots of places and objects belong to it too. Its job is "show what's being said": evidence, detail, cover for cuts, and variety for the picture.

## When to use it
- When the speaker or narrator names something visible: a product, a place, a number, an action.
- To cover a jump cut, a slip or an unflattering moment (see [[jump-cut]]).
- Between sections, to set the scene and give a breather.
- In faceless videos (narration plus pictures), B-roll is the whole picture (see [[faceless-channel]]).
- Not as filler unrelated to the words, and not so much that the speaker disappears.

## How
1. **Land it on the word**: it appears as the noun or verb is said, up to 0.1–0.2 s early, never late.
2. **Length**: 1–3 s per insert in short-form video, at least about 1.2 s to be readable; 2–4 s in long-form.
3. **Ratio (rules of thumb)**: in talking-head shorts the face is on screen 65–80% of the time and full-screen B-roll 20–35%, with the speaker never gone for more than 3–4 seconds at a stretch. In narrated videos B-roll is everything, so every shot has to earn its line.
4. **Preference**: real footage of the actual thing > screen recordings > a generated concrete image > stock. Every shot should move; a still photo with a zoom is the weakest option.
5. **Make abstract lines concrete**: "burning money" → a banknote on fire; "running out of time" → the last grains in an hourglass. But never invent numbers or fake evidence: a generated "earnings screenshot" is a lie.
6. **Use each shot once per video**; repeats get noticed.
7. **The voice keeps going**: the picture switches to B-roll while the speech continues, which is an L cut (see [[j-and-l-cuts]]); the B-roll's own sound sits very low, just a hint of ambience.

## Example
| Line | B-roll | Length |
|---|---|---|
| "I get up at six every day" | An alarm rings, a hand silences it | 1.5 s |
| "First, a glass of warm water" | Close-up of water being poured | 1.2 s |
| "Then a 3 km run" | Feet on a wet pavement | 2.0 s |

A prompt for one: "Vertical 9:16, close-up, a window at dawn, a hand lifts a glass and pours warm water, steam rising, natural light, slight handheld sway, one shot".

## Common mistakes
- B-roll arriving half a beat after the word.
- Obvious stock footage that matches neither the speaker's setting nor the light.
- One B-roll shot running 5 seconds or more, so viewers forget who is talking.
- Using a generated clip's full 5 seconds when the second half starts to warp.

## In 开拍
- **Over the voice** (recommended): use a video overlay so the speech never breaks: `{"kind": "video", "src": "media/run.mp4", "start": 6.4, "dur": 2.0, "in": 0.5, "w": 1.0, "pos": "center", "fade": 0}`. Overlays are silent by default (`volume` 0); set 0.1–0.2 for a little ambience. At most 20 overlays.
- For `start` use the word's time on the video's timeline (`cut_propose` returns where each segment starts; add the word's position inside that segment).
- Generate B-roll at the video's own aspect ratio (9:16 for vertical) so `w: 1.0` fills the frame; a 16:9 clip on a vertical video becomes a band across the middle with the speaker still visible above and below, which is a layout in its own right.
- **As a segment**: only between sentences, where a pause is wanted, make the B-roll its own segment; the speech stops while it plays.
- Generate with `ai_video`, one shot per clip, and use the first continuous 2–3 seconds (pipeline in [[ai-generation-pipeline]]).
