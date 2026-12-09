"""Release notes for a desktop version: the changelog entries added since the previous version tag, 中文 then English.

    python deploy/desktop/notes.py v0.2.0 > notes.md
"""

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]


def git(*a: str) -> str:
    return subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, text=True, encoding="utf-8").stdout.strip()


def changelog(rev: str | None) -> list[dict]:
    try:
        text = git("show", f"{rev}:lev/changelog.json") if rev else (REPO / "lev/changelog.json").read_text("utf-8")
        return json.loads(text)
    except ValueError:
        return []


def main(tag: str) -> None:
    prev = git("describe", "--tags", "--abbrev=0", "--match", "v*", f"{tag}^") if tag else ""
    seen = {e.get("id") for e in changelog(prev)} if prev else set()
    new = [e for e in changelog(None) if e.get("id") not in seen][:40]
    zh = [line for e in new for line in e.get("zh", [])]
    en = [line for e in new for line in e.get("en", [])]
    out = ["## 新内容", *[f"- {x}" for x in zh or ["（小改动）"]], "",
           "怎么安装：https://github.com/seqi781/kaipai-app#readme", "", "## What's new",
           *[f"- {x}" for x in en or ["(small changes)"]], "",
           "How to install: https://github.com/seqi781/kaipai-app/blob/master/README.en.md"]
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
