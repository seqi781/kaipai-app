# 开拍 Kaipai

用 AI 剪视频：把素材放进来，说一句想要什么，开拍帮你挑镜头、剪辑、配字幕和声音，导出成片。装在你自己的电脑上，素材不上传。

Edit videos with AI: add your footage, say what you want, and Kaipai picks the shots, cuts, adds captions and sound, and exports the video. Runs on your own computer; your footage stays there.

> 这个仓库只放安装包，不放源代码。· This repository holds the installers only, not the source code.

## 下载 · Download

到 [Releases](../../releases/latest) 下载最新版 · Get the latest from [Releases](../../releases/latest):

| 系统 · System | 文件 · File |
|---|---|
| Windows 10 / 11（64 位 · 64-bit） | `Kaipai-Setup-<版本>-windows-x64.exe` |
| macOS 11+（Apple 芯片 M1–M4 · Apple Silicon） | `Kaipai-<版本>-macos-arm64.dmg` |
| Linux（x86-64，glibc 2.35+） | `Kaipai-<版本>-linux-x64.tar.gz` |

需要 · Needs: 4 GB 内存以上（推荐 8 GB）、3 GB 硬盘空间 · 4 GB RAM or more (8 GB recommended), 3 GB of disk.

## 安装 · Install

**Windows**：双击安装程序。安装包暂时没有签名，Windows 可能提示「Windows 已保护你的电脑」：点「更多信息」→「仍要运行」。装好后从开始菜单或桌面打开「开拍 Kaipai」，会出现一个黑色窗口并在浏览器里打开开拍；关掉黑色窗口就停止。

**Windows**: run the installer. It isn't signed yet, so Windows may say "Windows protected your PC": click "More info" → "Run anyway". Then open "开拍 Kaipai" from the Start menu or desktop: a black window appears and Kaipai opens in your browser; close the black window to stop it.

**macOS**：打开 dmg，把「Kaipai」拖进「应用程序」。暂时没有签名，第一次打开会被拦下：打开「系统设置 → 隐私与安全性」，在下面点「仍要打开」。之后打开 Kaipai 就会在浏览器里打开开拍。

**macOS**: open the dmg and drag Kaipai into Applications. It isn't signed yet, so the first time macOS blocks it: open System Settings → Privacy & Security and click "Open Anyway" near the bottom. After that, opening Kaipai opens it in your browser.

**Linux**:

```sh
tar xzf Kaipai-*-linux-x64.tar.gz
./Kaipai/install.sh      # 应用菜单里出现「开拍」，命令行 lev · adds "Kaipai" to the app menu and the lev command
```

## 第一次用 · First run

开拍要用一个 AI 模型。电脑上已经登录过 [Claude Code](https://claude.com/claude-code) 的话直接就能用；也可以在开拍的设置里填一个模型的 API Key（Anthropic、OpenAI、DeepSeek、OpenRouter 等）。插件页会检测这台电脑上已有的工具和 Key，一键配好。

Kaipai needs an AI model. If you've signed in to [Claude Code](https://claude.com/claude-code) on this computer, it just works; or enter an API key for a model (Anthropic, OpenAI, DeepSeek, OpenRouter …) in Kaipai's settings. The plugins page finds the tools and keys already on your computer and sets them up in one click.

项目和设置在你的用户文件夹下的 `lev/` 里 · Projects and settings live in `lev/` in your home folder.

## 说明 · Notes

- 安装包里的 `ffmpeg/` 是 [FFmpeg](https://ffmpeg.org/)（GPL），作为独立程序随附，来源见 `ffmpeg/SOURCE.txt`。· `ffmpeg/` in the package is [FFmpeg](https://ffmpeg.org/) (GPL), shipped as a separate program; where it came from: `ffmpeg/SOURCE.txt`.
- 问题和建议请提 [Issue](../../issues)。· Problems and ideas: open an [issue](../../issues).
