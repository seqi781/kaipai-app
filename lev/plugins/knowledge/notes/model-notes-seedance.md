---
id: model-notes-seedance
title: Seedance 要点
title_en: Seedance notes
topic: prompt
tags: [Seedance, 即梦, 模型]
sources: [liyue-aigc/seedance-2-5-video-director, songguoxs/seedance-prompt-skill, LearnPrompt/awesome-seedance, Emily2040/seedance-2.0, T8mars/minimax-h3-prompt-skill-T8]
---
Seedance 是字节的视频模型，在即梦（Dreamina）上用。开源社区围绕它整理了最多的提示词库和技巧。开拍现在不直接调用 Seedance，但这些库总结的写法大多能用在 Muse 上：知道哪些能搬、哪些要改，就能用好这批资料。

## 版本和能力（2026 年的情况，以平台当前界面为准）
| | Seedance 2.0 | Seedance 2.5 |
|---|---|---|
| 时长 | 4~15 秒 | 4~30 秒；长视频模式 30~180 秒 |
| 输入 | 最多 9 张图、3 段视频、3 段音频，共 12 个 | 最多 30 张图、10 段参考视频，可以加音频 |
| 多镜头 | 认「镜头 1、镜头 2」的顺序，精确秒数不稳 | 认整数秒的时间码，如「镜头 1 [0:00–0:05]」 |
| 声音 | 原生声音和对白 | 同左 |
| 其他 | 首帧、首尾帧、延长 | 还有视频编辑、无缝转场、白模渲染等 |

即梦不允许上传带写实真人脸的素材，会被自动拦截。

## 库里教的写法
1. **顺序**：输出说明（时长、画幅）→ 素材（每个管什么、不能带进来什么）→ 一句话意图 → 全局设定 → 按时间顺序的剧情 → 表演和物理 → 声音 → 连贯性和禁止项。
2. **素材用 @ 点名并写用途**：「@图片1 为首帧」「只参考 @视频2 里起跳挥剑的重心和节奏，用在 @图片1 的角色身上，不继承 @视频2 的背景、服装和镜头」。只写「参考 @视频2 的动作」太弱，模型会乱抄。
3. **一个素材一个用途**：人物图管人物（包括衣服），场景图管场景。
4. **时间段首尾相接，加起来等于总时长**；事情太多就删事件，不要压缩。
5. **密度合适**：官方提醒过，时间长、内容少，模型会自己加戏；时间短、镜头多，内容和台词会乱。社区把它做成了负担打分：每个动作、每句台词、每次运镜、每多一个人都算负担，超出时长能承受的就拆开。
6. **台词**：每秒 3~5 个汉字；用引号写，注明谁说、什么情绪；音效单独一行。
7. **长片**：分段延长，每段的结束状态就是下一段的开始。

awesome-seedance 的作者把其中 481 个案例换到别的模型上重跑，大约 73%~74% 能复现：好结构在不同模型之间是通用的。

## 搬到 Muse 上
| 能直接用 | 要改 |
|---|---|
| 顺序、时间轴、动作链、表演写法 | 一条只拍一个镜头，不写「镜头 2」（见 [[one-shot-per-clip]]） |
| 一个素材一个用途，写清不能带进来的东西 | 没有 @ 语法：素材放进 `images`，第一张是首帧，在提示词里用文字说明「第二张图只用于……」（见 [[reference-images]]） |
| 台词长度、声音分层 | 不接受视频和音频输入，配乐和卡点在剪辑里做 |
| 禁止项放最后 | 时长 2~10 秒：15 秒的案例拆成两条，时间轴按 10 秒以内重写（见 [[timeline-prompting]]） |
| 真实感、UGC、产品镜头的写法 | Muse 自己的脾气见 [[model-notes-muse]] |

不要把别的模型的专用语法（比如海螺的方括号运镜、各家的模式标签）混进 Muse 的提示词。

## 怎么用这些库
- 拆一条爆款视频时，可以借这些库的结构倒推它的提示词（见 [[reverse-prompting]]）。
- 找到合适的案例，学它的结构和用词，不整段照抄；人物、场景、品牌都换成自己的。
- 其他模型的要点见 [[model-notes-others]]。

<!-- en -->
Seedance is ByteDance's video model, used on Jimeng (Dreamina). The open-source community has built more prompt libraries and technique guides around it than around any other model. 开拍 doesn't call Seedance today, but most of what those libraries teach carries over to Muse; knowing what carries and what needs changing is how to use them.

## Versions and limits (as of 2026; the current platform UI wins)
| | Seedance 2.0 | Seedance 2.5 |
|---|---|---|
| Duration | 4–15 s | 4–30 s; Long Video mode 30–180 s |
| Inputs | up to 9 images, 3 videos, 3 audio files, 12 in total | up to 30 images, 10 reference videos, audio allowed |
| Multi-shot | follows shot order ("Shot 1, Shot 2"); exact seconds are unstable | follows whole-second timestamps, e.g. "Shot 1 [0:00–0:05]" |
| Sound | native sound and dialogue | same |
| Other modes | first frame, first/last frame, extend | also video editing, seamless transitions, clay (untextured model) rendering and more |

Jimeng blocks uploads that contain realistic human faces.

## What the libraries teach
1. **Order**: output spec (duration, ratio) → assets (what each controls and what it must not bring in) → one-sentence intent → global setting → plot in time order → performance and physics → sound → continuity and prohibitions.
2. **Name assets with @ and state their job**: "@Image1 is the first frame", "take only the weight shift and rhythm of the leap and sword swing from @Video2 and apply it to the character in @Image1; do not inherit @Video2's background, costume or camera". "Reference the motion in @Video2" alone is too weak; the model copies the wrong things.
3. **One job per asset**: the character image controls the character (clothes included), the location image controls the location.
4. **Beats are contiguous and sum to the total**; when there is too much, cut events rather than compressing them.
5. **Right density**: the official guidance warns that too much time for too little content makes the model improvise, and too little time for several shots garbles content and lines. The community turned this into a load score: every action, spoken line, camera move and extra person adds load, and when the load exceeds what the duration can carry, split the clip.
6. **Dialogue**: about 3–5 Chinese characters per second; quotes, with speaker and emotion; sound effects on their own line.
7. **Long pieces**: extend in segments, the end state of each becoming the start of the next.

The awesome-seedance maintainers re-ran 481 of their cases on other models and about 73–74% reproduced: good structure travels between models.

## Carrying it over to Muse
| Use as is | Change |
|---|---|
| Order, timelines, action chains, performance writing | One shot per clip; no "Shot 2" (see [[one-shot-per-clip]]) |
| One job per asset, naming what must not carry over | No @ syntax: put assets in `images`, the first being the starting frame, and say in words "the second image is only for…" (see [[reference-images]]) |
| Line lengths, layered sound | No video or audio input; music and beat cuts happen in the edit |
| Prohibitions at the end | 2–10 s only: split a 15 s case into two clips and rewrite the timeline within 10 s (see [[timeline-prompting]]) |
| Realism, UGC and product writing | Muse's own habits are in [[model-notes-muse]] |

Don't mix other models' special syntax (Hailuo's bracketed camera commands, any vendor's mode labels) into Muse prompts.

## Using the libraries
- When breaking down a viral video, borrow their structures to reconstruct its prompt (see [[reverse-prompting]]).
- Learn the structure and wording of a matching case; don't copy it wholesale, and swap in your own people, places and brands.
- Notes on other models: [[model-notes-others]].
