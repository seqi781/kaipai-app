"""lev hosted: run 开拍 as a website many people sign in to (see lev/hosted/__init__.py).

    lev hosted serve [--host 127.0.0.1] [--port 8791] [--max-running N] [--idle MINUTES]
                     [--no-signup] [--max-users N] [--signups-per-day N]
                     [--runner process|docker] [--image kaipai-user:latest] [--memory 3g] [--cpus 2]
                     [--env-file FILE] [--quota 10g]
    lev hosted user list
    lev hosted user add NAME [--password P] [--admin]
    lev hosted user passwd NAME [--password P]
    lev hosted user disable|enable NAME
    lev hosted user admin NAME [--off]          admins manage the site
    lev hosted user remove NAME [--data]
    lev hosted settings [signup on|off] [max-users N] [signups-per-day N] [quota 10g] [reset KEY]
    lev hosted ideas list                       the ideas everyone sees (put up here) and the hidden ones
    lev hosted ideas publish FILE|LINK [--replace]       a shared idea (.kaipai-idea.zip) for everyone
    lev hosted ideas publish --from USER WORKFLOW [--replace]   one of a user's workflows, with its example video
    lev hosted ideas unpublish NAME             take it down (workflows people kept from it stay theirs)
    lev hosted ideas hide|unhide ID             a built-in or plugin idea (ids: `lev ideas` or the 玩法 page)

Data: LEV_HOSTED_HOME (default ~/lev-hosted). Also: python -m lev.hosted ...
"""

import argparse
import getpass
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from . import accounts, settings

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
                flag = ("  (admin)" if rec.get("admin") else "") + ("  (disabled)" if rec.get("disabled") else "")
                print(f"{rec.get('name', '?'):<32} {uid}  {rec.get('created', '')}{flag}")
        elif a.cmd == "add":
            uid = accounts.create(a.name, _password(a.password), admin=a.admin)
            print(f"Added {a.name} ({uid}){' as an admin' if a.admin else ''}; 开拍 home {accounts.home_of(uid)}")
        elif a.cmd == "passwd":
            accounts.set_password(a.name, _password(a.password))
            print(f"Changed {a.name}'s password and signed them out everywhere.")
        elif a.cmd in ("disable", "enable"):
            accounts.set_disabled(a.name, a.cmd == "disable")
            print(f"{a.name} {a.cmd}d.")
        elif a.cmd == "admin":
            accounts.set_admin(a.name, not a.off)
            print(f"{a.name} is {'no longer ' if a.off else ''}an admin.")
        elif a.cmd == "remove":
            uid = accounts.remove(a.name, data=a.data)
            print(f"Removed {a.name} ({uid})" + (" and their projects." if a.data else
                                                  f"; their files stay in {accounts.home_of(uid)}."))
    except accounts.AccountError as e:
        sys.exit(str(e))


SETTING_NAMES = {"signup": "signup", "max-users": "max_users", "signups-per-day": "signups_per_day",
                 "quota": "quota_mb"}


def _show_settings() -> None:
    now = settings.read()
    for flag, key in SETTING_NAMES.items():
        v = now.get(key)
        shown = ("on" if v else "off") if key == "signup" and v is not None else (
            f"{v / 1024:g}g" if key == "quota_mb" and v is not None else v)
        print(f"{flag:<16} {shown if v is not None else '(not set: the serve flag decides)'}")


def site_settings(a) -> None:
    words = a.words
    if not words:
        return _show_settings()
    changes = {}
    try:
        while words:
            flag, words = words[0], words[1:]
            if flag == "reset":
                if not words or words[0] not in SETTING_NAMES:
                    sys.exit(f"reset what? ({', '.join(SETTING_NAMES)})")
                changes[SETTING_NAMES[words[0]]], words = None, words[1:]
                continue
            if flag not in SETTING_NAMES or not words:
                sys.exit(f"Settings: {', '.join(SETTING_NAMES)} (each with a value), or reset NAME.")
            key, value, words = SETTING_NAMES[flag], words[0], words[1:]
            if key == "signup":
                if value not in ("on", "off"):
                    sys.exit("signup on|off")
                changes[key] = value == "on"
            else:
                changes[key] = _mb(value) if key == "quota_mb" else int(value)
        settings.change(**changes)
    except (ValueError, settings.SettingsError) as e:
        sys.exit(str(e))
    _show_settings()
    if "quota_mb" in changes:
        print("The storage cap applies when each user's 开拍 next starts.")


def site_ideas(a) -> None:
    from .. import ideas
    from .runner import site_ideas as folder_of

    folder = folder_of()
    try:
        if a.cmd == "list":
            packs = ideas.site_packs(folder)
            print("Put up for everyone:" if packs else "Nothing put up for everyone yet.")
            for i in packs:
                print(f"  {i['id']:<32} {ideas.text(i, 'zh', 'name')}" + ("  (with an example)" if i.get('sample_file') else ""))
            hidden = ideas.site_hidden(folder)
            if hidden:
                print("Hidden: " + ", ".join(hidden))
        elif a.cmd == "publish":
            if a.from_user:
                if len(a.source) != 1:
                    sys.exit("publish --from USER WORKFLOW")
                hit = accounts.find(a.from_user)
                if not hit:
                    sys.exit(f"No account {a.from_user!r}.")
                with tempfile.TemporaryDirectory(dir=accounts.HOME, prefix=".publish-") as tmp:
                    out = Path(tmp) / "idea.kaipai-idea.zip"
                    # their 开拍 home is another LEV_HOME: share it from there, in a process of its own
                    env = {**os.environ, "LEV_HOME": str(accounts.home_of(hit[0]))}
                    env.pop("LEV_SITE_IDEAS", None)
                    code = ("import json,sys; from lev import ideas; "
                            "print(json.dumps(ideas.share(sys.argv[1], sys.argv[2])))")
                    r = subprocess.run([sys.executable, "-c", code, a.source[0], str(out)], env=env,
                                       capture_output=True, text=True)
                    if r.returncode:
                        sys.exit((r.stderr.strip().splitlines() or ["Could not share it."])[-1])
                    got = ideas.add(str(out), replace=a.replace, into=folder)
            else:
                if len(a.source) != 1:
                    sys.exit("publish FILE|LINK, or publish --from USER WORKFLOW")
                got = ideas.add(a.source[0], base=Path.cwd(), replace=a.replace, into=folder)
            pack = next((i for i in ideas.site_packs(folder) if i["id"] == f"site:{got['name']}"), None)
            print(f"Put up site:{got['name']} for everyone" + (" with its example video." if pack and pack.get("sample_file")
                                                                 else " (no example video)."))
            print("Each user sees it on the 玩法 page the next time it loads.")
        elif a.cmd == "unpublish":
            name = a.name.removeprefix("site:")
            dest = folder / name
            if name.startswith(".") or "/" in name or not (dest / "workflow.json").is_file():
                sys.exit(f"Nothing called {a.name!r} is put up (see `lev hosted ideas list`).")
            shutil.rmtree(dest)
            print(f"Took down site:{name}. Workflows people kept from it stay theirs.")
        elif a.cmd in ("hide", "unhide"):
            hidden = ideas.site_hidden(folder)
            if a.cmd == "hide":
                if a.id.startswith(("site:", "workflow:", "shared:")):
                    sys.exit("Only built-in and plugin ideas are hidden; take a site idea down with unpublish.")
                hidden = hidden + [a.id]
            elif a.id not in hidden:
                sys.exit(f"{a.id!r} isn't hidden.")
            else:
                hidden = [x for x in hidden if x != a.id]
            ideas.set_site_hidden(folder, hidden)
            print(f"{a.id} {'hidden from' if a.cmd == 'hide' else 'shown to'} everyone.")
    except ideas.IdeaError as e:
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
        if name == "add":
            x.add_argument("--admin", action="store_true", help="can manage the site")
    ad = usub.add_parser("admin", help="make an account an admin (--off: no longer)")
    ad.add_argument("name")
    ad.add_argument("--off", action="store_true")
    for name in ("disable", "enable"):
        usub.add_parser(name).add_argument("name")
    r = usub.add_parser("remove")
    r.add_argument("name")
    r.add_argument("--data", action="store_true", help="also delete their projects and settings")
    st = sub.add_parser("settings", help="site settings, changed while it runs")
    st.add_argument("words", nargs="*", help="signup on|off, max-users N, signups-per-day N, quota 10g, reset NAME")
    i = sub.add_parser("ideas", help="ideas put up for everyone")
    isub = i.add_subparsers(dest="cmd", required=True)
    isub.add_parser("list")
    pu = isub.add_parser("publish")
    pu.add_argument("source", nargs="+", help="a shared idea file or link; with --from, the workflow's name")
    pu.add_argument("--from", dest="from_user", help="a user whose workflow to put up")
    pu.add_argument("--replace", action="store_true")
    isub.add_parser("unpublish").add_argument("name")
    for name in ("hide", "unhide"):
        isub.add_parser(name).add_argument("id")
    a = p.parse_args(argv)
    {"serve": serve, "user": user, "settings": site_settings, "ideas": site_ideas}[a.what](a)
