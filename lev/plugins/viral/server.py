"""Viral breakdown plugin (MCP server): take apart a video that did well (爆款) — its shots and how they change,
pacing, the first seconds, music tempo and beats, loudness, what is said — so 开拍 learns what made it work and can
remake its structure with new material, then check the remake against it.

It uses what the kernel already has (ffprobe and frame grabs of the media analysis, the transcription, the cheap
vision model that describes frames); the measuring is in analyze.py, downloading in fetch.py. The project folder is
the working directory; breakdowns live in .lev/breakdowns/<id>/ (see analyze.py). A remake copies structure, pacing
and technique, never the footage, music, voice, faces or words: the downloaded video stays out of media/, so the cut
can't use it.
"""

import asyncio
import json
import math
import re
import shutil
from datetime import datetime
from pathlib import Path

from lev.tool_errors import PluginServer
from mcp.server.mcpserver.exceptions import ToolError
from mcp.types import ToolAnnotations

from lev.plugins.viral import analyze as A
from lev.plugins.viral import fetch as F

READ = ToolAnnotations(readOnlyHint=True)  # changes nothing: both cores run such calls side by side
mcp = PluginServer("viral", instructions=(
    "The viral plugin breaks down videos that did well (viral_breakdown: a link or a video in media/), plans a "
    "remake of one's structure with new material (viral_plan) and compares the remake with it (viral_compare). "
    "A remake keeps the structure, pacing, shot types and techniques; everything seen and heard is new: never the "
    "original's footage, music, voice, face, characters or exact words. Look up the knowledge notes on breakdowns "
    "and remakes (kb_read breakdown-method, remake-workflow, remake-not-copy) when you do this."))

ROOT = Path(".lev") / "breakdowns"
MAX_S = 20 * 60  # longest video to break down
GEN_MAX, GEN_MIN = 10, 2  # a generated clip's length (seconds)


def _lang(lang: str) -> str:
    return "zh" if str(lang or "").lower().startswith("zh") else "en"


def _work() -> Path:
    return Path.cwd()


def _next_id(work: Path) -> str:
    nums = [int(m.group(1)) for p in (work / ROOT).glob("b*") if (m := re.fullmatch(r"b(\d+)", p.name))]
    return f"b{max(nums, default=0) + 1}"


def _load(bid: str) -> tuple[Path, dict]:
    bid = str(bid or "").strip()
    if not re.fullmatch(r"b\d{1,5}", bid):
        raise ToolError(f"No breakdown {bid!r}: ids look like b1 (viral_list shows them).")
    folder = _work() / ROOT / bid
    try:
        return folder, json.loads((folder / "breakdown.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raise ToolError(f"No breakdown {bid} in this project (viral_list shows them).") from None


def _project_video(src: str) -> Path:
    """A video (or sound file) of this project (media/ or output/) given as a relative path."""
    work = _work().resolve()
    s = src.strip().strip("'\"")
    p = (work / s).resolve() if not Path(s).is_absolute() else Path(s).resolve()
    if not p.is_file() and not s.startswith(("media/", "output/")):
        p = (work / "media" / s).resolve()
    if not any(d in p.parents for d in (work / "media", work / "output")) or not p.is_file():
        raise ToolError(f"{src}: not a link, and not a video in media/ or output/ of this project.")
    return p


def _rel(p: Path) -> str:
    return p.resolve().relative_to(_work().resolve()).as_posix()


def _measure(video: Path, out: Path) -> dict:
    """Everything but speech and descriptions (blocking: ffmpeg and numpy); frames in out/shots/, sheets and the
    hook strip in out/."""
    frames_dir = out / "shots"
    v = A.probe(video)
    if v["duration"] > MAX_S:
        raise ToolError(f"The video is {v['duration'] / 60:.0f} minutes long; at most {MAX_S // 60} minutes.")
    scores, sig, rgb, rate = A.scan(video, v["duration"], v["fps"])
    shots = A.shots(scores, A.transitions(scores, sig, v["duration"], rgb, rate), v["duration"])
    del rgb
    font = A._font()  # noqa: SLF001
    shutil.rmtree(frames_dir, ignore_errors=True)
    images, groups = [], A.frames_for(shots)
    for g in groups:
        a, b = g[0]["start"], g[-1]["end"]
        label = f"#{g[0]['n']}" + (f"-{g[-1]['n']}" if len(g) > 1 else "") + f"  {a:.1f}s"
        dst = frames_dir / f"{g[0]['n']:03d}.jpg"
        if A.frame(video, (a + b) / 2, dst, label, font=font):
            images.append(dst)
            for s in g:
                s["image"] = _rel(dst)
    sheets = A.sheets(images, out, A.cell_size(v["width"], v["height"]))
    hook = A.hook_strip(video, v["duration"], out, v["width"], v["height"], font)
    cuts = [s["start"] for s in shots[1:]]
    snd = A.sound(video, v["duration"], cuts) if v["audio"] else {"has_audio": False}
    pacing = {**A.pacing(shots, v["duration"]), "loops": A.loops(sig)}
    return {"video": v, "shots": shots, "groups": [[s["n"] for s in g] for g in groups], "pacing": pacing,
            "sound": snd, "energy": A.energy(v["duration"], shots, scores, snd), "sheets": [_rel(p) for p in sheets],
            "hook_image": _rel(hook) if hook else None}


def _strips(video: Path, m: dict, out: Path) -> dict[int, Path]:
    """Three frames of every shot (or group of shots) side by side, for the vision model: {group index: image}."""
    by_n = {s["n"]: s for s in m["shots"]}
    font = A._font()  # noqa: SLF001
    made = {}
    for i, g in enumerate(m["groups"]):
        a, b = by_n[g[0]]["start"], by_n[g[-1]]["end"]
        dst = out / "strips" / f"{g[0]:03d}.jpg"
        label = f"#{g[0]}" + (f"-{g[-1]}" if len(g) > 1 else "") + f"  {a:.1f}s"
        if A.strip(video, a, b, dst, m["video"]["width"], m["video"]["height"], label, font):
            made[i] = dst
    return made


def _fmt_n(x, lang: str = "en") -> str:
    if x is None:
        return "?"
    if lang == "zh":
        return f"{x / 1e8:.1f}亿" if x >= 1e8 else f"{x / 1e4:.1f}万" if x >= 1e4 else str(x)
    return f"{x / 1e9:.1f}B" if x >= 1e9 else f"{x / 1e6:.1f}M" if x >= 1e6 else f"{x / 1e3:.1f}K" if x >= 1e4 else str(x)


def _summary(rec: dict) -> list[str]:
    v, p, snd, sp = rec["video"], rec.get("pacing") or {}, rec.get("sound") or {}, rec.get("speech") or {}
    src = rec.get("source") or {}
    out = []
    if src.get("url"):
        counts = ", ".join(f"{_fmt_n(src[k], rec.get('lang', 'en'))} {k}" for k in ("views", "likes", "comments", "shares")
                           if src.get(k))
        out.append(f"Source: “{src.get('title') or '?'}” by {src.get('uploader') or '?'} on {src.get('platform')}"
                   + (f" ({counts})" if counts else "") + f" — {src['url']}")
    out.append(f"Video: {v['aspect']} {v['width']}x{v['height']}, {v['duration']:.1f} s, {v.get('fps') or '?'} fps.")
    if p:
        trans = ", ".join(f"{n} {k}" for k, n in (p.get("transitions") or {}).items())
        out.append(f"Pacing: {p['shots']} shots, average {p['avg_shot']} s (median {p['median_shot']}, "
                   f"{p['shortest']}–{p['longest']}); first cut at {p['first_cut'] if p['first_cut'] is not None else '—'} s, "
                   f"{p['cuts_in_first_3s']} cuts in the first 3 s; cuts per quarter {'/'.join(map(str, p['cuts_by_quarter']))}"
                   + (f"; transitions: {trans}" if trans else "") + "."
                   + (" The last frame matches the first: it loops." if p.get("loops") else ""))
    en = rec.get("energy") or {}
    if en.get("by_s"):
        out.append(f"Energy by second (loudness, new sounds, cuts, movement): {A.sparkline(en['by_s'])}"
                   + (f"; peaks at {', '.join(f'{t} s' for t in en['peaks'][:8])}" if en.get("peaks") else ""))
    if snd.get("has_audio"):
        s = f"Sound: {snd.get('lufs', '?')} LUFS (peak {snd.get('peak_db', '?')} dBFS)"
        if snd.get("bpm"):
            s += (f"; {'steady beat' if snd.get('steady_beat') else 'no clear steady beat'} ~{snd['bpm']} BPM "
                  f"(strength {snd['strength']})")
            if "cuts_on_beat" in snd:
                s += (f"; {snd['cuts_on_beat']:.0%} of cuts on a beat"
                      + (f", {snd['cuts_on_half_beat']:.0%} on the half beat" if "cuts_on_half_beat" in snd else "")
                      + f" (by chance ~{snd['cuts_on_beat_by_chance']:.0%} each)")
        out.append(s + ".")
    else:
        out.append("Sound: none.")
    if sp.get("lines"):
        rate = f"{sp['chars_per_s']} characters/s" if "chars_per_s" in sp else f"{sp.get('words_per_min')} words/min"
        out.append(f"Speech ({sp.get('language')}): {sp['coverage']:.0%} of the time, {rate}; first words at "
                   f"{sp['first_words_at']} s: “{sp['first_line']}”")
    elif sp.get("error"):
        out.append(f"Speech: not transcribed ({sp['error'][:150]}).")
    elif sp:
        out.append("Speech: nobody speaks.")
    return out


def _shot_lines(rec: dict, limit: int = 120) -> list[str]:
    out, last = [], None
    for s in rec["shots"][:limit]:
        motion = "still" if s["motion"] < 0.01 else "moving" if s["motion"] < 0.04 else "fast"
        desc = s.get("desc") or ""
        if desc and desc == last:
            desc = "(same frame as above)"
        else:
            last = desc
        out.append(f"{s['n']:>3}  {s['start']:6.2f}–{s['end']:6.2f}  {s['dur']:5.2f}s  →{s['trans']:<5} {motion:<6} {desc}")
    if len(rec["shots"]) > limit:
        out.append(f"… {len(rec['shots']) - limit} more shots (breakdown.json has them all)")
    return out


@mcp.tool(structured_output=False)
async def viral_breakdown(source: str, lang: str = "en", describe: bool = True) -> str:
    """Break down a video that did well (a 爆款) to learn from it and remake its structure with new material.
    source: a link (Douyin, TikTok, Bilibili, YouTube, Xiaohongshu, Kuaishou, Instagram… a whole share text with a
    link in it works too), or a video of this project in media/ (or output/: break down your own video). If a link
    won't download, ask the user to save the video and put it in media/ (Douyin, Xiaohongshu and Instagram give
    videos only to a browser: the user can also export their browser's cookies to ~/lev/cookies.txt). lang: "zh" or "en", the user's language
    (shot descriptions come in it). describe: false skips the shot descriptions (a cheap vision model; small cost).
    It measures, on this computer: every shot and how it changes to the next (cut, fade, through black or white)
    and how much it moves; pacing (average and median shot, cuts in the first 3 s, cuts per quarter); the music's
    tempo and beats and how many cuts land on them; loudness; what is said (transcript) and how fast. Takes about a
    minute, more for long videos. The download is kept in .lev/breakdowns/<id>/ as a reference only: the cut can't
    use it and nothing of it goes into a new video.
    Returns the measurements, the shot list and images to look at (Read them: the hook strip, the contact sheets
    with a labelled frame of every shot). Then write the breakdown yourself — the hook (picture, words, text), the
    structure beat by beat, techniques, why it works, what a remake keeps — tell the user, and save it with kb_save
    (topic "viral", sources: the link). To remake it: viral_plan."""
    work = _work()
    url = F.first_url(source)
    bid = _next_id(work)
    folder = work / ROOT / bid
    folder.mkdir(parents=True, exist_ok=True)
    lg = _lang(lang)
    try:
        if url:
            try:
                info = await asyncio.to_thread(F.download, url, folder)
            except F.FetchError as e:
                raise ToolError(f"Couldn't download {url}: {e}. Ask the user to save the video (the app's save / "
                                "download button, or a screen recording) and put it in media/, then break down "
                                "media/<file>.") from None
            video = folder / info.pop("file")
            t_work, t_rel = folder, video.name
        else:
            video = _project_video(source)
            info = {"file": _rel(video), "platform": "file"}
            t_work, t_rel = work, _rel(video)
        m = await asyncio.to_thread(_measure, video, folder)
        sp = await asyncio.to_thread(A.speech, t_work, t_rel, video, m["video"]["duration"])
        if describe:
            groups = m["groups"]
            by_n = {s["n"]: s for s in m["shots"]}
            made = await asyncio.to_thread(_strips, video, m, folder)
            items = [(by_n[g[0]]["start"], str(made[i])) for i, g in enumerate(groups) if made.get(i)]
            lines = await A.describe(items, (m["video"]["width"], m["video"]["height"]), m["video"]["duration"], lg)
            k = 0
            for i, g in enumerate(groups):
                if not made.get(i):
                    continue
                if k < len(lines):
                    for n in g:
                        by_n[n]["desc"] = lines[k]
                k += 1
    except ToolError:
        shutil.rmtree(folder, ignore_errors=True)
        raise
    except Exception as e:  # noqa: BLE001
        shutil.rmtree(folder, ignore_errors=True)
        raise ToolError(f"The breakdown failed: {type(e).__name__}: {str(e)[:300]}") from None
    rec = {"format": "lev.breakdown@1", "id": bid, "made": datetime.now().isoformat(timespec="seconds"),
           "lang": lg, "source": info, "file": _rel(video), "video": m["video"], "shots": m["shots"],
           "pacing": m["pacing"], "sound": m["sound"], "energy": m["energy"], "speech": sp, "sheets": m["sheets"],
           "hook_image": m["hook_image"], "remakes": []}
    A.save(folder, rec)
    look = ([f"{rec['hook_image']} (the first 3 s, a frame every 0.5 s)"] if rec["hook_image"] else []) + [
        f"{p} (shots {i * A.COLS * A.ROWS + 1}–{min(len(m['groups']), (i + 1) * A.COLS * A.ROWS)} frames)"
        for i, p in enumerate(rec["sheets"])]
    if (folder / "strips").is_dir():
        look.append(f".lev/breakdowns/{bid}/strips/<shot number, 3 digits>.jpg (one shot's start, middle and end, "
                    "to see its movement: open the ones you need)")
    said = [f"  {x['start']:6.2f}–{x['end']:6.2f}  {x['text']}" for x in (sp.get("lines") or [])[:80]]
    return "\n".join(
        [f"Breakdown {bid} (.lev/breakdowns/{bid}/):", *_summary(rec), "",
         "Shots (n, start–end, length, → how it changes to the next, movement, what it shows). The times, "
         "transitions and movement are measured; what it shows is a vision model's reading of three frames per "
         "shot (start, middle, end) — check it against the sheets, and in your breakdown keep apart what was "
         "measured, what you saw, what you heard and what you infer:", *_shot_lines(rec)]
        + (["", "What is said:", *said] if said else [])
        + ["", "Look at these images now (Read them): " + "; ".join(look),
           "Then write the breakdown: the hook (first frame, first words, text on screen), the structure beat by beat "
           "(setup, turns, payoff, ending / call to action), the techniques (shot sizes, moves, transitions, "
           "captions, sound), why it works, and what a remake must keep. Tell the user, and save it with kb_save "
           f"(topic \"viral\", sources: [{json.dumps(info.get('url') or rec['file'], ensure_ascii=False)}]). "
           f"To remake it: viral_plan(\"{bid}\")."])


@mcp.tool(structured_output=False, annotations=READ)
async def viral_list() -> str:
    """The breakdowns made in this project: id, what it is, length, shots, pacing, and the remakes compared."""
    rows = []
    for f in sorted((_work() / ROOT).glob("b*/breakdown.json"), key=lambda p: int(p.parent.name[1:] or 0)):
        try:
            r = json.loads(f.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        src = r.get("source") or {}
        p = r.get("pacing") or {}
        rows.append(f"{r['id']}: “{src.get('title') or r.get('file')}” ({src.get('platform')}), "
                    f"{r['video']['duration']:.0f} s {r['video']['aspect']}, {p.get('shots')} shots, "
                    f"average {p.get('avg_shot')} s" + (f"; remakes compared: {', '.join(x['file'] for x in r['remakes'])}"
                                                         if r.get("remakes") else ""))
    return "\n".join(rows) or "No breakdowns in this project yet (viral_breakdown makes one)."


def _plan_groups(shots: list[dict], clips: int) -> list[list[dict]]:
    """Shots in the order of the video, put together into at most `clips` generated clips: neighbours whose
    total is shortest join first, while a clip stays within GEN_MAX seconds."""
    groups = [[s] for s in shots]
    while len(groups) > clips:
        best, bi = None, -1
        for i in range(len(groups) - 1):
            total = sum(s["dur"] for s in groups[i] + groups[i + 1])
            if total <= GEN_MAX - 0.4 and (best is None or total < best):
                best, bi = total, i
        if bi < 0:
            break
        groups[bi] += groups.pop(bi + 1)
    return groups


@mcp.tool(structured_output=False)
async def viral_plan(id: str, clips: int = 12, aspect: str = "") -> str:  # noqa: A002
    """A plan to remake a broken-down video (id like "b1") with new material: its timing as a skeleton you fill.
    clips: how many clips to generate at most (default 12, one ai_videos batch): short neighbouring shots share a
    clip and are cut out of it at the original's cut points, so the rhythm stays without generating every shot
    (vary the framing between pieces of one clip with "focus" / "move" so each piece still reads as a new shot).
    aspect: the new video's ("9:16", "16:9", "1:1"; default the original's). Returns: the clips to make (each with
    its length and the original moments it stands in for: write a new prompt per clip for the user's subject,
    same shot sizes, moves and energy), the script slots (each spoken line's time and length: write new lines of
    about the same length), the music to look for (tempo), a cut skeleton with the original's durations and
    transitions (fill in the files once the clips exist), and the numbers to check the remake against."""
    folder, rec = _load(id)
    clips = max(1, min(int(clips or 12), 40))
    shots = rec["shots"]
    groups = _plan_groups(shots, clips)
    v = rec["video"]
    ar = aspect.strip() if aspect.strip() in ("9:16", "16:9", "1:1") else (v["aspect"] if v["aspect"] in ("9:16", "16:9", "1:1") else "9:16")
    lines, segs = [], []
    for k, g in enumerate(groups, 1):
        total = sum(s["dur"] for s in g)
        gen = min(GEN_MAX, max(GEN_MIN, math.ceil(total + 0.4)))
        name = f"media/remake-{k:02d}.mp4"
        lines.append(f"clip {k:02d} → {name}: {gen} s" + (" (longer than one generation: hold it, slow it to speed "
                     "0.6–0.8, or make it from two clips)" if total > GEN_MAX else "") +
                     f" — stands in for shot{'s' if len(g) > 1 else ''} {g[0]['n']}" +
                     (f"–{g[-1]['n']}" if len(g) > 1 else "") + f" ({g[0]['start']:.2f}–{g[-1]['end']:.2f} s):")
        at = 0.2
        for s in g:
            motion = "still" if s["motion"] < 0.01 else "moving" if s["motion"] < 0.04 else "fast"
            lines.append(f"    shot {s['n']}: {s['dur']:.2f} s, {motion}, then {s['trans']}: {s.get('desc') or '(see its frame)'}")
            segs.append({"id": f"s{s['n']}", "src": name, "in": round(at, 2), "dur": s["dur"],
                         "trans": s["trans"] if s["trans"] in ("cut", "fade", "black", "white") else "cut",
                         "why": f"like shot {s['n']} of the original"})
            at += s["dur"]
    sp = rec.get("speech") or {}
    script = []
    for x in sp.get("lines") or []:
        n_cjk = len(re.findall(r"[㐀-鿿]", x["text"]))
        size = f"{n_cjk} characters" if n_cjk > len(x["text"]) * 0.3 else f"{len(x['text'].split())} words"
        script.append(f"    {x['start']:6.2f}–{x['end']:6.2f}  ({size}) was: {x['text']}")
    snd = rec.get("sound") or {}
    p = rec.get("pacing") or {}
    music = []
    if snd.get("bpm") and snd.get("steady_beat"):
        beats = [b for b in snd.get("beats") or [] if b <= v["duration"]][:24]
        music.append(f"A new track around {snd['bpm']:.0f} BPM (or move the cuts onto your track's beats); "
                     f"{snd.get('cuts_on_beat', 0):.0%} of the original's cuts are on a beat. Its beats: "
                     + ", ".join(f"{b:.2f}" for b in beats) + (" …" if len(snd.get("beats") or []) > 24 else ""))
    elif snd.get("has_audio"):
        music.append("No steady beat: the sound is led by the voice or ambience; keep music low or leave it out.")
    skeleton = {"title": "…", "note": "remake of " + (rec.get("source", {}).get("title") or rec["id"]), "aspect": ar,
                "segs": segs, "music": None, "keep_audio": 0,
                "captions": "auto" if sp.get("lines") else []}
    plan = {"made": datetime.now().isoformat(timespec="seconds"), "clips": len(groups), "aspect": ar}
    rec.setdefault("plans", []).append(plan)
    A.save(folder, rec)
    return "\n".join(
        [f"Remake plan for {rec['id']} ({v['duration']:.1f} s, {len(shots)} shots → {len(groups)} clips to make, {ar}).",
         "Keep: the structure, timing, shot sizes, moves, transitions, caption style and sound design. Replace: "
         "every picture, the words, the voice, the music — nothing of the original goes in.", "",
         "Clips to make (write a prompt for each for the user's subject; generate them together with ai_videos, "
         "naming them as shown). Shots the descriptions call screen recordings, motion graphics, text cards or "
         "photos are better made that way than generated (a screen recording, a remotion motion, a cut text card, "
         "an ai_image with a move): leave them out of the clips you generate and put those pieces in their place:",
         *lines]
        + (["", "Script slots (new lines for the new subject, about the same length; read with ai_voice or "
            "kokoro_speak and put them in sounds at these times):", *script] if script else [])
        + (["", "Music: " + music[0]] if music else [])
        + ["", "Cut skeleton (the original's durations and transitions; once the clips exist, check each piece's "
           "\"in\" against what happens in the clip, adjust \"focus\" / \"move\" so pieces of one clip differ, add "
           "music, sounds and captions, then cut_propose):", json.dumps(skeleton, ensure_ascii=False),
           "", f"Check the remake against the original: first cut at {p.get('first_cut')} s, {p.get('cuts_in_first_3s')} "
           f"cuts in the first 3 s, average shot {p.get('avg_shot')} s, loudness {snd.get('lufs', '?')} LUFS. "
           f"After exporting: viral_compare(\"{rec['id']}\", \"output/<file>.mp4\")."])


@mcp.tool(structured_output=False)
async def viral_compare(id: str, video: str) -> str:  # noqa: A002
    """Measure a remake (a video in output/ or media/) the way the original breakdown (id like "b1") was measured
    and put the numbers side by side: length, shots, average shot, first cut, cuts in the first 3 s, cuts per
    quarter, transitions, beat and cuts on the beat, loudness, how much of the time someone speaks, when the first
    words come and how fast they're spoken. Also makes contact sheets of the remake to look at next to the
    original's. Use it after exporting a remake, fix what's far off, and tell the user how close it is."""
    folder, rec = _load(id)
    path = _project_video(video)
    rel = _rel(path)
    out_dir = folder / ("remake-" + re.sub(r"[^\w.-]+", "_", path.stem)[:60])
    try:
        m = await asyncio.to_thread(_measure, path, out_dir)
        sp = await asyncio.to_thread(A.speech, _work(), rel, path, m["video"]["duration"])
    except ToolError:
        raise
    except Exception as e:  # noqa: BLE001
        raise ToolError(f"Couldn't measure {rel}: {type(e).__name__}: {str(e)[:300]}") from None
    a_p, b_p = rec.get("pacing") or {}, m["pacing"]
    a_s, b_s = rec.get("sound") or {}, m["sound"]
    a_v, b_v = rec["video"], m["video"]

    def rate(s):
        return (f"{s['chars_per_s']} ch/s" if "chars_per_s" in s else f"{s['words_per_min']} wpm"
                if "words_per_min" in s else "—") if s else "—"

    def share(s):  # how much of the time someone speaks ("—": not transcribed, "none": nobody speaks)
        if not s or "coverage" not in s:
            return "—"
        return f"{s['coverage']:.0%}" if s.get("first_words_at") is not None else "none"

    def first(s):
        return s["first_words_at"] if s and s.get("first_words_at") is not None else "—"

    a_sp = rec.get("speech") or {}

    rows = [("length (s)", round(a_v["duration"], 1), round(b_v["duration"], 1)),
            ("aspect", a_v["aspect"], b_v["aspect"]),
            ("shots", a_p.get("shots"), b_p.get("shots")),
            ("average shot (s)", a_p.get("avg_shot"), b_p.get("avg_shot")),
            ("first cut (s)", a_p.get("first_cut"), b_p.get("first_cut")),
            ("cuts in first 3 s", a_p.get("cuts_in_first_3s"), b_p.get("cuts_in_first_3s")),
            ("cuts per quarter", "/".join(map(str, a_p.get("cuts_by_quarter") or [])),
             "/".join(map(str, b_p.get("cuts_by_quarter") or []))),
            ("transitions", ", ".join(f"{n} {k}" for k, n in (a_p.get("transitions") or {}).items()),
             ", ".join(f"{n} {k}" for k, n in (b_p.get("transitions") or {}).items())),
            ("beat (BPM)", a_s.get("bpm") if a_s.get("steady_beat") else "—", b_s.get("bpm") if b_s.get("steady_beat") else "—"),
            ("cuts on a beat", f"{a_s['cuts_on_beat']:.0%}" if "cuts_on_beat" in a_s else "—",
             f"{b_s['cuts_on_beat']:.0%}" if "cuts_on_beat" in b_s else "—"),
            ("loudness (LUFS)", a_s.get("lufs", "—"), b_s.get("lufs", "—")),
            ("speech (share of the time)", share(a_sp), share(sp)),
            ("first words at (s)", first(a_sp), first(sp)),
            ("speech rate", rate(a_sp), rate(sp))]
    table = ["| | original | remake |", "|---|---|---|"] + [f"| {k} | {a} | {b} |" for k, a, b in rows]
    rec["remakes"] = [x for x in rec.get("remakes") or [] if x.get("file") != rel] + [
        {"file": rel, "made": datetime.now().isoformat(timespec="seconds"), "video": b_v, "pacing": b_p,
         "sound": {k: v for k, v in b_s.items() if k not in ("beats", "db_by_s", "onset_by_s")},
         "energy": m["energy"], "sheets": m["sheets"],
         "speech": {k: v for k, v in sp.items() if k != "lines"}}]
    A.save(folder, rec)
    curves = []
    if (rec.get("energy") or {}).get("by_s") and m["energy"].get("by_s"):
        n = max(len(rec["energy"]["by_s"]), len(m["energy"]["by_s"]))
        curves = ["", "Energy by second (same scale; a mark per second, or per group of seconds when long):",
                  "  original " + A.sparkline(rec["energy"]["by_s"], width=max(60, n) if n <= 90 else 60),
                  "  remake   " + A.sparkline(m["energy"]["by_s"], width=max(60, n) if n <= 90 else 60)]
    return "\n".join([f"{rel} next to breakdown {rec['id']}:", *table, *curves, "",
                      "Look at the remake's sheets next to the original's: " + ", ".join(m["sheets"] + rec.get("sheets", [])),
                      "Where a number is far off (a late first cut, longer shots, quieter, later first words), say "
                      "whether it's on purpose; fix the rest with cut_edit and export again."])


def _beats(path: Path) -> dict:
    y = A.decode(path)
    if y is None:
        raise ToolError("No sound in it (or it is shorter than 4 seconds).")
    env = A.onset_envelope(y)
    tb = A.tempo_beats(env)
    if not tb:
        raise ToolError("Too short to find a beat.")
    beats = tb["beats"]
    fr = A.SR / A.HOP

    def at(t: float) -> float:  # how much new sound starts at a beat (the most within two hops of it)
        k = int(round((t - A.ENV_T0) * fr))
        near = env[max(0, k - 2):max(0, min(len(env), k + 3))]
        return float(near.max()) if len(near) else 0.0

    # bar starts: the one of four beat phases with the most new sound on it
    strength = [sum(at(b) for b in beats[k::4]) for k in range(min(4, len(beats)))]
    bars = beats[int(max(range(len(strength)), key=strength.__getitem__)):][::4] if strength else []
    db = []
    for i in range(int(len(y) / A.SR)):
        chunk = y[i * A.SR:(i + 1) * A.SR]
        db.append(20 * math.log10(max(float((chunk.astype("float64") ** 2).mean()) ** 0.5, 1e-5)))
    jump = None
    for i in range(2, len(db) - 1):
        before = (db[i - 2] + db[i - 1]) / 2
        d = (db[i] + db[i + 1]) / 2 - before
        if d >= 4 and before > -35 and (jump is None or d > jump[1]):  # music starting after silence isn't a drop
            jump = (i, d)
    return {"duration": round(len(y) / A.SR, 2), **tb, "steady": tb["strength"] >= 0.3, "bars": bars,
            "jump": {"t": jump[0], "db": round(jump[1], 1)} if jump else None}


@mcp.tool(structured_output=False)
async def viral_beats(file: str) -> str:
    """The tempo and beats of a song, or of a video's sound (a file in media/ or output/), to cut on the beat: the
    remake's new music, or any track. Returns the BPM and how steady it is, every beat time, the likely bar starts
    (every 4th beat, from the strongest) and where the music jumps up in loudness (a drop: a place for the reveal).
    Times are seconds into the file: a cut lands on a beat when its time in the video plus the music's "start"
    (where in the song it begins playing) is a beat time."""
    path = _project_video(file)
    b = await asyncio.to_thread(_beats, path)
    period = 60 / b["bpm"]
    shown = b["beats"][:160]
    return "\n".join(
        [f"{_rel(path)} ({b['duration']:.1f} s): {b['bpm']} BPM, "
         + (f"a steady beat (strength {b['strength']})" if b["steady"] else
            f"no clear steady beat (strength {b['strength']}): cutting on these beats may not feel like it")
         + f" — a beat every {period:.3f} s, a bar of four every {4 * period:.2f} s.",
         "Beats (s): " + ", ".join(f"{x:.2f}" for x in shown) + (f" … ({len(b['beats'])} in all)" if len(b["beats"]) > 160 else ""),
         "Likely bar starts (s): " + ", ".join(f"{x:.2f}" for x in b["bars"][:60]),
         (f"Biggest jump in loudness: at {b['jump']['t']} s (+{b['jump']['db']} dB), a drop to land the reveal on."
          if b["jump"] else "No big jump in loudness (no drop)."),
         "To cut on the beat: choose a music start s0 (a bar start just before where you want the video's first "
         "beat), then make each cut's time in the video plus s0 a beat time: the segs' \"dur\" are differences between "
         "beat times (one beat, two, half a beat for fast runs)."])


if __name__ == "__main__":
    mcp.run()
