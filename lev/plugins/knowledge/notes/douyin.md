---
id: douyin
title: 抖音
title_en: Douyin
topic: platform
tags: [抖音, 完播率, 竖屏]
sources: [JuneYaooo/social-account-doctor, liuhaisi2026212-maker/taishang-laojun, trustfuture/simon-skills]
---
抖音按兴趣推荐：新视频先推给一小批可能感兴趣的人，看得完、看得久、有互动，才放进更大的流量池。粉丝多少不是门票，每一条都要自己过关。最常被提到的信号是**完播率，尤其是 5 秒完播**：前几秒留不住人，后面拍得再好也推不出去。

## 什么时候看这篇
做抖音版的竖屏短视频、口播、带货、剧情时。横屏长片的主场在 [[bilibili]] 和 [[youtube-long-form]]。

## 格式（2026 年的情况，以发布页为准）
- 9:16、1080×1920 竖屏为主；横屏也能发，但信息流里竖屏占满整屏。
- 信息流自动播放，**第一帧就是观众真正看到的封面**；个人主页网格显示竖封面，发布时可以另设 3:4 竖封面和 4:3 横封面。
- 标题（作品描述）控制在 30 字左右，带 3~5 个话题。抖音搜索量很大，标题和口播里都要有观众会搜的词（见 [[titles-tags-seo]]）。

## 怎么做
1. **时长**：经验做法是新号先做 15~30 秒，完播跑通了再加长；知识、剧情能留住人再做 1~3 分钟（见 [[length-by-platform]]）。
2. **开头**：第一帧放结果或最炸的画面，第一句直接进主题，砍掉「大家好」和自我介绍（见 [[hook-first-3-seconds]]）。
3. **中段**：常见的经验说法是每 5~7 秒给一个新东西——反转、数字、换画面；不要有 5 秒以上不动的镜头（见 [[pattern-interrupts]]）。
4. **字幕**：烧进画面，避开底部文案区和右侧按钮（见 [[safe-zones]]）。
5. **声音**：大多数人开着声音看。抖音曲库里的歌授权在抖音站内使用，不等于能剪进导出的成片：要么用自己有权用的音乐，要么导出不带音乐的版本，发布时在抖音里选曲。
6. **结尾**：给一个评论的理由（提问、二选一），或者做成首尾相接的循环（见 [[loop-endings]]）。

## 数据怎么看
行业经验值（抖音从未公布硬阈值）：30 秒内的视频，完播 35%~55% 算合格；5 秒完播低于 40%，基本说明钩子没立住。先修完播，再修互动，最后修人设，顺序不要反（见 [[metrics-that-matter]]）。

## 常见错误
- 首帧是黑屏、Logo、慢慢推近的空镜。
- 口播、字幕、封面里出现「最」「第一」，或者微信号、二维码这类站外导流（见 [[platform-rules]]）。
- AI 生成的画面、声音、数字人没有勾选「内容由 AI 生成」的声明。
- 搬运别人的视频，只加滤镜和字。

## 在开拍里
- 剪辑单 `aspect: "9:16"`，第一个片段放最强的镜头，`dur` 1~2 秒；字幕 `caption_pos: "lower"`。
- 导出后用 `works_update` 把这一版归到 `group: "抖音版"`，`cover` 指到大字最清楚的那一秒。

<!-- en -->
Douyin recommends by interest: a new video goes to a small batch of likely viewers first, and only reaches a bigger pool if they finish it, watch long and react. Follower count is not a ticket; every video earns its own reach. The signal people cite most is **completion, especially 5-second retention**: lose viewers in the first seconds and nothing that follows gets a chance.

## When to use this
Making the Douyin version of a vertical short, talking head, product video or skit. Horizontal long-form lives on [[bilibili]] and [[youtube-long-form]].

## Format (as of 2026; check the upload page)
- 9:16 at 1080×1920 first; horizontal is allowed, but vertical fills the whole feed.
- The feed autoplays, so **the first frame is the cover people actually see**. The profile grid shows a vertical cover, and the upload page lets you set a 3:4 vertical and a 4:3 horizontal cover.
- Keep the title (description) to about 30 characters with 3–5 hashtags. Douyin search is big: put the words people would type into the title and the voice-over (see [[titles-tags-seo]]).

## How
1. **Length**: the usual advice is 15–30 s for a new account until completion works, then longer; 1–3 min for explainers and skits that can hold people (see [[length-by-platform]]).
2. **Opening**: the first frame is the result or the most striking image; the first line goes straight in, no "大家好" and no self-introduction (see [[hook-first-3-seconds]]).
3. **Middle**: a common rule of thumb is something new every 5–7 s: a turn, a number, a new picture. No shot that sits still for 5 s or more (see [[pattern-interrupts]]).
4. **Captions**: burned in, clear of the caption area at the bottom and the buttons on the right (see [[safe-zones]]).
5. **Sound**: most viewers watch with sound on. Songs in Douyin's library are licensed for use inside Douyin, not for your exported file: use music you have the rights to, or export without music and pick a track in the app when posting.
6. **Ending**: give a reason to comment (a question, an either/or), or make it loop back to the start (see [[loop-endings]]).

## Reading the numbers
Industry rules of thumb (Douyin has never published thresholds): for videos under 30 s, 35–55% completion is fine; 5-second retention under 40% usually means the hook didn't land. Fix completion first, then engagement, then persona, in that order (see [[metrics-that-matter]]).

## Common mistakes
- A black first frame, a logo, or a slow push-in on an empty shot.
- "Best", "No. 1", WeChat IDs or QR codes in the voice-over, captions or cover: superlatives break advertising law and contact details count as pulling traffic off the platform (see [[platform-rules]]).
- AI-generated pictures, voices or avatars posted without ticking the "AI-generated" declaration.
- Reposting someone else's video with only a filter and text added.

## In 开拍
- Cut with `aspect: "9:16"`, the strongest shot first at `dur` 1–2 s; captions at `caption_pos: "lower"`.
- After export, `works_update` puts this version in `group: "Douyin version"` and points `cover` at the second where the big text reads best.
