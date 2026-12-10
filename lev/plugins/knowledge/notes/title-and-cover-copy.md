---
id: title-and-cover-copy
title: 标题与封面文案
title_en: Titles and cover text
topic: story
tags: [标题, 封面, 发布]
sources: [liuhaisi2026212-maker/taishang-laojun, yaxeen/storytelling-skills, Jakeschincariol/youtube-agent-skill, kangarooking/viral-copywriting-skill, trustfuture/simon-skills, JuneYaooo/social-account-doctor, Xiangyu-CAS/xiaohongshu-ops-skill]
---
标题和封面字是视频的包装：在双列信息流（小红书、B 站、视频号、主页）里，它们决定点不点；在搜索里，标题决定搜不搜得到。全屏刷的抖音里，第一帧加画面大字就是封面，标题照样影响搜索。

## 先剪完，再起标题
剪完才知道视频真正给了什么，标题按实际内容写。标题要干三件事：**补全**视频里没说的信息，**制造期待**，**总结**这一条讲什么。再让它和观众有关系：认识的人（「马斯克」「某品牌」）、关心的事（「封号」「涨价」）、心里的想法（「其实我不想上班」）。

## 标题和封面分工
- 封面放物件和反差：最多两行、10 字以内，一个数字或一组对比（「400 → 20 万」）。
- 标题补上和观众的关系、没解开的问题。两者互补，不要一字不差地重复。
- 视频第一句话要对上标题，第一个画面要对上封面，否则就是骗点击（见 [[curiosity-gap]]）。

## 常用公式
| 公式 | 例子 |
|---|---|
| 数字加结果 | 「7 个月从 400 粉到 20 万，我只做对了一件事」 |
| 具体的苦恼加解法 | 「工资一发就花光？试试三个账户的分法」 |
| 朋友聊天：你 + 口语 + 感叹 | 「你一定要试试这样煮面，太香了」 |
| 新闻体：主角 + 时间 + 大事词 | 「刚刚，某某发布了第一款……」（只在真是新闻时用） |
| 不用 Y 也能 X | 「不用烤箱也能做的巴斯克蛋糕」 |
| 答不上来的为什么 | 「为什么电梯里都要装镜子？」 |

## 平台长度（2026 年的情况，发布前再核对）
- 小红书标题 20 字以内，核心搜索词放进前 10 个字。
- 抖音、快手、视频号标题 30 字以内；B 站 40 字以内比较好读。
- YouTube 标题最多 100 个字符，手机上大约只显示前 40~60 个，关键词放最前。
- TikTok、Reels 的文案第一行就是标题，后面的会被折叠。
- 封面：B 站和 YouTube 用 16:9，小红书用 3:4；竖屏封面在主页网格里会被裁掉上下一截，字放在中间偏上（见 [[covers-and-thumbnails]]）。

## 别被当成标题党
- 标题党就是开了缺口不关：平台看点进来之后的观看时长和满意度，货不对板的标题会被压。
- 不用「震惊」「必看」「全网最」这类词，不用绝对化用语，不把广告写成新闻。
- 小红书上，标题和封面尽量不直接点品牌名，用品类、场景或问题作主语（有点名品牌被下架的例子）。更多见 [[platform-rules]]。

## 改前改后
- 「AI 工具怎么选？看这一条就够了」→「做视频的 AI 工具，我最后只留了 3 个」
- 「震惊！原来押金还能这样」→「租房 5 年，我才知道押金可以这样要回来」

## 在开拍里
- `cut_export` 之后写发布文案（和视频同名的 .md）：每个平台给 3 个标题，推荐其中一个并说一句理由，标签和关键词见 [[titles-tags-seo]]。
- `works_update(video, title=…)` 设置作品显示的标题；`cover` 指定用第几秒的画面当封面，最好选第一帧带大字的那一秒（见 [[on-screen-text-hooks]]）。
- 需要单独的封面图，用 `ai_image` 生成不带字的画面（模型常把字写错，见 [[no-text-in-generations]]），封面字留给发布时再加。
- 拿不准哪个标题好，就做两版封面和标题让用户发出去对比（见 [[versions-and-ab]]）。

<!-- en -->
Titles and cover text are a video's packaging. In grid feeds (Xiaohongshu, Bilibili, YouTube home, profile pages) they decide whether people tap; in search, the title decides whether the video is found at all. In full-screen feeds like TikTok, the first frame and its on-screen text act as the cover, and the title or caption still drives search.

## Edit first, then title it
Only after cutting do you know what the video actually delivers, so write the title from that. A title has three jobs: **fill in** what the video doesn't say, **build expectation**, and **sum up** what this video is. Then tie it to the viewer: a person they know ("Elon Musk", a brand), something they care about ("account banned", "price hike"), or a thought they've had ("I don't actually want a job").

## Split the work between title and cover
- The cover carries the object and the contrast: two lines at most, about four words, one number or one comparison ("400 → 200K").
- The title adds the viewer's stake and the open question. They complement each other rather than repeat word for word.
- The video's first sentence must echo the title and its first image must match the cover; otherwise it's clickbait ([[curiosity-gap]]).

## Formulas
| Formula | Example |
|---|---|
| Number plus result | "400 to 200K followers in 7 months. I got one thing right." |
| A specific pain plus the fix | "Broke two days after payday? Try the three-account split." |
| Friend talk: you + plain words + feeling | "You have to try cooking noodles this way. So good." |
| News style: who + when + a big-news word | "Just announced: [brand]'s first..." (only when it really is news) |
| X without Y | "Basque cheesecake, no oven needed" |
| A why they can't answer | "Why does every elevator have a mirror?" |

## Platform lengths (as of 2026; check before posting)
- YouTube titles allow 100 characters, but phones show only about the first 40–60, so lead with the keyword.
- TikTok and Reels: the first line of the caption works as the title; the rest is folded away.
- Xiaohongshu titles stay within 20 Chinese characters with the main search term in the first 10; Douyin, Kuaishou and WeChat Channels within 30; Bilibili reads best within 40.
- Covers: 16:9 for YouTube and Bilibili, 3:4 for Xiaohongshu. Profile grids crop the top and bottom of vertical covers, so keep the text a little above centre ([[covers-and-thumbnails]]).

## Don't get treated as clickbait
- Clickbait is a gap that never closes. Platforms watch how long people stay after the click and how satisfied they are, and they push down titles the video doesn't live up to.
- Skip "SHOCKING", "must watch", "best on the internet", unprovable superlatives, and ads dressed up as news.
- On Xiaohongshu, avoid naming brands in the title and cover where you can; make a category, a situation or a question the subject (brand-named posts have been taken down there). More in [[platform-rules]].

## Before and after
- "How to pick AI tools? This is all you need" → "I tried every AI video tool. I kept three."
- "SHOCKING deposit trick!" → "Five years of renting before I learned how to get my deposit back"

## In 开拍
- After `cut_export`, write the publishing copy (the .md named like the video): three titles per platform, one recommended with a one-line reason; tags and keywords are in [[titles-tags-seo]].
- `works_update(video, title=…)` sets the title shown for the work; `cover` picks the second whose frame becomes the cover, ideally a frame from the opening with its big text ([[on-screen-text-hooks]]).
- When a separate cover image is needed, generate the picture without text using `ai_image` (models often garble lettering; see [[no-text-in-generations]]) and add the words when publishing.
- When unsure which title works, make two covers and titles for the user to post and compare ([[versions-and-ab]]).
