---
id: remake-not-copy
title: 复刻不是搬运
title_en: Remake, don't copy
topic: viral
tags: [复刻, 原创, 版权]
sources: [raojiacui/prompt-lens, JuneYaooo/rea-video, kelano86/reverse-video, Xiangyu-CAS/xiaohongshu-ops-skill, edenfunf/reelmimic, nexu-io/openmotion, Pluviobyte/video-production-skills]
---
复刻是学会一条爆款的做法，用自己的内容重新做一条；搬运是把别人的东西拿来再发一遍。界线很清楚：**结构、形式、节奏和技巧可以随便借；别人的画面、音乐、声音、脸、角色和原话都不能拿**。

## 借什么，不拿什么
| 可以借（做法） | 不能拿（别人的东西） |
|---|---|
| 结构：节拍顺序、每段的时长分配 | 画面：原片哪怕一秒、截图、录屏 |
| 形式：清单、前后对比、第一视角、开箱 | 音乐：原片里的那首歌 |
| 节奏：镜头长短、剪切密度、卡点方式 | 声音：原作者的嗓音，克隆也不行 |
| 技巧：匹配剪辑、变速、推镜、字幕样式的思路 | 脸：真人的样貌和肖像 |
| 选题角度、钩子的句式（用新的话写） | 角色：别人的 IP 人物、吉祥物、Logo、品牌 |
| | 原话：口播稿、字幕、金句、口头禅；封面的具体设计 |

原因有三：版权和肖像权；平台的原创规则，搬运会被限流（见 [[platform-rules]]）；观众——照抄的东西没有新意，原作者的粉丝一眼就认出来。

## 开拍怎么复刻
1. **先拆再改，分开写**：拆解只记原片（见 [[breakdown-method]]），改写另起一份，不在原片描述上直接改。
2. **逐个节拍替换**：保留这一段的功能和时长 → 换成用户的主体和场景 → 设计一个起同样作用的新动作 → 写新的提示词（见 [[reverse-prompting]]）→ 记下连续性：同一个人、同一身衣服要贯穿（见 [[character-consistency]]）。
3. **换了主体，动作要跟着改**：先问新主体做不做得到——没有口袋就不能插兜，厚羽绒服转身不会飘。做不到就换一个效果相同的动作，或者删掉。
4. **新的话、自己的证据**：口播按用户的口吻重写，用用户自己的经历、数据、案例（见 [[voiceover-writing]]）。
5. **包装最后加**：生成的镜头里不放字；字幕和大字在剪辑时按新口播的句子来放，不照搬原片的秒数（见 [[no-text-in-generations]]）。
6. **对比，并说实话**：把新片的镜头数、时长分配、开口时间和原片放在一起看。目标是结构一致、风格接近，绝不是逐帧照抄；做到哪一步就说哪一步，不说「1:1 复刻」。

## 灰色地带
- 用自己的表演参加热门挑战、热门模板，是平台鼓励的玩法；热门音频在 App 里加。
- 拿别人的画面做解说、反应视频，涉及另一套规则，开拍默认不做。

## 在开拍里
- 原片只交给拆解工具分析，不放进剪辑单的任何 `src`；不要用 `web_download` 下载别人的视频。
- 新镜头用用户自己的素材，或者 `ai_image` 先出起始帧、再用 `ai_video` / `ai_videos` 生成；配音用用户的声音或 `ai_voice`；音乐用用户有权用的，或者导出不带音乐的版本。
- 发布文案里可以写一句灵感来源，不放原片的任何画面。整个流程见 [[remake-workflow]]。

<!-- en -->
A remake learns how a hit works and makes a new video from your own content; copying takes someone else's material and posts it again. The line is clear: **structure, format, pacing and techniques are free to reuse; someone else's footage, music, voice, face, characters and exact words are not**.

## What to borrow, what to leave
| Free to borrow (how it's made) | Not yours to take (someone else's material) |
|---|---|
| Structure: the order of beats, how time is split | Footage: even one second of the original, screenshots, screen recordings of it |
| Format: list, before and after, POV, unboxing | Music: the song used in the original |
| Pacing: shot lengths, cut density, how cuts meet the beat | Voice: the creator's voice, cloned or not |
| Techniques: match cuts, speed ramps, push-ins, the idea behind a caption style | Faces: a real person's looks and likeness |
| Topic angles and hook patterns (written in new words) | Characters: someone's IP characters, mascots, logos, brands |
| | Exact words: the script, captions, signature lines, catchphrases; the specific cover design |

Three reasons: copyright and likeness rights; platform originality rules, which throttle reposts (see [[platform-rules]]); and the audience: a copy brings nothing new, and the creator's fans spot it at once.

## How 开拍 remakes
1. **Break down first, rewrite separately**: the breakdown records only the original (see [[breakdown-method]]); the rewrite is a separate document, never edits made on top of the description of the original.
2. **Replace beat by beat**: keep each beat's job and length → switch to the user's subject and setting → design a new action that does the same job → write a new prompt (see [[reverse-prompting]]) → note continuity: the same person in the same clothes throughout (see [[character-consistency]]).
3. **A new subject needs adapted actions**: first ask whether the new subject can do it: no pockets means no hands in pockets; a heavy down jacket doesn't swirl on a turn. If it can't, choose a different action with the same effect, or drop it.
4. **New words, the user's own evidence**: rewrite the voice-over in the user's voice, with the user's own experience, numbers and cases (see [[voiceover-writing]]).
5. **Packaging last**: no text in generated shots; captions and big text are placed in the cut along the new script's lines, not at the original's timestamps (see [[no-text-in-generations]]).
6. **Compare, and be honest**: put the new video's shot count, time split and first-word timing next to the original's. The aim is the same structure and a similar style, never a frame-by-frame copy; say how close you actually got, and never call it a "1:1 remake".

## Grey areas
- Joining a trending challenge or template with your own performance is something platforms encourage; add the trending audio in the app.
- Commentary or reaction videos built on someone else's footage follow a different set of rules; 开拍 doesn't make them by default.

## In 开拍
- The original is only handed to the breakdown tool for analysis; it never appears as a `src` in the cut, and don't use `web_download` to fetch other people's videos.
- New shots come from the user's own footage, or from a starting frame made with `ai_image` and then `ai_video` / `ai_videos`; the voice is the user's own or `ai_voice`; music is something the user has the rights to, or export without music.
- The publishing copy can name the inspiration in a line; none of the original's footage appears. For the whole process see [[remake-workflow]].
