"""知识库：做视频的门道（故事和脚本、镜头、AI 提示词、剪辑、声音、字幕、动效、色彩、平台、爆款形式、制作流程、爆款拆解），
给智能体查（knowledge 插件：kb_search / kb_read / kb_map / kb_save），给人看（网页的知识图谱、`lev knowledge`）。

笔记（每个文件夹都能直接用 Obsidian 打开）：
    lev/plugins/<插件>/notes/<id>.md   插件带的笔记：清单里写 metadata.lev.knowledge = {"notes": "notes",
                                       "sources": "sources.json"}。内置的 knowledge 插件带的是开拍自己写的做片知识
    ~/lev/knowledge/notes/<id>.md       用户和智能体自己加的（kb_save：拆过的爆款、做片心得）；和插件的同名时以这里为准
一篇笔记：
    ---
    id: shot-sizes                      和文件名一样：小写英文、数字、连字符
    title: 景别
    title_en: Shot sizes
    topic: camera                       TOPICS 里的一个
    tags: [构图, 镜头]
    sources: [owner/repo, owner/repo/path/file.md]
    ---
    中文正文；链接别的笔记写 [[id]] 或 [[id|显示的字]]
    <!-- en -->
    English body, same links
资料（开源仓库，只放文字）：
    插件的 sources.json                 推荐的资料 {"sources": [{repo, topics, about, license}]}
    ~/lev/knowledge/sources/<owner>__<repo>/   `lev knowledge fetch` 下载的（浅克隆，只检出文字：不要视频、图片、字体、模型）
    ~/lev/knowledge/sources.lock.json   下载了哪些：版本、许可、时间、文件数
全文索引（SQLite FTS5；中文按相邻两个字切开）：
    ~/lev/knowledge/notes.sqlite        笔记的，笔记一变就自动重建（删掉也会重建）
    ~/lev/knowledge/sources.sqlite      资料的，下载完（fetch）或 `lev knowledge index` 时整个重建，建好再换上
资料的许可各不相同：只在本机读、学。开拍发布的笔记是我们自己写的，注明出处，不照抄。
"""

from __future__ import annotations

import contextlib
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import time
import zlib
from datetime import datetime
from pathlib import Path

from .projects import LEV_HOME

KB_HOME = LEV_HOME / "knowledge"
USER_NOTES = KB_HOME / "notes"
SOURCES_DIR = KB_HOME / "sources"
LOCK = KB_HOME / "sources.lock.json"
NOTES_INDEX = KB_HOME / "notes.sqlite"
SOURCES_INDEX = KB_HOME / "sources.sqlite"
INDEX_VERSION = 2

# 主题：笔记按它分组上色（网页图谱、命令行）。颜色在深色背景上要分得清
TOPICS = {
    "story": {"zh": "故事与脚本", "en": "Story & script", "color": "#f2b84b"},
    "camera": {"zh": "镜头语言", "en": "Shots & camera", "color": "#5aa9f2"},
    "prompt": {"zh": "AI 生成提示词", "en": "AI prompting", "color": "#b98cf2"},
    "edit": {"zh": "剪辑与节奏", "en": "Editing & pacing", "color": "#4fd1a5"},
    "sound": {"zh": "声音与音乐", "en": "Sound & music", "color": "#f27d72"},
    "text": {"zh": "字幕与文字", "en": "Text & captions", "color": "#e9e46f"},
    "motion": {"zh": "动效与包装", "en": "Motion graphics", "color": "#f28fc6"},
    "color": {"zh": "色彩与风格", "en": "Color & look", "color": "#f59e5b"},
    "platform": {"zh": "平台与运营", "en": "Platforms & growth", "color": "#7fd4f2"},
    "format": {"zh": "爆款形式", "en": "Formats & genres", "color": "#a3d96c"},
    "workflow": {"zh": "制作流程", "en": "Production workflow", "color": "#c9c9d6"},
    "viral": {"zh": "爆款拆解", "en": "Breakdowns", "color": "#ff6b8b"},
}
ID = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
LINK = re.compile(r"\[\[([^\]|#\n]+)(?:#[^\]|\n]*)?(?:\|([^\]\n]*))?\]\]")
EN_MARK = "<!-- en -->"
# 下载资料时不检出的文件（只要文字）
SKIP = ["*.mp4", "*.mov", "*.m4v", "*.webm", "*.mkv", "*.avi", "*.gif", "*.png", "*.jpg", "*.jpeg", "*.webp", "*.avif",
        "*.bmp", "*.tif", "*.tiff", "*.psd", "*.ai", "*.sketch", "*.fig", "*.mp3", "*.wav", "*.m4a", "*.aac", "*.flac",
        "*.ogg", "*.opus", "*.ttf", "*.otf", "*.woff", "*.woff2", "*.eot", "*.zip", "*.tar", "*.gz", "*.tgz", "*.7z",
        "*.rar", "*.pdf", "*.bin", "*.onnx", "*.pt", "*.pth", "*.safetensors", "*.ckpt", "*.npy", "*.npz", "*.h5",
        "*.glb", "*.gltf", "*.fbx", "*.obj", "*.blend", "*.usdz", "*.exr", "*.hdr", "*.dmg", "*.exe", "*.dll", "*.so",
        "*.dylib", "*.jar", "*.apk", "*.ipa", "*.wasm", "*.svg", "*.ico", "*.icns", "*.min.js", "*.map", "*.lock",
        "package-lock.json", "pnpm-lock.yaml", "yarn.lock", "bun.lockb", "node_modules/", "dist/", "build/", ".next/"]
TEXT = {".md", ".mdx", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".csv", ".tsv", ".toml", ".py", ".js", ".mjs",
        ".cjs", ".ts", ".tsx", ".jsx", ".html", ".css", ".sh", ".srt", ".vtt", ".ass", ".cube", ".xml", ".rst", ".org"}
# what search looks through, in this order (code and .cube files are kept to read, not searched)
INDEXED = {".md": 0, ".mdx": 0, ".txt": 1, ".rst": 1, ".org": 1, ".yaml": 1, ".yml": 1, ".json": 2, ".jsonl": 2,
           ".csv": 2, ".tsv": 2}
MAX_FILE = 1_500_000  # bytes: bigger text files aren't searched (.json: 400 KB)
MAX_REPO = 6_000_000  # bytes searched per source at most (documents first)
# not searched: repo housekeeping, instructions for coding agents, translations other than Chinese and English
SKIP_NAMES = re.compile(r"(?i)^(changelog|license|licence|copying|code_of_conduct|security|contributing|agents\.md|"
                        r"claude\.md|gemini\.md|copilot-instructions)|[._-](ja|ja-jp|ko|ko-kr|es|es-es|fr|de|pt|pt-br|"
                        r"ru|it|vi|th|tr|ar)\.mdx?$|[._-](ja|ja-jp|ko|ko-kr|ru)[._-]")  # searched, not matched
SKIP_DIRS = {".github", "test", "tests", "__tests__", "fixtures", "node_modules", "dist", "build", "vendor", "ja",
             "ja-jp", "ko", "ko-kr", "es", "fr", "de", "pt", "pt-br", "ru", "it", "vi", "th", "tr", "ar"}
STOP = {"a", "an", "the", "of", "in", "on", "at", "to", "for", "and", "or", "with", "how", "what", "is", "are", "do",
        "does", "i", "my", "your", "it", "this", "that", "be", "by", "from", "as", "about", "into"}
CHUNK = 1400  # characters per searchable piece of a source file


class KnowledgeError(ValueError):
    pass


# ---------- notes ----------

def _front(text: str) -> tuple[dict, str]:
    """Front matter (the simple YAML the notes use: key: value, key: [a, b], key: then "- item" lines) and the rest."""
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end < 0:
        return {}, text
    meta: dict = {}
    key = None
    for line in text[3:end].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", line)
        if m:
            key, val = m.group(1), m.group(2).strip()
            if val.startswith("[") and val.endswith("]"):
                meta[key] = [v.strip().strip("'\"") for v in val[1:-1].split(",") if v.strip()]
            elif val == "":
                meta[key] = []
            else:
                meta[key] = val.strip("'\"")
        elif key and line.strip().startswith("- ") and isinstance(meta.get(key), list):
            meta[key].append(line.strip()[2:].strip().strip("'\""))
    rest = text[end + 4:]
    return meta, rest[1:] if rest.startswith("\n") else rest


def parse(path: Path, origin: str = "user") -> dict | None:
    """A note file -> {id, title, title_en, topic, tags, sources, zh, en, links, path, origin}; None if it isn't one."""
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    meta, body = _front(text)
    nid = str(meta.get("id") or path.stem).strip().lower()
    if not ID.fullmatch(nid):
        return None
    zh, _, en = body.partition(EN_MARK)
    zh, en = zh.strip(), en.strip()
    links = []
    for m in LINK.finditer(body):
        t = m.group(1).strip().lower()
        if ID.fullmatch(t) and t != nid and t not in links:
            links.append(t)
    as_list = lambda v: [str(x) for x in v] if isinstance(v, list) else [str(v)] if v else []  # noqa: E731
    topic = str(meta.get("topic") or "").strip()
    return {"id": nid, "title": str(meta.get("title") or meta.get("title_en") or nid),
            "title_en": str(meta.get("title_en") or meta.get("title") or nid),
            "topic": topic if topic in TOPICS else "workflow", "tags": as_list(meta.get("tags")),
            "sources": as_list(meta.get("sources")), "zh": zh or en, "en": en or zh, "links": links,
            "path": str(path), "origin": origin, "mtime": path.stat().st_mtime}


def _plugin_dirs() -> list[tuple[str, Path | None, Path | None]]:
    """(plugin, notes folder, sources.json) of every plugin that brings knowledge (metadata.lev.knowledge)."""
    from . import plugins

    out = []
    for m, root, _ in plugins._read_manifests():  # noqa: SLF001
        k = ((m.get("metadata") or {}).get("lev") or {}).get("knowledge")
        if not isinstance(k, dict):
            continue
        notes = root / k["notes"] if k.get("notes") else None
        src = root / k["sources"] if k.get("sources") else None
        out.append((m["name"], notes if notes and notes.is_dir() else None, src if src and src.is_file() else None))
    return out


def notes() -> dict[str, dict]:
    """Every note by id: the plugins' first, then the user's (~/lev/knowledge/notes), which win on the same id."""
    out: dict[str, dict] = {}
    dirs = [(name, d) for name, d, _ in _plugin_dirs() if d] + [("user", USER_NOTES)]
    for origin, d in dirs:
        if not d.is_dir():
            continue
        for p in sorted(d.rglob("*.md")):
            n = parse(p, origin)
            if n:
                out[n["id"]] = n
    return out


def title(n: dict, lang: str) -> str:
    return n["title"] if lang == "zh" else n["title_en"]


def body(n: dict, lang: str) -> str:
    return n["zh"] if lang == "zh" else n["en"]


def read(ref: str, lang: str = "en", max_chars: int = 12000) -> dict:
    """A note (its id) or a file of a downloaded source (owner/repo/path): what the agent and the page show."""
    ref = str(ref or "").strip()
    all_ = notes()
    n = all_.get(ref.lower())
    if n:
        linked = [{"id": i, "title": title(all_[i], lang), "topic": all_[i]["topic"]} for i in n["links"] if i in all_]
        back = [{"id": o["id"], "title": title(o, lang), "topic": o["topic"]} for o in all_.values() if n["id"] in o["links"]]
        return {"kind": "note", "id": n["id"], "title": title(n, lang), "topic": n["topic"],
                "topic_name": TOPICS[n["topic"]]["zh" if lang == "zh" else "en"], "tags": n["tags"],
                "sources": n["sources"], "origin": n["origin"], "text": body(n, lang)[:max_chars],
                "links": linked, "backlinks": back}
    path = _source_file(ref)
    if path:
        text = path.read_text(encoding="utf-8", errors="replace")
        repo = "/".join(ref.split("/")[:2])
        return {"kind": "source", "id": ref, "title": ref, "repo": repo, "license": _lock().get(repo, {}).get("license"),
                "text": text[:max_chars] + ("\n…(cut; the file is longer)" if len(text) > max_chars else "")}
    raise KnowledgeError(f"No note or source file {ref!r}. Search with kb_search first.")


def _source_file(ref: str) -> Path | None:
    parts = [p for p in ref.split("/") if p]
    if len(parts) < 3 or any(p in ("..", ".") for p in parts):
        return None
    root = SOURCES_DIR / f"{parts[0]}__{parts[1]}"
    path = root.joinpath(*parts[2:])
    try:
        path.resolve().relative_to(root.resolve())
    except (ValueError, OSError):
        return None
    return path if path.is_file() else None


def slug(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")[:60]
    return s or f"note-{datetime.now().strftime('%Y%m%d-%H%M%S')}"


def save(title_: str, text: str, topic: str = "viral", title_en: str = "", text_en: str = "", tags=None,
         sources=None, nid: str = "") -> dict:
    """Write a note of the user's / agent's own into ~/lev/knowledge/notes (a breakdown, a lesson). Same id: replaced."""
    if not str(title_ or "").strip() or not str(text or "").strip():
        raise KnowledgeError("A note needs a title and some text.")
    if topic not in TOPICS:
        raise KnowledgeError(f"topic must be one of: {', '.join(TOPICS)}")
    nid = (nid or slug(title_en or title_)).lower()
    if not ID.fullmatch(nid):
        raise KnowledgeError("id: lowercase letters, digits and hyphens.")
    esc = lambda s: str(s).replace("\n", " ").strip()  # noqa: E731
    lst = lambda v: "[" + ", ".join(esc(x).replace(",", " ") for x in (v or []) if str(x).strip()) + "]"  # noqa: E731
    head = (f"---\nid: {nid}\ntitle: {esc(title_)}\ntitle_en: {esc(title_en or title_)}\ntopic: {topic}\n"
            f"tags: {lst(tags)}\nsources: {lst(sources)}\nsaved: {datetime.now().isoformat(timespec='seconds')}\n---\n")
    USER_NOTES.mkdir(parents=True, exist_ok=True)
    path = USER_NOTES / f"{nid}.md"
    path.write_text(head + str(text).strip() + (f"\n\n{EN_MARK}\n{str(text_en).strip()}\n" if str(text_en or "").strip() else "\n"),
                    encoding="utf-8")
    return parse(path, "user")


# ---------- the graph ----------

def graph(lang: str = "en", with_sources: bool = True) -> dict:
    """Nodes and links for the page's map: notes (by topic), and the source repos notes cite."""
    all_ = notes()
    nodes, links, seen = [], [], set()
    lock = _lock()
    for n in all_.values():
        nodes.append({"id": n["id"], "label": title(n, lang), "topic": n["topic"], "kind": "note",
                      "origin": n["origin"], "tags": n["tags"]})
        for t in n["links"]:
            if t in all_:
                key = tuple(sorted((n["id"], t)))
                if key not in seen:
                    seen.add(key)
                    links.append({"source": key[0], "target": key[1], "kind": "link"})
    if with_sources:
        listed = {x["repo"]: x for x in sources_list()}
        repos: dict[str, int] = {}
        for n in all_.values():
            for s in n["sources"]:
                repo = "/".join(s.split("/")[:2]).strip()
                if repo.count("/") != 1:
                    continue
                sid = f"src:{repo}"
                if sid not in repos:
                    repos[sid] = 0
                    info = lock.get(repo) or {}
                    nodes.append({"id": sid, "label": repo, "topic": "", "kind": "source",
                                  "license": info.get("license") or (listed.get(repo) or {}).get("license"),
                                  "about": info.get("about") or (listed.get(repo) or {}).get("about") or "",
                                  "url": f"https://github.com/{repo}", "fetched": repo in lock})
                repos[sid] += 1
                key = (n["id"], sid)
                if key not in seen:
                    seen.add(key)
                    links.append({"source": n["id"], "target": sid, "kind": "source"})
    degree: dict[str, int] = {}
    for l in links:
        degree[l["source"]] = degree.get(l["source"], 0) + 1
        degree[l["target"]] = degree.get(l["target"], 0) + 1
    for nd in nodes:
        nd["degree"] = degree.get(nd["id"], 0)
    topics = [{"id": k, "name": v["zh" if lang == "zh" else "en"], "color": v["color"],
               "notes": sum(1 for n in all_.values() if n["topic"] == k)} for k, v in TOPICS.items()]
    return {"nodes": nodes, "links": links, "topics": topics, "notes": len(all_),
            "sources": {"listed": len(sources_list()), "fetched": len(lock)}}


# ---------- sources ----------

def sources_list() -> list[dict]:
    """The recommended sources of every plugin that brings knowledge (sources.json), each once."""
    out, seen = [], set()
    for name, _, path in _plugin_dirs():
        if not path:
            continue
        try:
            items = json.loads(path.read_text(encoding="utf-8")).get("sources") or []
        except (OSError, ValueError, AttributeError):
            continue
        for s in items:
            repo = str(s.get("repo") or "")
            if repo.count("/") == 1 and repo not in seen:
                seen.add(repo)
                out.append({**s, "plugin": name})
    return out


def _lock() -> dict:
    try:
        return json.loads(LOCK.read_text(encoding="utf-8")).get("repos") or {}
    except (OSError, ValueError, AttributeError):
        return {}


def _write_lock(repos: dict) -> None:
    KB_HOME.mkdir(parents=True, exist_ok=True)
    tmp = LOCK.with_suffix(".tmp")
    tmp.write_text(json.dumps({"format": "lev.knowledge-lock@1", "repos": repos}, ensure_ascii=False, indent=1),
                   encoding="utf-8")
    os.replace(tmp, LOCK)


def _license(root: Path, fallback) -> str | None:
    """Which license a downloaded repo is under, from its LICENSE file (else what the list says)."""
    for p in sorted(root.glob("*")):
        if p.is_file() and re.match(r"(?i)(licen[cs]e|copying)(\.|$)", p.name):
            head = p.read_text(encoding="utf-8", errors="replace")[:3000]
            for pat, name in ((r"MIT License|Permission is hereby granted, free of charge", "MIT"),
                              (r"Apache License,?\s+Version 2", "Apache-2.0"),
                              (r"GNU AFFERO GENERAL PUBLIC LICENSE", "AGPL-3.0"),
                              (r"GNU LESSER GENERAL PUBLIC LICENSE", "LGPL"),
                              (r"GNU GENERAL PUBLIC LICENSE\s+Version 3", "GPL-3.0"),
                              (r"GNU GENERAL PUBLIC LICENSE", "GPL"),
                              (r"CC0|Creative Commons Zero|No Copyright", "CC0-1.0"),
                              (r"Attribution-NonCommercial", "CC-BY-NC"),
                              (r"Attribution-ShareAlike", "CC-BY-SA"),
                              (r"Creative Commons Attribution", "CC-BY"),
                              (r"Redistribution and use in source and binary forms", "BSD"),
                              (r"This is free and unencumbered software released into the public domain", "Unlicense"),
                              (r"ISC License", "ISC")):
                if re.search(pat, head, re.I):
                    return name
            return "other"
    return str(fallback).upper() if fallback else None


def _git(*args, cwd: Path | None = None, timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout,
                          env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def fetch(repos: list[str] | None = None, log=print) -> dict:
    """Download (or update) the recommended sources, text only: a shallow clone of each, without videos, images,
    fonts or models. repos: only these (owner/repo), else all of the list. Returns {done, failed}."""
    if not shutil.which("git"):
        raise KnowledgeError("git isn't installed: it's needed to download the sources.")
    listed = {s["repo"]: s for s in sources_list()}
    todo = repos or list(listed)
    SOURCES_DIR.mkdir(parents=True, exist_ok=True)
    done, failed = [], []
    for i, repo in enumerate(todo, 1):
        if repo.count("/") != 1 or not re.fullmatch(r"[\w.-]+/[\w.-]+", repo):
            failed.append({"repo": repo, "error": "not owner/repo"})
            continue
        dest = SOURCES_DIR / repo.replace("/", "__")
        log(f"[{i}/{len(todo)}] {repo}")
        try:
            if (dest / ".git").is_dir():
                r = _git("fetch", "--depth", "1", "origin", "HEAD", cwd=dest)
                if r.returncode == 0:
                    r = _git("reset", "--hard", "FETCH_HEAD", cwd=dest)
            else:
                if dest.exists():
                    shutil.rmtree(dest)
                r = _git("clone", "--depth", "1", "--filter=blob:none", "--no-checkout",
                         f"https://github.com/{repo}.git", str(dest))
                if r.returncode == 0:
                    _git("sparse-checkout", "init", "--no-cone", cwd=dest)
                    (dest / ".git" / "info").mkdir(parents=True, exist_ok=True)
                    (dest / ".git" / "info" / "sparse-checkout").write_text(
                        "/*\n" + "".join(f"!{p}\n" for p in SKIP), encoding="utf-8")
                    r = _git("checkout", cwd=dest, timeout=900)
            if r.returncode != 0:
                raise KnowledgeError((r.stderr or r.stdout).strip()[-300:] or "git failed")
            commit = _git("rev-parse", "HEAD", cwd=dest).stdout.strip()
            files = [p for p in dest.rglob("*") if p.is_file() and ".git" not in p.parts]
            lock = _lock()  # another download may have added some meanwhile
            lock[repo] = {"commit": commit, "license": _license(dest, (listed.get(repo) or {}).get("license")),
                          "topics": (listed.get(repo) or {}).get("topics") or [],
                          "about": (listed.get(repo) or {}).get("about") or "",
                          "fetched": datetime.now().isoformat(timespec="seconds"), "files": len(files),
                          "bytes": sum(p.stat().st_size for p in files)}
            done.append(repo)
            _write_lock(lock)
        except (KnowledgeError, subprocess.SubprocessError, OSError) as e:
            failed.append({"repo": repo, "error": str(e)[-300:]})
            log(f"  failed: {str(e)[-200:]}")
    chunks = index_sources(log) if done else None
    return {"done": done, "failed": failed, "chunks": chunks}


# ---------- search ----------

_CJK = re.compile(r"[㐀-鿿豈-﫿]+")
_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9_'-]*")


def _terms(text: str) -> list[str]:
    """Words for the index: Latin words lowercased; Chinese as overlapping pairs of characters (单字也留着)."""
    out = [w.lower() for w in _WORD.findall(text)]
    for run in _CJK.findall(text):
        out += [run] if len(run) == 1 else [run[i:i + 2] for i in range(len(run) - 1)]
    return out


def _notes_db() -> sqlite3.Connection:
    KB_HOME.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(NOTES_INDEX, timeout=30)
    db.execute("CREATE TABLE IF NOT EXISTS meta (k TEXT PRIMARY KEY, v TEXT)")
    db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS notes USING fts5(words, ref UNINDEXED, title UNINDEXED, "
               "topic UNINDEXED, lang UNINDEXED, raw UNINDEXED, tokenize='unicode61')")
    return db


def _meta(db, k: str) -> str:
    row = db.execute("SELECT v FROM meta WHERE k = ?", (k,)).fetchone()
    return row[0] if row else ""


def _notes_sig(all_: dict) -> str:
    h = hashlib.sha1()
    for n in sorted(all_.values(), key=lambda n: n["path"]):
        h.update(f"{n['path']}\0{n['mtime']}\n".encode())
    return f"{INDEX_VERSION}:{len(all_)}:{h.hexdigest()}"


def _chunks(text: str) -> list[str]:
    """A source file cut into searchable pieces, at headings and blank lines where it can."""
    parts, cur = [], ""
    for block in re.split(r"\n(?=#{1,4} )|\n\s*\n", text):
        if len(cur) + len(block) > CHUNK and cur:
            parts.append(cur)
            cur = ""
        while len(block) > CHUNK * 2:
            parts.append(block[:CHUNK])
            block = block[CHUNK:]
        cur = f"{cur}\n\n{block}" if cur else block
    if cur.strip():
        parts.append(cur)
    return [p.strip() for p in parts if p.strip()]


def reindex(force: bool = False, sources: bool = False, log=None) -> dict:
    """Bring the notes' index up to date (rebuilt when a note changed; cheap). sources (or force): rebuild the
    sources' index too (a minute or two; fetch does it after downloading)."""
    all_ = notes()
    sig = _notes_sig(all_)
    counts = {"notes": None, "sources": None}
    db = _notes_db()
    try:
        with db:
            if force or _meta(db, "notes") != sig:
                db.execute("DELETE FROM notes")
                for n in all_.values():
                    for lang in ("zh", "en"):
                        if lang == "en" and n["en"] == n["zh"]:
                            continue
                        t = title(n, lang)
                        text = body(n, lang)
                        # the title, tags and id count twice
                        words = " ".join(_terms(f"{t} {' '.join(n['tags'])} {n['id'].replace('-', ' ')} {t} {text}"))
                        db.execute("INSERT INTO notes VALUES (?, ?, ?, ?, ?, ?)", (words, n["id"], t, n["topic"], lang, text))
                db.execute("INSERT OR REPLACE INTO meta VALUES ('notes', ?)", (sig,))
                counts["notes"] = len(all_)
    finally:
        db.close()
    if sources or (force and LOCK.exists()):
        counts["sources"] = index_sources(log)
    return counts


def _source_files(root: Path) -> list[Path]:
    """The files of a downloaded source that search looks through: documents first, up to MAX_REPO bytes."""
    files = []
    for p in root.rglob("*"):
        ext = p.suffix.lower()
        if ext not in INDEXED or ".git" in p.parts or SKIP_NAMES.search(p.name) or not p.is_file():
            continue
        if SKIP_DIRS & set(p.relative_to(root).parts[:-1]):
            continue
        size = p.stat().st_size
        if size > (400_000 if ext == ".json" else MAX_FILE) or size < 40:
            continue
        files.append((INDEXED[ext], len(p.relative_to(root).parts), str(p), size))
    out, budget = [], MAX_REPO
    for _, _, path, size in sorted(files):
        if size <= budget:
            budget -= size
            out.append(Path(path))
    return out


def index_sources(log=None) -> int:
    """Rebuild the sources' index from what is downloaded (into a new file, swapped in when it's done).
    The text is kept once, compressed; the index holds only the search words (contentless FTS5)."""
    KB_HOME.mkdir(parents=True, exist_ok=True)
    tmp = SOURCES_INDEX.with_name(f"sources.{os.getpid()}.tmp")
    tmp.unlink(missing_ok=True)
    db = sqlite3.connect(tmp)
    n_chunks = 0
    try:
        db.execute("CREATE TABLE meta (k TEXT PRIMARY KEY, v TEXT)")
        db.execute("CREATE TABLE chunk (id INTEGER PRIMARY KEY, ref TEXT, title TEXT, topic TEXT, raw BLOB)")
        db.execute("CREATE VIRTUAL TABLE src USING fts5(words, content='', tokenize='unicode61')")
        with db:
            for repo, info in _lock().items():
                root = SOURCES_DIR / repo.replace("/", "__")
                if not root.is_dir():
                    continue
                if log:
                    log(f"indexing {repo}")
                topics = ",".join(info.get("topics") or [])
                for p in _source_files(root):
                    try:
                        text = p.read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        continue
                    rel = p.relative_to(root).as_posix()
                    for chunk in _chunks(text):
                        head = re.match(r"#{1,4} (.+)", chunk)
                        t = f"{repo} · {rel}" + (f" · {head.group(1)[:80]}" if head else "")
                        cur = db.execute("INSERT INTO chunk (ref, title, topic, raw) VALUES (?, ?, ?, ?)",
                                         (f"{repo}/{rel}", t, topics, zlib.compress(chunk.encode("utf-8"), 6)))
                        db.execute("INSERT INTO src (rowid, words) VALUES (?, ?)",
                                   (cur.lastrowid, " ".join(_terms(f"{rel} {chunk}"))))
                        n_chunks += 1
            db.execute("INSERT INTO meta VALUES ('version', ?)", (str(INDEX_VERSION),))
            db.execute("INSERT INTO meta VALUES ('built', ?)", (datetime.now().isoformat(timespec="seconds"),))
            db.execute("INSERT INTO meta VALUES ('chunks', ?)", (str(n_chunks),))
        db.execute("INSERT INTO src(src) VALUES ('optimize')")
        db.commit()
    except BaseException:
        db.close()
        tmp.unlink(missing_ok=True)
        raise
    db.close()
    os.replace(tmp, SOURCES_INDEX)
    return n_chunks


def _snippet(raw: str, words: list[str], width: int = 220) -> str:
    low = raw.lower()
    at = min((i for i in (low.find(w) for w in words if len(w) > 1) if i >= 0), default=0)
    start = max(0, at - width // 3)
    s = raw[start:start + width].replace("\n", " ")
    return ("…" if start else "") + s.strip() + ("…" if start + width < len(raw) else "")


def _query(query: str) -> tuple[list[str], str]:
    words = list(dict.fromkeys(_terms(query)))
    words = [w for w in words if w not in STOP] or words
    return words, " OR ".join('"' + w.replace('"', "") + '"' for w in words[:40])


def search(query: str, lang: str = "", where: str = "all", topic: str = "", limit: int = 8) -> list[dict]:
    """Notes and pieces of downloaded sources that match, best first. where: all (notes first, then sources) /
    notes / sources; lang: zh / en (each note once, in this language); topic: only that topic."""
    words, q = _query(query)
    if not words:
        return []
    plain = [w for w in words if not _CJK.fullmatch(w)] + [w for w in words if _CJK.fullmatch(w)]
    limit = max(1, min(int(limit or 8), 50))
    hits_notes: list[dict] = []
    hits_src: list[dict] = []
    if where in ("all", "notes"):
        reindex()
        sql = "SELECT ref, title, topic, lang, raw, bm25(notes) FROM notes WHERE notes MATCH ?"
        args: list = [q]
        if topic:
            sql += " AND topic = ?"
            args.append(topic)
        db = _notes_db()
        try:
            rows = db.execute(sql + " ORDER BY bm25(notes) LIMIT ?", [*args, limit * 6]).fetchall()
        except sqlite3.OperationalError:
            rows = []
        finally:
            db.close()
        best: dict[str, tuple] = {}
        for ref, t, top, lg, raw, score in rows:
            have = best.get(ref)
            # the note once: in the asked language, at its best score in either
            if have is None or (lang and lg == lang and have[3] != lang):
                best[ref] = (ref, t, top, lg, raw, min(score, have[5]) if have else score)
        for ref, t, top, lg, raw, score in sorted(best.values(), key=lambda r: r[5]):
            hits_notes.append({"kind": "note", "ref": ref, "title": t, "topic": top, "lang": lg,
                               "snippet": _snippet(raw, plain), "score": round(-score, 3)})
    if where in ("all", "sources") and SOURCES_INDEX.exists():
        sql = ("SELECT c.ref, c.title, c.topic, c.raw, bm25(src) FROM src JOIN chunk c ON c.id = src.rowid "
               "WHERE src MATCH ?")
        args = [q]
        if topic:
            sql += " AND (',' || c.topic || ',') LIKE ?"
            args.append(f"%,{topic},%")
        db = sqlite3.connect(SOURCES_INDEX, timeout=30)
        try:
            rows = db.execute(sql + " ORDER BY bm25(src) LIMIT ?", [*args, limit * 15]).fetchall()
        except sqlite3.OperationalError:
            rows = []
        finally:
            db.close()
        seen: set[str] = set()
        per_repo: dict[str, int] = {}
        for ref, t, top, raw, score in rows:
            repo = "/".join(ref.split("/")[:2])
            if ref in seen or per_repo.get(repo, 0) >= 2:  # one piece per file, two files per source
                continue
            seen.add(ref)
            per_repo[repo] = per_repo.get(repo, 0) + 1
            try:
                text = zlib.decompress(raw).decode("utf-8", "replace")
            except zlib.error:
                continue
            hits_src.append({"kind": "source", "ref": ref, "title": t, "topic": top, "lang": "",
                             "snippet": _snippet(text, plain), "score": round(-score, 3)})
            if len(hits_src) >= limit:
                break
    if where != "all":
        return (hits_notes or hits_src)[:limit]
    # notes first; leave room for a few sources when there are both
    keep = min(len(hits_notes), max(limit - min(3, len(hits_src)), (limit + 1) // 2))
    return hits_notes[:keep] + hits_src[:limit - keep]


def sources_indexed() -> dict:
    """What the sources' index holds: {chunks, built} (empty when it hasn't been built)."""
    if not SOURCES_INDEX.exists():
        return {}
    with contextlib.closing(sqlite3.connect(SOURCES_INDEX, timeout=30)) as db:
        try:
            return {"chunks": int(_meta(db, "chunks") or 0), "built": _meta(db, "built"),
                    "bytes": SOURCES_INDEX.stat().st_size}
        except (sqlite3.OperationalError, ValueError):
            return {}


# ---------- overview ----------

def overview(lang: str = "en") -> dict:
    all_ = notes()
    lock = _lock()
    return {"notes": len(all_), "user_notes": sum(1 for n in all_.values() if n["origin"] == "user"),
            "topics": [{"id": k, "name": v["zh" if lang == "zh" else "en"],
                        "notes": sorted((title(n, lang) for n in all_.values() if n["topic"] == k))}
                       for k, v in TOPICS.items()],
            "sources_listed": len(sources_list()), "sources_fetched": len(lock),
            "sources_bytes": sum(int(v.get("bytes") or 0) for v in lock.values()),
            "sources_index": sources_indexed(), "home": str(KB_HOME)}


def note_map(lang: str = "en", topic: str = "") -> str:
    """Every note's id and title by topic, for the agent to browse (kb_map)."""
    all_ = notes()
    lines = []
    for k, v in TOPICS.items():
        if topic and k != topic:
            continue
        items = sorted((n for n in all_.values() if n["topic"] == k), key=lambda n: title(n, lang))
        if not items:
            continue
        lines.append(f"## {k} · {v['zh' if lang == 'zh' else 'en']} ({len(items)})")
        lines += [f"- {n['id']}: {title(n, lang)}" for n in items]
    return "\n".join(lines) or "No notes yet."


def stale_after(seconds: float) -> bool:
    """Has the download list not been refreshed for this long? (Nothing downloaded: False.)"""
    with contextlib.suppress(OSError):
        return time.time() - LOCK.stat().st_mtime > seconds
    return False
