---
id: image-prompt-anatomy
title: 图片提示词结构
title_en: Anatomy of an image prompt
topic: prompt
tags: [提示词, 图片生成, 首帧]
sources: [wuwangzhang1216/DirectorSKILL, YouMind-OpenLab/awesome-nano-banana-pro-prompts, freestylefly/awesome-gpt-image-2, dacnay816y62-hub/cinema-dna-21x9x3]
---
在开拍里，图片提示词最常用来做**首帧**和分镜图：视频模型从这张图出发，图里的人、衣服、光和构图，就是这个镜头最后的样子。写法像给摄影师的一张拍摄单：先说什么镜头，再说谁、在哪、光从哪来，最后说质感。

## 九个格子，按顺序填
1. **镜头**：景别、角度、焦段，如「近景，略仰，50mm」（焦段和景深见 [[lens-and-depth-of-field]]）。
2. **人物**：年龄写数字，2~3 个脸部特征，1 个能检查的记号（左嘴角下一颗小痣），发型（见 [[character-consistency]]）。
3. **姿势**：动作中的一瞬，而不是站定摆拍：重心落在一只脚上、手伸到一半、衣角还在飘、视线看向画外。首帧暗示了动作，视频才动得自然。
4. **衣服和道具**：逐件写颜色和材质；手里拿什么、哪只手拿。
5. **地点和年代**：2~3 个具体物件，不写「很有氛围」。
6. **光**：光源、方向、明暗，如「画右一扇窗的阴天散射光，脸的暗面保留细节」（见 [[lighting-basics]]）。
7. **构图**：主体在画面哪里、留多少空、前景有什么（见 [[composition-basics]]）；竖屏给标题、字幕和平台按钮留出位置（见 [[safe-zones]]）。
8. **质感**：一种拍摄介质（35mm 胶片、手机、水彩插画）和一类瑕疵。
9. **限制**：点名具体的东西，如「招牌是空白的」「画面里只有她一个人」（见 [[no-text-in-generations]]）。

## 例子
- 弱：「一个漂亮女孩站在雨夜街头，电影感，8K，超高清，细节丰富。」
- 强：「近景，平视，50mm。26 岁中国女性，鹅蛋脸，细直眉，左嘴角下方一颗小痣，黑色齐肩直发别在右耳后，军绿色棉质工装外套。她刚走出便利店，右手还按在玻璃门上，头转向画左，像是听到有人叫她。雨夜老街，地面湿，倒映着店里的白光；画左远处一盏橙色路灯。人物在画面右三分之一，左边留空。35mm 胶片质感，暗部有颗粒。门上和街上的招牌都是空白的，画面里只有她一个人。」

## 规则
- 写 2~3 个具体细节就够了；写十几个，模型会挑着画，还会互相打架。
- 姿势里留出「下一步」。笔直站着、正面看镜头的首帧，视频里往往只会眨眼。
- 用和视频相同的画幅直接生成（见 [[aspect-ratio-in-prompts]]），不要先出横图再裁竖图：从 16:9 裁 9:16，只剩约三分之一的宽度。
- 限制写具体的东西（「没有印刷的 Logo」），不写类别（「没有现代物品」）。
- 需要反复改某一项（换衣服、换光）时，可以用分栏的结构化写法：镜头、人物、服装、环境、光、相机、后期各一栏，只改其中一栏。一般的首帧写成一段话就够。

## 常见错误
- 用「美丽、高级、杰作、8K」代替具体描述：给出的是平均脸、平均光。
- 不写光源：人物像在影棚里，和其他镜头接不上。
- 图里有字：招牌、报纸、屏幕上的乱码会被带进视频。
- 一张图里放太多人：人越多，脸和手越容易坏。

## 在开拍里
- `ai_image(prompt, aspect_ratio, reference_images, name)`：默认 `model: "muse-image"`（¥0.03 一张，约 2K，13 种画幅）；`"codex-image"`（¥0.10，只有 1:1、3:2、2:3）写字更好，一般只用在需要字的封面上。
- 同一个人物的镜头，把定妆图放进 `reference_images`，并在提示词里写清这张图管什么（见 [[reference-images]]）。
- 出完先看再做视频（见 [[starting-frame-first]]）；一组分镜图的做法见 [[storyboard]]。

<!-- en -->
In 开拍, image prompts are mostly for **starting frames** and storyboard frames. The video model starts from this picture, so the person, clothes, light and composition in it are what the shot will look like. Write it like a shot sheet for a photographer: what kind of shot, then who, where and where the light comes from, then the texture.

## Nine slots, in order
1. **Shot**: size, angle, focal length, e.g. "medium close-up, slightly low, 50mm" (see [[lens-and-depth-of-field]]).
2. **Person**: age as a number, 2–3 facial features, one checkable mark (a small mole below the left corner of the mouth), hair (see [[character-consistency]]).
3. **Pose**: a moment inside an action, not a posed stand: weight on one foot, a hand halfway through a reach, a hem still swinging, eyes looking off-frame. A frame that implies motion animates naturally.
4. **Clothes and props**: each garment with colour and material; what is held, in which hand.
5. **Place and era**: 2–3 concrete objects, not "atmospheric".
6. **Light**: source, direction, contrast, e.g. "overcast window light from frame right, detail kept in the shadow side of the face" (see [[lighting-basics]]).
7. **Composition**: where the subject sits, how much space is left, what is in the foreground (see [[composition-basics]]); in vertical frames leave room for titles, captions and the platform's buttons (see [[safe-zones]]).
8. **Texture**: one capture medium (35mm film, phone, watercolour illustration) and one kind of flaw.
9. **Constraints**: name specific things: "the shop signs are blank", "she is the only person in frame" (see [[no-text-in-generations]]).

## Example
- Weak: "A beautiful girl on a rainy street at night, cinematic, 8K, ultra HD, highly detailed."
- Strong: "Medium close-up, eye level, 50mm. A 26-year-old Chinese woman, oval face, thin straight eyebrows, a small mole below the left corner of her mouth, straight shoulder-length black hair tucked behind her right ear, army-green cotton work jacket. She has just stepped out of a convenience store, right hand still on the glass door, head turned to frame left as if someone called her name. An old street on a rainy night, wet ground reflecting the shop's white light; an orange streetlamp far off on the left. She sits on the right third, open space on the left. 35mm film look, grain in the shadows. The door and every sign on the street are blank; she is the only person in frame."

## Rules
- 2–3 concrete details are enough. With a dozen, the model picks some and the rest fight each other.
- Leave a "next move" in the pose. A frame of someone standing straight and facing the lens tends to give a clip where they only blink.
- Generate at the video's ratio (see [[aspect-ratio-in-prompts]]) instead of cropping a landscape image: a 9:16 crop of a 16:9 frame keeps only about a third of its width.
- Constraints name things ("no printed logos"), not categories ("nothing modern").
- When you will change one aspect again and again (outfit, light), a structured form helps: shot, person, wardrobe, setting, light, camera, finish, each in its own field, editing one field at a time. An ordinary starting frame reads fine as one paragraph.

## Common mistakes
- "Beautiful, premium, masterpiece, 8K" instead of a description: you get an average face in average light.
- No light source: the person looks studio-lit and won't match the other shots.
- Text in the picture: gibberish on signs, papers and screens carries into the video.
- Too many people in one image: the more people, the more faces and hands break.

## In 开拍
- `ai_image(prompt, aspect_ratio, reference_images, name)`: the default `model: "muse-image"` costs ¥0.03 a picture, about 2K, 13 ratios; `"codex-image"` (¥0.10, only 1:1, 3:2, 2:3) handles text better and is mainly for covers that need words.
- For shots of a recurring character, put the character sheet in `reference_images` and say in the prompt what that image is for (see [[reference-images]]).
- Look at the result before making video from it (see [[starting-frame-first]]); for a set of storyboard frames, see [[storyboard]].
