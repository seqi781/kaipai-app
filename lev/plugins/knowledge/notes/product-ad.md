---
id: product-ad
title: 产品广告与带货
title_en: Product ads
topic: format
tags: [带货, 广告, 产品镜头]
sources: [JuneYaooo/social-account-doctor, wuwangzhang1216/DirectorSKILL, OpenMontageInc/OpenMontage, talsiach/take-one]
---
产品广告只做一件事：让人记住**一个卖点**，并且亲眼看到它是真的。好看的空镜不等于广告，看完说不出卖点，这条就失败了。

## 先选配方
| 配方 | 结构 | 适合 | 时长 |
|---|---|---|---|
| 问题解决 | 痛点 → 产品登场 → 使用 → 效果 → 价格/行动 | 日用、清洁、护肤 | 30~45 秒 |
| 对比实验 | 并排准备 → 同时操作 → 差距特写 → 原理 → 价格锚点 | 家电、3C、功能型 | 40~60 秒 |
| 场景种草 | 氛围 → 产品自然出现 → 使用瞬间 → 情绪 → 轻引导 | 服饰、零食、家居 | 15~25 秒 |
| 开箱试用 | 包装悬念 → 开箱 → 第一印象 → 真实使用 → 推荐给谁 | 新奇产品 | 30~50 秒 |
| 剧情带货 | 冲突 → 产品介入 → 解决 → 自然转化 | 有表演的账号 | 40~90 秒 |

背后的文案结构见 [[problem-agitate-solve]]、[[aida-and-ad-frameworks]]、[[hook-story-offer]]。「种草」和「硬广」是两种口吻，一条片子只选一种，混着用最像广告。

## 15 秒时间表（竖屏）
| 秒 | 内容 |
|---|---|
| 0~1.5 | 钩子：问题或变化本身，产品 1 秒内入画 |
| 1.5~3 | 第一个看得见的变化 |
| 3~7 | 演示：质感特写、使用、结果，每镜 1.2~2 秒 |
| 7~9 | 第二个变化（前后对比，或结果换个景别） |
| 9~12 | 卖点：说一次，同时演一次 |
| 12~14 | 产品定格（包装和 Logo 清楚） |
| 14~15 | 片尾卡：价格/活动/行动号召，末帧呼应开头 |

30 秒按同样的顺序放宽，产品最晚 5~8 秒出现；60 秒最晚 8~15 秒。

## 要哪些镜头
主镜头（产品完整轮廓）、质感特写、使用过程（手）、前后对比（同机位只改一个变量）、产品定格、片尾卡。多数广告用其中四种。证据要「看得见」：差距、结果、数字，靠画面说，不靠嘴说（见 [[show-dont-tell]]）。声音卖质感：咔哒、倒水、撕开包装；配乐是底，Logo 上一记重音。

## 常见错误
- 只有氛围没有卖点；卖点超过一个。
- 产品出场太晚，或者先放 Logo。
- 让模型生成包装上的字、Logo：字会糊、每条都不一样。
- 夸大功效、编数据、假评价（见 [[platform-rules]]）；示意数字要标「示意」。

## 在开拍里
- **产品必须是真的**：用户的产品照片放进 `media/`，生成时放进 `ai_image` 的 `reference_images` 或 `ai_video` 的 `images`（见 [[product-shots-ai]]）。每条生成的镜头先看产品轮廓、颜色、结构有没有变，变了就不能用。
- 适合生成的：环境、背景、光扫过静止产品、质感微距、热气烟雾、没露脸的使用氛围。少生成的：手拿着产品操作、倒液体、开合机构（拆成切点两边的两个状态），包装上的字（转开或者后期叠字）。
- 产品照抠成透明 PNG 后，可以用 Remotion 的 `product-3d` 做底座旋转展示；片尾用 `ending` 模板写价格和行动号召。
- 剪辑单：开头片段 `dur` 1~1.5 秒；卖点用片段 `text` 配 `text_style: "title"`（居中大字；会压住产品时改用叠加层文字，用 `x`/`y` 放进产品上方的留白）；产品声音放 `sounds`。
- 成本：6 个镜头各 4 秒约 ¥1.2，加首帧和重做，按经验一条 15 秒广告约 ¥3（见 [[budget-and-cost]]）。

<!-- en -->
A product ad does one job: make people remember **one claim** and see with their own eyes that it is true. Beautiful shots are not an ad; if the viewer can't repeat the claim afterwards, it failed.

## Pick a recipe first
| Recipe | Structure | Suits | Length |
|---|---|---|---|
| Problem–solution | Pain → product enters → use → result → price/CTA | Household, cleaning, skincare | 30–45 s |
| Side-by-side test | Two set-ups → same action → close-up of the gap → why → price anchor | Appliances, gadgets | 40–60 s |
| Lifestyle | Mood → product appears naturally → moment of use → feeling → soft CTA | Fashion, snacks, home | 15–25 s |
| Unboxing trial | Teased package → opening → first impression → real use → who it's for | Novel products | 30–50 s |
| Skit | Conflict → product steps in → resolved → natural pitch | Accounts that act | 40–90 s |

The copy frameworks behind them: [[problem-agitate-solve]], [[aida-and-ad-frameworks]], [[hook-story-offer]]. A creator's honest recommendation and a brand ad are two voices: pick one per video; switching between them is what makes it feel like an ad.

## A 15-second vertical layout
| Seconds | What |
|---|---|
| 0–1.5 | Hook: the problem or the change itself; the product in frame by 1 s |
| 1.5–3 | The first visible change |
| 3–7 | Demonstration: texture close-up, use, result, 1.2–2 s per shot |
| 7–9 | A second change (before/after, or the result at a new size) |
| 9–12 | The claim, said once and shown once, together |
| 12–14 | Packshot (packaging and logo readable) |
| 14–15 | End card: price, offer, CTA; the last frame answers the first |

At 30 s keep the same order with more room; the product appears by 5–8 s at the latest, by 8–15 s in a 60 s video.

## The shots it needs
Hero (the whole silhouette), texture macro, use (hands), before/after (same camera, one variable changed), packshot, end card; most ads use four of them. Proof must be visible: the gap, the result, the number, shown rather than said (see [[show-dont-tell]]). Sound sells texture: the click, the pour, the tear of packaging; music is a bed with one hit on the logo.

## Common mistakes
- Mood with no claim, or more than one claim.
- The product shows up late, or the logo comes first.
- Asking the model for the label text or logo: it comes out garbled and different in every clip.
- Exaggerated claims, invented data, fake reviews (see [[platform-rules]]); label illustrative figures as examples.

## In 开拍
- **The product must be the real one**: put the user's product photos in `media/` and pass them as `reference_images` to `ai_image` or in `images` to `ai_video` (see [[product-shots-ai]]). Check every generated shot for changed silhouette, colour or parts; a shot with a different product is unusable.
- Good to generate: environments, backdrops, light sweeping across a still product, texture macros, steam and smoke, faceless moments of use. Avoid generating: hands operating the product, pours, hinges and lids (show two states on either side of a cut), packaging text (turn it away or add the text in the cut).
- A product photo cut out as a transparent PNG can stand on Remotion's `product-3d` pedestal; the `ending` template carries price and CTA.
- In the cut: the first segment `dur` 1–1.5 s; the claim as the segment's `text` with `text_style: "title"` (large and centred; if it would cover the product, use a text overlay placed with `x`/`y` in the empty space above it); product sounds in `sounds`.
- Cost: six 4-second shots are about ¥1.2; with starting frames and retakes a 15-second ad comes to about ¥3 as a rule of thumb (see [[budget-and-cost]]).
