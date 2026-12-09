# 第三方内容的许可 / Third-party notices

## 中文

开拍自己的代码用 MIT 许可（见 [LICENSE](LICENSE)）。仓库里带的、运行时才下载的第三方内容，各按自己的许可：

**仓库里带的**

- `web/public/fonts/zcool-qingke.woff2`：字体「站酷庆科黄油体」（ZCOOL QingKe HuangYou）的子集，SIL Open Font License 1.1。来源 [Google Fonts](https://github.com/google/fonts)。
- `web/public/fonts/barlow-condensed-*-latin.woff2`：字体 Barlow Condensed（Medium、Bold）的拉丁字符子集，SIL Open Font License 1.1。来源同上。
- `deploy/guide-samples/kaipai-guide-samples-v1.zip`（新手引导示例素材）：
  - 七张照片是开拍用 AI 生成的；
  - 音乐是 Kevin MacLeod 的《Village Consort》（incompetech.com），CC BY 4.0，用的时候要署名。
- `assets/` 里的演示视频、动图、封面墙：画面是 AI 生成的；配乐是 Kevin MacLeod 的曲子（CC BY 4.0）。

**运行时才下载的（不在仓库里）**

- FFmpeg（GPL）：作为独立程序使用。电脑上没有时，`kaipai setup` 会下载一个，来源记在 `lev/runtime/ffmpeg/SOURCE.txt`。
- Python 和 npm 依赖：从 PyPI、npm 安装，各按自己的许可。
- faster-whisper 和 Whisper 模型（MIT）：第一次转写时下载。
- 本地配音插件的声音模型：装插件时下载，各按自己的许可（比如 Kokoro 是 Apache 2.0）。
- Remotion：「动效 Remotion」插件按需安装。Remotion 有自己的许可：个人和 3 人以内的公司免费，更大的公司要买公司授权，以 [remotion.dev/license](https://www.remotion.dev/license) 为准。

## English

Kaipai's own code is under the MIT license (see [LICENSE](LICENSE)). Third-party material in this repository, or downloaded when needed, keeps its own license:

**In this repository**

- `web/public/fonts/zcool-qingke.woff2`: a subset of the font ZCOOL QingKe HuangYou, SIL Open Font License 1.1, from [Google Fonts](https://github.com/google/fonts).
- `web/public/fonts/barlow-condensed-*-latin.woff2`: Latin subsets of Barlow Condensed (Medium, Bold), SIL Open Font License 1.1, from the same place.
- `deploy/guide-samples/kaipai-guide-samples-v1.zip` (sample media for the first-run guide):
  - the seven photos were made by Kaipai with AI;
  - the music is "Village Consort" by Kevin MacLeod (incompetech.com), CC BY 4.0, which needs a credit wherever it is used.
- The demo videos, GIFs and cover walls in `assets/`: the pictures are AI-generated, and the music is by Kevin MacLeod (CC BY 4.0).

**Downloaded when needed (not in this repository)**

- FFmpeg (GPL), used as a separate program. If your computer has none, `kaipai setup` downloads one and records where it came from in `lev/runtime/ffmpeg/SOURCE.txt`.
- Python and npm dependencies, installed from PyPI and npm under their own licenses.
- faster-whisper and the Whisper models (MIT), downloaded the first time something is transcribed.
- The voice models of the local voice plugins, downloaded when you install one, each under its own license (Kokoro, for one, is Apache 2.0).
- Remotion, installed on demand by the "Motion graphics: Remotion" plugin. Remotion has its own license: free for individuals and companies of up to 3 people, while larger companies need a company license; see [remotion.dev/license](https://www.remotion.dev/license).
