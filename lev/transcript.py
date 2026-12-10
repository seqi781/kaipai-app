"""语音转文字（转写）：素材里的人说了什么、什么时候说的。逻辑只在这里写一份，
转写插件（lev/plugins/speech/）和剪辑单的自动字幕（lev/cut.py 的 "captions": "auto"）都用它。

    media/口播.mp4   ->  .lev/transcripts/口播.mp4.json

用本地的 faster-whisper 在 CPU 上跑（代码和模型都是 MIT 许可），不花钱；第一次用会下载模型（small 约 0.5GB，
放在 Hugging Face 的缓存 ~/.cache/huggingface 里，几个项目、测试和线上服务共用；下载不了可以设环境变量
HF_ENDPOINT=https://hf-mirror.com），以后不再联网。整台机器同一时间只转一个（模型要占几百 MB 内存），
用完就释放，低优先级运行。素材没变就直接用上次的结果。

small 模型听中文会有同音、近音的错字（罪城 -> 嘴城）：转的时候可以给 hint（人名、专有词、已知的旁白稿），
转完可以用 fix() 把错字改对（时间跟着字走）。

结果：{"version": 1, "file": "media/口播.mp4", "size", "mtime", "model", "language", "hint", "duration",
       "lines": [{"start", "end", "text", "words": [[开始, 结束, "词"], …]}]}   时间都是素材里的秒数。
"""

import difflib
import json
import os
import re
from pathlib import Path

from . import locks, machine
from .projects import LEV_HOME

VERSION = 1
MODEL = os.environ.get("LEV_WHISPER_MODEL") or "small"  # 机器内存大可以换 medium、large-v3-turbo
MAX_SEC = 1800  # 一次最多转多长的素材（秒）
_ZH_PROMPT = "以下是普通话的句子，使用简体中文和标点符号。"  # 让模型写简体、带标点
_CJK = "⺀-鿿가-힯"  # 中日韩文字（和 lev/cut.py 的一样）
_PUNCT = "，。！？、；：,.!?;:…）)」』”’》"  # 跟着前一个字的标点
_HALF = {",": "，", "?": "？", "!": "！", ";": "；", ":": "："}  # 中文后面的半角标点换成全角


class TranscriptError(Exception):
    """调用方能处理的问题（没有声音、太长……）。消息是英文，给智能体看。"""


def transcript_file(workdir, rel: str) -> Path:
    return Path(workdir) / ".lev" / "transcripts" / (rel.removeprefix("media/") + ".json")


def load(workdir, rel: str, path: Path) -> dict | None:
    """这个素材的转写结果；没转过，或者素材后来改过，就 None。"""
    try:
        t = json.loads(transcript_file(workdir, rel).read_text(encoding="utf-8"))
        st = path.stat()
    except (OSError, ValueError):
        return None
    if not isinstance(t, dict) or t.get("size") != st.st_size or t.get("mtime") != st.st_mtime:
        return None
    return t


def _space(before: str, w: str) -> bool:
    """词 w 接在 before 后面要不要隔一个空格：中日韩文字前后、标点前面不加，其他词之间加。"""
    return bool(before and w and not (re.search(f"[{_CJK}]$", before)
                                      or re.match(f"[{_CJK}{re.escape(_PUNCT)}]", w)))


def join_words(words: list[str]) -> str:
    out = ""
    for w in words:
        out += (" " if _space(out, w) else "") + w
    return out


def transcribe(workdir, rel: str, path: Path, duration: float | None = None, language: str | None = None,
               hint: str | None = None) -> dict:
    """转写一个素材（转过、素材也没变就直接用上次的）。duration：素材时长（秒，查过就给，用来挡住太长的）；
    language："zh"、"en"……不给就自己听出来；hint：人名、专有词或者旁白稿，帮模型听对。出错抛 TranscriptError。"""
    language = (language or "").strip().lower() or None
    hint = " ".join((hint or "").split())[:200] or None
    old = load(workdir, rel, path)
    if old and old.get("model") == MODEL and (not language or old.get("language") == language) \
            and (not hint or old.get("hint") == hint):
        return old
    if duration and duration > MAX_SEC:
        raise TranscriptError(f"{rel} is {duration / 60:.0f} minutes long; at most {MAX_SEC // 60} minutes can be "
                              "transcribed.")
    st = path.stat()
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    with open(LEV_HOME / "transcribe.lock", "w") as lock:
        locks.lock(lock)  # 整台机器一次只转一个，别的等着
        machine.lower_priority()  # 低优先级：不拖慢网页和别的项目（只在转写插件的进程里调用）
        try:
            from faster_whisper import WhisperModel  # 用到才加载
        except ImportError:
            raise TranscriptError("Speech-to-text isn't installed on this computer (pip install faster-whisper).") from None
        audio = _decode(rel, path)
        model = None
        try:
            model = _model(WhisperModel)
            try:
                lang = language or model.detect_language(audio, vad_filter=True)[0]
            except Exception:  # noqa: BLE001  听不到人声时，有的版本会在这里出错
                lang = None
            lines = _lines(model, audio, lang, hint) if lang else []
        except Exception as e:  # noqa: BLE001  模型下载、内存不够……
            raise TranscriptError(f"Couldn't transcribe {rel}: {type(e).__name__}: {str(e)[:300]}") from None
        finally:
            model = None
            machine.give_back_memory()  # 模型占的内存马上还给系统（插件进程一直开着，不还就一直占着）
    result = {"version": VERSION, "file": rel, "size": st.st_size, "mtime": st.st_mtime, "model": MODEL,
              "language": lang, "hint": hint, "duration": round(len(audio) / 16000, 2), "lines": lines}
    _save(workdir, rel, result)
    return result


def _lines(model, audio, lang: str, hint: str | None) -> list[dict]:
    prompt = " ".join(x for x in (_ZH_PROMPT if lang == "zh" else "", hint or "") if x) or None
    segments, _ = model.transcribe(
        audio, language=lang, beam_size=1, word_timestamps=True, vad_filter=True,  # beam 1：快一倍，也不比 5 差
        condition_on_previous_text=False, hallucination_silence_threshold=2.0, initial_prompt=prompt)
    cjk = lang in ("zh", "yue", "ja")

    def tidy(s: str) -> str:  # 中文：半角标点换成全角，句子之间不留空格
        s = s.strip()
        if cjk:
            s = re.sub(f"(?<=[{_CJK}])([,?!;:])", lambda m: _HALF[m.group(1)], s)
            s = re.sub(f"(?<=[{_CJK}{re.escape(_PUNCT)}])\\s+(?=[{_CJK}])", "", s)
        return s

    lines = []
    for seg in segments:
        text = tidy(seg.text)
        # 没人说话却「听出」了字（Whisper 的老毛病）：模型自己也没把握的就不要
        if not text or (seg.no_speech_prob > 0.6 and seg.avg_logprob < -1.0):
            continue
        words = [[round(float(w.start), 2), round(float(w.end), 2), tidy(w.word)] for w in seg.words or []]
        lines.append({"start": round(float(seg.start), 2), "end": round(float(seg.end), 2), "text": text,
                      "words": [w for w in words if w[2]]})
    return lines


def _model(WhisperModel):
    """模型：先用本地缓存（不联网）；还没下载过才下载。"""
    kw = {"device": "cpu", "compute_type": "int8", "cpu_threads": machine.profile().get("threads") or 1}
    try:
        return WhisperModel(MODEL, local_files_only=True, **kw)
    except Exception:  # noqa: BLE001  本地还没有
        return WhisperModel(MODEL, **kw)


def _decode(rel: str, path: Path):
    """声音解成 Whisper 要的样子：16 kHz 单声道 float32。用 ffmpeg（低优先级），不用 faster-whisper 自带的
    decode_audio（它跟新版 PyAV 对不上）。"""
    import numpy as np

    r = machine.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-map", "0:a:0", "-ac", "1", "-ar", "16000",
                     "-f", "s16le", "-"], capture_output=True)
    if r.returncode != 0:
        err = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise TranscriptError(f"Couldn't read the sound of {rel}: {err[-1][:200] if err else 'ffmpeg failed'}")
    if len(r.stdout) < 3200:  # 不到 0.1 秒
        raise TranscriptError(f"{rel} has no sound.")
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0


def _save(workdir, rel: str, t: dict) -> None:
    out = transcript_file(workdir, rel)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(f".{out.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(tmp, out)


def fix(workdir, rel: str, path: Path, replace: dict | None = None, script: str | None = None) -> tuple[dict, int]:
    """把听错的字词改对：{"错的": "对的", …}，改在转写结果里（再转一次就没了）。每个字的时间跟着走：
    没动的字时间不变，换上的字平分被换掉的那几个字的时间。返回 (结果, 改了几处)。
    script：念的原文（比如照稿子配的音）。先按原文对齐：每句的字和标点都换成原文里对应的那一段，时间照旧；
    再做 replace。原文可以只是录音的一部分；对不上（短的那边一半以上的字不一样）就报错，什么都不改。"""
    t = load(workdir, rel, path)
    if not t:
        raise TranscriptError(f"{rel} has no transcript yet: call transcribe first.")
    count = _align(t, script) if str(script or "").strip() else 0
    pairs = [(str(a), str(b)) for a, b in (replace or {}).items() if str(a) and str(a) != str(b)]
    for line in t.get("lines") or []:
        chars = _chars(line.get("words") or [])
        old = new = "".join(c for c, _, _ in chars)
        for a, b in pairs:
            count += new.count(a)
            new = new.replace(a, b)
        if new != old:
            line["words"] = _retime(chars, new)
            line["text"] = join_words([w[2] for w in line["words"]])
    if count:
        _save(workdir, rel, t)
    return t, count


_CORE = re.compile(r"[^\W_]", re.UNICODE)  # 对齐时只比字母、数字、汉字（标点、空格不算）


def _align(t: dict, script: str) -> int:
    """按原文对齐（见 fix）：转写和原文都只取字母、数字、汉字来比；每句换成原文里从它第一个字起、到下一句第一个字
    之前的那一段（中间漏听的字、标点都归前一句），最后一句到它最后一个字后面的标点为止。返回改了几句。"""
    lines = t.get("lines") or []
    chars = [_chars(line.get("words") or []) for line in lines]
    tc = [(i, k) for i, cs in enumerate(chars) for k, (c, _, _) in enumerate(cs) if _CORE.match(c)]
    sc = [m.start() for m in _CORE.finditer(script)]
    if not tc or not sc:
        return 0
    a = "".join(chars[i][k][0] for i, k in tc).lower()
    b = "".join(script[j] for j in sc).lower()
    where: dict[int, int] = {}  # 转写里第几个字 -> 原文里第几个字
    same = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op == "equal":
            same += i2 - i1
        if op in ("equal", "replace"):
            for n in range(i1, i2):
                where[n] = j1 + min(j2 - j1 - 1, (n - i1) * (j2 - j1) // (i2 - i1))
    if same < min(len(a), len(b)) * 0.5:  # 原文可以只是这条录音的一部分（或者反过来），但对上的字要过半
        raise TranscriptError(f"The script doesn't match this transcript (only {same} of {min(len(a), len(b))} "
                              "characters are the same): give the text that was actually spoken in this file. "
                              "Nothing was changed.")
    first: dict[int, int] = {}  # 每句第一个、最后一个对上的字在原文里的位置
    last: dict[int, int] = {}
    ks: dict[int, list[int]] = {}  # 每句的字（字母、数字、汉字）在这句里的位置，和其中对上了的
    hit: dict[int, list[int]] = {}
    for n, (i, k) in enumerate(tc):
        ks.setdefault(i, []).append(k)
        if n in where:
            first.setdefault(i, sc[where[n]])
            last[i] = sc[where[n]]
            hit.setdefault(i, []).append(k)
    order = sorted(first)
    count = 0
    for x, i in enumerate(order):
        start = first[i]
        if x + 1 < len(order):
            end = first[order[x + 1]]
        else:
            end = last[i] + 1
            while end < len(script) and not _CORE.match(script[end]) and not script[end].isspace():
                end += 1
        new = " ".join(script[start:end].split())
        old = "".join(c for c, _, _ in chars[i])
        # 原文从一句话中间才开始、或者在一句话中间就完了：这句里原文外面的部分照转写的留着
        if x == 0 and hit[i][0] != ks[i][0] and _CORE.search(head := old[:hit[i][0]]):
            new = head.strip() + new
        if x == len(order) - 1 and hit[i][-1] != ks[i][-1] and _CORE.search(tail := old[hit[i][-1] + 1:]):
            new = new + tail.rstrip()
        if new and new != old:
            lines[i]["words"] = _retime(chars[i], new)
            lines[i]["text"] = join_words([w[2] for w in lines[i]["words"]])
            count += 1
    return count


def _chars(words: list) -> list[tuple[str, float, float]]:
    """一句里每个字的时间（一个词的几个字平分这个词的时间）；词之间按 join_words 补的空格也算一个字。"""
    out: list[tuple[str, float, float]] = []
    text = ""
    for s, e, w in words:
        if _space(text, w):
            out.append((" ", s, s))
            text += " "
        out += [(ch, s + (e - s) * i / len(w), s + (e - s) * (i + 1) / len(w)) for i, ch in enumerate(w)]
        text += w
    return out


def _retime(chars: list[tuple[str, float, float]], new: str) -> list[list]:
    """改过的一句重新拆成词、配上时间（见 fix）。"""
    old = "".join(c for c, _, _ in chars)
    times: list[tuple[float, float]] = []
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if op == "equal":
            times += [(chars[k][1], chars[k][2]) for k in range(i1, i2)]
        elif op in ("replace", "insert"):
            a = chars[i1][1] if i1 < len(chars) else chars[-1][2]
            b = chars[i2 - 1][2] if i2 > i1 else a
            times += [(a + (b - a) * k / (j2 - j1), a + (b - a) * (k + 1) / (j2 - j1)) for k in range(j2 - j1)]
    # 中日韩文字一个字一个词（后面的标点跟着它），其他文字按空格分
    return [[round(times[m.start()][0], 2), round(times[m.end() - 1][1], 2), m.group()]
            for m in re.finditer(f"[{_CJK}][{re.escape(_PUNCT)}]*|[^\\s{_CJK}]+", new)]


def summary(workdir, t: dict) -> str:
    """给智能体看的：一句一行，带开始、结束时间（素材里的秒数）；逐词时间在文件里。"""
    rel = t.get("file") or ""
    if not t.get("lines"):
        return f"No speech found in {rel}."
    path = transcript_file(workdir, rel).relative_to(workdir).as_posix()
    head = (f"{rel}: language {t.get('language')}, {t.get('duration', 0):g}s, {len(t['lines'])} lines "
            f"(seconds in the file; word times in {path}).")
    return head + "\n" + "\n".join(f"[{x['start']:.2f}–{x['end']:.2f}] {x['text']}" for x in t["lines"])
