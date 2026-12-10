---
id: breakdown-method
title: 拆解方法（拉片）
title_en: How to break down a video
topic: viral
tags: [拉片, 爆款拆解, 分镜]
sources: [kelano86/reverse-video, JuneYaooo/rea-video, bkingfilm/lapian-notes, raojiacui/prompt-lens, lovisdotio/motion2code]
---
拉片就是把一条视频一个镜头一个镜头地过一遍：每一秒发生了什么、怎么拍怎么剪的、为什么这样做。拆爆款是为了学会它的做法，再用自己的内容做一条新的（见 [[remake-not-copy]]）。顺序很重要：**先测数字，再用眼睛看，最后才下判断**。先有观点再找证据，只会看见自己想看的。

## 什么时候用
用户发来一条爆款说「照这个做一条」；想学一个对标账号的风格（拆同一个号的 3~5 条，见 [[benchmark-accounts]]）；自己的视频数据不好，想和同类爆款逐秒对比。

## 步骤
1. **先当观众看一遍**：完整看完，只记感受——哪一秒想划走，哪一秒被抓住，看完最想转给谁。
2. **测量**：用开拍的拆解工具 `viral_breakdown` 拿到时长、每个镜头的起止和长度、每分钟剪切数、口播转写（第一句几秒开口、语速）、音乐节拍、响度曲线，以及每个镜头的帧（见 [[pacing-analysis]]）。
3. **核对测量**：检测会出错。叠化、慢速划像容易漏；快速摇镜、闪白、滚动的屏幕会被当成剪切；贴纸和字幕弹出不是剪切；AI 生成的「一镜到底」里常有画面变形转场，不是硬切。拿不准的剪切，看它前后的帧再定。
4. **逐镜描述**：每个镜头看开头、中间、结尾三帧，写景别、角度、运动，主体和动作，场景，光和色调，屏幕上的字，声音在做什么（见 [[shot-sizes]]、[[camera-movement]]）。再写「怎么做的」：实拍、录屏、AI 生成、素材库、动效、静图推拉——附上证据和把握，判断不了就写「待确认」。
5. **分节拍**：按内容真正变化的地方切段，不按等长切。每段写时间、功能（钩子、交代、承诺、证据、步骤、再钩、回报、引导）和一句话内容。开头单独细看（见 [[hook-analysis]]）。
6. **包装层**：字幕样式和每行字数、大字和花字、音效对齐了哪个画面、音乐在哪里变——全部放在同一条时间轴上。
7. **最后才解释**：用 [[why-it-works]] 的清单说明它为什么有效，全部填进 [[breakdown-template]]。

## 规矩
- 每条结论标来源：（测得）（听到）（看到 0:03）（推断）。推断不能写成事实。
- 不编人名、地名、品牌、字体；字体写「最接近的是某某，未确认」。
- 动作和运镜要从前后几帧看出来，一张静帧看不出镜头在动。
- 数字用来判断「这条哪里不寻常」，不是拿来照抄的目标。

## 常见错误
- 不核对就相信剪切数：画面帧率和文件帧率不一致时，重复帧能让剪切数虚高一倍以上。
- 只拆画面，不拆声音和字。
- 把原片的口播原话当成新片的脚本。

## 在开拍里
拆解工具只用来分析，原片不进剪辑单；也不要用 `web_download` 下载别人的视频来当素材。拆完用 `kb_save(topic="viral")` 存成笔记，再按 [[remake-workflow]] 做新片。

<!-- en -->
Breaking down a video means going through it shot by shot: what happens every second, how it was shot and cut, and why. You break down a hit to learn how it works, then make a new video with your own content (see [[remake-not-copy]]). The order matters: **numbers first, eyes second, opinions last**. Start from an opinion and you only find evidence for it.

## When to use this
The user sends a viral video and says "make one like this"; you want to learn a benchmark account's style (break down 3–5 videos from the same account; see [[benchmark-accounts]]); or one of the user's videos underperformed and you want to compare it second by second with a hit of the same kind.

## Steps
1. **Watch once as a viewer**: all the way through, noting only reactions: the second you wanted to swipe, the second you got hooked, who you'd send it to.
2. **Measure**: 开拍's breakdown tool `viral_breakdown` gives you the duration, each shot's start, end and length, cuts per minute, the transcript (when the first word lands, the speaking rate), the music's beats, the loudness curve, and frames from every shot (see [[pacing-analysis]]).
3. **Check the measurements**: detection makes mistakes. Dissolves and slow wipes get missed; fast pans, white flashes and scrolling screens get counted as cuts; stickers and captions popping in are not cuts; AI-generated "one-take" videos often morph from scene to scene inside a shot, which is not a hard cut. For any doubtful cut, look at the frames on both sides before deciding.
4. **Describe each shot**: look at frames from its start, middle and end, and write the shot size, angle and movement, the subject and action, the setting, the light and colour, the words on screen, and what the sound is doing (see [[shot-sizes]], [[camera-movement]]). Then write how it was made: live action, screen recording, AI-generated, stock, motion graphics, a still with a push-in. Give the evidence and how sure you are; when you can't tell, write "unconfirmed".
5. **Mark the beats**: split where the content really changes, not into equal lengths. For each beat write the time, its job (hook, context, promise, proof, step, re-hook, payoff, call to action) and one line on what happens. Study the opening on its own (see [[hook-analysis]]).
6. **The packaging layer**: caption style and words per line, big text and decorated text, which picture each sound effect is tied to, where the music changes. Put all of it on the same timeline.
7. **Explain last**: use the [[why-it-works]] checklist to say why it works, and fill everything into the [[breakdown-template]].

## Rules
- Tag every claim with where it comes from: (measured), (heard), (seen at 0:03), (inferred). Never write an inference as fact.
- Never invent names, places, brands or fonts; for a font write "closest match is X, not confirmed".
- Read actions and camera moves from several frames in a row; a single still can't show the camera moving.
- The numbers tell you what's unusual about this video; they are not targets to copy.

## Common mistakes
- Trusting the cut count unchecked: when the footage's frame rate differs from the file's, repeated frames can more than double the count.
- Breaking down the picture but not the sound and the text.
- Using the original's spoken words as the script for the new video.

## In 开拍
The breakdown tool is for analysis only: the original never goes into the cut, and don't use `web_download` to fetch other people's videos as footage. Save the finished breakdown with `kb_save(topic="viral")`, then make the new video following [[remake-workflow]].
