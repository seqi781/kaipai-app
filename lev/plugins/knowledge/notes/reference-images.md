---
id: reference-images
title: 参考图
title_en: Reference images
topic: prompt
tags: [参考图, 一致性, 素材]
sources: [LearnPrompt/awesome-seedance, liyue-aigc/seedance-2-5-video-director, zenstory-ai/drama-skills, liangdabiao/make-prompt-seedance2, masonmosen/muse-video-prompt-skill]
---
参考图告诉模型「照这个来」：这个人、这件衣服、这个产品、这种画风。但模型不知道你想借的是哪一部分。没说清楚，它会连背景、姿势、构图一起抄，或者只当成一张风格参考。规则：**每张图一个用途，用文字写清借什么、不借什么。**

## 六种用途
| 用途 | 图的要求 | 提示词里怎么说 |
|---|---|---|
| 首帧 | 和视频同画幅，就是第一帧的样子 | 视频的第一张图，不用再说 |
| 人物 | 正面、光线均匀、没有遮挡、表情平静；近景用脸部特写，远景用全身 | 「第二张图只用于她的脸和发型」 |
| 服装 | 全身，衣服完整可见 | 「第三张图只用于她的衣服」 |
| 场景 | 空场景，没有人 | 「这张图只用于房间的布置和光线，不参考里面的人」 |
| 产品 | 白底或干净背景的产品照 | 「产品的颜色、材质、形状和这张图完全一致」 |
| 风格 | 一张代表画风的图 | 「只参考这张图的色彩和颗粒，不参考人物和构图」 |

## 规则
1. **写清借什么、不借什么**：「只参考人物的脸、发型和服装，不参考背景、姿势、构图和图里的文字。」只写「参考上图」等于没写。
2. **一张图一个用途**：不要让一张图既管人物又管场景。
3. **少而精**：视频最多 4 张（含首帧），图片最多 10 张；2 张能解决的不要用 4 张。每多一张，模型要兼顾的东西就多一样。
4. **顺序**：视频的第一张永远是首帧；其余按重要性排，提示词里按顺序称呼「第二张图」「第三张图」。
5. **图要干净**：参考图上不能有文字、标注、水印、箭头，它们会被带进画面（见 [[no-text-in-generations]]）。一张图里只有一个人。
6. **文字和图冲突时，模型更听文字**：有了人物参考图，提示词里就别再细写长相，写错一个细节，脸就跟着变。

## Muse 的参考图
- 实测 Muse 只靠参考图锁脸很弱，出来常是另一张脸。人物要稳，先用参考图生成首帧（`ai_image`），再用首帧生成视频（见 [[starting-frame-first]]、[[character-consistency]]）。
- 产品和风格的参考比人脸的参考可靠。

## 权利和边界
- 真人照片要本人同意；不用名人和公众人物的脸；不用未成年人的照片。
- 别人的作品只借结构和感觉，不照搬画面（见 [[remake-not-copy]]）。

## 在开拍里
- `ai_image(prompt, reference_images: [...])`：最多 10 张，项目里的文件（`media/...`）或 https 链接。
- `ai_video(prompt, images: [...])`：最多 4 张，第一张是首帧，其余是人物、场景、风格参考。只能放图片；要用视频里的某一帧，先用 ffmpeg 截成图片。
- 产品参考的做法见 [[product-shots-ai]]，风格参考见 [[style-consistency]]，首帧本身怎么写见 [[image-prompt-anatomy]]。

<!-- en -->
A reference image tells the model "like this": this person, this outfit, this product, this look. But the model doesn't know which part you mean. Leave it unsaid and it copies the background, the pose and the framing too, or treats the image as a mere style reference. The rule: **one job per image, and say in words what to take and what to leave.**

## Six jobs
| Job | What the image should be | What the prompt says |
|---|---|---|
| Starting frame | Same ratio as the clip, exactly the first frame | Nothing; it is the first image of the clip |
| Person | Frontal, even light, unobstructed, neutral expression; a face crop for close shots, full body for wides | "The second image is only for her face and hair" |
| Wardrobe | Full body, the outfit fully visible | "The third image is only for her clothes" |
| Location | The empty location, no people | "This image is only for the room's layout and light, not the people in it" |
| Product | Product photo on white or a clean background | "The product's colour, material and shape match this image exactly" |
| Style | One image that represents the look | "Use only the colour and grain of this image, not its people or composition" |

## Rules
1. **Say what to take and what to leave**: "use only the person's face, hair and clothes; not the background, pose, framing or any text in the image." "Reference the image above" says nothing.
2. **One job per image**: don't make one image carry both the person and the place.
3. **Few and good**: up to 4 for video (the starting frame included), up to 10 for stills; don't use four where two will do. Every extra image is one more thing the model has to balance.
4. **Order**: the first image of a clip is always the starting frame; order the rest by importance and refer to them in that order ("the second image", "the third image").
5. **Clean images**: no text, labels, watermarks or arrows on a reference; they get carried into the picture (see [[no-text-in-generations]]). One person per image.
6. **When text and image disagree, the model follows the text**: with a person reference, don't describe the face in detail in the prompt; one wrong detail and the face changes to match it.

## References on Muse
- In tests, Muse locked faces poorly from references alone and often returned a different face. For a person who must hold, generate a starting frame from the reference first (`ai_image`), then the video from that frame (see [[starting-frame-first]], [[character-consistency]]).
- Product and style references are more dependable than face references.

## Rights and limits
- Photos of real people need their consent; no celebrities or public figures; no photos of minors.
- From other people's work, borrow structure and feel, never the picture itself (see [[remake-not-copy]]).

## In 开拍
- `ai_image(prompt, reference_images: [...])`: up to 10, project files (`media/...`) or https links.
- `ai_video(prompt, images: [...])`: up to 4; the first is the starting frame, the rest references for people, place and style. Images only: to use a frame from a video, grab it as a still with ffmpeg first.
- Product references: [[product-shots-ai]]; style references: [[style-consistency]]; writing the frame itself: [[image-prompt-anatomy]].
