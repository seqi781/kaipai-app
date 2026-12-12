这一篇讲本地版：把开拍装在自己电脑上。不想装的话，可以用网页版，见[网页版和本地版怎么选](choose.md)。

## 一句话部署

在终端里打开你的 AI 助手（Claude Code、Codex、Gemini CLI 都行），把这句话发给它：

```text
请按 https://github.com/seqi781/kaipai-app/blob/master/INSTALL.zh.md 把开拍装到我电脑上并启动。
```

剩下的它来做：看看你的电脑能不能装、用 npm 装好、准备运行环境、确认开拍跑起来了，再看你电脑上有没有能用的 AI（Claude Code 登录、API Key），缺什么一步步问你，最后在浏览器里打开开拍。不用管理员权限，也不会让你把 Key 贴给它。

## 系统要求

- macOS（Apple 芯片、Intel）、Windows 10 / 11 64 位、Linux x86-64 / arm64。
- 4 GB 内存以上（推荐 8 GB），大约 3 GB 硬盘空间。
- [Node.js](https://nodejs.org) 18 以上，LTS 版就行。
- Intel Mac 请先 `brew install ffmpeg`。

## 自己装

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup
kaipai
```

- `kaipai setup` 第一次会下载 Python 3.12 和开拍要用的库（电脑上没有 ffmpeg 的话也会下载一个），要几分钟。最后打印 `Kaipai is ready` 就好了。
- `kaipai` 启动开拍并在浏览器里打开 http://127.0.0.1:8790 ，只有这台电脑能访问。终端要开着，关掉开拍就停了。以后每次用都运行 `kaipai`。
- 报权限错误时不要用 sudo，改成 `npm install -g --prefix ~/.local`（后面跟同一个地址），并把 `~/.local/bin` 加进 PATH。

装好以后看[第一次用](start.md)。

## 升级

网页上出现「有新版本」时点「立即更新」；或者在终端里运行 `kaipai update`。每个版本改了什么，见[更新日志](https://seqi.usehooo.com/changelog/)。

## 卸载

```sh
npm uninstall -g kaipai
```

再删掉用户文件夹下的 `lev/runtime/`（运行环境）。要连项目一起删，就删掉整个 `lev/`。

## 出问题时

- **找不到 `kaipai` 命令**：npm 的全局 bin 目录不在 PATH 里。用 `npm prefix -g` 找到它，用完整路径运行，或者把它加进 PATH。
- **`kaipai setup` 下载失败**：多半是网络问题，再跑一次，已经下载好的不会重下。
- **运行环境坏了**：删掉 `~/lev/runtime/venv`，再运行 `kaipai setup`。
- **8790 端口被占了**：开拍会换一个端口，并在终端里打印地址。
- 别的问题，请到 [GitHub Issues](https://github.com/seqi781/kaipai-app/issues) 提。

## 从源码跑

要 Python 3.10 以上、Node.js 18 以上和 ffmpeg：

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
.venv/bin/lev-web
```

然后在浏览器打开 http://127.0.0.1:8790 。源码在 GitHub 上，MIT 许可，改好了欢迎提 PR。

仓库里主要的几块：

- `lev/`：内核，各种视频都用得上的能力：剪辑单和出片、素材分析、转写和字幕、智能体、插件机制。
- `lev/core/`：智能体的大脑，现在有两套，可以换：Claude Agent SDK，和接 OpenAI、DeepSeek 等模型的 LiteLLM。
- `lev/plugins/`：插件，每个都是一个 MCP 服务器。某一类视频专门的做法（比如口播）做成插件，不改内核。
- `AGENTS.md`：写给 AI 看的说明：东西在哪、怎么从源码跑起来、改的时候守哪些规矩、怎么换一套内核。
