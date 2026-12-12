"""Providers and models: which service and which model the agent uses (the kernel side of switching).

A provider is one service the agent can talk to:
    type "claude":  the Claude Agent SDK (core A); models are SDK names (opus / sonnet / haiku or full ids)
    type "openai":  any OpenAI-compatible endpoint through LiteLLM (core B): Bailian, DeepSeek, OpenAI, ...
Built-in presets give the address and suggested models; the user adds a key. Users can add their own
OpenAI-compatible providers too.

Stored in ~/lev/llm.json (private, mode 600, never in the repo):
    {"version": 2, "provider": "bailian", "model": "qwen4-max",
     "providers": {"bailian": {"api_key": "...", "models": [...]}, "my-proxy": {"type": "openai", ...}}}
Only what differs from the presets is stored. Version 1 files ({core, model, base_url, api_key}) are
read and upgraded. A file from a newer 开拍 (version > 2) is read as far as possible, never rewritten.

Environment overrides for one run: LEV_PROVIDER, LEV_MODEL.
Keys from the environment (a server's shared keys, e.g. hosted 开拍): LEV_<PROVIDER>_API_KEY (LEV_OPENROUTER_API_KEY,
LEV_CLAUDE_API_KEY …) is used when the user hasn't given that provider a key of their own.
Claude: with a key (and optionally an Anthropic-compatible address) core A uses it; without, the SDK's own login or
ANTHROPIC_API_KEY. On hosted 开拍 there is no login, so Claude needs a key.
API keys never leave this module except to the provider itself: listings show them masked.
"""

import json
import os
import re
import urllib.error
import urllib.request

from ..projects import LEV_HOME

CONFIG = LEV_HOME / "llm.json"
VERSION = 2

# Built-in providers. name: {zh, en}. models: [{id, vision?, context?, price?}] (vision defaults to True;
# price: [in, out] $ per million tokens, else LiteLLM's price list, see litellm_loop.price).
PRESETS: dict[str, dict] = {
    "claude": {
        "type": "claude", "name": {"zh": "Claude", "en": "Claude"},
        "models": [{"id": "opus"}, {"id": "sonnet"}, {"id": "haiku"}],
    },
    "bailian": {
        "type": "openai", "name": {"zh": "阿里云百炼", "en": "Alibaba Cloud Bailian"},
        "base_url": "https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
        "models": [{"id": "qwen4-max"}, {"id": "qwen3.8-max"}, {"id": "qwen3.7-plus"}, {"id": "qwen3.8-flash"},
                   {"id": "glm-5.4"}, {"id": "deepseek-v4-pro", "vision": False}],
    },
    "deepseek": {
        "type": "openai", "name": {"zh": "DeepSeek", "en": "DeepSeek"},
        "base_url": "https://api.deepseek.com/v1",
        "models": [{"id": "deepseek-chat", "vision": False}, {"id": "deepseek-reasoner", "vision": False}],
    },
    "openai": {
        "type": "openai", "name": {"zh": "OpenAI", "en": "OpenAI"},
        "base_url": "https://api.openai.com/v1", "models": [],
    },
    "openrouter": {
        "type": "openai", "name": {"zh": "OpenRouter", "en": "OpenRouter"},
        "base_url": "https://openrouter.ai/api/v1", "models": [],
    },
}
DEFAULT = {"provider": "claude", "model": ""}  # "" = the provider's default model (Claude: the SDK's)
CONTEXT = 128000


class ProviderError(ValueError):
    pass


# ---------- storage ----------

def _load() -> dict:
    try:
        raw = json.loads(CONFIG.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = {}
    if raw.get("version", 1) >= VERSION:
        return raw
    # version 1 (step 36): {core, model "openai/<id>", base_url, api_key, context, vision}
    old_model = str(raw.get("model") or "").split("/", 1)[-1]
    data = {"version": VERSION, **DEFAULT, "providers": {}}
    if raw.get("api_key") or raw.get("base_url"):
        p = {"api_key": raw.get("api_key", "")}
        if raw.get("base_url") and raw["base_url"] != PRESETS["bailian"]["base_url"]:
            p["base_url"] = raw["base_url"]
        data["providers"]["bailian"] = p
    if raw.get("core") == "litellm":
        data.update(provider="bailian", model=old_model)
    elif old_model and "bailian" in data["providers"]:
        data["providers"]["bailian"]["last_model"] = old_model
    return data


def _save(data: dict) -> None:
    try:
        on_disk = json.loads(CONFIG.read_text(encoding="utf-8")).get("version", 1)
    except (OSError, ValueError):
        on_disk = 1
    if on_disk > VERSION:
        raise ProviderError("~/lev/llm.json was written by a newer 开拍; update 开拍 to change it.")
    CONFIG.parent.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps({**data, "version": VERSION}, ensure_ascii=False, indent=2), encoding="utf-8")
    os.chmod(tmp, 0o600)
    tmp.replace(CONFIG)


# ---------- reading ----------

def _merged(data: dict, pid: str) -> dict | None:
    """A provider's full settings: the preset (if any) with the user's changes on top."""
    user = (data.get("providers") or {}).get(pid)
    preset = PRESETS.get(pid)
    if preset is None and user is None:
        return None
    p = {**(preset or {}), **(user or {})}
    p["id"] = pid
    p.setdefault("type", "openai")
    p.setdefault("name", {"zh": pid, "en": pid})
    if isinstance(p["name"], str):
        p["name"] = {"zh": p["name"], "en": p["name"]}
    p["models"] = [m if isinstance(m, dict) else {"id": str(m)} for m in p.get("models") or []]
    if not p.get("api_key") and _env_key(pid):
        p["api_key"], p["shared_key"] = _env_key(pid), True
    return p


def _env_key(pid: str) -> str:
    return os.environ.get(f"LEV_{re.sub(r'[^A-Z0-9]', '_', pid.upper())}_API_KEY", "").strip()


def _mask(key: str) -> str:
    return f"{key[:4]}…{key[-3:]}" if len(key) > 10 else ("•••" if key else "")


def _ready(p: dict) -> bool:
    if p["type"] == "claude":  # without a key: the SDK's login, which hosted 开拍 doesn't have
        return bool(p.get("api_key") or os.environ.get("ANTHROPIC_API_KEY") or os.environ.get("CLAUDE_CODE_OAUTH_TOKEN")
                    or os.environ.get("LEV_HOSTED") != "1")
    return bool(p.get("api_key") and p.get("base_url"))


def claude_env() -> dict:
    """Environment for core A (agent and side calls): the key and address the user gave Claude, if any."""
    p = _merged(_load(), "claude") or {}
    env = {}
    if p.get("api_key"):
        env["ANTHROPIC_API_KEY"] = p["api_key"]
    if p.get("base_url"):
        env["ANTHROPIC_BASE_URL"] = p["base_url"]
    return env


def list_providers() -> list[dict]:
    """Every provider (presets first, then the user's own), for a picker. Keys are masked."""
    data = _load()
    ids = list(PRESETS) + [k for k in (data.get("providers") or {}) if k not in PRESETS]
    out = []
    for pid in ids:
        p = _merged(data, pid)
        out.append({"id": pid, "type": p["type"], "name": p["name"], "base_url": p.get("base_url", ""),
                    "key": "" if p.get("shared_key") else _mask(p.get("api_key", "")), "ready": _ready(p),
                    "shared_key": bool(p.get("shared_key")), "builtin": pid in PRESETS, "models": p["models"]})
    return out


def current() -> dict:
    """The selected provider and model: {provider, model}; environment variables win."""
    data = _load()
    pid = os.environ.get("LEV_PROVIDER") or data.get("provider") or DEFAULT["provider"]
    model = os.environ.get("LEV_MODEL")
    if model is None:
        model = data.get("model", "") if pid == data.get("provider") else ""
    if os.environ.get("LEV_CORE") == "claude":  # step 36's switch, still honoured for one run
        pid, model = "claude", ""
    return {"provider": pid, "model": model}


def resolve(provider: str | None = None, model: str | None = None) -> dict:
    """Everything a core needs to run: {provider, type, model, base_url, api_key, vision, context, shared_key}.
    Defaults to the current selection. Raises ProviderError if the provider can't be used yet."""
    sel = current()
    pid = provider or sel["provider"]
    data = _load()
    p = _merged(data, pid)
    if p is None:
        raise ProviderError(f"Unknown provider: {pid}")
    if not _ready(p):
        raise ProviderError(f"Provider {pid} needs an API key and address first.")
    if model is None:
        model = sel["model"] if pid == sel["provider"] else ""
    if not model and p["type"] != "claude":
        model = p.get("last_model") or (p["models"][0]["id"] if p["models"] else "")
        if not model:
            raise ProviderError(f"Provider {pid} has no model yet; pick or add one.")
    info = next((m for m in p["models"] if m["id"] == model), {})
    return {"provider": pid, "type": p["type"], "model": model, "base_url": p.get("base_url", ""),
            "api_key": p.get("api_key", ""), "vision": info.get("vision", True),
            "context": int(info.get("context") or p.get("context") or CONTEXT), "price": info.get("price"),
            "shared_key": bool(p.get("shared_key"))}


# ---------- changing ----------

def select(provider: str, model: str = "") -> dict:
    """Make this provider + model the current choice (saved). Returns resolve() without the key."""
    r = resolve(provider, model)
    data = _load()
    data.update(provider=provider, model=r["model"] if r["type"] != "claude" else model)
    if r["type"] != "claude":
        data.setdefault("providers", {}).setdefault(provider, {})["last_model"] = r["model"]
    _save(data)
    return {k: v for k, v in r.items() if k != "api_key"}


def save_provider(pid: str, *, name: str | None = None, base_url: str | None = None, api_key: str | None = None,
                  models: list | None = None) -> dict:
    """Add a new OpenAI-compatible provider, or change a preset's / your own provider's settings.
    Only the given fields change; api_key "" removes the key."""
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,31}", pid or ""):
        raise ProviderError("Provider id: lowercase letters, digits, - and _ (up to 32).")
    data = _load()
    p = data.setdefault("providers", {}).setdefault(pid, {})
    if pid not in PRESETS:
        p["type"] = "openai"
    if name is not None:
        p["name"] = name
    if base_url is not None:
        p["base_url"] = base_url.rstrip("/")
    if api_key is not None:
        p["api_key"] = api_key.strip()
    if models is not None:
        p["models"] = [m if isinstance(m, dict) else {"id": str(m)} for m in models]
    _save(data)
    return next(x for x in list_providers() if x["id"] == pid)


def remove_provider(pid: str) -> None:
    """Forget your own provider, or reset a preset to its defaults (drops its key)."""
    data = _load()
    (data.get("providers") or {}).pop(pid, None)
    if data.get("provider") == pid:
        data.update(DEFAULT)
    _save(data)


# ---------- asking the provider ----------

def _request(p: dict, path: str, body: dict | None = None, timeout: int = 30) -> dict:
    req = urllib.request.Request(p["base_url"].rstrip("/") + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Authorization": f"Bearer {p['api_key']}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            err = json.loads(e.read()).get("error") or {}
            msg = err.get("message") or err.get("code") or str(e)
        except ValueError:
            msg = str(e)
        raise ProviderError(f"{e.code}: {msg}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        raise ProviderError(f"Can't reach {p['base_url']}: {e}") from None


def remote_models(pid: str) -> list[str]:
    """The model ids the provider itself lists (GET /models). Some providers list models the plan
    can't use; test() tells for sure."""
    p = _merged(_load(), pid)
    if p is None or p["type"] == "claude":
        return [m["id"] for m in (p or {}).get("models", [])]
    if not _ready(p):
        raise ProviderError(f"Provider {pid} needs an API key and address first.")
    return sorted(m.get("id", "") for m in _request(p, "/models").get("data", []) if m.get("id"))


def test(pid: str, model: str = "") -> dict:
    """Send a tiny message: {"ok": True} or {"ok": False, "error": "..."} (Claude is assumed fine)."""
    try:
        r = resolve(pid, model)
        if r["type"] == "claude":
            if not r["api_key"]:  # the SDK's own login: assumed fine
                return {"ok": True}
            url = (r["base_url"] or "https://api.anthropic.com").rstrip("/") + "/v1/models?limit=1"
            req = urllib.request.Request(url, headers={"x-api-key": r["api_key"], "anthropic-version": "2023-06-01"})
            try:
                urllib.request.urlopen(req, timeout=30).read()
            except urllib.error.HTTPError as e:
                return {"ok": False, "error": f"HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}"}
            except (urllib.error.URLError, OSError) as e:
                return {"ok": False, "error": str(e)[:300]}
            return {"ok": True}
        _request(r, "/chat/completions", {"model": r["model"], "max_tokens": 5,
                                          "messages": [{"role": "user", "content": "hi"}]}, timeout=60)
        return {"ok": True}
    except ProviderError as e:
        return {"ok": False, "error": str(e)}
