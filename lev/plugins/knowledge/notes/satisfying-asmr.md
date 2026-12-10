---
id: satisfying-asmr
title: 解压与 ASMR
title_en: Satisfying and ASMR
topic: format
tags: [解压, ASMR, 循环]
sources: [rediumvex/ai-video-generator-claude, wuwangzhang1216/DirectorSKILL, YouMind-OpenLab/awesome-seedance-2-prompts]
---
解压视频只靠**画面和声音**：完美的切割、整齐的排列、慢慢流动的液体、清脆的声音。没有故事、没有台词，让人一遍一遍地看。ASMR 更偏声音：轻敲、摩擦、咀嚼、耳语。

## 常见题材
- 切割和挤压：动力沙、肥皂、蛋糕、玻璃样的糖。
- 清洁和修复：高压水枪洗地、旧物翻新、房间整理（脏 → 过程 → 干净）。
- 整齐和填满：收纳、排列、颜料混合、液体倒满。
- ASMR 声音：敲击、刷子、撕胶带、咬脆的东西。

## 结构
- **8~20 秒循环**：第一帧就已经在动作里（没有片头），一个连续的过程，最后一帧接回第一帧（见 [[loop-endings]]）。
- **30~60 秒序列**：修复类按「脏 → 3~5 个过程 → 揭晓」排，每个过程一个特写，最后一个大的干净画面。
- 动作要完整：切下去就要切到底，倒就要倒满；半截剪掉最让人难受。

## 镜头
- 微距特写，固定机位（三脚架），俯拍或和表面平齐（见 [[insert-and-detail-shots]]）。
- 柔和均匀的光，侧光让纹理显出来；背景干净。
- 液体、粉末适合慢动作；颜色饱和但别过头。

## 声音是一半
- 近距离收音，声音清脆、和画面严格同步（见 [[sound-effects]]）。
- 不配乐，或者音乐极轻；不说话，或者只有耳语。
- 去掉底噪和嗡嗡声；剪的时候别切断一个声音的尾巴。

## 常见错误
- 用音乐盖住了声音。
- 镜头晃，或者推拉过多。
- 动作没做完就切走。
- 声音不同步：生成的音效常常差 0.5 秒左右。

## 在开拍里
- 用户的素材：`keep_audio: 1`，不加 `music`（或者音量很低、不设 `duck`）；片段在动作开始前切入、在动作完成后切出。
- 循环：最后一段的结尾和第一段的开头选相似的画面，最后一段 `trans` 保持 `"cut"`，平台循环播放时才看不出接缝。
- 生成：慢动作要写进提示词，不要对生成的片段用 `speed: 0.5`：生成的是 24 帧，放慢后会一卡一卡。材料、质地和声音都要写清楚（见 [[sound-in-prompts]]），动作按顺序写出物体最后变成什么样（见 [[motion-description]]）。
- 一条只拍一个动作，3~5 秒；返回 `"sound": false` 的片段要换掉或者配音效。修复类题材的「前后」做法见 [[before-after]]。
- 声音和音效同步要在小样里看一遍，再导出。

<!-- en -->
Satisfying videos run on **picture and sound alone**: a perfect cut, things lining up, liquid flowing slowly, crisp sound. No story, no lines, and people watch them again and again. ASMR leans further into sound: tapping, brushing, crunching, whispering.

## Common subjects
- Cutting and squishing: kinetic sand, soap, cakes, glass-like candy.
- Cleaning and restoring: pressure-washing a patio, restoring old objects, tidying a room (dirty → process → clean).
- Order and filling: organising, arranging, paint mixing, liquids filling up.
- ASMR sound: tapping, brushes, tearing tape, biting something crunchy.

## Structure
- **8–20 s loops**: the first frame is already mid-action (no intro), one continuous process, and the last frame flows back into the first (see [[loop-endings]]).
- **30–60 s sequences**: restoration goes "dirty → 3–5 steps → reveal", a close-up per step and one big clean shot at the end.
- Finish every action: a cut goes all the way through, a pour fills up; stopping halfway is what bothers viewers most.

## Shots
- Macro close-ups, locked off on a tripod, top-down or level with the surface (see [[insert-and-detail-shots]]).
- Soft, even light with some side light to bring out texture; a clean background.
- Liquids and powders suit slow motion; saturated colour, but not overdone.

## Sound is half of it
- Record close: crisp sound, strictly in sync with the picture (see [[sound-effects]]).
- No music, or very quiet music; no talking, or only whispers.
- Remove hiss and hum; don't cut off the tail of a sound in the edit.

## Common mistakes
- Music covering the sounds.
- A shaky camera, or too many zooms.
- Cutting away before the action finishes.
- Sound out of sync: generated sound effects are often about half a second off.

## In 开拍
- The user's footage: `keep_audio: 1`, no `music` (or very low with no `duck`); start segments just before an action and end them after it completes.
- Loops: choose a last-segment ending and a first-segment opening that look alike, and leave the last segment's `trans` at `"cut"` so the seam disappears when the app replays it.
- Generation: write slow motion into the prompt; don't put `speed: 0.5` on generated clips: they are 24 fps and stutter when slowed. Describe the material, the texture and the sound (see [[sound-in-prompts]]), and spell out in order what happens to the object by the end (see [[motion-description]]).
- One action per clip, 3–5 s; replace clips that come back with `"sound": false`, or add effects to them. For restoration as a before and after, see [[before-after]].
- Check the sync of sounds and effects in the preview before exporting.
