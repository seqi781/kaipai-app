---
id: end-cards
title: 片尾
title_en: End cards
topic: motion
tags: [片尾, 行动号召, 循环]
sources: [Tejashmakwana/motionmaxxing, charlie947/motion-graphics-skills, haidrrrry/claude-remotion-skill, iart-ai/motion-skills]
---
片尾是最后 1~5 秒：告诉观众下一步做什么（关注、评论、看下集、点链接），或者让视频无缝回到开头再看一遍，或者留下品牌签名。短视频平台看完播和复看，一张拖沓的「感谢观看」会把人在最后几秒赶走，所以片尾要**短、只说一件事**。

## 选哪一种
| 类型 | 适合 | 时长 |
|---|---|---|
| 一句行动号召（见 [[call-to-action]]） | 教程、知识、带货 | 1.5~3 秒 |
| 循环结尾，不要片尾卡（见 [[loop-endings]]） | 15 秒内的短视频、满足感视频 | 0 秒 |
| 反转、答案就是结尾，揭晓完立刻切（见 [[payoff-and-twist]]） | 剧情、悬念 | 0~1 秒 |
| 品牌签名：Logo + 账号名 | 品牌号、系列 | 2~3 秒 |
| 下集预告 | 系列内容 | 2~3 秒 |
| 片尾卡（标题 + 几行字） | B站、YouTube 中长视频 | 3~6 秒 |

## 怎么做（30 fps）
- **一个动作**：只要求一件事。「关注 + 点赞 + 评论 + 转发」等于什么都没要求。
- **最好用话说出来**：最后一句旁白就是行动号召，屏幕上的字只是重复它。
- **进场快、停得刚好**：文字 6~9 帧进场；字标在第 20 帧前后落定；短视频落定后停 0.6~1.4 秒就切。带网址、优惠码、价格要让人截图的，停 3 秒以上。
- **一组元素错开约 8 帧**进场，收尾的节奏比开头慢一点。
- **结尾占比**：行动号召部分不超过全片的 1/4。
- **收声**：配乐在乐句结尾处收，最后 0.5~1 秒淡出，别在半句上掐断。
- **位置**：竖屏底部约 1/5 和右侧一列被平台的标题、按钮盖住，行动号召放在画面中部（见 [[safe-zones]]）。
- **YouTube 中长视频**：平台的「结束画面」元素能放在最后 5~20 秒（2026 年的情况），片尾卡留出放它们的空位。

## 例子
- 抖音教程：最后一句「下期讲怎么调色，关注别错过」，同时叠 2 秒文字，然后直接切。
- B站长视频：`ending` 5 秒，标题「感谢观看」，下面三行：「一键三连」「下期：调色入门」「@账号名」。
- 带货：产品定格 + 价格 + 「左下角链接」，停 3 秒。
- 循环：最后一个镜头正好接回第一个镜头的动作，没有片尾卡。

## 常见错误
- 短视频结尾放 4 秒静止的「感谢观看」。
- 一次要求四五件事。
- 行动号召压在平台按钮或标题下面。
- 像网页页脚的结尾：一排社交图标、网址、版权行。
- 片尾的主题、颜色和前面不是一套（见 [[remotion-templates-and-themes]]）。
- 音乐被硬切。

## 在开拍里
- 片尾卡：`{"id": "end", "motion": {"plugin": "remotion", "template": "ending", "props": {"title": "感谢观看", "lines": ["下期：调色入门", "@账号名"], "theme": "dark"}}, "dur": 4}`。它最后 0.6 秒自己渐黑。
- 不要片尾卡时，用文字叠加层：`{"kind": "text", "text": "关注看下集", "style": "title", "pos": "center", "start": 27.5, "dur": 2}`。
- 结尾方式看最后一段的 `trans`：`fade` 或 `black` 渐黑，`white` 渐白，`cut` 直接停（循环用）；`trans_dur` 默认 0.5 秒。
- 配乐 `music` 的 `start` 选好，让歌的乐句正好在片尾结束；混音时会自动淡出。
- 用 `remotion_still` 看 `at` = 时长 − 1 秒那一帧，确认字齐、没出画。

<!-- en -->
The end card is the last 1–5 seconds: it tells the viewer what to do next (follow, comment, watch part two, tap the link), or loops the video seamlessly back to its start, or leaves a brand signature. Short-form platforms reward completion and rewatches, and a slow "thanks for watching" card drives people off in the final seconds, so an ending should be **short and ask for one thing**.

## Which kind
| Type | Fits | Length |
|---|---|---|
| One call to action (see [[call-to-action]]) | tutorials, explainers, shopping | 1.5–3 s |
| A loop, no card at all (see [[loop-endings]]) | shorts under 15 s, satisfying videos | 0 s |
| The payoff or twist is the ending; cut right after it (see [[payoff-and-twist]]) | stories, suspense | 0–1 s |
| Brand signature: logo + handle | brand accounts, series | 2–3 s |
| Next-episode tease | series | 2–3 s |
| End card (title + a few lines) | YouTube and other long-form | 3–6 s |

## How (30 fps)
- **One action.** "Follow, like, comment and share" asks for nothing.
- **Say it out loud.** The last voice-over line is the call to action; the text on screen only repeats it.
- **Fast in, held just long enough.** Text enters in 6–9 frames; a wordmark settles around frame 20; on shorts, hold 0.6–1.4 s after it lands, then cut. A URL, promo code or price meant to be screenshotted holds 3 s or more.
- **Stagger a closing stack about 8 frames apart**; endings move a little slower than openings.
- **Proportion**: the call-to-action part takes no more than a quarter of the video.
- **Let the sound finish**: end the music at the end of a phrase and fade the last 0.5–1 s; never cut it mid-phrase.
- **Placement**: in 9:16 the bottom fifth and a column on the right sit under the platform's caption and buttons; put the call to action mid-frame (see [[safe-zones]]).
- **YouTube long-form**: the platform's end-screen elements can occupy the last 5–20 seconds (as of 2026); leave room for them on your card.

## Examples
- A TikTok tutorial: the last line, "Next time: colour grading. Follow so you don't miss it", with the same words on screen for 2 s, then cut.
- A long YouTube video: `ending` for 5 s, title "Thanks for watching", three lines: "Subscribe", "Next: colour grading 101", "@handle".
- A product video: the product freeze-framed with the price and "link in bio", held 3 s.
- A loop: the last shot runs straight into the action of the first; no end card.

## Common mistakes
- A static 4-second "thanks for watching" at the end of a short.
- Asking for four or five things at once.
- The call to action hidden under the platform's buttons or caption.
- Web-footer endings: a row of social icons, a URL, a copyright line.
- An end card in a different theme or colours from the rest (see [[remotion-templates-and-themes]]).
- Music chopped off abruptly.

## In 开拍
- End card: `{"id": "end", "motion": {"plugin": "remotion", "template": "ending", "props": {"title": "Thanks for watching", "lines": ["Next: colour grading 101", "@handle"], "theme": "dark"}}, "dur": 4}`. It fades itself to black over the last 0.6 s.
- Without a card, a text overlay: `{"kind": "text", "text": "Follow for part 2", "style": "title", "pos": "center", "start": 27.5, "dur": 2}`.
- The last segment's `trans` decides how the video ends: `fade` or `black` fade to black, `white` to white, `cut` stops dead (use it for loops); `trans_dur` defaults to 0.5 s.
- Choose the `music` `start` so a phrase of the song ends with the video; the mix fades it out.
- Check a `remotion_still` with `at` = length − 1 s: all lines in, nothing cut off.
