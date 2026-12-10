---
id: caption-styles
title: 字幕样式
title_en: Caption styles
topic: text
tags: [字幕, 样式, 可读性]
sources: [OpenMontageInc/OpenMontage, Vincentwei1021/video-talkcraft, vyralcontent/content-skills]
---
字幕样式就是字幕长什么样：描边还是底框，逐词亮起还是一个个蹦出来，多大、放在哪。很多人静音刷视频，字幕是他们唯一听到的「声音」，所以它是设计的一部分，不是最后随手加上的东西。字幕要烧进画面，不要指望平台的自动字幕：那个可以被关掉，会听错，样式和位置也由不得你。

## 几种样式，各适合什么
| 样式 | 样子 | 适合 |
|---|---|---|
| 白字黑描边 | 最干净、最通用 | 大多数内容的默认选择 |
| 底框 | 白字压在半透明黑框上 | 背景很花、很亮（天空、雪地、闹市）时最稳 |
| 卡拉 OK | 整行显示，说到的词变色 | 竖屏口播、快节奏、带音乐的内容 |
| 打字机 | 词一个个在原位出现 | 讲解、悬疑、慢节奏的叙述 |
| 大字少词 | 一屏一到三个词，非常大 | 情绪高点、强调、能量型内容 |

经验上，TikTok、抖音的口播常见卡拉 OK 式，Reels 更偏干净的粗体字块（2026 年的情况）。

## 按调性定
- 热闹、带货：很粗的字重，弹出来，字号偏大。
- 企业、知识：中粗，淡入淡出，字号中等。
- 教程：打字机或者干净的白字，字号中等偏小，别挡操作画面。
- 故事、纪录：可以用衬线字体，慢慢淡入，字号偏小。

## 一屏放多少
- 每组字：高能量 2~3 个词，聊天式 3~5 个，平静的 4~6 个；中文大约 4~13 个字。
- 一次只出一组，最多两行，句末不加逗号句号。
- 重点词另换颜色或放大，一条视频最多三处左右，处处是重点就没有重点。
- 字幕绝不压在脸和嘴上。

## 常见错误
- 细字体、没描边，白字掉进白背景里。
- 一屏三行，或者一个视频里换好几种字幕样式。
- 每个词都高亮。
- 竖屏字幕贴着最底下，被平台界面盖住（见 [[safe-zones]]）。
- 字幕比声音慢半拍。

## 在开拍里
字幕是整条片子的设置，全片一种样式：
- `caption_style`：`"plain"` 白字黑边；`"box"` 白字加半透明黑框；`"karaoke"` 整行显示、说到的词变成黄色（#FFE500）；`"typewriter"` 词一个个出现。都是粗体、系统字体（字体见 [[fonts-for-video]]）。
- `caption_size`：`s`、`m`、`l`、`xl` 分别是 0.8、1、1.35、1.7 倍。在 1080 宽的竖屏上，plain 的 m 约 63 px；karaoke 的 m 约 71 px、l 约 96 px、xl 约 121 px。
- `caption_pos`：`"bottom"` 离底边 10%，`"lower"` 离底边 26%，`"middle"` 居中。
- `captions: "auto"` 自动断行：竖屏和方屏一行最多 13 个汉字，横屏 20 个；字越大一行越少（karaoke 的 l 约 9 个，xl 约 7 个）；英文字母大约按半个汉字算。

照这个选：
| 情况 | 设置 |
|---|---|
| 竖屏口播 | `karaoke` + `l` + `lower` |
| 横屏教程、访谈 | `plain` 或 `box` + `m` + `bottom` |
| 背景很花 | `box` |
| 一屏几个大字的强调型 | `karaoke` 或 `typewriter` + `xl` + `middle` |

- 开了字幕，就别再在片段上用 `text_style: "caption"` 放同样的话。
- 重点词弹一下：在那个词说出的时刻加一个文字叠加层（`style: "title"`，`color` 换一种颜色），全片两三处就够。
- 逐词亮起的时间怎么来见 [[word-by-word-captions]]，字号层级见 [[typography-hierarchy]]，字留多久见 [[text-timing-readability]]，双语见 [[bilingual-subtitles]]。

<!-- en -->
Caption style is how the subtitles look: outline or box, words lighting up or appearing one by one, how big, and where. Many people scroll muted, so captions are the only "sound" they get; they are part of the design, not something tacked on at the end. Burn captions into the picture rather than relying on platform auto-captions: those can be switched off, mishear words, and leave style and position out of your hands.

## The styles and what they suit
| Style | Look | Good for |
|---|---|---|
| White with black outline | The cleanest, most universal | The default for most content |
| Box | White text on a semi-transparent black box | Busy or bright backgrounds (sky, snow, street scenes) |
| Karaoke | The whole line shows; the spoken word changes colour | Vertical talking heads, fast pacing, music-backed content |
| Typewriter | Words appear one by one in place | Explainers, suspense, slow narration |
| Big and few | One to three words per screen, very large | Emotional peaks, emphasis, high-energy content |

As a rule of thumb, karaoke-style captions are common on TikTok talking heads, while Reels leans toward clean bold blocks (as of 2026).

## Match the tone
- Hype and selling: very heavy weight, popping in, large.
- Corporate and educational: medium-bold, fading in and out, medium size.
- Tutorials: typewriter or clean white text, medium to small, clear of the action being shown.
- Stories and documentary: a serif can work, slow fades, on the smaller side.

## How much per screen
- Per group: 2–3 words for high energy, 3–5 for conversation, 4–6 for calm delivery.
- One group on screen at a time, two lines at most, no full stop or comma at the end of a line.
- Change colour or size for key words, about three times per video at most; when everything is highlighted, nothing is.
- Captions never cover a face or a mouth.

## Common mistakes
- A thin font with no outline, so white text vanishes into a white background.
- Three-line captions, or several caption styles in one video.
- Highlighting every word.
- Vertical captions hugging the very bottom, under the platform's interface ([[safe-zones]]).
- Captions lagging half a beat behind the voice.

## In 开拍
Captions are a setting for the whole video, one style throughout:
- `caption_style`: `"plain"` white with a black outline; `"box"` white on a semi-transparent black box; `"karaoke"` the whole line shows and the spoken word turns yellow (#FFE500); `"typewriter"` words appear one by one. All bold, in the system font (fonts: [[fonts-for-video]]).
- `caption_size`: `s`, `m`, `l`, `xl` are 0.8, 1, 1.35 and 1.7 times. On a 1080-wide vertical frame, plain `m` is about 63 px; karaoke `m` about 71 px, `l` about 96 px, `xl` about 121 px.
- `caption_pos`: `"bottom"` 10% up from the bottom, `"lower"` 26% up, `"middle"` centred.
- `captions: "auto"` breaks lines by itself: at most 13 Chinese characters per line on vertical and square video, 20 on horizontal, and fewer as the size grows (karaoke `l` about 9, `xl` about 7); Latin letters count as roughly half a character each.

Pick like this:
| Situation | Settings |
|---|---|
| Vertical talking head | `karaoke` + `l` + `lower` |
| Horizontal tutorial or interview | `plain` or `box` + `m` + `bottom` |
| Busy background | `box` |
| A few huge words per screen for emphasis | `karaoke` or `typewriter` + `xl` + `middle` |

- With captions on, don't also put the same words on segments with `text_style: "caption"`.
- To pop a key word, add a text overlay at the moment it's said (`style: "title"`, a different `color`), two or three times per video at most.
- Where word timings come from: [[word-by-word-captions]]; sizes and hierarchy: [[typography-hierarchy]]; how long text stays: [[text-timing-readability]]; two languages: [[bilingual-subtitles]].
