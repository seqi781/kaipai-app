"""插件：发现、开关、密钥（插件管理的内核，命令行 /plugins 和网页都用这里）。

每个能力插件是一个 MCP 服务器，清单用 Claude Code 插件格式：<插件目录>/.claude-plugin/plugin.json。
插件从两个地方找：
  内置：lev/plugins/<名字>/          随开拍代码发布
  用户：~/lev/plugins/<名字>/        用户自己装的（不碰程序目录，更新开拍不受影响）
同名时内置的优先，用户的跳过。

清单里 MCP 服务器写在 mcpServers 里，开拍自己的字段放在 metadata.lev：
  type（插件类型）、tools（[{name, side_effect, server?, confirm?}]，这些工具免审批；
  confirm: true 的反过来，每次调用前都问用户，用于往外发东西的工具，比如提 PR）、
  i18n（{en|zh: {name, description}}）、
  env（需要的密钥：[{name, url?, i18n?: {en|zh: 说明}}]，url 是去哪申请）、
  ideas（这个插件能做的「玩法」，见 lev/ideas.py）、
  load（什么时候加载："always" 每次对话一开始就加载，只给谁都用得上的几个：剪辑、转写、记忆；"run" 平时用到再
  加载，工作流运行和后台任务里一开始就加载；不写 = 用到再加载）、
  when（写给智能体看的一句英文：什么时候该加载这个插件；不写就用 description）。
用到再加载（plan()）：对话开始时只启动 always 的插件，其余的智能体只看到一行介绍，要用时调 plugin_load（两套内核
各自实现，规矩在 lev/core/__init__.py 的 plugin_request）。每个插件第一次加载时问用户一次，同意了记在
plugins.json 的 approved 里，以后不再问；用户自己从市场装的算已经同意；工作流里写明要用的插件，运行时算已经同意。
mcpServers 里的 ${...} 会被替换：
  ${LEV_PYTHON}          运行开拍的 Python
  ${CLAUDE_PLUGIN_ROOT}  插件目录（和 Claude Code 一样）
  ${LEV_HOME}            开拍的数据目录（~/lev）
  ${变量} / ${变量:-默认} 用户在开拍里填的密钥，没填再看环境变量
用到但没有值的变量，和 metadata.lev.env 里声明的一起，算作「需要的密钥」；缺了插件就不加载。

市场：lev/plugins/marketplace.json，我们挑过、试过的插件（Claude Code 的 marketplace.json 格式）。
  条目里直接写了 mcpServers、没有 source 的，安装时条目本身就成为 plugin.json；
  source 是 {"source": "github", "repo": "owner/repo"} 或 {"source": "url", "url": "<git 地址>"} 的，克隆下来。
  metadata.lev.requires：需要的程序（如 npx），没有就不装；metadata.lev.setup：装好后在插件目录里依次执行的命令。
  install() 装进 ~/lev/plugins/<名字>/，uninstall() 只能删用户装的。

用户的设置存在 ~/lev/plugins.json（只有自己能读，mode 600，不进仓库）：
    {"version": 1, "plugins": {"editor": {"enabled": false}, "hooo": {"env": {"USEHOOO_API_KEY": "sk-..."}},
                               "viral": {"approved": true}}}
密钥只在这里和传给插件进程时出现，列表里一律打码。改了之后新开的智能体会话才生效。
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .. import COMPILED, module_args
from ..projects import LEV_HOME

BUILTIN_DIR = Path(__file__).parent
USER_DIR = LEV_HOME / "plugins"
CONFIG = LEV_HOME / "plugins.json"
VERSION = 1
PYTHON_PLACEHOLDER = "${LEV_PYTHON}"
VAR = re.compile(r"\$\{([A-Za-z_][A-Za-z0-9_]*)(?::-([^}]*))?\}")
BUILTIN_VARS = {"LEV_PYTHON", "CLAUDE_PLUGIN_ROOT", "LEV_HOME", "LEV_PLUGINS"}  # LEV_PLUGINS: lev/plugins/ (market plugins' code ships there)
MARKET = BUILTIN_DIR / "marketplace.json"
MARKET_ONLY = {"source", "strict", "category", "tags"}  # 只属于市场条目、不写进 plugin.json 的字段


class PluginError(ValueError):
    pass


# ---------- 设置 ----------

def _load() -> dict:
    try:
        data = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data.setdefault("version", VERSION)
    if not isinstance(data.get("plugins"), dict):
        data["plugins"] = {}
    return data


def _save(data: dict) -> None:
    if _load()["version"] > VERSION:
        raise PluginError("~/lev/plugins.json was written by a newer 开拍; update 开拍 to change it.")
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "version": VERSION}, ensure_ascii=False, indent=2), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(CONFIG)


def _mask(value: str) -> str:
    return f"{value[:4]}…{value[-3:]}" if len(value) > 10 else ("•••" if value else "")


# ---------- 清单 ----------

def _shipped_tools() -> dict[str, list]:
    """市场插件里代码随开拍发布的（${LEV_PLUGINS}/market/…）现在有哪些工具。装的时候清单是抄下来的一份，开拍更新后代码
    多了工具，抄的那份里没有；以市场里现在写的为准。"""
    try:
        entries = json.loads(MARKET.read_text(encoding="utf-8")).get("plugins") or []
        return {e["name"]: t for e in entries if "${LEV_PLUGINS}" in json.dumps(e.get("mcpServers") or {})
                and (t := ((e.get("metadata") or {}).get("lev") or {}).get("tools"))}
    except (OSError, ValueError, KeyError):
        return {}


def _read_manifests() -> list[tuple[dict, Path, str]]:
    """所有合法清单：(清单, 插件目录, "builtin"/"user")。不合法的打警告跳过，不让开拍起不来。"""
    found, names = [], set()
    for source, base in (("builtin", BUILTIN_DIR), ("user", USER_DIR)):
        for path in sorted(base.glob("*/.claude-plugin/plugin.json")):
            try:
                m = json.loads(path.read_text(encoding="utf-8"))
                name = m["name"]
                servers = m.get("mcpServers") or {}
                lev = (m.get("metadata") or {}).get("lev") or {}
                if source == "user" and "${LEV_PLUGINS}" in json.dumps(servers) and name in (now := _shipped_tools()):
                    lev["tools"] = now[name]
                tools = lev.get("tools") or []
                if not isinstance(servers, dict) or not isinstance(tools, list):
                    raise ValueError("mcpServers must be an object, metadata.lev.tools a list")
                for t in tools:
                    server = t.get("server") or (next(iter(servers)) if len(servers) == 1 else None)
                    if not t.get("name") or server not in servers:
                        raise ValueError(f"tool {t!r}: missing name or unknown server")
                if name in names:
                    raise ValueError(f"a plugin named {name!r} already exists")
                names.add(name)
                found.append((m, path.parent.parent, source))
            except Exception as e:  # noqa: BLE001
                print(f"lev: skipping invalid plugin manifest {path}: {e}", file=sys.stderr)
    return found


def _env_spec(m: dict) -> list[dict]:
    """插件需要的密钥：清单声明的 + mcpServers 里用到、没有默认值的 ${变量}。"""
    spec = []
    for e in ((m.get("metadata") or {}).get("lev") or {}).get("env") or []:
        e = {"name": e} if isinstance(e, str) else dict(e)
        if e.get("name"):
            spec.append(e)
    declared = {e["name"] for e in spec}
    for var, default in VAR.findall(json.dumps(m.get("mcpServers") or {})):
        if var not in BUILTIN_VARS and default == "" and var not in declared:
            declared.add(var)
            spec.append({"name": var})
    return spec


def _value(var: str, stored: dict) -> str:
    return str(stored.get(var) or os.environ.get(var) or "")


def _sub(value, ctx: dict):
    """递归替换 ${...}。"""
    if isinstance(value, str):
        return VAR.sub(lambda mt: ctx.get(mt.group(1)) or os.environ.get(mt.group(1)) or (mt.group(2) or ""), value)
    if isinstance(value, list):
        return [_sub(v, ctx) for v in value]
    if isinstance(value, dict):
        return {k: _sub(v, ctx) for k, v in value.items()}
    return value


def _state(m: dict, settings: dict) -> tuple[bool, str, list[dict]]:
    """(是否开着, 状态 ready/needs_key/disabled, 密钥列表)。"""
    mine = settings["plugins"].get(m["name"]) or {}
    stored = mine.get("env") or {}
    env = []
    for e in _env_spec(m):
        v = _value(e["name"], stored)
        env.append({**e, "set": bool(v), "masked": _mask(v),
                    "from": "lev" if stored.get(e["name"]) else ("environment" if v else None)})
    enabled = mine.get("enabled", True)
    status = "disabled" if not enabled else ("needs_key" if any(not e["set"] for e in env) else "ready")
    return enabled, status, env


# ---------- 给核心用 ----------

def _wire(m: dict, root: Path, env: list[dict], settings: dict, python: str) -> tuple[dict, list[str]]:
    """一个插件的 (MCP 服务器配置, 免审批的工具名如 mcp__editor__probe)。"""
    servers, tools = {}, []
    stored = (settings["plugins"].get(m["name"]) or {}).get("env") or {}
    ctx = {e["name"]: _value(e["name"], stored) for e in env}
    ctx.update(LEV_PYTHON=python, CLAUDE_PLUGIN_ROOT=str(root), LEV_HOME=str(LEV_HOME), LEV_PLUGINS=str(BUILTIN_DIR))
    plugin_servers = m.get("mcpServers") or {}
    for sname, cfg in plugin_servers.items():
        cfg = _sub(dict(cfg), ctx)
        if cfg.get("type", "stdio") == "stdio":
            cfg.setdefault("args", [])  # a server added mid-conversation without it fails in the Claude CLI
            if env:
                # 声明了的密钥也直接放进插件进程的环境变量
                cfg["env"] = {**{e["name"]: ctx[e["name"]] for e in env}, **(cfg.get("env") or {})}
            if root.is_relative_to(BUILTIN_DIR) and os.environ.get("LEV_TASK_ID"):
                # a background task's agent: the built-in plugins know whose work it is (lev/tasks.py)
                cfg["env"] = {"LEV_TASK_ID": os.environ["LEV_TASK_ID"], **(cfg.get("env") or {})}
            _fix_command(cfg)
        servers[sname] = cfg
    for t in ((m.get("metadata") or {}).get("lev") or {}).get("tools") or []:
        sname = t.get("server") or next(iter(plugin_servers))
        if not t.get("confirm"):
            tools.append(f"mcp__{sname}__{t['name']}")
    return servers, tools


def load_plugins(python: str):
    """返回 (MCP 服务器配置, 免审批的工具名如 mcp__editor__probe)。只加载开着、密钥齐全的插件。"""
    settings = _load()
    servers, tools = {}, []
    for m, root, _ in _read_manifests():
        _, status, env = _state(m, settings)
        if status != "ready":
            continue
        s, t = _wire(m, root, env, settings, python)
        servers.update(s)
        tools += t
    return servers, tools


def _in_run(workdir) -> bool:
    """Is this agent a workflow run or a background task (nobody to ask, it must deliver)?"""
    if os.environ.get("LEV_TASK_ID"):
        return True
    try:
        from .. import workflows

        return bool(workdir and workflows.run_state(Path(workdir)))
    except Exception:  # noqa: BLE001
        return False


def plan(python: str, workdir=None) -> dict:
    """What an agent's session loads and when (both cores):
    {"always": {服务器: 配置}              对话一开始就启动的（清单 load: always；运行和后台任务里加上 load: run）
     "tools": [免审批的工具名]              所有能用的插件的，包括还没加载的
     "later": {插件名: {"servers": {服务器: 配置}, "tools": [这个插件的全部工具名], "about": 给智能体看的一行介绍,
                        "i18n": 清单里的名字和介绍, "approved": 用户同意过了没有}}   用到再加载的
     "unready": [(插件名, "needs_key" | "disabled")]}                               装了但现在用不了的"""
    settings = _load()
    run = _in_run(workdir)
    out = {"always": {}, "tools": [], "later": {}, "unready": []}
    for m, root, source in _read_manifests():
        lev = (m.get("metadata") or {}).get("lev") or {}
        _, status, env = _state(m, settings)
        if status != "ready":
            out["unready"].append((m["name"], status))
            continue
        servers, tools = _wire(m, root, env, settings, python)
        out["tools"] += tools
        if lev.get("load") == "always" or (lev.get("load") == "run" and run):
            out["always"].update(servers)
            continue
        names = [f"mcp__{t.get('server') or next(iter(servers))}__{t['name']}" for t in lev.get("tools") or []]
        about = " ".join(str(lev.get("when") or m.get("description") or "").split())
        out["later"][m["name"]] = {
            "servers": servers, "tools": names, "about": about[:400], "i18n": lev.get("i18n") or {},
            "approved": source == "user" or bool((settings["plugins"].get(m["name"]) or {}).get("approved"))}
    return out


def approve(*names: str) -> None:
    """The user said yes to these plugins (asked once, at the first load): never asked again."""
    data = _load()
    known = {m["name"] for m, _, _ in _read_manifests()}
    todo = [n for n in names if n in known and not (data["plugins"].get(n) or {}).get("approved")]
    if not todo:
        return
    for n in todo:
        data["plugins"].setdefault(n, {})["approved"] = True
    _save(data)


def confirm_tools() -> set[str]:
    """每次调用前都要问用户的插件工具（清单里 confirm: true），如 mcp__improve__improve_propose。"""
    out = set()
    for m, _, _ in _read_manifests():
        servers = m.get("mcpServers") or {}
        for t in ((m.get("metadata") or {}).get("lev") or {}).get("tools") or []:
            if t.get("confirm"):
                sname = t.get("server") or next(iter(servers))
                out.add(f"mcp__{sname}__{t['name']}")
    return out


def renderer(name: str) -> dict | None:
    """动效插件的渲染命令（清单 metadata.lev.render，见 lev/motion.py）：{"cmd": [...], "env": {...} | None,
    "version"}。插件没装、关着、缺密钥或者不是渲染插件 -> None。"""
    settings = _load()
    for m, root, _ in _read_manifests():
        if m["name"] != name:
            continue
        cmd = ((m.get("metadata") or {}).get("lev") or {}).get("render")
        _, status, env = _state(m, settings)
        if not cmd or status != "ready":
            return None
        stored = (settings["plugins"].get(name) or {}).get("env") or {}
        ctx = {e["name"]: _value(e["name"], stored) for e in env}
        ctx.update(LEV_PYTHON=sys.executable, CLAUDE_PLUGIN_ROOT=str(root), LEV_HOME=str(LEV_HOME),
                   LEV_PLUGINS=str(BUILTIN_DIR))
        cmd = [str(_sub(c, ctx)) for c in cmd]
        cfg = {"command": cmd[0]}
        _fix_command(cfg)
        return {"cmd": [cfg["command"], *cmd[1:]], "env": cfg.get("env"), "version": str(m.get("version") or "")}
    return None


def declared_ideas() -> list[tuple[str, list]]:
    """插件声明的玩法（清单 metadata.lev.ideas，见 lev/ideas.py）：[(插件名, [玩法, …])]。
    装了的插件和市场里没装的都算；同名的用市场条目里的（随开拍更新，装好的那份清单是安装时拷的）。"""
    found = {m["name"]: ((m.get("metadata") or {}).get("lev") or {}).get("ideas") for m, _, _ in _read_manifests()}
    try:
        entries = json.loads(MARKET.read_text(encoding="utf-8")).get("plugins") or []
    except (OSError, ValueError, AttributeError):
        entries = []
    for e in entries:
        ideas = ((e.get("metadata") or {}).get("lev") or {}).get("ideas")
        if e.get("name") and ideas:
            found[e["name"]] = ideas
    return [(name, ideas) for name, ideas in found.items() if isinstance(ideas, list) and ideas]


# ---------- 给界面用（命令行 /plugins、网页） ----------

def list_plugins() -> list[dict]:
    """所有插件和它们的状态。密钥打码。"""
    settings = _load()
    out = []
    for m, root, source in _read_manifests():
        lev = (m.get("metadata") or {}).get("lev") or {}
        enabled, status, env = _state(m, settings)
        out.append({
            "name": m["name"],
            "version": m.get("version"),
            "description": m.get("description"),
            "type": lev.get("type"),
            "i18n": lev.get("i18n", {}),
            "tools": lev.get("tools", []),
            "source": source,
            "path": str(root),
            "enabled": enabled,
            "status": status,
            "env": env,
            # 什么时候加载（always / run / later），第一次加载要不要问（自己装的、同意过的不问）
            "load": lev.get("load") if lev.get("load") in ("always", "run") else "later",
            "approved": source == "user" or bool((settings["plugins"].get(m["name"]) or {}).get("approved")),
        })
    return out


def _find(name: str) -> dict:
    for m, _, _ in _read_manifests():
        if m["name"] == name:
            return m
    raise PluginError(f"No such plugin: {name}")


def set_enabled(name: str, enabled: bool) -> None:
    _find(name)
    data = _load()
    data["plugins"].setdefault(name, {})["enabled"] = bool(enabled)
    _save(data)


def set_env(name: str, var: str, value: str) -> None:
    """填一个密钥；value 为空就删掉（之后会退回用环境变量）。"""
    m = _find(name)
    if var not in {e["name"] for e in _env_spec(m)}:
        raise PluginError(f"Plugin {name} does not use {var}")
    data = _load()
    env = data["plugins"].setdefault(name, {}).setdefault("env", {})
    if value:
        env[var] = value
    else:
        env.pop(var, None)
    _save(data)


# ---------- 市场、安装、卸载 ----------

def market() -> list[dict]:
    """市场里的插件，标出哪些已经装了。"""
    try:
        entries = json.loads(MARKET.read_text(encoding="utf-8")).get("plugins") or []
    except (OSError, ValueError) as e:
        raise PluginError(f"Cannot read the plugin market: {e}") from e
    from .. import system

    installed = {m["name"] for m, _, _ in _read_manifests()}
    info = system.cached()
    out = []
    for e in entries:
        lev = (e.get("metadata") or {}).get("lev") or {}
        problems = system.fit(lev, info)
        out.append({
            "fit": {"ok": not problems, "problems": problems},
            "machine": lev.get("machine") or {},
            "name": e["name"],
            "version": e.get("version"),
            "description": e.get("description"),
            "category": e.get("category"),
            "homepage": e.get("homepage"),
            "i18n": lev.get("i18n", {}),
            "requires": lev.get("requires", []),
            "env": _env_spec(e),
            "installed": e["name"] in installed,
        })
    return out


def _native(cmd: str) -> str:
    """Manifests are written the Unix way; on Windows a virtualenv keeps programs in Scripts\\ with .exe, and
    Python is "python" (or "py"), not "python3". The desktop build brings its own Python: "python3" is that one."""
    if cmd == "python3" and COMPILED:
        return sys.executable
    if os.name != "nt" or not cmd:
        return cmd
    m = re.match(r"^(.*?)\.venv/bin/([^/]+)$", cmd.replace("\\", "/"))
    if m:
        name = m.group(2) if m.group(2).lower().endswith((".exe", ".cmd", ".bat")) else m.group(2) + ".exe"
        return str(Path(m.group(1) or ".") / ".venv" / "Scripts" / name)
    if cmd == "python3" and not shutil.which("python3"):
        return "python" if shutil.which("python") else ("py" if shutil.which("py") else cmd)
    return cmd


def _fix_command(cfg: dict) -> None:
    """A bare command (npx, uvx …) that isn't on this process's PATH but is installed elsewhere (nvm,
    Homebrew …, see system.which) gets its full path, and those folders go on the plugin's PATH, so
    plugins work even under a service with a short PATH."""
    from .. import system

    args = cfg.get("args") or []
    if len(args) >= 2 and args[0] == "-m" and args[1].startswith("lev."):
        cfg["args"] = module_args(args[1], *args[2:])  # the compiled build can't -m
    cmd = _native(cfg.get("command") or "")
    if cmd and "/" not in cmd and os.sep not in cmd and not shutil.which(cmd) and system.which(cmd):
        cmd = system.which(cmd)
    cfg["command"] = cmd
    extra = system.extra_path()
    if extra:
        env = cfg.setdefault("env", {})
        env["PATH"] = os.pathsep.join(x for x in [env.get("PATH") or os.environ.get("PATH", ""), extra] if x)


def _run_setup(cmd: list, root: Path, log) -> None:
    ctx = {"CLAUDE_PLUGIN_ROOT": str(root), "LEV_HOME": str(LEV_HOME), "LEV_PYTHON": sys.executable,
           "LEV_PLUGINS": str(BUILTIN_DIR)}
    cmd = [str(_sub(c, ctx)) for c in cmd]
    cfg = {"command": cmd[0]}
    _fix_command(cfg)
    cmd[0] = cfg["command"]
    if not os.path.isabs(cmd[0]) and (root / cmd[0]).exists():
        cmd[0] = str(root / cmd[0])  # Windows looks for a relative program from our folder, not cwd
    env = {**os.environ, **({"PATH": cfg["env"]["PATH"]} if "env" in cfg else {})}
    log("$ " + " ".join(cmd))
    # output goes to log line by line as it comes (downloads print progress), the last lines explain a failure
    tail: list[str] = []
    try:
        p = subprocess.Popen(cmd, cwd=root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env,
                             stdin=subprocess.DEVNULL, bufsize=1, encoding="utf-8", errors="replace")
        deadline = time.monotonic() + 900
        for line in p.stdout:
            line = line.rstrip()
            if line:
                log("  " + line[-300:])
                tail = (tail + [line])[-5:]
            if time.monotonic() > deadline:
                p.kill()
                raise subprocess.TimeoutExpired(cmd, 900)
        code = p.wait(timeout=max(1, deadline - time.monotonic()))
    except (OSError, subprocess.TimeoutExpired) as e:
        raise PluginError(f"Setup step failed: {' '.join(cmd)}: {e}") from e
    if code != 0:
        raise PluginError(f"Setup step failed ({code}): {' '.join(cmd)}\n" + "\n".join(tail))


def install(name: str, log=print) -> dict:
    """从市场装一个插件到 ~/lev/plugins/<名字>/。log 收进度文字。出错时清理干净再抛 PluginError。"""
    try:
        entries = json.loads(MARKET.read_text(encoding="utf-8")).get("plugins") or []
    except (OSError, ValueError) as e:
        raise PluginError(f"Cannot read the plugin market: {e}") from e
    entry = next((e for e in entries if e.get("name") == name), None)
    if entry is None:
        raise PluginError(f"No plugin named {name} in the market")
    if any(m["name"] == name for m, _, _ in _read_manifests()):
        raise PluginError(f"Plugin {name} is already installed")
    lev = (entry.get("metadata") or {}).get("lev") or {}
    from .. import system

    problems = system.fit(lev, system.detect())  # look again: the user may have just installed something
    if problems:
        raise PluginError(f"Plugin {name} can't run on this computer: "
                          + "; ".join(system.problem_text(p) for p in problems))
    root = USER_DIR / name
    if root.exists():
        raise PluginError(f"{root} already exists; remove it first")
    source = entry.get("source")
    try:
        if source is None:
            root.joinpath(".claude-plugin").mkdir(parents=True)
            manifest = {k: v for k, v in entry.items() if k not in MARKET_ONLY}
            root.joinpath(".claude-plugin", "plugin.json").write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
            log(f"Wrote {root}/.claude-plugin/plugin.json")
        else:
            if isinstance(source, dict) and source.get("source") == "github":
                url = f"https://github.com/{source['repo']}.git"
            elif isinstance(source, dict) and source.get("source") == "url":
                url = source["url"]
            else:
                raise PluginError(f"Plugin {name}: unsupported source {source!r}")
            USER_DIR.mkdir(parents=True, exist_ok=True)
            log(f"Cloning {url}")
            r = subprocess.run(["git", "clone", "--depth", "1", url, str(root)],
                               capture_output=True, text=True, timeout=600, encoding="utf-8", errors="replace")
            if r.returncode != 0:
                raise PluginError(f"git clone failed: {r.stderr.strip()[-300:]}")
            setup_manifest = root / ".claude-plugin" / "plugin.json"
            if setup_manifest.exists():  # 仓库里的清单可能另有 setup
                lev = (json.loads(setup_manifest.read_text(encoding="utf-8")).get("metadata") or {}).get("lev") or lev
        # 装完之前清单先改名藏起来：半装好的插件不会被列出、也不会被智能体加载
        live = root / ".claude-plugin" / "plugin.json"
        hidden = live.with_name("plugin.json.installing")
        if live.exists():
            live.rename(hidden)
        for cmd in lev.get("setup") or []:
            _run_setup(cmd, root, log)
        if hidden.exists():
            hidden.rename(live)
    except BaseException:
        shutil.rmtree(root, ignore_errors=True)
        raise
    if not any(m["name"] == name for m, _, _ in _read_manifests()):
        shutil.rmtree(root, ignore_errors=True)
        raise PluginError(f"Plugin {name} was downloaded but its manifest is not valid")
    log(f"Installed {name}")
    try:  # keys this plugin needs that are already on this computer (shell files, environment …): use them
        from .. import system

        system.apply([s["id"] for s in system.suggestions() if s["id"].startswith(f"plugin_key:{name}:")], log)
    except Exception as e:  # noqa: BLE001 — the plugin is installed either way
        log(f"Could not look for its keys on this computer: {e}")
    return next(p for p in list_plugins() if p["name"] == name)


def uninstall(name: str) -> None:
    """删掉一个用户装的插件和它的设置（包括密钥）。内置插件只能关，不能删。"""
    found = next(((m, root, src) for m, root, src in _read_manifests() if m["name"] == name), None)
    if found is None:
        raise PluginError(f"No such plugin: {name}")
    _, root, source = found
    if source != "user":
        raise PluginError(f"{name} is built into 开拍; turn it off instead")
    shutil.rmtree(root)
    data = _load()
    if data["plugins"].pop(name, None) is not None:
        _save(data)
