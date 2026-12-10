---
id: length-by-platform
title: 各平台时长
title_en: Length by platform
topic: platform
tags: [时长, 完播率, 多平台]
sources: [JuneYaooo/social-account-doctor, vyralcontent/content-skills, AgriciDaniel/claude-youtube, Jakeschincariol/instagram-agent-skill]
---
视频多长，先看内容有多少，再看平台。平台的上限只是天花板，不是目标：每多一秒都要配得上它占用的那一秒。短视频平台按完播和观看时长推荐，两者此消彼长——越短越容易看完，越长总时长越多。时长定错，后面怎么剪都补不回来。

## 速查表

| 平台 | 上限（2026 年的情况，以发布页为准） | 经验上合适的长度 |
|---|---|---|
| 抖音 | 因账号和入口而异 | 新号 15~30 秒；能留住人再做 1~3 分钟 |
| 小红书视频 | 因账号而异 | 没有公认的最佳长度，讲完就停 |
| B 站 | 很长，因账号而异 | 快剪、vlog 3~8 分钟；知识、测评 8~20 分钟 |
| 视频号 | 因账号而异 | 1~3 分钟；30 秒以下立不起价值 |
| TikTok | 因账号而异 | 15~30 秒；创作者分成要 1 分钟以上 |
| YouTube Shorts | 3 分钟 | 30~45 秒 |
| YouTube 长视频 | 未验证账号 15 分钟，验证后可到 12 小时 | 讲完就停；8 分钟以上才能插片中广告 |
| Instagram Reels | 3 分钟 | 15~45 秒 |

第三列都是创作者的经验值，不是平台规定。各平台细节见 [[douyin]]、[[bilibili]]、[[tiktok]]、[[youtube-shorts]]。

## 怎么定时长
1. **先算内容**：把要讲的点列出来，每点几秒。口播的经验语速：中文每分钟约 200~300 字，英文每分钟 150~200 词。算出来 40 秒就做 40 秒，不要硬凑 60 秒。
2. **新号做短**：没人认识你时，短的更容易被看完、被推下一轮；有了稳定观众再拉长。
3. **越长，钩子越多**：短视频里每 5~7 秒要有新东西，长视频大约每 30 秒换一次画面或抛一个问题（经验做法，见 [[retention-curve]]、[[pacing-and-shot-length]]）。
4. **15 秒以下做循环**：首尾相接，观众不知不觉看第二遍，完播率可以超过 100%（见 [[loop-endings]]）。
5. **一套素材出几个长度**：60 秒完整版、30 秒精华版、15 秒预告，分别发到合适的平台，再比较数据（见 [[versions-and-ab]]）。
6. **剪掉空白**：停顿、重复、「然后呢」是最容易删的秒数（见 [[cutting-dead-air]]）。

## 完播率要按时长比
抖音的行业经验值（非官方）：30 秒内的视频完播 35%~55% 算合格；30~60 秒是 20%~35%；1~3 分钟是 12%~25%。所以 2 分钟视频 20% 的完播，可能比 15 秒视频 40% 更好——只拿同样长度的自己做比较（见 [[metrics-that-matter]]）。

## 常见错误
- 为了够 1 分钟的分成门槛注水，完播和口碑一起掉。
- 一个长度发所有平台：B 站嫌短，抖音嫌长。

## 在开拍里
- 剪辑单的总时长就是所有片段 `dur` 之和。
- 做短版：从长版用 `cut_edit` 删段、缩 `dur`，导出后用 `works_update` 归到 `group: "30 秒版"`，长短版都留着。

<!-- en -->
How long a video should be depends first on how much it has to say, then on the platform. A platform's maximum is a ceiling, not a target: every second has to earn its place. Short-video platforms rank on completion and on watch time, and the two pull against each other: shorter is easier to finish, longer adds up to more minutes. Get the length wrong and no amount of editing makes up for it.

## Quick reference

| Platform | Limit (as of 2026; check the upload page) | Length that tends to work |
|---|---|---|
| Douyin | varies by account and entry point | new accounts 15–30 s; 1–3 min once you can hold people |
| Xiaohongshu video | varies by account | no agreed best length; stop when you're done |
| Bilibili | very long, varies by account | fast edits and vlogs 3–8 min; explainers and reviews 8–20 min |
| WeChat Channels | varies by account | 1–3 min; under 30 s can't establish value |
| TikTok | varies by account | 15–30 s; Creator Rewards need over 1 min |
| YouTube Shorts | 3 min | 30–45 s |
| YouTube long form | 15 min unverified, up to 12 h once verified | stop when you're done; mid-roll ads need 8 min+ |
| Instagram Reels | 3 min | 15–45 s |

The third column is creators' rules of thumb, not platform rules. See [[douyin]], [[bilibili]], [[tiktok]] and [[youtube-shorts]] for each platform.

## Deciding the length
1. **Count the content**: list the points and give each a few seconds. Rule-of-thumb speaking rates: Chinese 200–300 characters a minute, English 150–200 words a minute. If it comes to 40 seconds, make 40 seconds, not a padded 60.
2. **New accounts go short**: when nobody knows you, short videos are finished more often and get pushed to the next round; lengthen once you have a steady audience.
3. **Longer means more hooks**: short videos need something new every 5–7 seconds; long videos a new picture or question about every 30 seconds (rules of thumb; see [[retention-curve]], [[pacing-and-shot-length]]).
4. **Under 15 seconds, loop**: join the end to the start so viewers drift into a second watch; completion can pass 100% (see [[loop-endings]]).
5. **One shoot, several lengths**: a 60-second full version, a 30-second highlight and a 15-second teaser, each for the platform that suits it, then compare the numbers (see [[versions-and-ab]]).
6. **Cut dead air**: pauses, repeats and "so, um" are the easiest seconds to lose (see [[cutting-dead-air]]).

## Compare completion at equal length
Douyin industry rules of thumb (unofficial): under 30 seconds, 35–55% completion is fine; 30–60 seconds, 20–35%; 1–3 minutes, 12–25%. So 20% completion on a two-minute video may beat 40% on a fifteen-second one; only compare against your own videos of similar length (see [[metrics-that-matter]]).

## Common mistakes
- Padding past one minute to qualify for a revenue program; completion and goodwill both drop.
- One length for every platform: too short for Bilibili, too long for Douyin.

## In 开拍
- The length of a cut is the sum of its segments' `dur`.
- For a short version, start from the long one with `cut_edit` (delete segments, shorten `dur`), export, and file it with `works_update` under `group: "30-second version"`, keeping both.
