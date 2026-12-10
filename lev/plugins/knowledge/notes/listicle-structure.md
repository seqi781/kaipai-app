---
id: listicle-structure
title: 清单体结构
title_en: List structure
topic: story
tags: [清单, 盘点, 结构]
sources: [vyralcontent/content-skills, Alisa0808/vox-director, Jakeschincariol/instagram-agent-skill, nexu-io/openmotion]
---
清单体就是「N 个……」：N 个技巧、N 个错误、N 个好去处、N 款产品。好做、好懂、好收藏，数字本身就在承诺进度。难点在中段：条目一多，观众就开始划走或往后拖。排好顺序、给每条一样的节奏，是清单体的全部功夫。

## 什么时候用
- 适合：技巧、工具、地点、避坑、产品盘点、排行（排行榜见 [[top-n-countdown]]）。
- 不适合：条目之间互相依赖（那是步骤，用 [[tutorial-howto]]）；真正有料的只有一两条，硬凑成五条。

## 怎么做
1. **钩子说数字加承诺**：「5 个让出租屋显大的办法」，再加一句点名最好的那条：「第 5 个几乎不花钱」（更多句式见 [[hook-formulas]]）。
2. **排序**：第二强的放第一条，接住开头刚留下的人；最强的放最后，让观众有东西可等；弱的夹在中间。凑数的条目直接删，宁可 3 条不要 5 条。
3. **条数**：短视频 3 条或 5 条最常见（经验之谈）。一条至少 4 秒才看得懂，超过 12 秒就开始拖。
4. **计数器**：每条一出来就在固定位置显示「1/5」或「No.3」，位置、字号、样式全程不变。排名用倒数（5 到 1），技巧用正数。
5. **每条同一个结构**：编号加关键词（字）→ 一个画面展示 → 一句为什么或怎么做 → 一眼结果。镜头运动也每条一样，到最后一条再变：放慢、换景别、音乐变化，让压轴的感觉出来。
6. **结尾**：一屏回顾全部条目（最适合截图和收藏），再提一个动作，清单最适合让人「收藏」（见 [[call-to-action]]）。

## 时间分配
| 总长 | 条数 | 钩子 | 每条 | 结尾 |
|---|---|---|---|---|
| 30 秒 | 3 | 0~3 秒 | 约 7 秒 | 最后 3~6 秒 |
| 45 秒 | 5 | 0~3 秒 | 约 7 秒，最后一条约 9 秒 | 最后 5 秒 |
| 60 秒 | 5 | 0~4 秒 | 约 9~10 秒 | 最后 6~8 秒 |

## 例子：45 秒，出租屋显大
| 秒 | 内容 |
|---|---|
| 0~3 | 「5 个让出租屋显大的办法，第 5 个几乎不花钱。」 |
| 3~10 | 1/5 镜子对着窗：挂之前、挂之后 |
| 10~17 | 2/5 换高腿家具，让地面露出来 |
| 17~24 | 3/5 窗帘杆装到贴着天花板 |
| 24~31 | 4/5 全屋灯泡换成同一个色温 |
| 31~40 | 5/5 把地上的东西全收起来：放慢、音乐停一拍、最大的前后对比 |
| 40~45 | 五条一屏回顾：「收藏，下次搬家用得上。」 |

## 常见错误
- 为了凑整数加水货条目，观众会在那一条划走。
- 每条都一样强，或者最强的那条埋在中间，没有东西可等。
- 没有计数器，看到一半不知道还剩几条。
- 第 1 条之前铺垫太久，或者每条讲 20 秒。
- 计数器和标题一会儿左上一会儿居中，画面乱。

## 在开拍里
- 每条做成 1~2 个片段；计数器用文字叠加层（`kind: "text"`，`style: "label"`，固定 `pos`），或者片段的 `text` 配 `text_style: "label"`。
- 有人出镜讲的清单，每条之间回到人脸，再切示范镜头，不要做成幻灯片。
- 结尾回顾用 Remotion 的 `key-points`（最多 5 条，每条 12 字以内）；长一点的视频每条开头用 `chapter-card`，`kicker` 写「No.3」。全片用同一个主题（见 [[remotion-templates-and-themes]]）。
- 剪完对照 [[retention-curve]]：哪一条掉人，就把它缩短、换掉或挪到中间。

<!-- en -->
A list video is "N things": N tips, N mistakes, N places, N products. Lists are easy to make, easy to follow and easy to save, and the number itself promises progress. The hard part is the middle: the more items, the more viewers swipe or skip ahead. Getting the order right and giving every item the same rhythm is the whole craft.

## When to use it
- For tips, tools, places, mistakes to avoid, product roundups and rankings (rankings: [[top-n-countdown]]).
- Not when items depend on each other (those are steps: [[tutorial-howto]]), nor when only one or two items are any good and the rest pad it to five.

## How
1. **The hook gives the number and the promise**: "5 ways to make a small apartment look bigger", plus a line flagging the best one: "Number 5 costs almost nothing." (More lines in [[hook-formulas]].)
2. **Order**: put the second-best item first to catch the people the hook just kept; put the best last so there's something to wait for; tuck the weaker ones in the middle. Delete filler: three solid items beat five padded ones.
3. **How many**: 3 or 5 are the usual counts for shorts (a rule of thumb). An item needs at least 4 seconds to be understood and starts to drag past 12.
4. **A counter**: as each item appears, show "1/5" or "No. 3" in a fixed spot, with the same size and style throughout. Count down (5 to 1) for rankings, up for tips.
5. **One structure per item**: number and keyword on screen → one shot showing it → one line on why or how → the result at a glance. Repeat the same camera move for each item and break it only on the last: slow down, change the framing, shift the music, so the finale feels like one.
6. **Ending**: one screen recapping every item (the one people screenshot and save), then a single ask; lists suit "save this" best ([[call-to-action]]).

## Timing
| Length | Items | Hook | Per item | Ending |
|---|---|---|---|---|
| 30 s | 3 | 0–3 s | about 7 s | last 3–6 s |
| 45 s | 5 | 0–3 s | about 7 s, the last about 9 s | last 5 s |
| 60 s | 5 | 0–4 s | about 9–10 s | last 6–8 s |

## Example: 45 seconds, a bigger-looking rental
| Seconds | Content |
|---|---|
| 0–3 | "5 ways to make a rental look bigger. Number 5 costs almost nothing." |
| 3–10 | 1/5 A mirror facing the window: before and after |
| 10–17 | 2/5 Furniture on tall legs, so the floor shows |
| 17–24 | 3/5 Curtain rods mounted right under the ceiling |
| 24–31 | 4/5 Every bulb in the flat at the same colour temperature |
| 31–40 | 5/5 Clear everything off the floor: slower, the music drops for a beat, the biggest before/after |
| 40–45 | All five on one recap screen: "Save this for your next move." |

## Common mistakes
- Padding to reach a round number: viewers swipe on the weak item.
- Every item equally strong, or the best one buried in the middle with nothing to wait for.
- No counter, so halfway through nobody knows how many are left.
- A long warm-up before item 1, or 20 seconds per item.
- The counter and titles jumping between the top-left and the centre.

## In 开拍
- Make each item 1–2 segments. Show the counter with a text overlay (`kind: "text"`, `style: "label"`, a fixed `pos`) or the segment's `text` with `text_style: "label"`.
- In a list someone presents on camera, come back to their face between items before cutting to the demo shot, so it doesn't turn into a slideshow.
- For the recap use Remotion's `key-points` (up to 5 points, short ones); in longer videos open each item with a `chapter-card` whose `kicker` reads "No. 3". Keep one theme for the whole video ([[remotion-templates-and-themes]]).
- After cutting, check against [[retention-curve]]: if people leave on one item, shorten it, swap it or move it to the middle.
