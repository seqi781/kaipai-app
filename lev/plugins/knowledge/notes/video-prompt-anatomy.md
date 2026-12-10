---
id: video-prompt-anatomy
title: 视频提示词结构
title_en: Anatomy of a video prompt
topic: prompt
tags: [提示词, 视频生成, 模板]
sources: [masonmosen/muse-video-prompt-skill, wuwangzhang1216/DirectorSKILL, liyue-aigc/seedance-2-5-video-director, Emily2040/seedance-2.0, raojiacui/prompt-lens]
---
视频提示词是一份**拍摄说明**，写给演员和摄影师看，不是一串形容词。模型只知道你写了什么：没写年代，就给一个平均的年代；没写光从哪来，就给一个平均的柔光。所以每条提示词都要回答下面八个问题，按固定的顺序写。

## 八块，按这个顺序
| 块 | 写什么 | 例子 |
|---|---|---|
| 1. 一句话 | 这个镜头是什么 | 深夜便利店，一个刚下班的护士买关东煮 |
| 2. 人物 | 年龄写数字，2~3 个能检查的外形特征，衣服逐件写颜色和材质 | 28 岁女护士，齐耳短发，浅蓝刷手服外套灰色羽绒背心 |
| 3. 场景 | 年代、地点、时间，2~3 个具体物件 | 冰柜的白光、玻璃门上的雾气、收银台上的零钱盘 |
| 4. 动作 | 按顺序 3~5 个动作（10 秒），写到结尾的状态 | 拿起纸杯，夹两串萝卜，停住看锅里的汤，最后端着杯子转向收银台 |
| 5. 镜头 | 景别、角度、一种运镜（写速度和终点） | 中景平视，极慢推近到近景后停住 |
| 6. 光 | 光源是什么、在哪边、照到哪 | 头顶日光灯偏青，冰柜的光从画左照在她脸上 |
| 7. 质感 | 拍摄介质或风格，一类瑕疵 | 手机拍摄质感，暗部有细颗粒 |
| 8. 声音 | 环境声、对应动作的音效、有没有音乐和台词 | 冰柜嗡嗡声，汤咕嘟声，无音乐，无台词 |

最后可以加一行限制（见 [[constraints-and-negatives]]）。

**有首帧时**（见 [[starting-frame-first]]），第 2、3、6、7 块已经在图里了，提示词只写变化：动作、运镜、声音，再加一句「人物、服装、光线与首帧保持一致」。把图里已有的东西再描述一遍，模型会重画它，反而容易走样。

## 强弱对比
- 弱：「一个女孩在咖啡馆里，很温馨，电影感，4K，唯美。」没有动作、没有镜头、没有光源，模型只能给一个平均画面。
- 强：「冬天傍晚的老城区咖啡馆。25 岁女生，黑色长发扎低马尾，米色粗针毛衣。她双手捧着杯子吹了一下热气，低头抿一口，再抬眼看向窗外，嘴角轻轻一动。中近景，平视，固定机位。窗外暖色路灯从画右照进来，杯口的热气被照亮。环境声：低声交谈、杯碟轻碰，无音乐，无台词。」

## 长度和顺序（经验值）
- 5 秒写 2~3 个动作，10 秒写 3~5 个，多了会被合并或丢掉（动作写法见 [[motion-description]]）。
- 图生视频：英文 40~80 个词、中文 80~180 字通常够了（禁止项写在正文里时取上限）。文生视频要写全，英文 60~120 个词，中文相应更长。带时间轴的 10 秒表演镜头可以更长，但每句都要是摄影机拍得到的东西。
- 要删减时，先删形容词，再删图里已有的描述；主要动作、方向和结尾状态永远不删。
- 写在前面的分量更重：人物、动作、镜头放前面，风格放后面，限制放最后。

## 常见错误
- 堆形容词（唯美、高级、电影感、8K、大师之作）：只会把画面拉向平均（见 [[specificity]]）。
- 一条里写两种运镜（推近又环绕），或者写了切镜头（见 [[camera-terms-in-prompts]]）。
- 从长剧本里摘一个镜头，没写年代、地点和人物是谁，画面和前后镜头不搭。
- 情绪只写形容词（「她很伤心」），没写看得见的动作。
- 提示词里写的画幅和 `aspect_ratio` 不一致：会被拒绝。

## 在开拍里
- `ai_video(prompt, duration, aspect_ratio, images)`：时长和画幅用参数给，提示词里可以不写；要写就必须和参数一致。
- 多个镜头用 `ai_videos` 一次发出去，每条都是完整的提示词，人物描述和风格块逐字复用。
- 动手前先读 [[model-notes-muse]]；镜头从 [[shot-list]] 来，一行写一条。

<!-- en -->
A video prompt is a **shooting brief** for the actor and the camera operator, not a pile of adjectives. The model knows only what you wrote: leave out the era and you get an average era; leave out where the light comes from and you get average soft light. So every prompt should answer the eight questions below, in a fixed order.

## Eight blocks, in this order
| Block | What to write | Example |
|---|---|---|
| 1. One line | What this shot is | A night-shift nurse buying oden at a convenience store, late at night |
| 2. Person | Age as a number, 2–3 checkable features, each garment with colour and material | 28-year-old nurse, chin-length bob, light-blue scrubs under a grey down vest |
| 3. Place | Era, place, time, 2–3 concrete objects | Fridge glow, fog on the glass doors, a coin tray on the counter |
| 4. Action | 3–5 actions in order (for 10 s), down to the end state | Takes a paper cup, picks two pieces of radish, pauses over the broth, ends turning to the till with the cup |
| 5. Camera | Shot size, angle, one move with speed and end point | Medium shot at eye level, very slow push-in to a medium close-up, then holds |
| 6. Light | Which source, which side, what it hits | Greenish overhead tubes; the fridge light falls on her face from frame left |
| 7. Texture | Capture medium or style, one kind of flaw | Phone footage, fine grain in the shadows |
| 8. Sound | Ambience, effects tied to actions, music and lines or none | Fridge hum, broth bubbling, no music, no dialogue |

Add one line of constraints at the end if needed (see [[constraints-and-negatives]]).

**With a starting frame** (see [[starting-frame-first]]), blocks 2, 3, 6 and 7 are already in the picture. Write only what changes: the action, the camera, the sound, plus one line such as "face, clothes and light stay exactly as in the first frame". Describing what the image already shows makes the model redraw it, which is how drift starts.

## Weak vs strong
- Weak: "A girl in a café, cozy, cinematic, 4K, beautiful." No action, no camera, no light source, so the model returns an average picture.
- Strong: "An old-town café on a winter evening. A 25-year-old woman, long black hair in a low ponytail, oatmeal chunky-knit sweater. She holds the mug in both hands, blows across it once, sips with her head down, then lifts her eyes to the window and the corner of her mouth twitches. Medium close-up, eye level, locked-off camera. Warm streetlight from frame right catches the steam over the cup. Sound: low chatter, cups on saucers, no music, no dialogue."

## Length and order (rules of thumb)
- 2–3 actions in 5 s, 3–5 in 10 s; more get merged or dropped (see [[motion-description]]).
- Image-to-video: 40–80 words is usually enough. Text-to-video has to say everything: 60–120 words. A 10 s performance shot with a timeline can run longer, as long as every sentence is something a camera could record.
- When cutting, drop adjectives first, then whatever the image already shows. Never drop the main action, its direction, or the end state.
- Early words weigh more: person, action and camera first, style later, constraints last.

## Common mistakes
- Stacking adjectives (stunning, premium, cinematic, 8K, masterpiece): they pull the picture towards the average (see [[specificity]]).
- Two camera moves in one clip (push in and orbit), or a cut written into the clip (see [[camera-terms-in-prompts]]).
- Lifting one shot from a long script without its era, place and who the people are, so it doesn't match the shots around it.
- Emotion as an adjective ("she is sad") instead of visible actions.
- A ratio named in the prompt that differs from `aspect_ratio`: the request is refused.

## In 开拍
- `ai_video(prompt, duration, aspect_ratio, images)`: give duration and ratio as parameters; the prompt needn't repeat them, and if it does they must match.
- Send several shots at once with `ai_videos`, each a complete prompt, with the character description and style block pasted word for word.
- Read [[model-notes-muse]] before prompting; take the shots from the [[shot-list]], one row per prompt.
