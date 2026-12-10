---
id: on-screen-text-hooks
title: 开头大字
title_en: Opening text hooks
topic: text
tags: [开头, 大字, 钩子]
sources: [Liamrjohnston/hook-master-skill, vyralcontent/content-skills, Jakeschincariol/instagram-agent-skill, rediumvex/viral-hooks-skill]
---
开头大字是第一帧上那行说出承诺的字。很多人静音刷，或者在开口之前就决定走不走，所以这行字要能独自撑起钩子。它和画面、口播一起开口（见 [[hook-first-3-seconds]]），但干的活不一样：口播负责说，大字负责让人一眼看懂。

## 什么时候用
- 几乎所有短视频都用：不露脸、照片成片、带货、口播。
- 画面本身一看就懂、加字反而乱的时候（解压、ASMR），只放一个很短的标签或者不放。

## 怎么写
1. **短**：中文 4~10 字，英文 3~7 个词，最多两行，只说一件事。
2. **从第一帧就在**：不要等 1 秒再淡入；至少留到口播钩子说完（2~3 秒），也可以一直留着当标题。
3. **是口播的提炼，不是复读**：去掉动词和虚词，只留数字和反差。
4. **补上缺口的另一半**：口播说事，大字给一个数字（「第 41 天」）、一个人群（「租房党」）或者一个范围（「新手别买」）。
5. **关键词放最前面**：前两个字就得有用。
6. **放在中间或上三分之一**，在安全区里（见 [[safe-zones]]），白色粗体加描边或者底框，对比要足。
7. **两头测试**：关掉声音，只看画面和大字，钩子成立吗？闭上眼只听口播，也成立吗？

## 例子
| 口播 | 大字 |
|---|---|
| 「这门课我花了 400 块，一点用都没有。」 | 「400 块，白花」 |
| 「同一家连锁店，隔三分钟路，价格不一样。」 | 「同一家店 差 3 块」 |
| 「你的绿萝不是渴死的，是淹死的。」 | 「绿萝是淹死的」 |
| 「这是我练倒立的第 41 天。」 | 「第 41 天」 |
| 「租房的人，入住前先拍这三张照片。」 | 「租房党 先拍这 3 张」 |

更多句式见 [[hook-formulas]]。

## 常见错误
- 一整句话 20 多个字，没人读得完。
- 和口播一字不差。
- 字太小，或者 1 秒后才淡入。
- 放在底部，被平台界面盖住；或者压在人脸上。
- 满屏表情符号、三四种颜色，看不出重点。

## 在开拍里
- 最简单：第一个片段的 `text` 配 `text_style: "title"`，字高约为画面短边的 10%，在正中弹出（220 毫秒从 70% 放大到 100%）。
- 想放在上三分之一：用文字叠加层，`{"kind": "text", "text": "第 41 天", "style": "title", "x": 0.5, "y": 0.3, "start": 0, "dur": 3, "fade": 0.1}`。`fade` 调小，第一帧就看得清。要换行用 `\n`，两行尽量一样长。
- 想和白色字幕区分开，给这个叠加层加 `"color": "#FFE500"`。
- 想要更有设计感的开场：Remotion 的 `title` 模板做叠加层（`props` 里 `background: "transparent"`，标题不超过约 12 个汉字），先用 `remotion_still` 看一帧；字一个个出来的效果见 [[kinetic-typography]]。
- 字幕用 `caption_pos: "lower"`，别和开头大字挤在一起；大字的字号和层级见 [[typography-hierarchy]]，封面上的字见 [[title-and-cover-copy]]。

<!-- en -->
An opening text hook is the line of big text on the first frame that states the promise. Many people scroll muted, or decide before anyone speaks, so this line has to carry the hook on its own. It opens together with the picture and the voice ([[hook-first-3-seconds]]) but does a different job: the voice tells, the text makes it readable at a glance.

## When to use it
- On almost every short: faceless videos, photo slideshows, product videos, talking heads.
- When the picture explains itself and text would only clutter it (satisfying clips, ASMR), use a very short label or none.

## How to write it
1. **Short**: 3–7 words, two lines at most, one idea.
2. **There from frame one**: no fading in after a second. Keep it at least until the spoken hook ends (2–3 s); it can stay on as a header.
3. **Distil the spoken line, don't repeat it**: drop verbs and filler words, keep the number and the contrast.
4. **Carry the other half of the gap**: the voice tells the story, the text adds a number ("Day 41"), an audience ("Renters") or a boundary ("Beginners: skip it").
5. **Key word first**: the first word or two must earn their place.
6. **Centre or upper third**, inside the safe zone ([[safe-zones]]), white bold with an outline or a box, high contrast.
7. **Test both ways**: muted, with only picture and text, does the hook work? Eyes closed, with only the voice, does it work too?

## Examples
| Spoken | On screen |
|---|---|
| "I spent $400 on this course and it was useless." | "$400. Wasted." |
| "Same chain, two stores three minutes apart, different prices." | "Same chain, 3 min apart" |
| "Your pothos isn't thirsty. It's drowning." | "Overwatering kills it" |
| "This is day 41 of learning a handstand." | "Day 41" |
| "Renters: take these three photos before you move in." | "Renters: 3 photos first" |

More lines in [[hook-formulas]].

## Common mistakes
- A full sentence of 15+ words that nobody finishes reading.
- Text identical to the voice-over.
- Text too small, or fading in after a second.
- Text at the bottom under the platform's interface, or over someone's face.
- A screen full of emoji and three or four colours with no clear focus.

## In 开拍
- Simplest: the first segment's `text` with `text_style: "title"`: letters about 10% of the frame's short side, popping in at the centre (scaling from 70% to 100% in 220 ms).
- For the upper third, use a text overlay: `{"kind": "text", "text": "Day 41", "style": "title", "x": 0.5, "y": 0.3, "start": 0, "dur": 3, "fade": 0.1}`. Keep `fade` small so it reads from the first frame. Break lines with `\n` and keep the two lines about equal.
- To set it apart from white captions, give the overlay `"color": "#FFE500"`.
- For a more designed opening, use Remotion's `title` template as an overlay (`background: "transparent"` in its `props`, a title of up to about 24 letters) and check one frame with `remotion_still` first; letters arriving one by one are covered in [[kinetic-typography]].
- Put captions at `caption_pos: "lower"` so they don't crowd the opening text; sizes and hierarchy are in [[typography-hierarchy]], cover text in [[title-and-cover-copy]].
