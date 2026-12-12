---
id: constraints-and-negatives
title: 限制与禁止项
title_en: Constraints and negatives
topic: prompt
tags: [禁止项, 限制, 提示词]
sources: [wuwangzhang1216/DirectorSKILL, masonmosen/muse-video-prompt-skill, LearnPrompt/awesome-seedance, liangdabiao/make-prompt-seedance2]
---
开拍用的视频和图片模型没有单独的「负面提示词」栏，写进去的每个字都会被当成描述。写「不要红伞」，模型读到「红伞」，有时反而画出一把红伞。所以限制要**先写成正面的事实**，再加一小段点名具体问题的禁止项。

## 先写正面事实
| 不要这样写 | 改成 |
|---|---|
| 不要有路人 | 街上只有她一个人 |
| 不要开门 | 门始终关着 |
| 不要有字 | 招牌是空白的木牌，墙上没有任何海报 |
| 不要太亮 | 房间很暗，只有台灯照亮桌面 |
| 不要换衣服 | 她全程穿着同一件灰色卫衣 |

## 再加 4~6 条禁止项
- 放在提示词**最后**，单独一行。放在开头，被禁止的东西反而占了最显眼的位置。
- 只写这个镜头真会出的问题，4~6 条就够。几十条的长单子会稀释，哪条都不管用。
- 点名具体的东西，不写类别。「不要现代物品」模型没法执行；「没有塑料制品、没有印刷招牌、没有日光灯」可以。
- 常用的几类，按镜头挑两三类：
  - 文字：画面中不出现任何文字、字幕、Logo、水印（见 [[no-text-in-generations]]）。
  - 数量：画面里始终只有一只狗，不出现第二只。
  - 切镜：一个连续镜头，不切换画面。
  - 长相：不换脸，五官比例不变，发型和衣服不变（见 [[character-consistency]]）。
  - 手：手指数量正常，不粘连、不变形。
  - 运镜：镜头不摇、不晃、不推拉。禁止动作不会召唤出东西，可以放心写。
  - 质感：手机感的镜头写「不要美颜磨皮、不要稳定器的顺滑感、不要 HDR」（见 [[realism-imperfections]]）。
- **关键的限制单独成段，语气加重**。测试里提示词写了「男友本人绝不入镜」，第 5 秒和第 8 秒他的肩膀还是大面积入镜；那次的结论是：关键限制要单独成段、写成强约束，一句带过会被忽略。光靠文字不够时，用首帧把画面定住（见 [[starting-frame-first]]）。

## 和正文一致
禁止项不能和正文打架：正文写「霓虹招牌闪烁」，禁止项又写「不要文字」，模型两头为难。画面本来就不可能出现的东西不用禁止：室内固定特写不用写「不要无人机」。

## 例子
「限制：画面里只有她一个人；不出现文字、Logo、水印；不换脸，衣服不变；一个连续镜头。」

## 被拒绝时
- `upstream_rejected`：生成方拒绝了。先看它的回复属于哪一种：说限流、繁忙的，过一两分钟原样再发；说提示词前后矛盾的，留下用户要的那一半；其余多半是内容审核，只缩短或换说法没用，要找出它不接受的是什么（它提议换的衣服、场景、主体往往就是答案，参考图也算），真的改掉再发。连续三次被拒就停下，让用户选。
- `content_policy_violation`：文字没通过安全检查。**不要自动重试**（反复失败会让密钥被封），告诉用户。
- 常见原因：真人照片、名人、未成年人、暴力和身体暴露的描写。

## 常见错误
- 只写禁止项，不写正面事实。
- 禁止项写在开头，或者写了二十条。
- 一条禁止项写了还是出问题，就继续加长、加感叹号。应该换个拍法（见 [[prompt-iteration]]）。

## 在开拍里
- 写在 `ai_image` 和 `ai_video` 的 `prompt` 末尾。
- 产品镜头的限制见 [[product-shots-ai]]；别的模型有单独的负面提示词栏时怎么写，见 [[model-notes-others]]。

<!-- en -->
The video and image models in 开拍 have no separate negative-prompt field: every word you write is read as description. Write "no red umbrella" and the model reads "red umbrella", and sometimes draws one. So write constraints **as positive facts first**, then add a short list of named exclusions.

## Positive facts first
| Instead of | Write |
|---|---|
| no passers-by | she is the only person on the street |
| don't open the door | the door stays closed throughout |
| no text | the signs are blank wooden boards; the walls have no posters |
| not too bright | the room is dark; only a desk lamp lights the table |
| don't change clothes | she wears the same grey hoodie throughout |

## Then 4–6 named exclusions
- Put them **last**, on their own line. At the start, the forbidden things take the most prominent position.
- Only the problems this shot can really have: 4–6 items. A list of thirty dilutes until none of them holds.
- Name things, not categories. "Nothing modern" can't be executed; "no plastic, no printed signs, no fluorescent tubes" can.
- Common groups; pick two or three per shot:
  - Text: no text, subtitles, logos or watermarks anywhere (see [[no-text-in-generations]]).
  - Count: exactly one dog in frame throughout, no second dog.
  - Cuts: one continuous shot, no cuts.
  - Identity: no face change, same proportions, same hair and clothes (see [[character-consistency]]).
  - Hands: normal number of fingers, no fused or warped fingers.
  - Camera: the camera does not pan, shake, push or pull. Forbidding operations summons nothing, so this is safe.
  - Finish: for phone-style shots, "no beauty filter or skin smoothing, no stabiliser glide, no HDR" (see [[realism-imperfections]]).
- **Give critical constraints their own paragraph, stated firmly.** In one test the prompt said the boyfriend filming never appears, and his shoulder still filled part of the frame at 5 s and 8 s; the lesson drawn was that a critical constraint needs its own emphatic paragraph, because a passing clause gets ignored. Where words aren't enough, pin the picture with a starting frame (see [[starting-frame-first]]).

## Keep it consistent with the prompt
Exclusions must not contradict the description: "flickering neon signs" in the body and "no text" at the end leaves the model stuck between them. Don't forbid what the shot already rules out: a locked indoor close-up doesn't need "no drone".

## Example
"Constraints: she is the only person in frame; no text, logos or watermarks; same face and same clothes throughout; one continuous shot."

## When a request is refused
- `upstream_rejected`: the generator refused it. See which kind its reply is: busy or rate-limited: send the same again in a minute or two; a contradiction in the prompt: keep the half the user asked for; anything else is usually content review, where shortening or rewording doesn't help: find what it objects to (the clothes, setting or subject it offers to change is usually it, and reference images count too), really change that, then send again. After three refusals in a row, stop and let the user choose.
- `content_policy_violation`: the text failed the safety check. **Don't retry automatically** (repeated failures can get the key banned); tell the user.
- Usual causes: photos of real people, celebrities, minors, violence, nudity.

## Common mistakes
- Only exclusions, no positive facts.
- Exclusions at the start, or twenty of them.
- When an exclusion doesn't hold, making the list longer and louder. Change how the shot is staged instead (see [[prompt-iteration]]).

## In 开拍
- Constraints go at the end of the `prompt` in `ai_image` and `ai_video`.
- Constraints for product shots: [[product-shots-ai]]; writing for models that do have a negative field: [[model-notes-others]].
