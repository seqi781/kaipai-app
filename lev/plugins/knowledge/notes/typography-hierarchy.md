---
id: typography-hierarchy
title: 文字层级
title_en: Type hierarchy
topic: text
tags: [排版, 字号, 对比度]
sources: [Vincentwei1021/video-talkcraft, OpenMontageInc/OpenMontage, bangtutorial/bang-motion]
---
文字层级就是用字号、字重、颜色和位置告诉观众先看哪个、再看哪个。视频里的字只停几秒，观众没时间自己理顺：哪个是标题、哪个是说明、哪个是字幕，必须一眼分得出来。

## 规矩
- **一屏最多三级**：主标题、标签或副标题、字幕或正文。一屏只有一个主角。
- **主次拉开**：主标题至少是正文的 1.5 倍，最好 2 倍。大小差不多的两行字，观众不知道先读哪个。
- **两种字重就够**：常规和粗。全大写加最粗的字重只留给全片一个强调时刻，其余用正常大小写；中文不要把字距调紧。
- **对比度**：文字和背景的对比至少 4.5:1，7:1 更稳。字压在视频上一定要加帮助：2~4 px 描边、70%~80% 不透明的底框，或者一层压暗（30% 的黑不够，至少 50%）。白字底下的背景要足够暗。
- **行数**：字幕最多两行，画面上的说明文字最多三行；一屏的说明文字 12 字以内，数字不超过三个。
- **全片统一**：同一级的字，字号、字重、颜色、位置全片不变。
- **对齐**：竖屏的短句居中；清单和数据块左对齐，方便扫读。

## 参考字号（经验值）
横屏 1920×1080 时：主标题约 128 px，大标题 88，标题 64，副标题 48，正文和字幕约 44，注释 32，最小 24。竖屏 1080×1920 的观众离屏幕更近，同样的视觉分量字号可以按短边算，再整体放大一点。任何字在手机上都不要小于约 28 px（按 1080 宽算）。

标题越长字越小，按字数定：6 字以内约 120 px；7~10 字约 96；两行、每行 8 字以内约 84；9~12 字约 72；三行约 64；一行不超过 14 字。放不下时的顺序：**先删字，再分行，最后才缩小**。

## 常见错误
- 所有字一样大，没有主次。
- 开头大标题和大号字幕同时出现，两个都在抢。
- 一屏用三种字体、五种颜色。
- 细字压在亮的视频上，看不清。
- 每个场景的标题位置都不一样，眼睛要重新找。

## 在开拍里
开拍里的字号都按画面短边的比例算，1080 的画面上：
| 用在哪 | 比例 | 约多大 |
|---|---|---|
| 片段 `text_style: "title"` | 10% | 108 px |
| 片段 `"caption"` | 5.8% | 63 px |
| 片段 `"label"`（带底框） | 4.5% | 49 px |
| 文字叠加层 `style: "plain"` | 5% | 54 px |
| 字幕 plain / box / karaoke、typewriter（`m`） | 5.8% / 5.5% / 6.6% | 63 / 59 / 71 px |

字幕的 `caption_size` 再乘 0.8（s）、1.35（l）或 1.7（xl）。
- 标题和字幕同时在画面上时，字幕用 `m`，标题才压得住；想用 `l`、`xl` 的大字幕，就等开头大字消失再出（见 [[on-screen-text-hooks]]）。
- 一条片子定好三级：标题用 `title`，标签用 `label`，其余交给字幕，不要再加第四种。
- Remotion 模板自带主副标题的层级，全片用同一个主题，字体和颜色就统一了（见 [[remotion-templates-and-themes]]）。字体本身见 [[fonts-for-video]]，字幕样式见 [[caption-styles]]，字放在哪见 [[safe-zones]]，留多久见 [[text-timing-readability]]。

<!-- en -->
Type hierarchy uses size, weight, colour and position to tell viewers what to read first and what next. Text on video stays for seconds, so viewers have no time to sort it out themselves: which line is the title, which a note, which the caption has to be obvious at a glance.

## Rules
- **Three levels per screen at most**: title, label or subtitle, caption or body. One hero per screen.
- **Make the gap big**: the title should be at least 1.5 times the body size, ideally twice. Two lines of similar size leave viewers unsure which to read first.
- **Two weights are enough**: regular and bold. Save ALL CAPS in the heaviest weight for one emphasis moment per video and use sentence case elsewhere; don't tighten letter spacing on Chinese text.
- **Contrast**: at least 4.5:1 between text and background, 7:1 to be safe. Text over video always needs help: a 2–4 px outline, a box at 70–80% opacity, or a darkening scrim (30% black isn't enough; use at least 50%). Keep the background under white text dark enough.
- **Line counts**: captions two lines at most, other on-screen text three; about 8 words of explanatory text per screen and no more than three numbers.
- **Consistency**: the same level keeps the same size, weight, colour and position through the whole video.
- **Alignment**: centre short lines on vertical video; left-align lists and data blocks so they scan easily.

## Reference sizes (rules of thumb)
On a 1920×1080 horizontal frame: hero title about 128 px, display 88, headline 64, subtitle 48, body and captions about 44, notes 32, smallest 24. Vertical 1080×1920 viewers hold the screen closer; work from the short side and go a little larger for the same visual weight. Nothing should be smaller than about 28 px at 1080 wide on a phone.

Longer titles need smaller type, so size by length: a word or two, about 120 px; a short phrase, 96; two short lines, 84; a long single line, 72; three lines, 64. When it doesn't fit, in this order: **cut words, then split lines, and only then shrink**.

## Common mistakes
- Everything the same size, with no lead.
- A big opening title and big captions on screen at once, fighting each other.
- Three fonts and five colours on one screen.
- Thin type over bright footage.
- A title that moves to a new spot in every scene, so the eye has to hunt for it.

## In 开拍
Text sizes in 开拍 are shares of the frame's short side; on a 1080 frame:
| Where | Share | About |
|---|---|---|
| Segment `text_style: "title"` | 10% | 108 px |
| Segment `"caption"` | 5.8% | 63 px |
| Segment `"label"` (boxed) | 4.5% | 49 px |
| Text overlay `style: "plain"` | 5% | 54 px |
| Captions plain / box / karaoke and typewriter (`m`) | 5.8% / 5.5% / 6.6% | 63 / 59 / 71 px |

`caption_size` then multiplies captions by 0.8 (`s`), 1.35 (`l`) or 1.7 (`xl`).
- When a title and captions share the screen, keep captions at `m` so the title still leads; if you want big `l` or `xl` captions, start them after the opening text has gone ([[on-screen-text-hooks]]).
- Fix three levels per video: `title` for titles, `label` for tags, captions for the rest. Don't add a fourth.
- Remotion templates carry their own title/subtitle hierarchy; one theme for the whole video keeps fonts and colours consistent ([[remotion-templates-and-themes]]). Fonts themselves: [[fonts-for-video]]; caption looks: [[caption-styles]]; placement: [[safe-zones]]; how long text stays: [[text-timing-readability]].
