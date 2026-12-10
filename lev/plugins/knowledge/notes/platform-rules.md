---
id: platform-rules
title: 平台规则与风险
title_en: Platform rules and risks
topic: platform
tags: [平台规则, 版权, AI标识]
sources: [liuhaisi2026212-maker/taishang-laojun, vyralcontent/content-skills, digitalsamba/agent-video-toolkit, Vincentwei1021/video-shotcraft, JuneYaooo/rea-video]
---
一个账号最快被毁掉的方式，往往不是内容不好，而是踩了规则：被静音、被限流、被下架、被封号。规则常常变，下面是 2026 年的大致情况；拿不准的，以各平台的规则中心和发布页为准。

## 音乐
- 平台曲库里的歌，授权的是在该 App 里使用，不是让你剪进导出的成片。带商用歌曲的成片可能被静音、认领分成或下架；B 站、YouTube 都有版权识别。
- 稳妥做法：用自己有权用的音乐（自己做的、买了授权的、明确免版税并保留授权说明的）；想用热门歌，就导出不带音乐的版本，在 App 里配（见 [[choosing-music]]、[[trending-sounds]]）。
- 企业号通常只能用平台的商用曲库。

## 搬运和原创
- 搬运别人的视频，哪怕注明来源、加边框、变速、裁切，都不算原创，会被限流或取消收益；Instagram 还会看账号近 30 天是不是以搬运为主（见 [[instagram-reels]]）。
- 带别的平台水印的视频，在另一个平台会被压。
- 借别人的结构可以，用别人的画面、声音、原话不行（见 [[remake-not-copy]]）。

## AI 内容要标注
- 中国：《人工智能生成合成内容标识办法》自 2025 年 9 月 1 日起施行，配套国家标准 GB 45438-2025，要求显式标识（画面或声音里的提示）和隐式标识（文件元数据）。抖音、小红书、视频号、B 站发布时都有「AI 生成」声明，用了就勾选。
- 海外：TikTok 要求写实的 AI 内容打 AI 标签，也会读取 C2PA 元数据自动打标；YouTube 要求写实的合成人物、克隆声音、虚构的真实事件勾选「经过修改或合成的内容」，这是标签，不是降权；Meta 会打「AI 信息」标签。
- 不要把真实存在的人放进以假乱真的新闻式场景，不要未经同意用别人的脸和声音。

## 广告和带货
- 中国《广告法》：不用「最」「第一」「国家级」「100%」这类绝对化用语；普通食品、化妆品不能说治病；不能冒充专家、机构背书；「原价」要真实。
- 收了钱的内容走平台的合作报备（抖音星图、小红书蒲公英、B 站花火等）；海外用 YouTube 的「含付费宣传」、Instagram 的「付费合作」、TikTok 的商业内容开关（见 [[product-ad]]）。

## 导流和隐私
- 国内平台不允许在画面、字幕、封面、简介、评论里留微信号、手机号、二维码，或引导去别的平台；封面和字幕也会被机器审核（见 [[titles-tags-seo]]）。
- 路人、未成年人的脸，车牌、门牌、聊天记录里的个人信息，要打码或不拍。
- 没核实过的数据不要当事实说。

## 在开拍里
- `web_download` 只下载用户有权用的东西：公有领域、CC0、CC BY（在发布文案里署名作者）或用户自己的；不下载别人的视频、歌曲和照片。
- 用到 `ai_image`、`ai_video`、`ai_voice` 的成片，在发布文案里提醒用户发布时勾选 AI 声明。
- 写口播和字幕时避开绝对化用语和导流信息。

<!-- en -->
The fastest way to lose a video or an account is usually not weak content but a broken rule: muted, throttled, taken down, banned. Rules change often; below is the rough picture as of 2026. When unsure, check each platform's rules centre and upload page.

## Music
- Songs in a platform's library are licensed for use inside that app, not for your exported file. An export with a commercial song can be muted, claimed or taken down; Bilibili and YouTube both detect copyrighted music.
- The safe path: music the user has the rights to (their own, licensed, or clearly royalty-free with the licence kept); for a trending song, export without music and add it in the app (see [[choosing-music]], [[trending-sounds]]).
- Business accounts usually only get the platform's commercial library.

## Reposting and originality
- Reposting someone else's video is not original, even with credit, borders, speed changes or crops; it gets throttled or demonetised. Instagram also looks at whether an account's last 30 days are mostly reposts (see [[instagram-reels]]).
- A video carrying another platform's watermark gets held back.
- Borrowing someone's structure is fine; using their footage, voice or exact words is not (see [[remake-not-copy]]).

## Label AI content
- China: the Measures for Labelling AI-Generated Synthetic Content, in force since 1 September 2025, with the national standard GB 45438-2025, require explicit labels (a notice in the picture or sound) and implicit labels (file metadata). Douyin, Xiaohongshu, WeChat Channels and Bilibili all have an "AI-generated" declaration on the upload page; tick it when it applies.
- Elsewhere: TikTok requires an AI label on realistic AI content and also labels automatically from C2PA metadata; YouTube requires the "altered or synthetic content" box for realistic synthetic people, cloned voices and invented real-looking events, and it is a label, not a reach penalty; Meta adds an "AI info" label.
- Never put real people into realistic fake news-like scenes, and never use someone's face or voice without consent.

## Ads and selling
- China's Advertising Law: no absolute terms like "best", "No. 1", "national-level", "100%"; ordinary foods and cosmetics can't claim to cure anything; no fake experts or official endorsements; an "original price" must be real.
- Paid content goes through the platform's partnership system (Douyin Xingtu, Xiaohongshu Pugongying, Bilibili Huahuo and so on); abroad, use YouTube's "includes paid promotion", Instagram's "Paid partnership" and TikTok's commercial content toggle (see [[product-ad]]).

## Off-platform links and privacy
- Chinese platforms don't allow WeChat IDs, phone numbers, QR codes or pointers to other platforms in the picture, captions, cover, description or comments; covers and captions are machine-reviewed (see [[titles-tags-seo]]).
- Blur or avoid strangers' and children's faces, licence plates, house numbers and personal details in chat screenshots.
- Don't state unverified numbers as facts.

## In 开拍
- `web_download` only fetches what the user may use: public domain, CC0, CC BY (credit the author in the publishing copy) or the user's own; never other people's videos, songs or photos.
- When a video uses `ai_image`, `ai_video` or `ai_voice`, the publishing copy reminds the user to tick the AI declaration when posting.
- Keep absolute claims and contact details out of voice-overs and captions.
