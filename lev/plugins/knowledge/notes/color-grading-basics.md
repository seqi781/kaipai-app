---
id: color-grading-basics
title: 调色基础
title_en: Color grading basics
topic: color
tags: [调色, 白平衡, 饱和度]
sources: [sarpstar/cinecode, Moh4696/cinematic-skill, dacnay816y62-hub/cinema-dna-21x9x3]
---
调色分两步：先**校色**（让画面「对」：曝光合适、白的是白的、镜头之间一致），再**调风格**（让画面「有感觉」：一个统一的 look）。顺序反了，风格会把问题放大。

- **一级调色**：改整个画面：暗部、中间调、亮部，白平衡，饱和度。
- **二级调色**：只改一部分：某个颜色范围（肤色、天空、草地）或某块区域。

## 顺序和分寸
| 步骤 | 看什么 | 经验值 |
|---|---|---|
| 1. 曝光 | 人脸亮不亮，高光有没有爆 | 人脸亮部约在亮度的 55%~70%，肤色深的低一些；高光留在 95% 以下 |
| 2. 白平衡 | 白墙、白纸、灰色东西是不是中性 | 人物、美食略暖；科技、夜景、冷清略冷 |
| 3. 对比 | 一条轻微的 S 形曲线 | 胶片感把黑位抬起 3%~5%，不压成死黑 |
| 4. 饱和度 | 颜色鲜不鲜 | 社交平台 +5%~15% 就够；超过 +30% 容易出色块，压缩后更明显 |
| 5. 统一镜头 | 相邻镜头的亮度和色温 | 见 [[color-continuity]] |
| 6. 风格 | 一个 look 或一张查色表 | 见 [[luts]]、[[film-looks]] |
| 7. 二级 | 肤色、天空 | 不管风格多重，肤色要像健康的皮肤 |
拍摄或生成时把光打对，比事后调省事得多（见 [[lighting-basics]]）。

## 开拍的 look
| look | 实际效果 | 适合 |
|---|---|---|
| `none` | 不调 | 已经调好的素材 |
| `warm` | 暗部、中间调、高光都偏红黄一点，饱和度 +8% | 人物、美食、生活、黄昏 |
| `cool` | 整体偏蓝，饱和度 +2% | 科技、夜景、冷静、冬天 |
| `vivid` | 饱和度 +30%，对比 +6% | 风景、产品；人脸容易发橙 |
| `film` | 黑位抬到 5%、白位压到 95%、中间调略暗；阴影偏青、高光偏暖；饱和度 −12%，对比 +5% | 叙事、旅行、情绪；温和的青橙电影感（见 [[teal-and-orange]]） |
| `bw` | 去色，对比 +12% | 纪实、回忆、严肃 |
| `vintage` | 复古曲线，饱和度 −15% | 怀旧、老照片 |
| `media/<文件>.cube` | 查色表 | 具体的胶片味 |

## 常见错误
- 没校色就上风格。
- 饱和度推太高，人脸发橙、天空出色块。
- 黑位压死，手机上暗部一片黑。
- 每段一个 look，片子像拼起来的。
- 只在夜里调亮的电脑屏幕上看：最后要在手机上看一遍。

## 在开拍里
- 整条片子统一：剪辑单顶层写 `"look": "film"`。只改某一段：在那一段写 `"look"`，它盖过整条的。
- 注意三点：
  1. 段上写 `"look": "none"` 不能取消整条的 look，会退回整条片子的 look。想让某几段不调色，就别写整条的，只写在要调的那些段上。
  2. 整条的 look 也会给动效片段（片头卡、数据卡）调色；叠加层和文字不受影响。想让动效保持主题原色，就把 look 写在素材段上。
  3. look 在段上文字之前作用，所以文字颜色不会被改。
- 剪辑单没有曝光、白平衡滑杆。个别素材太暗、偏色，用 Bash 里的 ffmpeg（`eq`、`colorbalance`、`colortemperature` 滤镜）先修好另存进 `media/`，再进剪辑单。
- AI 生成的镜头：在提示词里写清光线和色温重新生成，比事后重调好；720p 的生成视频经不起大幅调色，会出色带。

<!-- en -->
Grading happens in two steps: first **correct** (make the picture right: sensible exposure, whites that are white, shots that match), then **grade** (give it a feeling: one consistent look). Do it the other way round and the look magnifies every problem.

- **Primary** adjustments change the whole frame: shadows, midtones, highlights, white balance, saturation.
- **Secondary** adjustments change only part of it: a colour range (skin, sky, grass) or an area.

## Order and amounts
| Step | What to look at | Rule of thumb |
|---|---|---|
| 1. Exposure | Is the face bright enough, are highlights clipping? | lit side of a face around 55–70% brightness, lower for darker skin; highlights below 95% |
| 2. White balance | Are white walls, paper and grey things neutral? | people and food slightly warm; tech, night and loneliness slightly cool |
| 3. Contrast | a gentle S-curve | for a film feel lift the blacks 3–5%; don't crush to pure black |
| 4. Saturation | how rich the colours are | +5–15% is plenty for social; beyond +30% colours band, worse after compression |
| 5. Match shots | brightness and temperature of neighbouring shots | see [[color-continuity]] |
| 6. Look | one look or one LUT | see [[luts]], [[film-looks]] |
| 7. Secondaries | skin, sky | however strong the look, skin should look like healthy skin |
Getting the light right when shooting or generating saves far more effort than fixing it later (see [[lighting-basics]]).

## 开拍's looks
| look | What it actually does | Fits |
|---|---|---|
| `none` | nothing | footage that is already graded |
| `warm` | shadows, mids and highlights nudged red-yellow, saturation +8% | people, food, lifestyle, golden hour |
| `cool` | bluer overall, saturation +2% | tech, night, calm, winter |
| `vivid` | saturation +30%, contrast +6% | landscapes, products; faces turn orange easily |
| `film` | blacks lifted to 5%, whites pulled to 95%, mids slightly darker; teal shadows, warm highlights; saturation −12%, contrast +5% | stories, travel, mood; a gentle teal-and-orange film look (see [[teal-and-orange]]) |
| `bw` | desaturated, contrast +12% | documentary, memories, serious topics |
| `vintage` | a vintage curve, saturation −15% | nostalgia, old photos |
| `media/<file>.cube` | a LUT | a specific film stock |

## Common mistakes
- Applying a look before correcting.
- Too much saturation: orange faces, banded skies.
- Crushed blacks: on a phone the shadows become a black hole.
- A different look on every segment: the video feels stitched together.
- Judging only on a bright laptop screen at night: always check on a phone last.

## In 开拍
- One look for the whole video: put `"look": "film"` at the top level of the cut. One segment only: put `"look"` on that segment; it overrides the cut's.
- Three things to know:
  1. `"look": "none"` on a segment doesn't cancel the cut's look; that segment falls back to the cut's look. To leave some segments ungraded, skip the cut-wide look and put it only on the segments you want graded.
  2. A cut-wide look also grades motion segments (title cards, data cards); overlays and text are untouched. To keep motion in its theme colours, put the look on the footage segments.
  3. The look is applied before a segment's text, so text colours are never changed.
- The cut has no exposure or white-balance sliders. For a clip that's too dark or off-colour, fix it first with ffmpeg through Bash (the `eq`, `colorbalance` or `colortemperature` filters), save the result in `media/`, then use it in the cut.
- AI-generated shots: describe light and colour temperature in the prompt and regenerate rather than grading hard later; 720p generated video doesn't survive heavy grading and shows banding.
