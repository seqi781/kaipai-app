---
id: prompt-overview
title: AI 生成总览
title_en: "AI prompting: overview"
topic: prompt
tags: [AI生成, 提示词, 总览]
sources: [masonmosen/muse-video-prompt-skill, wuwangzhang1216/DirectorSKILL, Emily2040/seedance-2.0, LearnPrompt/awesome-seedance]
---
开拍里的 AI 画面来自 usehooo 插件的两个模型：muse-image 出图（首帧、分镜图、封面、背景），muse-video 出 2~10 秒的视频片段。好镜头不是靠一句提示词抽卡抽出来的，而是一条流水线：先定风格和人物，再出首帧、检查，然后成批生成片段，挑选、返修，最后在剪辑单里剪成片（见 [[ai-generation-pipeline]]）。

## 五条总规则
1. 模型只知道提示词里写了什么：谁、在哪、什么年代、做什么、镜头怎么动、听到什么，都要写出来。
2. 写摄影机拍得到的东西：动作、光从哪来、东西停在哪。不写「唯美、电影感、震撼」。
3. 一条片段只拍一个镜头，切镜交给剪辑单。
4. 有人物、产品、特定场景的镜头，先出首帧、看过再生成视频。
5. 画面里不让模型写字，所有文字在剪辑里加。

## 按顺序读
**基础**
- [[video-prompt-anatomy]]：视频提示词由哪几块组成，模板和强弱对比。
- [[image-prompt-anatomy]]：首帧、分镜图怎么写。
- [[starting-frame-first]]：先出首帧、检查、再让它动起来。
- [[reference-images]]：参考图的分工、数量和顺序。
- [[aspect-ratio-in-prompts]]：画幅参数和画内构图要一致。

**一致性**
- [[character-consistency]]：人物描述串、三视图，跨镜头不变脸。
- [[style-consistency]]：每条提示词复用同一段风格块。

**动作、镜头、时间**
- [[motion-description]]：把情绪和事件写成动作链。
- [[camera-terms-in-prompts]]：模型听得懂的运镜词，一条只用一种。
- [[timeline-prompting]]：按秒写节拍，什么时候需要。
- [[one-shot-per-clip]]：为什么一条片段只拍一个镜头。

**声音**
- [[sound-in-prompts]]：环境声、音效、音乐，哪些写进提示词、哪些留给剪辑。
- [[dialogue-and-lipsync]]：台词、口型，以及用配音替代。

**质感与控制**
- [[realism-imperfections]]：用具体的瑕疵换真实感。
- [[performance-prompts]]：表演级提示词：眼神、呼吸、停顿。
- [[constraints-and-negatives]]：禁止项怎么写才管用。
- [[no-text-in-generations]]：生成画面别带字。

**按题材**
- [[product-shots-ai]]：产品主图、微距、上手镜头。
- [[ugc-style-ai]]：手机自拍感和种草口吻。
- [[stylized-and-anime]]：动漫、3D、纸艺等风格化画面。

**模型与返修**
- [[model-notes-muse]]：开拍用的 Muse 模型的脾气（写提示词前先读）。
- [[model-notes-seedance]]：Seedance 提示词库教了什么、哪些能搬过来。
- [[model-notes-others]]：可灵、Veo、Sora、海螺、万相、Runway 的要点。
- [[prompt-iteration]]：片子不对时怎么诊断、改哪一处、什么时候停手。

动手前的规划见 [[storyboard]] 和 [[visual-style-bible]]，花钱之前看 [[budget-and-cost]]。

<!-- en -->
开拍's generated pictures come from two models in the usehooo plugin: muse-image for stills (starting frames, storyboard frames, covers, backgrounds) and muse-video for clips of 2–10 seconds. Good shots don't come from re-rolling one prompt until something lands. They come from a pipeline: fix the style and the characters, make the starting frames and check them, generate the clips in batches, pick, repair, then cut them together in the cut (see [[ai-generation-pipeline]]).

## Five rules that apply everywhere
1. The model knows only what the prompt says: who, where, which era, what happens, how the camera moves, what we hear. Write it all.
2. Write what a camera could record: actions, where the light comes from, where things end up. Not "stunning, cinematic, epic".
3. One clip, one shot. Cutting is the edit's job.
4. For any shot with a person, a product or a specific place, make a starting frame and check it before paying for video.
5. Don't let the model write text in the picture. Every word goes in during the edit.

## Reading order
**Foundations**
- [[video-prompt-anatomy]]: the parts of a video prompt, a template, weak vs strong.
- [[image-prompt-anatomy]]: writing starting frames and storyboard frames.
- [[starting-frame-first]]: frame first, check it, then animate it.
- [[reference-images]]: what each reference image is for, how many, in what order.
- [[aspect-ratio-in-prompts]]: the ratio parameter and the composition must agree.

**Consistency**
- [[character-consistency]]: identity strings, character sheets, the same face across shots.
- [[style-consistency]]: one style block reused in every prompt.

**Motion, camera, time**
- [[motion-description]]: turning feelings and events into action chains.
- [[camera-terms-in-prompts]]: camera words models follow; one move per clip.
- [[timeline-prompting]]: second-by-second beats and when they help.
- [[one-shot-per-clip]]: why each clip should hold a single shot.

**Sound**
- [[sound-in-prompts]]: ambience, effects, music; what to prompt and what to leave to the edit.
- [[dialogue-and-lipsync]]: spoken lines, lip sync, and voice-over instead.

**Texture and control**
- [[realism-imperfections]]: buying realism with specific flaws.
- [[performance-prompts]]: acting direction: eyes, breath, pauses.
- [[constraints-and-negatives]]: exclusions that actually work.
- [[no-text-in-generations]]: keep text out of generated frames.

**By genre**
- [[product-shots-ai]]: hero frames, macro, hands-on shots.
- [[ugc-style-ai]]: phone selfie look and creator voice.
- [[stylized-and-anime]]: anime, 3D toon, papercraft and other stylized looks.

**Models and repair**
- [[model-notes-muse]]: how the Muse model in 开拍 behaves (read before prompting).
- [[model-notes-seedance]]: what the Seedance libraries teach and what carries over.
- [[model-notes-others]]: Kling, Veo, Sora, Hailuo, Wan, Runway.
- [[prompt-iteration]]: diagnosing a bad clip, changing one thing, knowing when to stop.

For planning before you generate, see [[storyboard]] and [[visual-style-bible]]; before you spend, see [[budget-and-cost]].
