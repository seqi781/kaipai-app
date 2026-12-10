---
id: fonts-for-video
title: 视频字体
title_en: Fonts for video
topic: text
tags: [字体, 授权, 排版]
sources: [OpenMontageInc/OpenMontage, bangtutorial/bang-motion, Vincentwei1021/video-talkcraft, nexu-io/openmotion]
---
视频里的字只停几秒、常常压在会动的画面上，所以字体先要好认，再谈好看。另一半是授权：商用视频里用了没授权的字体，是真的会收到律师函的。

## 什么字体好认
- 字幕和说明文字用无衬线（中文是黑体类），中等到粗的字重，字怀开阔。
- 衬线体、宋体只在大字号的标题上用，适合文艺、纪录的调子。
- 手写体、书法体只用在大标题上，绝不用来做字幕。
- 细字重压在视频上很难看清，至少用 Medium，字幕用 Bold。

## 授权（2026 年的情况，商用前再看一遍各字体的许可）
- **可以免费商用（SIL OFL 开源许可）**：思源黑体（Noto Sans CJK）、思源宋体（Noto Serif CJK）、霞鹜文楷、得意黑、站酷快乐体、站酷庆科黄油体、站酷小薇体、马善政毛笔、龙藏体、刘建毛草。英文：Inter、Montserrat、Bebas Neue、Archivo Black、Oswald、Poppins、Barlow Condensed、IBM Plex Sans、Playfair Display、EB Garamond、Space Mono、Atkinson Hyperlegible Next（为易读设计）。TikTok Sans 也已开源。
- **厂商自己的免费许可，要读条款**：阿里巴巴普惠体、HarmonyOS Sans、MiSans。通常允许免费商用，但有附加条件。
- **需要付费授权**：方正、汉仪的大部分字体。系统自带的微软雅黑、苹方只授权在系统里使用，拿来做商用视频有过纠纷，用户没有授权就别用在广告里。
- 不要从来路不明的「免费字体」网站下载。

## 怎么搭配
- 一条视频一到两个字体家族就够，给每个字体一个角色：标题用一个，字幕和说明用另一个。
- 最稳的做法：同一个家族的两种字重，比如思源黑体 Heavy 做标题、Regular 或 Bold 做字幕。
- 常见搭配：得意黑标题 + 思源黑体字幕（年轻、科技）；思源宋体标题 + 思源黑体字幕（纪录、人文）；霞鹜文楷（温和、文艺）。英文：Bebas Neue + Inter，Montserrat Bold + Lato，Playfair Display + Inter，Poppins Bold + Poppins Light。
- 中英混排：中文字体自带的英文常常偏弱，换一个字重和字高相近的英文字体，或者直接用自带英文还不错的思源黑体。

## 常见错误
- 手写体做字幕。
- 一条视频四五种字体。
- 商用广告里用了微软雅黑、方正、汉仪而没有授权。
- 字体缺字：生僻字、特殊符号变成方块或换成别的字体，出片前没检查。

## 在开拍里
- 字幕、片段文字和文字叠加层用的是系统字体，按开拍运行的电脑定：macOS 上是苹方，Windows 上是微软雅黑，Linux 上是思源黑体（Noto Sans CJK SC），都是粗体，不能按视频单独换。
- 所以在 macOS、Windows 上做商用视频时，告诉用户字幕用的是哪个系统字体，授权由他判断；Linux 上的思源黑体可以放心商用。
- Remotion 主题按顺序找字体：dark、tech、light 先用思源黑体（Noto Sans CJK SC 等），找不到才退到苹方、微软雅黑；paper 主题用思源宋体一类的衬线体。装了思源字体的电脑上出的就是开源字体。主题怎么选见 [[remotion-templates-and-themes]]。
- 需要品牌专用字体，先确认授权，再做成自定义 Remotion 模板（见 [[brand-kit]]）。动态文字对字体的要求见 [[kinetic-typography]]，字号和层级见 [[typography-hierarchy]]，字幕样式见 [[caption-styles]]。

<!-- en -->
Text in a video stays for seconds, often over moving footage, so a font has to be easy to read before it can be pretty. The other half is licensing: using an unlicensed font in a commercial video can bring a very real legal letter.

## What reads well
- Use sans-serifs for captions and body text, medium to heavy weights, with open shapes.
- Keep serifs (and Chinese Song styles) for large titles in literary or documentary pieces.
- Use script and brush fonts only for big titles, never for captions.
- Thin weights over video are hard to read: Medium at least, Bold for captions.

## Licensing (as of 2026; recheck each font's licence before commercial use)
- **Free for commercial use (SIL Open Font License)**: Inter, Montserrat, Bebas Neue, Archivo Black, Oswald, Poppins, Barlow Condensed, IBM Plex Sans, Playfair Display, EB Garamond, Space Mono, Atkinson Hyperlegible Next (designed for legibility). Chinese: Source Han Sans / Noto Sans CJK, Source Han Serif / Noto Serif CJK, LXGW WenKai, Smiley Sans, the ZCOOL fonts (KuaiLe, QingKe HuangYou, XiaoWei), Ma Shan Zheng, Long Cang, Liu Jian Mao Cao. TikTok Sans has also been open-sourced.
- **Free under the vendor's own licence, read the terms**: Alibaba PuHuiTi, HarmonyOS Sans, MiSans. Usually free for commercial use, with conditions.
- **Paid licence needed**: most Founder and Hanyi fonts. System fonts such as Microsoft YaHei and PingFang are licensed for use within the operating system, and using them in commercial videos has led to disputes; without a licence, keep them out of ads.
- Don't download from random "free font" sites.

## Pairing
- One or two families per video is plenty. Give each a role: one for titles, one for captions and body.
- The safest choice is two weights of one family, e.g. Inter Black for titles and Inter Bold for captions.
- Proven pairs: Bebas Neue + Inter, Montserrat Bold + Lato, Playfair Display + Inter, Poppins Bold + Poppins Light. In Chinese, Smiley Sans titles with Source Han Sans captions feel young and techy; Source Han Serif titles with Source Han Sans captions suit documentary; LXGW WenKai is warm and literary.
- Mixed Chinese and English: the Latin letters inside Chinese fonts are often weak; pair them with a Latin font of similar weight and height, or use Source Han Sans, whose Latin is decent.

## Common mistakes
- Script fonts for captions.
- Four or five fonts in one video.
- Microsoft YaHei, Founder or Hanyi fonts in a commercial ad without a licence.
- Missing glyphs: rare characters or symbols turning into boxes or falling back to another font, unchecked before export.

## In 开拍
- Captions, segment text and text overlays use the system font of the computer running 开拍: PingFang on macOS, Microsoft YaHei on Windows, Noto Sans CJK SC (Source Han Sans) on Linux, always bold. It can't be changed per video.
- So for commercial videos made on macOS or Windows, tell the user which system font the captions use and let them judge the licence; Noto Sans CJK on Linux is safe for commercial use.
- Remotion themes look for fonts in order: dark, tech and light try Noto Sans CJK SC and Source Han Sans first and only fall back to PingFang or Microsoft YaHei; the paper theme uses a serif such as Noto Serif CJK. On a computer with the Noto fonts installed, the result uses open-source fonts. Choosing a theme: [[remotion-templates-and-themes]].
- For a brand typeface, confirm the licence first, then build it into a custom Remotion template ([[brand-kit]]). What animated text needs from a font: [[kinetic-typography]]; sizes and hierarchy: [[typography-hierarchy]]; caption looks: [[caption-styles]].
