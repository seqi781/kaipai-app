---
id: match-cut
title: 匹配剪辑
title_en: Match cuts
topic: edit
tags: [匹配剪辑, 转场, 分镜]
sources: [wuwangzhang1216/DirectorSKILL, noamdorr/saas-product-demo-video]
---
匹配剪辑：用一个相同的元素把两个完全不同的镜头接起来，这个元素可以是形状、动作、声音、颜色或构图。观众会自己读出两者的联系：时间过去了、东西变了、两件事可以放在一起比。一条片子里用好一两个，比满屏特效更让人记住。

## 什么时候用
- 换时间、换地点：眼睛 → 月亮，童年照 → 同一姿势的成年人。
- 变化和对比：旧房间 → 同一角度装修后的房间（见 [[before-after]]）。
- 产品故事、剧情转折、开头和结尾呼应。
- 不用：每个剪点都用（套路就没意思了）；两者其实没关系时也不要用。匹配剪辑是在说「这两样有关」，把不相关的东西连在一起就是误导。

## 五种匹配
| 类型 | 相同的东西 | 例子 |
|---|---|---|
| 形状 | 外形、大小、在画面里的位置 | 吊灯的圆盘 → 桌上的硬币 |
| 动作 | 运动方向和速度 | 关上一扇门 → 推开另一扇门 |
| 声音 | 同一种声音，来源不同 | 闹钟铃 → 下课铃；切菜声 → 鼓点 |
| 颜色、光 | 主色、亮度 | 红灯 → 红色口红 |
| 构图 | 人物位置、景别、姿势 | 小时候趴在窗边 → 长大后同样趴在窗边 |

## 怎么做
1. **只选一个「载体」**，其他都可以变。
2. **形状匹配**：东西在两个画面里大小相近（比如都占画面两三成）、位置相同。把两帧半透明叠在一起看，基本重合才算。
3. **动作匹配**：动作在剪点处继续，方向、速度一致，剪在动作最快的时候（和 [[cut-on-action]] 一样）。
4. **声音匹配**：剪在两个声音的起音上。
5. 两个镜头都比平均稍长一点（各 1 秒以上），让观众看清这个联系。

## 生成镜头时
- 在分镜阶段就成对设计（见 [[storyboard]]）：先生成 A，取 A 的最后一帧。
- 拿这帧当参考图，用 `ai_image` 生成 B 的开始帧，提示词写清楚：「构图不变，同样的位置、同样的大小，吊灯的圆盘变成深色木桌上的一枚金色硬币」。再用这张图当开始帧生成 B 的视频（见 [[starting-frame-first]]）。
- 两个片段的运动方向在提示词里写成一样：「镜头缓慢向右平移」。

## 常见错误
- 形状差不多但位置差很远，剪过去眼睛要找，匹配就没了。
- 一条片子用五六次，成了套路。
- 为了匹配再加花哨转场。匹配剪辑本身就是硬切，最多加 0.2~0.3 秒的叠化。

## 在开拍里
- A、B 是相邻两段，`trans: "cut"`；想要形状慢慢变过去，就用 `trans: "fade"`、`trans_dur` 0.2~0.3。
- 用 Bash 检查重合：`ffmpeg -sseof -0.1 -i media/a.mp4 -frames:v 1 -update 1 /tmp/a.jpg`（A 的最后一帧），`ffmpeg -ss <B 的 in> -i media/b.mp4 -frames:v 1 -update 1 /tmp/b.jpg`，再 `ffmpeg -i /tmp/a.jpg -i /tmp/b.jpg -filter_complex "[1:v][0:v]scale2ref[b][a];[a][b]blend=all_mode=average" -frames:v 1 -update 1 /tmp/check.jpg`，用 Read 看 check.jpg。
- 动作匹配、声音匹配配一个音效，放进 `sounds` 对准剪点；转场的其他做法见 [[transitions]]。

<!-- en -->
A match cut joins two completely different shots through one shared element: a shape, a movement, a sound, a colour or a composition. Viewers draw the connection themselves: time has passed, something has changed, the two things belong side by side. One or two good ones in a video are more memorable than any amount of effects.

## When to use it
- Jumping in time or place: an eye becomes the moon; a childhood photo becomes the adult in the same pose.
- Change and comparison: the old room becomes the renovated room from the same angle (see [[before-after]]).
- Product stories, story turns, an ending that echoes the opening.
- Not on every cut (the trick wears out), and not when the two things aren't actually related. A match cut says "these belong together"; linking unrelated things misleads.

## Five kinds of match
| Kind | What stays the same | Example |
|---|---|---|
| Shape | Outline, size, position in frame | A round ceiling lamp → a coin on a table |
| Motion | Direction and speed | One door closing → another door pushed open |
| Sound | The same kind of sound from another source | An alarm clock → a school bell; chopping → a drum |
| Colour or light | Dominant colour, brightness | A red traffic light → red lipstick |
| Composition | Position, shot size, pose | A child leaning on a windowsill → the grown-up leaning the same way |

## How
1. **Choose one carrier**; everything else may change.
2. **Shape match**: the object has about the same size in both frames (say a fifth to a third of the frame) and the same position. Lay the two frames over each other at half opacity: they should nearly coincide.
3. **Motion match**: the movement continues through the cut in the same direction and at the same speed; cut at its fastest point (as in [[cut-on-action]]).
4. **Sound match**: cut on the attack of both sounds.
5. Hold both shots a little longer than average (over a second each) so the link registers.

## With generated shots
- Design the pair at the storyboard stage (see [[storyboard]]): generate A first and take its last frame.
- Use that frame as a reference for `ai_image` to make B's starting frame, with a prompt like "same composition, same position and size: the round ceiling lamp is now a gold coin on a dark wooden table". Then use that image as the starting frame for B's video (see [[starting-frame-first]]).
- Write the same camera movement into both prompts: "the camera pans slowly to the right".

## Common mistakes
- Similar shapes in very different positions: the eye has to search and the match is lost.
- Five or six in one video, so it becomes a gimmick.
- Adding a flashy transition on top. A match cut is a hard cut; at most add a 0.2–0.3 s dissolve.

## In 开拍
- A and B are adjacent segments with `trans: "cut"`; for a shape that melts into the next, use `trans: "fade"` with `trans_dur` 0.2–0.3.
- Check the overlap with Bash: `ffmpeg -sseof -0.1 -i media/a.mp4 -frames:v 1 -update 1 /tmp/a.jpg` (A's last frame), `ffmpeg -ss <B's in> -i media/b.mp4 -frames:v 1 -update 1 /tmp/b.jpg`, then `ffmpeg -i /tmp/a.jpg -i /tmp/b.jpg -filter_complex "[1:v][0:v]scale2ref[b][a];[a][b]blend=all_mode=average" -frames:v 1 -update 1 /tmp/check.jpg` and look at check.jpg with Read.
- Motion and sound matches get a sound effect in `sounds`, timed to the cut; other ways to change shots are in [[transitions]].
