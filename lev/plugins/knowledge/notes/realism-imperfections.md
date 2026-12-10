---
id: realism-imperfections
title: 真实感瑕疵
title_en: Realism through imperfection
topic: prompt
tags: [真实感, 质感, 手机感]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, LearnPrompt/awesome-seedance, freestylefly/awesome-gpt-image-2, wuwangzhang1216/DirectorSKILL]
---
「AI 感」来自平均：皮肤太光、光太匀、东西太新、镜头太稳。真实的画面总有瑕疵，而且瑕疵是**具体的、有原因的**。写一个拍摄设备，再写几处具体的不完美，画面就从「生成的」变成「拍的」。

## 什么时候用
- 用：UGC 种草、vlog、街拍、纪录片感、回忆和老录像、需要观众相信「这是真的」的镜头。
- 不用：广告大片、产品主图、风格化动画。这些要的是干净，只保留真实的材质细节（见 [[product-shots-ai]]）。

## 怎么写
1. **先定介质**，只选一种：iPhone 前置摄像头、2000 年代的 DV、16mm 胶片、VHS、监控画面、行车记录仪。介质一定，整套瑕疵就有了方向。
2. **列 5~8 个具体瑕疵，最好写在什么时刻出现**：暗部颗粒、色噪、快速移动时的拖影、对焦来回找、曝光忽明忽暗、白平衡漂移、镜头上的水渍、逆光时的一片眩光。例：「第 3 秒她抬手时画面短暂失焦，然后找回。」
3. **光不均匀**：一个真实的光源，照到哪、哪里暗下去。「窗户在画左，画面右半边暗下去」比「柔和的光线」真实得多（见 [[light-and-mood]]）。
4. **生活痕迹**：2~3 个具体的、旧的、乱的物件：桌上半杯没喝完的水、充电线绕在椅背上、冰箱门上的外卖单。不写品牌和地标。
5. **皮肤和人**：保留毛孔、细纹、一点油光；头发有几缕乱的。成年人写清年龄。
6. **允许一点笨拙**：构图偏一点、主体被前景挡住一角、一个小意外（东西差点掉了）。
7. **关掉修饰**：不要稳定器的顺滑、不要美颜磨皮、不要 HDR、不要影棚灯。

## 互相打架的词
- 手机感、手持，加上「4K 电影级打光」：画面会变得像塑料。
- DV 质感加「浅景深大光圈」：老 DV 拍不出那种虚化。
- 夜景会被「美化」：模型喜欢把夜晚打亮、加漂亮的霓虹。写清每个光源的颜色和方向，加「阴影是深黑，带明显颗粒」「地面是干的」。

## 例子
- 弱：「真实的、生活化的、自然的画面。」
- 强：「iPhone 前置摄像头竖拍，画面有轻微的手持晃动。出租屋的厨房，只有吸顶灯，偏黄，水槽那边暗下去。台面上一袋拆开的面包、一个没洗的碗。她素颜，额头有点油光，几缕碎发。第 2 秒她拿起锅，画面短暂对焦失败又找回；暗部有颗粒和色噪。不要美颜，不要稳定器的顺滑感。」

## 常见错误
- 写「真实感」「高度写实」：这两个词本身没有像素信息。
- 瑕疵一次写十几种，或者几种介质混着写（胶片颗粒加 VHS 扫描线加手机降噪）：只选一类。
- 大特写里的皮肤：越近越容易露出「假」，真实感镜头多用中景和近景。

## 在开拍里
- 介质和瑕疵写进风格块，所有镜头共用（见 [[style-consistency]]）；写在 `ai_image` 和 `ai_video` 的 `prompt` 里。
- 剪辑单里的 `look`（如 `"vintage"`、`"film"`）可以再统一一层颗粒和色调；但真实感主要靠生成时的内容，不靠后期滤镜。
- 手机自拍类见 [[ugc-style-ai]]，手持运镜见 [[handheld]]，胶片质感见 [[film-looks]]，生活记录类见 [[vlog-day-in-life]]；禁止项写法见 [[constraints-and-negatives]]。

<!-- en -->
The "AI look" comes from averages: skin too smooth, light too even, objects too new, camera too steady. Real footage always has flaws, and the flaws are **specific and caused by something**. Name a capture device and a handful of concrete imperfections, and the picture moves from "generated" to "filmed".

## When to use it
- Yes: UGC reviews, vlogs, street footage, documentary feel, memories and old tapes, any shot the viewer must believe is real.
- No: polished commercials, product hero shots, stylized animation. Those want clean (see [[product-shots-ai]]: there, keep only true material detail).

## How
1. **Pick the medium first**, just one: an iPhone front camera, a 2000s DV camcorder, 16mm film, VHS, CCTV, a dashcam. The medium gives the flaws a direction.
2. **List 5–8 specific flaws, ideally with when they happen**: grain in the shadows, colour noise, smear in fast motion, focus hunting, exposure pumping, white balance drifting, water spots on the lens, a veil of flare against the light. Example: "at 3 s, as she raises her hand, focus slips briefly and comes back."
3. **Uneven light**: one real source, what it hits and where it falls off. "Window on frame left, the right half of the frame falls into shadow" is far more real than "soft lighting" (see [[light-and-mood]]).
4. **Signs of life**: 2–3 specific, used, slightly messy objects: half a glass of water left on the table, a charging cable looped over a chair, a takeaway menu on the fridge. No brands, no landmarks.
5. **Skin and people**: keep pores, fine lines, a little shine; a few stray hairs. State an adult age.
6. **Allow a little awkwardness**: framing slightly off, a foreground object covering a corner of the subject, one small incident (something almost dropped).
7. **Switch off polish**: no stabiliser glide, no beauty filter or skin smoothing, no HDR, no studio lights.

## Words that fight each other
- Phone footage or handheld plus "4K cinematic lighting": the result looks plastic.
- DV texture plus "shallow depth of field, wide aperture": an old camcorder can't blur like that.
- Night scenes get prettified: models brighten nights and add pretty neon. Name each light source with its colour and side, and add "deep black shadows with visible grain", "dry pavement".

## Example
- Weak: "realistic, natural, true-to-life footage."
- Strong: "Vertical iPhone front-camera footage with slight handheld sway. A rented flat's kitchen lit only by a yellowish ceiling light, falling off into shadow by the sink. On the counter, an opened bag of bread and an unwashed bowl. She wears no make-up, a little shine on her forehead, a few loose strands of hair. At 2 s she picks up the pan and the focus briefly misses, then catches; grain and colour noise in the shadows. No beauty filter, no stabiliser glide."

## Common mistakes
- Writing "realistic" or "photorealistic": the words carry no pixels.
- A dozen flaws at once, or mixed media (film grain plus VHS lines plus phone noise reduction): pick one family.
- Extreme close-ups of skin: the closer you go, the sooner it looks fake. Realistic shots mostly live at medium and medium close-up.

## In 开拍
- Put the medium and the flaws in the style block shared by every shot (see [[style-consistency]]), inside the `prompt` of `ai_image` and `ai_video`.
- The cut's `look` (e.g. `"vintage"`, `"film"`) can add one more even layer of grain and colour, but realism comes mostly from what you generate, not from a filter.
- Phone selfie styles: [[ugc-style-ai]]; handheld camera: [[handheld]]; film texture: [[film-looks]]; everyday vlogs: [[vlog-day-in-life]]; writing exclusions: [[constraints-and-negatives]].
