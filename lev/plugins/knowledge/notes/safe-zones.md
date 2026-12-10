---
id: safe-zones
title: 安全区
title_en: Safe zones
topic: text
tags: [安全区, 竖屏, 字幕]
sources: [OpenMontageInc/OpenMontage, vyralcontent/content-skills, Jakeschincariol/instagram-agent-skill, charlie947/motion-graphics-skills, noamdorr/saas-product-demo-video, Vincentwei1021/video-talkcraft]
---
竖屏平台会在视频上面盖一层界面：顶上是状态栏和「关注 / 推荐」标签，右边一列是头像、点赞、评论、收藏、分享，底部是账号名、文案、音乐、购物车和评论框。字和重要的东西放进这些地方，大部分观众就看不见了。安全区就是不会被挡住的那块。

## 各平台大概挡多少（1080×1920，2026 年的情况）
各家资料的数字不一样，平台也常改版，下面取的是偏保守的范围：

| 平台 | 顶部 | 底部 | 右侧 |
|---|---|---|---|
| 抖音、TikTok | 约 110~130 px（6%~7%） | 约 320~480 px（17%~25%） | 约 120 px（11%） |
| Instagram Reels | 约 210 px（11%） | 约 310~600 px（16%~31%，文案展开时更高） | 约 90~150 px（8%~14%） |
| YouTube Shorts | 约 120 px（6%） | 约 300 px，带货和长标题时接近 30% | 约 100 px（9%） |

小红书、视频号的视频页也是底部压着标题和互动栏，按同一个保守框处理。投流广告位往往要求底部留出约三分之一。

## 一个通用的保守框
- 重要的字和 Logo 放在：左右 6%~88%（约 65~950 px），上下 13%~74%（约 250~1420 px）。
- 画面下半部分再避开右边 15%，那是按钮那一列。
- 字幕放在这个框的下沿（离底边约四分之一高），开头大字放在中间或上三分之一（见 [[on-screen-text-hooks]]）。
- 背景和装饰可以铺满全屏，只有信息要躲。
- 人脸也一样：脸放在中上部，别让底部的文案块盖住下巴和嘴。

## 横屏
- 横屏（B 站、YouTube 长视频）沿用电视的老规矩：字放在画面中间 80% 以内（四边各留 10%），重要动作在中间 90% 以内。
- B 站的弹幕多从画面上方飘过，关键的字别只贴着最上沿。
- 播放器底部有进度条和控制栏，最下面约 10% 别放关键信息。

## 常见错误
- 字幕贴着最底下，被账号名和文案盖住。
- 标签放在右上角或右下角，被按钮挡住一半。
- 横屏的成品直接裁成竖屏，字跑到边缘外面。
- 只在剪辑软件里看，从没想过手机上盖了什么。

## 在开拍里
- 竖屏字幕用 `caption_pos: "lower"`（离底边 26%，约 500 px，避开底部界面）；默认的 `"bottom"`（离底边 10%）在竖屏平台上会被挡；大字逐词字幕用 `"middle"`。
- 片段文字 `text_style: "caption"` 也在离底边 10% 的地方，竖屏别用它放重要信息；`"label"` 在左上角、离顶部约 6%，会碰到顶部标签栏。竖屏上改用文字叠加层并给坐标（`x`、`y` 是文字中心的位置），例如 `{"kind": "text", "style": "label", "x": 0.3, "y": 0.16}`。
- 文字叠加层的 `pos`（`top`、`top-right`、`bottom` 等）只留 4%~5% 的边距，竖屏上会落进被挡的区域，同样改用 `x`、`y`。
- 片段的 `text_style: "title"` 在正中间，是安全的。
- Remotion 的 `lower-third` 姓名条在竖屏上离底边约 24%，刚好压在底部界面的边上，还会和 `lower` 字幕撞在一起：先用 `remotion_still` 出一帧检查，不行就改用文字叠加层放高一点（见 [[lower-thirds]]）。
- 看预览时，把底部四分之一和右边一条想象成被挡住的样子再判断。字号和层级见 [[typography-hierarchy]]，字幕样式见 [[caption-styles]]。

<!-- en -->
Vertical platforms lay their own interface over your video: the status bar and "Following / For You" tabs at the top, a column of avatar, like, comment, save and share buttons down the right, and the username, caption, sound, shopping links and comment box along the bottom. Put text or anything important there and most viewers never see it. The safe zone is the part nothing covers.

## Roughly what each platform covers (1080×1920, as of 2026)
Sources give different numbers and the apps change often; these are the conservative ranges:

| Platform | Top | Bottom | Right |
|---|---|---|---|
| TikTok, Douyin | about 110–130 px (6–7%) | about 320–480 px (17–25%) | about 120 px (11%) |
| Instagram Reels | about 210 px (11%) | about 310–600 px (16–31%; more when the caption expands) | about 90–150 px (8–14%) |
| YouTube Shorts | about 120 px (6%) | about 300 px, close to 30% with shopping or long titles | about 100 px (9%) |

Xiaohongshu and WeChat Channels also stack the title and buttons along the bottom; treat them with the same conservative box. Paid placements often ask for about the bottom third to stay clear.

## One conservative box for everything
- Keep important text and logos within 6–88% across (about 65–950 px) and 13–74% down (about 250–1420 px).
- In the lower half, also stay out of the right 15%, where the button column runs.
- Captions sit at the bottom edge of that box (about a quarter of the height up from the bottom); the opening headline goes in the centre or the upper third ([[on-screen-text-hooks]]).
- Backgrounds and decoration can fill the frame; only information has to stay inside.
- Faces too: keep them in the upper middle so the caption block doesn't cover the chin and mouth.

## Horizontal video
- For horizontal video (YouTube long-form, Bilibili) use the old TV rule: text within the central 80% (10% clear on each side), important action within the central 90%.
- On Bilibili, bullet comments mostly stream across the upper part of the picture; don't put key text only along the top edge.
- The player's progress bar and controls cover the bottom, so keep the lowest 10% free of anything essential.

## Common mistakes
- Captions hugging the very bottom, under the username and caption.
- Labels in the top-right or bottom-right corner, half hidden by buttons.
- A horizontal video cropped straight to vertical, pushing text off the edges.
- Only ever judging the frame in the editor, never picturing what the phone puts on top.

## In 开拍
- On vertical video use `caption_pos: "lower"` (26% up from the bottom, about 500 px, clear of the bottom UI); the default `"bottom"` (10% up) gets covered on vertical apps; use `"middle"` for big word-by-word captions.
- Segment text with `text_style: "caption"` also sits 10% up from the bottom, so don't put key information there on vertical; `"label"` sits top-left about 6% down, into the tab bar. On vertical, use a text overlay with coordinates instead (`x` and `y` place the text's centre), e.g. `{"kind": "text", "style": "label", "x": 0.3, "y": 0.16}`.
- A text overlay's `pos` (`top`, `top-right`, `bottom`...) keeps only a 4–5% margin, which lands in covered areas on vertical; use `x` and `y` there too.
- Segment text with `text_style: "title"` sits dead centre and is safe.
- Remotion's `lower-third` name strap sits about 24% up from the bottom on vertical video, right at the edge of the bottom interface and on top of `lower` captions: render a frame with `remotion_still` first, and if it clashes, use a text overlay placed higher ([[lower-thirds]]).
- When reviewing the preview, picture the bottom quarter and a strip on the right as covered before you judge it. Sizes and hierarchy: [[typography-hierarchy]]; caption looks: [[caption-styles]].
