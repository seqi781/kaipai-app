---
id: photo-slideshow
title: 照片配乐成片
title_en: Photo slideshows with music
topic: format
tags: [照片, 配乐, 卡点]
sources: [OpenMontageInc/OpenMontage, JuneYaooo/rea-video]
---
几张照片加一首歌，剪成一条有节奏、有推拉、有标题的短片：旅行回忆、毕业、生日、婚礼、宠物、一年总结。这是开拍自带的玩法「照片配乐成片」。它好不好看，取决于三件事：照片的顺序、换图跟不跟拍子、照片有没有「动起来」。

## 素材
- 5~20 张照片（夹几段短视频更好），一首歌。
- 20 张照片每张 2 秒左右，就是 40 秒上下的成片；照片多、歌短，就只用一段副歌。

## 排序
- 有时间线的（旅行、成长、一年）按时间排；没有的按情绪排：平静 → 高潮 → 平静。
- 相似的照片放在一起，但同一个场景只留最好的一两张。
- 第一张放最好看或最有代表性的（它也是封面）；合影或最有感情的一张压轴。

## 跟着音乐换图
- 每拍秒数 = 60 ÷ BPM。100 BPM 一拍 0.6 秒，每 4 拍换一张就是 2.4 秒（见 [[beats-and-bpm]]）。
- 慢歌每 4~8 拍换一张；快歌或副歌每 2 拍换一张；最后一张多停一会儿。
- 歌从一句的开头进、在一句结束时收，结尾淡出，别在半句话上掐断（见 [[music-structure-editing]]）。

## 让照片动起来
- 每张都要有运动，交替用：推近、拉远、左移、右移，不要连续两张同一个方向（见 [[push-in-pull-out]]）。
- 人像推向脸；横幅风景用左右平移。
- 横竖混在一起的照片，竖屏成片用模糊背景铺满，不裁掉人头。
- 转场以硬切为主（卡在拍上）；慢歌可以用淡入淡出，别用花哨转场。
- 全是一样长度、一样运动的照片，看起来就像幻灯片。

## 文字
开头一行标题（地点、日期或一句话），结尾一句话淡出；中间最多零星几个小标签。

## 常见错误
- 换图和音乐对不上。
- 顺序随意，没有起伏。
- 低清照片放大后糊了。
- 人脸被裁掉。
- 歌在半句话上突然停。

## 在开拍里
- 用户说「照片配乐」时就是这个玩法：竖屏 9:16，先出小样给用户看。
- 每张照片一个片段：`src` 照片，`dur` 是一拍的整数倍，`move` 在 `"in"`、`"out"`、`"left"`、`"right"` 之间交替，`fit: "blur"`（横竖混排）或 `"cover"` 加 `focus` 对准人脸。照片不用 `in` 和 `speed`。
- 音乐：`music: {"src": …, "start": 从歌的第几秒开始, "volume": 1}`，不设 `duck`；夹着的视频片段 `keep_audio` 低一些或设 0。
- 开拍不会自动找节拍：问用户 BPM，或用 Bash 里的 ffmpeg 估；切点整体早了或晚了同样一点时，调 `music.start`，比一张张改 `dur` 快（见 [[cut-to-the-beat]]）。
- 标题放在第一段的 `text`（`text_style: "title"`）；最后一段 `trans: "fade"`；想要片尾可以用 Remotion 的 `ending`。
- 选歌见 [[choosing-music]]；有视频素材、想做成生活记录的，见 [[vlog-day-in-life]]。

<!-- en -->
A handful of photos and one song, cut into a short with rhythm, gentle moves and a title: travel memories, graduations, birthdays, weddings, pets, a year in review. It is an idea built into 开拍, "photos to music". Whether it looks good depends on three things: the order of the photos, whether they change on the beat, and whether they move.

## Material
- 5–20 photos (a few short clips make it better) and one song.
- Twenty photos at about 2 s each make a video of roughly 40 s; with many photos and a short song, use just the chorus.

## Ordering
- With a timeline (a trip, growing up, a year) go in time order; without one, order by feeling: calm → peak → calm.
- Group similar photos, but keep only the best one or two of each scene.
- Open on the most beautiful or most representative photo (it's also the cover); end on the group photo or the most emotional one.

## Changing photos to the music
- Seconds per beat = 60 ÷ BPM. At 100 BPM a beat is 0.6 s; a change every four beats is 2.4 s (see [[beats-and-bpm]]).
- Slow songs: a change every 4–8 beats; fast songs or the chorus: every 2 beats; hold the last photo longer.
- Bring the song in at the start of a phrase and out at the end of one, with a fade; never cut it off mid-line (see [[music-structure-editing]]).

## Making photos move
- Every photo moves, alternating: push in, pull out, slide left, slide right, never the same direction twice in a row (see [[push-in-pull-out]]).
- Portraits push towards the face; wide landscapes slide sideways.
- With mixed horizontal and vertical photos in a vertical video, fill the frame with a blurred background instead of cropping off heads.
- Mostly hard cuts on the beat; slow songs can use fades; skip fancy transitions.
- Photos all the same length with the same move look like a slide deck.

## Text
A one-line title at the start (a place, a date or a phrase), one closing line that fades out; at most a few small labels in between.

## Common mistakes
- Changes that don't match the music.
- A random order with no rise and fall.
- Low-resolution photos blurred by zooming.
- Faces cropped off.
- The song stopping mid-line.

## In 开拍
- When the user asks for photos to music, this is the idea: vertical 9:16, preview first.
- One segment per photo: `src` the photo, `dur` a whole number of beats, `move` alternating between `"in"`, `"out"`, `"left"` and `"right"`, `fit: "blur"` for mixed orientations or `"cover"` with `focus` on faces. Photos ignore `in` and `speed`.
- Music: `music: {"src": …, "start": <second of the song to start from>, "volume": 1}`, no `duck`; video clips in between get a low `keep_audio` or 0.
- 开拍 doesn't find beats itself: ask the user for the BPM or estimate it with ffmpeg in Bash; when every cut is early or late by the same amount, shift `music.start` instead of changing every `dur` (see [[cut-to-the-beat]]).
- The title goes in the first segment's `text` (`text_style: "title"`); the last segment `trans: "fade"`; for a closing card use Remotion's `ending`.
- Choosing the song: [[choosing-music]]; with video footage and a diary feel, see [[vlog-day-in-life]].
