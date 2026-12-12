"""动效片段：剪辑单里写「哪个插件、哪个模板、填什么参数」，出片时由动效插件渲染成视频文件。

内核只管通用的部分，具体怎么画由插件决定（第一个是插件市场里的 Remotion，lev/plugins/market/remotion/）：

    剪辑单里   "motion": {"plugin": "remotion", "template": "title", "props": {"title": "…"}}
               模板是名字（小写字母、数字、-）：先找模板库 ~/lev/templates/<插件>/<名字>/template.tsx
               （所有项目共用，导入或做好的模板存在这里），没有就是插件自带的；
               或者项目里智能体自己写的 .lev/motion/<名字>.tsx
    渲染结果   media/motion/<模板>-<哈希>.mp4（整段）/ .webm（透明，VP9 alpha，做叠加层）
               哈希 = 插件 + 版本 + 模板（模板库和自写模板连内容）+ 参数 + 尺寸 + 帧数：什么都没变就直接用，变了换个新文件
    插件清单   metadata.lev.render：渲染命令（${CLAUDE_PLUGIN_ROOT} 等照常替换），任务是 stdin 上的一个 JSON：
               {"template", "props", "width", "height", "fps", "frames", "transparent", "out", "still", "concurrency"}
               模板库里的、自写的模板给绝对路径。stderr 打进度，最后一行 stdout 是 {"ok": true} 或 {"ok": false, "error"}。

整台机器同一时间只渲染一个（文件锁，浏览器很吃内存）；低优先级运行。
参数里写成 media/<文件>.svg|png|jpg|webp|gif|glb 的是项目里的图片或 3D 模型：检查时要真有这个文件，文件变了
哈希也跟着变（插件渲染时把文件交给模板，比如 3D Logo、产品展示台）。
"""

import hashlib
import json
import os
import re
import subprocess
from pathlib import Path

from . import machine, plugins
from .locks import lock
from .projects import LEV_HOME

FPS = 30
_NAME = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
_PLUGIN = re.compile(r"[A-Za-z0-9_-]{1,40}")
_FILE = re.compile(r"media/.+\.(svg|png|jpe?g|webp|gif|glb)", re.I)  # 参数里指向项目图片、3D 模型的写法
MAX_PROPS = 8000  # 参数 JSON 最多多少字
TIMEOUT = 1800


class MotionError(Exception):
    pass


def custom_dir(workdir) -> Path:
    return Path(workdir) / ".lev" / "motion"


def library_dir(plugin: str) -> Path:
    """模板库：所有项目共用，一个模板一个文件夹（template.tsx、template.json、预览图）。"""
    return LEV_HOME / "templates" / plugin


def library_file(plugin: str, name: str) -> Path | None:
    f = library_dir(plugin) / name / "template.tsx"
    return f if _NAME.fullmatch(name) and f.is_file() else None


def _source_file(workdir, spec: dict) -> Path | None:
    """模板对应的文件（模板库或项目里自写的）；插件自带的 -> None。"""
    t = spec["template"]
    return library_file(spec["plugin"], t) if _NAME.fullmatch(t) else _custom(workdir, t)


def clean(raw, workdir, where: str, errors: list[str]) -> dict | None:
    """检查剪辑单里的 "motion"，整理成 {"plugin", "template", "props"}；有问题记进 errors 返回 None。"""
    if not isinstance(raw, dict):
        errors.append(f'{where}: motion must be {{"plugin": …, "template": …, "props": {{…}}}}.')
        return None
    plugin = str(raw.get("plugin") or "").strip()
    template = str(raw.get("template") or "").strip().replace("\\", "/")
    props = raw.get("props") if raw.get("props") is not None else {}
    if not _PLUGIN.fullmatch(plugin):
        errors.append(f"{where}: motion needs the plugin that renders it (e.g. \"remotion\").")
        return None
    if plugin_info(plugin) is None:
        errors.append(f"{where}: the motion plugin {plugin!r} is not installed or is turned off "
                      "(the user can install it from the plugin market).")
        return None
    if not _NAME.fullmatch(template):
        f = _custom(workdir, template)
        if f is None:
            errors.append(f"{where}: template {template!r} is neither a template name of the plugin nor a file "
                          "in .lev/motion/.")
            return None
        template = f.relative_to(Path(workdir).resolve()).as_posix()
    if not isinstance(props, dict):
        errors.append(f"{where}: motion props must be an object.")
        return None
    if len(json.dumps(props, ensure_ascii=False)) > MAX_PROPS:
        errors.append(f"{where}: motion props are too long (at most {MAX_PROPS} characters as JSON).")
        return None
    for k, v in props.items():
        if isinstance(v, str) and _FILE.fullmatch(v.strip()) and _media_file(workdir, v.strip()) is None:
            errors.append(f"{where}: motion props.{k}: there is no file {v.strip()} in the project.")
            return None
    return {"plugin": plugin, "template": template, "props": props}


def _custom(workdir, template: str) -> Path | None:
    root = custom_dir(workdir).resolve()
    p = (Path(workdir) / template.removeprefix("./")).resolve()
    if p.is_relative_to(root) and p.is_file() and p.suffix in (".tsx", ".jsx", ".ts", ".js"):
        return p
    return None


def plugin_info(name: str) -> dict | None:
    return plugins.renderer(name)


def frames_for(dur: float) -> int:
    return max(1, round(dur * FPS))


def _media_file(workdir, rel: str) -> Path | None:
    """参数里的 media/… 文件（图片、3D 模型）：在项目的 media/ 里、是文件才算。"""
    root = (Path(workdir) / "media").resolve()
    p = (Path(workdir) / rel).resolve()
    return p if p.is_relative_to(root) and p.is_file() else None


def target(workdir, spec: dict, W: int, H: int, frames: int, transparent: bool) -> str:
    """渲染结果放哪：media/motion/<模板>-<哈希>.mp4|.webm（相对项目）。"""
    info = plugin_info(spec["plugin"]) or {}
    key = {"spec": spec, "w": W, "h": H, "fps": FPS, "frames": frames, "alpha": transparent,
           "version": info.get("version")}
    f = _source_file(workdir, spec)
    if f is not None:
        key["source"] = hashlib.sha256(f.read_bytes()).hexdigest()
    files = {}
    for v in (spec.get("props") or {}).values():  # 图片、模型换了（同名新文件）就重新渲染
        if isinstance(v, str) and _FILE.fullmatch(v.strip()) and (img := _media_file(workdir, v.strip())):
            st = img.stat()
            files[v.strip()] = f"{st.st_size}-{st.st_mtime_ns}"
    if files:
        key["files"] = files
    digest = hashlib.sha256(json.dumps(key, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]
    stem = re.sub(r"[^A-Za-z0-9-]+", "-", Path(spec["template"]).stem).strip("-")[:30] or "motion"
    return f"media/motion/{stem}-{digest}.{'webm' if transparent else 'mp4'}"


def _job(workdir, spec: dict, W: int, H: int, frames: int, transparent: bool, out: Path, still=None) -> None:
    info = plugin_info(spec["plugin"])
    if info is None:
        raise MotionError(f"The motion plugin {spec['plugin']!r} is not installed or is turned off.")
    template = spec["template"]
    f = _source_file(workdir, spec)
    if f is not None:
        template = str(f)
    elif not _NAME.fullmatch(template):
        raise MotionError(f"The motion template {template} is no longer in .lev/motion/.")
    job = {"template": template, "props": spec.get("props") or {}, "width": W, "height": H, "fps": FPS,
           "frames": frames, "transparent": transparent, "out": str(out), "still": still,
           "concurrency": max(1, machine.profile().get("jobs") or 1)}
    env = {**os.environ, **(info.get("env") or {})}
    LEV_HOME.mkdir(parents=True, exist_ok=True)
    with open(LEV_HOME / "motion.lock", "w") as lk:
        lock(lk)
        try:
            r = subprocess.run(machine.cmd(info["cmd"]), input=json.dumps(job, ensure_ascii=False), text=True,
                               capture_output=True, timeout=TIMEOUT, env=env, cwd=str(workdir),
                               encoding="utf-8", errors="replace")
        except subprocess.TimeoutExpired:
            raise MotionError(f"Rendering motion {spec['template']} took more than {TIMEOUT // 60} minutes and was "
                              "stopped: make it shorter or simpler, or try again when the computer is less busy.") from None
        except OSError as e:
            raise MotionError(f"The motion plugin {spec['plugin']} failed: {e}") from None
    last = (r.stdout.strip().splitlines() or [""])[-1]
    try:
        res = json.loads(last)
    except ValueError:
        res = {"ok": False, "error": (r.stderr or r.stdout).strip()[-1500:] or
               ("it was killed while rendering, most likely because the computer ran out of memory: try again when nothing "
                "else is rendering, or make the graphic simpler" if r.returncode in (-9, 137) else f"exit code {r.returncode}")}
    if r.returncode != 0 or not res.get("ok") or not out.is_file():
        raise MotionError(f"Rendering motion {spec['template']} failed: {res.get('error') or 'no file came out'}")


def ensure(workdir, spec: dict, rel: str, W: int, H: int, frames: int, transparent: bool) -> Path:
    """rel 已经渲染好就直接用，不然现在渲染（写到临时名，完了再换上，半截文件不会被当成素材）。"""
    workdir = Path(workdir)
    out = workdir / rel
    if out.is_file():
        return out
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(f".{out.stem}.part{out.suffix}")
    try:
        _job(workdir, spec, W, H, frames, transparent, tmp)
        os.replace(tmp, out)
    finally:
        tmp.unlink(missing_ok=True)
    return out


def still(workdir, spec: dict, W: int, H: int, frames: int, at: int, out: Path, transparent: bool = False) -> Path:
    """渲染一帧 PNG（给智能体看效果）。"""
    out.parent.mkdir(parents=True, exist_ok=True)
    _job(workdir, spec, W, H, frames, transparent, out, still=at)
    return out
