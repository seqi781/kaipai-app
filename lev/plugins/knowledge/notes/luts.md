---
id: luts
title: LUT 查色表
title_en: LUTs
topic: color
tags: [LUT, 调色, 胶片]
sources: [YahiaAngelo/Film-Luts]
---
LUT（查色表）是一张「输入颜色 → 输出颜色」的对照表。3D LUT 是一个颜色立方体：每条边取 N 个点（Film-Luts 里是 13 个，专业软件常用 33 个），一共 N³ 个对照点，中间的颜色按附近的点插值。最常见的格式是 .cube：一个文本文件，开头写 `LUT_3D_SIZE 13`，下面是 N³ 行 RGB 数值。

## 两种 LUT，别用错
- **技术 LUT**：把某台相机的 log 画面转成正常画面。用在普通视频上会一片灰或过曝。
- **风格 LUT**：做一个 look，比如胶片模拟。手机拍的、AI 生成的视频都是普通的 Rec.709 画面，用为它做的风格 LUT。
- LUT 是调色流程里的「风格」一步：先校色，再套 LUT（见 [[color-grading-basics]]）。

## 免费的胶片 LUT：Film-Luts
GitHub 上的 YahiaAngelo/Film-Luts，整理自 G'MIC 的胶片模拟：296 个 .cube，全是 13³，输入范围 0~1，给普通视频用。仓库是 MIT 许可，但说明里写明维护者不主张所有权，胶片名字和效果可能涉及原厂的版权、商标。用的时候注明出处，商业项目别把胶片品牌名写进宣传语。

| 文件夹 | 是什么 | 先试这几个（按文件实测） |
|---|---|---|
| `negative_new` | 现代彩色负片 | `kodak_portra_400`：人像，柔和暖肤色，中灰从 0.50 提到约 0.62，整体变亮；`fuji_400h`：清淡、略暖 |
| `negative_color` | 彩色负片 | `kodak_ektar_100`：风景，鲜艳，中灰基本不变；`lomography_redscale_100`：通红的实验味 |
| `colorslide` | 反转片 | `fuji_velvia_50`：最饱和，中间调变暗（风景、花）；`fuji_astia_100f`：柔和人像；`kodak_kodachrome_64`：复古鲜艳 |
| `print` | 电影拷贝片 | `kodak_2383_constlmap`：影院放映味，黑位很深；`cuspclip` 版更饱和 |
| `bw` | 黑白 | `kodak_tri-x_400`：颗粒感纪实；`fuji_neopan_acros_100`：细腻 |
| `fujixtransiii` | 富士相机胶片模拟 | `fuji_xtrans_iii_classic_chrome`：低饱和纪实，人文街拍 |
| `instant_consumer`、`instant_pro` | 拍立得 | 怀旧，偏色重 |
| `negative_old` | 老负片 | 年代感 |
很多文件有 `_+`、`_++`、`_-` 三个变体：`+` 越多黑位越抬（Portra 400 的黑位从 0.034 到 0.066 再到 0.095，越来越「哑光」），`-` 更深。开拍里 LUT 不能调强度，想淡一点、浓一点就换变体。

## 在开拍里
1. 用 Bash 把文件拷进项目的 `media/`：`mkdir -p media/luts && cp ~/lev/knowledge/sources/YahiaAngelo__Film-Luts/luts/negative_new/kodak_portra_400.cube media/luts/`。这台电脑上没有这个文件夹时，用 `web_download` 下载 GitHub 仓库 `luts/` 里那个文件的原始地址（MIT，注明出处）。
2. 写进剪辑单：整条 `"look": "media/luts/kodak_portra_400.cube"`，或者写在某一段上（盖过整条的）。路径必须在 `media/` 里，否则报错「is not a .cube file in media/」。
3. 想对比几张 LUT，先用 Bash 跑 ffmpeg 出几张静帧（`-vf lut3d=file=…`）看，再定。
4. 看小样：亮的素材套 Portra 会更亮，检查高光有没有爆；Velvia 会让暗部更暗。
5. 整条的 LUT 也会给动效片段调色；不想让片头卡变色，就把 look 写在素材段上（见 [[color-continuity]]）。
6. 开拍只认 .cube；.3dl、Hald 图片之类要先转成 .cube。

## 常见错误
- 把 log 转换 LUT 套在手机视频上。
- 每段一张不同的 LUT。
- 没校色就套，偏色被放大。
- 只看 LUT 的名字选：先出静帧对比。
- 下载来路不明、不写许可的 LUT 用在商业项目里。

更多胶片风格见 [[film-looks]] 和 [[film-styles-library]]。

<!-- en -->
A LUT (look-up table) is a table of "input colour → output colour". A 3D LUT is a colour cube sampled at N points per side (13 in Film-Luts, 33 is common in pro tools), N³ entries in all, with the colours in between interpolated from their neighbours. The most common format is .cube: a text file that starts with `LUT_3D_SIZE 13` followed by N³ lines of RGB values.

## Two kinds of LUT: don't mix them up
- **Technical LUTs** convert a camera's log footage into normal-looking video. On ordinary footage they look flat or blown out.
- **Creative LUTs** make a look, such as a film emulation. Phone footage and AI-generated video are ordinary Rec.709 pictures: use creative LUTs built for that.
- A LUT is the "look" step of grading: correct first, then apply the LUT (see [[color-grading-basics]]).

## Free film LUTs: Film-Luts
YahiaAngelo/Film-Luts on GitHub collects G'MIC's film emulations: 296 .cube files, all 13³, input range 0–1, meant for normal footage. The repository is MIT-licensed, but its README says the maintainer claims no ownership and that the looks and film names may be subject to their makers' copyrights and trademarks. Credit the source when you use one, and keep film brand names out of commercial marketing copy.

| Folder | What it is | Try these first (measured from the files) |
|---|---|---|
| `negative_new` | modern colour negative | `kodak_portra_400`: portraits, soft warm skin, mid-grey lifted from 0.50 to about 0.62, brighter overall; `fuji_400h`: light and slightly warm |
| `negative_color` | colour negative | `kodak_ektar_100`: landscapes, vivid, mid-grey barely moves; `lomography_redscale_100`: a deep-red experiment |
| `colorslide` | slide film | `fuji_velvia_50`: the most saturated, darker mids (landscapes, flowers); `fuji_astia_100f`: soft portraits; `kodak_kodachrome_64`: vivid retro |
| `print` | cinema print stock | `kodak_2383_constlmap`: the movie-theatre look with deep blacks; the `cuspclip` version is more saturated |
| `bw` | black and white | `kodak_tri-x_400`: gritty documentary; `fuji_neopan_acros_100`: fine and smooth |
| `fujixtransiii` | Fujifilm camera simulations | `fuji_xtrans_iii_classic_chrome`: muted documentary colour for street and culture |
| `instant_consumer`, `instant_pro` | instant film | nostalgic, strong colour casts |
| `negative_old` | old negative stocks | a sense of period |
Many files come in `_+`, `_++` and `_-` variants: each `+` lifts the blacks further (Portra 400's black point goes 0.034 → 0.066 → 0.095, increasingly matte), `-` goes deeper. 开拍 can't set a LUT's strength, so pick a variant to go lighter or heavier.

## In 开拍
1. Copy the file into the project's `media/` with Bash: `mkdir -p media/luts && cp ~/lev/knowledge/sources/YahiaAngelo__Film-Luts/luts/negative_new/kodak_portra_400.cube media/luts/`. If that folder isn't on this computer, `web_download` the raw file from the repository's `luts/` folder on GitHub (MIT; credit it).
2. Put it in the cut: `"look": "media/luts/kodak_portra_400.cube"` for the whole cut, or on one segment (overriding the cut's). The path must be inside `media/`, otherwise the check fails with "is not a .cube file in media/".
3. To compare several LUTs, render a few stills with ffmpeg through Bash (`-vf lut3d=file=…`) and decide from those.
4. Watch the preview: bright footage gets brighter under Portra, so check the highlights; Velvia darkens the shadows.
5. A cut-wide LUT also grades motion segments; to keep a title card's colours, put the look on the footage segments (see [[color-continuity]]).
6. 开拍 reads only .cube; convert .3dl, Hald images and other formats to .cube first.

## Common mistakes
- A log-conversion LUT on phone footage.
- A different LUT on every segment.
- Applying a LUT before correcting, so casts get amplified.
- Choosing by name alone: compare stills first.
- Using LUTs of unknown origin with no licence in commercial work.

More film looks: [[film-looks]] and [[film-styles-library]].
