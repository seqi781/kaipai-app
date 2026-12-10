---
id: lower-thirds
title: 姓名条与信息条
title_en: Lower thirds
topic: text
tags: [姓名条, 信息条, 动效]
sources: [Vincentwei1021/video-talkcraft, OpenMontageInc/OpenMontage, nexu-io/openmotion]
---
姓名条和信息条是画面下方那条小字：这是谁（名字加身份）、这是哪儿（地点、时间）、这个数从哪来（数据加来源）。它不打断画面，就把「凭什么听他说」交代了，是最便宜的信任背书。

## 什么时候用
- 适合：采访、专家出镜、纪录、新闻式讲解；vlog 里的地点和时间；画面上要交代的一个数据。
- 不用：博主自己的账号每条都打名字（老观众都认识，系列第一集打一次就够）；每个镜头都换一条。

## 写什么
- 名字一行，8 字以内；身份一行，12 字以内，砍掉多余的头衔。名字的字大约是身份的两倍。
- 地点：「云南 · 沙溪古镇」，下面一行「早上 7:10」。
- 数据：数字加单位，下面一行写来源和时间，例如「日均 1200 单」「店铺后台，2026 年 11 月」。
- 名字和头衔一定找用户确认写法，不要猜。

## 时间和动作
- 人开口后 1~2 秒再出，让观众先看一眼脸；整条在 3~5 秒内，够把名字和身份读两遍；超过 8 秒就成了台标。
- 一个人在一条视频里只出一次，隔了很久再出场才再打。
- 出场分三步接力：色条先展开（约 0.3 秒），名字从左边揭开（色条走到七成就开始），身份晚约 0.15 秒跟上。同时出现的话层级就乱了。
- 退场倒着来：身份先收、名字再收、色条最后收，0.5 秒内收完；整体一起淡出会像素材放完了。
- 色条用饱和的品牌色，字要有阴影或底色，压在任何画面上都看得清。

## 放在哪
- 横屏：左下角，和标题安全区对齐（离边约 10%），在字幕区的上方，不要和居中的字幕挤在一起，字幕也不能盖住它。
- 竖屏：底部四分之一被平台界面盖着，姓名条要抬到从上往下 60%~70% 的位置，或者放到上方安全区（见 [[safe-zones]]）。
- 不压在嘴、手和正在演示的东西上。

## 常见错误
- 头衔一长串，两行都放不下。
- 人一出现就打，或者整段采访一直挂着。
- 每个人的样式都不一样。
- 竖屏放在最底下，被账号名盖住。
- 名字写错。

## 在开拍里
- 用 Remotion 的 `lower-third` 做叠加层：`{"kind": "motion", "motion": {"plugin": "remotion", "template": "lower-third", "props": {"name": "张敏", "role": "社区医院全科医生", "side": "left", "theme": "dark"}}, "start": 12.5, "dur": 4}`。`theme` 和全片其他动效保持一致（见 [[remotion-templates-and-themes]]），`color` 可以换成品牌色（见 [[brand-kit]]）。
- `start` 这样定：用 `transcribe` 找到这个人开口的时间，再用 `cut_read` 换算成成片上的秒数，往后推 1~2 秒。
- 这个模板的位置是固定的：横屏离底边约 12%，竖屏离底边约 24%，名字字号约为画面短边的 6.5%，身份约是名字的一半大。开着字幕时它会和字幕挤在一起：横屏的 `bottom`、`lower` 字幕都会碰到它，竖屏的 `lower` 字幕会直接压上去。这时改用文字叠加层，放在字幕上方：`{"kind": "text", "text": "张敏\n社区医院全科医生", "style": "label", "x": 0.3, "y": 0.62, "start": 12.5, "dur": 4}`（竖屏配 `lower` 字幕；横屏配 `bottom` 字幕时用 `"x": 0.2, "y": 0.75`；`label` 自带底框）。没有字幕的片子直接用模板。拿不准时先用 `remotion_still` 出一帧看看。
- 地点和时间在横屏上可以直接用片段的 `text` 加 `text_style: "label"`（左上角带底框）；多个数字一起比较用 `data-bars`（见 [[data-visualization]]）。
- 停留多久见 [[text-timing-readability]]，字号层级见 [[typography-hierarchy]]，采访和口播的剪法见 [[talking-head]]。

<!-- en -->
Lower thirds are the small text near the bottom of the frame that says who this is (name and role), where we are (place, time), or where a number comes from (figure and source). They answer "why should I listen to this person" without interrupting the picture, the cheapest trust signal there is.

## When to use them
- For interviews, experts on camera, documentaries, news-style explainers; place and time stamps in vlogs; a single figure that needs a source.
- Not for the creator's own name on every video of their own account (regular viewers know them; once in a series opener is enough), and not a new strap on every shot.

## What goes on it
- The name on one line, short; the role on one line of about 30 characters at most, with extra titles cut. The name runs about twice the size of the role.
- Place: "Kyoto · Gion", with "6:40 a.m." underneath.
- Data: the figure with its unit, and below it the source and date, e.g. "1,200 orders a day" over "Shop dashboard, Nov 2026".
- Always confirm the spelling of names and titles with the user; never guess.

## Timing and motion
- Bring it in 1–2 s after the person starts talking, so viewers look at the face first; keep it for 3–5 s, long enough to read name and role twice. Past 8 s it turns into a station logo.
- Once per person per video; only show it again after a long absence.
- Build it in three relayed steps: the colour bar extends first (about 0.3 s), the name reveals from the left (starting when the bar is 70% done), and the role follows about 0.15 s later. If they all arrive at once, the hierarchy collapses.
- Exit in reverse: role first, then name, the bar last, all within 0.5 s. A single fade of the whole thing looks like the footage just ran out.
- Use a saturated brand colour for the bar and give the text a shadow or a backing, so it reads over any footage.

## Placement
- Horizontal: lower left, aligned to the title-safe margin (about 10% in), above the caption zone; it shouldn't crowd centred captions, and captions must never cover it.
- Vertical: the bottom quarter sits under the app's interface, so raise the strap to about 60–70% of the way down the frame, or put it in the upper safe area ([[safe-zones]]).
- Keep it off mouths, hands and whatever is being demonstrated.

## Common mistakes
- A string of job titles that won't fit on two lines.
- A strap the instant the person appears, or one left up for the whole interview.
- A different style for each person.
- On vertical, at the very bottom, under the username.
- A misspelled name.

## In 开拍
- Use Remotion's `lower-third` as an overlay: `{"kind": "motion", "motion": {"plugin": "remotion", "template": "lower-third", "props": {"name": "Dr. Mia Chen", "role": "Family physician", "side": "left", "theme": "dark"}}, "start": 12.5, "dur": 4}`. Keep `theme` the same as the video's other motion graphics ([[remotion-templates-and-themes]]); `color` can switch to the brand colour ([[brand-kit]]).
- To set `start`: find when the person starts talking with `transcribe`, convert that to the video's timeline with `cut_read`, and add 1–2 s.
- The template's position is fixed: about 12% up from the bottom on horizontal video and about 24% up on vertical, with the name about 6.5% of the frame's short side and the role about half that. With captions on, the two crowd each other: on horizontal, both `bottom` and `lower` captions touch it; on vertical, `lower` captions land right on it. Then use a text overlay placed above the captions instead: `{"kind": "text", "text": "Dr. Mia Chen\nFamily physician", "style": "label", "x": 0.3, "y": 0.62, "start": 12.5, "dur": 4}` (for vertical with `lower` captions; on horizontal with `bottom` captions use `"x": 0.2, "y": 0.75`; `label` comes with a backing box). In videos without captions, use the template as is. When unsure, render a frame with `remotion_still` first.
- Place and time stamps on horizontal video can simply be segment `text` with `text_style: "label"` (top left, boxed); several figures to compare go in `data-bars` ([[data-visualization]]).
- How long text stays: [[text-timing-readability]]; sizes and hierarchy: [[typography-hierarchy]]; cutting interviews and talking heads: [[talking-head]].
