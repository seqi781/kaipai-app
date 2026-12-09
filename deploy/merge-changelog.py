#!/usr/bin/env python3
"""git merge driver for lev/changelog.json: keep the entries from both sides, newest first.

Both branches add entries at the top of the list, which always conflicts in a plain merge.
This joins them by id instead (on a clash, our version of an entry wins) and sorts by id:
    2026-12-07T15:42   current ids (date + time, so parallel sessions don't pick the same one)
    2026-12-07.13      older ids (date + number); on the same day they sort below the time-based ones

Set up once per clone (worktrees share it; /opt/lev only fast-forwards, so it doesn't need it):
    git config merge.changelog.name "changelog: keep both sides' entries"
    git config merge.changelog.driver "python3 deploy/merge-changelog.py %O %A %B"
.gitattributes routes lev/changelog.json here. Called as: merge-changelog.py BASE OURS THEIRS
(the result is written to OURS; exit 0 = merged).
"""

import json
import re
import sys


def load(path: str) -> list[dict]:
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, ValueError):
        return []


def sort_key(entry: dict) -> tuple:
    eid = str(entry.get("id", ""))
    m = re.match(r"(\d{4}-\d{2}-\d{2})(?:T(\d{2}:\d{2}(?::\d{2})?)|\.(\d+))?", eid)
    if not m:
        return (str(entry.get("date", "")), 0, "", 0)
    day, time, seq = m.groups()
    return (day, 1 if time else 0, time or "", int(seq or 0))


def main() -> int:
    _base, ours_path, theirs_path = sys.argv[1:4]
    ours, theirs = load(ours_path), load(theirs_path)
    if not ours and not theirs:
        return 1  # both unreadable: let git report the conflict
    seen = {e.get("id") for e in ours}
    merged = ours + [e for e in theirs if e.get("id") not in seen]
    merged.sort(key=sort_key, reverse=True)
    with open(ours_path, "w", encoding="utf-8") as f:
        f.write(json.dumps(merged, ensure_ascii=False, indent=2) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
