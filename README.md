# 开拍

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-1677ff?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-8c8c8c?style=for-the-badge)](README.en.md)

用 AI 剪视频：把素材放进来，说一句想要什么，开拍帮你挑镜头、剪辑、配字幕和声音，导出成片。装在你自己的电脑上，素材不上传。

## 一句话部署

在终端里打开你的 AI 助手（[Claude Code](https://claude.com/claude-code)、Codex、Gemini CLI 都行），把这句话发给它：

```text
请按 https://github.com/seqi781/kaipai-app/blob/main/INSTALL.zh.md 把开拍装到我电脑上并启动。
```

剩下的它来做：看看你的电脑能不能装、下载安装、确认开拍跑起来了，再看你电脑上有没有能用的 AI（Claude Code 登录、API Key），缺什么一步步问你，最后在浏览器里打开开拍。不用管理员权限，也不会让你把 Key 贴给它。

## 自己装：一行命令

复制下面一行，粘贴到终端里回车。它会下载最新版、装好、打开开拍。以后再运行一次就是升级。

**macOS**（Apple 芯片 M1–M4）— 打开「终端」：

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

**Windows 10 / 11** — 按 `Win + R`，输入 `powershell` 回车，粘贴：

```powershell
irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex
```

**Linux**（x86-64）：

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

装好后：macOS 在「应用程序」里打开 Kaipai；Windows 从开始菜单或桌面打开「开拍 Kaipai」；Linux 在应用菜单里打开「开拍」。开拍会在浏览器里打开，只有这台电脑能访问。

需要：4 GB 内存以上（推荐 8 GB）、3 GB 硬盘空间，下载约 400–600 MB。

## 第一次用

开拍要用一个 AI 模型。电脑上已经登录过 [Claude Code](https://claude.com/claude-code) 的话直接就能用；也可以在开拍的设置里填一个模型的 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等）。插件页会检测这台电脑上已有的工具和 Key，一键配好。

项目和设置在你的用户文件夹下的 `lev/` 里，升级、重装都不会动它。

## 手动安装

不想用命令的话，到 [Releases](../../releases/latest) 下载：

| 系统 | 文件 |
|---|---|
| Windows 10 / 11（64 位） | `Kaipai-Setup-<版本>-windows-x64.exe` |
| macOS 11+（Apple 芯片） | `Kaipai-<版本>-macos-arm64.dmg` |
| Linux（x86-64，glibc 2.35+） | `Kaipai-<版本>-linux-x64.tar.gz` |

- **Windows**：双击安装程序。安装包暂时没有签名，可能提示「Windows 已保护你的电脑」：点「更多信息」→「仍要运行」。
- **macOS**：打开 dmg，把 Kaipai 拖进「应用程序」。暂时没有签名，第一次打开会被拦下：打开「系统设置 → 隐私与安全性」，在下面点「仍要打开」。
- **Linux**：`tar xzf Kaipai-*-linux-x64.tar.gz && ./Kaipai/install.sh`

## 卸载

- **Windows**：设置 → 应用 → 开拍 Kaipai → 卸载
- **macOS**：把「应用程序」里的 Kaipai 拖进废纸篓
- **Linux**：`rm -rf ~/.local/share/kaipai ~/.local/bin/lev ~/.local/share/applications/kaipai.desktop`

要连项目一起删，再删掉用户文件夹下的 `lev/`。

## 说明

- 安装包里的 `ffmpeg/` 是 [FFmpeg](https://ffmpeg.org/)（GPL），作为独立程序随附，来源见 `ffmpeg/SOURCE.txt`。
- 这个仓库只放安装包、安装脚本和安装说明（`INSTALL.zh.md` 是写给 AI 助手看的），不放源代码。
- 问题和建议请提 [Issue](../../issues)。
