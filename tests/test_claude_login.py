"""Claude login detection: credentials only, not leftover oauthAccount profile.

    python tests/test_claude_login.py
"""

import json
import os
import sys
import tempfile
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from lev import system  # noqa: E402
from lev.core import providers  # noqa: E402


def test_oauth_account_alone_is_not_login():
    """~/.claude.json oauthAccount is profile metadata, not credentials."""
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        (home / ".claude.json").write_text(
            json.dumps({"oauthAccount": {"emailAddress": "x@example.com", "displayName": "X"}}),
            encoding="utf-8",
        )
        (home / ".claude").mkdir()
        with mock.patch.object(system, "HOME", home), \
             mock.patch.dict(os.environ, {}, clear=False):
            for k in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"):
                os.environ.pop(k, None)
            with mock.patch.object(system, "_claude_keychain_login", return_value=False):
                assert system.claude_how() is None
                assert system.claude_logged_in() is False


def test_credentials_file_counts_as_login():
    with tempfile.TemporaryDirectory() as tmp:
        home = Path(tmp)
        (home / ".claude").mkdir()
        (home / ".claude" / ".credentials.json").write_text("{}", encoding="utf-8")
        with mock.patch.object(system, "HOME", home), \
             mock.patch.dict(os.environ, {}, clear=False):
            for k in ("CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY"):
                os.environ.pop(k, None)
            with mock.patch.object(system, "_claude_keychain_login", return_value=False):
                assert system.claude_how() == "login"
                assert system.claude_logged_in() is True


def test_claude_provider_not_ready_without_login():
    with mock.patch.object(system, "claude_logged_in", return_value=False):
        claude = next(p for p in providers.list_providers() if p["id"] == "claude")
        assert claude["ready"] is False
        r = providers.test("claude")
        assert r["ok"] is False
        assert "logged in" in r["error"].lower() or "login" in r["error"].lower()


def test_claude_provider_ready_with_login():
    with mock.patch.object(system, "claude_logged_in", return_value=True):
        claude = next(p for p in providers.list_providers() if p["id"] == "claude")
        assert claude["ready"] is True
        assert providers.test("claude") == {"ok": True}


if __name__ == "__main__":
    test_oauth_account_alone_is_not_login()
    test_credentials_file_counts_as_login()
    test_claude_provider_not_ready_without_login()
    test_claude_provider_ready_with_login()
    print("ok")
