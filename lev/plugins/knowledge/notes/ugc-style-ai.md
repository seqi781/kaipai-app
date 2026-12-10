---
id: ugc-style-ai
title: UGC 自拍感
title_en: UGC-style generation
topic: prompt
tags: [UGC, 自拍, 种草]
sources: [LearnPrompt/awesome-seedance, AKCodez/higgsfield-claude-skills, masonmosen/muse-video-prompt-skill]
---
UGC（用户自己拍的内容）好看在「不像广告」：手机前置摄像头、家里的光、随口说的话。用 AI 生成这种镜头，难点是把模型默认的精致感关掉。

## 什么时候用
- 用：种草、测评、开箱、「我最近发现了……」、生活分享类的短视频和广告。
- 注意：生成的「真人推荐」也是 AI 内容，多数平台要求标注（2026 年的情况，见 [[platform-rules]]）。不要让生成的人冒充真实用户、说产品做不到的效果，不要用真人的脸。

## 画面
1. **机位**：二选一。自拍：手机前置摄像头，手臂伸直的距离，略高于视线，竖屏。架拍：手机架在桌上，人坐着对镜头说话，写「画面里不出现手机或相机」。
2. **手持的物理**：每次晃动都有原因：拿起来、换手、走路、转过去给你看东西（见 [[handheld]]）。写「轻微的手持晃动，走路时随步子上下起伏」。
3. **手机的瑕疵**：前置镜头的轻微广角变形、逆光时脸偏暗、自动曝光忽明忽暗、快速移动时的拖影（见 [[realism-imperfections]]）。
4. **地方**：卧室、厨房、车里、楼下便利店，带着生活痕迹。不要影棚，不要样板间。
5. **构图不完美**：头顶被裁掉一点，人不完全居中；最近到胸部以上。
6. **人**：素颜或淡妆，头发随意，家居服；写清成年的具体年龄。

## 说话
- 口吻是第一人称的感受，像给朋友发语音：「我真的没想到……」「你看这个……」。不要广告词（「采用先进科技」）。
- 台词短，一条一句，中文 12 个字以内，可以说一半停住；名字和数字放字幕（见 [[dialogue-and-lipsync]]）。
- 写「自然的口型，说话时有小停顿和手势」。

## 种草的节拍（15~25 秒，拆成 4~5 条）
| 节拍 | 镜头 | 内容 |
|---|---|---|
| 钩子 | 自拍近景 | 一句感受：「这个我已经回购三次了」 |
| 问题 | 自拍或场景 | 以前的麻烦 |
| 展示 | 手拿产品的近景 | 打开、用一下，用第一人称说感受 |
| 结果 | 自拍 | 用完以后的样子 |
| 收尾 | 产品单独一个干净镜头，再接人拿着产品看镜头 | 留出放字的空间 |

## 例子
「竖屏，手机前置摄像头自拍，手臂伸直的距离，略高于视线，轻微手持晃动。28 岁女生坐在出租屋的飘窗上，素颜，头发随手扎起，灰色家居服。下午的阳光从她身后的窗户照进来，脸有点暗，自动曝光慢慢调亮。她举起一个白色保温杯晃了晃，凑近镜头，笑着用普通话说：『这个我真的天天带。』说完把杯子拿远一点，画面跟着晃了一下。环境声：楼下的车声，杯子里的水声，无音乐。不要美颜，不要稳定器的顺滑感，画面里没有文字。」

## 常见错误
- 写「高质量 UGC 风格」：一句空话，模型还是给你精致的广告感。
- 自拍感的画面配上影棚光和浅景深。
- 台词像广告文案，一听就假。

## 在开拍里
- 用 `ai_videos` 生成，`aspect_ratio: "9:16"`，每条 5~8 秒；人物先出首帧锁住（见 [[character-consistency]]）。
- 剪辑单设 `keep_audio: 1`，保留片段里说话的声音；字幕用 `"captions": "auto"`（先 `transcribe`）。节奏和结构参考 [[unboxing-review]] 和 [[talking-head]]；第一人称视角的做法见 [[pov-video]]。

<!-- en -->
UGC (user-generated content) works because it doesn't look like an ad: a phone's front camera, the light at home, words said off the cuff. Generating it with AI is mostly a matter of switching off the model's default polish.

## When to use it
- Yes: product recommendations, reviews, unboxings, "I just found…" videos, everyday-life shorts and ads.
- Careful: a generated "real person" recommending something is still AI content, and most platforms require a label (as of 2026; see [[platform-rules]]). Don't let a generated person pose as a real customer or claim results the product can't deliver, and don't use a real person's face.

## Picture
1. **Camera**: pick one. Selfie: phone front camera at arm's length, slightly above eye level, vertical. Propped: the phone stands on a table and the person talks to it; write "no phone or camera visible in frame".
2. **Handheld physics**: every shake has a cause: picking it up, switching hands, walking, turning to show something (see [[handheld]]). Write "slight handheld sway, bobbing with each step when walking".
3. **Phone flaws**: slight wide-angle distortion of the front camera, a face too dark against the window, auto-exposure pumping, smear in fast movement (see [[realism-imperfections]]).
4. **Places**: bedroom, kitchen, car, the corner shop downstairs, with signs of life. No studios, no show homes.
5. **Imperfect framing**: the top of the head slightly cut, the person not quite centred; no closer than chest up.
6. **People**: no make-up or light make-up, messy hair, loungewear; state a specific adult age.

## Speech
- First-person feelings, like a voice note to a friend: "I honestly didn't expect…", "look at this…". No ad copy ("featuring advanced technology").
- Short lines, one sentence per clip, under 8 words, fine to trail off; names and numbers go in captions (see [[dialogue-and-lipsync]]).
- Write "natural lip movement, small pauses and hand gestures while talking".

## Beats of a recommendation (15–25 s, as 4–5 clips)
| Beat | Shot | Content |
|---|---|---|
| Hook | Selfie close-up | One feeling: "I've rebought this three times" |
| Problem | Selfie or scene | The old hassle |
| Show | Close-up of the product in hand | Open it, use it, say how it feels in first person |
| Result | Selfie | How things are after |
| Close | The product alone in a clean shot, then the person holding it to camera | Leave room for text |

## Example
"Vertical, phone front-camera selfie at arm's length, slightly above eye level, slight handheld sway. A 28-year-old woman sits on the window seat of a rented flat, no make-up, hair tied up loosely, grey loungewear. Afternoon sun comes through the window behind her, so her face is a little dark and auto-exposure slowly brightens it. She lifts a white insulated bottle, gives it a shake, leans into the lens and says with a smile, in English: 'I take this literally everywhere.' Then she pulls the bottle back and the frame wobbles. Sound: traffic below, water sloshing in the bottle, no music. No beauty filter, no stabiliser glide, no text in frame."

## Common mistakes
- "High-quality UGC style": an empty phrase; the model still gives you a polished ad.
- A selfie look combined with studio lighting and shallow depth of field.
- Lines that sound like ad copy, which ring false at once.

## In 开拍
- Generate with `ai_videos`, `aspect_ratio: "9:16"`, 5–8 s per clip; lock the person with a starting frame first (see [[character-consistency]]).
- In the cut, set `keep_audio: 1` to keep the voices in the clips, and use `"captions": "auto"` for subtitles (run `transcribe` first). For pacing and structure see [[unboxing-review]] and [[talking-head]]; for first-person views see [[pov-video]].
