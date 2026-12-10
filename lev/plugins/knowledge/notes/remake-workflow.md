---
id: remake-workflow
title: 复刻爆款流程
title_en: Remaking a viral video
topic: workflow
tags: [复刻, 拆解, 爆款]
sources: [kelano86/reverse-video, JuneYaooo/rea-video, OpenMontageInc/OpenMontage, Pluviobyte/video-production-skills, talsiach/take-one]
---
复刻爆款是**借结构、换内容**：把一条火了的视频拆成能量化的骨架（多长、几个镜头、钩子在哪、节奏多快、每一拍干什么），再用自己的素材、自己的话按这个骨架做一条新的。照抄画面和台词不是复刻，是搬运（见 [[remake-not-copy]]）。

## 六步
1. **拿到原片**：一个链接（拆解工具会下载），或者用户把文件放进 `media/`。
2. **拆解**：先数字，再画面，最后才是观点（见 [[breakdown-method]]）。
3. **蓝图**：用新的话写出这条片子的「公式」。
4. **新素材**：用户的真实素材 + 生成的镜头。
5. **剪辑**：按蓝图的时间点剪。
6. **对比**：新片和原片并排看，对数字，补差距。

## 拆解要记下的数字
| 项目 | 怎么得到 | 参考（经验值） |
|---|---|---|
| 时长、镜头数、平均镜头长度 | 镜头切换时间 | 每分钟切点：10~20 平稳，20~40 快，40 以上很赶 |
| 语速 | 转写的字数 ÷ 时长 | 和同类视频比快还是慢 |
| 钩子 | 前 3 秒的画面、声音、字分别是什么 | 见 [[hook-analysis]] |
| 重新抓人的点 | 新信息、反转、画面突变出现在哪 | 大约每 15%~25% 的片长一次 |
| 文字、音乐 | 字什么时候出、音乐在哪变 | 见 [[pacing-analysis]] |

然后逐镜头记：时间、这一拍的作用（钩子、证据、转折、行动号召）、画面五要素（主体、主体动作、场景和叠加的字图、景别、运镜，没有就写「无」）、做法（实拍、生成视频、动效、录屏、照片推拉、静帧）。每一条判断标明来源：量出来的、听到的、在几分几秒看到的、还是推测的。表格模板见 [[breakdown-template]]。

## 蓝图
- 保留：结构、每一拍的作用、时长比例、节奏。
- 换掉：题材、素材、台词（用自己的话）、外观。原片的画面、配音、音乐、台词都不进成片。
- 定好要像到什么程度：只像结构 / 结构加镜头语言 / 结构加风格。
- 给用户两三个方向选；先做一个样片（钩子 + 中间一场戏，10~15 秒），确认了再做全片。
- 为什么这条会火，写成一两句（见 [[why-it-works]]）；用画面反推提示词见 [[reverse-prompting]]。

## 常见错误
- 只凭感觉说「节奏快」，没有数字。
- 照抄台词、构图、音乐，变成搬运。
- 只学了表面（滤镜、字体），没学到结构。
- 没有对比就交付。

## 一次实测学到的（2026-12-10）
开拍在后台一次跑完一条 20 秒饮料产品片的复刻（53 分钟，生成 2.74 元，模型 1.81 美元）。学到的：
- **先数清有几个画面**：「同一构图只换底色」的跳切最容易被数成一个镜头。拆解工具现在按颜色找剪辑点，还是要扫一眼接触表；数字对不上，就逐帧核对。
- **首帧一组一起出**：用 `ai_images`，一次最多 12 张（同时生成 8 张）。一张一张出，那次光首帧就花了 32 分钟；同一天用 `ai_images` 重跑，首帧 13 分钟。
- **包装上有字的产品**：先出一张准确的主图，其余镜头都拿它当参考图。`muse-image` 不肯印字时，写「参考图包装上本来就有的字原样保留」，多半能过，偶尔还要再试一次（见 [[model-notes-muse]]）。
- **视频额度花在动作上**：0.5 秒左右的换色镜头，静图加轻推就够；开罐、加冰、倒饮料这种动作链才值得生成视频。12 条额度留 1 条返工。
- **没有音乐生成服务时**（比如 ElevenLabs 免费档用不了音乐接口），可以按原片的速度用代码合成：
  - 先算好每一拍的时间（第一拍 + k × 拍长），剪辑点直接放在这些时间上；
  - 合成的配乐听感单薄，交付时告诉用户，换一首可商用的曲子会更好。
- **剪辑点按绝对帧位置算**：每个点四舍五入到帧，不要把每段时长累加，误差会越积越多。
- **数字对不上时先怀疑测量**：对比工具和自己核对的结果对不上，先查测量，再改成片。那次对比工具说只有 17% 卡拍，原因是当时测拍子的算法每拍早 65 毫秒（已修），成片其实卡得很准。
- **别的类型也有实测经验**：复刻带旁白的 3D 科普、讲解片，先读 [[explainer-animation]] 的「一次实测学到的」（看不见的东西配颜色、先配音再按字切画面）和 [[model-notes-muse]] 第 13 条（3D 卡通风格会把人画小）。

## 在开拍里（2026 年 12 月的情况）
- 爆款拆解插件（`viral`）一步做完拆解：`viral_breakdown(链接或 media/ 里的视频, lang)`。
  - 原片下载到 `.lev/breakdowns/<id>/`，剪辑单拿不到它。抖音等平台常要登录，下载不了就请用户把视频存下来放进 `media/`。
  - 测出镜头和转场、节奏、配乐速度和卡点、响度、能量曲线，并转写台词；
  - 每个镜头取三帧，让看图模型写一句：怎么拍的、景别、运镜、画面上的字；
  - 出接触表和前 3 秒的帧条。
- `viral_plan(id, clips=12, aspect)` 出蓝图：
  - 要生成哪几条片段：相邻的短镜头合成一条，按原片的剪辑点切开；
  - 台词槽、要找多少 BPM 的音乐、剪辑单骨架、要对照的数字。
  - 录屏、动效、字卡、照片类的镜头照原样做，不用生成。
- 新素材按 [[ai-generation-pipeline]] 生成。新音乐用 `viral_beats` 测出拍子，剪辑点落在拍子上。剪辑单的 `why` 写上这一段对应蓝图的哪一拍。
- 对比：导出后用 `viral_compare(id, "output/<成片>.mp4")`。
  - 长度、镜头数、平均镜头、第一刀、前 3 秒刀数、每段刀数、转场、卡点、响度、语速并排列出；
  - 两条能量曲线上下对齐；
  - 再对照两边的接触表看。
- 拆解和蓝图用 `kb_save` 存成笔记（`topic: "viral"`），以后同类视频可以 `kb_search` 找到。更多拆解方法见 [[viral-overview]]。

<!-- en -->
Remaking a hit means **borrowing the structure and replacing the content**: break a viral video into a measurable skeleton (how long, how many shots, where the hook is, how fast it moves, what each beat does), then make a new one on that skeleton with your own material and your own words. Copying its pictures and lines isn't a remake, it's reposting (see [[remake-not-copy]]).

## Six steps
1. **Get the original**: a link (the breakdown tool downloads it), or the user puts the file in `media/`.
2. **Break it down**: numbers first, eyes second, opinions last (see [[breakdown-method]]).
3. **Blueprint**: write the video's formula in new words.
4. **New material**: the user's real material + generated shots.
5. **Cut**: to the blueprint's timings.
6. **Compare**: watch the new video next to the original, compare the numbers, close the gaps.

## Numbers to record
| Item | How to get it | Reference (rules of thumb) |
|---|---|---|
| Length, shot count, average shot length | The shot-change times | Cuts per minute: 10–20 calm, 20–40 fast, 40+ frantic |
| Speaking rate | Transcript words ÷ duration | About 150 wpm is conversational, 180–200 fast, 220+ very fast |
| Hook | What picture, sound and text are in the first 3 s | See [[hook-analysis]] |
| Re-hooks | Where new information, a twist or a sudden visual change comes | Roughly every 15–25% of the runtime |
| Text and music | When text appears, where the music changes | See [[pacing-analysis]] |

Then shot by shot: time, the beat's job (hook, proof, turn, call to action), five aspects of the picture (subject, subject motion, setting with overlaid text and graphics, framing, camera move; write "none" where there isn't one), and how it was made (live action, generated video, motion graphics, screen recording, moving still, static hold). Tag every claim with its source: measured, heard, seen at m:ss, or inferred. The table template is in [[breakdown-template]].

## Blueprint
- Keep: the structure, each beat's job, the time proportions, the pace.
- Replace: topic, material, lines (in your own words), look. None of the original's footage, voice, music or lines go into the new video.
- Decide how close to go: structure only / structure plus shot language / structure plus style.
- Offer the user two or three directions; make a sample first (the hook + one middle scene, 10–15 s) and the full video once it's approved.
- Write why it took off in a sentence or two (see [[why-it-works]]); for working back from pictures to prompts see [[reverse-prompting]].

## Common mistakes
- Saying "the pace is fast" from a feeling, with no numbers.
- Copying lines, framing or music, which turns it into a repost.
- Learning only the surface (filter, font) and missing the structure.
- Delivering without comparing.

## What one real run taught (2026-12-10)
开拍 remade a 20-second drink ad in one unattended background run (53 minutes, ¥2.74 of generation, $1.81 of model). Lessons:
- **Count the pictures first**: jump cuts that keep the framing and only swap the backdrop colour are the easiest to count as one shot. The breakdown tool finds cuts by colour now, but still glance at the contact sheet; if the numbers disagree, check frame by frame.
- **Make starting frames as a set**: `ai_images`, up to 12 per call (8 generating at once). One at a time, the starting frames alone took 32 minutes; rerun the same day with `ai_images`, they took 13.
- **Products with words on the packaging**: make one accurate master image first and use it as the reference for every other shot. When `muse-image` won't print the words, say "keep the words already printed on the reference packaging exactly as they are"; it usually goes through, now and then only on a second try (see [[model-notes-muse]]).
- **Spend video clips on actions**: a half-second colour-swap shot is fine as a still with a gentle push-in; action chains (opening the can, adding ice, pouring) are worth generated video. Keep one of the 12 clips for a redo.
- **With no music generation available** (ElevenLabs' free plan can't use the music API), a track can be synthesized in code at the original's tempo:
  - work out every beat's time first (first beat + k × beat length) and put the cuts on those times;
  - a synthesized track sounds thin, so tell the user a licensed song would do better.
- **Place cuts on absolute frame positions**: round each cut to a frame; adding up segment lengths lets the error grow.
- **When the numbers disagree, suspect the measurement first**: if the compare tool disagrees with your own check, look at the measuring before changing the video. That run's compare tool reported 17% of cuts on the beat because the beat tracker then put every beat 65 ms early (since fixed); the cuts were actually on the beat.
- **Other kinds have lessons too**: before remaking a voiced 3D science or explainer short, read "What one real run taught" in [[explainer-animation]] (colour-code what can't be seen; record the voice first and cut on its word timings) and habit 13 in [[model-notes-muse]] (a 3D cartoon look makes people younger).

## In 开拍 (as of December 2026)
- The viral breakdown plugin (`viral`) does the breakdown in one call: `viral_breakdown(link or a video in media/, lang)`.
  - It downloads the original into `.lev/breakdowns/<id>/`, where the cut can't reach it. If a link won't download (Douyin and others often need a login), ask the user to save the video into `media/`.
  - It finds the shots and transitions and measures pacing, the music's tempo and cuts on the beat, loudness and the energy curve, and transcribes what is said.
  - The vision model writes one line per shot from three frames: how it was made, shot size, camera move, on-screen text.
  - It makes contact sheets and a strip of the first 3 s.
- `viral_plan(id, clips=12, aspect)` gives the blueprint:
  - the clips to generate: short neighbouring shots share one clip, cut at the original's cut points;
  - script slots, the tempo of music to look for, a cut skeleton and the numbers to check.
  - Make screen recordings, motion graphics, text cards and photos that way instead of generating them.
- Generate the new material with [[ai-generation-pipeline]]. Measure the new music's beats with `viral_beats` and land the cuts on them. Each segment's `why` in the cut names the blueprint beat it fills.
- Compare: after exporting, run `viral_compare(id, "output/<video>.mp4")`.
  - It puts side by side: length, shots, average shot, first cut, cuts in the first 3 s, cuts per quarter, transitions, cuts on the beat, loudness and speech rate.
  - It draws both energy curves one above the other.
  - Then look at the two sets of contact sheets next to each other.
- Save the breakdown and blueprint as a note with `kb_save` (`topic: "viral"`) so similar videos can find it later with `kb_search`. More on breakdowns in [[viral-overview]].
