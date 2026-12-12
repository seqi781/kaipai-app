"""Site settings of a hosted 开拍, changed while it runs (lev hosted settings, later the admin pages).

    <hosted home>/settings.json  {"version": 1, "signup": bool, "max_users": int, "signups_per_day": int,
                                  "quota_mb": int, "trial_cents": int}

trial_cents: each user's trial allowance on the server's shared model keys, in US cents (lev/core/allowance.py);
it too applies when a user's 开拍 next starts.
Only what has been set is in the file; anything not set follows `lev hosted serve`'s flags. Sign-up settings apply at
once; quota_mb applies when a user's 开拍 next starts (after it has been idle, or `lev hosted` restarts it). A file
written by a newer 开拍 (higher version) is read, never rewritten.
"""

from . import accounts

FILE = accounts.HOME / "settings.json"
KEYS = {"signup": bool, "max_users": int, "signups_per_day": int, "quota_mb": int, "trial_cents": int}


class SettingsError(ValueError):
    pass


def read() -> dict:
    data = accounts._read(FILE, "_")  # noqa: SLF001 (cached by mtime, like accounts and sign-ins)
    return {k: data[k] for k, kind in KEYS.items() if isinstance(data.get(k), kind)
            and (kind is not int or not isinstance(data[k], bool))}


def get(key: str, default):
    return read().get(key, default)


def change(**values) -> dict:
    """Set some settings (None: back to the serve flag). Returns what is set now."""
    for k, v in values.items():
        if k not in KEYS:
            raise SettingsError(f"No setting {k!r} (have: {', '.join(KEYS)}).")
        if v is not None and (not isinstance(v, KEYS[k]) or (KEYS[k] is int and (isinstance(v, bool) or v < 0))):
            raise SettingsError(f"{k}: {'on or off' if KEYS[k] is bool else 'a whole number, 0 or more'}.")
    with accounts._lock:  # noqa: SLF001
        data = {k: v for k, v in accounts._read(FILE, "_").items() if k != "_"}  # noqa: SLF001
        for k, v in values.items():
            if v is None:
                data.pop(k, None)
            else:
                data[k] = v
        try:
            accounts._write(FILE, data)  # noqa: SLF001
        except accounts.AccountError as e:
            raise SettingsError(str(e)) from None
    return read()
