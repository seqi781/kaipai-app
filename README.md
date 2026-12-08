# 开拍 Kaipai

用 AI 剪视频：把素材放进来，说一句想要什么，开拍帮你挑镜头、剪辑、配字幕和声音，导出成片。装在你自己的电脑上，素材不上传。

Edit videos with AI: add your footage, say what you want, and Kaipai picks the shots, cuts, adds captions and sound, and exports the video. Runs on your own computer; your footage stays there.

## 一句话部署 · Deploy with one sentence

在终端里打开你的 AI 助手（[Claude Code](https://claude.com/claude-code)、Codex、Gemini CLI 都行），把这句话发给它：

```text
请按 https://github.com/seqi781/kaipai-app/blob/main/INSTALL.zh.md 把开拍装到我电脑上并启动。
```

Open your AI assistant in a terminal ([Claude Code](https://claude.com/claude-code), Codex, Gemini CLI …) and send it this:

```text
Install Kaipai on my computer and start it, following https://github.com/seqi781/kaipai-app/blob/main/INSTALL.md
```

剩下的它来做：看看你的电脑能不能装、下载安装、确认开拍跑起来了，再看你电脑上有没有能用的 AI（Claude Code 登录、API Key），缺什么一步步问你，最后在浏览器里打开开拍。不用管理员权限，也不会让你把 Key 贴给它。

It does the rest: checks your computer can run Kaipai, downloads and installs it, makes sure it's running, looks for an AI it can use (a Claude Code login, API keys), asks you step by step for anything missing, and opens Kaipai in your browser. No admin rights needed, and it won't ask you to paste keys into the chat.

## 自己装：一行命令 · Install it yourself: one command

复制下面一行，粘贴到终端里回车。它会下载最新版、装好、打开开拍。以后再运行一次就是升级。

Copy the line for your system, paste it into a terminal and press Enter. It downloads the latest version, installs it and opens Kaipai. Run it again any time to upgrade.

**macOS**（Apple 芯片 M1–M4 · Apple Silicon）— 打开「终端」· open Terminal:

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

**Windows 10 / 11** — 按 `Win + R`，输入 `powershell` 回车，粘贴 · press `Win + R`, type `powershell`, Enter, then paste:

```powershell
irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex
```

**Linux**（x86-64）:

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

装好后：macOS 在「应用程序」里打开 Kaipai；Windows 从开始菜单或桌面打开「开拍 Kaipai」；Linux 在应用菜单里打开「开拍」。开拍会在浏览器里打开，只有这台电脑能访问。

Afterwards: on macOS open Kaipai from Applications; on Windows open "开拍 Kaipai" from the Start menu or desktop; on Linux open "Kaipai" from the app menu. Kaipai opens in your browser; only this computer can reach it.

需要 · Needs: 4 GB 内存以上（推荐 8 GB）、3 GB 硬盘空间，下载约 400–600 MB · 4 GB RAM or more (8 GB recommended), 3 GB of disk; the download is about 400–600 MB.

## 第一次用 · First run

开拍要用一个 AI 模型。电脑上已经登录过 [Claude Code](https://claude.com/claude-code) 的话直接就能用；也可以在开拍的设置里填一个模型的 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等）。插件页会检测这台电脑上已有的工具和 Key，一键配好。

Kaipai needs an AI model. If you've signed in to [Claude Code](https://claude.com/claude-code) on this computer, it just works; or enter an API key for a model (Anthropic, OpenAI, DeepSeek, OpenRouter …) in Kaipai's settings. The plugins page finds the tools and keys already on your computer and sets them up in one click.

项目和设置在你的用户文件夹下的 `lev/` 里，升级、重装都不会动它。· Projects and settings live in `lev/` in your home folder; upgrading or reinstalling leaves them alone.

## 手动安装 · Install by hand

不想用命令的话，到 [Releases](../../releases/latest) 下载 · If you'd rather not use a command, download from [Releases](../../releases/latest):

| 系统 · System | 文件 · File |
|---|---|
| Windows 10 / 11（64 位 · 64-bit） | `Kaipai-Setup-<版本>-windows-x64.exe` |
| macOS 11+（Apple 芯片 · Apple Silicon） | `Kaipai-<版本>-macos-arm64.dmg` |
| Linux（x86-64，glibc 2.35+） | `Kaipai-<版本>-linux-x64.tar.gz` |

- **Windows**：双击安装程序。安装包暂时没有签名，可能提示「Windows 已保护你的电脑」：点「更多信息」→「仍要运行」。· Run the installer. It isn't signed yet, so Windows may say "Windows protected your PC": click "More info" → "Run anyway".
- **macOS**：打开 dmg，把 Kaipai 拖进「应用程序」。暂时没有签名，第一次打开会被拦下：打开「系统设置 → 隐私与安全性」，在下面点「仍要打开」。· Open the dmg and drag Kaipai into Applications. It isn't signed yet, so the first time macOS blocks it: open System Settings → Privacy & Security and click "Open Anyway".
- **Linux**：`tar xzf Kaipai-*-linux-x64.tar.gz && ./Kaipai/install.sh`

## 卸载 · Uninstall

- **Windows**：设置 → 应用 → 开拍 Kaipai → 卸载 · Settings → Apps → 开拍 Kaipai → Uninstall
- **macOS**：把「应用程序」里的 Kaipai 拖进废纸篓 · Drag Kaipai from Applications to the Trash
- **Linux**：`rm -rf ~/.local/share/kaipai ~/.local/bin/lev ~/.local/share/applications/kaipai.desktop`

要连项目一起删，再删掉用户文件夹下的 `lev/`。· To delete your projects too, also remove `lev/` in your home folder.

## 说明 · Notes

- 安装包里的 `ffmpeg/` 是 [FFmpeg](https://ffmpeg.org/)（GPL），作为独立程序随附，来源见 `ffmpeg/SOURCE.txt`。· `ffmpeg/` in the package is [FFmpeg](https://ffmpeg.org/) (GPL), shipped as a separate program; where it came from: `ffmpeg/SOURCE.txt`.
- 这个仓库只放安装包、安装脚本和安装说明（`INSTALL.md` 是写给 AI 助手看的），不放源代码。· This repository holds only the installers, install scripts and install guides (`INSTALL.md` is written for AI assistants), not the source code.
- 问题和建议请提 [Issue](../../issues)。· Problems and ideas: open an [issue](../../issues).
