Only Kaipai Local has a command line. Once installed, you have the `kaipai` command. Running from source, the command is `lev` and works the same way: `kaipai` hands any arguments it doesn't know to `lev`.

## Open, set up, update

| Command | What it does |
|---|---|
| `kaipai` | Opens Kaipai (the web page, reachable only from this computer); the first time, it sets up the runtime first |
| `kaipai web --port 8800 --no-browser` | Another port, without opening a browser |
| `kaipai setup` | Only sets up the runtime |
| `kaipai update` | Updates to the latest version |
| `kaipai telemetry show` | Shows the anonymous usage data sent once a day; `on` / `off` turns it on or off |

## Make videos in the terminal

| Command | What it does |
|---|---|
| `kaipai "make a 30-second vertical short"` | Starts a new project, does that once and exits (exit code 1 if it failed) |
| `kaipai -c` | Continues the last project, talking in the terminal |
| `kaipai -r NAME` | Opens a project by name, talking in the terminal |
| `kaipai run` | Lists the workflows and the last runs |
| `kaipai run WORKFLOW INPUT=VALUE …` | Runs a workflow with nobody watching and prints the result as JSON |
| `kaipai task "WHAT TO DO" FILE …` | Hands a job to a background agent in a new project (`--budget DOLLARS`, default 2) |
| `kaipai task [ID] [--stop]` | Lists the background tasks, shows one, or stops it |
| `kaipai run WORKFLOW --review …` | Review each run when it finishes; `kaipai review RUN` reviews a finished run |
| `kaipai schedule` | Run workflows at set times every day |
| `kaipai ideas`, `kaipai memory`, `kaipai works` | Ideas, memory, finished videos |

## Slash commands in a session

While talking to Kaipai in the terminal, type `/help` for all of them:

| Command | What it does |
|---|---|
| `/model` | Chooses the model; `/model key PROVIDER` enters a key, `/model test PROVIDER` checks it works |
| `/setup` | What this computer has: hardware, tools, logins, keys; `/setup apply` uses what it found |
| `/plugins` | Lists the plugins; `market`, `install`, `remove`, `on`, `off` manage them |
| `/media`, `/output` | List the footage and the finished videos |
| `/resume` | Lists past projects and opens one |
| `/cost` | What this session has cost so far |
| `/new`, `/exit` | Start over with a clear conversation, quit |

`/setup` and `/model` also work without a session, for example `kaipai /setup`.
