---
id: j-and-l-cuts
title: J 剪辑与 L 剪辑
title_en: J and L cuts
topic: edit
tags: [声音剪辑, 对话, 转场]
sources: [maxazure/video-editing-skill, kajisho5/ffmpeg-skill, OpenMontageInc/OpenMontage, wuwangzhang1216/DirectorSKILL]
---
J 剪辑和 L 剪辑：声音和画面不在同一个点切。J 剪辑是下一个镜头的声音先进来、画面后到（时间线上的声音轨像字母 J）；L 剪辑是这个镜头的声音延续到下一个画面上（像字母 L）。它们让剪点变软，让对话自然，让观众先被声音拉进下一场。

## 什么时候用
- **对话**：先听到对方回答，再切到他的脸（J）；或者一句话还没说完就切到听的人（L，见 [[reaction-shots]]）。
- **换场景**：先听到海浪、车站广播，再看到海、车站（J，也叫声音先导）。
- **口播配 B-roll**：人声继续，画面换成 B-roll，这是最常见的 L（见 [[b-roll]]）。
- **段落收尾**：上一场的环境声拖进新场景 0.5~1.5 秒，把两段缝起来。
- 不用：要的就是「啪」一下的硬切（喜剧的突然切换、卡点）。

## 怎么做（经验值）
1. 提前或延后多久：对话 0.3~0.8 秒（约 8~24 帧）；换场景的声音先导 0.5~1 秒，最多 2 秒。拿不准就用 0.5 秒。
2. 提前进来的最好是**环境声或第一个字**，不要让两个人的话叠在一起。
3. 两边环境声交接处要有短的淡入淡出，旧场景的声音不要「咔」地断掉。
4. 一条片子只在几个关键接缝上做，不是每个剪点都做。

## 例子
| 时间（秒） | 画面 | 声音 |
|---|---|---|
| 0~2.5 | A：她说「你听，什么声音？」 | A 的原声 |
| 2.5~3.0 | 还是 A，她侧过头听 | A 的原声 + B 的海浪声提前进来（J，0.5 秒） |
| 3.0~5.5 | B：海边全景 | B 的原声 |

## 在开拍里
`keep_audio` 是整条片子一个值，没法单独挪某一段的声音，所以**只把「伸出去的那一截」放进 `sounds`**（视频文件也能当声音来源），其余照常由原声播放：
- **J（B 的声音提前 D 秒）**：B 在成片 T 秒开始、`in` 是 b。加一条 `{"src": B 的文件, "in": b − D, "start": T − D, "dur": D, "volume": 与 keep_audio 相同}`。素材在 b 之前要有 D 秒可用。
- **L（A 的声音延后 D 秒）**：A 的出点 a_out = `in + dur × speed`，在成片 T 秒结束。加一条 `{"src": A 的文件, "in": a_out, "start": T, "dur": D}`。这 D 秒里 B 的原声也在响：两边都是环境声没关系；如果 B 一开始就有人说话，就让 B 从安静处开始。
- 上表的 J 写成：`{"src": "media/beach.mp4", "in": 3.5, "start": 2.5, "dur": 0.5}`（B 段的 `in` 是 4.0，从成片 3.0 秒开始）。
- 每条 `sounds` 头尾自动淡入淡出 0.05 秒，最多 30 条。
- 配乐开了 `duck: true` 时，这些声音也会让配乐压低；只是一小截环境声时影响不大。
- 同一段话不要既由原声播又放进 `sounds`，两份对不齐会有回声。
- `trans: "fade"` 只叠画面，声音不做交叉；想让声音也软接，就用这里的办法（转场见 [[transitions]]）。
- 对话里的正反打见 [[shot-reverse-shot]]；用环境声把场景连起来见 [[ambience-and-room-tone]]。

<!-- en -->
In J and L cuts the sound and the picture don't change at the same moment. In a J cut the next shot's sound arrives before its picture (on a timeline the audio track forms a J); in an L cut the current shot's sound carries on over the next picture (an L). They soften cuts, make dialogue flow, and let sound pull the viewer into the next scene.

## When to use them
- **Dialogue**: hear the reply before you cut to the person giving it (J), or cut to the listener before the line ends (L; see [[reaction-shots]]).
- **Scene changes**: hear the waves or the station announcement before you see the sea or the station (J, also called a sound pre-lap).
- **Talking head with B-roll**: the voice continues while the picture becomes B-roll, the most common L cut (see [[b-roll]]).
- **Ending a sequence**: let the old scene's ambience run 0.5–1.5 s into the new one to stitch them together.
- Not when you want a hard cut of both (comic smash cuts, cutting to the beat).

## How (rules of thumb)
1. Lead or lag: 0.3–0.8 s for dialogue (about 8–24 frames); 0.5–1 s for a sound pre-lap into a new scene, 2 s at most. When unsure, use 0.5 s.
2. What arrives early should be **ambience or the first word**, never two people talking over each other.
3. Where two ambiences meet, use short fades so the old place doesn't stop with a click.
4. Use them on a few key seams, not on every cut.

## Example
| Time (s) | Picture | Sound |
|---|---|---|
| 0–2.5 | A: she says "Listen, what's that?" | A's own sound |
| 2.5–3.0 | Still A, she tilts her head | A's sound + B's waves arriving early (J, 0.5 s) |
| 3.0–5.5 | B: the beach, wide | B's own sound |

## In 开拍
`keep_audio` is one value for the whole video, so you can't shift one segment's sound on its own. Put **only the overhang** in `sounds` (video files work as sound sources) and let the clips' own sound play as usual for the rest:
- **J (B's sound D seconds early)**: B starts at T on the timeline with `in` = b. Add `{"src": B's file, "in": b − D, "start": T − D, "dur": D, "volume": same as keep_audio}`. The source needs D seconds before b.
- **L (A's sound D seconds late)**: A's out-point is a_out = `in + dur × speed`, and A ends at T. Add `{"src": A's file, "in": a_out, "start": T, "dur": D}`. B's own sound also plays during those D seconds: fine when both are ambience; if someone speaks at the very start of B, start B on a quiet moment instead.
- The J in the table above: `{"src": "media/beach.mp4", "in": 3.5, "start": 2.5, "dur": 0.5}` (segment B has `in` 4.0 and starts at 3.0 s).
- Every `sounds` entry gets automatic 0.05 s fades at both ends; at most 30 entries.
- With `duck: true` on the music, these entries also make the music dip; for a short piece of ambience that hardly matters.
- Never play the same speech through the clips' own sound and through `sounds`: two copies out of line sound like an echo.
- `trans: "fade"` dissolves the picture only; the sound doesn't crossfade. For a soft audio change use the method above (transitions in [[transitions]]).
- Shot/reverse shot for dialogue is in [[shot-reverse-shot]]; tying scenes together with ambience in [[ambience-and-room-tone]].
