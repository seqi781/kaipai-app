---
id: before-after
title: 前后对比与变装
title_en: Before/after and transformations
topic: format
tags: [变装, 前后对比, 卡点]
sources: [vyralcontent/content-skills, rediumvex/ai-video-generator-claude, wuwangzhang1216/DirectorSKILL]
---
前后对比的内容就是**反差**，揭晓的那一下就是回报。变装、改造房间、清洁、健身、修图、设计都属于这一类。成败几乎全在两件事：前后画面对得齐不齐，揭晓卡没卡在节拍上。

## 两种结构
**A. 变装式（10~15 秒）**：前（普通状态，2~4 秒，常配一句「等一下」）→ 触发动作（遮镜头、转身、打响指、跳起）卡在音乐的重拍上 → 后（停 3~5 秒，展示）→ 能接回开头。

**B. 过程式（15~30 秒）**：
| 秒 | 内容 |
|---|---|
| 0~1 | 先闪一下「后」，吊胃口 |
| 1~4 | 「前」：越糟越好 |
| 4~10 | 过程快剪，每镜 0.3~0.8 秒 |
| 10~14 | 完整揭晓，卡在重拍上 |
| 14~15 | 左右分屏对比，或回到开头形成循环 |

开头的其他钩子：直接从「后」开始再倒叙；一个毁坏到美好的触发动作；时间压缩（「30 天」）。

## 画面要对齐
- 同一个机位、同样的景别、同样的光、同样的姿势。只有一个东西变，反差才可信（见 [[match-cut]]）。
- 拍「前」的时候就把「后」的机位定好：三脚架、地上贴标记。
- 光线一变，观众会以为是滤镜。

## 转场和声音
- 最常用：重拍上硬切。音乐的「起」或「爆点」就是揭晓的时刻（见 [[cut-to-the-beat]]）。
- 擦除 0.3~0.8 秒：从左往右读起来是「进步」，从下往上是「生长」；慢节奏的改造用 0.8 秒左右的叠化。
- 揭晓前加一个上扬的音效或吸气声，揭晓后可以留一拍安静。

## 常见错误
- 前后构图不一致，看不出是同一个人或同一个房间。
- 太早揭晓，或者「后」只露了半秒。
- 过程拖太长，变成了教程。
- 健身、护肤、医美的对比涉及功效宣传，要真实，平台对这类对比有规定（见 [[platform-rules]]）。

## 在开拍里
- 用户的素材：找机位一致的「前」和「后」，揭晓前的那一段用 `trans: "cut"`（默认就是硬切，转场写在转出的那一段上）；分屏可以把「前」做成叠加层 `kind: "video"`、`w: 0.5` 放在一边。
- 找爆点：`viral_beats`（爆款拆解插件）会给出音量突然变大的地方和每一拍的时间；没装这个插件时，问用户爆点在歌曲的第几秒，或者自己用 Bash 里的 ffmpeg 看音量变化找出来。然后算 `music.start`（歌曲里从第几秒开始放）= 爆点在歌里的秒数 − 揭晓片段在成片里的开始时间。
- 过程快剪：每段 `dur` 0.3~0.8 秒，长过程用 `speed` 2~4。
- 生成：绝不要用一条片段生成整个变化过程（人和房间会跟着变形）。先用 `ai_image` 出「前」，再把它放进 `reference_images` 出同构图的「后」，两张都看过、对得齐，再各自 `ai_video` 动起来，在剪辑里切换（见 [[reference-images]]）。
- 结尾可以设计成能接回开头的循环（见 [[loop-endings]]）。

<!-- en -->
In a before/after the **contrast is the content** and the reveal is the payoff. Outfit changes, room makeovers, cleaning, fitness, photo edits and design all belong here. Success comes down to two things: whether the before and after frames match, and whether the reveal lands on the beat.

## Two structures
**A. Transformation (10–15 s)**: before (ordinary, 2–4 s, often with a "wait for it") → a trigger gesture (covering the lens, a spin, a snap, a jump) on the music's drop → after (hold 3–5 s, show it off) → loop back to the start.

**B. Process (15–30 s)**:
| Seconds | What |
|---|---|
| 0–1 | A flash of the after, as a tease |
| 1–4 | The before: the worse the better |
| 4–10 | The process in fast cuts, 0.3–0.8 s per shot |
| 10–14 | The full reveal on the drop |
| 14–15 | Side-by-side, or back to the start as a loop |

Other openings: start on the after and go back; a destruction-to-beauty trigger; a time jump ("30 days").

## Make the frames match
- Same camera position, same framing, same light, same pose. Only one thing changes, which is what makes the contrast believable (see [[match-cut]]).
- Set up the after shot while shooting the before: a tripod, tape marks on the floor.
- If the light changes, viewers assume it's a filter.

## Transitions and sound
- The most common: a hard cut on the drop. The song's lift or drop is the moment of the reveal (see [[cut-to-the-beat]]).
- A wipe of 0.3–0.8 s: left to right reads as progress, bottom to top as growth; slow makeovers can use a dissolve of about 0.8 s.
- A riser or an intake of breath before the reveal, and a beat of quiet after it if you like.

## Common mistakes
- Before and after framed differently, so it's not obviously the same person or room.
- Revealing too early, or showing the after for half a second.
- A process so long it turns into a tutorial.
- Fitness, skincare and cosmetic results are health or efficacy claims: keep them real; platforms have rules for these comparisons (see [[platform-rules]]).

## In 开拍
- The user's footage: find a before and an after from the same position; the segment before the reveal keeps `trans: "cut"` (the default hard cut; a transition is set on the segment it leaves); for a split screen, put the before in an overlay with `kind: "video"`, `w: 0.5` on one side.
- Finding the drop: `viral_beats` (the viral breakdown plugin) gives where the loudness jumps and every beat's time; without that plugin, ask the user at which second the drop comes, or find it yourself with ffmpeg in Bash by looking at the loudness. Then set `music.start` (where in the song playback begins) = the drop's time in the song − the reveal segment's start in the video.
- Fast process cuts: segment `dur` 0.3–0.8 s; long processes at `speed` 2–4.
- Generation: never generate the whole transformation in one clip (the person or room morphs along with it). Make the before with `ai_image`, then pass it in `reference_images` to make an after with the same framing; check both line up, animate each with `ai_video`, and switch between them in the edit (see [[reference-images]]).
- The ending can be built to loop back to the start (see [[loop-endings]]).
