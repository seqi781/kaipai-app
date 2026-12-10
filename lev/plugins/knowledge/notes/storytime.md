---
id: storytime
title: 讲故事
title_en: Storytime
topic: format
tags: [讲故事, 悬念, 口播]
sources: [vyralcontent/content-skills, kurbaitaev/ghost-editor]
---
讲故事就是对着镜头讲一段真实经历：离谱的同事、一次差点出事的旅行、一段感情。它留人的方式是**悬念**：观众想知道「后来呢」。画面是口播打底，关键处配画面。

## 结构（25~60 秒）
| 秒 | 节拍 | 例子 |
|---|---|---|
| 0~3 | 预告结局或赌注 | 「我差点因为一杯奶茶丢了工作。」 |
| 3~10 | 交代：谁、在哪、平常是什么样 | 「那天老板让我帮他点单……」 |
| 10~40 | 紧张升级：每一拍用「但是」「所以」接，不用「然后」 | 「但我点错了……所以他在会上……」 |
| 40~50 | 转折：意外、反转、真相 | 「结果那杯奶茶是给 CEO 的。」 |
| 50~60 | 收尾：结局、感悟，或抛一个问题 | 「你遇到过更离谱的吗？」 |

故事超过 60 秒就拆成上下集：第一集停在最紧张的地方（见 [[series-planning]]）。

## 让人听下去
- **开环**：开头抛出的问题，到结尾才回答（见 [[open-loops]]）；中途太早揭晓，观众就走了。
- **「但是 / 所以」**：每一拍都改变局面。「然后……然后……」是流水账。
- **细节要具体**：一个数字、一句原话、一个物件，比形容词有画面感（见 [[specificity]]）。
- **人物少**：短视频里最多两三个人，用「我同事」「我妈」这种称呼，别报一串名字。
- **情绪有起伏**：轻松 → 紧张 → 释放（见 [[emotion-arc]]）。

## 画面和字幕
- 以口播为底：跳剪、推近，重点句、反转句推得更近（见 [[talking-head]]）。
- 关键节拍配画面：聊天截图、照片、实物、情景再现、表情包，每段 1~3 秒（见 [[b-roll]]）。
- 字幕必加，关键词加粗或变色；反转那句可以单独一屏大字。
- 音效克制：反转时一记「咚」或者突然安静，比一直配乐有力。

## 常见错误
- 开头铺背景，钩子在 20 秒后。
- 太早说出结局，后面没东西了。
- 一个景别讲到底，画面没变化。
- 编造的故事装作亲身经历（被拆穿伤账号）。

## 在开拍里
- 用户对着手机讲：`transcribe` → 挑最好的一遍 → `talk_cut`，保留讲故事的节奏，反转前的停顿可以留：`pause` 调到 0.8 左右，或者剪完后用 `cut_edit` 把反转前那一段的 `dur` 加长 0.5 秒左右。
- 剪辑单：`captions: "auto"`、`caption_style: "karaoke"` 或 `"box"`、`caption_pos: "lower"`；反转句的片段加 `move: "in"`。
- 截图、照片作为叠加层 `kind: "image"`，`w` 0.6~0.9 盖在画面中间几秒，说话声继续；视频画面用 `kind: "video"`、`w: 1`。
- 没有现场素材的情景再现可以用 `ai_image` 画成插画风格并标「情景再现」，别用写实的生成画面冒充真实记录。
- 上下集用 `works_update` 的 `group`（如「第 1 集」）归在一起。

<!-- en -->
Storytime is telling a true story to camera: the impossible coworker, the trip that nearly went wrong, the relationship. It keeps people through **suspense**: they want to know what happened next. The picture is a talking head, with visuals at the key moments.

## Structure (25–60 s)
| Seconds | Beat | Example |
|---|---|---|
| 0–3 | Tease the ending or the stakes | "I almost lost my job over a bubble tea." |
| 3–10 | Setup: who, where, what's normal | "My boss asked me to order for him…" |
| 10–40 | Rising tension: link each beat with "but" or "so", never "and then" | "But I got it wrong… so in the meeting he…" |
| 40–50 | The turn: a surprise, a reversal, the truth | "Turns out the tea was for the CEO." |
| 50–60 | Resolution: the outcome, a reflection, or a question | "Ever had anything worse happen?" |

Longer than 60 s, split it into parts and end part 1 at the tensest moment (see [[series-planning]]).

## Keeping people listening
- **Open loops**: the question from the opening is answered at the end (see [[open-loops]]); resolve it early and people leave.
- **"But / so"**: every beat changes the situation. "And then… and then…" is a list.
- **Concrete details**: a number, a quoted line, an object paint a picture better than adjectives (see [[specificity]]).
- **Few characters**: two or three at most in a short; call them "my coworker", "my mum" rather than listing names.
- **An emotional shape**: light → tense → release (see [[emotion-arc]]).

## Picture and captions
- A talking head as the base: jump cuts, push-ins, tighter still on the key line and the twist (see [[talking-head]]).
- Visuals on the key beats: chat screenshots, photos, objects, re-enactments, reaction images, 1–3 s each (see [[b-roll]]).
- Always caption, with key words bold or coloured; the twist can get a screen of its own in big type.
- Go easy on sound effects: a single hit or a sudden silence at the twist beats music all the way through.

## Common mistakes
- Opening with background, so the hook arrives after 20 s.
- Giving away the ending early, leaving nothing for later.
- One framing all the way through.
- Passing a made-up story off as personal experience (it hurts the account when people find out).

## In 开拍
- The user talking to a phone: `transcribe` → pick the best take → `talk_cut`, keeping the storytelling rhythm; the pause before the twist can stay: raise `pause` to about 0.8, or afterwards use `cut_edit` to lengthen the `dur` of the segment before the twist by about 0.5 s.
- In the cut: `captions: "auto"`, `caption_style: "karaoke"` or `"box"`, `caption_pos: "lower"`; the twist segment gets `move: "in"`.
- Screenshots and photos as overlays with `kind: "image"`, `w` 0.6–0.9, over the middle of the frame for a few seconds while the voice continues; video cutaways with `kind: "video"`, `w: 1`.
- A re-enactment with no real footage can be drawn with `ai_image` in an illustrated style and labelled as a re-enactment; don't pass realistic generated pictures off as a record of what happened.
- Keep the parts together with `works_update`'s `group` (e.g. "Part 1").
