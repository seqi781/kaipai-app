---
id: review-checklist
title: 成片自检清单
title_en: Review checklist
topic: workflow
tags: [自检, 质量, 导出前]
sources: [talsiach/take-one, digitalsamba/agent-video-toolkit, trustfuture/simon-skills, OpenMontageInc/OpenMontage]
---
导出前把片子当观众看一遍：手机大小、从头看到尾、先开声音看一遍再静音看一遍。然后按这张清单逐项过。只报告**真的检查过**的项，没看过的不说「没问题」。

## 开头
- 前 2 秒有钩子，画面在动；第一个声音不晚于 1 秒出现（见 [[hook-first-3-seconds]]）。
- 第 0 帧不是黑的、空的：很多平台默认拿它当封面。
- 第一个镜头不超过 5 秒左右。

## 节奏
- 每 2~4 秒有一次变化；没有超过 3 秒的静止画面（除非是故意的）。
- 没有 0.5 秒以上的黑场或空隙。
- 没有「片段放完、最后一帧定住」：素材比这一段短时会这样。
- 说话之间没有拖沓的停顿；音乐和切点对得上。

## 画面
- 字幕、字卡、贴图不挡脸。
- 一个画面一个重点。
- 生成镜头：手指、脸、产品、文字有没有变形；前后镜头的人和衣服是不是同一套（见 [[continuity]]）。
- 横转竖的画面，主体没被裁掉。

## 文字
- 手机上看得清：字高至少约为画面短边的 2.6%（1080 宽约 28 像素），标题更大（见 [[text-timing-readability]]）。
- 在安全区内，不被平台的标题、按钮挡住（见 [[safe-zones]]）。
- 错别字、人名、数字、单位都对；字幕和说的话一致。
- 数据是真的，示意数据标「示例」。

## 声音
- 人声清楚，音乐在人声下面；音效和画面同步（生成的音效常差 0.5 秒左右）。
- 没有爆音、没有突然的静音或突然变大。
- 响度：开拍导出时统一到 −14 LUFS，不用自己再调（见 [[loudness-targets]]）。

## 结尾和规格
- 结尾有行动号召或能循环；没有拖尾。
- 画幅、时长、分辨率合乎要发的平台（见 [[delivery-specs]]）。

## 怎么改
- 写下**最严重的三个问题**和时间点（「0:04 字幕压脸」），先改这三个。
- 最多改两轮；两轮后还有分歧，就带着问题清单问用户，别无限打磨。
- 「做好了」不等于「发出去了」：没发布就别说已发布。

## 在开拍里
- 小样是 540p，用来看节奏和内容；字的大小、清晰度在 1080p 导出后再看一眼。
- 抽帧检查：用 Bash 里的 ffmpeg 截出开头、中间、结尾和每个结构变化处的画面来看。
- 改问题用 `cut_edit`，只改点到的地方；`changes` 里核对一下只改了想改的。
- 确认后 `cut_export`，再写同名 `.md` 发布文案。要出多个版本见 [[versions-and-ab]]。

<!-- en -->
Before exporting, watch the video as a viewer would: phone-sized, start to finish, once with sound and once muted. Then go through this list item by item. Report only what you **actually checked**; never call something fine that you didn't look at.

## Opening
- A hook in the first 2 s with something moving; the first sound by 1 s at the latest (see [[hook-first-3-seconds]]).
- Frame 0 isn't black or empty: many platforms use it as the default cover.
- The first shot runs no longer than about 5 s.

## Pacing
- Something changes every 2–4 s; no still stretch over 3 s unless it's deliberate.
- No black gaps or holes of 0.5 s or more.
- No clip that runs out and freezes on its last frame (this happens when the source is shorter than its segment).
- No dragging pauses between lines; music and cuts agree.

## Picture
- Captions, cards and stickers never cover a face.
- One focal point per frame.
- Generated shots: fingers, faces, products and lettering not deformed; the same person in the same clothes from shot to shot (see [[continuity]]).
- Horizontal footage reframed for vertical still has its subject in frame.

## Text
- Readable on a phone: letters at least about 2.6% of the frame's short side (about 28 px at 1080 wide), titles bigger (see [[text-timing-readability]]).
- Inside the safe zones, not under the platform's caption and buttons (see [[safe-zones]]).
- Typos, names, numbers and units all correct; captions match what is said.
- Data is real; illustrative data is labelled as an example.

## Sound
- The voice is clear and the music sits under it; effects in sync with the picture (generated effects are often about half a second off).
- No distortion, no sudden drop-outs or jumps in level.
- Loudness: 开拍's export normalises to −14 LUFS, so don't adjust it by hand (see [[loudness-targets]]).

## Ending and specs
- The ending has a call to action or loops; no dead tail.
- Aspect ratio, length and resolution fit the target platform (see [[delivery-specs]]).

## How to fix
- Write down **the three worst problems** with timestamps ("0:04 caption over the face") and fix those first.
- Two rounds of fixes at most; if there's still disagreement after two, take the list of open issues to the user instead of polishing forever.
- "Made" is not "published": never say a video is out when it hasn't been posted.

## In 开拍
- The preview is 540p, good for judging rhythm and content; check text size and sharpness again in the 1080p export.
- Spot-check frames: grab the opening, middle, end and every structural change with ffmpeg in Bash and look at them.
- Fix problems with `cut_edit`, which changes only what you name; check its `changes` to make sure only what you meant changed.
- Once approved, `cut_export`, then write the publishing copy as a `.md` with the same name. For several versions see [[versions-and-ab]].
