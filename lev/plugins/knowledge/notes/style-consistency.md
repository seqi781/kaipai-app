---
id: style-consistency
title: 风格统一
title_en: Keeping one style
topic: prompt
tags: [风格, 一致性, 色彩]
sources: [dacnay816y62-hub/cinema-dna-21x9x3, motiful/product-shots, masonmosen/muse-video-prompt-skill, Emily2040/seedance-2.0, freestylefly/awesome-gpt-image-2]
---
一条片子里所有生成的镜头，要像同一台机器、同一个摄影师拍的。模型每次都按提示词重新理解「风格」，写法一变，色调、颗粒和镜头感就跟着变，剪在一起像拼盘。办法是写一段**风格块**，冻结后每条提示词都原样粘贴。

## 风格块写什么
英文 20~40 个词，中文 30~60 个字，每条提示词一字不差。实拍风格放在靠后的位置（人物和动作之后，限制之前）；动漫、3D 这类媒介本身不同的，媒介那一句放在最前面（见 [[stylized-and-anime]]）。内容：
1. **介质**：只选一种：35mm 胶片、16mm、手机拍摄、DV、监控画面、水彩插画、3D 卡通……
2. **色彩**：3~4 个颜色，说法要绝对：「深灰，不偏蓝」，不写「冷色调」。测试里写得含糊的颜色会漂，Muse 把一块灰地板生成成了蓝紫色。
3. **镜头感**：焦段和景深，如「35mm 焦段，中等景深」。
4. **光的逻辑**：主光是什么、从哪来，如「白天只有窗户的自然光，夜里只有台灯和屏幕的光」。
5. **一类瑕疵**：胶片颗粒、高光轻微泛光，选一类（见 [[realism-imperfections]]）。

例：「35mm 胶片质感，细颗粒。色彩：米白、旧木棕、墨绿，阴影是暖黑，不发蓝。中等景深。只用窗户自然光，高光轻微泛光。」

## 规则
- 首帧图片和视频片段用同一个风格块。
- 不堆风格名词：「赛博朋克加胶片加水彩加 4K 电影感」会互相抵消，得到一个平均画面。
- 不写在世艺术家、导演或工作室的名字，把想要的东西拆开写：构图（对称、居中）、色彩、运镜（极慢的正面推近）、节奏（见 [[film-styles-library]]）。测试里一个约束写得很具体的风格（对称构图、四种粉彩色、极慢推近、3 个节拍）一次就到位，管用的就是这些具体约束。
- 风格参考图只借你点名要借的东西：「只参考这张图的色彩和颗粒，不参考人物和构图」（见 [[reference-images]]）。
- 每次都回到最初的风格锚点（风格块和第一张满意的图），不要拿上一张生成图当下一张的标准，否则风格会一步步漂走。失败的那张不能变成新标准。

## 在剪辑里收尾
生成的片段总会有些差别。最后在剪辑单里给整条片子用同一个调色（见 [[color-continuity]]、[[luts]]），比在提示词里调更稳。

## 常见错误
- 第一条写「电影感」，第五条写「cinematic」，第八条忘了写。
- 白天的镜头用窗光，夜里的镜头突然有影棚的轮廓光：光的逻辑不一致最显眼。
- 实拍风格的片子里混进一条插画风格的镜头，或者反过来。
- 指望一个 LUT 把两种完全不同介质的镜头调成一样。

## 在开拍里
- 动手生成前先定风格块（见 [[visual-style-bible]]），每条 `ai_image` 和 `ai_videos` 的提示词都粘贴它。
- 剪辑单顶层设整条片子的 `look`（如 `"film"`，或用户的 `"media/xxx.cube"`）；个别片段需要不同处理，再在该段单独设 `look`。
- 胶片感的具体做法见 [[film-looks]]，动漫和 3D 风格见 [[stylized-and-anime]]。

<!-- en -->
Every generated shot in one video should look as if the same camera and the same cinematographer made it. The model re-interprets "style" from scratch on every prompt, so when the wording shifts, the colour, the grain and the lens feel shift with it, and the cut looks like a patchwork. The fix is a **style block**: write it once, freeze it, paste it into every prompt.

## What goes in the style block
20–40 words, identical in every prompt. For live action, place it late (after the person and action, before the constraints); when the medium itself differs (anime, 3D), the medium line goes first (see [[stylized-and-anime]]). It contains:
1. **Medium**: exactly one: 35mm film, 16mm, phone footage, DV, CCTV, watercolour illustration, 3D toon…
2. **Palette**: 3–4 colours in absolute terms: "dark grey, no blue cast", not "cool tones". Vague colour words drift; in one test Muse turned a grey floor bluish purple.
3. **Lens feel**: focal length and depth of field, e.g. "35mm lens, medium depth of field".
4. **Light logic**: what the key light is and where it comes from, e.g. "daytime: window light only; night: only the desk lamp and screens".
5. **One flaw family**: film grain or gentle halation on highlights; pick one (see [[realism-imperfections]]).

Example: "Shot on 35mm film, fine grain. Palette: off-white, worn-wood brown, bottle green; shadows warm black, never blue. Medium depth of field. Window daylight only, gentle halation on highlights."

## Rules
- Starting frames and clips share the same block.
- Don't stack style names: "cyberpunk plus film plus watercolour plus 4K cinematic" cancels out into an average picture.
- Don't name living artists, directors or studios. Break the look you want into parts: composition (symmetry, centred subjects), palette, camera (a very slow straight push-in), rhythm (see [[film-styles-library]]). In one test a tightly specified look (symmetrical framing, four pastel colours, a very slow push, three beats) landed on the first try; the specific constraints did the work.
- A style reference lends only what you name: "use only the colour and grain of this image, not its people or framing" (see [[reference-images]]).
- Always go back to the original anchor (the style block and the first frame you approved). Don't take the last generated image as the standard for the next one, or the look creeps away step by step. A failed image never becomes the new standard.

## Finish it in the cut
Generated clips always differ a little. One grade over the whole video in the cut evens them out more reliably than prompt wording (see [[color-continuity]], [[luts]]).

## Common mistakes
- "Film look" in the first prompt, "cinematic" in the fifth, nothing in the eighth.
- Window light in the day shots and a studio rim light appearing at night: inconsistent light logic shows first.
- One illustrated shot inside a live-action video, or the other way round.
- Expecting one LUT to make two completely different media look alike.

## In 开拍
- Settle the style block before generating (see [[visual-style-bible]]) and paste it into every `ai_image` and `ai_videos` prompt.
- Set the whole video's `look` at the top of the cut (e.g. `"film"`, or the user's `"media/xxx.cube"`); give a segment its own `look` only when it needs different treatment.
- For film looks in detail see [[film-looks]]; for anime and 3D looks see [[stylized-and-anime]].
