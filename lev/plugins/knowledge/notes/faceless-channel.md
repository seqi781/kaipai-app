---
id: faceless-channel
title: 不露脸账号
title_en: Faceless channels
topic: format
tags: [不露脸, 配音, 系列]
sources: [trustfuture/simon-skills, rediumvex/ai-video-generator-claude]
---
不露脸账号没有人出镜，**声音、画风和固定的格式就是它的脸**。它最适合 AI 来做：配音、画面、动效都能生成，同一个格式可以一集一集地复制。难点是不变成千篇一律的「AI 搬运号」。

## 常见形式
| 形式 | 画面 | 适合 |
|---|---|---|
| 配音讲解 | 生成的插画或镜头 + 动效 | 科普、历史、商业（见 [[explainer]]） |
| 故事旁白 | 风格统一的插画、少量动起来的镜头 | 悬疑、民间故事、人物传记 |
| 盘点 | 每条一张图或一段画面 + 编号 | 好物、冷知识（见 [[top-n-countdown]]） |
| 白板/手绘 | 线条图逐步出现 | 方法论、心理学 |
| 数据动效 | 图表、数字、地图 | 财经、排行 |
| 录屏 | 软件界面 | 工具教程 |

## 几条规矩
- **画面不能停**：每 2~4 秒变一次（换图、推拉、动效、字），没有人脸撑场，静止就是划走。
- **第一帧就是封面**：开头画面要能单独当封面用。
- **光和色就是人设**：一套固定的光线和色调，观众刷到就认得出（见 [[style-consistency]]、[[brand-kit]]）。
- **同一个场景不要从同一个角度出现两次**。
- **钩子靠画面**：一个视觉比喻、一个数字揭晓、一段解压循环、一个不可能的场景。
- **固定格式**：每集同样的开头方式、同样的结构、同样的结尾句，见 [[series-planning]]。

## 一集怎么做（例：2 分钟白板讲解）
6~8 个场景，每个 15~20 秒；稿子约 500~600 字，配音语速稍快；交付成片 + 横竖两种封面 + 发布文案（标题写几种不同类型备选）。

## 常见错误
- 用别人的视频、影视片段剪辑配音（搬运和二创的边界见 [[platform-rules]]）。
- 机器味很重的配音、一成不变的语调。
- 通用素材库画面，和说的内容对不上。
- 每集风格不同，没有辨识度。
- 一个场景停十几秒不动。

## 在开拍里
- 配音：`ai_voice`（讲解用 Elias、Neil，故事用 Ryan、Serena，方言账号用 Dylan、Sunny 等；每万字 ¥3），或者免费的本地 `kokoro_speak`。整个账号固定用一个声音。配音后 `transcript_fix(script=稿子)`，字幕和稿子一字不差。
- 画面：`ai_image` 静图加 `move` 做主体（¥0.03 一张），关键画面用 `ai_video`。每个提示词带同一段风格描述。
- 动效：Remotion 模板，整个账号用同一个 `theme`。
- 一集 60 秒的大致花费：12 张图 ¥0.36 + 4 段 5 秒视频 ¥1 + 配音约 ¥0.1，约 ¥1.5（经验值，见 [[budget-and-cost]]）。
- 封面：`works_update` 的 `cover` 指定第几秒做封面；导出后写同名 `.md` 发布文案。
- 格式定下来以后，和用户一起用 `workflow_save` 存成工作流，`workflow_run` 换题材重复跑；需要每天定时发的，用户同意后再用 `workflow_schedule`。

<!-- en -->
A faceless channel has nobody on camera: **its voice, its look and its fixed format are its face**. It suits AI best of all: voice, pictures and motion can all be generated, and one format can be repeated episode after episode. The hard part is not turning into yet another generic content farm.

## Common forms
| Form | Picture | Suits |
|---|---|---|
| Narrated explainer | Generated illustrations or shots + motion graphics | Science, history, business (see [[explainer]]) |
| Narrated story | Illustrations in one style, a few animated shots | Mystery, folklore, biographies |
| Countdown | One picture or clip per item + a number | Products, trivia (see [[top-n-countdown]]) |
| Whiteboard / hand-drawn | Line drawings appearing step by step | Methods, psychology |
| Data motion | Charts, numbers, maps | Finance, rankings |
| Screen recording | Software interfaces | Tool tutorials |

## Rules
- **The picture never rests**: change something every 2–4 s (a new image, a zoom, motion, text). With no face to hold attention, stillness means a swipe.
- **The first frame is the thumbnail**: the opening image should work as a cover on its own.
- **Light and colour are the persona**: one fixed lighting and palette so viewers recognise it in the feed (see [[style-consistency]] and [[brand-kit]]).
- **Never show the same environment from the same angle twice.**
- **Hooks are visual**: a visual metaphor, a number revealed, a satisfying loop, an impossible scene.
- **A fixed format**: the same kind of opening, structure and sign-off every episode; see [[series-planning]].

## Making one episode (example: a 2-minute whiteboard explainer)
Six to eight scenes of 15–20 s each; a script of about 300–400 English words read a little fast; deliver the video + covers in two orientations + the publishing copy (with several kinds of titles to choose from).

## Common mistakes
- Voicing over other people's videos or film clips (for where reposting and remixing cross the line, see [[platform-rules]]).
- A robotic voice and a monotone delivery.
- Generic stock pictures that don't match the words.
- A different style every episode, so nothing is recognisable.
- One scene standing still for ten seconds or more.

## In 开拍
- Voice: `ai_voice` (Elias or Neil for explaining, Ryan or Serena for stories, Jennifer or Aiden for American English; ¥3 per 10,000 characters), or the free local `kokoro_speak`. Use one voice for the whole channel. After voicing, run `transcript_fix(script=<the script>)` so the captions match the script word for word.
- Pictures: `ai_image` stills with a `move` carry most of it (¥0.03 each), `ai_video` for the key moments. Every prompt carries the same style paragraph.
- Motion: Remotion templates, one `theme` for the whole channel.
- Rough cost of a 60-second episode: 12 images ¥0.36 + four 5-second clips ¥1 + voice about ¥0.1, about ¥1.5 in all (a rule of thumb; see [[budget-and-cost]]).
- Cover: `works_update`'s `cover` picks the second used as the cover; after exporting, write the publishing copy as a `.md` with the same name.
- Once the format is settled, save it with the user as a workflow with `workflow_save` and repeat it on new topics with `workflow_run`; daily scheduled posting with `workflow_schedule` only when the user asks for it.
