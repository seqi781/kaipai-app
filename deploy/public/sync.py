"""把源码同步到公开仓库 seqi781/kaipai-app：开发记录和密钥不公开。

    python3 deploy/public/sync.py              同步一次（没有变化就什么都不做）
    python3 deploy/public/sync.py --dry-run    只看会公开哪些改动，不提交、不推送
    python3 deploy/public/sync.py -m "说明"     自己写这次公开提交的说明

做法：取这个（私有）开发仓库的 origin/master，只留 PUBLIC 里列的路径（再去掉 EXCLUDE），
查一遍有没有像密钥的东西（有就停下、什么都不推），然后作为一个新提交推到公开仓库的 master。
开发记录（plan.md、CLAUDE.md、experiments/、docs/、.claude/）和提交历史都不出去：公开仓库只看到
一个个同步提交，说明取自这次新增的更新日志（英文）。

哪个会话、哪个 worktree 跑都行：同一时间只跑一个（锁文件），每次都从 origin/master 重新生成，
漏跑一次下次会补上。公开仓库的克隆放在 ~/.cache/kaipai-public（KAIPAI_PUBLIC_CLONE 可以换）。
新加的顶层目录默认不公开，要公开就加进 PUBLIC。
"""

import argparse
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
PUBLIC_URL = "https://github.com/seqi781/kaipai-app.git"
BRANCH = "master"
CLONE = Path(os.environ.get("KAIPAI_PUBLIC_CLONE") or Path.home() / ".cache" / "kaipai-public")

# 公开的路径（白名单）。不在这里的一律不公开。
PUBLIC = [".github", ".gitignore", "INSTALL.md", "INSTALL.zh.md", "LICENSE", "README.md", "README.en.md",
          "THIRD-PARTY-NOTICES.md", "assets", "deploy", "install.ps1", "install.sh", "lev", "pyproject.toml",
          "tests", "web"]
# 白名单里也不公开的：这台服务器自己的服务文件（写着它的内网地址）
EXCLUDE = ["deploy/lev-web.service"]

# 像密钥的东西：找到就不推
KEYS = {
    "Anthropic key": r"sk-ant-[A-Za-z0-9_-]{20,}",
    "API key (sk-)": r"\bsk-[A-Za-z0-9_-]{20,}",
    "API key (sk_)": r"\bsk_[A-Za-z0-9]{20,}",
    "GitHub token": r"\b(ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}",
    "AWS key": r"\bAKIA[0-9A-Z]{16}\b",
    "Google key": r"\bAIza[0-9A-Za-z_-]{35}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "Hugging Face token": r"\bhf_[A-Za-z0-9]{30,}",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "bearer token": r"Bearer [A-Za-z0-9._-]{24,}",
    "key in code": r"(?i)(api[_-]?key|secret|token|password)[\"']?\s*[:=]\s*[\"'][A-Za-z0-9._/+-]{16,}[\"']",
}


def git(*args: str, cwd: Path = REPO, check: bool = True, capture: bool = True) -> str:
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=capture, text=True, encoding="utf-8")
    if check and r.returncode:
        sys.exit(f"git {' '.join(args)} failed:\n{(r.stderr or '').strip()}")
    return (r.stdout or "").strip()


def export(rev: str, dest: Path) -> None:
    """The public paths of rev, as files under dest."""
    present = set(git("ls-tree", "--name-only", rev).splitlines())
    paths = [p for p in PUBLIC if p in present]
    tar = subprocess.run(["git", "archive", "--format=tar", rev, "--", *paths], cwd=REPO, capture_output=True)
    if tar.returncode:
        sys.exit(f"git archive failed:\n{tar.stderr.decode(errors='replace')}")
    subprocess.run(["tar", "-x", "-C", str(dest)], input=tar.stdout, check=True)
    for p in EXCLUDE:
        target = dest / p
        if target.is_dir():
            shutil.rmtree(target)
        elif target.exists():
            target.unlink()


def keys_in_staged() -> list[str]:
    """Lines about to be published that look like a key: 'file: kind [abcd… len n]'."""
    diff = git("diff", "--cached", "-U0", "--no-color", cwd=CLONE)
    found, file = [], ""
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            file = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            for kind, pat in KEYS.items():
                for m in re.finditer(pat, line):
                    found.append(f"{file}: {kind} [{m.group(0)[:4]}… len {len(m.group(0))}]")
    return found


def changelog_ids(path: Path) -> list[dict]:
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return []


def message(old: list[dict], new: list[dict]) -> tuple[str, str]:
    seen = {e.get("id") for e in old}
    lines = [x for e in new if e.get("id") not in seen for x in e.get("en", [])]
    if not lines:
        return "Update", ""
    subject = lines[0] if len(lines[0]) <= 72 else lines[0][:69].rstrip() + "…"
    return subject, "\n".join(f"- {x}" for x in lines)


def main() -> None:
    ap = argparse.ArgumentParser(description="Publish the code to seqi781/kaipai-app (no dev records, no keys).")
    ap.add_argument("--dry-run", action="store_true", help="show what would be published; don't commit or push")
    ap.add_argument("-m", "--message", help="the public commit message (default: the new changelog entries)")
    a = ap.parse_args()

    CLONE.parent.mkdir(parents=True, exist_ok=True)
    with open(CLONE.parent / "kaipai-public.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)

        git("fetch", "-q", "origin", "master")
        rev = git("rev-parse", "origin/master")
        if not (CLONE / ".git").is_dir():
            git("clone", "-q", "--branch", BRANCH, PUBLIC_URL, str(CLONE), cwd=CLONE.parent)
        git("fetch", "-q", "origin", BRANCH, cwd=CLONE)
        git("reset", "-q", "--hard", f"origin/{BRANCH}", cwd=CLONE)
        git("clean", "-qfdx", cwd=CLONE)
        old_log = changelog_ids(CLONE / "lev" / "changelog.json")

        with tempfile.TemporaryDirectory() as tmp:
            export(rev, Path(tmp))
            for entry in CLONE.iterdir():
                if entry.name == ".git":
                    continue
                shutil.rmtree(entry) if entry.is_dir() and not entry.is_symlink() else entry.unlink()
            shutil.copytree(tmp, CLONE, dirs_exist_ok=True, symlinks=True)

        git("add", "-A", cwd=CLONE)
        if subprocess.run(["git", "diff", "--cached", "--quiet"], cwd=CLONE).returncode == 0:
            print(f"public repo already matches {rev[:7]}; nothing to publish")
            return
        stat = git("diff", "--cached", "--shortstat", cwd=CLONE)
        found = keys_in_staged()
        if found:
            git("reset", "-q", "--hard", cwd=CLONE)
            print("STOPPED: these look like keys, nothing was published:", *found, sep="\n  ")
            sys.exit(1)
        if a.dry_run:
            print(git("diff", "--cached", "--stat", cwd=CLONE))
            git("reset", "-q", "--hard", cwd=CLONE)
            print(f"dry run: would publish {rev[:7]} ({stat.strip()})")
            return

        if a.message:
            args = ["-m", a.message]
        else:
            subject, body = message(old_log, changelog_ids(CLONE / "lev" / "changelog.json"))
            args = ["-m", subject] + (["-m", body] if body else [])
        git("commit", "-q", *args, cwd=CLONE)
        push = subprocess.run(["git", "push", "-q", "origin", f"HEAD:{BRANCH}"], cwd=CLONE, capture_output=True, text=True)
        if push.returncode:
            sys.exit(f"push failed (run it again):\n{push.stderr.strip()}")
        print(f"published {rev[:7]} → {PUBLIC_URL} {git('rev-parse', '--short', 'HEAD', cwd=CLONE)} ({stat.strip()})")


if __name__ == "__main__":
    main()
