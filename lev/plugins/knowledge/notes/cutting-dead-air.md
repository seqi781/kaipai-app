---
id: cutting-dead-air
title: 去废话和停顿
title_en: Cutting dead air
topic: edit
tags: [口播, 去停顿, 口误]
sources: [nateherkai/herk-edit-kit, kurbaitaev/ghost-editor, appariciojunior/video-editor-skills, Agentchengfeng/chengfeng-videocut-skills]
---
去废话和停顿：把说话里的长停顿、说错重来、口头禅和重复去掉，让每一秒都有内容，同时保住说话人自然的节奏和呼吸。一段原始口播通常能去掉 15%~30%。

## 什么时候用
- 每一条口播、采访、真人录的旁白。
- 不用：有意义的停顿（包袱前的一顿、反应、喜剧节奏，见 [[silence-and-contrast]]）；AI 配音本来就紧，检查它的停顿够不够就行。

## 规则（经验值）
1. **停顿**：口播、教程里 0.5 秒及以上的停顿剪掉；句与句之间留 0.15~0.3 秒的气口；句子里 0.4 秒以下的停顿（逗号、列举）留着。Vlog 和讲故事可以放宽到 0.6~1 秒，剪太紧会显得「蹦」。
2. **留余量**：每块话第一个字前留约 0.1 秒，最后一个字后留 0.15~0.3 秒。字的尾音比转写的时间戳长 40~80 毫秒，正好剪在时间戳上会吞字。
3. **重来**：删前保后。一句话说了两遍，删掉前面没说完的，留后面完整的；一句里重复的半截，删前面那截。
4. **口头禅**：单个自然的「嗯」「那个」，剪掉会伤到前后的字，就留着；一串没意义的口头禅才删。
5. **别删掉意思**：语气上的重复（「真的、真的很重要」）不是口吃；改口时说出了新信息，两句都留。
6. **不加速**：为了省时间把整段语速加快，声音发尖、观众出戏。要短就删内容。
7. **剪在边界上**：在短语中间剪最容易吞字，尽量剪在句子或短语的边界；接缝处用很短的淡入淡出（15~30 毫秒），免得「咔」一声。
8. **剪完完整听一遍**：听着要像一口气说下来的，而不是机器拼的。

## 例子
原始：
「嗯……大家好。今天想跟大家聊一下，聊一下那个……（停 1.6 秒）怎么在家做出好喝的咖啡。其实呢，其实最重要的不是咖啡机，（停 0.8 秒）是豆子新不新鲜。」

剪后：
「今天聊怎么在家做出好喝的咖啡。其实最重要的不是咖啡机，是豆子新不新鲜。」

开头的「大家好」也删了，第一句直接进主题（见 [[hook-first-3-seconds]]）。

## 常见错误
- 剪到 0 间隔，一句紧贴一句，喘不过气。
- 吞掉字头字尾。
- 把有意思的停顿当废话剪掉，包袱不响了。
- 人名、术语转写错了，按错的转写判断删哪句。先改转写再剪。

## 在开拍里
1. `transcribe(file, language, hint)` 拿到句子和词的时间；人名、术语听错了，用 `transcript_fix(file, replace={"错的": "对的"})` 改。
2. 按内容决定留哪些：最好的那一遍，去掉说错和重来，写成 `keep`：一串 `[开始, 结束]`（素材里的秒数，按播放顺序排）。要从一句话中间去掉一个口误，就把这句拆成两段，词的时间在 `.lev/transcripts/<文件>.json` 里。
3. `talk_cut(file, keep, pause=0.5)` 去掉 `keep` 里 `pause` 秒及以上的停顿（短视频用 0.4~0.5，Vlog 用 0.7~1.0），剪点前留 0.1 秒、后留 0.15 秒，去掉的停顿剩下约 0.25 秒的气口。视频返回 `segs`，纯音频（单独录的旁白）返回从 0 秒排好的 `sounds`。
4. 原样放进剪辑单，加 `captions: "auto"`；每段原声头尾自动有 15 毫秒的淡入淡出。
5. 「嗯」「啊」「um」常常不在转写里，`talk_cut` 找不到它们，会留下。
- 剪出来的跳剪怎么处理见 [[jump-cut]]；配音的停顿见 [[voiceover-production]]。

<!-- en -->
Cutting dead air means removing long pauses, false starts, filler words and repetitions from speech so every second carries something, while keeping the speaker's natural rhythm and breathing. A raw talking-head take usually loses 15–30%.

## When to use it
- Every talking head, interview and voice-over recorded by a person.
- Not on meaningful pauses (the beat before a punchline, a reaction, comic timing; see [[silence-and-contrast]]). AI voice-overs are already tight: just check their pauses are long enough.

## Rules (rules of thumb)
1. **Pauses**: in talking heads and tutorials cut pauses of 0.5 s or more; leave a 0.15–0.3 s breath between sentences; keep pauses under 0.4 s inside a sentence (commas, lists). Vlogs and storytelling can allow 0.6–1 s; cut them tighter and the speech feels jumpy.
2. **Leave room**: keep about 0.1 s before the first word of each piece and 0.15–0.3 s after the last. A word's tail runs 40–80 ms past its transcript timestamp; cutting exactly on the timestamp clips it.
3. **Retakes**: delete the earlier, keep the later. When a sentence was said twice, drop the unfinished first attempt and keep the complete one; within a sentence, drop the first of the repeated fragments.
4. **Fillers**: a single natural "um" or "like" can stay if cutting it would clip the words around it; remove runs of meaningless fillers.
5. **Don't cut the meaning**: emphatic repetition ("really, really important") is not a stutter; when a restart adds new information, keep both.
6. **Never speed up**: speeding a take up to save time makes the voice shrill and pulls viewers out. To make it shorter, cut content.
7. **Cut on boundaries**: cutting mid-phrase is where words get clipped; prefer sentence or phrase boundaries, and use tiny fades (15–30 ms) at the joins to avoid clicks.
8. **Listen through once**: it should sound like one breath, not like something assembled by a machine.

## Example
Raw:
"Um… hi everyone. Today I want to talk about, talk about, uh… (1.6 s pause) how to make good coffee at home. Actually, actually the most important thing isn't the machine, (0.8 s pause) it's how fresh the beans are."

Cut:
"Today: how to make good coffee at home. The most important thing isn't the machine, it's how fresh the beans are."

The "hi everyone" goes too: the first line goes straight to the topic (see [[hook-first-3-seconds]]).

## Common mistakes
- Cutting to zero gap, so sentences crowd each other with no breath.
- Clipping the starts and ends of words.
- Removing a pause that mattered, so the joke no longer lands.
- Deciding what to delete from a transcript with misheard names or terms. Fix the transcript first.

## In 开拍
1. `transcribe(file, language, hint)` gives sentence and word timings; fix misheard names and terms with `transcript_fix(file, replace={"wrong": "right"})`.
2. Decide what to keep by content: the best take, without slips and restarts, as `keep`: a list of `[start, end]` pairs (seconds in the file, in playing order). To take a slip out of the middle of a sentence, split that sentence into two spans; word times are in `.lev/transcripts/<file>.json`.
3. `talk_cut(file, keep, pause=0.5)` removes pauses of `pause` seconds or more inside `keep` (0.4–0.5 for shorts, 0.7–1.0 for vlogs), leaving 0.1 s before and 0.15 s after each cut, so a removed pause leaves a breath of about 0.25 s. A video gives `segs`; an audio file (a separately recorded voice-over) gives `sounds` laid end to end from 0 s.
4. Put them into the cut as they are and add `captions: "auto"`; each segment's own sound gets 15 ms fades at its ends automatically.
5. "Um", "uh" and their Chinese cousins are often missing from the transcript, so `talk_cut` can't find them and they stay.
- What to do with the resulting jump cuts: [[jump-cut]]; pauses in voice-overs: [[voiceover-production]].
