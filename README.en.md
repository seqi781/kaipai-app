# Kaipai

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-8c8c8c?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-1677ff?style=for-the-badge)](README.en.md)

Edit videos with AI: add your footage, say what you want, and Kaipai picks the shots, cuts, adds captions and sound, and exports the video. Runs on your own computer; your footage stays there.

## Deploy with one sentence

Open your AI assistant in a terminal ([Claude Code](https://claude.com/claude-code), Codex, Gemini CLI …) and send it this:

```text
Install Kaipai on my computer and start it, following https://github.com/seqi781/kaipai-app/blob/main/INSTALL.md
```

It does the rest: checks your computer can run Kaipai, installs it with npm, sets up its runtime, makes sure it's running, looks for an AI it can use (a Claude Code login, API keys), asks you step by step for anything missing, and opens Kaipai in your browser. No admin rights needed, and it won't ask you to paste keys into the chat.

## Install it yourself

Install [Node.js](https://nodejs.org) 18 or newer (the LTS is fine), then run in a terminal:

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup
kaipai
```

- The first `kaipai setup` downloads Python 3.12 and Kaipai's libraries (and ffmpeg if your computer has none); it takes a few minutes.
- `kaipai` starts Kaipai and opens it in your browser; only this computer can reach it. Keep the terminal open — closing it stops Kaipai. Run `kaipai` each time you want to use it.
- On a permission error don't use sudo; use `npm install -g --prefix ~/.local https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz` and add `~/.local/bin` to your PATH.

Supports macOS (Apple Silicon, Intel), Windows 10 / 11 64-bit, Linux x86-64 / arm64. Needs 4 GB RAM or more (8 GB recommended) and 3 GB of disk. On an Intel Mac, `brew install ffmpeg` first.

## First run

Kaipai needs an AI model. If you've signed in to [Claude Code](https://claude.com/claude-code) on this computer, it just works; or enter an API key for a model (Anthropic, OpenAI, DeepSeek, OpenRouter …) in Kaipai. The plugins page finds the tools and keys already on your computer and sets them up in one click.

Projects and settings live in `lev/` in your home folder; upgrading or reinstalling leaves them alone.

## Upgrade

Click "Update now" when the web page shows "Update available", or run `kaipai update` in a terminal.

## Uninstall

```sh
npm uninstall -g kaipai
```

Then delete `lev/runtime/` (the runtime) in your home folder. Delete all of `lev/` to remove your projects too.

## Notes

- Kaipai downloads [FFmpeg](https://ffmpeg.org/) (GPL) and uses it as a separate program (or uses the one already on your computer); where it came from: `lev/runtime/ffmpeg/SOURCE.txt`.
- This repository holds only the released program and install guides (`INSTALL.md` is written for AI assistants), not the source code.
- Problems and ideas: open an [issue](../../issues).
