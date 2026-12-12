"""Turn raw tool calls and results into short, human-friendly lines (Claude Code style).

    ⏺ editor.trim(media/a.mp4 → output/a_cut.mp4, 10s–end)
      ⎿  Wrote output/a_cut.mp4
"""

import json
import re
from fractions import Fraction

MAX_LINES = 3


def short_tool(name: str) -> str:
    """mcp__editor__trim -> editor.trim"""
    if name.startswith("mcp__"):
        return ".".join(name.split("__")[1:])
    return name


def _clip(text: str, width: int = 100) -> str:
    text = " ".join(text.split())
    return text if len(text) <= width else text[: width - 1] + "…"


def _secs(v) -> str:
    if v is None:
        return "end"
    v = float(v)
    return f"{v:g}s"


def format_call(name: str, args: dict) -> str:
    tool = short_tool(name)
    if tool == "Bash":
        detail = args.get("command", "")
    elif tool == "Read":
        detail = args.get("file_path", "")
    elif tool == "Glob":
        detail = args.get("pattern", "")
    elif tool == "editor.probe":
        detail = args.get("path", "")
    elif tool == "editor.trim":
        detail = (f"{args.get('input')} → {args.get('output')}, "
                  f"{_secs(args.get('start', 0))}–{_secs(args.get('end'))}")
    elif tool == "cut.cut_propose":
        detail = _cut_summary(args.get("cut"))
    elif tool == "cut.cut_edit":
        detail = _edit_summary(args)
    elif tool in ("cut.cut_read", "cut.cut_export"):
        detail = str(args.get("version") or "latest")
    else:
        detail = ", ".join(f"{k}={v}" for k, v in args.items())
    return f"{tool}({_clip(detail)})"


def _unwrap(text: str):
    """MCP results arrive as '{"result": "..."}', sometimes with JSON inside. Peel it."""
    value = text
    for _ in range(2):
        if not isinstance(value, str):
            break
        try:
            parsed = json.loads(value)
        except (ValueError, TypeError):
            break
        if isinstance(parsed, dict) and set(parsed) == {"result"}:
            value = parsed["result"]
        else:
            value = parsed
    return value


def _fps(rate) -> str:
    try:
        return f"{float(Fraction(rate)):g} fps"
    except (ValueError, ZeroDivisionError, TypeError):
        return ""


def _probe_summary(info: dict) -> str:
    parts = [f"{info.get('duration_s', 0):g}s"]
    codecs = []
    for s in info.get("streams", []):
        if s.get("type") == "video":
            parts.append(f"{s.get('width')}x{s.get('height')}")
            if _fps(s.get("fps")):
                parts.append(_fps(s.get("fps")))
        if s.get("codec"):
            codecs.append(s["codec"])
    if codecs:
        parts.append(" + ".join(codecs))
    if not any(s.get("type") == "audio" for s in info.get("streams", [])):
        parts.append("no audio")
    return " · ".join(parts)


def _cut_summary(cut) -> str:
    """'"Beach Sunset", 6 segs, 15.2s' for a cut list (lev.cut@1)."""
    if isinstance(cut, str):
        try:
            cut = json.loads(cut)
        except ValueError:
            return ""
    if not isinstance(cut, dict):
        return ""
    segs = [s for s in cut.get("segs") or [] if isinstance(s, dict)]
    total = 0.0
    for s in segs:
        try:
            total += float(s.get("dur") or 0)
        except (TypeError, ValueError):
            pass
    return f'"{cut.get("title") or ""}", {len(segs)} segs, {total:.1f}s'


def _edit_summary(args: dict) -> str:
    """'v3: set c3, add seg after c5, delete c7 — shorter intro' for cut_edit's changes."""
    changes = args.get("changes")
    if isinstance(changes, str):
        try:
            changes = json.loads(changes)
        except ValueError:
            changes = []
    if isinstance(changes, dict):
        changes = [changes]
    said = []
    for ch in changes if isinstance(changes, list) else []:
        if not isinstance(ch, dict):
            continue
        op = str(ch.get("op") or "?")
        if op == "add":
            kind = next((k for k in ("seg", "overlay", "sound") if k in ch), "?")
            where = next((f" {side} {ch[side]}" for side in ("after", "before") if ch.get(side)), "")
            said.append(f"add {kind}{where}")
        elif op == "move":
            where = next((f" {side} {ch[side]}" for side in ("after", "before") if ch.get(side)), "")
            said.append(f"move {ch.get('id')}{where}")
        else:
            said.append(f"{op} {ch.get('id')}")
    note = str(args.get("note") or "")
    return f"{args.get('version') or 'latest'}: {', '.join(said)}" + (f" — {note}" if note else "")


def _cut_result(tool: str, v: dict) -> list[str] | None:
    if tool in ("cut.cut_propose", "cut.cut_edit") and v.get("version"):
        lines = [f"{v['version']} · {v.get('segs')} segs · {v.get('duration')}s · preview {v.get('preview')}"]
        if v.get("changes"):
            lines.append(_clip(f"{v.get('parent')} → {v['version']}: {v['changes']}", 160))
        warns = v.get("warnings") or []
        lines += [_clip("! " + w, 120) for w in warns[:2]]
        if len(warns) > 2:
            lines.append(f"… +{len(warns) - 2} warnings")
        return lines
    if tool == "cut.cut_export" and v.get("file"):
        return [f"{v['file']} · {v.get('duration')}s"]
    if tool == "cut.cut_read":
        if not v.get("version"):
            return ["no cut yet"]
        return [f'{v["version"]} {_cut_summary(v.get("cut"))} · {len(v.get("versions") or [])} versions']
    return None


def format_error(text: str) -> list[str]:
    """A failed tool call in a few lines for the user: why it failed, without what is meant for the agent ("What to do:
    …", lev/tool_errors.py) and without the HTTP headers some services put in front of the reason."""
    text = re.sub(r"headers: \{[^{}]*\},? *", "", text or "")
    lines = []
    for line in text.strip().splitlines():
        if line.startswith("What to do:"):
            break
        if line.strip():
            lines.append(line)
    return lines[:MAX_LINES]


def _failed(value) -> list[str]:
    """Of a result with several files in it (a batch, a background job): why some weren't made."""
    out: list[str] = []

    def look(v) -> None:
        if isinstance(v, dict):
            if v.get("error") and isinstance(v["error"], str):
                out.append("! " + _clip(" ".join(format_error(v["error"])), 280))
            for x in v.values():
                if isinstance(x, (dict, list)):
                    look(x)
        elif isinstance(v, list):
            for x in v:
                look(x)
    look(value)
    return out[:2] + ([f"… +{len(out) - 2} more failed"] if len(out) > 2 else [])


def format_result(name: str, text: str) -> list[str]:
    """Return a few display lines for a tool result."""
    tool = short_tool(name)
    value = _unwrap(text)
    if tool == "editor.probe" and isinstance(value, dict):
        return [_probe_summary(value)]
    if tool.startswith("cut.") and isinstance(value, dict):
        lines = _cut_result(tool, value)
        if lines:
            return lines
    if isinstance(value, dict):
        return [_clip(" · ".join(f"{k}: {v}" for k, v in value.items()), 120), *_failed(value)]
    if isinstance(value, list) and (bad := _failed(value)):
        good = [str(v) for v in value if not (isinstance(v, dict) and v.get("error"))]
        return [*(_clip(v, 120) for v in good[:MAX_LINES]),
                *([f"… +{len(good) - MAX_LINES} lines"] if len(good) > MAX_LINES else []), *bad]
    if isinstance(value, list):
        value = "\n".join(str(v) for v in value)
    lines = [l for l in str(value).strip().splitlines() if l.strip()]
    if not lines:
        return ["(no output)"]
    shown = [_clip(l, 120) for l in lines[:MAX_LINES]]
    if len(lines) > MAX_LINES:
        shown.append(f"… +{len(lines) - MAX_LINES} lines")
    return shown
