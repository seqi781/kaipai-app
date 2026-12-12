"""对话记录：每段对话一个文件 .lev/sessions/<id>.jsonl，命令行和网页都写，画布按它展示做片过程。

一段对话 = 智能体从启动（或 /new、换服务商、换语言）到下一次重开。第一轮结束时才建文件，没说过话不留文件。
每行一个 JSON：
    {"type": "session", "format": "lev.session@1", "id", "created", "lang"}          第一行
    {"type": "turn", "n", "started", "ended", "request",                            每轮一行，这轮结束时写
     "items": [{"kind": "text", "text"} | {"kind": "tool", "name", "call", "result": [行], "error": bool,
                                           "media"?: ["media/b.png"]}             media: 这次调用做出来的素材
               | {"kind": "user", "text", "note"?: true}],                           这轮进行中用户插的话
                                                       （note: 不是用户说的，是开拍自己插的，比如后台任务结束了）
     "made": {"cuts": ["v3"], "outputs": ["output/a.mp4"], "media": ["media/b.png"]},  这轮新出现的东西
     "status": "done" | "stopped" | "error", "error"?: "…", "cost_usd"?: 0.01,
     "note"?: true}                                    这一轮是开拍自己开的（request 是它的消息，比如后台任务结束了）

只追加，旧行不改。读的时候不认识的行（以后的新类型）跳过，坏行也跳过。
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from .display import _unwrap, format_call, format_error, format_result

FORMAT = "lev.session@1"
MAX_RESULT_LINES = 6
MAX_TEXT = 20000
# what the conversation shows of the material a tool made
SHOWN = {".jpg", ".jpeg", ".png", ".webp", ".gif", ".bmp", ".mp4", ".mov", ".m4v", ".webm", ".mkv",
         ".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"}


def sessions_dir(workdir) -> Path:
    return Path(workdir) / ".lev" / "sessions"


def _now() -> str:
    return datetime.now().astimezone().isoformat(timespec="seconds")


def _files(folder: Path) -> dict[str, float]:
    """文件夹里的文件（相对项目的路径 → 修改时间），不进子文件夹、不算隐藏文件。"""
    if not folder.is_dir():
        return {}
    return {f"{folder.name}/{p.name}": p.stat().st_mtime for p in folder.iterdir()
            if p.is_file() and not p.name.startswith(".")}


def _snapshot(workdir: Path) -> dict:
    tl = workdir / ".lev" / "timelines"
    return {"cuts": {p.stem for p in tl.glob("v*.json")} if tl.is_dir() else set(),
            "outputs": _files(workdir / "output"), "media": _files(workdir / "media")}


def _collected(text: str) -> set[str]:
    """Files a plugin's wait tool hands over (the answer of lev/jobs.py: {"jobs": [{"results": [{"path"}]}]}). They may
    have been made between two turns, so they don't look new in this one."""
    if '"jobs"' not in text:
        return set()
    v = _unwrap(text)
    jobs = v.get("jobs") if isinstance(v, dict) else None
    return {r["path"] for j in (jobs if isinstance(jobs, list) else []) if isinstance(j, dict)
            for r in j.get("results") or [] if isinstance(r, dict) and isinstance(r.get("path"), str)}


def _made(before: dict, after: dict) -> dict:
    """这轮新出现的剪辑版本、成片（新的或被重新导出的）、素材（比如生成的图）。"""
    cuts = sorted(after["cuts"] - before["cuts"], key=lambda v: int(v[1:]) if v[1:].isdigit() else 0)
    changed = lambda k: sorted(p for p, t in after[k].items() if before[k].get(p) != t)  # noqa: E731
    return {"cuts": cuts, "outputs": changed("outputs"), "media": changed("media")}


class Turn:
    """一轮：把核心的事件攒起来，结束时写成一行。"""

    def __init__(self, recorder: "Recorder", request: str, note: bool = False):
        self.recorder = recorder
        self.request = request
        self.note = note  # 开拍 started this turn itself (request: its message), not the user
        self.started = _now()
        self.items: list[dict] = []
        self.calls: dict[str, tuple[str, dict]] = {}
        self.text: dict | None = None  # 正在流式输出的那段话
        self.error = ""
        self.cost = None
        self.before = _snapshot(recorder.workdir)
        self.media: dict[str, float] = {}  # material shown under the call that made it (path -> mtime)
        self.rest: list[str] = []  # after finish(): new material no call could be found for
        self.closed = False
        self.stopped = False  # the user stopped it (agent.interrupt())

    def event(self, ev) -> list[str]:
        """Keep one of the core's events. Returns the material this tool call made (["media/b.png"]), to show right
        there; [] for every other event."""
        k = ev.kind
        if k == "text_start":
            self.text = {"kind": "text", "text": ""}
            self.items.append(self.text)
        elif k == "text_delta":
            if self.text is None:
                self.text = {"kind": "text", "text": ""}
                self.items.append(self.text)
            if len(self.text["text"]) < MAX_TEXT:
                self.text["text"] += ev.text
        elif k == "text_end":
            self.text = None
        elif k == "text":
            self.items.append({"kind": "text", "text": ev.text[:MAX_TEXT]})
        elif k == "tool_call":
            self.calls[ev.data.get("id", "")] = (ev.text, ev.data.get("input") or {})
        elif k == "tool_result":
            name, args = self.calls.pop(ev.data.get("id", ""), (ev.data.get("name", ""), {}))
            made = self._new_media(args, ev.text or "")
            self._tool(name, args, ev.text or "", bool(ev.data.get("is_error")), made)
            return made
        elif k in ("steer", "note"):
            self.text = None
            self.items.append({"kind": "user", "text": ev.text[:MAX_TEXT], **({"note": True} if k == "note" else {})})
        elif k == "error":
            self.error = ev.text
        elif k == "done":
            self.stopped = self.stopped or bool(ev.data.get("stopped"))
            if ev.data.get("cost_usd") is not None:
                self.cost = ev.data["cost_usd"]
        return []

    def _new_media(self, args: dict, result: str) -> list[str]:
        """The material a call made, whichever tool it was: files in media/ that are new (or made again) since the turn
        began, and that the call or its result names."""
        said = result + "\n" + json.dumps(args, ensure_ascii=False, default=str)
        if "media/" not in said:
            return []
        try:
            now = _files(self.recorder.workdir / "media")
        except OSError:
            return []
        got = _collected(result)
        made = [p for p, t in now.items() if p in said and Path(p).suffix.lower() in SHOWN and self.media.get(p) != t
                and (p in got or self.before["media"].get(p) != t)]
        made.sort(key=lambda p: (said.find(p), p))  # in the order the result lists them
        self.media.update({p: now[p] for p in made})
        return made

    def _tool(self, name: str, args: dict, result: str, is_error: bool, media: list[str] | None = None) -> None:
        if is_error:
            lines = format_error(result)
        else:
            try:
                lines = format_result(name, result) if result else []
            except Exception:
                lines = []
        self.items.append({"kind": "tool", "name": name, "call": format_call(name, args),
                           "result": [l[:300] for l in lines[:MAX_RESULT_LINES]], "error": is_error,
                           **({"media": media} if media else {})})

    def finish(self, stopped: bool = False, error: str = "") -> None:
        """写这一轮。停下的、出错的也写（已经做了的事要留着）。只写一次。"""
        if self.closed:
            return
        self.closed = True
        for name, args in self.calls.values():  # 没等到结果的调用
            self._tool(name, args, "", False)
        error = error or self.error
        stopped = stopped or self.stopped
        made = _made(self.before, _snapshot(self.recorder.workdir))
        made["media"] = sorted({*made["media"], *self.media})
        self.rest = [p for p in made["media"] if p not in self.media and Path(p).suffix.lower() in SHOWN]
        line = {"type": "turn", "started": self.started, "ended": _now(), "request": self.request,
                "items": [i for i in self.items if i["kind"] != "text" or i["text"].strip()],
                "made": made,
                "status": "stopped" if stopped else "error" if error else "done"}
        if error:
            line["error"] = error[:2000]
        if self.cost is not None:
            line["cost_usd"] = self.cost
        if self.note:
            line["note"] = True
        try:
            self.recorder._write(line)
        except OSError:
            pass  # 记不下来也不能耽误干活


class Recorder:
    """一段对话的记录。用法：turn = rec.turn(request); 每个事件 turn.event(ev); 最后 turn.finish()。"""

    def __init__(self, workdir, lang: str = "en", meta: dict | None = None):
        self.workdir = Path(workdir)
        self.lang = lang
        self.meta = meta or {}  # e.g. a background task's {"task", "title", "by"}: who this agent works for
        self.id = ""
        self.n = 0
        self.created = _now()

    def turn(self, request: str, note: bool = False) -> Turn:
        return Turn(self, request, note)

    def _write(self, line: dict) -> None:
        d = sessions_dir(self.workdir)
        d.mkdir(parents=True, exist_ok=True)
        if not self.id:  # 第一轮结束才建文件；同一秒开了两段就加后缀
            base = datetime.now().strftime("%Y%m%d-%H%M%S")
            if self.meta.get("task"):  # several agents can end a turn in the same second in one project
                base += "-" + str(self.meta["task"])[-4:]
            sid, i = base, 1
            while (d / f"{sid}.jsonl").exists():
                i += 1
                sid = f"{base}-{i}"
            self.id = sid
            self._append({"type": "session", "format": FORMAT, "id": sid, "created": self.created, "lang": self.lang,
                          **{k: v for k, v in self.meta.items() if k not in ("type", "format", "id")}})
        self.n += 1
        self._append({**line, "n": self.n})

    def _append(self, line: dict) -> None:
        with open(sessions_dir(self.workdir) / f"{self.id}.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(line, ensure_ascii=False) + "\n")


def load(workdir, sid: str) -> dict | None:
    """一段对话：{"id", "created", "lang", "turns": [...]}；没有这个文件返回 None。"""
    if not sid or "/" in sid or sid.startswith("."):
        return None
    path = sessions_dir(workdir) / f"{sid}.jsonl"
    if not path.is_file():
        return None
    out = {"id": sid, "created": None, "lang": None, "turns": []}
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            line = json.loads(raw)
        except ValueError:
            continue  # 写到一半断掉的行
        if not isinstance(line, dict):
            continue
        if line.get("type") == "session":
            out["created"], out["lang"] = line.get("created"), line.get("lang")
            for k in ("task", "title", "by"):  # a background agent's conversation: whose task it is
                if line.get(k):
                    out[k] = line[k]
        elif line.get("type") == "turn":
            out["turns"].append(line)
    return out


def load_all(workdir) -> list[dict]:
    """项目里所有对话（带每一轮），旧的在前；没有轮的不算。"""
    d = sessions_dir(workdir)
    out = [load(workdir, p.stem) for p in sorted(d.glob("*.jsonl"))] if d.is_dir() else []
    return [s for s in out if s and s["turns"]]


def list_sessions(workdir) -> list[dict]:
    """项目里所有对话，旧的在前：id、created、turns（轮数）、first（第一句话）、last（最后一轮结束时间）。"""
    d = sessions_dir(workdir)
    out = []
    for p in sorted(d.glob("*.jsonl")) if d.is_dir() else []:
        s = load(workdir, p.stem)
        if not s or not s["turns"]:
            continue
        out.append({"id": s["id"], "created": s["created"], "turns": len(s["turns"]),
                    "first": s["turns"][0].get("request", "")[:200], "last": s["turns"][-1].get("ended")})
    return out
