---
id: character-consistency
title: 角色一致性
title_en: Keeping characters consistent
topic: prompt
tags: [角色, 一致性, 定妆]
sources: [wuwangzhang1216/DirectorSKILL, masonmosen/muse-video-prompt-skill, zenstory-ai/drama-skills, LearnPrompt/awesome-seedance, liangdabiao/make-prompt-seedance2]
---
同一个人在不同镜头里要是同一张脸、同一身衣服。模型每次生成都会重新「想象」一个人，没写到的地方用平均值补，这就是换脸、换衣服的来源。靠三层锁住：**人物描述串、定妆图、首帧**。

## 第一层：人物描述串（必须有）
一段固定的描述，英文 30~50 个词，中文 40~70 个字。第一次写好就冻结，每条提示词逐字粘贴，不改写、不缩写、不换同义词。
- 顺序：年龄（具体数字）和族裔 → 2~3 个脸部结构 → 1 个能检查的记号 → 发型 → 最后一件标志性衣服。
- 不写：情绪词、镜头词、「像某明星」、年龄段（「二十多岁」）、「和参考图一样」、会变的状态（流汗、哭过）、第二个人。
- 例：「林小满，26 岁中国女性，鹅蛋脸，细直眉，左嘴角下方一颗小痣，黑色齐下巴短发别在右耳后，军绿色棉质邮差外套，红色领章。」

## 第二层：定妆图
用 `ai_image` 出一张人物设定图：同一套衣服，正面、四分之三侧、侧面、背面，同样的高度，平光，浅灰背景。**画面里不要任何标注、箭头和文字**：参考图上的字会被带进后面的镜头，事后写「不要文字」也去不掉。之后每个镜头的首帧都用它做参考图。

## 第三层：首帧（最牢）
每个镜头先出首帧再生成视频（见 [[starting-frame-first]]）。测试里，Muse 只靠参考图锁脸很弱：外部照片、正面证件照、它自己生成的人像、同一个人的四张照片，生成出来的都是另一张「平均脸」，参考图只留下发型和大概的气质。而首帧里已经是这个人，视频就能稳住。有首帧时，视频提示词里少写外貌，写多了反而会改脸。

## 衣服和道具
- 逐件写，说法固定：「军绿色棉质外套、白色圆领 T 恤、深蓝直筒牛仔裤、白色帆布鞋」。不要这次写「绿外套」，下次写「橄榄色夹克」。
- 配饰写清在哪一边（「左手腕一根红绳」），模型会左右翻。
- 剧情里衣服或状态变了（换装、淋湿、受伤），当成一个新造型，单独出定妆图。

## 哪里最容易走样
- 转头、被遮挡、快速运动、多人同框。每多一个人，一致性就差一截，能拆成单人镜头就拆。
- 片子越长越偏：有脸的镜头 3~5 秒最稳，超过 8 秒脸容易慢慢变（经验值）。
- 转头只往首帧里已经露出的那一侧转，幅度小，最后回到原来的角度。让模型画出首帧里看不到的半张脸，最容易换人。

## 走样了怎么办
- 人物很小（头不到画面高度的十分之一）或出现不到 1.5 秒，可以接受。
- 否则换个拍法：过肩、侧影、剪影、背影、手部特写，不需要看清脸（见 [[continuity]]）。
- 重做时先删掉多余的外貌描述，让首帧做主；再缩短时长（见 [[prompt-iteration]]）。

## 在开拍里
- 人物描述串和定妆图路径第一次定下来就记在项目里（见 [[visual-style-bible]]），每次 `ai_image` 和 `ai_videos` 都原样粘贴。
- 首帧：`ai_image(prompt, aspect_ratio, reference_images: ["media/xiaoman-sheet.png"])`；视频：`images: [首帧, 定妆图]`，提示词写「第二张图只用于她的脸和发型」（见 [[reference-images]]）。
- 用真人照片要本人同意；不用名人的脸。多角色的短剧做法见 [[short-drama]]，画风统一见 [[style-consistency]]。

<!-- en -->
The same person has to have the same face and the same clothes in every shot. The model imagines a new person on every generation and fills whatever you didn't write with averages: that is where face swaps and costume changes come from. Lock the character in three layers: **an identity string, a character sheet, a starting frame**.

## Layer 1: the identity string (always)
A fixed description of 30–50 words (40–70 characters in Chinese). Write it once, freeze it, and paste it word for word into every prompt: no rewording, no shortening, no synonyms.
- Order: age as a number and ethnicity → 2–3 facts about face structure → exactly one checkable mark → hair → one signature garment last.
- Never: mood words, camera words, "looks like (a celebrity)", age ranges ("in her twenties"), "same as the reference", changing states (sweaty, has been crying), a second person.
- Example: "Lin Xiaoman, a 26-year-old Chinese woman with an oval face, thin straight eyebrows, a small mole below the left corner of her mouth, jaw-length black hair tucked behind her right ear, in an army-green cotton mail-carrier jacket with a red collar tab."

## Layer 2: the character sheet
Make one sheet with `ai_image`: one outfit, front, three-quarter, profile and back views, all at the same height, flat light, light grey background. **No labels, arrows or text anywhere on it**: lettering on a reference carries into later shots, and "no text" written afterwards won't remove it. Use the sheet as a reference for every starting frame that follows.

## Layer 3: the starting frame (strongest)
Make a starting frame for every shot before generating video (see [[starting-frame-first]]). In tests, Muse locked faces poorly from reference images alone: an outside photo, a frontal ID photo, a portrait Muse made itself and four photos of the same person all came back as a different, "average" face, with only the hair and the general vibe carried over. When the person is already in the first frame, the clip holds them. With a frame, write less about looks in the video prompt; more description tends to change the face.

## Clothes and props
- List each garment with fixed wording: "army-green cotton jacket, white crew-neck T-shirt, dark-blue straight jeans, white canvas sneakers". Don't write "green jacket" in one prompt and "olive coat" in the next.
- Say which side accessories are on ("a red string on her left wrist"); models flip left and right.
- When the story changes the outfit or the body (a change of clothes, soaked, injured), treat it as a new look with its own sheet.

## Where it breaks
- Head turns, occlusion, fast motion, several people in frame. Each extra person costs consistency, so split group shots into singles when you can.
- Longer clips drift more: shots with a face hold best at 3–5 s and tend to drift past about 8 s (rule of thumb).
- Turn the head only towards the side the frame already shows, keep it small, and return to the starting angle. Asking the model to invent the unseen half of the face is the fastest way to a different person.

## When it drifts anyway
- Accept it if the head is under a tenth of the frame height or on screen for under 1.5 s.
- Otherwise restage: over the shoulder, profile, silhouette, from behind, a close-up of hands, anything that doesn't need the face (see [[continuity]]).
- On a retry, first delete surplus appearance words so the frame leads, then shorten the clip (see [[prompt-iteration]]).

## In 开拍
- Record the identity string and the sheet's path in the project the first time you settle them (see [[visual-style-bible]]) and paste them unchanged into every `ai_image` and `ai_videos` call.
- Frame: `ai_image(prompt, aspect_ratio, reference_images: ["media/xiaoman-sheet.png"])`; clip: `images: [frame, sheet]`, with the prompt saying "the second image is only for her face and hair" (see [[reference-images]]).
- Photos of real people need their consent; never use a celebrity's face. For multi-character short dramas see [[short-drama]]; for a unified look see [[style-consistency]].
