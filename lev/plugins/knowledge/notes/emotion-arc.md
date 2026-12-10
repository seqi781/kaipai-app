---
id: emotion-arc
title: 情绪曲线
title_en: The emotional arc
topic: story
tags: [情绪, 节奏, 音乐]
sources: [feicaiclub/video-spec-builder, Shanyin-ai/shanyin-screenwriting-master, lixiaoxiao9888-create/short-drama-factory, vyralcontent/content-skills, T8mars/minimax-h3-prompt-skill-T8]
---
情绪曲线是把「观众每一拍该有什么感觉」提前排好。一条视频如果从头到尾一个强度，要么平淡，要么累。先定曲线，音乐、剪辑节奏、景别、色调都跟着它走。

## 什么时候用
讲故事、卖感觉、靠音乐撑的视频都要排：剧情、AI 短片、广告、vlog、MV。纯信息类（教程、新闻）也要有一个小起伏，至少在回报处抬一下。

## 怎么排
1. **定三个词**：开头、中段、结尾各一种感觉，比如「好奇 → 震撼 → 想行动」。要写情绪，不要写评价：「值」「有用」不是情绪，「心疼」「好笑」「释然」「骄傲」才是。
2. **定方向**：平到爆（安静铺开，最后炸开）、爆到冷（热闹之后落到一个冷的事实）、冷到暖（孤单到被接住）、暖到反思（温馨之后留一个问题）。
3. **只要一两个高峰**：处处是高潮就等于没有高潮。高峰之前先往下压一点，反差才出来；每一次上去都要有一次下来。
4. **两条线一起看**：剧情是紧是松，情绪是重是轻。两条长时间都低就无聊，长时间都高就累，要交错。
5. **峰值之后别马上恢复**：给一个短暂的遮挡（低头、捂脸、转过身、切走一下），再留一点余味（红着的眼、还没平的呼吸），比哭完立刻笑更真。
6. **短剧讲「情绪契约」**：观众是来看先憋屈、再出气的，每一集至少给一次释放（人物怎么设计见 [[character-and-conflict]]）。

## 音乐和节奏跟着曲线走
- 越接近高峰，镜头越短、景别越近；高峰之后镜头放长、拉远（见 [[pacing-and-shot-length]]）。
- 回报前 0.5~1 秒把音乐停掉，安静会让那一下更重（见 [[silence-and-contrast]]）。
- 声画同向很便宜（爆炸配爆炸声），声画对位才高级（爆炸配钢琴）；平静的画面配鼓点，就有了紧张感。每条片子至少设计一处声画对位。
- 选歌时让歌的结构对上曲线：安静的前奏、渐强、爆发点落在你的高峰上（见 [[choosing-music]]）。

## 例子：30 秒，爸爸第一次来我租的房子
| 秒 | 情绪 | 强度（1~10） | 音乐 | 剪辑 |
|---|---|---|---|---|
| 0~5 | 好奇 | 3 | 轻快的吉他 | 中景，跟着他上楼 |
| 5~15 | 好笑、有点尴尬 | 4 | 继续 | 快切：他敲墙、拧水龙头、皱眉 |
| 15~21 | 安静 | 2 | 音乐停 | 长镜头：他看见书架上我小时候的照片 |
| 21~27 | 心头一热（高峰） | 8 | 钢琴进来 | 特写：他蹲下，一声不吭地修好晃了两年的桌腿 |
| 27~30 | 余味 | 5 | 钢琴延续 | 远景：他走了，桌子稳稳的 |

高峰靠一个动作完成，没有一句台词说「我很感动」（见 [[show-dont-tell]]）。

## 常见错误
- 全程大音乐、全程快切，没有一处喘气。
- 用字幕告诉观众该感动（「太好哭了」），而不是让画面把人弄哭。
- 画面还没给到，音乐先煽情。
- 30 秒里情绪方向换三次，观众跟不上。

## 在开拍里
- 方案里给每一拍写上情绪和强度（1~10），剪之前先看这串数字是不是一条有起伏的线。
- 接近高峰的片段缩短 `dur`，高峰片段用 `move: "in"` 慢推，高峰之后的片段放长。
- 需要音乐突然停一拍：`music` 会一直放到片尾，停不下来，所以改用两段 `sounds` 放这首歌（同一个文件，第一段在高峰前结束，第二段用 `in` 接上歌的位置、一秒后进来），中间留出空白，并去掉 `music`。这样不会自动 `duck`，有旁白的地方把歌的 `volume` 调低（0.2~0.3）。
- 冷到暖这种曲线，可以给片段单独设 `look`：前半段 `"cool"`，后半段 `"warm"`。整体结构见 [[three-act-short]]。

<!-- en -->
An emotional arc is deciding in advance what the viewer should feel at each beat. A video that stays at one intensity from start to finish is either flat or exhausting. Set the arc first; music, cutting pace, shot sizes and colour all follow it.

## When to use it
Plan it for anything that tells a story, sells a feeling or rides on music: drama, AI short films, ads, vlogs, music videos. Even information videos (tutorials, news) need a small rise, at least at the payoff.

## How to plan it
1. **Pick three words**: one feeling each for the start, middle and end, e.g. "curious → stunned → ready to act". Write feelings, not judgements: "worth it" and "useful" aren't emotions; "heartbroken", "amused", "relieved", "proud" are.
2. **Pick a direction**: calm to explosive (quiet build, then a burst), big to cold (spectacle that lands on a cold fact), cold to warm (alone, then caught), warm to thoughtful (a sweet story that leaves a question).
3. **One or two peaks only**: if everything is a climax, nothing is. Dip a little before a peak so the contrast shows; every rise needs a fall.
4. **Watch two lines at once**: how tight the plot is and how heavy the emotion is. Long stretches where both are low are boring; long stretches where both are high are exhausting. Make them alternate.
5. **Don't recover instantly after a peak**: give it a brief cover (head down, a hand over the face, turning away, a cutaway), then leave some residue (red eyes, breath not yet steady). That reads truer than tears switching to a smile.
6. **Short drama runs on an emotional contract**: viewers come to be wound up and then let off; give at least one release per episode (designing the characters: [[character-and-conflict]]).

## Music and pace follow the arc
- The closer to the peak, the shorter the shots and the tighter the framing; after it, hold longer and pull wider ([[pacing-and-shot-length]]).
- Cut the music 0.5–1 s before the payoff; the silence makes it hit harder ([[silence-and-contrast]]).
- Sound that matches the picture is cheap (an explosion with an explosion sound); counterpoint feels expensive (an explosion over piano). A calm picture over drums creates tension. Plan at least one counterpoint moment per video.
- Pick a song whose structure fits the arc: quiet intro, a build, the drop landing on your peak ([[choosing-music]]).

## Example: 30 seconds, Dad's first visit to my rented flat
| Seconds | Feeling | Intensity (1–10) | Music | Cutting |
|---|---|---|---|---|
| 0–5 | Curious | 3 | Light guitar | Medium shot, following him up the stairs |
| 5–15 | Funny, a bit awkward | 4 | Continues | Quick cuts: he knocks on walls, tests the tap, frowns |
| 15–21 | Quiet | 2 | Music stops | A long take: he finds my childhood photo on the shelf |
| 21–27 | A lump in the throat (peak) | 8 | Piano enters | Close-up: he crouches and, without a word, fixes the table leg that has wobbled for two years |
| 27–30 | Afterglow | 5 | Piano holds | Wide: he's gone, the table stands steady |

The peak is carried by one action; no line says "I was so moved" ([[show-dont-tell]]).

## Common mistakes
- Big music and fast cuts all the way through, with nowhere to breathe.
- Captions telling viewers to feel something ("so emotional") instead of letting the picture do it.
- Music swelling before the picture has earned it.
- Changing emotional direction three times in 30 seconds.

## In 开拍
- In the plan, give every beat a feeling and an intensity (1–10), and check before cutting that the numbers form a line that rises and falls.
- Shorten `dur` on the segments leading to the peak, give the peak a slow push-in (`move: "in"`), and let the segments after it run longer.
- To make the music stop dead for a beat: `music` plays to the very end and can't pause, so put the song in two `sounds` instead (the same file: the first ends just before the peak, the second comes back a second later with `in` set to where the song would be), leaving a gap, and drop `music`. Nothing ducks automatically then, so lower the song's `volume` (0.2–0.3) wherever there is voice-over.
- For a cold-to-warm arc, set `look` per segment: `"cool"` for the first half, `"warm"` for the second. Overall structure: [[three-act-short]].
