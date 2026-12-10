---
id: motion-overview
title: 动效与包装总览
title_en: "Motion graphics: overview"
topic: motion
tags: [动效, 包装, 总览]
sources: [iart-ai/motion-skills, LottieFiles/motion-design-skill, Tejashmakwana/motionmaxxing]
---
动效（片头、姓名条、要点卡、数据图、转场、片尾）是视频的「包装」：它把口播和画面里说不清的东西变成看得见的信息，并让整条片子像一个人做的。在开拍里，动效是 remotion 插件渲染出来的 Remotion 组件：要么当**片段**（铺满画面，如片头、章节卡、数据卡、片尾），要么当**叠加层**（透明，叠在画面上，如姓名条、口播旁的要点）。

三条贯穿全部笔记的规矩：一条视频只用一个主题（`"theme"`），每帧只有一个视觉焦点，动效要配声音。放进剪辑单之前，先用 `remotion_still` 看一眼。

## 按这个顺序读
**先学怎么动**
1. [[animation-principles]]：迪士尼 12 条原则在图文动效里怎么用。
2. [[easing]]：缓动曲线，进场减速、出场加速，具体数值。
3. [[timing-and-spacing]]：30 fps 下每个动作几帧、文字停多久。
4. [[staggered-choreography]]：多个元素错开几帧进场，谁先谁后。

**再学工具**
5. [[remotion-basics]]：Remotion 的帧、插值、弹簧，以及开拍怎么传参数。
6. [[remotion-templates-and-themes]]：开拍自带的 12 个模板和 4 个主题。

**常用部件**
7. [[title-sequences]]：片头，不能挡在钩子前面。
8. [[end-cards]]：片尾，一个行动号召或者循环。
9. [[data-visualization]]：数据动画，一拍一个数。
10. [[motion-transitions]]：擦除、遮罩、形变转场，以及克制。
11. [[depth-and-3d]]：视差、3D 文字、Logo 和产品。
另见文字类的 [[kinetic-typography]] 和 [[lower-thirds]]，配音效见 [[sound-for-motion]]。

**风格和质感**
12. [[brand-kit]]：品牌色、字体、Logo、动效语言写成一页。
13. [[texture-and-polish]]：颗粒、运动模糊、光效，怎么避免廉价模板感。
14. [[code-video-styles]]：纯代码做的画风（火柴人、手绘、故障、像素……）。

**整片类型**
15. [[product-launch-motion]]：产品发布动效片。
16. [[explainer-animation]]：讲解动画（白板、拼贴、扁平）。

颜色和画面风格见 [[color-overview]]。

<!-- en -->
Motion graphics (titles, name straps, key points, charts, transitions, end cards) are a video's packaging: they turn what the voice and footage can't show into something visible, and make the whole piece look made by one hand. In 开拍, motion is a Remotion component rendered by the remotion plugin, used either as a **segment** (fills the frame: opening titles, chapter cards, data cards, endings) or as an **overlay** (transparent, laid over the picture: name straps, key points beside a speaker).

Three rules run through every note here: one theme per video (`"theme"`), one focal point per frame, and sound on motion. Look at a `remotion_still` before a motion goes into the cut.

## Reading order
**How things move**
1. [[animation-principles]]: Disney's 12 principles applied to motion graphics.
2. [[easing]]: ease out to arrive, ease in to leave, with real values.
3. [[timing-and-spacing]]: frames per move at 30 fps, how long text must hold.
4. [[staggered-choreography]]: how many frames apart elements enter, and in what order.

**The tools**
5. [[remotion-basics]]: frames, interpolate, springs, and how 开拍 passes props.
6. [[remotion-templates-and-themes]]: 开拍's 12 built-in templates and 4 themes.

**Building blocks**
7. [[title-sequences]]: openers that never get in front of the hook.
8. [[end-cards]]: one call to action, or a loop.
9. [[data-visualization]]: animated data, one number per beat.
10. [[motion-transitions]]: wipes, masks, morphs, and restraint.
11. [[depth-and-3d]]: parallax, 3D text, logos and products.
See also [[kinetic-typography]] and [[lower-thirds]] in the text topic, and [[sound-for-motion]] for effects.

**Look and finish**
12. [[brand-kit]]: brand colours, fonts, logo and motion language on one page.
13. [[texture-and-polish]]: grain, motion blur, glow, and how to avoid the cheap template look.
14. [[code-video-styles]]: styles drawn entirely in code (stick figures, hand-drawn, glitch, pixel…).

**Whole formats**
15. [[product-launch-motion]]: product launch films.
16. [[explainer-animation]]: explainer animation (whiteboard, collage, flat).

Colour and visual style: [[color-overview]].
