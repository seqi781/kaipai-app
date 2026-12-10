---
id: two-column-script
title: 双栏脚本
title_en: The two-column script
topic: story
tags: [脚本, 分镜, 前期]
sources: [Jakeschincariol/youtube-agent-skill, Jakeschincariol/instagram-agent-skill, Alisa0808/vox-director]
---
双栏脚本（声画脚本）把一条视频写成一张表：左边是画面（景别、动作、屏幕上的字），右边是声音（旁白或台词、音乐、音效），最前面一列是时间。它是想法和剪辑之间的桥：逼着画面和声音一起想，也逼着每一段的时长加起来对得上。

## 什么时候用
- 10 秒以上、有旁白或字幕的视频都先写一张：广告、讲解、AI 短片、故事。
- 生成镜头之前一定要有：改一行表格几乎不花钱，重新生成一条镜头要花钱。
- 口播视频话就是脚本（用 `talk_cut` 剪），但插哪些画面、在哪出字，也可以用这张表排。

## 格式
| 时间 | 画面（景别、动作、屏幕文字） | 声音（旁白/台词、音乐、音效） |
|---|---|---|
| 0~3 秒 | 特写：…… 屏幕字：「……」 | 旁白：「……」 音效：…… |

需要时加一列「素材」：用户的哪个文件，或者要生成的镜头。

## 写法
1. **一行一拍，2~5 秒**：画面或台词一变就换行。超过 6 秒的行拆开。
2. **按语速算字数**：中文每秒约 4~5 字，英文每秒约 2.5 词，一行 4 秒大约 16~20 个字。旁白超了就删字，不要拉长时间（见 [[voiceover-writing]]）。
3. **屏幕文字单独写**：每屏 12 字以内，它是旁白的提炼，不是逐字重复（见 [[text-timing-readability]]）。
4. **每一行都要有画面**：旁白说的是抽象的东西，就想办法找到能拍的（见 [[show-dont-tell]]）。
5. **声音栏不只有话**：音乐什么时候进、什么时候停，哪里有一声音效，都写上（见 [[sound-effects]]）。
6. **标出关键行**：钩子、中段再钩、回报、行动号召各在哪一行。
7. **时间加起来等于目标时长**，写完核一遍。

## 例子：20 秒，为什么电梯里有镜子
| 时间 | 画面 | 声音 |
|---|---|---|
| 0~3 | 特写：电梯镜子里有人在理头发。字：「电梯为什么装镜子？」 | 「电梯里为什么都有镜子？」 音效：电梯「叮」 |
| 3~7 | 拉远：很小的轿厢，镜子让它看起来大了一倍。字：「显大」 | 「第一个原因，让这个小盒子看起来大一倍。」 轻音乐进 |
| 7~12 | 轮椅倒着出电梯，镜子里看得见身后。字：「看身后」 | 「第二个更重要：坐轮椅的人倒出电梯，靠它看身后。」 |
| 12~17 | 镜子照出角落里的另一个人。字：「看见谁在后面」 | 「第三个：谁站在你身后，一眼就知道。」 |
| 17~20 | 回到开头的人，他停下手，往旁边让了一步 | 「所以下次照镜子，记得给后面的人让个位。」 音乐收 |

## 常见错误
- 先写完一整段旁白，再「配画面」，结果画面全是凑的。
- 一行十几秒，没法生成也没法剪。
- 屏幕文字和旁白一字不差，等于说两遍。
- 没有时间列，写完才发现 30 秒的视频有 60 秒的话。
- 声音栏只有旁白，忘了音乐和音效。

## 在开拍里
- 方案里先给用户看这张表，确认后再生成和剪辑；镜头的细节见 [[shot-list]] 和 [[storyboard]]。
- 表到剪辑单的对应：每一行变成一个或几个片段，时间列就是 `dur`；画面栏是用户素材的 `src`，或者 `ai_videos` 的提示词（每条按行里的动作写）；屏幕文字是片段的 `text` 或文字叠加层；旁白用 `ai_voice` 生成后放进 `sounds`，`start` 就是这一行的开始时间；音乐放 `music`，音效放 `sounds`；字幕用 `captions: "auto"` 从旁白生成。
- 整个生成流程见 [[ai-generation-pipeline]]。

<!-- en -->
A two-column script (an AV script) writes a video as a table: on the left the picture (shot size, action, on-screen text), on the right the sound (voice-over or dialogue, music, sound effects), with a time column in front. It's the bridge between the idea and the cut: it forces you to plan picture and sound together, and to make every part's length add up.

## When to use it
- Write one for anything over 10 seconds with voice-over or captions: ads, explainers, AI short films, stories.
- Always before generating shots: changing a row costs nothing, regenerating a clip costs money.
- In a talking-head video the speech is the script (cut it with `talk_cut`), but the table still helps plan which cutaways go where and when text appears.

## Format
| Time | Picture (shot size, action, on-screen text) | Sound (voice-over/dialogue, music, effects) |
|---|---|---|
| 0–3 s | Close-up: ... Text: "..." | VO: "..." SFX: ... |

Add a "source" column when needed: which of the user's files, or which shot to generate.

## How to write it
1. **One row per beat, 2–5 s.** Start a new row whenever the picture or the line changes; split any row over 6 s.
2. **Budget words by speaking rate.** About 2.5 English words per second (4–5 characters per second in Chinese), so a 4-second row holds about 10 words. If the voice-over runs long, cut words, not seconds ([[voiceover-writing]]).
3. **Write on-screen text separately.** Up to about 8 words per screen; it distils the voice-over rather than repeating it word for word ([[text-timing-readability]]).
4. **Every row has a picture.** If the voice-over is abstract, find something filmable ([[show-dont-tell]]).
5. **The sound column is more than words.** Note where music enters and stops and where an effect hits ([[sound-effects]]).
6. **Mark the key rows**: the hook, the mid-video re-hook, the payoff, the call to action.
7. **Times add up to the target length.** Check the total when you're done.

## Example: 20 seconds, why elevators have mirrors
| Time | Picture | Sound |
|---|---|---|
| 0–3 | Close-up: someone fixing their hair in an elevator mirror. Text: "Why the mirror?" | "Why does every elevator have a mirror?" SFX: the elevator ding |
| 3–7 | Pull back: a tiny car that the mirror makes look twice as big. Text: "Looks bigger" | "Reason one: it makes this little box feel twice the size." Soft music in |
| 7–12 | A wheelchair user backs out, watching behind them in the mirror. Text: "See behind you" | "Reason two matters more: wheelchair users back out, and the mirror shows them what's behind." |
| 12–17 | The mirror reveals someone standing in the corner. Text: "See who's there" | "Reason three: you always know who's standing behind you." |
| 17–20 | Back to the first person, who stops and steps aside | "So next time you check your hair, leave room for the person behind you." Music out |

## Common mistakes
- Writing the whole voice-over first and "finding pictures" afterwards, so the pictures are filler.
- Rows of ten-plus seconds that can be neither generated nor cut.
- On-screen text identical to the voice-over, so everything is said twice.
- No time column, until you discover the 30-second video has 60 seconds of words.
- A sound column with only the voice-over and no music or effects.

## In 开拍
- Show the user this table in the plan and get a yes before generating or cutting; shot detail lives in [[shot-list]] and [[storyboard]].
- From table to cut: each row becomes one or more segments and the time column becomes `dur`; the picture column is the `src` of the user's footage or the prompt for `ai_videos` (one per row, written from its action); on-screen text becomes segment `text` or a text overlay; the voice-over is generated with `ai_voice` and placed in `sounds` with `start` at the row's start time; music goes in `music`, effects in `sounds`; captions come from the voice-over with `captions: "auto"`.
- The whole generation flow: [[ai-generation-pipeline]].
