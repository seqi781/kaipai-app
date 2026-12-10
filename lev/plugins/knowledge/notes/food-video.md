---
id: food-video
title: 美食视频
title_en: Food videos
topic: format
tags: [美食, 微距, 探店]
sources: [wuwangzhang1216/DirectorSKILL, rediumvex/ai-video-generator-claude]
---
美食视频的任务是**让人饿**。靠的是质感（油光、酥脆、拉丝）、热气、声音和一个高光镜头。看起来凉的、灰的食物，再好吃也没人停下来。

## 三种常见做法
| 类型 | 结构 | 时长 |
|---|---|---|
| 菜谱 | 成品 → 食材一览 → 按顺序的步骤 → 装盘 → 切开或咬一口 → 收藏引导 | 30~60 秒 |
| 探店 | 门头和价格钩子（「人均 50」）→ 招牌菜高光 → 2~3 道菜各带试吃反应 → 环境 → 结论（值不值、适合谁、地址） | 30~60 秒 |
| 氛围或广告 | 高光镜头 → 质感特写 → 一个动作（倒、切、撒）→ 定格 | 10~20 秒 |

## 菜谱 30 秒怎么排
| 秒 | 内容 |
|---|---|
| 0~2 | 高光：拉丝、切开、流心、浇汁 |
| 2~5 | 食材俯拍一张，标出用量 |
| 5~24 | 4~6 步，每步 2~4 秒，关键量和火候上屏 |
| 24~28 | 装盘、最后一勺酱 |
| 28~30 | 咬一口或筷子夹起，回到开头的高光 |

## 镜头
- **俯拍**看过程，**45 度**看装盘，**侧面平视**看浇汁和堆叠的高度。
- **微距**拍质感：气泡、油光、酥皮的裂纹（见 [[insert-and-detail-shots]]）。
- **热气要逆光**：光从后面打，蒸汽才看得见（见 [[lighting-basics]]）。
- **高光镜头**：拉丝、切面、蛋黄流出、浇淋、滋滋冒油，剪在动作的一瞬间（见 [[cut-on-action]]）。
- 手入镜：有人在做，比空盘子更有食欲。

## 声音
切菜、下锅的滋啦、咬下去的脆响、倒液体，比音乐更能让人饿；收干净的现场声，配乐只做底（见 [[sound-effects]]）。探店的旁白要说具体的味道和口感，不要只说「好吃」（见 [[specificity]]）。

## 常见错误
- 偏蓝偏绿的灯光让食物发灰；没有热气、没有油光，看起来是凉的。
- 搅拌、等待这些无聊步骤实时播。
- 没有咬一口或切开的结尾，缺最后的满足。
- 用量、火候不写，观众做不出来。
- 探店不说价格和地址。

## 在开拍里
- 用户拍的素材：搅拌、炖煮这类等待 `speed` 2~4，高光镜头保持原速，下锅、咬下去的声音 `keep_audio` 保持 0.8 以上。
- 调色用 `look: "warm"` 或 `"vivid"`；静态成品照片给慢慢的 `move: "in"`。
- 用量和步骤用片段 `text` 配 `text_style: "label"`；探店的价格、地址同样用小标签。
- 生成镜头：质感微距加侧光是最容易成功的；切面、蒸汽最容易坏，所以让食物保持完整，动的部分交给蒸汽，并写清蒸汽从哪冒出、往哪飘。浇淋也容易坏：拍「正在倾斜」和「已经倒好」两个镜头，切在倒的那一下；非要出现就控制在 1 秒内。一条只拍一个动作（见 [[one-shot-per-clip]]），不要让一条片段做完整道菜。食物本身就是卖点时，实拍食物，只生成背后的环境。
- 给真实餐厅或产品做广告时，用真实菜品照片当 `ai_video` 的首帧（`images`），别让模型发明一盘不存在的菜。

<!-- en -->
A food video has one job: **make people hungry**. It works through texture (gloss, crunch, the cheese pull), steam, sound and one money shot. Food that looks cold or grey stops nobody, however good it tastes.

## Three common kinds
| Kind | Structure | Length |
|---|---|---|
| Recipe | Finished dish → ingredients at a glance → steps in order → plating → the cut or the bite → "save this" | 30–60 s |
| Restaurant visit | Storefront and price hook ("$12 a head") → the signature dish's money shot → 2–3 dishes with a tasting reaction each → the room → verdict (worth it, who it's for, address) | 30–60 s |
| Mood or ad | Money shot → texture close-ups → one action (pour, slice, sprinkle) → hold | 10–20 s |

## A 30-second recipe
| Seconds | What |
|---|---|
| 0–2 | The money shot: cheese pull, slice, runny yolk, pour |
| 2–5 | One overhead shot of the ingredients with amounts labelled |
| 5–24 | 4–6 steps of 2–4 s each, key amounts and heat on screen |
| 24–28 | Plating, the last spoon of sauce |
| 28–30 | The bite or a forkful lifted, echoing the opening |

## Shots
- **Overhead** for the process, **45 degrees** for plating, **side-on at eye level** for pours and the height of a stack.
- **Macro** for texture: bubbles, gloss, cracks in a crust (see [[insert-and-detail-shots]]).
- **Backlight the steam**: light from behind is what makes it visible (see [[lighting-basics]]).
- **The money shot**: the pull, the cut face, the yolk, the pour, the sizzle, cut right on the action (see [[cut-on-action]]).
- Hands in frame: someone cooking is more appetising than an empty plate.

## Sound
The knife, the sizzle in the pan, the crunch of a bite, a pour: these make people hungrier than music. Record clean natural sound and keep music as a bed (see [[sound-effects]]). Restaurant commentary should describe the actual taste and texture, not just "so good" (see [[specificity]]).

## Common mistakes
- Bluish or greenish light making food grey; no steam, no gloss, so it looks cold.
- Stirring and waiting shown in real time.
- No bite or cut at the end, so the satisfaction is missing.
- Amounts and heat left out, so viewers can't cook it.
- A restaurant visit without price or address.

## In 开拍
- The user's footage: stirring and simmering at `speed` 2–4, the money shot at normal speed, and the sizzle and crunch kept with `keep_audio` 0.8 or more.
- Grade with `look: "warm"` or `"vivid"`; still photos of the finished dish get a slow `move: "in"`.
- Amounts and steps as segment `text` with `text_style: "label"`; prices and addresses the same way.
- Generated shots: a texture macro under raking light succeeds most often; cut surfaces and steam break most often, so keep the food whole, put the motion in the steam, and say where it rises from and which way it drifts. Pours break too: show the bottle tilting and then the full glass, cutting on the pour, and if the stream must appear keep it under a second. One action per clip (see [[one-shot-per-clip]]), never a whole recipe in one clip. When the food itself is the claim, film the real food and generate only the setting behind it.
- For a real restaurant or product, use a photo of the real dish as the `ai_video` starting frame (`images`) rather than letting the model invent a dish that doesn't exist.
