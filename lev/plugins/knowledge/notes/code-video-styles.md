---
id: code-video-styles
title: 代码视频风格
title_en: Code-made video styles
topic: motion
tags: [代码动画, 画风, 风格库]
sources: [lemomo-ai/lemo-opuscar, XiaoyeCodes/code-animation-prompts, Moessif/code-video-showcase, motion-canvas/examples]
---
代码视频的每一帧都由代码画出来（HTML、CSS、SVG、Canvas、WebGL），不拍、也不靠 AI 生成。它的长处是**准确**：文字一个不错、数字和图表精确、每次渲染完全一样、改一句话只要重渲。短处是画不出真实的人和场景，角色表演也难。

## 代码还是 AI 生成
| 需要 | 用代码 | 用 AI 生成 |
|---|---|---|
| 准确的文字、数字、图表、界面 | 适合 | 字常常乱码 |
| 真人、真实地点、情绪 | 做不到 | 适合 |
| 每集都用的系列模板 | 适合 | 每次都会有偏差 |
| 风格化的图形（火柴人、像素、蓝图） | 适合 | 也可以 |
最常见的是混用：AI 生成背景和角色，代码在上面画文字、箭头、图表。

## 有哪些画风
开源的代码画风库按「画面看起来像什么」分类，挑几类常用的（括号里是适合的题材）：
| 类别 | 例子 |
|---|---|
| 速写板书 | 白板讲解、火柴人讲解、黑板粉笔（讲解、网课、科普、辟谣） |
| 平面排版 | 瑞士动态排版、文字闪切、60 年代间谍片头（品牌、片头、宣言片、预告） |
| 传统工艺、中国风 | 水墨、红色窗花剪纸、皮影（武侠、春节、民间故事、文化品牌） |
| 胶片录像 | 1920 年代默片、CRT 字符终端、老胶片、信号故障（复古、科幻、开发者工具） |
| 剪辑纪实 | 1920 年代新闻影片、字幕新闻（历史、社会新闻、静音也能看懂的数据短片） |
| 屏幕界面 | 像素小人录屏、科幻全息界面（产品教程、功能发布） |
| 线稿图解 | 工程蓝图、产品拆解（硬件发布、参数讲解） |
| 游戏、发光线条 | 16-bit 像素 RPG、霓虹灯管（游戏、怀旧、夜生活、开业） |
| 微缩、印刷 | 移轴微缩、孔版印刷（城市宣传、独立品牌） |
| 数据地图 | 数据叙事、立体地图解说（数据新闻、地缘、报告） |
还有「整段怎么动」的动态风格：苹果发布会风、3Blue1Brown 式数学动画、歌词卡点、Logo 拼出来、一镜到底。电影画面的风格见 [[film-styles-library]]，讲解动画的几种画风见 [[explainer-animation]]。

## 怎么选
1. 先看内容：讲什么、给谁看、在哪个平台。
2. 再看哪样必须准确：文字和数据多，就用代码。
3. 一条视频只用一种画风，配色、线条、字体都照它来。
4. 风格要服务内容：水墨讲武侠很对，讲显卡就别扭。
5. 文字是主角的风格（文字闪切、瑞士排版）怎么排字，见 [[kinetic-typography]]。

## 常见错误
- 为了酷选画风，和题材不搭。
- 一条片子里画风换来换去。
- 只抄了样子（颜色、字体），没学它的节奏和镜头语言。
- 拿不允许商用的素材直接用在商业视频里。

## 在开拍里
- 代码画风在开拍里写成 Remotion 组件：`.lev/motion/<Name>.tsx`，所有动作都由帧号驱动（见 [[remotion-basics]]），画布内容用 SVG 或 CSS 画。
- 找参考：`kb_search("whiteboard explainer", where="sources")`，再 `kb_read` 它的风格说明（配色、线条、字体、节奏），按说明自己写，别照搬示例的故事和镜头。
- 许可：lemo-opuscar 是 MIT，可以改写后导入，存进模板库时写明来源和许可；code-animation-prompts 约定不得打包出售，素材各有许可，只能当风格参考，代码自己从头写。
- 风格化的角色和场景交给 `ai_image`、`ai_video`（提示词见 [[stylized-and-anime]]），代码负责文字和图解。
- 做好的画风用 `remotion_template_save` 存进模板库，以后的项目按名字直接用。

<!-- en -->
In a code-made video every frame is drawn by code (HTML, CSS, SVG, Canvas, WebGL): nothing is shot and nothing is AI-generated. Its strength is **precision**: every word spelled right, numbers and charts exact, every render identical, and changing a line means re-rendering, nothing more. Its weakness: it can't draw real people or places, and character acting is hard.

## Code or AI generation
| You need | Code | AI generation |
|---|---|---|
| Exact text, numbers, charts, UI | ideal | text often comes out garbled |
| Real people, real places, emotion | impossible | ideal |
| A template reused every episode | ideal | drifts every time |
| Stylized graphics (stick figures, pixel, blueprint) | ideal | possible |
The common answer is both: AI makes the backgrounds and characters, code draws the text, arrows and charts on top.

## The styles
Open-source libraries of code styles sort them by what the picture looks like. Some useful families (what they suit in brackets):
| Family | Examples |
|---|---|
| Sketch and board | whiteboard explainer, stick-figure explainer, chalkboard (explainers, courses, science, myth-busting) |
| Graphic and type | Swiss motion typography, text flash cuts, 60s spy titles (brands, title sequences, manifestos, trailers) |
| Traditional crafts, Chinese styles | ink wash, red paper-cut, shadow puppets (wuxia, Lunar New Year, folk tales, cultural brands) |
| Film and tape | 1920s silent film, CRT text terminal, old film, signal glitch (retro, sci-fi, developer tools) |
| Edit and documentary | 1920s newsreel, captioned news (history, social news, data shorts that work muted) |
| Screens and interfaces | pixel-character screencast, sci-fi hologram HUD (product tutorials, feature launches) |
| Line diagrams | engineering blueprint, product teardown (hardware launches, spec explainers) |
| Games, light and lines | 16-bit pixel RPG, neon tubes (games, nostalgia, nightlife, shop openings) |
| Miniature, print | tilt-shift, risograph (city promos, indie brands) |
| Data and maps | data storytelling, 3D map explainer (data journalism, geopolitics, reports) |
There are also motion styles about how a whole piece moves: keynote-launch style, 3Blue1Brown-like maths animation, lyric cuts on the beat, a logo assembling itself, one continuous take. Film looks for live-action pictures: [[film-styles-library]]; styles for explainers: [[explainer-animation]].

## How to choose
1. Start from the content: what it says, who watches, which platform.
2. Then what must be exact: lots of text and data means code.
3. One style per video; palette, line and type all follow it.
4. The style serves the subject: ink wash suits a martial-arts tale, not a graphics card review.
5. For styles where type is the star (flash cuts, Swiss layouts), see [[kinetic-typography]].

## Common mistakes
- Picking a style because it's cool, not because it fits the subject.
- Switching styles within one video.
- Copying only the surface (colours, fonts) without the style's rhythm and camera language.
- Using material that forbids commercial use in a commercial video.

## In 开拍
- A code style in 开拍 is a Remotion component: `.lev/motion/<Name>.tsx`, every movement driven by the frame number (see [[remotion-basics]]), drawn with SVG or CSS.
- To find references: `kb_search("whiteboard explainer", where="sources")`, then `kb_read` the style's description (palette, line, type, rhythm) and write your own version from it; don't reuse its example story or shots.
- Licences: lemo-opuscar is MIT, so its styles may be rewritten and imported, with the source and licence recorded when saved to the library; code-animation-prompts asks that nothing be sold and its material carries mixed licences, so treat it as a style reference only and write the code from scratch.
- Leave stylized characters and scenes to `ai_image` / `ai_video` (prompting: [[stylized-and-anime]]) and let code handle text and diagrams.
- Save a finished style with `remotion_template_save` so later projects can use it by name.
