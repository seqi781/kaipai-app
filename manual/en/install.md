This page is about Kaipai Local: Kaipai installed on your own computer. If you'd rather not install anything, there is Kaipai Web; see [Kaipai Web or Kaipai Local](choose.md).

## Deploy with one sentence

Open your AI assistant in a terminal (Claude Code, Codex, Gemini CLI …) and send it this:

```text
Install Kaipai on my computer and start it, following https://github.com/seqi781/kaipai-app/blob/master/INSTALL.md
```

It does the rest: checks your computer can run Kaipai, installs it with npm, sets up its runtime, makes sure it's running, looks for an AI it can use (a Claude Code login, API keys), asks you step by step for anything missing, and opens Kaipai in your browser. No admin rights needed, and it won't ask you to paste keys into the chat.

## Requirements

- macOS (Apple silicon, Intel), Windows 10 / 11 64-bit, Linux x86-64 / arm64.
- 4 GB of memory or more (8 GB recommended) and about 3 GB of disk.
- [Node.js](https://nodejs.org) 18 or newer; the LTS version is fine.
- On an Intel Mac, `brew install ffmpeg` first.

## Install it yourself

```sh
npm install -g https://github.com/seqi781/kaipai-app/releases/latest/download/kaipai-npm.tgz
kaipai setup
kaipai
```

- The first `kaipai setup` downloads Python 3.12 and the libraries Kaipai uses (and ffmpeg, if your computer doesn't have it). It takes a few minutes and ends with `Kaipai is ready`.
- `kaipai` starts Kaipai and opens http://127.0.0.1:8790 in your browser; only this computer can reach it. Keep the terminal open: closing it stops Kaipai. Run `kaipai` whenever you want to use it.
- On a permission error, don't use sudo: run `npm install -g --prefix ~/.local` with the same address instead, and add `~/.local/bin` to your PATH.

Once it's installed, see [First steps](start.md).

## Update

Click “Update now” when “Update available” shows up in the page, or run `kaipai update` in a terminal. What changed in each version is in the [changelog](https://seqi.usehooo.com/en/changelog/).

## Uninstall

```sh
npm uninstall -g kaipai
```

Then delete `lev/runtime/` in your home folder (the runtime). To delete your projects too, delete the whole `lev/` folder.

## Troubleshooting

- **`kaipai: command not found`**: npm's global bin folder isn't on your PATH. Find it with `npm prefix -g`, then run Kaipai with the full path or add the folder to your PATH.
- **`kaipai setup` fails to download**: usually the network. Run it again; what's already downloaded isn't fetched twice.
- **The runtime is broken**: delete `~/lev/runtime/venv` and run `kaipai setup`.
- **Port 8790 is taken**: Kaipai picks another port and prints the address in the terminal.
- Anything else: please open a [GitHub issue](https://github.com/seqi781/kaipai-app/issues).

## Run it from source

You need Python 3.10+, Node.js 18+ and ffmpeg:

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
.venv/bin/lev-web
```

Then open http://127.0.0.1:8790 in a browser. The source is on GitHub under the MIT license; pull requests are welcome.

The main parts of the repository:

- `lev/`: the core, what every kind of video needs. Cut lists and rendering, media analysis, transcription and captions, the agent, plugins.
- `lev/core/`: the agent's brain. There are two, and you can swap them: the Claude Agent SDK, and LiteLLM for OpenAI, DeepSeek and other models.
- `lev/plugins/`: plugins, each one an MCP server. What one kind of video needs (talking heads, say) goes in a plugin, not the core.
- `AGENTS.md`: notes for AI assistants: where things are, how to run it from source, the rules to keep, how to swap in another core.
