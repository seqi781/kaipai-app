"""Ideas a hosted 开拍 puts up for everyone (lev/ideas.py SITE_DIR): <hosted home>/ideas, read-only in each user's
开拍. Used by `lev hosted ideas` and the admin pages."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from .. import ideas
from . import accounts

IdeaError = ideas.IdeaError


def folder() -> Path:
    f = accounts.HOME / "ideas"
    f.mkdir(parents=True, exist_ok=True)
    return f


def packs() -> list[dict]:
    return ideas.site_packs(folder())


def hidden() -> list[str]:
    return ideas.site_hidden(folder())


def publish_file(source: str, replace: bool = False, base: Path | None = None) -> dict:
    """A shared idea (.kaipai-idea.zip, a file or a link). Returns the pack as listed (packs())."""
    got = ideas.add(source, base=base or Path.cwd(), replace=replace, into=folder())
    return _pack(got["name"])


def workflows_of(uid: str) -> list[str]:
    """The names of a user's saved workflows."""
    root = accounts.home_of(uid) / "workflows"
    out = []
    for d in sorted(root.iterdir()) if root.is_dir() else []:
        try:
            wf = json.loads((d / "workflow.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(wf, dict) and wf.get("name"):
            out.append(str(wf["name"]))
    return out


def publish_workflow(uid: str, workflow: str, replace: bool = False) -> dict:
    """One of a user's workflows, with the example video they set for it (shared from their 开拍 home, in a
    process of its own: that home is another LEV_HOME)."""
    with tempfile.TemporaryDirectory(dir=accounts.HOME, prefix=".publish-") as tmp:
        out = Path(tmp) / "idea.kaipai-idea.zip"
        env = {**os.environ, "LEV_HOME": str(accounts.home_of(uid))}
        env.pop("LEV_SITE_IDEAS", None)
        code = "import sys; from lev import ideas; ideas.share(sys.argv[1], sys.argv[2])"
        r = subprocess.run([sys.executable, "-c", code, workflow, str(out)], env=env, capture_output=True, text=True,
                           timeout=600)
        if r.returncode:
            raise IdeaError((r.stderr.strip().splitlines() or ["Could not share it."])[-1].split(": ", 1)[-1])
        got = ideas.add(str(out), replace=replace, into=folder())
    return _pack(got["name"])


def _pack(name: str) -> dict:
    return next((i for i in packs() if i["id"] == f"site:{name}"), {"id": f"site:{name}"})


def unpublish(name: str) -> str:
    """Take one down (workflows people kept from it stay theirs). Returns its id."""
    name = name.removeprefix("site:")
    dest = folder() / name
    if not name or name.startswith(".") or "/" in name or not (dest / "workflow.json").is_file():
        raise IdeaError(f"Nothing called {name!r} is put up.")
    shutil.rmtree(dest)
    return f"site:{name}"


def hide(idea_id: str, on: bool = True) -> list[str]:
    """Hide a built-in or plugin idea from everyone (on=False: show it again)."""
    now = hidden()
    if on:
        if idea_id.startswith(("site:", "workflow:", "shared:")) or not idea_id:
            raise IdeaError("Only built-in and plugin ideas are hidden; take a site idea down instead.")
        now = now + [idea_id]
    else:
        now = [x for x in now if x != idea_id]
    return ideas.set_site_hidden(folder(), now)
