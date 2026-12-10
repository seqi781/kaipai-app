---
id: no-text-in-generations
title: 生成画面别带字
title_en: Keep text out of generated frames
topic: prompt
tags: [文字, 乱码, 字幕]
sources: [wuwangzhang1216/DirectorSKILL, zenstory-ai/drama-skills, LearnPrompt/awesome-seedance, songguoxs/seedance-prompt-skill]
---
图片和视频模型写字很差：汉字缺笔画，英文拼错，数字乱跳，字越小越乱。更麻烦的是，字一旦出现在首帧里，就会被带进视频，在运动中继续变形。规则很简单：**生成的画面里不放字，所有文字在剪辑里加。**

## 字从哪里来
- 你要的：「海报上写着『新品上市』」「T 恤上印着 LOVE」。
- 场景自带的：招牌、街景、报纸、书、手机和电脑屏幕、包装、车牌、白板。
- 风格带来的：「广告海报风」「图库照片」会带来口号和水印。
- 参考图带来的：定妆图、参考图上的标注、水印、尺寸。
- 提示词里的文件名和编号（「镜头 S03」）有时也会被画进去。

## 怎么让画面干净
1. **写成正面的事实**：「招牌是空白的木牌」「屏幕只有柔和的光，看不清内容」「书的封面是纯色的」。
2. **让字虚掉或者转开**：「背景里的报纸在焦外，看不清任何字」「包装背面朝向镜头」。
3. **结尾加一行**：「画面中不出现任何文字、字幕、Logo 和水印。」（见 [[constraints-and-negatives]]）
4. **从源头避免**：选不需要字的场景和构图；参考图先检查有没有字。
5. **首帧有字就重做首帧**：带进视频以后，再写「不要字」也去不掉。
6. **给字留位置**：要放标题的镜头，在提示词里留出干净的天空、墙面或桌面（见 [[framing-and-negative-space]]）。

## 字在剪辑里加
- 片段上的标题、说明、标签：`text` 加 `text_style`（`"title"`、`"caption"`、`"label"`）。
- 整条片子的字幕：`captions`，样式用 `caption_style`（见 [[kinetic-typography]]）。
- 人名条、章节卡、要点、数据：Remotion 模板 `lower-third`、`chapter-card`、`key-points`、`data-bars`（见 [[lower-thirds]]、[[remotion-templates-and-themes]]）。
- 开头抓人的大字见 [[on-screen-text-hooks]]。

剪辑里加的字清楚、能改、能翻译成另一种语言；生成出来的字这些都做不到。

## 例外
- 封面需要大字时，可以试 `codex-image`（¥0.10，只有 1:1、3:2、2:3，写字更好），出来后逐字检查。更稳的做法还是干净的图加剪辑里的字（见 [[covers-and-thumbnails]]）。
- 字只是背景的一部分、不需要读（远处的霓虹、虚化的招牌）：可以留，但确认没有一个错字被看清。

## 常见错误
- 让模型生成「带标题的海报」「带价格的商品图」。
- 首帧没检查，带着乱码招牌的首帧做了十条视频。
- 给印着字的产品标签拍微距，乱码最显眼（见 [[product-shots-ai]]）。

## 在开拍里
- 每条 `ai_image` 和 `ai_video` 的提示词：把场景里可能有字的东西写成空白，结尾加一行禁止文字。
- 检查首帧时，第一件事看有没有字。

<!-- en -->
Image and video models write badly: Chinese characters lose strokes, English is misspelled, digits wander, and the smaller the text the worse it gets. Worse, text in a starting frame is carried into the video and keeps morphing as it moves. The rule is simple: **no text in generated pictures; every word goes in during the edit.**

## Where text comes from
- You asked for it: "a poster that says 'New Arrival'", "a T-shirt printed with LOVE".
- The scene brings it: shop signs, street scenes, newspapers, books, phone and computer screens, packaging, number plates, whiteboards.
- The style brings it: "advertising poster style" or "stock photo" brings slogans and watermarks.
- References bring it: labels, watermarks and measurements on character sheets and reference images.
- File names and IDs in the prompt ("shot S03") sometimes get drawn into the frame.

## Keeping frames clean
1. **Write positive facts**: "the shop sign is a blank wooden board", "the screen shows only a soft glow, nothing legible", "the book covers are plain colours".
2. **Throw text out of focus or turn it away**: "the newspaper in the background is out of focus, no letter legible", "the package faces the camera with its plain back".
3. **Add one closing line**: "No text, subtitles, logos or watermarks anywhere in the frame." (see [[constraints-and-negatives]])
4. **Avoid it at the source**: choose places and framings that need no lettering; check references for text before using them.
5. **Remake a starting frame that has text**: once it is in the video, "no text" won't remove it.
6. **Leave room for words**: for shots that will carry a title, ask for clean sky, wall or tabletop in the prompt (see [[framing-and-negative-space]]).

## Put the words in during the edit
- Titles, notes and labels on a segment: `text` with `text_style` (`"title"`, `"caption"`, `"label"`).
- Captions for the whole video: `captions`, styled with `caption_style` (see [[kinetic-typography]]).
- Name straps, chapter cards, key points, data: the Remotion templates `lower-third`, `chapter-card`, `key-points`, `data-bars` (see [[lower-thirds]], [[remotion-templates-and-themes]]).
- Big opening text that hooks the viewer: [[on-screen-text-hooks]].

Text added in the edit is sharp, editable and translatable; generated text is none of these.

## Exceptions
- For a cover that needs big lettering, try `codex-image` (¥0.10, only 1:1, 3:2, 2:3, better with text) and check every character. A clean image plus text from the edit is still safer (see [[covers-and-thumbnails]]).
- Text that is only background and never meant to be read (distant neon, blurred signs) can stay, as long as no misspelled word is legible.

## Common mistakes
- Asking the model for "a poster with a headline" or "a product shot with the price".
- Not checking the starting frame and making ten clips from a frame with gibberish signs.
- Macro shots of printed product labels, where gibberish is most visible (see [[product-shots-ai]]).

## In 开拍
- In every `ai_image` and `ai_video` prompt, make whatever might carry text in the scene blank, and end with one line forbidding text.
- When checking a starting frame, look for text first.
