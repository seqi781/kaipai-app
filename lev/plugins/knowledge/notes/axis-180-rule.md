---
id: axis-180-rule
title: 轴线规则
title_en: The 180-degree rule
topic: camera
tags: [轴线, 方向, 连贯]
sources: [wuwangzhang1216/DirectorSKILL, liyue-aigc/seedance-2-5-video-director, masonmosen/muse-video-prompt-skill]
---
在两个对话的人之间，或者沿着一个人运动的方向，画一条看不见的线，所有机位都放在线的同一侧：A 始终在左、看向右，B 始终在右、看向左，一辆车始终从左往右开。机位一越过这条线（越轴），左右就反了，观众会愣一下：他怎么转身了？两人怎么换位置了？

## 两种轴线
- **关系轴线**：两人之间的连线。决定谁在画面左边、谁在右边、视线朝哪（见 [[shot-reverse-shot]]）。
- **运动轴线**：沿着运动的方向。决定人和车在画面里朝哪边走。

## 运动方向
- 一段旅程的方向要一致：一直从左往右，观众才觉得他在往前走。经验上，从左往右常读作出发、前进，从右往左读作回来、受阻（这是习惯，不是定律）。
- 出画和入画要接上：上一个镜头从画面右侧出去，下一个镜头就从画面左侧进来。
- 朝镜头走来、背对镜头走远是中性的，可以把方向「清零」，下一个镜头的方向可以重新开始。
- 追逐戏里，追的人和被追的人朝同一个方向跑；方向一反，看起来像两人迎面冲过来。

## 可以越轴的时候
- 人在画面里走过了这条线。
- 摄影机在画面里移动、越过了这条线，观众看到了这个过程。
- 中间插一个正对轴线的中性镜头（正面或正背面）。
- 插一个细节，再用一个新的全景重新交代位置（见 [[establishing-shot]]）。
- 故意越轴：表示迷失、关系破裂、权力反转。要有理由，而且只用一次。
三个人时，轴线跟着当下最重要的那一对人走。

## 30 度规则
同一个主体前后两个镜头，角度至少差 30 度，或者景别至少差两级，否则像画面跳了一下（跳剪）。

## 生成时
模型不知道你的空间关系：每一条都是独立生成的，它不记得上一条里谁在左边。所以每一条都要写清画面位置和方向：
- 只写「她走远了」，方向交给了模型。要写：
  - 中文：「她从画面左侧走向画面右侧，从右边完全走出画面，只留下空荡的门口。」
  - 英文：「She walks from frame left toward frame right and exits fully at frame right, leaving the empty doorway.」
- 下一条接上：
  - 中文：「画面开始时是空的走廊，她从画面左侧走进来。」
  - 英文：「The frame opens on the empty corridor; she enters from frame left.」
- 对话的每一条都写「在画面左三分之一，四分之三侧脸，看向画面右侧画外」。
- 换角度时别写「向左转 30 度」，写看得见的结果：「现在从她的侧面拍，窗户在她身后」。
- 最宽容的接缝：一个人的身体从镜头前擦过，前后两条怎么接都顺。

## 竖屏和横屏
竖屏横向窄，左右的出画入画一眨眼就完成，方向不如横屏显眼；竖屏里人多是朝镜头走来或走远，沿纵深走本来就是中性方向，越轴的麻烦少。横屏的横向运动长，方向错了一眼就看得出来。

## 常见错误
- 两人都看向画面右边，像在跟同一个人说话。
- 车在这一条里往左开，下一条往右开。
- 正反打两条分别生成，却没写谁在左谁在右。

## 在开拍里
发现越轴了：在两段之间插一个 0.8 到 1.5 秒的中性镜头或细节（见 [[insert-and-detail-shots]]），或者插一个新的全景；更彻底的办法是写清方向，重新生成那一条。淡入淡出（`trans: "fade"`）盖不住越轴。方向一致的两条跟拍，在动作中切最顺（见 [[cut-on-action]]）；镜头之间的其他连贯问题见 [[continuity]]。

<!-- en -->
Draw an invisible line between two people talking, or along the direction someone is moving, and keep every camera on one side of it: A always on the left looking right, B always on the right looking left, a car always driving left to right. Once the camera crosses the line, left and right flip and viewers stumble: did he turn around? Did they swap places?

## Two kinds of line
- **The line of a relationship** runs between two people. It decides who is on the left of the frame, who on the right, and which way they look (see [[shot-reverse-shot]]).
- **The line of motion** runs along the direction of travel. It decides which way people and cars move across the frame.

## Screen direction
- Keep a journey's direction consistent: always left to right, and viewers feel the person is making progress. By habit, left to right tends to read as setting out or moving forward, and right to left as coming back or meeting resistance (a convention, not a law).
- Match exits and entrances: exit frame right in one shot, enter from frame left in the next.
- Walking toward the camera or away from it is neutral and resets direction; the next shot can start fresh.
- In a chase, pursuer and pursued run the same way; reverse one and they seem to charge at each other.

## When crossing is fine
- The person walks across the line on screen.
- The camera moves across the line on screen, and viewers see it happen.
- A neutral shot straight down the line (head-on or from directly behind) sits in between.
- An insert, followed by a new wide that re-establishes positions (see [[establishing-shot]]).
- Crossing on purpose: disorientation, a relationship breaking, power reversing. Have a reason, and do it once.
With three people, the line follows whichever pair matters most at that moment.

## The 30-degree rule
Between two consecutive shots of the same subject, change the angle by at least 30 degrees or the size by at least two steps; otherwise the picture seems to jump (a jump cut).

## When generating
The model doesn't know your geography: each clip is generated on its own, with no memory of who was on the left last time. So write the screen position and direction into every clip:
- "She walks away" leaves the direction to the model. Write instead:
  - English: "She walks from frame left toward frame right and exits fully at frame right, leaving the empty doorway."
  - Chinese: 「她从画面左侧走向画面右侧，从右边完全走出画面，只留下空荡的门口。」
- And the next clip picks it up:
  - English: "The frame opens on the empty corridor; she enters from frame left."
  - Chinese: 「画面开始时是空的走廊，她从画面左侧走进来。」
- In dialogue, give every clip something like "on the left third, three-quarter profile, looking off-screen right".
- When changing angle, don't write "turn 30 degrees left"; write the visible result: "now seen from her side, with the window behind her".
- The most forgiving seam: someone's body wiping past the lens joins almost any two clips.

## Vertical and horizontal
A vertical frame is narrow, so exits and entrances happen in a blink and direction shows less than in 16:9; people in 9:16 mostly walk toward or away from the camera, a neutral direction, so line problems are rarer. In 16:9 sideways movement is long and a wrong direction is obvious at once.

## Common mistakes
- Both people looking toward frame right, as if talking to the same third person.
- A car driving left in one clip and right in the next.
- Generating the two sides of a conversation separately without saying who is on the left.

## In 开拍
When a crossing slips in, put a 0.8 to 1.5 second neutral shot or detail between the two segments (see [[insert-and-detail-shots]]), or a new wide; the thorough fix is to regenerate that clip with the direction written out. A dissolve (`trans: "fade"`) doesn't hide a crossed line. Two follow shots going the same way cut best in the middle of a movement (see [[cut-on-action]]); other continuity problems between shots: [[continuity]].
