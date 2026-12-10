---
id: top-n-countdown
title: 盘点 Top N
title_en: Top-N countdowns
topic: format
tags: [盘点, 清单, 排名]
sources: [vyralcontent/content-skills, kelano86/reverse-video]
---
盘点视频用一个数字做承诺：「5 个……」告诉观众内容有多少、看到哪里了。屏幕上的计数器让人想看完，压轴的那一条是看完的理由。

## 什么时候用
- 好物、景点、电影、技巧、冷知识、错误做法——能排序或能并列的任何东西。
- 条目之间没有可比性、每条都要讲很久，改成系列或 [[explainer]]。

## 结构
| 时长 | 条数 | 每条 |
|---|---|---|
| 15~20 秒 | 3 条 | 4~5 秒 |
| 30~45 秒 | 5 条 | 5~7 秒 |
| 60 秒 | 5~7 条 | 7~9 秒 |

- **0~2 秒**：数字 + 承诺 + 一个钩子（「5 个让小房间变大的办法，最后一个几乎不花钱」），或者先闪一下第 1 名。
- **每一条**：编号和名字 → 一个能看见的证据或画面 → 一句为什么。三拍，节奏一样。
- **结尾**：第 1 名给足时间，然后抛问题（「你会选哪个？」）引评论，见 [[call-to-action]]。

## 顺序
- 倒数（5 → 1），**最强的压轴，次强的放第一条**：开头要立住，中间不能塌。
- 教程类清单可以正着数，按操作顺序。
- 凑数的条目宁可删掉：5 条里有一条弱的，比 4 条全强的差（见 [[listicle-structure]]）。
- 「第 3 条最多人不知道」这种中途预告，能把人拉过中段。

## 计数器和转场
- 编号大、位置固定（每条都在同一个地方），观众一眼知道进度；可以加「3/5」这样的进度。
- 每条之间用同一种转场和同一个音效（「嗖」一下、闪白），形成节奏，观众听到就知道换下一条了（见 [[transitions]]、[[sound-effects]]）。
- 有数字的排名（价格、销量、评分）用条形图，比念出来直观（见 [[data-visualization]]）。

## 常见错误
- 条目之间节奏不一，有的 3 秒有的 15 秒。
- 最好的放中间，结尾没东西。
- 只有口播没有画面，每条都是同一个镜头。
- 排名的数据没有出处，或者是编的。

## 在开拍里
- 资料：`wiki_search`、`web_read` 查事实，数字记下出处。
- 每条的画面：用户素材，或者 `ai_image` 静图加 `move`（每张 ¥0.03，最省），重要的条目再用 `ai_video` 生成 3~5 秒（5 条各 4 秒约 ¥1）。
- 编号用叠加层文字，每条一个，位置固定：`{"kind": "text", "text": "No.3 折叠桌", "style": "title", "x": 0.5, "y": 0.2, "start": 这一条开始的秒数, "dur": 这一条的长度}`；每条最后一段设 `trans: "white"`、`trans_dur` 0.2 左右（转场写在转出的那一段上），音效放 `sounds`，每条同一个。
- 有数字的排名用 Remotion 的 `data-bars`（最多 8 项，`highlight` 标第 1 名）；结尾回顾用 `key-points`。同一条片子用同一个 `theme`。
- 旁白用 `ai_voice` 或本地的 `kokoro_speak`，`captions: "auto"`。

<!-- en -->
A countdown makes a promise with a number: "5 things…" tells viewers how much is coming and where they are. The on-screen counter makes them want to finish, and the final item is the reason to.

## When to use it
- Products, places, films, tips, little-known facts, common mistakes: anything you can rank or list side by side.
- When items can't be compared or each needs a long explanation, make a series or an [[explainer]] instead.

## Structure
| Length | Items | Per item |
|---|---|---|
| 15–20 s | 3 | 4–5 s |
| 30–45 s | 5 | 5–7 s |
| 60 s | 5–7 | 7–9 s |

- **0–2 s**: number + promise + a hook ("5 ways to make a small room feel bigger; the last one costs almost nothing"), or a flash of number one.
- **Each item**: number and name → one visible piece of proof or a picture → one line on why. Three beats, same rhythm every time.
- **Ending**: give number one its full time, then ask a question ("Which one would you pick?") to invite comments; see [[call-to-action]].

## Order
- Count down (5 → 1) with **the strongest item last and the second-strongest first**: the opening has to land and the middle can't sag.
- How-to lists can count up, in the order you'd do things.
- Cut a filler item rather than keep it: four strong items beat five with one weak one (see [[listicle-structure]]).
- A mid-video tease ("most people don't know number 3") pulls viewers through the middle.

## Counters and transitions
- Big numbers in a fixed position (the same place every item) show progress at a glance; add "3/5" if it helps.
- Use the same transition and the same sound between every item (a whoosh, a white flash): it becomes a rhythm and viewers hear that the next item is coming (see [[transitions]] and [[sound-effects]]).
- Rankings with numbers (price, sales, ratings) are clearer as bars than read aloud (see [[data-visualization]]).

## Common mistakes
- Uneven items: one gets 3 s, the next 15 s.
- The best item buried in the middle, nothing left for the end.
- Talking only, no pictures, the same shot for every item.
- Ranking data with no source, or made up.

## In 开拍
- Research: `wiki_search` and `web_read` for facts; note where each number comes from.
- Pictures for each item: the user's footage, or `ai_image` stills with a `move` (¥0.03 each, the cheapest), and `ai_video` 3–5 s clips for the important items (five 4-second clips are about ¥1).
- Numbers as text overlays, one per item, always in the same place: `{"kind": "text", "text": "No.3 Folding desk", "style": "title", "x": 0.5, "y": 0.2, "start": <item start>, "dur": <item length>}`; the last segment of each item gets `trans: "white"` with `trans_dur` about 0.2 (a transition is set on the segment it leaves), and the same sound goes in `sounds` every time.
- Numeric rankings with Remotion's `data-bars` (up to 8 items, `highlight` on number one); a closing recap with `key-points`. One `theme` for the whole video.
- Voice-over with `ai_voice` or the local `kokoro_speak`, and `captions: "auto"`.
