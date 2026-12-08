# Kaipai

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-8c8c8c?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-1677ff?style=for-the-badge)](README.en.md)

Edit videos with AI: add your footage, say what you want, and Kaipai picks the shots, cuts, adds captions and sound, and exports the video. Runs on your own computer; your footage stays there.

## Deploy with one sentence

Open your AI assistant in a terminal ([Claude Code](https://claude.com/claude-code), Codex, Gemini CLI …) and send it this:

```text
Install Kaipai on my computer and start it, following https://github.com/seqi781/kaipai-app/blob/main/INSTALL.md
```

It does the rest: checks your computer can run Kaipai, downloads and installs it, makes sure it's running, looks for an AI it can use (a Claude Code login, API keys), asks you step by step for anything missing, and opens Kaipai in your browser. No admin rights needed, and it won't ask you to paste keys into the chat.

## Install it yourself: one command

Copy the line for your system, paste it into a terminal and press Enter. It downloads the latest version, installs it and opens Kaipai. Run it again any time to upgrade.

**macOS** (Apple Silicon, M1–M4) — open Terminal:

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

**Windows 10 / 11** — press `Win + R`, type `powershell`, press Enter, then paste:

```powershell
irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex
```

**Linux** (x86-64):

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

Afterwards: on macOS open Kaipai from Applications; on Windows open "开拍 Kaipai" from the Start menu or desktop; on Linux open "Kaipai" from the app menu. Kaipai opens in your browser; only this computer can reach it.

Needs: 4 GB RAM or more (8 GB recommended) and 3 GB of disk; the download is about 400–600 MB.

## First run

Kaipai needs an AI model. If you've signed in to [Claude Code](https://claude.com/claude-code) on this computer, it just works; or enter an API key for a model (Anthropic, OpenAI, DeepSeek, OpenRouter …) in Kaipai's settings. The plugins page finds the tools and keys already on your computer and sets them up in one click.

Projects and settings live in `lev/` in your home folder; upgrading or reinstalling leaves them alone.

## Install by hand

If you'd rather not use a command, download from [Releases](../../releases/latest):

| System | File |
|---|---|
| Windows 10 / 11 (64-bit) | `Kaipai-Setup-<version>-windows-x64.exe` |
| macOS 11+ (Apple Silicon) | `Kaipai-<version>-macos-arm64.dmg` |
| Linux (x86-64, glibc 2.35+) | `Kaipai-<version>-linux-x64.tar.gz` |

- **Windows**: run the installer. It isn't signed yet, so Windows may say "Windows protected your PC": click "More info" → "Run anyway".
- **macOS**: open the dmg and drag Kaipai into Applications. It isn't signed yet, so the first time macOS blocks it: open System Settings → Privacy & Security and click "Open Anyway".
- **Linux**: `tar xzf Kaipai-*-linux-x64.tar.gz && ./Kaipai/install.sh`

## Uninstall

- **Windows**: Settings → Apps → 开拍 Kaipai → Uninstall
- **macOS**: drag Kaipai from Applications to the Trash
- **Linux**: `rm -rf ~/.local/share/kaipai ~/.local/bin/lev ~/.local/share/applications/kaipai.desktop`

To delete your projects too, also remove `lev/` in your home folder.

## Notes

- `ffmpeg/` in the package is [FFmpeg](https://ffmpeg.org/) (GPL), shipped as a separate program; where it came from: `ffmpeg/SOURCE.txt`.
- This repository holds only the installers, install scripts and install guides (`INSTALL.md` is written for AI assistants), not the source code.
- Problems and ideas: open an [issue](../../issues).
