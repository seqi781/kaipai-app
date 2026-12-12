# Kaipai

[![中文](https://img.shields.io/badge/%E8%AF%AD%E8%A8%80-%E4%B8%AD%E6%96%87-8c8c8c?style=for-the-badge)](README.md) [![English](https://img.shields.io/badge/Language-English-1677ff?style=for-the-badge)](README.en.md)

**Say one sentence, get a finished video.**

**Open source (MIT): anyone can rewrite the core.**

Kaipai is an AI video editor that runs on your own computer. Add your videos, photos and music and say what you want: it looks through the footage, picks the shots, cuts, adds captions and music, and exports the video. Every version shows up in the conversation as a preview you can play; if something's off, just say so.

![Six videos Kaipai made on its own, playing side by side](assets/showcase.gif)

Those six are from one night in which Kaipai made 35 short videos. [Watch a real run](assets/demo-zh.mp4) (37 s, sped up in the middle; recorded in the Chinese interface, an English recording is on the way): one sentence in, the cut ready in 3 min 15 s, for $0.11.

## Deploy with one sentence

Open your AI assistant in a terminal ([Claude Code](https://claude.com/claude-code), Codex, Gemini CLI …) and send it this:

```text
Install Kaipai on my computer and start it, following https://github.com/seqi781/kaipai-app/blob/master/INSTALL.md
```

It does the rest: checks your computer can run Kaipai, installs it with npm, sets up its runtime, makes sure it's running, looks for an AI it can use (a Claude Code login, API keys), asks you step by step for anything missing, and opens Kaipai in your browser. No admin rights needed, and it won't ask you to paste keys into the chat.

## What it made

In one night (10.5 hours) Kaipai made 35 short videos. The first two were made in a conversation and saved as workflows; the rest ran in the background, one after another. Finding public-domain stories or news, writing the script, generating pictures, voice-over, cutting, music: Kaipai did all of it. The agent's model costs came to about $11.

<details>
<summary>All 35 covers</summary>

![The covers of all 35 videos](assets/wall-en.jpg)

</details>

The pictures are AI-generated, with Codex on a ChatGPT subscription (not counted in the $11). The music is by Kevin MacLeod (CC BY 4.0).

## What it does

- **Edits your footage**: add videos, photos and music, and say what you want. Every version is in the conversation, ready to play; say what to change and it changes just that.
- **People talking**: it transcribes the speech, picks by sentence, cuts pauses and slips, and the captions follow the words.
- **No footage? Fine**: with plugins it finds a public-domain story for a script, then generates pictures, clips and voice-over, and makes a short video.
- **Save what worked as a workflow**: give it a new topic and it runs again in the background; queue up a batch.
- **Break down a hit, make your own**: send a link to a video that took off. It takes apart every shot and transition, the pacing, the beat cuts and the hook of the first three seconds, and says why it works. Then it makes one on the same structure with all-new pictures and music, and puts it side by side with the original. Nothing of the original's footage, music or words goes in.
- **A video craft knowledge base**: nearly 200 notes distilled from over 100 open-source projects: hooks and scripts, shot sizes and camera moves, AI prompts, editing rhythm, sound, captions, motion graphics, colour, each platform. It looks things up before it makes a video. The web app draws them as a clickable map, and Obsidian opens them as they are.
- **Several agents at once**: see how far each one has got, live in the conversation.
- **Plugins**: motion graphics and 3D titles (Remotion), AI images, AI voices and more, one click on the plugins page.

![The video craft knowledge base: 196 notes drawn as a map, "The first 3 seconds" open with the openings that work](assets/knowledge-en.jpg)

## Open source: anyone can rewrite the core

All of Kaipai's source is in this repository, under the MIT license: anyone can change it, or rewrite the core from scratch. Kaipai's code was written by Claude Code in the first place, with the author designing the architecture, so the easiest way to change it is with an AI too: clone the repository, open it with Claude Code or Codex, and tell it what you want.

- `lev/`: the core, what every kind of video needs: cut lists and rendering, media analysis, transcripts and captions, the agent, plugins.
- `lev/core/`: the agent's brain. There are two, and you can switch: the Claude Agent SDK (`claude_sdk.py`), and LiteLLM (`litellm_loop.py`) for OpenAI, DeepSeek and other models.
- `lev/plugins/`: plugins, each one an MCP server. What only one kind of video needs (talking-head cuts, say) goes in a plugin, not the core.
- `web/`: the web app (React).
- `deploy/`: packaging, releases, deployment.

[AGENTS.md](AGENTS.md) in this repository is written for AI assistants: where things are, how to run it from source, the rules to keep while changing it, and how to swap in another core. Claude Code and Codex read it by themselves when they open the repository.

To run it from source (you need Python 3.10+, Node.js 18+ and ffmpeg):

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
.venv/bin/lev-web
```

Then open http://127.0.0.1:8790 in a browser. Pull requests are welcome.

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

## Docs

How to use it, what it costs and what leaves your computer are in the [manual](manual/en/README.md) (the same pages on the website: https://seqi.usehooo.com/en/docs/ ):

- [Kaipai Web or Kaipai Local](manual/en/choose.md): The two ways to use Kaipai side by side: who each is for, what each has and leaves out.
- [Install, update, uninstall](manual/en/install.md): Kaipai Local: hand one sentence to your AI assistant, or install it yourself with npm; requirements and troubleshooting.
- [Kaipai Web](manual/en/web.md): Signing up, entering a key, storage, and what Kaipai Web leaves out.
- [First steps](manual/en/start.md): Finding your way around, the guided tour, connecting an AI model, your first video, memory, where projects live.
- [Workflows, ideas and background tasks](manual/en/workflows.md): Save what worked as a workflow and it makes the next ones in the background; try a ready-made idea once and keep it.
- [Plugins](manual/en/plugins.md): The built-in plugins and the plugin market: voice-over, images, motion graphics, web sources …
- [Cost and privacy](manual/en/cost-privacy.md): What you pay for and how to cap it; what leaves your computer on Kaipai Local and on Kaipai Web.
- [Command line](manual/en/cli.md): Kaipai Local's kaipai and lev commands, and the slash commands in a session.

A few things up front:

- **Model**: Kaipai uses your own AI model. If [Claude Code](https://claude.com/claude-code) is signed in on your computer it just works, or enter an API key (Anthropic, OpenAI, DeepSeek, OpenRouter …). Kaipai itself is free; the 35 videos above averaged about $0.30 each (Claude Sonnet).
- **Privacy**: your media stays on your computer; to understand it, Kaipai sends frames and text from it to the model you chose. Kaipai Local sends anonymous usage data once a day (no conversations, file names, media or keys); see exactly what under Plugins → This computer and turn it off there, or run `kaipai telemetry off`.
- **Updating and uninstalling**: `kaipai update`; `npm uninstall -g kaipai`, then delete `lev/runtime/` in your home folder. Projects and settings live in `lev/` and are left alone by updates and reinstalls.
- **Rather not install?** Kaipai Web (sign up and use it) is getting ready to open; see [Kaipai Web or Kaipai Local](manual/en/choose.md).

## Notes

- License: [MIT](LICENSE). Fonts, sample music and other third-party material: see [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md).
- Kaipai downloads [FFmpeg](https://ffmpeg.org/) (GPL) and uses it as a separate program (or uses the one already on your computer); where it came from: `lev/runtime/ffmpeg/SOURCE.txt`.
- `INSTALL.md` is the install guide written for AI assistants.
- Problems and ideas: open an [issue](../../issues); pull requests are welcome too.
