---
id: model-notes-others
title: 其他模型要点
title_en: Notes on other video models
topic: prompt
tags: [模型, 可灵, Veo]
sources: [wuwangzhang1216/DirectorSKILL, ai-boost/awesome-image-video-prompts, raojiacui/prompt-lens]
---
开拍默认用 Muse 生成，但用户可能带着别的模型的片段、账号或提示词来，网上的教程也各说各的模型。每个模型的控制方式不一样，同一条提示词换个模型，效果可能差很多。下面是常见视频模型的写法要点（2026 年的情况，版本更新很快，以官方说明为准）。

## 先看模型给了哪些控制
- 有运镜滑块、运动强度、运镜预设的，就在那里设，提示词里删掉运镜的词；两边都写，会叠出两个运动。
- 有单独的负面提示词栏的，禁止项都放进去，正文里不写「不要」；没有的，把禁止项改写成正面的事实（见 [[constraints-and-negatives]]）。
- 有首帧、首尾帧槽位的，画面交给图片，提示词只写变化。

## 各家要点
| 模型 | 擅长 | 写法要点 |
|---|---|---|
| 可灵 Kling | 有重量感的身体动作，分阶段的动作，首尾帧变形 | 整条用中文写，术语也用中文；有负面提示词栏；对口型作为第二步单独做；动作分三段写，并写清最后的姿势，不然一秒做完就开始发呆 |
| Veo（Google） | 画面和声音一次生成，带台词的镜头 | 英文；声音单独写一句，写声源；要后期配乐就写「no music」；一条一个人说话；要固定镜头就写「镜头锁定不动」 |
| Sora 类 | 原生声音，环境细节丰富 | 英文；容易自己切换机位，要一个镜头就在第一句写「一个连续镜头，不切换、不换角度」；把声音写清楚，不然会自己加对白和音乐 |
| 海螺 MiniMax | 单张正脸照就能保持人物，一拍就完成的动作 | 方括号运镜指令（如 [Push in]、[Static shot]，按该平台文档的写法），一条最多两个；参考图用正面、光线均匀、无遮挡的人像；写表情的终点（「最后停在一个浅浅的笑」），不写「她很开心」 |
| 万相 / Wan | 中文题材，开源可控 | 一段整体描述（人物、风格、禁止项）加编号的镜头，人物和禁止项只写在整体描述里；开源版靠固定种子和姿态、深度控制 |
| Runway | 用一张满意的图做单镜头 | 英文；只写会动的东西，一句话一个运动元素；用了运镜滑块就删掉运镜的词；人物转身最容易糊 |
| 即梦 Seedance | 中文、竖屏、多镜头、参考素材 | 见 [[model-notes-seedance]] |

## 跨模型的规则
- **语言跟着模型走**：中文界面的模型写中文，英文模型写英文；一条提示词里不要中英各写一遍；重试时不要换语言，不然没法比较。
- **运动预算**：人物、镜头、环境三样的运动加在一起有上限。有脸的近景能承受的最少，没有人脸的空镜最多；片子越长、人越多、手上的细活越多，越容易超。超了就拆成两条（见 [[camera-terms-in-prompts]]）。
- **夜景会被美化**：多数模型会把夜晚打亮。写清每个光源的颜色和方向，加「阴影深黑，有颗粒」。
- **有脸的镜头别太长**：3~5 秒最稳，长了脸会慢慢变；没有人脸的镜头可以到 8~12 秒（经验值）。
- 对白和口型在所有模型上都脆弱（见 [[dialogue-and-lipsync]]）。

## 在开拍里
- 开拍里用的是 Muse，别的模型的专用语法（方括号运镜、@ 素材、模式标签）不要写进 `ai_video` 的提示词。
- 用户发来别的模型的提示词时，按 [[model-notes-muse]] 改写：拆成一条一个镜头，时长压到 10 秒以内，素材改成 `images`。
- 用户自己在别的模型上生成的片段，放进 `media/` 就能和 Muse 的片段一起剪；返修的思路见 [[prompt-iteration]]。

<!-- en -->
开拍 generates with Muse by default, but users arrive with clips, accounts and prompts from other models, and online tutorials each assume their own. Every model is controlled differently, and the same prompt can behave very differently on another one. Below are the main video models and how to write for them (as of 2026; versions move fast, so the official docs win).

## First, see which controls the model gives you
- If there is a camera slider, a motion-strength setting or camera presets, set the move there and delete the camera words from the prompt; both together stack into two moves.
- If there is a separate negative-prompt field, put every exclusion in it and keep "no" out of the main prompt; if there isn't, rewrite exclusions as positive facts (see [[constraints-and-negatives]]).
- If there are first-frame or first/last-frame slots, let the images carry the picture and write only the change.

## Model by model
| Model | Good at | How to write |
|---|---|---|
| Kling | Physical action with weight, staged actions, first/last-frame transformations | The whole prompt in Chinese, craft terms included; a real negative field; lip sync as a separate second pass; write the action in three stages with a named end pose, or it finishes in a second and idles |
| Veo (Google) | Picture and sound in one pass, shots with dialogue | English; sound in its own sentence naming the sources; "no music" when scoring later; one speaker per clip; for a static shot write "the camera is locked and does not move" |
| Sora-class | Native sound, dense environmental detail | English; tends to cut to new angles on its own, so open with "One continuous shot. No cuts, no angle changes"; write the soundscape, or it invents dialogue and music |
| Hailuo / MiniMax | Holding a person from one frontal portrait, actions that resolve in one beat | Bracketed camera commands ("[Push in]", "[Static shot]"), at most two per clip; a frontal, evenly lit, unobstructed portrait as reference; name an expression end point ("ends on a small held half-smile"), not "she looks happy" |
| Wan / Wanxiang | Chinese subject matter, open-source control | An overall description block (people, style, exclusions) plus numbered shots, with identity and exclusions only in the overall block; the open-source versions rely on fixed seeds and pose or depth conditioning |
| Runway | Single shots from a still you like | English; write only what moves, one sentence per moving element; if the camera slider is set, delete camera words; a subject turning round is the quickest way to mush |
| Jimeng Seedance | Chinese, vertical, multi-shot, reference assets | See [[model-notes-seedance]] |

## Rules across models
- **Language follows the model**: Chinese for Chinese-UI models, English for English ones; never write the prompt twice in both languages; don't switch languages between retries, or you can't compare results.
- **Motion budget**: the motion of person, camera and environment together has a ceiling. Close shots with faces tolerate the least, faceless shots the most; longer clips, more people and fine hand work push you over sooner. Over budget, split into two clips (see [[camera-terms-in-prompts]]).
- **Night gets prettified**: most models brighten night scenes. Name each light's colour and side and add "deep black shadows with grain".
- **Keep face shots short**: 3–5 s holds best; faces drift over longer clips. Shots with no face can run 8–12 s (rules of thumb).
- Dialogue and lip sync are fragile on every model (see [[dialogue-and-lipsync]]).

## In 开拍
- 开拍 uses Muse, so other models' special syntax (bracketed camera commands, @ assets, mode labels) doesn't belong in `ai_video` prompts.
- When a user brings a prompt written for another model, rewrite it for Muse with [[model-notes-muse]]: one shot per clip, 10 s or less, assets moved into `images`.
- Clips the user made on other models can go into `media/` and be cut together with Muse clips; for repair strategy see [[prompt-iteration]].
