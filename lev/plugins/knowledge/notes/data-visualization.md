---
id: data-visualization
title: 数据动画
title_en: Animated data
topic: motion
tags: [数据, 图表, 计数]
sources: [iart-ai/motion-skills, Tejashmakwana/motionmaxxing, haidrrrry/claude-remotion-skill, heygen-com/hyperframes]
---
数据动画把一个数字、一组对比变成观众一眼能记住的画面。它的任务不是「把表格搬上屏幕」，而是**每一拍只让观众记住一个数**，并让图形的样子替你讲结论：一路上台阶是增长，切开的一块是占比，你追我赶是排名。

## 什么时候用
- 话里有数字、而且这个数字就是论点：增长、对比、占比、排名、「快 3 倍」。
- 不用：数字不是重点、只是顺口一提；数据来源说不清；凑出来的数字。数据必须真实，并写出来源（见 [[specificity]]）。

## 按要说的话选图
| 要说的话 | 图 | 开拍模板 |
|---|---|---|
| 一个大数字 | 计数器 | `data-bars` 的 headline，或自己写 |
| 几样东西比大小 | 柱状图 | `data-bars`、`chart-3d`（bars） |
| 随时间变化 | 按年份的柱 + 顶部连线 | `data-bars` |
| 整体里的占比 | 环形图 | `chart-3d`（donut） |
| A 和 B 两样对比 | 对比卡 | `compare-card` |
| 排名变化 | 条形赛跑 | 自己写组件 |

## 节奏（30 fps）
- 图出来前先停 1~1.5 秒交代「这是什么」（标题、单位）。
- 每一行数据 0.3~0.6 秒（9~18 帧）；要强调的那一条多给 0.5~1 秒。
- 计数用减速（easeOutCubic），0.8~1.5 秒数到位，最后几帧慢下来让人读清；只显示取整后的值，数字用等宽，免得跳动。
- 全部到位后停 2~3 秒，观众才读得完（见 [[text-timing-readability]]）。
- 一次只出一组数据；两组要比，就分两拍。

## 看得懂
- 大数字占画面高度的 20%~30%，标题 7%~11%；单位紧跟数字。
- 一个高亮色给要说的那一条，其余用中性灰；彩虹色柱子等于没有重点。
- 柱子从 0 开始，别截断纵轴夸大差距；不要用 3D 饼图（会变形）。
- 颜色习惯：中国股市红涨绿跌，欧美相反；面向中文观众时「增长」用红不会错（见 [[color-psychology]]）。
- 来源写在底部小字：「数据来源：国家统计局，2025」。

## 例子（示例数据）
「三年销量翻了一倍多」：`data-bars`，items 为 2022 年 12、2023 年 19、2024 年 31，unit「万」，headline「+158%」，highlight「2024」，5.5 秒。旁白念到「翻了一倍多」时，最后一根柱子正好长完。讲解类视频里这样的数据卡怎么串进故事，见 [[explainer]]。

## 常见错误
- 一屏塞五六个数字，观众一个也记不住。
- 数字匀速跳、带一长串小数，读不清。
- 没停住就切走。
- 编数据或不写来源。
- 3D 图表角度太斜，读不出大小（见 [[depth-and-3d]]）。

## 在开拍里
- `data-bars`（4~6 秒）：`{"motion": {"plugin": "remotion", "template": "data-bars", "props": {"title": "年销量", "items": [{"label": "2022", "value": 12}, {"label": "2023", "value": 19}, {"label": "2024", "value": 31}], "unit": "万", "headline": "+158%", "highlight": "2024", "theme": "light"}}, "dur": 5.5}`。柱子从 12% 时长处开始依次长，headline 在 12%~62% 之间数到位，连线 72% 画完，剩下的时间停住读。
- headline 可以带前后缀（「¥12.8亿」「+42%」），里面的数字会数上去，小数位按你写的保留。
- `chart-3d`（5~8 秒）：kind 为 bars（≤10 根）或 donut（≤8 块，不给 unit 显示百分比，highlight 那块会被拉出来）。3D 渲染慢，先看三张 `remotion_still`。
- `compare-card`：left、right 各一个 {label, points}，verdict 原样显示。
- 模板和主题总览见 [[remotion-templates-and-themes]]；数据卡多用 light 主题。

<!-- en -->
Animated data turns a number or a comparison into a picture the viewer remembers at a glance. The job is not to put a spreadsheet on screen; it is to make **one number stick per beat**, and to let the shape of the chart carry the conclusion: a staircase is growth, a slice cut out is a share, a race is a ranking.

## When to use it
- When the script contains a number and that number is the point: growth, comparison, share, ranking, "3× faster".
- Not when the number is a passing remark, when the source is unclear, or when the figure is made up. Data must be real and its source shown (see [[specificity]]).

## Pick the chart by the message
| Message | Chart | 开拍 template |
|---|---|---|
| One big number | counter | `data-bars` headline, or your own |
| Several things compared | bars | `data-bars`, `chart-3d` (bars) |
| Change over time | bars by year with a line along the tops | `data-bars` |
| Share of a whole | donut | `chart-3d` (donut) |
| A versus B | comparison card | `compare-card` |
| Ranking changes | bar race | your own component |

## Pacing (30 fps)
- Hold 1–1.5 s before the chart moves, so the viewer knows what it is (title, unit).
- 0.3–0.6 s (9–18 frames) per data row; add 0.5–1 s for the one you highlight.
- Counters decelerate (easeOutCubic) and land in 0.8–1.5 s, slowing over the last frames so the value can be read; show rounded values in tabular figures so the digits don't jitter.
- Once everything is in, hold 2–3 s so it can be read (see [[text-timing-readability]]).
- One series at a time; to compare two, use two beats.

## Make it readable
- A hero number takes 20–30% of the frame height, the headline 7–11%; the unit sits right next to the number.
- One highlight colour for the bar that matters, neutral grey for the rest; rainbow bars mean no focus.
- Bars start at zero; don't crop the axis to exaggerate differences; no 3D pies (they distort).
- Colour conventions: Chinese markets show rising prices in red and falling in green, the reverse of the West; for Western audiences green means up (see [[color-psychology]]).
- Put the source in small type at the bottom: "Source: Eurostat, 2025".

## Example (illustrative data)
"Sales more than doubled in three years": `data-bars` with 2022 at 12, 2023 at 19, 2024 at 31, unit "k", headline "+158%", highlight "2024", 5.5 s. The last bar finishes growing just as the voice says "more than doubled". How data cards fit into a whole explainer: [[explainer]].

## Common mistakes
- Five or six numbers on one screen: none of them sticks.
- Counters ticking at constant speed with long decimals: unreadable.
- Cutting away before the final hold.
- Invented figures, or no source.
- 3D charts tilted so far the sizes can't be compared (see [[depth-and-3d]]).

## In 开拍
- `data-bars` (4–6 s): `{"motion": {"plugin": "remotion", "template": "data-bars", "props": {"title": "Units sold", "items": [{"label": "2022", "value": 12}, {"label": "2023", "value": 19}, {"label": "2024", "value": 31}], "unit": "k", "headline": "+158%", "highlight": "2024", "theme": "light"}}, "dur": 5.5}`. Bars start growing in turn at 12% of the length, the headline counts up between 12% and 62%, the line is drawn by 72%, and the rest is the hold.
- The headline may carry a prefix or suffix ("$12.8B", "+42%"); its number counts up, keeping the decimals you wrote.
- `chart-3d` (5–8 s): kind `bars` (up to 10) or `donut` (up to 8 pieces; without a unit it shows percentages; the highlight piece is pulled out). 3D renders slowly: look at three `remotion_still` frames first.
- `compare-card`: `left` and `right`, each {label, points}; `verdict` is shown exactly as given.
- All templates and themes: [[remotion-templates-and-themes]]; data cards usually look best in the light theme.
