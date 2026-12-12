"""A spending allowance on shared model keys: LEV_TRIAL_USD (set by the hosted gateway, lev hosted serve --trial).

On a hosted 开拍 the server's owner can put shared keys in the environment (LEV_<PROVIDER>_API_KEY, providers.py), so
a new user can make a video before having a key of their own. This is how much each user may spend on them: what
every agent run and side call (naming a project, looking at media) costs on a shared key is added up in
<LEV_HOME>/allowance.json, and once it reaches the allowance, runs on a shared key end at once with a message: enter
your own key, or run 开拍 on your own computer. Spending on the user's own keys is never counted or stopped.

Both cores go through it (create_agent wraps the agent), and so do workflows, background tasks and the command line.
It is checked before a run, not during one: the run that crosses the line finishes, the next one is refused. The
file is the user's own, so it bounds honest use, not a determined user: the key itself should be a sub-key with a
total limit. 0 or unset: no allowance, shared keys are used freely. A cost the core doesn't know (core B without a
price) counts as nothing.
"""

import json
import os
import threading
from pathlib import Path

GITHUB = "https://github.com/seqi781/kaipai-app"
VERSION = 1
_lock = threading.Lock()


class AllowanceError(Exception):
    pass


def limit() -> float:
    try:
        return max(0.0, float(os.environ.get("LEV_TRIAL_USD") or 0))
    except ValueError:
        return 0.0


def _file() -> Path:
    from ..projects import LEV_HOME

    return LEV_HOME / "allowance.json"


def spent() -> float:
    try:
        return max(0.0, float(json.loads(_file().read_text(encoding="utf-8")).get("spent_usd") or 0))
    except (OSError, ValueError, AttributeError):
        return 0.0


def shared(provider: str | None = None) -> bool:
    """Is this provider (default: the selected one) running on the server's shared key?"""
    from . import providers

    try:
        data = providers._load()  # noqa: SLF001
        p = providers._merged(data, provider or providers.current()["provider"])  # noqa: SLF001
    except Exception:  # noqa: BLE001
        return False
    return bool(p and p.get("shared_key"))


def charge(provider: str | None, usd) -> None:
    """Count what a run or side call cost, when it ran on a shared key."""
    if not usd or usd <= 0 or not limit() or not shared(provider):
        return
    with _lock:
        f = _file()
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                data = {}
        except (OSError, ValueError):
            data = {}
        if int(data.get("version") or 0) > VERSION:  # written by a newer 开拍: leave it alone
            return
        data.update(version=VERSION, spent_usd=round(float(data.get("spent_usd") or 0) + float(usd), 6))
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp = f.with_suffix(".tmp")
            tmp.write_text(json.dumps(data), encoding="utf-8")
            tmp.replace(f)
        except OSError:
            pass


def used_up(provider: str | None = None) -> bool:
    return bool(limit()) and shared(provider) and spent() >= limit()


def message(lang: str = "en") -> str:
    if lang == "zh":
        return (f"试用额度用完了（已用 ${spent():.2f}，额度 ${limit():.2f}）。接着用有两个办法：在左下角「设置」的"
                f"「环境和模型」里填你自己的模型 Key；或者在自己电脑上免费运行开拍（开源）：{GITHUB}")
    return (f"Your trial allowance is used up (${spent():.2f} of ${limit():.2f}). Two ways to go on: enter a model "
            f"key of your own under Settings → Setup and models, or run 开拍 on your own computer for free "
            f"(it's open source): {GITHUB}")


def check(lang: str = "en", provider: str | None = None) -> None:
    if used_up(provider):
        raise AllowanceError(message(lang))


def status() -> dict:
    """{limit_usd, spent_usd, shared}: limit_usd 0 when there is no allowance; shared: the selected provider is on a
    shared key right now (so the allowance is what it is spending)."""
    cap = limit()
    return {"limit_usd": cap, "spent_usd": round(spent(), 4) if cap else 0, "shared": bool(cap) and shared()}


class Metered:
    """An agent whose runs count against the allowance (everything else goes straight to the agent)."""

    def __init__(self, agent, provider: str, lang: str):
        self._agent, self._provider, self._lang = agent, provider, lang

    def __getattr__(self, name):
        return getattr(self._agent, name)

    async def run(self, request: str):
        from . import Event

        if used_up(self._provider):
            yield Event("error", message(self._lang), {"subtype": "allowance_used_up", "cost_usd": 0})
            return
        async for ev in self._agent.run(request):
            if ev.kind in ("done", "error"):
                charge(self._provider, ev.data.get("cost_usd"))
            yield ev
