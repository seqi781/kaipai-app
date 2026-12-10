"""Measuring a video for a breakdown (the viral plugin): its shots and cuts, pacing, the first seconds, the music's
tempo and beats, loudness, what is said and how fast; a frame of every shot on contact sheets the agent looks at.
ffmpeg and numpy on this computer, free. Only the shot descriptions call a model (the cheap vision model the media
analysis uses, lev.core.describe_media), and they are optional.

Everything a breakdown keeps is in its folder, .lev/breakdowns/<id>/ in the project:
    video.mp4            the video (a reference to learn from: never put it in a cut; the cut only takes media/)
    video.info.json      what the site says about it (title, author, counts), when it came from a link
    shots/NNN.jpg        a frame from the middle of each shot, labelled with its number and start
    sheet-N.jpg          the shots on contact sheets (30 a sheet)
    hook.jpg             the first 3 seconds, a frame every half second
    breakdown.json       the measurements (lev.breakdown@1)
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

from lev import machine, media_index, transcript

CUT_SCORE = 0.3  # ffmpeg's scene score from which a frame starts a new shot
MIN_SHOT = 0.2  # a "shot" shorter than this is a flash: it stays part of the shot before
MAX_FRAMES = 120  # shot frames at most (beyond, the shortest neighbouring shots share one)
COLS, ROWS = 6, 5  # a contact sheet
# audio analysis: sample rate, hop and window (samples). The window is short (23 ms) so a beat's time is where the
# hit is (a 93 ms window put beats ~65 ms early); ENV_T0 is the time of the onset envelope's first value.
SR, HOP, NFFT = 11025, 64, 256
ENV_T0 = (NFFT - HOP) / 2 / SR  # a value is the change between two windows: their centres' midpoint
ON_BEAT = 0.07  # a cut this close to a beat (seconds) is on the beat
MAX_AUDIO_S = 900


def _font() -> str | None:
    for name in ("Noto Sans CJK SC", "sans"):
        try:
            r = subprocess.run(["fc-match", "-f", "%{file}", name], capture_output=True, text=True, timeout=10)
        except (OSError, subprocess.SubprocessError):
            return None
        if r.returncode == 0 and r.stdout.strip() and Path(r.stdout.strip()).is_file():
            return r.stdout.strip()
    return None


def probe(path: Path) -> dict:
    info = media_index._probe(path)  # noqa: SLF001  (the kernel's ffprobe reading)
    if info.get("kind") != "video":
        raise ValueError(f"{path.name} isn't a video ({info.get('error') or info.get('kind')}).")
    v = info.get("video") or {}
    w, h = int(v.get("width") or 0), int(v.get("height") or 0)
    return {"duration": float(info.get("duration_s") or 0), "width": w, "height": h, "fps": v.get("fps"),
            "audio": bool(info.get("audio")), "aspect": aspect(w, h)}


def aspect(w: int, h: int) -> str:
    if not w or not h:
        return "?"
    r = w / h
    known = {"9:16": 9 / 16, "16:9": 16 / 9, "1:1": 1.0, "4:5": 0.8, "3:4": 0.75, "4:3": 4 / 3, "21:9": 21 / 9,
             "2:3": 2 / 3, "3:2": 1.5}
    name, val = min(known.items(), key=lambda kv: abs(math.log(r / kv[1])))
    return name if abs(math.log(r / val)) < 0.04 else f"{w}:{h}"


# ---------- shots ----------

SIG_FPS = 12  # tiny grey frames a second, for gradual transitions and brightness
RGB_W, RGB_H = 48, 27  # small colour frames at the video's own rate (at most 30 a second), for hard cuts
DIS_MIN = 20.0  # a short dissolve joins two pictures at least this different (mean 0..255 on the small colour frames)
DIS_MOVE = 2.0  # ... that differ this many times more than the picture moves over the same time on the calmer side
DIS_BLEND = 0.2  # ... and its middle frame is this close to a mix of them (a jerk of the camera: about 0.25)
BLEND = 0.3  # a gradual change counts as a dissolve when its middle frame is this close to a mix of both sides
FLASH = 0.9  # a hard cut into a picture this bright (0..1) that darkens again soon after goes through white
DIP = 0.06  # ... into one this dark that brightens again, through black


def scan(path: Path, duration: float, fps: float | None) -> tuple[list[tuple[float, float]], np.ndarray, np.ndarray, int]:
    """One decode of the picture: (time, ffmpeg scene score) of every frame (at most 30 a second, 10 for long
    videos); SIG_FPS frames a second as 32x18 grey values 0..1 ([frames, 576]); and small colour frames
    ([frames, RGB_W*RGB_H*3] bytes) at `rate` a second (the video's own, at most 30; 10 for long videos).
    Returns (scores, sig, rgb, rate)."""
    rate = "fps=10," if duration > 600 else "fps=30," if (fps or 0) > 31 else ""
    rgb_rate = 10 if duration > 600 else 30 if (fps or 0) > 31 else max(1, round(fps or 30))
    graph = (f"[0:v:0]split=3[a][b][c];[a]{rate}scale=160:-2,select='gte(scene,0)',metadata=print[s];"
             f"[b]fps={SIG_FPS},scale=32:18,format=gray[g];[c]fps={rgb_rate},scale={RGB_W}:{RGB_H},format=rgb24[r]")
    fd, tmp = tempfile.mkstemp(suffix=".rgb")
    os.close(fd)
    try:
        r = machine.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "info", "-i", str(path), "-filter_complex", graph,
                         "-map", "[s]", "-f", "null", "-", "-map", "[g]", "-f", "rawvideo", "pipe:1",
                         "-map", "[r]", "-f", "rawvideo", "-y", tmp],
                        capture_output=True, timeout=120 + 4 * duration)
        raw = np.fromfile(tmp, dtype=np.uint8)
    finally:
        Path(tmp).unlink(missing_ok=True)
    size = RGB_W * RGB_H * 3
    rgb = raw[:len(raw) // size * size].reshape(-1, size)
    scores, t = [], None
    for line in r.stderr.decode("utf-8", "replace").splitlines():
        m = re.search(r"pts_time:\s*([\d.]+)", line)
        if m:
            t = float(m.group(1))
            continue
        m = re.search(r"lavfi\.scene_score=([\d.]+)", line)
        if m and t is not None:
            scores.append((t, float(m.group(1))))
            t = None
    a = np.frombuffer(r.stdout, dtype=np.uint8)
    sig = a[:len(a) // 576 * 576].reshape(-1, 576).astype(np.float32) / 255 if len(a) >= 576 else np.zeros((0, 576))
    return scores, sig, rgb, rgb_rate


def _diffs(a: np.ndarray) -> np.ndarray:
    """Mean absolute difference (0..255) between each frame and the one before; 0 for the first."""
    out = np.zeros(len(a), dtype=np.float32)
    for k in range(1, len(a), 2048):
        x = a[k - 1:k + 2048].astype(np.int16)
        out[k:k - 1 + len(x)] = np.abs(np.diff(x, axis=0)).mean(axis=1)
    return out


def hard_cuts(rgb: np.ndarray, rate: int, duration: float) -> list[float]:
    """Hard cuts from the small colour frames: a frame whose colours change a lot from the last different frame
    (a background swapped behind the same framing, which brightness alone misses), or that differs from it far
    more than the movement around it. Repeated frames (a 25 fps picture in a 30 fps file) are skipped first, or
    the frame after each would look like a jump. Candidates closer than 0.15 s are one cut (the strongest)."""
    if len(rgb) < 3:
        return []
    d_all = _diffs(rgb)
    keep = np.concatenate([[0], np.nonzero(d_all[1:] > 0.5)[0] + 1])
    g = rgb[keep]
    t = keep / float(rate)
    d = _diffs(g)
    q = g.reshape(len(g), -1, 3) // 64
    idx = (q[..., 0].astype(np.int32) * 16 + q[..., 1] * 4 + q[..., 2])
    hist = np.stack([np.bincount(row, minlength=64) for row in idx]).astype(np.float32)
    hist /= hist.sum(axis=1, keepdims=True)
    hd = np.zeros(len(g), dtype=np.float32)
    hd[1:] = 0.5 * np.abs(np.diff(hist, axis=0)).sum(axis=1)
    found: list[tuple[float, float]] = []
    for j in range(1, len(g)):
        around = np.concatenate([d[max(1, j - 4):j], d[j + 1:j + 5]])
        med = float(np.median(around)) if len(around) else 0.0
        score = float(hd[j]) * 100 if hd[j] >= 0.5 else 0.0
        if d[j] >= 12 and d[j] >= 2.5 * med + 3:
            score = max(score, float(d[j]))
        if not score:
            continue
        if found and t[j] - found[-1][0] < 0.15:
            if score > found[-1][1]:
                found[-1] = (float(t[j]), score)
            continue
        found.append((float(t[j]), score))
    return [round(c, 2) for c, _ in found if MIN_SHOT <= c <= duration - MIN_SHOT]


def dissolves(rgb: np.ndarray, rate: int, duration: float, hard: list[float]) -> list[float]:
    """Short dissolves between moving shots, which the 0.6 s grey comparison misses. At the video's own rate, frame j
    is a mix of the frames h before and after (about half and half, and the frames either side of j lean further
    to their own side), those two frames are different pictures, and they differ far more than the picture moves
    over the same time on the calmer side, within the same shot (a pan, a zoom or a jerk of the camera isn't a mix,
    or changes as much before or after as across). Tried for half-lengths of about 0.07 to 0.4 s. Returns the
    middle times."""
    if len(rgb) < 8:
        return []
    d_all = _diffs(rgb)
    keep = np.concatenate([[0], np.nonzero(d_all[1:] > 0.5)[0] + 1])
    g = rgb[keep]  # bytes; each chunk below is made float on its own (4x the memory)
    t = keep / float(rate)
    n = len(g)
    sid = np.searchsorted(np.asarray(hard, dtype=np.float64), t + 0.5 / rate, side="right")  # shot of each frame
    first = np.searchsorted(sid, sid, side="left")
    last = np.searchsorted(sid, sid, side="right") - 1

    def f(idx):  # these frames as floats
        return g[idx].astype(np.float32)

    def mix(m, a, b, ab, abab):
        return np.clip(((m - b) * ab).sum(axis=1) / abab, 0, 1)

    cands: list[tuple[float, float]] = []
    for h in sorted({max(1, round(x * rate)) for x in (0.07, 0.1, 0.14, 0.2, 0.3, 0.4)}):
        for lo in range(h + 1, n - h - 1, 512):  # 512 frames at a time: a few MB per array
            j = np.arange(lo, min(n - h - 1, lo + 512))
            a, b, m = f(j - h), f(j + h), f(j)
            ab = a - b
            abab = np.maximum((ab * ab).sum(axis=1), 1e-6)
            dab = np.abs(ab).mean(axis=1)
            alpha = mix(m, a, b, ab, abab)
            err = np.abs(m - (alpha[:, None] * a + (1 - alpha[:, None]) * b)).mean(axis=1) / np.maximum(dab, 1e-6)
            steady = (mix(f(j - 1), a, b, ab, abab) > alpha) & (alpha > mix(f(j + 1), a, b, ab, abab))
            # how much the picture moves over 2h frames before a and after b, not reaching into another shot
            p0 = np.maximum(j - 3 * h, first[j - h]); span0 = j - h - p0
            p1 = np.minimum(j + 3 * h, last[j + h]); span1 = p1 - (j + h)
            before = np.where(span0 >= h, np.abs(a - f(p0)).mean(axis=1) * 2 * h / np.maximum(span0, 1), np.inf)
            after = np.where(span1 >= h, np.abs(f(p1) - b).mean(axis=1) * 2 * h / np.maximum(span1, 1), np.inf)
            moves = np.minimum(before, after)
            ok = ((sid[j - h] == sid[j + h]) & (dab >= DIS_MIN) & (dab >= DIS_MOVE * moves + 3) & (err <= DIS_BLEND)
                  & (np.abs(alpha - 0.5) <= 0.25) & steady)
            for k in np.nonzero(ok)[0]:
                cands.append((float(t[j[k]]), float(dab[k] / (moves[k] + 3))))
    cands.sort()
    out: list[tuple[float, float]] = []
    for c, sc in cands:  # one dissolve shows up at several half-lengths and frames: keep the strongest
        if out and c - out[-1][0] < 0.3:
            if sc > out[-1][1]:
                out[-1] = (c, sc)
            continue
        out.append((c, sc))
    return [round(c, 2) for c, _ in out if all(abs(c - x) >= 0.2 for x in hard) and 0.3 < c < duration - 0.3]


def _through(lum: np.ndarray, rate: int, t: float) -> str:
    """How a hard cut at t goes: "white" when the picture within 0.2 s of it is near white and 0.2-0.6 s before and
    after it clearly darker (a cut into a flash that fades out), "black" the other way round, else "cut" (a cut to a
    white wall stays a cut: it doesn't darken again). lum: brightness 0..1 of each small colour frame."""
    j, w = round(t * rate), max(1, round(0.2 * rate))
    far = max(w + 1, round(0.6 * rate))
    near, before, after = lum[max(0, j - w):j + w + 1], lum[max(0, j - far):max(0, j - w)], lum[j + w + 1:j + far + 1]
    if not len(near) or not len(before) or not len(after):
        return "cut"
    hi, lo = float(near.max()), float(near.min())
    if hi >= FLASH and hi - float(before.mean()) >= 0.25 and hi - float(after.mean()) >= 0.25:
        return "white"
    if lo <= DIP and float(before.mean()) - lo >= 0.1 and float(after.mean()) - lo >= 0.1:
        return "black"
    return "cut"


def transitions(scores: list[tuple[float, float]], sig: np.ndarray, duration: float,
                rgb: np.ndarray | None = None, rate: int = 30) -> list[dict]:
    """Where shots change: [{t, kind}]. Hard cuts from the small colour frames (hard_cuts; without them, from
    ffmpeg's scene score, which only sees brightness); gradual ones (dissolves, fades) from the tiny grey frames
    compared 0.6 s apart: a short peak of change, not a pan's plateau; then short dissolves the grey frames miss
    (next to a cut, between moving shots) from the colour frames (dissolves). A hard cut into a flash of white or
    black that fades out again counts as "white" / "black" (_through).
    kind: "cut", "fade" (one picture melts into the next), "black" / "white" (through black / white)."""
    hard = []
    if rgb is not None and len(rgb) >= 3:
        for t in hard_cuts(rgb, rate, duration):
            if not hard or t - hard[-1] >= MIN_SHOT:
                hard.append(t)
    else:
        for t, sc in scores:
            if sc >= CUT_SCORE and (not hard or t - hard[-1] >= MIN_SHOT) and MIN_SHOT <= t <= duration - MIN_SHOT:
                hard.append(t)
    out = [{"t": round(t, 2), "kind": "cut"} for t in hard]
    if rgb is not None and len(rgb) >= 3:  # a cut into a flash of white (or black) that fades out: through white
        lum = rgb.mean(axis=1, dtype=np.float32) / 255.0
        for c in out:
            c["kind"] = _through(lum, rate, c["t"])
    n, k, w = len(sig), max(1, round(0.3 * SIG_FPS)), SIG_FPS
    if n > 2 * k + 2:
        d = np.zeros(n, dtype=np.float32)
        d[k:n - k] = np.abs(sig[2 * k:] - sig[:n - 2 * k]).mean(axis=1)
        bright = sig.mean(axis=1)
        for i in range(k, n - k):
            if d[i] < 0.07 or d[i] < d[max(0, i - w // 2):i + w // 2 + 1].max():
                continue
            base = max(d[max(0, i - 2 * w):i].min(initial=1.0), d[i + 1:i + 2 * w + 1].min(initial=1.0))
            t = i / SIG_FPS
            if d[i] - base < 0.045 or any(abs(t - c["t"]) < 0.6 for c in out) or not (0.3 < t < duration - 0.3):
                continue
            # a dissolve's middle frame is a mix of the frames either side; a pan's or a shaky camera's isn't
            a, b, mid = sig[i - k], sig[i + k], sig[i]
            ab = a - b
            alpha = float(np.clip(np.dot(mid - b, ab) / (float(np.dot(ab, ab)) or 1.0), 0, 1))
            if np.abs(mid - (alpha * a + (1 - alpha) * b)).mean() > BLEND * np.abs(ab).mean():
                continue
            low = float(bright[max(0, i - k):i + k + 1].min())
            high = float(bright[max(0, i - k):i + k + 1].max())
            out.append({"t": round(t, 2), "kind": "black" if low < 0.05 else "white" if high > 0.95 else "fade"})
    if rgb is not None and len(rgb) >= 8:
        for t in dissolves(rgb, rate, duration, hard):
            if all(abs(t - c["t"]) >= 0.3 for c in out):
                out.append({"t": t, "kind": "fade"})
    return sorted(out, key=lambda c: c["t"])


def shots(scores: list[tuple[float, float]], changes: list[dict], duration: float) -> list[dict]:
    """The shots between the transitions: [{n, start, end, dur, trans, motion}]. trans: how it goes to the next
    shot ("cut", "fade", "black", "white"; the last one "end"). motion: how much the picture moves inside the shot
    (mean scene score): about <0.01 still, 0.01-0.04 moving, more = fast or shaky. The last shot's trans is
    how the video ends: "end" (it just stops), "black" / "white" / "fade")."""
    end = "end"
    if changes and changes[-1]["kind"] != "cut" and duration - changes[-1]["t"] < 0.8:
        end = changes[-1]["kind"]  # fading out at the very end: how the video ends, not one more shot
        changes = changes[:-1]
    bounds = [0.0] + [c["t"] for c in changes] + [duration]
    kinds = [c["kind"] for c in changes] + [end]
    out = []
    for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
        inside = [sc for t, sc in scores if a + 0.05 < t < b - 0.05]
        out.append({"n": i + 1, "start": round(a, 2), "end": round(b, 2), "dur": round(b - a, 2), "trans": kinds[i],
                    "motion": round(float(np.mean(inside)), 4) if inside else 0.0})
    return out


def frame(path: Path, t: float, dst: Path, label: str = "", width: int = 0, font: str | None = None) -> bool:
    """One frame at t seconds into dst (jpg; long side 512, or this width), with a small label in the corner."""
    scale = (f"scale={width}:-2" if width else
             "scale='if(gt(iw,ih),512,-2)':'if(gt(iw,ih),-2,512)'")
    vf = scale
    if label and font:
        vf += (f",drawtext=fontfile='{font}':text='{label}':x=8:y=8:fontsize=h/18:fontcolor=white:"
               "box=1:boxcolor=black@0.55:boxborderw=6")
    dst.parent.mkdir(parents=True, exist_ok=True)
    for seek in ([["-ss", f"{t:.3f}"], []] if t > 0 else [[]]):
        r = machine.run(["ffmpeg", "-v", "error", "-y", *seek, "-i", str(path), "-frames:v", "1", "-vf", vf,
                         "-q:v", "4", str(dst)], capture_output=True, timeout=60)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            return True
    return False


def strip(path: Path, a: float, b: float, dst: Path, w: int, h: int, label: str = "", font: str | None = None) -> bool:
    """One shot as three frames side by side, from 15 %, 50 % and 85 % of it (a..b seconds), so the camera's and
    the subject's movement shows; a single frame when the shot is too short."""
    d = b - a
    cw, ch = cell_size(w, h)
    if d >= 0.6:
        vf = (f"fps=1/{0.35 * d:.4f},scale={cw}:{ch}:force_original_aspect_ratio=decrease,"
              f"pad={cw}:{ch}:(ow-iw)/2:(oh-ih)/2:color=0x111111,tile=3x1:padding=4:color=0x111111")
        if label and font:
            vf += (f",drawtext=fontfile='{font}':text='{label}':x=8:y=8:fontsize=h/16:fontcolor=white:"
                   "box=1:boxcolor=black@0.55:boxborderw=6")
        dst.parent.mkdir(parents=True, exist_ok=True)
        r = machine.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a + 0.15 * d:.3f}", "-i", str(path),
                         "-t", f"{0.72 * d:.3f}", "-vf", vf, "-frames:v", "1", "-q:v", "4", str(dst)],
                        capture_output=True, timeout=120)
        if r.returncode == 0 and dst.exists() and dst.stat().st_size:
            return True
    return frame(path, (a + b) / 2, dst, label, width=cw, font=font)


def frames_for(shot_list: list[dict]) -> list[list[dict]]:
    """Which shots share a frame on the sheets: one each, or (more than MAX_FRAMES) the shortest neighbours together."""
    groups = [[s] for s in shot_list]
    while len(groups) > MAX_FRAMES:
        i = min(range(len(groups) - 1), key=lambda i: sum(s["dur"] for s in groups[i] + groups[i + 1]))
        groups[i] += groups.pop(i + 1)
    return groups


def sheets(images: list[Path], out_dir: Path, cell: tuple[int, int]) -> list[Path]:
    """The frames on contact sheets of COLS x ROWS, in order (left to right, top to bottom)."""
    out = []
    tmp = out_dir / ".sheet"
    for k in range(0, len(images), COLS * ROWS):
        part = images[k:k + COLS * ROWS]
        shutil.rmtree(tmp, ignore_errors=True)
        tmp.mkdir(parents=True)
        for i, p in enumerate(part):
            shutil.copyfile(p, tmp / f"{i:03d}.jpg")
        rows = math.ceil(len(part) / COLS)
        w, h = cell
        dst = out_dir / f"sheet-{k // (COLS * ROWS) + 1}.jpg"
        r = machine.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "%03d.jpg"),
                         "-vf", f"scale={w}:{h}:force_original_aspect_ratio=decrease,"
                                f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x111111,"
                                f"tile={COLS}x{rows}:padding=6:margin=6:color=0x111111",
                         "-frames:v", "1", "-q:v", "4", str(dst)], capture_output=True, timeout=120)
        if r.returncode == 0 and dst.exists():
            out.append(dst)
    shutil.rmtree(tmp, ignore_errors=True)
    return out


def cell_size(w: int, h: int) -> tuple[int, int]:
    if not w or not h:
        return 240, 240
    if h > w:
        return 216, int(216 * h / w) // 2 * 2
    return 320, int(320 * h / w) // 2 * 2


def hook_strip(path: Path, duration: float, out_dir: Path, w: int, h: int, font: str | None) -> Path | None:
    """The first 3 seconds, a frame every half second, side by side."""
    times = [t / 2 for t in range(7) if t / 2 < duration - 0.05]
    tmp = out_dir / ".hook"
    shutil.rmtree(tmp, ignore_errors=True)
    got = []
    for i, t in enumerate(times):
        dst = tmp / f"{i:03d}.jpg"
        if frame(path, t, dst, f"{t:.1f}s", width=cell_size(w, h)[0], font=font):
            got.append(dst)
    if not got:
        return None
    cw, ch = cell_size(w, h)
    dst = out_dir / "hook.jpg"
    r = machine.run(["ffmpeg", "-v", "error", "-y", "-framerate", "1", "-i", str(tmp / "%03d.jpg"),
                     "-vf", f"scale={cw}:{ch}:force_original_aspect_ratio=decrease,pad={cw}:{ch}:(ow-iw)/2:(oh-ih)/2,"
                            f"tile={len(got)}x1:padding=6:margin=6:color=0x111111",
                     "-frames:v", "1", "-q:v", "4", str(dst)], capture_output=True, timeout=120)
    shutil.rmtree(tmp, ignore_errors=True)
    return dst if r.returncode == 0 and dst.exists() else None


def pacing(shot_list: list[dict], duration: float) -> dict:
    durs = [s["dur"] for s in shot_list]
    if not durs:
        return {}
    cuts = [s["start"] for s in shot_list[1:]]
    kinds: dict[str, int] = {}
    for s in shot_list[:-1]:
        kinds[s["trans"]] = kinds.get(s["trans"], 0) + 1
    return {"shots": len(durs), "avg_shot": round(sum(durs) / len(durs), 2),
            "median_shot": round(float(np.median(durs)), 2), "shortest": min(durs), "longest": max(durs),
            "cuts_per_10s": round(len(cuts) / max(duration, 0.1) * 10, 2),
            "first_cut": cuts[0] if cuts else None, "cuts_in_first_3s": sum(1 for c in cuts if c < 3),
            "cuts_by_quarter": [sum(1 for c in cuts if duration * q / 4 <= c < duration * (q + 1) / 4)
                                for q in range(4)],
            "transitions": kinds}


# ---------- sound ----------

def decode(path: Path, max_s: float = MAX_AUDIO_S) -> np.ndarray | None:
    r = machine.run(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a:0", "-t", str(max_s), "-ac", "1",
                     "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, timeout=300)
    if r.returncode != 0 or len(r.stdout) < SR * 4:
        return None
    return np.frombuffer(r.stdout, dtype=np.float32)


def onset_envelope(y: np.ndarray) -> np.ndarray:
    """How much new sound starts in each hop, 0..1: the spectral flux of the log spectrum in ~40 bands spaced like
    pitch (30 Hz up), so a kick's few low bins count as much as a hi-hat's hundreds of high ones (summed bin by bin,
    hats on the off-beats won the beat). Value k is at k * HOP / SR + ENV_T0 seconds."""
    n = 1 + (len(y) - NFFT) // HOP
    if n < 8:
        return np.zeros(0, dtype=np.float32)
    win = np.hanning(NFFT).astype(np.float32)
    bins = NFFT // 2 + 1
    freqs = np.fft.rfftfreq(NFFT, 1 / SR)
    edges = np.unique(np.clip(np.searchsorted(freqs, np.geomspace(30.0, SR / 2, 41)), 1, bins - 1))
    widths = np.diff(np.append(edges, bins)).astype(np.float32)
    env = np.zeros(n, dtype=np.float32)
    prev = None
    for a in range(0, n, 4096):
        idx = np.arange(NFFT)[None, :] + HOP * np.arange(a, min(n, a + 4096))[:, None]
        mag = np.abs(np.fft.rfft(y[idx] * win, axis=1))
        band = np.log1p(100 * (np.add.reduceat(mag, edges, axis=1) / widths))  # mean level per band, log
        stack = band if prev is None else np.vstack([prev[None, :], band])
        flux = np.maximum(0, np.diff(stack, axis=0)).sum(axis=1)
        env[a + (1 if prev is None else 0):a + (1 if prev is None else 0) + len(flux)] = flux
        prev = band[-1]
    k = max(1, round(0.37 * SR / HOP))
    env -= np.convolve(env, np.ones(k) / k, mode="same")  # take out the slow swell
    env = np.maximum(env, 0)
    top = float(env.max()) or 1.0
    return env / top


def tempo_beats(env: np.ndarray) -> dict:
    """The steady pulse in the onset envelope: {bpm, strength (0..1: how clearly it repeats), beats [s]}. The tempo
    and where the beats fall come from the envelope smoothed over ~30 ms; each beat's time is the strongest hit
    near it in the envelope itself."""
    fr = SR / HOP
    if len(env) < fr * 4:
        return {}
    taps = np.hanning(7)[1:-1]
    smooth = np.convolve(env, taps / taps.sum(), mode="same")
    e = smooth - smooth.mean()
    spec = np.fft.rfft(e, 2 * len(e))
    ac = np.fft.irfft(spec * np.conj(spec))[:len(e)]
    ac /= ac[0] or 1.0
    lags = np.arange(int(fr * 60 / 200), min(int(fr * 60 / 55), len(ac) - 2))
    if not len(lags):
        return {}
    bpm = 60 * fr / lags
    prior = np.exp(-0.5 * (np.log2(bpm / 115) / 0.9) ** 2)  # prefer 80–160 BPM over half / double
    i = int(np.argmax(ac[lags] * prior))
    lag = float(lags[i])
    if 0 < i < len(lags) - 1:  # between frames
        y0, y1, y2 = ac[lags[i] - 1], ac[lags[i]], ac[lags[i] + 1]
        d = y0 - 2 * y1 + y2
        if d:
            lag += 0.5 * (y0 - y2) / d
    strength = float(max(0.0, ac[lags[i]]))
    phases = np.arange(int(lag))
    sums = [smooth[np.round(np.arange(p, len(env), lag)).astype(int).clip(0, len(env) - 1)].sum() for p in phases]
    p0 = float(phases[int(np.argmax(sums))]) if len(phases) else 0.0
    beats, w = [], max(1, int(lag * 0.12))
    for b in np.arange(p0, len(env), lag):
        k = int(round(b))
        lo, hi = max(0, k - w), min(len(env), k + w + 1)
        beats.append(round(float((lo + int(np.argmax(env[lo:hi]))) / fr + ENV_T0), 3))
    return {"bpm": round(float(60 * fr / lag), 1), "strength": round(strength, 2), "beats": beats}


def loudness(path: Path, duration: float) -> dict:
    r = machine.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af",
                     "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True,
                    timeout=120 + 2 * duration, encoding="utf-8", errors="replace")
    log = r.stderr[r.stderr.rfind("Summary:"):] if "Summary:" in r.stderr else ""
    out = {}
    for key, pat in (("lufs", r"I:\s*(-?[\d.]+) LUFS"), ("range_lu", r"LRA:\s*(-?[\d.]+) LU"),
                     ("peak_db", r"Peak:\s*(-?[\d.]+|-inf) dBFS")):
        m = re.search(pat, log)
        if m and m.group(1) != "-inf":
            out[key] = float(m.group(1))
    return out


def sound(path: Path, duration: float, cuts: list[float]) -> dict:
    y = decode(path)
    if y is None:
        return {"has_audio": False}
    out: dict = {"has_audio": True, **loudness(path, duration)}
    env = onset_envelope(y)
    # loudness (RMS, dB) and how much new sound starts, second by second: for the energy curve
    n = max(1, int(math.ceil(min(duration, len(y) / SR))))
    rms = [float(np.sqrt(np.mean(np.square(y[i * SR:(i + 1) * SR])))) if len(y[i * SR:(i + 1) * SR]) else 0.0
           for i in range(n)]
    out["db_by_s"] = [round(20 * math.log10(max(r, 1e-5)), 1) for r in rms]
    fr = SR / HOP
    out["onset_by_s"] = [round(float(env[int(i * fr):int((i + 1) * fr)].mean()), 3) if len(env[int(i * fr):int((i + 1) * fr)])
                         else 0.0 for i in range(n)]
    tb = tempo_beats(env)
    if tb:
        beats = tb.pop("beats")
        period = 60 / tb["bpm"]
        on = sum(1 for c in cuts if beats and min(abs(c - b) for b in beats) <= ON_BEAT)
        halves = [(a + b) / 2 for a, b in zip(beats, beats[1:])]
        half = sum(1 for c in cuts if halves and min(abs(c - h) for h in halves) <= ON_BEAT)
        out.update(tb)
        out["steady_beat"] = tb["strength"] >= 0.3
        out["beats"] = beats[:400]
        if cuts and out["steady_beat"]:
            out["cuts_on_beat"] = round(on / len(cuts), 2)
            out["cuts_on_half_beat"] = round(half / len(cuts), 2)
            out["cuts_on_beat_by_chance"] = round(min(1.0, 2 * ON_BEAT / period), 2)
    return out


def _norm(xs: list[float]) -> np.ndarray:
    a = np.asarray(xs, dtype=np.float64)
    if not len(a):
        return a
    lo, hi = np.percentile(a, 5), np.percentile(a, 95)
    return np.clip((a - lo) / (hi - lo), 0, 1) if hi - lo > 1e-9 else np.zeros_like(a)


def energy(duration: float, shot_list: list[dict], scores: list[tuple[float, float]], snd: dict) -> dict:
    """How intense each second is (0..1): loudness, new sounds starting, cuts and movement on screen together,
    each scaled between its own quiet and busy moments. {"by_s": [...], "peaks": [seconds]}."""
    n = max(1, int(math.ceil(duration)))
    cuts = [s["start"] for s in shot_list[1:]]
    cut_rate = [sum(1 for c in cuts if i - 0.5 <= c < i + 1.5) for i in range(n)]
    m_sum, m_cnt = np.zeros(n), np.zeros(n)
    for t, sc in scores:
        if sc < CUT_SCORE and 0 <= int(t) < n:  # movement, not the cuts themselves
            m_sum[int(t)] += sc
            m_cnt[int(t)] += 1
    motion = np.divide(m_sum, m_cnt, out=np.zeros(n), where=m_cnt > 0)
    parts = [(_norm(cut_rate), 0.25), (_norm(motion), 0.2)]
    if snd.get("db_by_s"):
        parts += [(_norm(snd["db_by_s"][:n] + [snd["db_by_s"][-1]] * (n - len(snd["db_by_s"][:n]))), 0.3),
                  (_norm(snd["onset_by_s"][:n] + [0.0] * (n - len(snd["onset_by_s"][:n]))), 0.25)]
    total = sum(w for _, w in parts)
    curve = sum(a * w for a, w in parts) / total
    curve = np.convolve(np.pad(curve, 1, mode="edge"), [0.25, 0.5, 0.25], mode="valid") if n > 2 else curve
    peaks = [i for i in range(n) if curve[i] >= 0.6 and curve[i] == curve[max(0, i - 2):i + 3].max()]
    return {"by_s": [round(float(x), 2) for x in curve], "peaks": peaks}


def sparkline(xs: list[float], width: int = 60) -> str:
    """The curve as one line of block characters (seconds grouped when the video is long)."""
    if not xs:
        return ""
    step = max(1, math.ceil(len(xs) / width))
    vals = [max(xs[i:i + step]) for i in range(0, len(xs), step)]
    return "".join("▁▂▃▄▅▆▇█"[min(7, int(v * 8))] for v in vals) + (f"  (one mark = {step} s)" if step > 1 else "")


def loops(sig: np.ndarray) -> bool:
    """Does the last frame look like the first (a video made to loop)?"""
    if len(sig) < 4 or float(sig[1].std()) < 0.05 or not 0.06 < float(sig[1].mean()) < 0.94:
        return False
    return float(np.abs(sig[-2] - sig[1]).mean()) < 0.06


# ---------- speech ----------

def speech(folder: Path, rel: str, path: Path, duration: float) -> dict:
    """What is said (the kernel's transcription, run on this computer) and how fast."""
    try:
        t = transcript.transcribe(folder, rel, path, duration)
    except transcript.TranscriptError as e:
        return {"error": str(e)}
    lines = [{"start": x["start"], "end": x["end"], "text": x["text"]} for x in t.get("lines") or []]
    if not lines:
        return {"language": t.get("language"), "lines": [], "coverage": 0.0}
    spoken = sum(max(0.0, x["end"] - x["start"]) for x in lines) or 0.1
    text = "".join(x["text"] for x in lines)
    cjk = len(re.findall(r"[\u3400-\u9fff]", text))
    out = {"language": t.get("language"), "lines": lines, "coverage": round(min(1.0, spoken / max(duration, 0.1)), 2),
           "first_words_at": lines[0]["start"], "first_line": lines[0]["text"]}
    if cjk > len(text) * 0.3:
        out["chars_per_s"] = round(cjk / spoken, 1)
    else:
        out["words_per_min"] = round(len(re.findall(r"[A-Za-z']+", text)) / spoken * 60)
    return out


# ---------- descriptions ----------

async def describe(items: list[tuple[float, str]], size: tuple[int, int], duration: float, lang: str) -> list[str]:
    """One line per shot frame from the cheap vision model: shot size, angle, who / what and the action, setting,
    text on screen. [] when no model is available."""
    from lev.core import describe_media

    out: list[str] = []
    for k in range(0, len(items), 24):
        batch = items[k:k + 24]
        header = (f"A short video that did well online ({size[0]}x{size[1]}, {duration:.0f}s, {len(items)} shots). "
                  f"Each image is one shot (shots {k + 1}-{k + len(batch)} here, in order, labelled with the shot "
                  "number and its start): three frames from its start, middle and end, left to right (one frame "
                  "when the shot is very short). For each image write one short line for a filmmaker who will "
                  "remake the video with new material: how it was likely made (filmed with a camera, AI-generated "
                  "video, screen recording, a still photo with a zoom or pan, motion graphics or animation, a text "
                  "card); shot size (extreme close-up, close-up, medium, wide…) and angle; the camera's move "
                  "across the frames (static, push in, pull out, pan, tilt, tracking, orbit, handheld) and what "
                  "the subject does; the setting; any text on screen, quoted exactly; anything striking (an "
                  "effect, a product, a reaction, a graphic). Don't guess what isn't in the frames.")
        try:
            d = await describe_media(header, batch, lang)
        except Exception:  # noqa: BLE001  no model, no key, offline: the agent looks at the sheets itself
            return []
        lines = [re.sub(r"^\s*(?:镜头|Shot|Frame|帧|#)\s*\d+[^：:]{0,12}[：:]\s*", "", str(x)) for x in d.get("frames") or []]
        out += [lines[i] if i < len(lines) else "" for i in range(len(batch))]
    return out


def save(folder: Path, record: dict) -> None:
    tmp = folder / "breakdown.json.tmp"
    tmp.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(folder / "breakdown.json")
