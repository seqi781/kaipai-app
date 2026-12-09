"""新手教程：把一个做好的项目打成「教程包」，用户装上就是一个现成的项目——能回放当时是怎么做出来的
（对话记录、每一版剪辑单和小样，不用 Key、不花钱），再照着建议的话自己试。

教程包（一个文件夹，或者把这个文件夹打成的 zip）：
    tutorial.json          {"format": "kaipai.tutorial@1", "id", "title": {zh, en},
                            "project": {"name": {zh, en}, "category"},
                            "origin": 导出时项目的绝对路径（装的时候在 .lev 的文本里换成新项目的路径）,
                            "media": [{"file", "size", "sha256", "url"?}],   有 url 的不在包里，装的时候去下载
                            "try": {zh: [建议的话], en: [...]}, "steps": [引导步骤，网页用]}
    media/                 包里带的素材
    output/                成片（可选）
    lev/index/             素材索引；lev/index.zh、lev/index.en 有的话按语言模式优先用
    lev/transcripts/ sessions/ timelines/ previews/     转写、对话记录、剪辑单、各版小样

- 有哪些教程：tutorials.json。{"id", "builtin": "builtin/ 下的文件夹"}，或者 {"id", "url", "size", "sha256", "title"}
  （zip 放在公开仓库 kaipai-app 的 Release 里）。第一个是默认的。列表可以是空的（正式教程还没做好时，
  网页欢迎页显示「正在准备」，lev tutorial 提示还没有教程；教程包文件照样能装）。
- 下载的东西（zip、有 url 的素材）放在 ~/lev/samples/，几个教程项目共用；按 sha256 校验，断了能接着下。
- 装的时候：索引、转写里的 size / mtime 换成本机文件的，抽帧在本地按同样的时间点重新截（不花钱）；
  对不上的素材（比如服务器上的文件换了）就当普通素材，第一轮对话前照常分析。
- 装好的项目：project.json 里 tutorial = 教程 id；.lev/tutorial.json 是去掉 media、origin 的清单（网页回放完给出建议的话）。
- 导出：export(项目, 输出路径)；输出路径以 .zip 结尾就打成 zip。links={素材: url} 的素材不放进包里。
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Callable

from .. import media_index, projects, transcript

HERE = Path(__file__).parent
REGISTRY = HERE / "tutorials.json"
BUILTIN = HERE / "builtin"
FORMAT = "kaipai.tutorial@1"
SAMPLES_DIR = projects.LEV_HOME / "samples"
VERIFIED_FILE = SAMPLES_DIR / ".verified.json"  # 校验过的文件：{文件名: [size, mtime, sha256]}，免得每次都算一遍
CHUNK = 1 << 20
TEXT_DIRS = ("index", "transcripts", "sessions", "timelines")  # 里面的文本要把 origin 换成新项目的路径

# progress(文件名, 已下载字节, 总字节)
Progress = Callable[[str, int, int], None]


class TutorialError(Exception):
    pass


# ---------- 有哪些教程 ----------

def _manifest(folder: Path) -> dict:
    try:
        t = json.loads((folder / "tutorial.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise TutorialError(f"Not a tutorial pack ({folder}): {e}") from None
    if t.get("format") != FORMAT:
        raise TutorialError(f"Unknown tutorial format {t.get('format')!r} in {folder}; update 开拍.")
    return t


def available() -> list[dict]:
    """[{id, title, size（要下载的字节数）, ...}]，第一个是默认的。"""
    out = []
    for e in json.loads(REGISTRY.read_text(encoding="utf-8")):
        if e.get("builtin"):
            t = _manifest(BUILTIN / e["builtin"])
            size = sum(m["size"] for m in t["media"] if m.get("url") and not _have(m))  # 还要下载多少
            out.append({**e, "title": t["title"], "size": size})
        else:
            out.append(e)  # zip 里有 url 的素材另算，装的时候才知道
    return out


def _have(m: dict) -> bool:
    f = SAMPLES_DIR / m["file"].replace("/", "_")
    return f.is_file() and f.stat().st_size == m["size"]


def find(key: str | None = None) -> dict:
    items = available()
    if not items:
        raise TutorialError("No tutorial yet: a new one is on the way. "
                            "A tutorial pack can still be installed: lev tutorial PACK.zip")
    if not key:
        return items[0]
    for e in items:
        if e["id"] == key:
            return e
    raise TutorialError(f"No tutorial {key!r}. Available: {', '.join(e['id'] for e in items)}")


# ---------- 下载 ----------

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(CHUNK):
            h.update(chunk)
    return h.hexdigest()


def file_sha(path: Path) -> str:
    """文件的 sha256；~/lev/samples/ 里算过、文件也没变的用记下的。"""
    if path.parent != SAMPLES_DIR:
        return sha256(path)
    st = path.stat()
    try:
        seen = json.loads(VERIFIED_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        seen = {}
    old = seen.get(path.name)
    if old and old[:2] == [st.st_size, st.st_mtime]:
        return old[2]
    digest = sha256(path)
    seen[path.name] = [st.st_size, st.st_mtime, digest]
    VERIFIED_FILE.write_text(json.dumps(seen, indent=1), encoding="utf-8")
    return digest


def download(url: str, name: str, size: int, sha: str | None, progress: Progress | None = None) -> Path:
    """下载到 ~/lev/samples/<name>（下过、校验对了就直接用）。断了再调一次会接着下。"""
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    dst = SAMPLES_DIR / name
    if dst.is_file() and dst.stat().st_size == size and (not sha or file_sha(dst) == sha):
        return dst
    part = dst.with_name(dst.name + ".part")
    have = part.stat().st_size if part.is_file() else 0
    if have > size:
        part.unlink()
        have = 0
    req = urllib.request.Request(url, headers={"User-Agent": "Kaipai"})
    if have:
        req.add_header("Range", f"bytes={have}-")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            if have and r.status != 206:  # 服务器不支持接着下：从头来
                have = 0
            with open(part, "ab" if have else "wb") as out:
                done = have
                while chunk := r.read(CHUNK):
                    out.write(chunk)
                    done += len(chunk)
                    if progress:
                        progress(name, done, size)
    except OSError as e:
        raise TutorialError(f"Couldn't download {name} from {url}: {e}. Try again to continue where it stopped.") from None
    if part.stat().st_size != size:
        raise TutorialError(f"{name}: got {part.stat().st_size} bytes, expected {size}. Try again to continue.")
    part.replace(dst)
    if sha and file_sha(dst) != sha:
        dst.unlink()
        raise TutorialError(f"{name} doesn't match the expected file (sha256) and was deleted; "
                            "the file on the server may have changed.")
    return dst


def _link(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        os.link(src, dst)
    except OSError:  # 不同盘、文件系统不支持
        shutil.copy2(src, dst)


# ---------- 安装 ----------

def install(key: str | None = None, lang: str = "en", progress: Progress | None = None) -> dict:
    """装一个教程（tutorials.json 里的 id，或者教程包的文件夹 / zip 路径；不给就是默认的），
    新建并打开项目。返回项目信息，另加 "tutorial"（tutorial.json）。"""
    if key and Path(key).exists():
        src = Path(key)
    else:
        entry = find(key)
        if entry.get("builtin"):
            src = BUILTIN / entry["builtin"]
        else:
            src = download(entry["url"], f"{entry['id']}.zip", entry["size"], entry.get("sha256"), progress)
    if src.is_dir():
        return _install_dir(src, lang, progress)
    projects.LEV_HOME.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=projects.LEV_HOME, prefix=".tutorial-") as tmp:
        try:
            with zipfile.ZipFile(src) as z:
                z.extractall(tmp)
        except (OSError, zipfile.BadZipFile) as e:
            raise TutorialError(f"Couldn't open {src}: {e}") from None
        root = Path(tmp)
        if not (root / "tutorial.json").exists():  # zip 里多包了一层文件夹
            inner = [p for p in root.iterdir() if (p / "tutorial.json").exists()]
            root = inner[0] if inner else root
        return _install_dir(root, lang, progress)


def _install_dir(pack: Path, lang: str, progress: Progress | None) -> dict:
    t = _manifest(pack)
    files = []  # (素材, 来源)：先把要下载的都下好，再建项目
    for m in t["media"]:
        if m.get("url"):
            files.append((m, download(m["url"], m["file"].replace("/", "_"), m["size"], m.get("sha256"), progress)))
        elif (pack / "media" / m["file"]).is_file():
            files.append((m, pack / "media" / m["file"]))
        else:
            raise TutorialError(f"The tutorial pack is missing media/{m['file']}.")
    project = projects.new_project()
    workdir = Path(project["path"])
    lev = workdir / ".lev"
    for m, path in files:
        _link(path, workdir / "media" / m["file"])
    if (pack / "output").is_dir():
        for f in (pack / "output").rglob("*"):
            if f.is_file():
                _link(f, workdir / "output" / f.relative_to(pack / "output"))
    index = next((pack / "lev" / d for d in (f"index.{lang}", "index", "index.en", "index.zh")
                  if (pack / "lev" / d).is_dir()), None)
    for name, srcdir in [("index", index), *((d, pack / "lev" / d) for d in TEXT_DIRS[1:]),
                         ("cache/previews", pack / "lev" / "previews")]:
        if srcdir and srcdir.is_dir():
            shutil.copytree(srcdir, lev / name, dirs_exist_ok=True)
    if t.get("origin"):  # 对话记录等里面写着导出时的项目路径
        for d in TEXT_DIRS:
            for f in (lev / d).rglob("*") if (lev / d).is_dir() else []:
                if f.is_file() and f.suffix in (".json", ".jsonl"):
                    text = f.read_text(encoding="utf-8")
                    if t["origin"] in text:
                        f.write_text(text.replace(t["origin"], str(workdir)), encoding="utf-8")
    shas = {m["file"]: m.get("sha256") for m in t["media"]}
    for m, path in files:
        _adopt(workdir, m["file"], shas.get(m["file"]), path)
    # 网页要用的（建议的话、引导步骤）留一份在项目里
    keep = {k: v for k, v in t.items() if k not in ("media", "origin")}
    (lev / "tutorial.json").write_text(json.dumps(keep, ensure_ascii=False, indent=2), encoding="utf-8")
    meta_file = lev / "project.json"
    meta = json.loads(meta_file.read_text(encoding="utf-8"))
    meta["tutorial"] = t["id"]
    meta_file.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    names = t.get("project", {}).get("name") or t.get("title") or {}
    project = projects.set_name(project["id"], names.get(lang) or names.get("en") or t["id"],
                                t.get("project", {}).get("category"))
    media_index.sync(workdir, lang)  # 对上的只补总览（只跑 ffprobe）；对不上的照常分析
    projects.set_onboarding(tutorial=project["id"])
    return {**project, "tutorial": t}


def _adopt(workdir: Path, rel: str, sha: str | None, src: Path) -> None:
    """让包里带来的索引、转写认这个素材：素材确实是导出时那个（sha256 对上），就把 size / mtime 换成本机的，
    在本地重新截帧；对不上就删掉，照常重新分析。"""
    path = workdir / "media" / rel
    idx = media_index.index_dir(workdir) / (rel + ".json")
    tr = transcript.transcript_file(workdir, f"media/{rel}")
    if sha and file_sha(src) != sha:
        idx.unlink(missing_ok=True)
        tr.unlink(missing_ok=True)
        return
    st = path.stat()
    try:
        entry = json.loads(idx.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        entry = None
    if entry:
        for key, image in (("frames", lambda t: media_index.frames_dir(workdir) / rel / f"{t:08.2f}.jpg"),
                           ("shots", lambda t: media_index.shot_image(workdir, rel, t))):
            if key not in entry:
                continue

            def one(fr, image=image):
                img = image(fr["t"])
                ok = media_index.grab(path, fr["t"], img) is not None
                return {**fr, "image": img.relative_to(workdir).as_posix()} if ok else None

            with ThreadPoolExecutor(4) as pool:  # ffmpeg 同时跑几个由 machine.run 管
                entry[key] = [fr for fr in pool.map(one, entry[key] or []) if fr]
        entry.update(file=f"media/{rel}", size=st.st_size, mtime=st.st_mtime)
        idx.write_text(json.dumps(entry, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        t = json.loads(tr.read_text(encoding="utf-8"))
        t.update(file=f"media/{rel}", size=st.st_size, mtime=st.st_mtime)
        tr.write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding="utf-8")
    except (OSError, ValueError):
        pass


# ---------- 导出 ----------

def export(project_key: str, out: str | Path, links: dict[str, str] | None = None, output: bool = True,
           tutorial_id: str | None = None) -> Path:
    """把一个项目打成教程包。links：{素材文件名: 下载地址}，这些素材不放进包里（地址要能直接下到同一个文件）。
    output：带不带成片。返回包的路径。"""
    links = dict(links or {})
    project = projects.find_project(project_key)
    workdir = Path(project["path"])
    out = Path(out).expanduser().resolve()
    as_zip = out.suffix == ".zip"
    if not as_zip and out.exists() and any(out.iterdir()):
        raise TutorialError(f"{out} isn't empty.")
    out.parent.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix=".export-", dir=out.parent)) if as_zip else out
    try:
        lang = _project_lang(workdir)
        media_index.sync(workdir, lang)  # 包里的索引要齐：没分析过的现在分析（和打开项目时一样）
        media = []
        for f in sorted(p for p in (workdir / "media").rglob("*") if p.is_file() and not p.name.startswith(".")):
            rel = f.relative_to(workdir / "media").as_posix()
            m = {"file": rel, "size": f.stat().st_size, "sha256": sha256(f)}
            if rel in links:
                m["url"] = links.pop(rel)
            else:
                _link(f, folder / "media" / rel)
            media.append(m)
        if links:
            raise TutorialError(f"Not in media/: {', '.join(links)}")
        lev = workdir / ".lev"
        for d in TEXT_DIRS:
            if (lev / d).is_dir():
                shutil.copytree(lev / d, folder / "lev" / d)
        if (lev / "cache" / "previews").is_dir():
            shutil.copytree(lev / "cache" / "previews", folder / "lev" / "previews", copy_function=_copy)
        if output and (workdir / "output").is_dir():
            for f in (workdir / "output").rglob("*"):
                if f.is_file() and not f.name.startswith("."):
                    _link(f, folder / "output" / f.relative_to(workdir / "output"))
        name = project["name"]
        manifest = {"format": FORMAT, "id": tutorial_id or project["id"],
                    "title": {"zh": name, "en": name},
                    "project": {"name": {"zh": name, "en": name}, "category": project.get("category")},
                    "origin": str(workdir), "lang": lang, "exported": datetime.now().astimezone().isoformat(timespec="seconds"),
                    "media": media, "try": {"zh": [], "en": []}, "steps": []}
        (folder / "tutorial.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
                                              encoding="utf-8")
        if as_zip:
            out.unlink(missing_ok=True)
            with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as z:  # 视频本来就压缩过，不再压
                for f in sorted(folder.rglob("*")):
                    if f.is_file():
                        z.write(f, f.relative_to(folder).as_posix())
    except BaseException:
        if not as_zip:
            shutil.rmtree(folder, ignore_errors=True)
        raise
    finally:
        if as_zip:
            shutil.rmtree(folder, ignore_errors=True)
    return out


def _project_lang(workdir: Path) -> str:
    """项目最近一段对话的语言模式（没有就 en）。"""
    from .. import sessions

    for f in sorted(sessions.sessions_dir(workdir).glob("*.jsonl"), reverse=True):
        try:
            head = json.loads(f.read_text(encoding="utf-8").split("\n", 1)[0])
            if head.get("lang") in ("zh", "en"):
                return head["lang"]
        except (OSError, ValueError):
            pass
    return "en"


def _copy(src, dst):
    _link(Path(src), Path(dst))
    return dst
