"""Accounts of a hosted 开拍: who may sign in, their sign-ins, and where their 开拍 lives.

    <hosted home>/accounts.json  {"version": 1, "users": {id: {name, hash, created, disabled?, admin?,
                                                                 last_login?}}}                     mode 600
    <hosted home>/sessions.json  {"version": 1, "sessions": {sha256(token): {user, expires}}}       mode 600
    <hosted home>/users/<id>/    that user's 开拍 home (LEV_HOME)

Names are what people type to sign in (letters, digits, . _ @ + -; an email works), matched without case.
Ids never change (the folder keeps its name when a name changes). Passwords are kept as scrypt hashes; a sign-in
is a random token in a cookie, kept here only as its sha256. A file written by a newer 开拍 (higher version) is
read, never rewritten.
"""

import hashlib
import hmac
import json
import os
import re
import secrets
import shutil
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

HOME = Path(os.environ.get("LEV_HOSTED_HOME", Path.home() / "lev-hosted")).expanduser()
ACCOUNTS = HOME / "accounts.json"
SESSIONS = HOME / "sessions.json"
USERS = HOME / "users"
VERSION = 1
SESSION_DAYS = 30
MIN_PASSWORD = 8
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._@+-]{2,63}")
SCRYPT = {"n": 2**14, "r": 8, "p": 1}

_lock = threading.Lock()
_cache: dict[str, tuple[float, dict]] = {}  # path -> (mtime, data): sessions are read on every request


class AccountError(ValueError):
    def __init__(self, code: str, detail: str = ""):
        super().__init__(detail or code)
        self.code = code  # name_taken, bad_name, short_password, no_user, read_only


def _read(path: Path, key: str) -> dict:
    try:
        mtime = path.stat().st_mtime
    except OSError:
        return {"version": VERSION, key: {}}
    hit = _cache.get(str(path))
    if hit and hit[0] == mtime:
        return hit[1]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    data.setdefault("version", VERSION)
    data.setdefault(key, {})
    _cache[str(path)] = (mtime, data)
    return data


def _write(path: Path, data: dict) -> None:
    if data.get("version", VERSION) > VERSION:
        raise AccountError("read_only", f"{path.name} was written by a newer 开拍; not changing it.")
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)
    _cache.pop(str(path), None)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _hash(password: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    dk = hashlib.scrypt(password.encode(), salt=salt, dklen=32, **SCRYPT)
    return f"scrypt${SCRYPT['n']}${SCRYPT['r']}${SCRYPT['p']}${salt.hex()}${dk.hex()}"


def _matches(password: str, stored: str) -> bool:
    try:
        _, n, r, p, salt, dk = stored.split("$")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), dklen=len(dk) // 2,
                             n=int(n), r=int(r), p=int(p))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(got.hex(), dk)


_DUMMY = _hash("not a password")  # so a wrong name takes as long as a wrong password


# ---------- accounts ----------

def users() -> dict:
    return _read(ACCOUNTS, "users")["users"]


def count() -> int:
    return len(users())


def find(name: str) -> tuple[str, dict] | None:
    low = name.strip().lower()
    for uid, rec in users().items():
        if rec.get("name", "").lower() == low:
            return uid, rec
    return None


def _need(name: str) -> tuple[str, dict]:
    hit = find(name)
    if not hit:
        raise AccountError("no_user", f"No account {name!r}.")
    return hit


def home_of(uid: str) -> Path:
    return USERS / uid


def _setup_home(uid: str) -> None:
    """A new user's 开拍 home. The improve plugin is off: it would send suggestions to 开拍's developers as
    whoever runs this server."""
    home = home_of(uid)
    home.mkdir(parents=True, exist_ok=True)
    cfg = home / "plugins.json"
    if not cfg.exists():
        cfg.write_text(json.dumps({"version": 1, "plugins": {"improve": {"enabled": False}}}), encoding="utf-8")


def create(name: str, password: str, admin: bool = False) -> str:
    name = name.strip()
    if not NAME.fullmatch(name):
        raise AccountError("bad_name", "A name is 3-64 letters, digits or . _ @ + - (an email works).")
    if len(password) < MIN_PASSWORD:
        raise AccountError("short_password", f"A password has at least {MIN_PASSWORD} characters.")
    with _lock:
        data = _read(ACCOUNTS, "users")
        if find(name):
            raise AccountError("name_taken", f"{name!r} is taken.")
        uid = "u" + secrets.token_hex(6)
        rec = {"name": name, "hash": _hash(password), "created": _now(), **({"admin": True} if admin else {})}
        data = {**data, "users": {**data["users"], uid: rec}}
        _write(ACCOUNTS, data)
    _setup_home(uid)
    return uid


def verify(name: str, password: str) -> str | None:
    """The account's id if the name and password are right and it isn't disabled."""
    hit = find(name)
    ok = _matches(password, hit[1].get("hash", "") if hit else _DUMMY)
    if not hit or not ok or hit[1].get("disabled"):
        return None
    return hit[0]


def _change(name: str, **fields) -> str:
    with _lock:
        uid, rec = _need(name)
        data = _read(ACCOUNTS, "users")
        data = {**data, "users": {**data["users"], uid: {**rec, **fields}}}
        _write(ACCOUNTS, data)
    return uid


def set_password(name: str, password: str) -> None:
    if len(password) < MIN_PASSWORD:
        raise AccountError("short_password", f"A password has at least {MIN_PASSWORD} characters.")
    logout_all(_change(name, hash=_hash(password)))


def set_disabled(name: str, disabled: bool) -> str:
    uid = _change(name, disabled=bool(disabled))
    if disabled:
        logout_all(uid)
    return uid


def set_admin(name: str, admin: bool) -> str:
    """Admins manage the site (lev hosted admin pages); they are users like the others otherwise."""
    return _change(name, admin=bool(admin))


def is_admin(uid: str | None) -> bool:
    rec = users().get(uid or "")
    return bool(rec and rec.get("admin") and not rec.get("disabled"))


def remove(name: str, data: bool = False) -> str:
    """Remove an account (and, with data, its 开拍 home: projects and all)."""
    with _lock:
        uid, _ = _need(name)
        d = _read(ACCOUNTS, "users")
        _write(ACCOUNTS, {**d, "users": {k: v for k, v in d["users"].items() if k != uid}})
    logout_all(uid)
    if data:
        shutil.rmtree(home_of(uid), ignore_errors=True)
    return uid


# ---------- sign-ins ----------

def _key(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def login(uid: str) -> str:
    token = secrets.token_urlsafe(32)
    now = time.time()
    with _lock:
        d = _read(ACCOUNTS, "users")
        if uid in d["users"] and d.get("version", VERSION) <= VERSION:
            _write(ACCOUNTS, {**d, "users": {**d["users"], uid: {**d["users"][uid], "last_login": _now()}}})
        d = _read(SESSIONS, "sessions")
        live = {k: v for k, v in d["sessions"].items() if v.get("expires", 0) > now}
        live[_key(token)] = {"user": uid, "expires": now + SESSION_DAYS * 86400}
        _write(SESSIONS, {**d, "sessions": live})
    return token


def session_user(token: str | None) -> str | None:
    if not token:
        return None
    s = _read(SESSIONS, "sessions")["sessions"].get(_key(token))
    if not s or s.get("expires", 0) < time.time():
        return None
    rec = users().get(s.get("user", ""))
    if not rec or rec.get("disabled"):
        return None
    return s["user"]


def name_of(uid: str) -> str:
    return users().get(uid, {}).get("name", "")


def logout(token: str) -> None:
    with _lock:
        d = _read(SESSIONS, "sessions")
        if _key(token) in d["sessions"]:
            _write(SESSIONS, {**d, "sessions": {k: v for k, v in d["sessions"].items() if k != _key(token)}})


def logout_all(uid: str) -> None:
    with _lock:
        d = _read(SESSIONS, "sessions")
        keep = {k: v for k, v in d["sessions"].items() if v.get("user") != uid}
        if len(keep) != len(d["sessions"]):
            _write(SESSIONS, {**d, "sessions": keep})
