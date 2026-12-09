"""工作流定时跑：每天到点自动排一次运行（lev/workflows.py），比如自媒体账号每天 3 条。

存在 ~/lev/schedules.json（version 1，旧版本的开拍不认识这个文件，也不会动它）：
    {"version": 1, "schedules": [{"id": "s3f2a", "workflow": "故事短视频", "inputs": {"题材": "聊斋"},
      "times": ["08:00", "12:00", "16:00"], "tz": "Asia/Shanghai", "review": true, "created": "…",
      "done": {"08:00": "2026-12-10"}, "last": {"at": "…", "run": "…"} | {"at": "…", "error": "…"}}]}
到点检查（tick）：开拍的网页服务开着就每分钟查一次（loop）；不开网页服务的，让系统定时跑 `lev schedule tick`。
到点后 3 小时内、今天这个时刻还没排过，就排一次（关机错过更久的不补）。检查时拿着文件锁，不会排两次。
没给的文字输入由每次运行自己挑；它能看到这个工作流最近做过什么（workflows._recent），不会重复。"""

import json
import os
import re
import secrets
import sys
import time
from datetime import date, datetime, timedelta
from pathlib import Path

from . import locks, workflows
from .projects import LEV_HOME

FILE = LEV_HOME / "schedules.json"
LOCK = LEV_HOME / "schedules.lock"
VERSION = 1
GRACE = timedelta(hours=3)  # 到点后多久之内还补排（服务重启、更新时错过的几分钟）
MAX_TIMES = 24  # 一个定时一天最多跑几次


class ScheduleError(ValueError):
    pass


def _zone(tz: str | None):
    """时区：IANA 名字（Asia/Shanghai），没给就用这台电脑的。"""
    if not tz:
        return datetime.now().astimezone().tzinfo
    try:
        from zoneinfo import ZoneInfo

        return ZoneInfo(str(tz))
    except Exception:  # noqa: BLE001  ZoneInfoNotFoundError, or no tz database (Windows without tzdata)
        raise ScheduleError(f"Unknown timezone {tz!r}: use a name like Asia/Shanghai or America/New_York.") from None


def _read() -> dict:
    try:
        d = json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"version": VERSION, "schedules": []}
    return d if isinstance(d, dict) and isinstance(d.get("schedules"), list) else {"version": VERSION, "schedules": []}


def _write(d: dict) -> None:
    if int(d.get("version") or 1) > VERSION:
        raise ScheduleError("The schedules were saved by a newer version of 开拍; update 开拍 before changing them.")
    FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = FILE.with_name(FILE.name + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    os.replace(tmp, FILE)


def _locked():
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    f = open(LOCK, "a+")
    locks.lock(f)
    return f


def _times(times) -> list[str]:
    if isinstance(times, str):
        times = re.split(r"[,，\s]+", times)
    out = set()
    for t in times or []:
        m = re.fullmatch(r"(\d{1,2})[:：](\d{2})", str(t).strip())
        if not m or int(m[1]) > 23 or int(m[2]) > 59:
            raise ScheduleError(f"times: {t!r} isn't a time of day like 08:00 or 19:30.")
        out.add(f"{int(m[1]):02d}:{m[2]}")
    if not out:
        raise ScheduleError("times: at least one, like [\"08:00\", \"12:00\", \"16:00\"].")
    if len(out) > MAX_TIMES:
        raise ScheduleError(f"times: at most {MAX_TIMES} a day.")
    return sorted(out)


def schedules() -> list[dict]:
    return [s for s in _read()["schedules"] if isinstance(s, dict) and s.get("id")]


def add(workflow: str, times, inputs: dict | None = None, tz: str | None = None, review: bool = False) -> dict:
    """新加一个定时（同一个工作流、同样的输入已经有了，就换掉它的时刻、时区和复盘）。"""
    wf = workflows.load(workflow)
    inputs = {k: v for k, v in (inputs or {}).items() if v not in (None, "", [])}
    workflows.resolve_inputs(wf, inputs, Path.cwd())  # checks names, required ones, files
    times = _times(times)
    _zone(tz)
    with _locked():
        d = _read()
        old = next((s for s in d["schedules"] if s.get("workflow") == wf["name"] and s.get("inputs") == inputs), None)
        s = old or {"id": "s" + secrets.token_hex(2), "workflow": wf["name"], "inputs": inputs,
                    "created": datetime.now().isoformat(timespec="seconds"), "done": {}}
        s.update(times=times, tz=tz or None, review=bool(review))
        now = datetime.now(_zone(tz))
        for t in times:  # 今天已经过了的时刻不补（不然一加上就把今天过了的几次全排上）
            if _slot(now, t) <= now:
                s["done"].setdefault(t, now.date().isoformat())
        if not old:
            d["schedules"].append(s)
        _write(d)
    return s


def remove(sid: str) -> dict:
    with _locked():
        d = _read()
        s = next((x for x in d["schedules"] if x.get("id") == sid), None)
        if not s:
            raise ScheduleError(f"No schedule {sid!r}" + (f" (there are: {', '.join(x['id'] for x in schedules())})."
                                                          if schedules() else "."))
        d["schedules"].remove(s)
        _write(d)
    return s


def _slot(now: datetime, t: str, day: date | None = None) -> datetime:
    h, m = map(int, t.split(":"))
    day = day or now.date()
    return now.replace(year=day.year, month=day.month, day=day.day, hour=h, minute=m, second=0, microsecond=0)


def next_run(s: dict, now: datetime | None = None) -> datetime | None:
    try:
        now = now or datetime.now(_zone(s.get("tz")))
    except ScheduleError:
        return None
    for day in (now.date(), now.date() + timedelta(days=1)):
        for t in s.get("times") or []:
            at = _slot(now, t, day)
            if at > now and (s.get("done") or {}).get(t) != day.isoformat():
                return at
    return None


def tick(now: datetime | None = None, log=None) -> list[dict]:
    """排上到点的运行，返回排上的运行记录。网页服务每分钟调一次；lev schedule tick 也是它。"""
    log = log or (lambda s: print(s, file=sys.stderr, flush=True))
    started = []
    with _locked():
        d = _read()
        if int(d.get("version") or 1) > VERSION:
            return []
        changed = False
        for s in d["schedules"]:
            try:
                zone = _zone(s.get("tz"))
                here = (now or datetime.now(zone)).astimezone(zone)
            except ScheduleError as e:
                s["last"] = {"at": datetime.now().isoformat(timespec="seconds"), "error": str(e)}
                continue
            done = s.setdefault("done", {})
            for t in s.get("times") or []:
                at = _slot(here, t)
                if not (at <= here < at + GRACE) or done.get(t) == here.date().isoformat():
                    continue
                done[t] = here.date().isoformat()  # 排不上也算这一次（不每分钟重试）
                changed = True
                try:
                    rec = workflows.queue(s["workflow"], s.get("inputs") or {}, Path.cwd(), review=bool(s.get("review")))
                    rec["schedule"] = s["id"]
                    workflows._write(workflows._run_file(rec["id"]), rec)
                    workflows.start(rec)
                    s["last"] = {"at": datetime.now().isoformat(timespec="seconds"), "run": rec["id"]}
                    started.append(rec)
                    log(f"Schedule {s['id']} ({s['workflow']} at {t}): started run {rec['id']}")
                except workflows.WorkflowError as e:
                    s["last"] = {"at": datetime.now().isoformat(timespec="seconds"), "error": str(e)[:500]}
                    log(f"Schedule {s['id']} ({s['workflow']} at {t}): couldn't start: {e}")
        if changed:
            _write(d)
    return started


def loop() -> None:
    """网页服务里跑：每分钟查一次（出错只记下来，接着查）。"""
    while True:
        try:
            if FILE.exists():
                tick()
        except Exception as e:  # noqa: BLE001
            print(f"schedules: {type(e).__name__}: {e}", file=sys.stderr, flush=True)
        time.sleep(60 - datetime.now().second % 60 or 60)


def describe(s: dict) -> str:
    tz = s.get("tz") or "this computer's time"
    nxt = next_run(s)
    line = (f"{s['id']} · {s['workflow']} · every day at {', '.join(s.get('times') or [])} ({tz})"
            + (" · reviewed after each run" if s.get("review") else "")
            + (" · inputs: " + ", ".join(f"{k}={v}" for k, v in s["inputs"].items()) if s.get("inputs") else "")
            + (f" · next: {nxt:%m-%d %H:%M}" if nxt else ""))
    last = s.get("last") or {}
    if last.get("run"):
        line += f" · last run: {last['run']}"
    elif last.get("error"):
        line += f" · last time it couldn't start: {last['error'][:200]}"
    return line
