# 开拍 Kaipai

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-1677ff?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-8c8c8c?style=for-the-badge)](README.en.md)

**说一句话，AI 帮你剪好一条片。**

**开源（MIT），所有人都可以重写内核。**

开拍是装在你自己电脑上的 AI 剪辑智能体：把视频、照片、音乐放进来，说想要什么，它自己看素材、挑镜头、剪辑，配上字幕和音乐，然后导出成片。剪的过程你在剪辑台上一段段看得到，哪里不满意，直接说就行。

![开拍演示：放进照片和音乐，说一句话，开拍剪好一条竖屏短片](assets/demo-zh.gif)

上面这条是真实跑的，中间快进了：说完一句话，3 分 15 秒剪好，花了 0.11 美元。[看完整演示（37 秒）](assets/demo-zh.mp4)

## 一句话部署

在终端里打开你的 AI 助手（[Claude Code](https://claude.com/claude-code)、Codex、Gemini CLI 都行），把这句话发给它：

```text
请按 https://github.com/seqi781/kaipai-app/blob/master/INSTALL.zh.md 把开拍装到我电脑上并启动。
```

剩下的它来做：看看你的电脑能不能装、用 npm 装好、准备运行环境、确认开拍跑起来了，再看你电脑上有没有能用的 AI（Claude Code 登录、API Key），缺什么一步步问你，最后在浏览器里打开开拍。不用管理员权限，也不会让你把 Key 贴给它。

## 它做出来的片子

一个晚上（10 个半小时），开拍做出了 35 条短视频：前两条是在对话里做的，做满意了存成工作流，剩下的在后台排着队一条接一条地做。从找公版故事或新闻、写稿，到生图、配音、剪辑、配乐，都是它自己做的。智能体一共花了约 11 美元。

![6 条成片同时播放](assets/showcase.gif)

<details>
<summary>看全部 35 条的封面</summary>

![35 条成片的封面墙](assets/wall-zh.jpg)

</details>

画面是 AI 生成的，用 Codex 生图，走的是 ChatGPT 订阅，不算在这 11 美元里。配乐是 Kevin MacLeod 的曲子（CC BY 4.0）。

## 能做什么

- **剪你的素材**：放进视频、照片、音乐，说一句想要什么。剪辑台上能看到每一版，还有每一段为什么这么剪；说哪里要改，它就只改那里。
- **有人说话的片子**：自动转写，按句子挑，去掉停顿和口误，字幕跟着说话走。
- **没素材也能做**：装上插件，它会自己找公版故事当剧本，然后生图、生视频、配音，做成一条短视频。
- **做满意了就存成工作流**：换个题目，它在后台自动再做一遍，一次可以排一串。
- **拆爆款、做同款**：发一个火了的视频的链接，它拆开每个镜头和转场、节奏、卡点、前三秒的钩子，说清楚为什么火；再照这个结构用全新的画面和音乐做一条同款，做完和原片并排对比。原片的画面、音乐、文案一样都不用。
- **做片知识库**：从 100 多个开源项目里整理出近 200 篇做片笔记，包括钩子和脚本、景别和运镜、AI 提示词、剪辑节奏、声音、字幕、动效、色彩、各平台玩法。它做片前会先查，网页上画成一张能点开的关系图，用 Obsidian 也能直接打开。
- **好几个智能体一起干**：在画布上实时看每个智能体在做什么。
- **回放**：把当时的对话和每一版剪辑从头放一遍，看它是怎么一步步剪出来的。
- **插件**：动效和 3D 标题（Remotion）、AI 生图、AI 配音等，在插件页一键装上。

![做片知识库：196 篇笔记画成一张关系图，点开「前 3 秒钩子」，右边是常用的开法](assets/knowledge-zh.jpg)

## 开源：所有人都可以重写内核

开拍的源码全在这个仓库里，MIT 许可，谁都可以改，也可以把内核整个重写。开拍的代码本来就是 Claude Code 写的，作者只负责设计架构，所以最顺手的改法也是交给 AI：把仓库 clone 下来，用 Claude Code 或 Codex 打开，告诉它你想怎么改。

- `lev/`：内核，各种视频都用得上的能力：剪辑单和出片、素材分析、转写和字幕、智能体、插件机制。
- `lev/core/`：智能体的大脑，现在有两套，可以换：Claude Agent SDK（`claude_sdk.py`），和接 OpenAI、DeepSeek 等模型的 LiteLLM（`litellm_loop.py`）。
- `lev/plugins/`：插件，每个都是一个 MCP 服务器。某一类视频专门的做法（比如口播）做成插件，不改内核。
- `web/`：网页（React）。
- `deploy/`：打包、发布、部署。

仓库里的 [AGENTS.md](AGENTS.md) 是写给 AI 看的说明：东西在哪、怎么从源码跑起来、改的时候守哪些规矩、怎么换一套内核。Claude Code、Codex 打开仓库时会自己读到它。

从源码跑起来（要 Python 3.10 以上、Node.js 18 以上、ffmpeg）：

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
.venv/bin/lev-web
```

然后在浏览器打开 http://127.0.0.1:8790 。改好了欢迎提 PR。

## 自己装

先装好 [Node.js](https://nodejs.org) 18 以上（LTS 版就行），然后在终端里运行：

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup
kaipai
```

- `kaipai setup` 第一次会下载 Python 3.12 和开拍要用的库（电脑上没有 ffmpeg 的话也会下载一个），要几分钟。
- `kaipai` 启动开拍并在浏览器里打开，只有这台电脑能访问。终端要开着，关掉开拍就停了。以后每次用都运行 `kaipai`。
- 报权限错误时不要用 sudo，改成 `npm install -g --prefix ~/.local https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz`，并把 `~/.local/bin` 加进 PATH。

支持 macOS（Apple 芯片、Intel）、Windows 10 / 11 64 位、Linux x86-64 / arm64。需要 4 GB 内存以上（推荐 8 GB）、3 GB 硬盘空间。Intel Mac 请先 `brew install ffmpeg`。

## 第一次用

第一次打开时，新手引导会用一套示例照片和音乐，带你完整做一条片。

开拍要用一个 AI 模型。电脑上已经登录过 [Claude Code](https://claude.com/claude-code) 的话直接就能用；也可以在开拍里填一个模型的 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等）。插件页会检测这台电脑上已有的工具和 Key，一键配好。

项目和设置在你的用户文件夹下的 `lev/` 里，升级、重装都不会动它。

## 花多少钱

开拍用的是你自己的 AI 模型，钱花在模型上：

- 电脑上登录了 Claude Code，用的就是你的 Claude 订阅额度；
- 也可以填一个 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等），按用量付给模型服务商。

可以参考这几个数：上面的演示花了 0.11 美元；那 35 条短视频平均每条约 0.3 美元（Claude Sonnet）。每轮对话都会显示花了多少，工作流和后台任务还可以设花费上限。

## 隐私

- 素材文件留在你的电脑上。为了看懂素材，开拍会把抽出来的画面和文字发给你选的 AI 模型。
- 安装版每天发一次匿名的使用数据，用来改进开拍，内容是：版本、系统、每轮对话成没成、花了多久和多少钱、用了哪些工具。不含对话内容、文件名、素材和 Key。在网页的「插件 → 这台电脑」里能看到发出去的全部内容，也能随时关掉；在终端里运行 `kaipai telemetry off` 也能关。

## 升级

网页右上角出现「有新版本」时点「立即更新」；或者在终端里运行 `kaipai update`。

## 卸载

```sh
npm uninstall -g kaipai
```

再删掉用户文件夹下的 `lev/runtime/`（运行环境）。要连项目一起删，就删掉整个 `lev/`。

## 说明

- 许可证：[MIT](LICENSE)。字体、示例音乐等第三方内容的许可见 [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md)。
- 开拍会下载 [FFmpeg](https://ffmpeg.org/)（GPL）作为独立程序使用（电脑上已经有的话就用现成的），来源记在 `lev/runtime/ffmpeg/SOURCE.txt`。
- `INSTALL.zh.md` 是写给 AI 助手看的安装说明。
- 问题和建议请提 [Issue](../../issues)，也欢迎直接提 PR。
