---
id: hook-first-3-seconds
title: 前 3 秒钩子
title_en: The first 3 seconds
topic: story
tags: [开头, 完播率, 短视频]
sources: [rediumvex/viral-hooks-skill, vyralcontent/content-skills, Jakeschincariol/youtube-agent-skill, JuneYaooo/social-account-doctor]
---
短视频的去留在前 1~3 秒就定了：观众用拇指投票，第一帧不抓人，后面拍得再好也没人看到。钩子要同时在**画面、声音、文字**三条线上开口，而不是只靠一句话。

## 三条线同时开口
- **画面**：第一帧就是最有张力的画面——结果、冲突、反常的东西、人脸特写，或者正在发生的动作。不要用空镜、Logo、片头、慢慢淡入。
- **声音**：第一个字就进主题（「这个 30 块的东西……」），或者一个抓耳的声音（撞击、开瓶、反常的安静）。不要「大家好，我是……」。
- **文字**：屏幕上 3~8 个字说出「看下去能得到什么」，在第一帧就出现，放在安全区里（见 [[safe-zones]]、[[on-screen-text-hooks]]）。

三条线说的是同一件事，互相加强：画面给证据，声音给悬念，文字给承诺。

## 常用的开法
| 开法 | 画面 | 第一句 |
|---|---|---|
| 结果先行 | 先给成品/结果 | 「这是我用 3 天做出来的……」 |
| 反常识 | 一个让人意外的动作 | 「别再这样洗锅了」 |
| 提问 | 人物直视镜头 | 「为什么高铁上的饭这么贵？」 |
| 悬念 | 只露一半的东西 | 「打开之前我没想到会是这样」 |
| 身份点名 | 目标人群的典型场景 | 「如果你也是租房的……」 |
| 动作中切入 | 动作已经在发生 | 直接从中间开始，没有铺垫 |

更多句式见 [[hook-formulas]]，背后的原理见 [[curiosity-gap]] 和 [[open-loops]]。

## 检查清单
1. 关掉声音，只看第一帧：知道这条讲什么吗？
2. 只听前 3 秒：想听下去吗？
3. 第 3 秒之前有没有一次画面变化（切镜头、推近、文字出现）？见 [[pattern-interrupts]]。
4. 钩子答应的东西，结尾兑现了吗？没兑现就是标题党，完播和口碑都会掉（见 [[payoff-and-twist]]）。

## 常见错误
- 先自我介绍、先讲背景、先放片头动画（片头放到钩子之后，或者干脆不要，见 [[title-sequences]]）。
- 钩子和内容无关，骗进来又留不住。
- 第一句话太长：口播第一句控制在 10 个字左右、2 秒内说完。

## 在开拍里
- 剪辑单的第一个片段就放最强的画面，`dur` 1~2 秒，第二个片段在 3 秒前切进来。
- 开头大字用片段的 `text` + `text_style: "title"`，或者叠加层；竖屏把字幕放 `caption_pos: "lower"`，别被平台按钮挡住。
- 生成镜头时，专门为开头生成一条「最反常、最有冲击力」的镜头（见 [[video-prompt-anatomy]]），不要拿普通镜头凑。
- 做两三个不同钩子的版本让用户挑，见 [[versions-and-ab]]。

<!-- en -->
A short video is decided in its first one to three seconds: viewers vote with their thumb, and if the first frame doesn't grab them, nothing that comes later gets seen. A hook has to open on **picture, sound and text** at once, not rely on one line.

## Open on all three tracks
- **Picture**: the first frame is the strongest image you have: the result, a conflict, something odd, a face up close, or an action already happening. No establishing shots, logos, intros or slow fades.
- **Sound**: the first word is on topic ("This $4 thing…"), or an ear-catching sound (an impact, a bottle opening, a sudden silence). No "Hi guys, welcome back".
- **Text**: 3–8 words on screen saying what the viewer gets by staying, there from frame one and inside the safe zone (see [[safe-zones]], [[on-screen-text-hooks]]).

All three say the same thing and reinforce each other: the picture is the evidence, the sound the suspense, the text the promise.

## Openings that work
| Opening | Picture | First line |
|---|---|---|
| Result first | Show the finished thing | "I built this in three days…" |
| Contrarian | An unexpected action | "Stop washing your pan like this" |
| Question | Someone looking into the lens | "Why is train food so expensive?" |
| Suspense | Something half hidden | "I didn't expect this when I opened it" |
| Call out the viewer | A typical scene of the audience | "If you rent your flat…" |
| Start mid-action | The action is already happening | Begin in the middle, no warm-up |

More lines in [[hook-formulas]]; the mechanics behind them in [[curiosity-gap]] and [[open-loops]].

## Checklist
1. Mute it and look at the first frame: is it clear what this is about?
2. Listen to the first three seconds only: do you want to hear more?
3. Is there a visual change (a cut, a push-in, text appearing) before second 3? See [[pattern-interrupts]].
4. Does the ending deliver what the hook promised? If not, it's clickbait and both completion and trust drop (see [[payoff-and-twist]]).

## Common mistakes
- Introducing yourself, giving background or playing an intro first (put a title after the hook or drop it; see [[title-sequences]]).
- A hook unrelated to the content: it pulls people in and loses them.
- A first sentence that runs long: keep the first spoken line under about two seconds.

## In 开拍
- Put the strongest shot first in the cut, `dur` 1–2 s, with the next segment cutting in before second 3.
- The opening text: the segment's `text` with `text_style: "title"`, or an overlay; on vertical video set `caption_pos: "lower"` so the platform's buttons don't cover the captions.
- When generating shots, generate one clip specially for the opening, the most unusual, striking moment (see [[video-prompt-anatomy]]), rather than reusing an ordinary shot.
- Offer two or three versions with different hooks for the user to choose from: see [[versions-and-ab]].
