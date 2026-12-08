# Installing Kaipai — instructions for an AI assistant

You are an AI assistant (Claude Code, Codex, Gemini CLI …) asked to install **开拍 Kaipai** on the user's computer and start it. Follow these steps in order. Reply to the user in the language they write in.

Kaipai is a desktop app (it brings its own Python and ffmpeg; there is no source code to build). It runs a small web server on this computer only (`127.0.0.1`) and is used in the browser. Projects and settings live in `~/lev/` (Windows: `%USERPROFILE%\lev`).

Rules:
- Don't use `sudo` or administrator rights; everything installs for the current user.
- Don't ask the user to paste API keys into this chat. If a key is needed, let them type it into Kaipai themselves (step 4); only if they insist on giving it to you, use the stdin method in step 4.
- Downloads are 400–600 MB and take a few minutes. Give the install command a long timeout (15 minutes), or run it in the background and check on it, and tell the user it's downloading.

## 1. Check the computer

| System | Supported |
|---|---|
| macOS 11+ on Apple Silicon (`uname -m` = `arm64`) | yes |
| Windows 10 / 11, 64-bit | yes |
| Linux x86-64 with glibc 2.35+ (Ubuntu 22.04+, Debian 12+, Fedora 36+ …) | yes |
| Intel Mac, Linux on ARM, 32-bit Windows | **not yet** — tell the user and stop |

It needs about 3 GB of free disk and 4 GB of RAM (8 GB recommended).

## 2. Install (this also upgrades an older install)

macOS and Linux:

```sh
curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.sh | sh
```

Windows (from PowerShell):

```powershell
irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex
```

Windows, if your shell is bash or cmd: `powershell -NoProfile -ExecutionPolicy Bypass -Command "irm https://raw.githubusercontent.com/seqi781/kaipai-app/main/install.ps1 | iex"`

The script downloads the latest release from https://github.com/seqi781/kaipai-app/releases, installs it and opens Kaipai (macOS and Windows open it right away; on Linux start it in step 3). If the download fails, run it again.

Where it ends up — `LEV` below means the `lev` command at this path:

| System | App | `LEV` |
|---|---|---|
| macOS | `/Applications/Kaipai.app` (or `~/Applications/Kaipai.app`) | `/Applications/Kaipai.app/Contents/Resources/Kaipai/lev` |
| Windows | `%LOCALAPPDATA%\Programs\Kaipai` | `%LOCALAPPDATA%\Programs\Kaipai\lev.cmd` |
| Linux | `~/.local/share/kaipai` | `~/.local/bin/lev` |

## 3. Check it's running

```sh
curl -s http://127.0.0.1:8790/api/version
```

A JSON answer means it's running. If not:
- Linux: start it with `~/.local/share/kaipai/Kaipai --no-browser &` (it uses port 8790, or a free port it prints if 8790 is taken).
- macOS: the log is `~/lev/desktop.log`; open the app again with `open -a Kaipai`.
- Windows: Kaipai's black console window shows the address; start it again with `"%LOCALAPPDATA%\Programs\Kaipai\Kaipai.cmd"`.
- If 8790 was busy, Kaipai picked another port and printed it (Linux / Windows window, macOS `~/lev/desktop.log`).

## 4. Give it an AI model

Kaipai needs a model to talk to. See what this computer already has:

```sh
LEV /setup     # hardware, tools, Claude Code / Codex login, API keys found in the environment
LEV /model     # model providers and which ones still need a key
```

Then, in this order:
1. **Claude Code is logged in** (`/setup` says so): nothing to do — Kaipai uses it.
2. **Claude Code is installed but not logged in**: ask the user to run `claude` in a terminal and log in (you can't do it for them). Then run `LEV /setup` again.
3. **`/setup` found API keys** in the environment or shell files: run `LEV /setup apply` — it sets them up.
4. **Otherwise** ask the user which provider they have an account with — DeepSeek, OpenAI, OpenRouter, Alibaba Cloud Bailian, or another OpenAI-compatible service — and let them enter the key themselves: in Kaipai in the browser, click the model button under the message box (left of Send) → the provider → "Add a key…".
   - Only if the user insists on giving you the key: `printf '%s' 'THE_KEY' | LEV /model key PROVIDER` (stdin, not a command-line argument), then `LEV /model PROVIDER MODEL` to use it.
5. Check it works: `LEV /model test PROVIDER` should print `Works.`

Kaipai's plugins page (in the browser) also shows this computer's tools and keys and has "Set up all".

## 5. Finish

- Open http://127.0.0.1:8790 in the user's browser if it isn't open already.
- Tell the user how to open Kaipai from now on: macOS — Kaipai in Applications; Windows — "开拍 Kaipai" in the Start menu or on the desktop (a black window appears; closing it stops Kaipai); Linux — "Kaipai" in the app menu.
- To try it right away: put a few videos or photos in, and say what to make. Or install the ready-made tutorial project (downloads about 520 MB of open movies): `LEV tutorial`.
- To upgrade later: run the install command again. To uninstall: see https://github.com/seqi781/kaipai-app#readme.

## If something goes wrong

- **"Only Apple Silicon" / "Only x86-64"**: that system isn't supported yet.
- **Linux: `lev: command not found`**: `~/.local/bin` isn't on PATH; use the full path or add it to the shell profile.
- **Windows: the download is very slow**: that's the network; let it run. Antivirus may scan the 400 MB installer for a minute.
- **Anything else**: show the user the error and point them to https://github.com/seqi781/kaipai-app/issues.
