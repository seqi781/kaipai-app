---
id: unboxing-review
title: 开箱测评
title_en: Unboxing and reviews
topic: format
tags: [开箱, 测评, 真实感]
sources: [JuneYaooo/social-account-doctor, vyralcontent/content-skills]
---
开箱卖的是**期待感**，测评卖的是**可信的结论**。观众想知道两件事：这东西到底什么样，值不值得买。一条好的开箱测评先吊胃口，再老实回答。

## 什么时候用
- 新品、盲盒、数码、新奇小家电、美妆新品；用户想要「真实感」而不是精致广告时。
- 要是已经知道卖点、只想转化，做成 [[product-ad]] 更直接。

## 短视频结构（30~45 秒）
| 秒 | 节拍 | 画面 |
|---|---|---|
| 0~3 | 悬念 | 包装特写，一句「据说它能……」或者直接问「值不值 ¥299？」 |
| 3~12 | 开箱 | 撕封条、开盒，加速但保留声音 |
| 12~22 | 第一印象 | 外观、手感、和手或常见物件比大小 |
| 22~35 | 真实使用 | 第一次用的真实反应，关键结果给特写 |
| 35~45 | 结论 | 优点、缺点、适合谁、不适合谁、价格 |

长测评（3~8 分钟，B 站、YouTube）在这个骨架上加章节：外观 → 做工 → 核心功能实测 → 和竞品对比 → 缺点 → 结论，每章一个小标题。

## 让人信的做法
- **先说标准再测**：「我主要看三点：续航、噪音、清洗难不难」，然后逐条给结果。
- **测试要看得见**：同条件对比、计时、计数，结果给特写，数字是真测出来的。
- **缺点要讲**：没有缺点的测评没人信。合作推广要标注（见 [[platform-rules]]）。
- **结论要具体**：「适合租房的一人户，不适合要做大餐的」比「还不错」有用得多（见 [[specificity]]）。

## 镜头和声音
- 俯拍桌面开箱，干净的背景，手在画面里；细节用特写（接口、缝线、材质，见 [[insert-and-detail-shots]]）。
- 有比例参照：手、硬币、手机。
- 开箱的声音是看点：胶带、塑封、盒盖的「啵」，保留原声，配乐压低。
- 结论用对比卡或要点卡收住，价格用小标签。

## 常见错误
- 第一秒就把东西全亮出来，没有悬念。
- 实时播完整个拆包装过程。
- 只念参数表，不演示。
- 只夸不说缺点；结论含糊。
- 屋里回声大、背景乱。

## 在开拍里
- 素材通常是用户自己拍的：先看 `.lev/media.md` 找开箱、使用、表情这几段，再 `transcribe` 解说。
- 说话的部分用 `talk_cut` 去停顿；拆包装的片段 `speed` 设 1.5~2，`keep_audio` 保持 0.8 以上，让声音留着。
- 结论用 Remotion 的 `compare-card`（左边缺点、右边优点，或和竞品对比）或 `key-points`；价格用片段 `text` 配 `text_style: "label"`。
- 开头可以单独剪一个 1~2 秒的悬念镜头放最前（见 [[hook-first-3-seconds]]）；结尾问一句「你会买吗」引评论（见 [[call-to-action]]）。
- 不要生成「测试结果」镜头：那是假证据。生成只用于片头氛围或示意，并说明是示意。

<!-- en -->
An unboxing sells **anticipation**; a review sells **a verdict people can trust**. Viewers want to know two things: what is this really like, and is it worth buying. A good unboxing review teases first, then answers honestly.

## When to use it
- New products, blind boxes, gadgets, novel appliances, new beauty products; whenever the user wants it to feel real rather than polished.
- If the selling point is already known and the goal is conversion, a [[product-ad]] is more direct.

## Short structure (30–45 s)
| Seconds | Beat | Picture |
|---|---|---|
| 0–3 | Tease | Packaging close-up, a line like "They say this can…" or "Is it worth $40?" |
| 3–12 | Opening | Tearing the seal, lifting the lid, sped up with the sound kept |
| 12–22 | First impression | Looks, feel, size next to a hand or a familiar object |
| 22–35 | Real use | The honest first reaction, the key result in close-up |
| 35–45 | Verdict | Pros, cons, who it's for, who it isn't for, the price |

A long review (3–8 min on YouTube or Bilibili) builds chapters on this skeleton: design → build quality → core features tested → compared with a rival → downsides → verdict, each with a short title card.

## What makes it believable
- **State the criteria, then test**: "I'm judging three things: battery, noise, how easy it is to clean", then give each result.
- **Make the tests visible**: same conditions side by side, a timer, a count; results in close-up; numbers actually measured.
- **Say the downsides**: a review with no cons convinces nobody. Disclose sponsorships (see [[platform-rules]]).
- **Be specific in the verdict**: "great for one person in a rented flat, not for cooking big meals" beats "pretty good" (see [[specificity]]).

## Shots and sound
- Top-down unboxing on a clean table with hands in frame; details in close-up (ports, stitching, materials; see [[insert-and-detail-shots]]).
- Give a scale reference: a hand, a coin, a phone.
- The sounds are part of the show: tape, plastic wrap, the pop of a lid. Keep the natural sound and keep music low.
- Close on a comparison card or key-points card; the price as a small label.

## Common mistakes
- Revealing everything in the first second, so there is no tension.
- Playing the whole unwrapping in real time.
- Reading the spec sheet instead of demonstrating.
- Only praise, no downsides; a vague verdict.
- An echoing room and a messy background.

## In 开拍
- The footage is usually the user's: read `.lev/media.md` to find the opening, use and reaction moments, then `transcribe` the commentary.
- Tighten the talking parts with `talk_cut`; set the unwrapping segments to `speed` 1.5–2 and keep `keep_audio` at 0.8 or more so the sounds stay.
- Close with Remotion's `compare-card` (cons left, pros right, or against a rival) or `key-points`; the price as segment `text` with `text_style: "label"`.
- Cut a 1–2 second teaser of the best moment to open with (see [[hook-first-3-seconds]]); end with a question such as "Would you buy it?" to invite comments (see [[call-to-action]]).
- Never generate a "test result" shot: that is fake evidence. Use generation only for an atmospheric intro or an illustration, and say it is one.
