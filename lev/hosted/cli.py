"""lev hosted: run 开拍 as a website many people sign in to (see lev/hosted/__init__.py).

    lev hosted serve [--host 127.0.0.1] [--port 8791] [--max-running N] [--idle MINUTES]
                     [--no-signup] [--max-users N] [--signups-per-day N]
                     [--runner process|docker] [--image kaipai-user:latest] [--memory 3g] [--cpus 2]
                     [--env-file FILE] [--quota 10g]
    lev hosted user list
    lev hosted user add NAME [--password P]
    lev hosted user passwd NAME [--password P]
    lev hosted user disable|enable NAME
    lev hosted user remove NAME [--data]

Data: LEV_HOSTED_HOME (default ~/lev-hosted). Also: python -m lev.hosted ...
"""

import argparse
import getpass
import os
import sys

from . import accounts

LOOPBACK = {"127.0.0.1", "localhost", "::1"}


def _mb(size: str) -> int:
    """'3g' / '2048m' -> MB."""
    size = size.strip().lower()
    if size in ("", "0"):
        return 0
    unit = {"g": 1024, "m": 1}.get(size[-1:], 0)
    return int(float(size[:-1]) * unit) if unit else int(size) // 2**20


def _default_running(per_mb: int = 2048) -> int:
    """By memory: one user's 开拍 at work takes ~2 GB (the web side, an agent and its plugins, an export), or a
    container's cap; keep 1.5 GB for the system and the gateway."""
    try:
        total_mb = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // 2**20
    except (ValueError, OSError, AttributeError):
        return 2
    return max(1, (total_mb - 1536) // per_mb)


def _password(given: str | None) -> str:
    if given:
        return given
    a = getpass.getpass("Password: ")
    if a != getpass.getpass("Again: "):
        sys.exit("The passwords don't match.")
    return a


def serve(a) -> None:
    import uvicorn

    from .gateway import create_app
    from .runner import DockerRunner, Pool, ProcessRunner

    if a.runner == "docker":
        runner = DockerRunner(image=a.image, memory=a.memory, cpus=a.cpus, env_file=a.env_file,
                              quota_mb=_mb(a.quota))
    else:
        runner = ProcessRunner(quota_mb=_mb(a.quota))
    if a.runner == "process" and a.host not in LOOPBACK and not a.allow_unisolated:
        sys.exit("Users' 开拍 run as plain processes here, not isolated from each other: the agent runs shell "
                 "commands and could read every user's files. Serve on 127.0.0.1 to try it out, or pass "
                 "--allow-unisolated if everyone who can reach it is trusted.")
    per_mb = _mb(a.memory) if a.runner == "docker" else 2048
    pool = Pool(runner, max_running=a.max_running or _default_running(per_mb), idle=a.idle * 60)
    print(f"开拍 hosted: http://{a.host}:{a.port}  data {accounts.HOME}  {a.runner}, storage {a.quota} each, "
          f"at most {pool.max_running} running, sign-ups {'open' if a.signup else 'closed'}", flush=True)
    app = create_app(pool, signup=a.signup, max_users=a.max_users, signups_per_day=a.signups_per_day,
                     keep_running=a.runner == "docker")
    uvicorn.run(app, host=a.host, port=a.port, timeout_graceful_shutdown=3, proxy_headers=False)


def user(a) -> None:
    try:
        if a.cmd == "list":
            for uid, rec in sorted(accounts.users().items(), key=lambda kv: kv[1].get("created", "")):
                flag = "  (disabled)" if rec.get("disabled") else ""
                print(f"{rec.get('name', '?'):<32} {uid}  {rec.get('created', '')}{flag}")
        elif a.cmd == "add":
            uid = accounts.create(a.name, _password(a.password))
            print(f"Added {a.name} ({uid}); 开拍 home {accounts.home_of(uid)}")
        elif a.cmd == "passwd":
            accounts.set_password(a.name, _password(a.password))
            print(f"Changed {a.name}'s password and signed them out everywhere.")
        elif a.cmd in ("disable", "enable"):
            accounts.set_disabled(a.name, a.cmd == "disable")
            print(f"{a.name} {a.cmd}d.")
        elif a.cmd == "remove":
            uid = accounts.remove(a.name, data=a.data)
            print(f"Removed {a.name} ({uid})" + (" and their projects." if a.data else
                                                  f"; their files stay in {accounts.home_of(uid)}."))
    except accounts.AccountError as e:
        sys.exit(str(e))


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="lev hosted", description="Run 开拍 as a website people sign in to.")
    sub = p.add_subparsers(dest="what", required=True)
    s = sub.add_parser("serve", help="start the gateway")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8791)
    s.add_argument("--max-running", type=int, default=0, help="users' 开拍 running at once (default: by memory)")
    s.add_argument("--idle", type=int, default=30, help="minutes before an idle user's 开拍 stops")
    s.add_argument("--no-signup", dest="signup", action="store_false", help="only accounts made with `user add`")
    s.add_argument("--max-users", type=int, default=200, help="no more sign-ups past this many accounts (0: no cap)")
    s.add_argument("--signups-per-day", type=int, default=3, help="sign-ups per address per day")
    s.add_argument("--runner", choices=("process", "docker"), default="process",
                   help="process: plain local processes, not isolated (trying it out); docker: a container per user")
    s.add_argument("--image", default="kaipai-user:latest", help="docker: the users' image")
    s.add_argument("--memory", default="3g", help="docker: memory per user")
    s.add_argument("--cpus", default="2", help="docker: cores per user")
    s.add_argument("--env-file", default="", help="docker: shared model keys for every user (LEV_CLAUDE_API_KEY=…, "
                   "LEV_OPENROUTER_API_KEY=…); the agent can read them")
    s.add_argument("--quota", default="10g", help="storage per user (projects, uploads, settings); 0: no cap")
    s.add_argument("--allow-unisolated", action="store_true", help=argparse.SUPPRESS)
    u = sub.add_parser("user", help="accounts")
    usub = u.add_subparsers(dest="cmd", required=True)
    usub.add_parser("list")
    for name in ("add", "passwd"):
        x = usub.add_parser(name)
        x.add_argument("name")
        x.add_argument("--password")
    for name in ("disable", "enable"):
        usub.add_parser(name).add_argument("name")
    r = usub.add_parser("remove")
    r.add_argument("name")
    r.add_argument("--data", action="store_true", help="also delete their projects and settings")
    a = p.parse_args(argv)
    serve(a) if a.what == "serve" else user(a)
