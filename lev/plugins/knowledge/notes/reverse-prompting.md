---
id: reverse-prompting
title: 反推提示词
title_en: Reverse prompting
topic: viral
tags: [反推提示词, 提示词, 复刻]
sources: [raojiacui/prompt-lens, JuneYaooo/rea-video]
---
反推提示词，是把一个现成的镜头写成文字，让生成模型照着做出一个相似的**新**镜头。它分两步，而且要分开做：先**观察**，如实写下镜头里有什么；再**改写**，换成用户的主体和场景。跳过第一步直接写，得到的往往是模型自己的「平均画面」。

## 第一步：观察
1. **看多帧**：至少看镜头开头、中间、结尾三帧；镜头有没有动、人怎么动，只能从连续几帧里看出来，一张静帧看不出。
2. **按固定顺序写**：
   - 镜头：景别、角度、运动（不动就写固定镜头）；
   - 主体：是谁或什么，稳定的外观（衣服、颜色、材质）；
   - 动作：按先后写，大概在第几秒；
   - 场景：地点、时间、背景；
   - 光、色和质感：看到的是什么就写什么——手机实拍、胶片感、三维渲染、动画；不要默认加「电影感」「8K」；
   - 声音：环境声、人声、音效。
3. **写成一段完整的话**：不写「同参考图」，不列标签；看不到的镜头焦段、品牌、台词一律不编（见 [[video-prompt-anatomy]]、[[camera-terms-in-prompts]]）。

## 第二步：改写
- 景别、角度、运动、构图、时长都留下；主体、场景、品牌、人物、台词全部换成用户的（见 [[remake-not-copy]]）。
- 换了主体，动作要换成新主体做得到、又起同样作用的动作。

## 适配生成模型（开拍的视频模型）
- 一个镜头生成一段，2~10 秒；不要在一段里写硬切（见 [[one-shot-per-clip]]）。
- 10 秒大约容纳 3~5 个动作；模型往往比写的时间早一点做完。
- 先出起始帧，人物、衣服、构图才稳（见 [[starting-frame-first]]）；画面里不要字（见 [[no-text-in-generations]]）。
- 模型只知道提示词里写了什么：时代、地点、人物都要交代；和物体的互动按顺序一步步写。更多见 [[model-notes-muse]]。

## 例子（虚构）
观察：竖屏手机画面，中近景，略俯拍，镜头缓慢推近。一个穿灰色卫衣的年轻男子坐在书桌前，先低头看手机，随后抬头看向镜头，挑起眉毛。台灯暖光从左侧照来，背景是虚化的书架。安静的室内，只有轻微的键盘声。

改写（用户做手工蜡烛）：竖屏手机画面，中近景，略俯拍，镜头缓慢推近。一位穿米色针织衫的中年女性坐在木工作台前，先低头往玻璃杯里倒蜡，随后抬头看向镜头，微微一笑。窗外的自然光从左侧照来，背景是虚化的置物架和一排蜡烛。安静的室内，只有蜡液流动的轻响。

## 在开拍里
- 先 `ai_image(prompt, aspect_ratio="9:16")` 出起始帧，再 `ai_video(prompt, duration, aspect_ratio="9:16", images=[起始帧])`；一批镜头用 `ai_videos(clips)`。
- 原片镜头短于 2 秒的，生成 2~3 秒，剪辑时用片段的 `in` 和 `dur` 截取。
- 生成后和原镜头测得的时长、运动、构图对照，一次只改一处（见 [[prompt-iteration]]）。

<!-- en -->
Reverse prompting means writing an existing shot down in words so a generator can make a similar **new** shot. It has two steps, done separately: first **observe** and write down honestly what is in the shot; then **rewrite** it with the user's subject and setting. Skip the first step and you usually get the model's own "average picture".

## Step 1: observe
1. **Look at several frames**: at least the start, middle and end of the shot. Whether the camera moves and how people move can only be read from several frames in a row; a single still can't show it.
2. **Write in a fixed order**:
   - Shot: size, angle, movement (if it doesn't move, say static camera);
   - Subject: who or what, and the appearance that stays the same (clothes, colours, materials);
   - Action: in order, with roughly which second;
   - Setting: place, time of day, background;
   - Light, colour and medium: write what you see, whether phone footage, film look, 3D render or animation; don't add "cinematic" or "8K" by default;
   - Sound: ambience, voices, effects.
3. **Write one self-contained paragraph**: no "same as the reference", no tag lists; never invent a lens, brand or dialogue you can't see or hear (see [[video-prompt-anatomy]], [[camera-terms-in-prompts]]).

## Step 2: rewrite
- Keep the shot size, angle, movement, composition and length; replace the subject, setting, brands, people and dialogue with the user's (see [[remake-not-copy]]).
- With a new subject, change actions to ones the new subject can do that serve the same purpose.

## Fitting the generator (开拍's video model)
- One clip per shot, 2–10 seconds; no hard cuts written inside a clip (see [[one-shot-per-clip]]).
- About 3–5 actions fit in 10 seconds; the model tends to finish a little earlier than written.
- Make the starting frame first so people, clothes and framing stay steady (see [[starting-frame-first]]); no lettering in the picture (see [[no-text-in-generations]]).
- The model only knows what the prompt says: state the era, the place and who is there; spell out interactions with objects step by step. More in [[model-notes-muse]].

## Example (made up)
Observed: Vertical phone footage, medium close-up, slightly high angle, the camera slowly pushing in. A young man in a grey hoodie sits at a desk, first looking down at his phone, then looking up into the lens and raising his eyebrows. Warm desk-lamp light falls from the left; behind him a bookshelf is out of focus. A quiet room, only the faint sound of a keyboard.

Rewritten (the user makes handmade candles): Vertical phone footage, medium close-up, slightly high angle, the camera slowly pushing in. A middle-aged woman in a beige knit sweater sits at a wooden workbench, first looking down as she pours wax into a glass jar, then looking up into the lens with a small smile. Daylight from a window falls from the left; behind her a shelf and a row of candles are out of focus. A quiet room, only the soft sound of pouring wax.

## In 开拍
- First make the starting frame with `ai_image(prompt, aspect_ratio="9:16")`, then `ai_video(prompt, duration, aspect_ratio="9:16", images=[starting frame])`; for a batch of shots use `ai_videos(clips)`.
- When an original shot is shorter than 2 seconds, generate 2–3 seconds and trim it in the cut with the segment's `in` and `dur`.
- After generating, compare against the original shot's measured length, movement and framing, and change one thing at a time (see [[prompt-iteration]]).
