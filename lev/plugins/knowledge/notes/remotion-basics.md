---
id: remotion-basics
title: Remotion 基础
title_en: Remotion basics
topic: motion
tags: [Remotion, 动效, 代码]
sources: [buainoai/remotion-skills, haidrrrry/claude-remotion-skill, iart-ai/motion-skills]
---
Remotion 用 React 组件做视频：组件拿到「现在是第几帧」，算出这一帧画面长什么样，逐帧渲染成视频。所以每个动作都是帧号的函数，同一帧永远画出同一张图。开拍的 remotion 插件替你管好工程、渲染和缓存，你只需要选模板、给参数，或者写一个组件文件。

## 核心概念
- **帧**：`useCurrentFrame()` 返回当前帧号（从 0 开始，30 fps）。
- **插值**：`interpolate(frame, [0, 12], [60, 0], {easing, extrapolateLeft: "clamp", extrapolateRight: "clamp"})`，第 0~12 帧从 60 变到 0。两边都要 clamp，不然数值会冲出范围。
- **弹簧**：`spring({frame: frame - 5, fps, config: {damping: 200}})` 从 0 走到 1，减去几帧就是延迟。参数见 [[easing]]。
- **分段**：`<Sequence from={30} durationInFrames={60}>` 让里面的内容从第 30 帧开始，里面的帧号重新从 0 数；`Series` 让几段首尾相接。
- **铺满**：`AbsoluteFill` 是铺满画面的容器，层层叠加。
- **确定性**：不用 CSS 动画和过渡、不用 `Math.random`、不用当前时间；要随机就用 Remotion 的 `random("种子")`。

## 开拍怎么用它
动效写在剪辑单里，开拍出小样时渲染：
- **当片段**：`{"id": "c1", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "theme": "dark"}}, "dur": 4, "trans": "fade"}`，没有 `src`，铺满画面。
- **当叠加层**：`{"kind": "motion", "motion": {…}, "start": 2, "dur": 4}`，透明，叠在整个画面上。
- `template` 填内置或模板库的名字（见 [[remotion-templates-and-themes]]），或者自己的组件 `".lev/motion/<Name>.tsx"`。
- 图片和 3D 模型写 `media/` 里的路径（`"media/logo.png"`），组件拿到的是 data URL。
- 第一次渲染新动效要几十秒到几分钟，没改过的会复用。

## 自己写组件的规矩
- `export default function Name(props)`；props 里除了你的参数，还有 `__w`、`__h`（像素）、`__fps`（30）、`__frames`（总帧数）、`__transparent`（当叠加层时为 true）、`__theme`（主题的颜色和字体：`bg`、`surface`、`ink`、`dim`、`accent`、`accent2`、`font`、`mono`、`weight`、`radius`……）。
- 只能 import `react` 和 `remotion`；3D 另可用 `three`、`@react-three/fiber`、`@remotion/three`（见 [[depth-and-3d]]）。`@remotion/transitions`、网络字体、远程图片都用不了。
- 字体用系统字体：`'"Noto Sans CJK SC", "PingFang SC", "Microsoft YaHei", sans-serif'`，或直接用 `__theme.font`。
- 尺寸按 `__w`、`__h` 算，同一个组件要在 9:16、16:9、1:1 都能用；字别出画。
- 当叠加层时背景留空（透明）。颜色从 `__theme` 取，才能和别的动效配成一套。

## 最小例子：一个词弹出来
```tsx
import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame } from "remotion";
export default function BigWord(p: any) {
  const f = useCurrentFrame(), t = p.__theme;
  const size = Math.min(p.__w, p.__h) * 0.14;
  const s = spring({ frame: f - 3, fps: p.__fps, config: { damping: 200 } });
  const out = interpolate(f, [p.__frames - 10, p.__frames - 1], [1, 0],
    { easing: Easing.in(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center",
      background: p.__transparent ? undefined : t.bg, fontFamily: t.font }}>
      <div style={{ fontSize: size, fontWeight: t.weight, color: p.color || t.accent,
        opacity: s * out, transform: `translateY(${(1 - s) * size * 0.4}px)` }}>{p.word}</div>
    </AbsoluteFill>);
}
```

## 检查和保存
1. `remotion_still(template, props, aspect, seconds, at, overlay)` 渲染一帧，读图看：字对不对、有没有出画、颜色对不对。开头、中间、结尾各看一张。
2. 没问题再放进 `cut_propose` 或 `cut_edit`。
3. 用户喜欢、以后还想用，就提出存进模板库（`remotion_template_save`）。

## 常见错误
- interpolate 没 clamp，动作结束后数值继续跑。
- 用 CSS transition 或 `Math.random`：渲染出来闪烁、错位。
- 写死像素尺寸：横屏好看，竖屏出画。
- 没看静帧就放进剪辑单。
- 动作本身的手艺问题见 [[animation-principles]] 和 [[timing-and-spacing]]。

<!-- en -->
Remotion makes video with React components: the component is told which frame it is on, works out what that frame looks like, and Remotion renders frame after frame into a video. Every movement is a function of the frame number, so the same frame always draws the same picture. 开拍's remotion plugin handles the project, rendering and caching for you; you pick a template and give it props, or write one component file.

## Core ideas
- **Frame**: `useCurrentFrame()` returns the current frame (from 0, at 30 fps).
- **Interpolate**: `interpolate(frame, [0, 12], [60, 0], {easing, extrapolateLeft: "clamp", extrapolateRight: "clamp"})` goes from 60 to 0 over frames 0–12. Clamp both sides or values run past the range.
- **Spring**: `spring({frame: frame - 5, fps, config: {damping: 200}})` runs from 0 to 1; subtracting frames delays it. Configs: [[easing]].
- **Sequences**: `<Sequence from={30} durationInFrames={60}>` starts its children at frame 30 and restarts their frame count at 0; `Series` plays parts back to back.
- **Layers**: `AbsoluteFill` is a full-frame container; stack them.
- **Determinism**: no CSS animations or transitions, no `Math.random`, no clock time; for randomness use Remotion's `random("seed")`.

## How 开拍 uses it
Motion lives in the cut and is rendered when the preview is made:
- **As a segment**: `{"id": "c1", "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…", "theme": "dark"}}, "dur": 4, "trans": "fade"}`: no `src`, it fills the frame.
- **As an overlay**: `{"kind": "motion", "motion": {…}, "start": 2, "dur": 4}`: transparent, over the whole frame.
- `template` is a built-in or library name (see [[remotion-templates-and-themes]]) or your own component, `".lev/motion/<Name>.tsx"`.
- Pictures and 3D models are paths in `media/` (`"media/logo.png"`); the component receives them as data URLs.
- The first render of a new motion takes tens of seconds to a few minutes; unchanged ones are reused.

## Rules for your own component
- `export default function Name(props)`. Besides your props it gets `__w`, `__h` (pixels), `__fps` (30), `__frames` (length), `__transparent` (true as an overlay) and `__theme` (the theme's colours and fonts: `bg`, `surface`, `ink`, `dim`, `accent`, `accent2`, `font`, `mono`, `weight`, `radius`…).
- Import only from `react` and `remotion`; for 3D also `three`, `@react-three/fiber`, `@remotion/three` (see [[depth-and-3d]]). No `@remotion/transitions`, no web fonts, no remote images.
- Fonts come from the system: `'"Noto Sans CJK SC", "PingFang SC", "Microsoft YaHei", sans-serif'`, or simply `__theme.font`.
- Size everything from `__w` and `__h` so one component works in 9:16, 16:9 and 1:1; keep text inside the frame.
- As an overlay, leave the background empty (transparent). Take colours from `__theme` so it matches the other motions.

## Minimal example: one word pops in
```tsx
import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame } from "remotion";
export default function BigWord(p: any) {
  const f = useCurrentFrame(), t = p.__theme;
  const size = Math.min(p.__w, p.__h) * 0.14;
  const s = spring({ frame: f - 3, fps: p.__fps, config: { damping: 200 } });
  const out = interpolate(f, [p.__frames - 10, p.__frames - 1], [1, 0],
    { easing: Easing.in(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ alignItems: "center", justifyContent: "center",
      background: p.__transparent ? undefined : t.bg, fontFamily: t.font }}>
      <div style={{ fontSize: size, fontWeight: t.weight, color: p.color || t.accent,
        opacity: s * out, transform: `translateY(${(1 - s) * size * 0.4}px)` }}>{p.word}</div>
    </AbsoluteFill>);
}
```

## Check and save
1. `remotion_still(template, props, aspect, seconds, at, overlay)` renders one frame; read the image: right words, nothing cut off, right colours. Look at the start, the middle and the end.
2. Only then put it in `cut_propose` or `cut_edit`.
3. If the user likes it and may want it again, offer to save it to the template library (`remotion_template_save`).

## Common mistakes
- Interpolations without clamp: values keep running after the move ends.
- CSS transitions or `Math.random`: flicker and jumps in the render.
- Hard-coded pixel sizes: fine in landscape, cut off in vertical.
- Putting a motion in the cut without looking at a still.
- Craft problems in the motion itself: see [[animation-principles]] and [[timing-and-spacing]].
