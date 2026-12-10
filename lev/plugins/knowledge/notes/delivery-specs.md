---
id: delivery-specs
title: 交付规格
title_en: Delivery specs
topic: workflow
tags: [导出, 规格, 发布]
sources: [OpenMontageInc/OpenMontage, digitalsamba/agent-video-toolkit, trustfuture/simon-skills, vyralcontent/content-skills]
---
交付是最后一步：文件规格对、画幅对、封面和发布文案齐全。开拍导出的成片已经是主流平台通用的规格，多数时候不用再调；要注意的是画幅选对、生成素材的清晰度、封面和文案。

## 开拍导出的成片
| 项目 | 规格 |
|---|---|
| 分辨率 | 短边 1080：9:16 是 1080×1920，16:9 是 1920×1080，1:1 是 1080×1080 |
| 帧率 | 30 帧 |
| 视频编码 | H.264（MP4） |
| 音频 | AAC 192 kbps，48 kHz |
| 响度 | 整体 −14 LUFS，真峰值 −1.5 dBTP（自动两遍统一） |
| 小样 | 540p，只用来看，不用来发 |

响度为什么定在 −14，见 [[loudness-targets]]。

## 生成素材的清晰度
生成的视频片段是 720p、24 帧，导出时放大到 1080、转成 30 帧。所以：
- 生成时就用成片的画幅（见 [[aspect-ratio-choice]]），别生成横的再裁成竖的（裁掉一大半，等于再放大一次）。
- 生成的片段少做推近和裁切；放慢会一卡一卡。

## 各平台（2026 年的情况）
| 平台 | 常用画幅 | 封面 |
|---|---|---|
| 抖音、视频号、TikTok、YouTube Shorts、Instagram Reels | 9:16 竖屏 | 从视频里选一帧，或单独上传 |
| 小红书 | 竖屏（9:16 或 3:4） | 信息流按 3:4 展示，封面最好单独做一张 3:4 |
| B 站、YouTube 长视频 | 16:9 横屏 | 16:9 封面，YouTube 缩略图常用 1280×720 |

平台的时长上限、文件大小限制经常变，发之前查一下（见 [[length-by-platform]]、[[platform-overview]]）。字和重要画面放在安全区内（见 [[safe-zones]]）。

## 封面和发布文案
- 封面：要有一个清楚的主体和一句能看清的短标题（见 [[covers-and-thumbnails]]）。
- 发布文案：标题、简介、标签，按平台写（见 [[titles-tags-seo]]）。

## 交付前检查
- 发的是 1080p 成片，不是小样。
- 画幅对平台；竖屏平台没有加黑边的横版。
- 不要在别的软件里再压缩、再导出一遍，每压一次都掉画质。
- 商用账号的音乐有没有授权。
- 含有写实的 AI 生成人物或场景时，发布时打开平台的 AI 生成标识（抖音、TikTok 等都有这个要求，2026 年的情况）。

## 常见错误
- 把横版加黑边直接发竖屏平台。
- 生成横的素材再裁成竖的，糊。
- 只交视频，没有封面和文案。
- 文件名是「final2 最终版」，分不清是哪一版。

## 在开拍里
- `cut_export` 出 `output/<标题>.mp4`（同标题再导出加 v2、v3）；导出前用 `cut_edit` 把 `title` 改成好认的名字。
- 导出后写同名的 `.md` 发布文案：标题、简介、标签，多个平台就分平台写。
- 封面：`works_update(video, cover=秒数)` 指定用哪一帧；要单独设计封面就用 `ai_image`（图里要有字时用 `model: "codex-image"`，只有 1:1、3:2、2:3）或者在剪辑里给那一帧加字再截出来。
- 多个平台多个版本，用 `works_update` 的 `group` 分清（「抖音版」「16:9 版」），见 [[versions-and-ab]]。

<!-- en -->
Delivery is the last step: the right file specs, the right aspect ratio, and a cover and publishing copy to go with it. 开拍's exports already use specs every major platform accepts, so they rarely need adjusting; what needs attention is choosing the aspect ratio, the sharpness of generated material, and the cover and copy.

## What 开拍 exports
| Item | Spec |
|---|---|
| Resolution | Short side 1080: 9:16 is 1080×1920, 16:9 is 1920×1080, 1:1 is 1080×1080 |
| Frame rate | 30 fps |
| Video codec | H.264 (MP4) |
| Audio | AAC 192 kbps, 48 kHz |
| Loudness | −14 LUFS integrated, true peak −1.5 dBTP (normalised automatically in two passes) |
| Preview | 540p, for watching only, never for posting |

Why −14: see [[loudness-targets]].

## Sharpness of generated material
Generated video clips are 720p at 24 fps; the export scales them up to 1080 and converts them to 30 fps. So:
- Generate in the video's aspect ratio (see [[aspect-ratio-choice]]); don't generate horizontal and crop to vertical (cropping away most of the frame is another big enlargement).
- Go easy on push-ins and crops on generated clips; slowed down they stutter.

## Platforms (as of 2026)
| Platform | Usual aspect ratio | Cover |
|---|---|---|
| TikTok, YouTube Shorts, Instagram Reels, Douyin, WeChat Channels | 9:16 vertical | A frame from the video or an uploaded image |
| Xiaohongshu (RedNote) | Vertical (9:16 or 3:4) | The feed shows 3:4, so make a separate 3:4 cover |
| YouTube long-form, Bilibili | 16:9 horizontal | A 16:9 cover; YouTube thumbnails are commonly 1280×720 |

Length caps and file-size limits change often; check before posting (see [[length-by-platform]] and [[platform-overview]]). Keep text and key picture content inside the safe zones (see [[safe-zones]]).

## Cover and publishing copy
- Cover: one clear subject and a short title that can be read at a glance (see [[covers-and-thumbnails]]).
- Publishing copy: title, description and tags, written per platform (see [[titles-tags-seo]]).

## Before handing over
- Post the 1080p export, not the preview.
- The aspect ratio fits the platform; no letterboxed horizontal video on vertical platforms.
- Don't recompress or re-export in another app; every pass loses quality.
- Music on commercial accounts is licensed.
- When the video contains realistic AI-generated people or scenes, switch on the platform's AI-generated label when posting (TikTok, Douyin and others require it, as of 2026).

## Common mistakes
- Posting a horizontal video with black bars on a vertical platform.
- Generating horizontal material and cropping it to vertical, so it goes soft.
- Delivering only the video, without cover or copy.
- File names like "final2 FINAL", so nobody knows which version it is.

## In 开拍
- `cut_export` writes `output/<title>.mp4` (exporting the same title again adds v2, v3); before exporting, set a recognisable `title` with `cut_edit`.
- After exporting, write the publishing copy as a `.md` with the same name: title, description, tags, per platform if there are several.
- Cover: `works_update(video, cover=<second>)` picks the frame; for a designed cover use `ai_image` (with text in the picture, `model: "codex-image"`, which only does 1:1, 3:2 and 2:3), or add text to that frame in the cut and grab it.
- For several platforms and versions, keep them apart with `works_update`'s `group` ("TikTok version", "16:9 version"); see [[versions-and-ab]].
