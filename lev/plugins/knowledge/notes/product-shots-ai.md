---
id: product-shots-ai
title: AI 产品镜头
title_en: AI product shots
topic: prompt
tags: [产品, 带货, 参考图]
sources: [motiful/product-shots, LearnPrompt/awesome-seedance, freestylefly/awesome-gpt-image-2, Emily2040/seedance-2.0]
---
产品镜头卖的是实物，最怕模型自己发挥：换了颜色、改了形状、标签变成乱码。原则：**真实的产品图做参考和首帧，模型只负责光、环境和动作。**

## 镜头类型
| 类型 | 写法要点 | 时长 |
|---|---|---|
| 主图 | 产品居中，占画面一半左右，干净背景，一个主光加一条轮廓光 | 3~4 秒 |
| 微距细节 | 点名拍哪个部位：瓶口的磨砂玻璃、面料的织纹、按键的边 | 2~3 秒 |
| 转台 | 固定机位，产品在转台上慢慢转约 90 度；或者产品不动，光在移动 | 4~5 秒 |
| 上手 | 一只手拿起、按下、打开，动作按顺序写 | 3~5 秒 |
| 场景 | 产品占画面三分之一，放在真实的使用环境里 | 4~5 秒 |
| 平铺 | 90 度顶拍，产品和配件整齐摆放 | 3 秒 |
| 前后对比 | 同一机位、同一构图，只改变一处 | 各 2~3 秒 |

## 锁住产品
1. **先有一张对的主图**：用户的产品照片，或者用产品照片做参考生成的主图。确认颜色、形状、细节都对，后面都用它。
2. 之后每个镜头都把它当参考图，并写：「产品的颜色、材质、形状和细节与参考图完全一致，不重新设计。」
3. 把产品拆成部件写一次，说法固定：「哑光黑色圆柱瓶身，银色金属按压泵头，瓶身正面一块白色方形标签。」
4. 视频的首帧用带着产品的图（见 [[starting-frame-first]]）；参考图的分工见 [[reference-images]]。
5. 一组镜头在同一批里生成，风格块逐字相同，免得一张一个样。

## 光和质感
- 光：柔光箱从画左上方打下来，背后一条细的轮廓光，桌面柔和的反光，玻璃上一道高光条（见 [[lighting-basics]]）。
- 材质：磨砂、拉丝金属、半透明、挂着水珠的冰凉表面。产品镜头的高级感来自材质和光，不来自「高级感」三个字。
- 一个镜头一种物理效果：水珠滑落，或粉末扬起，或液体倒入，不同时来。

## 容易坏的地方
- **字和 Logo**：标签上的字会变成乱码。不要给印刷标签拍微距，让标签稍微虚一点或转开；品牌名和卖点在剪辑里加（见 [[no-text-in-generations]]）。
- **手**：写「真实的手，五根手指，自然弯曲」；精细的操作和走动分开拍。
- **形变**：转动、开合时产品容易变形。易变形的产品用固定机位，让光动、产品不动。
- 单个镜头不要短于约 1 秒，太短动作做不完整。

## 收尾镜头
结尾留一个干净的画面：先是产品单独居中，再是人拿着产品看向镜头，周围留出空间，剪辑时放品牌名和价格。

## 常见错误
- 只用文字描述产品，不给参考图：每个镜头一个样子。
- 让模型生成印着口号的包装或海报：一片乱码。
- 光太平、背景太乱，产品不再是主角。

## 在开拍里
- 主图：`ai_image(prompt, aspect_ratio, reference_images: ["media/product.jpg"])`，出 2~3 张挑一张。
- 视频：`ai_videos`，每条 `images: [首帧, 产品主图]`。
- 品牌名、价格、卖点用片段的 `text`，或 Remotion 模板（`key-points`、`product-3d`）加上。完整的广告结构见 [[product-ad]]，开箱测评见 [[unboxing-review]]，细节镜头见 [[insert-and-detail-shots]]，环绕镜头见 [[orbit-shot]]。

<!-- en -->
A product shot sells the real object, and the worst thing a model can do is improvise: a new colour, a changed shape, a label turned to gibberish. The principle: **the real product image is the reference and the starting frame; the model only supplies the light, the setting and the motion.**

## Shot types
| Type | What to write | Length |
|---|---|---|
| Hero | Product centred, about half the frame, clean background, one key light plus a rim | 3–4 s |
| Macro detail | Name the part: the frosted glass at the neck, the weave of the fabric, the edge of a key | 2–3 s |
| Turntable | Locked camera, the product turns about 90° on a turntable; or the product stays and the light moves | 4–5 s |
| In hand | A hand picks it up, presses, opens, written step by step | 3–5 s |
| Lifestyle | Product about a third of the frame, in a real place of use | 4–5 s |
| Flat lay | 90° top-down, product and accessories neatly arranged | 3 s |
| Before/after | Same camera, same framing, one thing changes | 2–3 s each |

## Locking the product
1. **Get one correct hero image first**: the user's photo, or a hero image generated with that photo as reference. Check colour, shape and details, then use it from there on.
2. Use it as a reference for every later shot, with: "the product's colour, material, shape and details match the reference exactly; do not redesign it."
3. Describe the product once, part by part, in fixed words: "matte black cylindrical bottle, silver metal pump head, a white square label on the front."
4. Give the video a starting frame that already contains the product (see [[starting-frame-first]]); for how references divide the work, see [[reference-images]].
5. Generate a set in one batch with the same style block, so the shots don't drift apart.

## Light and material
- Light: a softbox from top left, a thin rim light behind, a soft reflection on the tabletop, a highlight streak on the glass (see [[lighting-basics]]).
- Material: frosted, brushed metal, translucent, cold and beaded with water. A premium look comes from material and light, not from the word "premium".
- One physical effect per shot: water beads running, or powder lifting, or liquid pouring, not all at once.

## What breaks
- **Text and logos**: label text turns to gibberish. Don't take macros of printed labels; keep labels slightly soft or turned away, and add the brand and claims in the edit (see [[no-text-in-generations]]).
- **Hands**: write "realistic hands, five fingers, naturally curved"; shoot fine handling and walking separately.
- **Warping**: products deform while rotating or opening. For fragile shapes, lock the camera and move the light, not the product.
- Don't plan shots much shorter than a second; the action doesn't finish.

## The closing shot
End on a clean frame: first the product alone, centred, then the person holding it and looking into the lens, with space around for the brand name and price added in the edit.

## Common mistakes
- Describing the product in words only, with no reference: a different product in every shot.
- Asking the model for packaging or posters printed with slogans: gibberish.
- Flat light and a busy background, so the product stops being the subject.

## In 开拍
- Hero image: `ai_image(prompt, aspect_ratio, reference_images: ["media/product.jpg"])`; make 2–3 and pick one.
- Clips: `ai_videos`, each with `images: [frame, hero image]`.
- Brand name, price and claims go in as a segment's `text` or a Remotion template (`key-points`, `product-3d`). The full ad structure: [[product-ad]]; unboxings and reviews: [[unboxing-review]]; detail shots: [[insert-and-detail-shots]]; orbits: [[orbit-shot]].
