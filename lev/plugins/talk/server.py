"""Talking-head plugin (MCP server): cut footage of someone talking to the camera (口播) by sentences.

The rules for this kind of video live here, not in the kernel (CLAUDE.md: general kernel, domains as plugins). It only
uses what the kernel already has: the transcript with word times (lev/transcript.py, made by the speech plugin's
transcribe), the silences found by the media analysis and the cut list (it returns segments; the agent
puts them into cut_propose). The project folder is the working directory (开拍 starts the agent there).
"""

import json
from pathlib import Path

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError

from lev import cut as cutlib
from lev import transcript

mcp = PluginServer("talk")

PAD_IN, PAD_OUT = 0.1, 0.15  # room kept before the first / after the last word of a piece: word times are approximate
MAX_PIECES = 150  # well under the cut list's 200 segments; with more, only longer pauses are cut


def _pieces(words: list, silences: list, spans: list, pause: float, length: float) -> tuple[list, list]:
    """The parts of the file to keep: the speech in each span minus pauses of `pause` seconds or more (silences the
    media analysis measured, else gaps between words), with PAD_IN / PAD_OUT of room around each cut; pieces that
    follow each other in the file with only a short pause between them are joined.
    Returns ([[start, end, text], …] in the order of the spans, spans without speech)."""
    out, empty = [], []
    for a, b in spans:
        ws = [w for w in words if a <= (w[0] + w[1]) / 2 <= b]
        if not ws:
            empty.append([a, b])
            continue
        lo, hi = ws[0][0], ws[-1][1]
        for s, e in silences:  # the first / last word's time runs into a measured silence: speech starts / ends there
            if s <= lo < e < hi:
                lo = e
            if lo < s < hi <= e:
                hi = s
        # a silence the analysis measured is more exact than the word times, so a gap between words that overlaps
        # one gives way to it; gaps where nothing was measured (noise in the background) are used as they are
        quiet = [(max(s, lo), min(e, hi)) for s, e in silences if min(e, hi) > max(s, lo)]
        gaps = [(x[1], y[0]) for x, y in zip(ws, ws[1:]) if y[0] > x[1]]
        holes = quiet + [g for g in gaps if not any(min(g[1], e) > max(g[0], s) for s, e in quiet)]
        start, rest = max(0.0, lo - PAD_IN), ws
        for h0, h1 in sorted(h for h in holes if h[1] - h[0] >= pause):
            end, nxt = h0 + PAD_OUT, h1 - PAD_IN
            if nxt - end < 0.1:  # after the room around the words, hardly anything would be cut
                continue
            # each word goes to the side of the cut its middle is on (by the middle of the cut, not the padded edge,
            # so a word whose times run a little into the pause is not reported missing)
            n = sum(1 for w in rest if (w[0] + w[1]) / 2 < (h0 + h1) / 2)
            out.append([start, end, rest[:n]])
            start, rest = nxt, rest[n:]
        out.append([start, min(length, hi + PAD_OUT), rest])
    joined: list[list] = []
    for p in out:
        if joined and joined[-1][0] <= p[0] and p[0] - joined[-1][1] < pause - PAD_IN - PAD_OUT:
            joined[-1][1] = max(joined[-1][1], p[1])
            joined[-1][2] = joined[-1][2] + p[2]
        else:
            joined.append(p)
    return [[p[0], p[1], transcript.join_words([w[2] for w in p[2]])] for p in joined], empty


def _short(text: str, n: int = 30) -> str:
    return text if len(text) <= n else text[: n - 1] + "…"


@mcp.tool(structured_output=False)
async def talk_cut(file: str, keep: list[list[float]], pause: float = 0.5) -> str:
    """Cut footage of someone talking to the camera (talking head, 口播) by sentences: give the parts of the file to
    keep, get back segments with the pauses taken out, ready for the cut.
    First transcribe the file (speech plugin) and fix misheard words. Then decide what to keep, by content:
    - keep: [[start, end], …] seconds in the file, in the order they should play. Copy them from the transcript lines;
      a span can cover several lines or part of one. To only tighten the pauses of the whole file: [[0, <length>]].
    - When something was said several times (retakes, starting over after a slip), keep only the best take, usually
      the last complete one; drop false starts and repeated words. To cut a slip out of a sentence, split its span
      around it (word times are in .lev/transcripts/<file>.json).
    - pause: pauses this long or longer (seconds, default 0.5) are cut out; shorter ones stay so the speech breathes.
      A little room is kept around every cut so no word is clipped. The cuts follow the silences measured in the
      sound where there are any, which is more exact than the word times, so don't move them to match word times.
    Put the returned "segs" into the cut as they are and in this order (cut_propose; add "fit", "look" etc. if you
    like) with "captions": "auto" for subtitles. A sound file (a voice-over recorded on its own) gives "sounds"
    instead, laid one after another from 0 s; move their "start" as needed. Every cut-out pause is a jump in the
    picture, which is normal for this style. "嗯", "啊", "um" are often missing from the transcript, so they can
    stay. Never speed up the speech."""
    workdir = Path.cwd()
    m = cutlib._media(workdir, file)  # noqa: SLF001  同剪辑单：只认 media/ 里的文件
    if not m:
        raise ToolError(f"{file!r} is not a file in media/.")
    rel, path = m
    info = cutlib._source(workdir, rel, path)  # noqa: SLF001
    if not info.get("audio"):
        raise ToolError(f"{rel} has no sound.")
    t = transcript.load(workdir, rel, path)
    if not t:
        raise ToolError(f"{rel} has no transcript yet: call transcribe first.")
    spans = []
    for k in keep or []:
        try:
            a, b = float(k[0]), float(k[1])
        except (TypeError, ValueError, IndexError):
            raise ToolError("keep must be [[start, end], …] in seconds of the file.") from None
        if b <= a:
            raise ToolError(f"keep [{a:g}, {b:g}]: the end must be after the start.")
        spans.append((a, b))
    if not spans:
        raise ToolError("keep is empty: give the [start, end] spans of the file to keep.")
    words = sorted((w for line in t.get("lines") or [] for w in line.get("words") or []), key=lambda w: w[0])
    length = float(info.get("duration_s") or t.get("duration") or "inf")
    # silences of 0.5 s or more from the media analysis (info is its entry when the analysis is up to date)
    silences = [(float(x[0]), float(x[1])) for x in info.get("silences") or [] if len(x) == 2 and x[1] > x[0]]
    used = min(3.0, max(0.2, float(pause)))
    while True:
        pieces, empty = _pieces(words, silences, spans, used, length)
        if len(pieces) <= MAX_PIECES or used >= 5:
            break
        used = round(used * 1.5, 2)
    if not pieces:
        raise ToolError("There is no speech in these spans; check them against the transcript.")
    warnings = [f"No speech in [{a:g}, {b:g}]; left out." for a, b in empty]
    if used > max(0.2, pause):
        warnings.append(f"So many pauses that only those of {used:g}s or more were cut (at most {MAX_PIECES} pieces).")
    items = [{"src": rel, "in": round(p[0], 2), "dur": round(p[1] - p[0], 2), "why": _short(p[2])} for p in pieces]
    result: dict = {"file": rel, "pieces": len(items), "length": round(sum(x["dur"] for x in items), 2), "pause": used}
    if info.get("video"):
        result["segs"] = items
    else:
        at = 0.0
        for x in items:
            x["start"] = round(at, 2)
            at += x["dur"]
        result["sounds"] = items
    if warnings:
        result["warnings"] = warnings
    return json.dumps(result, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    mcp.run()
