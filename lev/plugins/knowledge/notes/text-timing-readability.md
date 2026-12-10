---
id: text-timing-readability
title: 文字时长与可读性
title_en: Text timing and readability
topic: text
tags: [可读性, 时长, 字幕]
sources: [OpenMontageInc/OpenMontage, Vincentwei1021/video-talkcraft, nexu-io/openmotion]
---
画面上的字要停够时间才读得完，而且一次只能让观众读一样东西。字一闪就没，等于没放；几段字同时出现，等于都没放。

## 读多快（经验值）
- 中文：屏幕上的说明文字按每秒 5~7 字算；熟练的观众看字幕能到每秒 7~9 字，但别按上限排。两个字的关键词至少停 0.5 秒，七八个字的一行至少 1 秒。
- 英文：屏幕文字按每秒约 3 个词算；字幕按字母算，每秒 13 个字母左右人人都读得完，每秒 20 个左右只有熟练的字幕读者跟得上。
- 眼睛找到新出现的字还要约 0.5 秒，尤其是字不在字幕常在的位置时。
- 停留时间从字**完全出现**算起，进场动画的时间不算。

**简单公式：停留秒数 = 0.5 + 字数 ÷ 阅读速度。** 例：12 个汉字按每秒 6 字，0.5 + 2 = 2.5 秒。

## 最短和最长
- 任何文字至少 1 秒。跟着口播逐词跳的字例外，那是边听边看（见 [[word-by-word-captions]]）。
- 一行字幕最多停 6~7 秒，更长的拆开。
- 标题卡：短标题 2~4 秒，标题加副标题 3~6 秒。
- 数字卡：数字从 0 数上去的，最终的数字至少再停 1 秒。
- 超过两行的说明，拆成两拍先后出。

## 不要叠在一起
- 同一时间、同一块地方只放一段字。
- 字幕在说一件事，画面上的大字在说另一件事，观众两个都读不完。开头大字和字幕同时出现时，大字只能是两三个字的短标签。
- 镜头的时长要够读完它上面的字：镜头只有 1.5 秒、字要读 3 秒，就让字跨过下一个镜头，或者把字删短。
- 检验：用正常语速把字念一遍，同时看画面；念不完，观众也读不完。

## 常见错误
- 重要信息只闪半秒。
- 标题、标签、字幕同时出现，三处都在抢。
- 字换得比说话还快。
- 一大段话塞在一屏里。
- 进场动画太长，吃掉了阅读时间。

## 在开拍里
- 片段的 `text` 跟着片段走，片段多长字就停多久：片段的 `dur` 要不短于阅读时间。镜头要切得快，就把字改成文字叠加层，用自己的 `start` 和 `dur` 跨过几个片段。
- 文字叠加层默认淡入淡出各 0.3 秒（`fade`），这段时间看不清，算停留时间时加上。
- 自动字幕每行至少显示 0.8 秒、说完再停 0.3 秒；手写 `captions` 时，`end` 至少是 `start` 加上阅读时间。
- Remotion 的 `key-points`、`compare-card` 这类卡片，把卡片上所有的字加起来算时间：五条要点每条十来个字，就给 6 秒以上。
- 用 `cut_read` 核对每个片段的时长和上面的字数。字的大小和层级见 [[typography-hierarchy]]，字幕样式见 [[caption-styles]]，动态文字的停留见 [[kinetic-typography]]，姓名条留多久见 [[lower-thirds]]，镜头长度见 [[pacing-and-shot-length]]。

<!-- en -->
Text on screen has to stay long enough to be read, and viewers can only read one thing at a time. Text that flashes by might as well not be there; several pieces of text at once and none of them get read.

## Reading speed (rules of thumb)
- English: plan on-screen text at about 3 words per second. For subtitles counted in characters, around 13 characters a second is comfortable for everyone; around 20 a second only practised subtitle readers keep up with.
- Chinese: plan on-screen text at 5–7 characters a second; practised viewers read subtitles at 7–9, but don't plan to the limit. A two-character key word needs at least 0.5 s, a line of seven or eight characters at least 1 s.
- The eye needs about 0.5 s to find new text, more when it appears somewhere other than the usual caption spot.
- Count the hold from when the text is **fully visible**; entrance animation time doesn't count.

**A simple formula: hold in seconds = 0.5 + amount of text ÷ reading speed.** Example: 8 words at 3 words a second gives 0.5 + 2.7, about 3.2 s.

## Minimums and maximums
- Every piece of text gets at least 1 second. Word-by-word captions that follow the voice are the exception, because they're read while listening ([[word-by-word-captions]]).
- A caption line stays 6–7 s at most; split anything longer.
- Title cards: 2–4 s for a short title, 3–6 s with a subtitle.
- Number cards: when a number counts up, hold the final figure at least another second.
- Explanations longer than two lines get split into two beats.

## Don't stack text
- One piece of text per area at a time.
- If the captions say one thing and the big text on screen says another, viewers finish neither. When the opening text and captions overlap, the opening text can only be a two-to-four-word label.
- A shot has to last long enough to read the text on it: if the shot is 1.5 s and the text needs 3 s, carry the text across the next shot or cut it shorter.
- Test: read the text aloud at a normal pace while watching. If you can't finish, neither can viewers.

## Common mistakes
- Key information flashing up for half a second.
- Title, label and captions all on screen at once, competing.
- Text changing faster than the speech.
- A paragraph crammed onto one screen.
- Entrance animations so long they eat the reading time.

## In 开拍
- A segment's `text` lasts exactly as long as the segment, so its `dur` must cover the reading time. When the shots need to cut faster, use a text overlay instead, with its own `start` and `dur` spanning several segments.
- Text overlays fade in and out over 0.3 s each by default (`fade`); they're hard to read during the fades, so add that time.
- Auto captions show each line for at least 0.8 s and hold 0.3 s after the last word; when writing `captions` by hand, make `end` at least `start` plus the reading time.
- For Remotion cards like `key-points` and `compare-card`, count all the text on the card: five short points need 6 s or more.
- Use `cut_read` to compare each segment's length with the text on it. Text size and hierarchy: [[typography-hierarchy]]; caption looks: [[caption-styles]]; holds for animated text: [[kinetic-typography]]; how long name straps stay: [[lower-thirds]]; shot lengths: [[pacing-and-shot-length]].
