# 开拍 Kaipai：给 AI 助手的说明 / Notes for AI assistants

中文在前，[English below](#english)。

## 中文

你在开拍的源码仓库里。开拍是一个 AI 剪辑智能体：用户放进素材、说想要什么，智能体自己看素材、写剪辑单、出片。用户让你改开拍，甚至把内核整个重写，都可以。这份说明讲东西在哪、怎么从源码跑起来、改的时候守哪些规矩。

### 东西在哪

- `lev/`：内核，一个 Python 包（内部名字叫 `lev`）。
  - `lev/core/`：智能体。`__init__.py` 定义接口：`create_agent(...)` 返回一个 `Agent`，`agent.run(要求)` 异步产出 `Event`（`text`、`tool_call`、`tool_result`、`done`、`error` 等）。现在有两套实现：
    - A：`claude_sdk.py`，基于 Claude Agent SDK；
    - B：`litellm_loop.py`，自己写的工具循环，通过 LiteLLM 接 OpenAI 兼容接口、DeepSeek、OpenRouter 等。
    - `providers.py` 管用哪个服务商、哪个模型。`allowance.py`：共用 Key 上的试用额度（`LEV_TRIAL_USD`，网页版用），`create_agent` 返回的智能体每一轮的花费都记进去，用完就拒绝，两套实现一样。系统提示词在 `lev/prompts/`，中英各一份（`system.zh.md`、`system.md`）。
  - `lev/cut.py`：剪辑单。AI 和人改的都是它；读、写、检查、出片（ffmpeg）只在这里写一份。
  - `lev/media_index.py`：素材理解，给每个素材写一份索引；`lev/transcript.py`：本地转写（faster-whisper）。
  - `lev/motion.py`：动效片段；`lev/workflows.py`、`lev/tasks.py`：工作流和后台任务（派活的规矩：验收标准、交付前自查、验收通过或带着意见退回、干活的中途反问）；`lev/recipes.py`：网页配方；`lev/works.py`：项目的成片（和剪辑版本分开）；`lev/bible.py`：设定集（项目里每个镜头都要保持一样的人物、产品、地点、画风、声音，生图生视频的插件自动照着来）；`lev/shots.py`：分镜表（每个镜头、谁在做、生成了几条、选了哪条、为什么返工；生成的文件自动记上去）；`lev/ideas.py`：玩法（能做哪几种视频，插件在清单 `metadata.lev.ideas` 里声明；玩法和工作流是同一种东西的两个用法：玩法共享、拿来试，工作流是自己的；试一次、收下成工作流、把工作流分享成玩法包、把别人的玩法包加进来）；`lev/knowledge.py`：做片知识库（插件带的笔记，清单 `metadata.lev.knowledge`；`lev knowledge fetch` 下载的开源资料；全文索引）；`lev/memory.py`：长期记忆（用户让开拍记住的话，`~/lev/memory/` 里一条一个文本文件，只在用户提到时保存，每次对话写进系统提示词）。
  - `lev/projects.py`、`lev/sessions.py`：项目和对话记录；`lev/machine.py`、`lev/system.py`：适配这台电脑；`lev/render_cache.py`：出片的中间画面留一份，没改的段不重做；`lev/jobs.py`：插件里要等几分钟的生成先开始、后取结果（`background`、`ai_wait`），会话断了也能接着取。只查不改的插件工具标上 `readOnlyHint`，两套核心都会让它们同时跑。`lev/tool_errors.py`：插件的服务器用里面的 `PluginServer`（出错时把真正的原因告诉智能体），生成服务拒绝时用 `Refusals` 说明是哪一种、该怎么办。
  - `lev/cli.py`：命令行 `lev`；`lev/server/`：网页后端（FastAPI，命令 `lev-web`）。`lev/hosted/`：把开拍开成多人登录使用的网站（`lev hosted serve`）：门口服务管账号和登录，把每个人的请求原样转给这个人自己的一套开拍（自己的 `LEV_HOME`，用到时启动、闲置停掉；本机试用是普通进程，服务器上 `--runner docker` 每人一个容器）；这套开拍以 `LEV_HOSTED=1` 运行，不能更新服务、不能给电脑装软件和插件。
  - `lev/plugins/`：插件，每个是一个 MCP 服务器（`<名字>/.claude-plugin/plugin.json` 加 `server.py`）。内置的有剪辑（`cut`）、口播（`talk`）、转写（`speech`）、网页资料（`web`）、网页配方（`recipe`）、工作流（`workflow`）、做片知识库（`knowledge`，笔记在 `knowledge/notes/`，Obsidian 能直接打开）、制片档案（`production`：设定集和分镜表）、记忆（`memory`）、爆款拆解（`viral`）等；插件市场的在 `market/` 和 `marketplace.json`。插件用到再加载：对话开始只启动清单里 `metadata.lev.load` 是 `always` 的（剪辑、转写、记忆），其余的智能体用 `plugin_load` 加载，每个插件第一次加载问用户一次（`lev/plugins/__init__.py` 的 `plan()`、`lev/core/__init__.py` 的 `plugin_request`，两套内核各自启动插件）。
  - `lev/changelog.json`：给用户看的更新日志，中英两份。
- `web/`：网页前端（React + Vite）。界面文字在 `web/src/i18n/zh.json` 和 `en.json`。
- `deploy/`：npm 包（`deploy/npm/`）、桌面版、更新脚本。
- `manual/`：用户手册，中英各一份（`zh/`、`en/`，目录在 `index.json`），官网的文档页从这里取。功能、命令、界面文字变了，在同一次提交里改它。
- `tests/smoke.py`：冒烟测试，不用账号和 Key。

### 从源码跑起来

要先装好 Python 3.10 以上（推荐 3.12）、Node.js 18 以上、ffmpeg。

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
LEV_HOME=/tmp/kaipai-dev .venv/bin/lev-web --port 8790
```

然后在浏览器打开 http://127.0.0.1:8790 。

- Windows 上把 `.venv/bin/` 换成 `.venv\Scripts\`。
- `LEV_HOME` 是开拍放项目和设置的地方，默认是用户文件夹下的 `lev/`。试改动时用一个临时目录，免得动到真实的项目。
- 命令行版：`.venv/bin/lev`。
- 模型：电脑上登录了 Claude Code 就能直接用；也可以在网页的模型面板里填 API Key。
- 改了 `web/` 要重新 `npm run build`，或者开着 `npm run dev`。
- 测试：`.venv/bin/python tests/smoke.py`。
- 更新：`git pull`；依赖变了就再跑一次 `.venv/bin/pip install -e .`，改了网页就再 `npm run build`，然后重启 `lev-web`。

### 改的时候守的规矩

1. **两套内核能力一致**：给智能体加能力（工具、权限、上下文处理……），A 和 B 两边都要做。
2. **内核只放各种视频都用得上的东西**：某类视频专门的做法（口播、带货、vlog……）做成插件，用内核已有的能力来实现。插件需要内核没有的能力，就把它做成通用能力加进内核，不把某个领域的逻辑写进内核。
3. **中英两份**：界面文字、提示信息、文档、给模型的提示词（系统提示词、插件说明）都要中英各一份。命令行只用英文。
4. **数据向前兼容**：旧代码遇到新版本写的数据（比如更高版本的索引），不能降级重写。
5. **不提交密钥和个人信息**。
6. 用户能感觉到的改动，在 `lev/changelog.json` 最前面加一条，中英各几句。

### 重写内核

两套实现都自带一个 `ask_user` 工具（`lev/core/__init__.py` 的 `user_question`）：智能体缺画幅、时长这类信息时问用户一个带选项的问题，走的是创建智能体时传进来的 `ask` 回调（网页是对话里的卡片，命令行是编号选择，没人可问时让智能体自己定）。

想换一套智能体实现（自己的工具循环、别的 SDK 都行）：写一个满足 `lev/core/__init__.py` 里 `Agent` 协议的类，在 `create_agent()` 里接上。命令行、网页、工作流、后台任务都只认这个接口，不用改。`litellm_loop.py` 可以当参考：它就是一份完整的「自己写的工具循环」。

改好了欢迎在 https://github.com/seqi781/kaipai-app 提 PR。

## English

You are in Kaipai's source repository. Kaipai is an AI video-editing agent: the user adds media and says what they want, and the agent looks through the footage, writes a cut list and renders the video. If the user asks you to change Kaipai, or to rewrite its core from scratch, go ahead. These notes say where things are, how to run it from source, and the rules to keep while changing it.

### Where things are

- `lev/`: the core, a Python package (internally called `lev`).
  - `lev/core/`: the agent. `__init__.py` defines the interface: `create_agent(...)` returns an `Agent`, and `agent.run(request)` yields `Event`s asynchronously (`text`, `tool_call`, `tool_result`, `done`, `error` and so on). There are two implementations now:
    - A: `claude_sdk.py`, on the Claude Agent SDK;
    - B: `litellm_loop.py`, a tool loop of its own, reaching OpenAI-compatible APIs, DeepSeek, OpenRouter and more through LiteLLM.
    - `providers.py` decides which provider and model are used. The system prompts are in `lev/prompts/`, one in Chinese and one in English (`system.zh.md`, `system.md`).
    - `allowance.py`: the trial allowance on shared keys (`LEV_TRIAL_USD`, used by Kaipai Web); every run of the agent `create_agent` returns is counted, and refused once it is used up, the same for both implementations.
  - `lev/cut.py`: the cut list. AI and people edit the same thing; reading, writing, checking and rendering it (ffmpeg) live only here.
  - `lev/media_index.py`: media understanding, one index per file; `lev/transcript.py`: local transcription (faster-whisper).
  - `lev/motion.py`: motion clips; `lev/workflows.py`, `lev/tasks.py`: workflows and background tasks (the rules of handing out work: acceptance criteria, the helper's own check before delivering, accepting or sending back with what to fix, a helper asking mid-task); `lev/recipes.py`: web recipes; `lev/works.py`: a project's finished videos (apart from the cut drafts); `lev/bible.py`: the bible (the people, products, places, look and voices that stay the same in every shot of a project; the image and video plugins follow it by themselves); `lev/shots.py`: the shot list (every shot, who is making it, its takes, the one chosen, why a shot was redone; generated files are recorded on it by themselves); `lev/ideas.py`: ideas, the kinds of video 开拍 can make (plugins declare theirs in `metadata.lev.ideas`; an idea and a workflow are the same thing used two ways: ideas are shared, to try; workflows are the user's own; try one, keep it as a workflow, share a workflow as an idea package, add a package someone shared); `lev/knowledge.py`: the video craft knowledge base (notes plugins bring, `metadata.lev.knowledge`; open-source sources downloaded by `lev knowledge fetch`; full-text search); `lev/memory.py`: long-term memory (what the user asked 开拍 to remember, one text file each in `~/lev/memory/`, saved only when the user asks, put in the system prompt of every conversation).
  - `lev/projects.py`, `lev/sessions.py`: projects and conversation logs; `lev/machine.py`, `lev/system.py`: fitting in with this computer; `lev/render_cache.py`: the intermediate pictures of a render are kept, so segments that did not change are not made again; `lev/jobs.py`: plugin work that takes minutes is started now and collected later (`background`, `ai_wait`), also after the conversation was closed. Plugin tools that only look something up carry `readOnlyHint`: both cores run them side by side. `lev/tool_errors.py`: plugins run on its `PluginServer` (a failure tells the agent the real reason), and `Refusals` says what kind of refusal a generation service gave and what to do about it.
  - `lev/cli.py`: the `lev` command line; `lev/server/`: the web backend (FastAPI, command `lev-web`). `lev/hosted/`: 开拍 as a website many people sign in to (`lev hosted serve`): a gateway keeps accounts and sign-ins and passes each person's requests, unchanged, to their own 开拍 (its own `LEV_HOME`, started when needed, stopped when idle; a plain process for trying it out, one container per person with `--runner docker` on a server); that 开拍 runs with `LEV_HOSTED=1` and can't update the service or install software or plugins on the computer.
  - `lev/plugins/`: plugins, each one an MCP server (`<name>/.claude-plugin/plugin.json` plus `server.py`). Built in: cutting (`cut`), talking-head edits (`talk`), transcription (`speech`), web sources (`web`), web recipes (`recipe`), workflows (`workflow`), the video craft knowledge base (`knowledge`, notes in `knowledge/notes/`, an Obsidian vault as is), production records (`production`: the bible and the shot list), memory (`memory`), viral breakdowns (`viral`) and more; the plugin market's are in `market/` and `marketplace.json`. Plugins load when they are needed: a conversation starts with the ones whose manifest says `metadata.lev.load: always` (cutting, transcription, memory); the agent loads the others with `plugin_load`, and the user is asked once, the first time a plugin is ever loaded (`plan()` in `lev/plugins/__init__.py`, `plugin_request` in `lev/core/__init__.py`; each core starts plugins its own way).
  - `lev/changelog.json`: the changelog users see, in Chinese and English.
- `web/`: the web front end (React + Vite). Interface text is in `web/src/i18n/zh.json` and `en.json`.
- `deploy/`: the npm package (`deploy/npm/`), the desktop build, update scripts.
- `manual/`: the user manual in Chinese and English (`zh/`, `en/`, contents in `index.json`); the website's docs pages are built from it. When a feature, command or label changes, change it in the same commit.
- `tests/smoke.py`: a smoke test that needs no account or key.

### Running it from source

You need Python 3.10 or newer (3.12 recommended), Node.js 18 or newer, and ffmpeg.

```sh
git clone https://github.com/seqi781/kaipai-app.git
cd kaipai-app
python3 -m venv .venv
.venv/bin/pip install -e .
cd web && npm install && npm run build && cd ..
LEV_HOME=/tmp/kaipai-dev .venv/bin/lev-web --port 8790
```

Then open http://127.0.0.1:8790 in a browser.

- On Windows, use `.venv\Scripts\` instead of `.venv/bin/`.
- `LEV_HOME` is where Kaipai keeps projects and settings, `lev/` in your home folder by default. Use a temporary folder while trying changes, so your real projects stay untouched.
- The command line: `.venv/bin/lev`.
- Models: if Claude Code is signed in on this computer, it just works; or enter an API key in the model panel of the web page.
- After changing `web/`, run `npm run build` again, or keep `npm run dev` running.
- Tests: `.venv/bin/python tests/smoke.py`.
- Updating: `git pull`; run `.venv/bin/pip install -e .` again if the dependencies changed and `npm run build` if the web page did, then restart `lev-web`.

### Rules while changing it

1. **Both cores can do the same things**: a new ability for the agent (a tool, a permission, context handling…) goes into A and B alike.
2. **The core holds only what every kind of video needs**: what one kind of video needs (talking heads, product videos, vlogs…) goes in a plugin, built on what the core already offers. If a plugin needs something the core lacks, add it to the core as a general ability, never the domain logic itself.
3. **Chinese and English**: interface text, messages, docs and the prompts for the model (system prompts, plugin descriptions) each come in both languages. The command line is English only.
4. **Data stays forward compatible**: old code that meets data written by a newer version (a higher index version, say) must not rewrite it in the older format.
5. **No keys, no personal information** in commits.
6. For changes users will notice, add an entry at the top of `lev/changelog.json`, a few sentences in each language.

### Rewriting the core

Both implementations carry an `ask_user` tool (`user_question` in `lev/core/__init__.py`): when the aspect ratio, the length or the like is missing, the agent asks the user one question with choices through the `ask` callback given to `create_agent` (a card in the web conversation, a numbered list in the CLI; with nobody to ask, the agent decides itself).

To swap in a different agent (your own tool loop, another SDK): write a class that follows the `Agent` protocol in `lev/core/__init__.py` and hook it up in `create_agent()`. The command line, the web app, workflows and background tasks only use that interface, so they stay as they are. `litellm_loop.py` is a good reference: it is a complete tool loop of its own.

Pull requests are welcome at https://github.com/seqi781/kaipai-app.
