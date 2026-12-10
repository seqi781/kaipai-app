---
id: choosing-music
title: 选配乐
title_en: Choosing music
topic: sound
tags: [配乐, 选曲, 版权]
sources: [digitalsamba/agent-video-toolkit, OpenMontageInc/OpenMontage, wuwangzhang1216/DirectorSKILL]
---
选配乐：先想清楚音乐在片子里要做什么，是定情绪、带节奏、托住人声，还是制造反差；再看速度、能量曲线和会不会抢人声；最后，只用有权使用的音乐。

## 先定它的任务
| 任务 | 适合的音乐 | 例子 |
|---|---|---|
| 带节奏 | 鼓点清楚、一直往前推 | 蒙太奇、旅行、产品展示 |
| 定情绪 | 音色和调性对路 | Vlog、故事、回忆 |
| 托住人声 | 安静、平稳、没有抢戏的旋律 | 口播、讲解 |
| 反差、讽刺 | 和画面相反的情绪 | 喜剧：手忙脚乱配欢快的小调 |
| 计时、紧张 | 持续的脉冲、往上走 | 倒计时、悬念 |

## 怎么选
1. **情绪 → 音色**：明亮的大调、拨弦、拍手是轻松开心；小调、铺底的长音、钢琴是安静和回忆；低音和重鼓是力量；lo-fi 是放松。
2. **速度（经验值，换算见 [[beats-and-bpm]]）**：情绪、安静 60~90 BPM；Vlog、生活、口播垫乐 90~110；产品、旅行 110~130；运动、燃 128~150 以上。
3. **能量曲线**：歌的起伏要和片子的起伏对上，副歌或 drop 放在片子的高潮（见 [[music-structure-editing]]）。一首 0:45 才进高潮的歌，对 20 秒的片子没用，除非从高潮前截。
4. **人声下面只用纯音乐**：歌词和说话抢同一份注意力。也避开旋律在中高频跳来跳去的曲子，选铺底型、节奏型的；音量起伏要平稳。
5. **对着画面试**：同一条剪辑配 2~3 首候选，音量拉平后逐个看，选那首让剪辑「像本来就该这么剪」的。
6. **一条短视频一首歌**；60 秒以上可以在大段落切换处换歌，两首交叉 1~2 秒。

## 版权（2026 年的情况）
- 能用：用户自己的音乐；CC0 和公有领域；CC BY（在发布文案里写明作者和出处）。
- 不能用：商业歌曲；自带协议的「免版税」曲库（比如 Pixabay 的协议不是 CC0）；CC BY-NC 用在商业内容上；CC BY-ND（CC 4.0 协议写明，把音乐和画面同步就算改编）。
- 平台曲库里的歌，只在那个平台的应用里添加时有授权，导出后带到别的平台就不算（见 [[trending-sounds]]）。

## 常见错误
- 带歌词的歌压在口播下面。
- 好听但情绪不对：搞笑内容配煽情钢琴。
- 节奏和剪辑对着干：慢镜头配 150 BPM 的鼓。
- 网上随手找的歌，不看协议。

## 在开拍里
- 下载用 `web_download`，它只接受公有领域、CC0、CC BY 和用户自己的文件。找歌可以用 Openverse 的接口：`https://api.openverse.org/v1/audio/?q=piano&license=cc0,by`（用 `web_read` 看结果），或者 Wikimedia Commons；下载前在原页面核对协议。
- `music: {"src": "media/song.mp3", "start": 从歌的第几秒开始, "volume": 0.8, "duck": true}`；有口播时 `volume` 设多少见 [[ducking]]。
- 试歌：同一条剪辑用 `cut_edit` 的 `{"op": "set", "id": "cut", "music": {"src": "media/b.mp3"}}` 换歌，分别看小样，让用户挑。
- CC BY 的署名写进 `output/` 里和成片同名的 .md 发布文案。
- 情绪怎么随片子起伏，见 [[emotion-arc]]。

<!-- en -->
Choosing music starts with the job the music does in the video: setting the mood, driving the rhythm, carrying a voice, or creating contrast. Then look at tempo, the energy curve and whether it fights the voice. And use only music you're allowed to use.

## Decide its job first
| Job | Music that fits | Example |
|---|---|---|
| Drive the rhythm | Clear drums, constant forward motion | Montages, travel, product showcases |
| Set the mood | The right instruments and key | Vlogs, stories, memories |
| Carry a voice | Quiet, steady, no attention-grabbing melody | Talking heads, explainers |
| Contrast, irony | The opposite emotion to the picture | Comedy: chaos over a cheerful tune |
| Clock, tension | A steady pulse, rising | Countdowns, suspense |

## How to choose
1. **Mood → sound**: bright major keys, plucks and claps feel light and happy; minor keys, sustained pads and piano feel quiet and reflective; sub bass and heavy drums feel powerful; lo-fi feels relaxed.
2. **Tempo (rules of thumb; conversions in [[beats-and-bpm]])**: emotional or calm 60–90 BPM; vlog, lifestyle, music under a talking head 90–110; product and travel 110–130; sport and hype 128–150 and up.
3. **Energy curve**: the song's rises and falls should match the video's; put the chorus or drop on the video's peak (see [[music-structure-editing]]). A song that only takes off at 0:45 is useless for a 20-second video unless you start just before the peak.
4. **Only instrumentals under a voice**: lyrics and speech compete for the same attention. Also avoid tracks whose melody jumps around the upper mids; choose pads and rhythm-led tracks with an even level.
5. **Audition against the picture**: put 2–3 candidates under the same cut, level-matched, and pick the one that makes the edit feel as if it had always been cut that way.
6. **One song per short**; past 60 seconds you can change song at a major section change, crossfading the two over 1–2 s.

## Licensing (as of 2026)
- Fine: the user's own music; CC0 and public domain; CC BY (credit the author and source in the post's text).
- Not fine: commercial songs; "royalty-free" libraries with their own licences (Pixabay's licence, for example, isn't CC0); CC BY-NC in commercial content; CC BY-ND (the CC 4.0 licences say that syncing music to moving images counts as adapting it).
- Songs from a platform's library are licensed only when added inside that platform's app; exported and taken to another platform, they aren't (see [[trending-sounds]]).

## Common mistakes
- A song with lyrics under a talking head.
- A good track with the wrong feeling: a tear-jerking piano under comedy.
- Rhythm fighting the edit: 150 BPM drums under slow motion.
- Grabbing a track from the web without reading its licence.

## In 开拍
- Download with `web_download`, which accepts only public-domain, CC0 and CC BY files and the user's own. To find music, use the Openverse API: `https://api.openverse.org/v1/audio/?q=piano&license=cc0,by` (read the results with `web_read`), or Wikimedia Commons; check the licence on the original page before downloading.
- `music: {"src": "media/song.mp3", "start": seconds into the song, "volume": 0.8, "duck": true}`; the right `volume` under a voice is in [[ducking]].
- Auditioning: swap the song on the same cut with `cut_edit` and `{"op": "set", "id": "cut", "music": {"src": "media/b.mp3"}}`, watch each preview, and let the user choose.
- Put CC BY credits in the publishing copy, the .md with the same name as the video in `output/`.
- How feelings rise and fall over a video: [[emotion-arc]].
