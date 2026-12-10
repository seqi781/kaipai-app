# Installing Kaipai — instructions for AI assistants

You are the user's AI assistant (Claude Code, Codex, Gemini CLI …) and they asked you to install **Kaipai (开拍)** on their computer and start it. Follow these steps in order. Reply in the user's language.

Kaipai installs with npm. It runs a small web server only this computer can reach (`127.0.0.1`) and is used in the browser. Projects and settings are in `~/lev/` (Windows: `%USERPROFILE%\lev`); its runtime (Python, libraries, ffmpeg) is in `~/lev/runtime/`.

Rules:
- No `sudo` or admin rights: install everything for the current user only.
- Don't ask the user to paste API keys into this chat. If a key is needed, they enter it in Kaipai themselves (step 5); only if they insist on giving it to you, use the stdin method in step 5.
- The first runtime setup downloads a few hundred MB and takes minutes. Give it a long timeout (15 minutes) or run it in the background and check back; tell the user it's downloading.

## 1. Check the computer

- **Node.js 18 or newer** is needed: `node -v`. If it's missing or too old, ask the user to install the LTS from https://nodejs.org (or with nvm, Homebrew, winget — whatever they use), then continue.
- Supported: macOS (Apple Silicon, Intel), Windows 10 / 11 64-bit, Linux x86-64 / arm64.
- About 3 GB of disk and 4 GB of RAM (8 GB recommended).

## 2. Install (this also upgrades to the latest version)

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
```

- On a permission error (EACCES) don't use sudo; install into the user's folder: `npm install -g --prefix ~/.local https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz`, and make sure `~/.local/bin` is on PATH.
- Afterwards `kaipai` should run. If the command isn't found, `npm prefix -g` shows where it went (the command is in its `bin/`; on Windows, in that folder itself).

## 3. Set up the runtime

```sh
kaipai setup
```

The first time it downloads uv, Python 3.12 and Kaipai's libraries, and ffmpeg if the computer has none (there's no ready download for Intel Macs: ask the user to `brew install ffmpeg`). It ends with `Kaipai is ready`. If it fails, run it again.

## 4. Start it and check it's running

`kaipai` starts Kaipai and opens the browser; it keeps running (closing the terminal stops it). When you start it for the user from a terminal, run it in the background:

- macOS / Linux: `nohup kaipai > ~/lev/kaipai.log 2>&1 &`
- Windows (PowerShell): `Start-Process kaipai -WindowStyle Minimized`

Then:

```sh
curl -s http://127.0.0.1:8790/api/version
```

JSON back means it's running. If port 8790 is taken, Kaipai picks another and prints the address (in its output, or `~/lev/kaipai.log`).

## 5. Give it an AI model

Kaipai needs a model to talk to. See what this computer already has:

```sh
kaipai /setup     # hardware, tools, Claude Code / Codex login, API keys found in the environment
kaipai /model     # model providers and which ones still need a key
```

Then, in this order:
1. **Claude is logged in** (`/setup` says logged in): nothing to do — Kaipai uses it. Kaipai ships its own Claude SDK, so the `claude` CLI need **not** be installed; `claude · not installed` under Tools is fine if Logins says logged in.
2. **Only real credentials count as logged in**: a leftover `oauthAccount` profile in `~/.claude.json` is not enough. If not logged in, ask the user to install [Claude Code](https://claude.com/claude-code) once, run `claude` in a terminal and log in (you can't do it for them). Then run `kaipai /setup` again. After a successful login, uninstalling the CLI is fine — Kaipai still uses the Keychain / credentials file.
3. **`/setup` found API keys** in the environment or shell files: run `kaipai /setup apply` — it sets them up.
4. **Otherwise** ask the user which provider they have an account with — DeepSeek, OpenAI, OpenRouter, Alibaba Cloud Bailian, or another OpenAI-compatible service — and let them enter the key themselves: in Kaipai in the browser, click the model button under the message box (left of Send) → the provider → "Add a key…".
   - Only if the user insists on giving you the key: `printf '%s' 'THE_KEY' | kaipai /model key PROVIDER` (stdin, not a command-line argument), then `kaipai /model PROVIDER MODEL` to use it.
5. Check it works: `kaipai /model test PROVIDER` should print `Works.`

Kaipai's plugins page (in the browser) also shows this computer's tools and keys and has "Set up all".

## 6. Finish

- Open http://127.0.0.1:8790 in the user's browser if it isn't open already.
- Tell the user how to open Kaipai from now on: run `kaipai` in a terminal (keep the terminal open).
- To try it right away: put a few videos or photos in, and say what to make.
- To upgrade later: click "Update now" when the web page shows "Update available", or run `kaipai update`.
- To uninstall: `npm uninstall -g kaipai`, then delete `~/lev/runtime/`; delete all of `~/lev/` to remove the projects too.

## If something goes wrong

- **`kaipai: command not found`**: npm's global bin folder isn't on PATH; find it with `npm prefix -g` and use the full path or add it to PATH.
- **`kaipai setup` download failed**: usually the network; run it again — finished downloads are kept.
- **The runtime is broken**: delete `~/lev/runtime/venv` and run `kaipai setup`.
- **Anything else**: show the user the error and point them to https://github.com/seqi781/kaipai-app/issues.
