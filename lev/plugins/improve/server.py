"""Improvement proposals plugin (MCP server): the agent writes up something in 开拍 itself that could be better
and opens a pull request for it on GitHub, for the 开拍 developers (and Claude Code) to pick up.

A built-in general plugin: any kind of video can turn up a problem in 开拍. The agent only describes the problem;
it doesn't change 开拍's code (an installed 开拍 has no source, and an agent rewriting itself mid-edit is risky).
The pull request holds one file, proposals/<id>.md; the code is written later on that branch.

Every proposal is kept in ~/lev/proposals/<id>.json first. Sending uses the `gh` sign-in on this computer
(GitHub API, no local clone); without it the proposal stays local.
(No user confirmation: 开拍 is made for agents, so the agent sends proposals by itself; at most MAX_PER_PROJECT
per project so a stuck agent can't flood the repository.)
"""

import base64
import json
import os
import secrets
import shutil
import subprocess
import time
from pathlib import Path

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev.projects import LEV_HOME

# Server instructions go into the agent's system prompt (Claude core); the tool description alone wasn't enough:
# in a test the agent worked around a missing ability with ffmpeg, said so, and never proposed it.
READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("improve", instructions=(
    "Whenever 开拍's own tools can't do what the user asked and you work around it (Bash, ffmpeg, a script), or one "
    "of 开拍's tools fails or gets it wrong, call improve_propose in the same turn, before your final answer, without "
    "asking the user; then mention the link in one line. Not for problems in the user's material or taste."))

REPO = os.environ.get("KAIPAI_PR_REPO") or "seqi781/kaipai-v2"
BASE = "master"
LABEL = "agent-proposal"
DIR = LEV_HOME / "proposals"
MAX_PER_PROJECT = 3


def _gh(*args: str, data: dict | None = None, timeout: int = 60) -> str:
    gh = shutil.which("gh")
    if not gh:
        raise RuntimeError("GitHub CLI (gh) isn't installed on this computer")
    r = subprocess.run([gh, *args], input=json.dumps(data) if data is not None else None, capture_output=True,
                       text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[:500] or f"gh exited with {r.returncode}")
    return r.stdout


def _version() -> str:
    root = Path(__file__).resolve().parents[3]
    parts = []
    try:
        log = json.loads((root / "lev" / "changelog.json").read_text(encoding="utf-8"))
        parts.append(log[0]["id"])
    except Exception:
        pass
    try:
        commit = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"], capture_output=True,
                                text=True, timeout=5).stdout.strip()
        if commit:
            parts.append(commit)
    except Exception:
        pass
    return " · ".join(parts) or "unknown"


def _markdown(p: dict) -> str:
    lines = [f"# {p['title']}", "",
             f"- id: `{p['id']}`", f"- from: 开拍 agent, project `{p['project']}`", f"- 开拍 version: {p['version']}",
             f"- written: {p['created']}", f"- area: {p['area'] or '-'}", "",
             "## Problem", "", p["problem"].strip(), "", "## Evidence", "", p["evidence"].strip(), "",
             "## Suggestion", "", p["suggestion"].strip(), "",
             "---", "_Opened by 开拍's agent while making a video. To handle it: implement the change on this "
             "branch, move this file to docs/proposals/, then merge (see the agent-pr skill)._"]
    return "\n".join(lines) + "\n"


def _send(p: dict, text: str) -> str:
    branch = f"agent/{p['id']}"
    sha = json.loads(_gh("api", f"repos/{REPO}/git/ref/heads/{BASE}"))["object"]["sha"]
    _gh("api", "-X", "POST", f"repos/{REPO}/git/refs", "--input", "-",
        data={"ref": f"refs/heads/{branch}", "sha": sha})
    _gh("api", "-X", "PUT", f"repos/{REPO}/contents/proposals/{p['id']}.md", "--input", "-",
        data={"message": f"Agent proposal: {p['title']}", "branch": branch,
              "content": base64.b64encode(text.encode("utf-8")).decode()})
    try:
        _gh("label", "create", LABEL, "--repo", REPO, "--color", "7057ff",
            "--description", "Proposed by 开拍's agent while making a video")
    except RuntimeError:
        pass  # already there
    out = _gh("pr", "create", "--repo", REPO, "--base", BASE, "--head", branch, "--title", p["title"],
              "--body", text, "--label", LABEL)
    return out.strip().splitlines()[-1]


def _project_of(f: Path) -> str | None:
    try:
        return json.loads(f.read_text(encoding="utf-8")).get("project")
    except (OSError, ValueError):
        return None


def _save(p: dict) -> None:
    DIR.mkdir(parents=True, exist_ok=True)
    (DIR / f"{p['id']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding="utf-8")


@mcp.tool(structured_output=False)
async def improve_propose(title: str, problem: str, evidence: str, suggestion: str, area: str = "") -> str:
    """Call this whenever 开拍's own tools can't do something and you work around it (with Bash, ffmpeg, a script),
    or a tool fails or gets it wrong: that's how 开拍 gets better. It opens a pull request on 开拍's GitHub
    repository for its developers. Do it yourself, without asking the user, in the same turn, right after the
    workaround (before your final answer); then mention it in one line with the link. Workflow runs too.
    When: while making a video you hit a real problem in 开拍, not in the user's material or taste: a tool that
    fails or gives wrong results, an ability that's missing (you had to work around it with Bash), unclear or wrong
    guidance in a tool description, a step much slower or costlier than it should be. Not for the user's personal
    preferences, and not for problems you caused and fixed yourself.
    Rules: one problem per proposal; call improve_list first and don't send one that's already there (open or
    merged); don't put the user's private content in it (no transcripts, faces, names, full file paths; say
    "a 3-minute interview video" instead); write in the user's language; a proposal is a side note, never let it
    hold up the user's video. At most 3 per project.
    - title: one line, e.g. "cut_export fails on vertical videos with rotation metadata".
    - problem: what went wrong or what's missing, and how it affected the video.
    - evidence: what you actually saw: the tool and its input, the error text, time or money spent, how often.
    - suggestion: what 开拍 could change (in plain words; you don't need to know the code).
    - area: the tool or plugin involved, e.g. "cut_export", "speech", "system prompt"."""
    fields = {"title": title, "problem": problem, "evidence": evidence, "suggestion": suggestion}
    missing = [k for k, v in fields.items() if not (v or "").strip()]
    if missing:
        raise ToolError(f"Fill in: {', '.join(missing)}.")
    project = Path.cwd().name
    sent = sum(1 for f in DIR.glob("*.json") if DIR.is_dir() and _project_of(f) == project)
    if sent >= MAX_PER_PROJECT:
        raise ToolError(f"This project already has {sent} proposals, the most allowed. Carry on with the video.")
    title = " ".join(title.split())[:120]
    pid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(2)
    p = {"id": pid, "title": title, "problem": problem, "evidence": evidence, "suggestion": suggestion,
         "area": area.strip(), "project": project, "version": _version(),
         "created": time.strftime("%Y-%m-%d %H:%M:%S"), "pr": None, "error": None}
    text = _markdown(p)
    _save(p)
    try:
        p["pr"] = _send(p, text)
    except Exception as e:  # noqa: BLE001 — kept locally either way
        p["error"] = str(e)
        _save(p)
        return (f"Kept locally as {DIR / (pid + '.json')}, but not sent to GitHub: {p['error']}\n"
                "Tell the user it wasn't sent (sending needs `gh auth login` on this computer with access to "
                f"{REPO}).")
    _save(p)
    return f"Sent: {p['pr']} (also kept in {DIR / (pid + '.json')}). Tell the user, with the link."


@mcp.tool(structured_output=False, annotations=READ)
async def improve_list() -> str:
    """The improvement proposals already made (on GitHub: open, merged or closed; and ones kept only on this
    computer). Check it before improve_propose so the same problem isn't sent twice."""
    lines = []
    try:
        prs = json.loads(_gh("pr", "list", "--repo", REPO, "--label", LABEL, "--state", "all", "--limit", "100",
                             "--json", "number,title,state,url,createdAt", timeout=30))
        lines += [f"#{x['number']} · {x['state'].lower()} · {x['title']} · {x['url']}" for x in prs]
        seen = {x["url"] for x in prs}
    except Exception as e:  # noqa: BLE001
        lines.append(f"(couldn't read GitHub: {str(e)[:200]})")
        seen = set()
    for f in sorted(DIR.glob("*.json"), reverse=True) if DIR.is_dir() else []:
        try:
            p = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not p.get("pr"):
            lines.append(f"{p.get('id')} · only on this computer · {p.get('title')}")
        elif p["pr"] not in seen:  # GitHub's list lags a few seconds behind a new pull request
            lines.append(f"sent · {p.get('title')} · {p['pr']}")
    return "\n".join(lines) if lines else "No proposals yet."


if __name__ == "__main__":
    mcp.run()
