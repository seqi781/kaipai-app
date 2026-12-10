---
id: title-sequences
title: 片头
title_en: Title sequences
topic: motion
tags: [片头, 标题, Logo]
sources: [bangtutorial/bang-motion, Tejashmakwana/motionmaxxing, haidrrrry/claude-remotion-skill, Vincentwei1021/video-shotcraft, charlie947/motion-graphics-skills]
---
片头是视频开始时告诉观众「这是什么」的那 2~4 秒：片名、系列名、品牌 Logo，或一句话的文字揭示。它建立期待和品牌记忆，但在短视频里它和钩子抢同一个位置：观众还没被勾住就先看到一个 Logo，多半直接划走。所以第一条规矩：**片头永远不挡在钩子前面**（见 [[hook-first-3-seconds]]）。

## 什么时候用、放在哪
| 场景 | 做法 | 时长 |
|---|---|---|
| 抖音、小红书、视频号 | 不单独做片头；标题叠在钩子画面上，或者钩子那句话就是标题（见 [[on-screen-text-hooks]]） | 叠加 1.5~2.5 秒 |
| B站、YouTube 中长视频 | 先冷开场（最抓人的一段，5~30 秒），再接片头卡 | 2~4 秒 |
| 系列内容 | 固定片头卡，每集只换集数和标题 | 2~3 秒 |
| 品牌片、发布片 | Logo 揭示或 3D 标题 | 3~5 秒 |
| 预告片 | 黑底字卡插在镜头之间，一张比一张紧（见 [[trailer]]） | 每张 1~2 秒 |

## 怎么做（30 fps）
- **第 15 帧（0.5 秒）内就要有东西在动**，开头不能是静止的空画面。
- **只有一个主角**：片名或 Logo，其余都是配角。
- **文字揭示**：逐字升起（每字间隔 1~3 帧）、遮罩揭开（9~15 帧）、模糊变清晰（7~8 帧）、字距收拢（0.3em 收到 0）。落定后至少停 1 秒。
- **Logo 揭示**（5 秒的经典节奏）：图形 0~0.8 秒进，字标 0.6~1.8 秒，标语 2~3.5 秒，最后 0.5 秒出场。字标最好在第 20 帧前后落定，再停 1.2~1.4 秒。
- **从大落到位**比「从零长大」有力：Logo 从数倍大小减速落到原尺寸，配一声低频重击。
- **声音**：上扬的「嗖」引到落点，重击比画面早 2~3 帧，落点卡在音乐重拍上（见 [[sound-for-motion]]）。
- **构思**不止「Logo 加光效」：单个镜头、纯文字、问题出现再消失、前后对比、微距细节、物件比喻、会动的数字、12~20 个 0.3~0.8 秒碎片快剪、Logo 本身当舞台。挑一个，做透。

## 例子
- B站知识区：冷开场 12 秒抛出最反常的结论 → `title` 片头卡 3 秒（系列名 + 本集标题）→ 正文。
- 抖音带货：第一个画面就是产品在用，标题用透明的 `title` 叠在上面 2 秒，品牌 Logo 只放结尾。
- 科技测评：`tech-title` 3.5 秒，主题 tech，tag 写「EP.12」。
- 品牌片：`logo-3d` 4 秒，material 用 original 保留原色，motion 用 rise（见 [[depth-and-3d]]）。

## 常见错误
- 短视频开头先放 3 秒 Logo 动画。
- 社交平台上片头超过 5 秒；每集都放同一段花哨片头，观众学会了跳过。
- 标题超过 12 个字，或用打字机效果打标题（显得廉价）。
- 片头没有声音：动作再好也是软的。
- 片头的主题和正文里的动效不是一套（见 [[remotion-templates-and-themes]]）。

## 在开拍里
- 片头卡（片段）：`{"id": "t1", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "subtitle": "…", "theme": "dark"}}, "dur": 3.5, "trans": "fade"}`。
- 叠在钩子画面上（叠加层）：`{"kind": "motion", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "background": "transparent", "theme": "dark"}}, "start": 0.2, "dur": 2.5}`，最后 10 帧自己淡出。
- 其它选择：`tech-title`（科技）、`text-3d`（金属立体字）、`logo-3d`（Logo 揭示）。
- 音效放进 `sounds`：`{"id": "a1", "src": "media/sfx/hit.wav", "start": 0.4, "volume": 0.8}`，start 比落点早约 0.08 秒。
- 文字长、颜色要紧时先用 `remotion_still` 看落定后的那一帧。

<!-- en -->
A title sequence is the 2–4 seconds that tell the viewer what this is: the video's name, the series, a brand logo, or a one-line text reveal. It builds anticipation and brand memory, but in short-form video it fights the hook for the same seconds: viewers who see a logo before anything has grabbed them mostly swipe away. So rule one: **a title never stands in front of the hook** (see [[hook-first-3-seconds]]).

## When to use one, and where
| Situation | Approach | Length |
|---|---|---|
| TikTok, Reels, Shorts | No separate opener; lay the title over the hook shot, or make the hook line the title (see [[on-screen-text-hooks]]) | overlay, 1.5–2.5 s |
| YouTube and other long-form | Cold open first (the strongest 5–30 s), then the title card | 2–4 s |
| A series | A fixed title card; only the episode number and title change | 2–3 s |
| Brand and launch films | Logo reveal or 3D title | 3–5 s |
| Trailers | Black title cards between shots, each one tighter (see [[trailer]]) | 1–2 s each |

## How (30 fps)
- **Something moves within the first 15 frames (0.5 s).** Never open on a static empty frame.
- **One hero**: the title or the logo; everything else supports it.
- **Text reveals**: characters rising one by one (1–3 frames apart), a mask reveal (9–15 frames), blur to sharp (7–8 frames), tracking collapsing from 0.3em to 0. Hold at least 1 s after it lands.
- **Logo reveal** (the classic 5-second sting): mark in at 0–0.8 s, wordmark 0.6–1.8 s, tagline 2–3.5 s, exit in the last 0.5 s. Ideally the wordmark settles around frame 20, then holds 1.2–1.4 s.
- **Landing from large** beats growing from zero: the logo decelerates from several times its size into place, with a low hit.
- **Sound**: a rising whoosh into the landing, the hit 2–3 frames before the visual, the landing on a musical downbeat (see [[sound-for-motion]]).
- **Concepts** go beyond "logo plus lens flare": a single shot, pure typography, a problem that appears and vanishes, before/after, a macro detail, an object metaphor, a living number, a rhythmic collage of 12–20 fragments of 0.3–0.8 s, the logo as a stage. Pick one and commit.

## Examples
- An explainer on YouTube: a 12-second cold open with the most surprising claim → a 3-second `title` card (series name + episode title) → the content.
- A TikTok product video: the first frame is the product in use; a transparent `title` sits over it for 2 s; the brand logo appears only at the end.
- A tech review: `tech-title`, 3.5 s, tech theme, tag "EP.12".
- A brand film: `logo-3d`, 4 s, material `original` to keep the colours, motion `rise` (see [[depth-and-3d]]).

## Common mistakes
- A 3-second logo animation at the start of a short.
- Openers longer than 5 s on social; the same flashy intro every episode, which viewers learn to skip.
- Titles longer than about 24 letters, or typewriter-style headline reveals (they look cheap).
- A silent opener: however good the motion, it feels soft.
- An opener in a different theme from the motion in the rest of the video (see [[remotion-templates-and-themes]]).

## In 开拍
- Title card (segment): `{"id": "t1", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "subtitle": "…", "theme": "dark"}}, "dur": 3.5, "trans": "fade"}`.
- Over the hook shot (overlay): `{"kind": "motion", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "background": "transparent", "theme": "dark"}}, "start": 0.2, "dur": 2.5}`; it fades itself out over the last 10 frames.
- Other options: `tech-title` (tech), `text-3d` (metallic 3D lettering), `logo-3d` (logo reveal).
- Put the hit in `sounds`: `{"id": "a1", "src": "media/sfx/hit.wav", "start": 0.4, "volume": 0.8}`, starting about 0.08 s before the landing.
- When the text is long or colours matter, check the frame after it settles with `remotion_still`.
