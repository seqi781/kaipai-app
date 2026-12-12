"""出片时的中间画面留一份，下一版、下一次导出直接用：没改的段不用重新剪，字幕没改的那几秒不用重新烧。

    ~/lev/cache/render/<哈希>.mkv     一段剪好的画面和声音 / 做好转场、叠加层、字幕的一块画面（lev/cut.py 的 _piece）

哈希算进了会影响结果的一切：ffmpeg 的整条命令（时间、尺寸、滤镜、编码参数都在里面）、用到的素材（路径、大小、
修改时间）、字幕和查色表的内容、用的哪个 ffmpeg。有一样变了就是另一个哈希，不会拿错旧画面。
放在 ~/lev/ 下、所有项目共用一个总量上限：超了先删最久没用的，MAX_AGE 没用过的也删。整个文件夹随时可以删，只是下次慢。
LEV_RENDER_CACHE=0 关掉。
"""

import hashlib
import json
import os
import shutil
import time
import uuid
from pathlib import Path

from .projects import LEV_HOME

FOLDER = LEV_HOME / "cache" / "render"
MAX_MB = 2048  # 最多占这么多；磁盘紧、有存储上限（网页版）时更少
MAX_AGE = 7 * 86400  # 这么久没用过就删
VERSION = 1  # 中间文件的做法变了（命令里看不出来的那种）就加 1


def on() -> bool:
    return os.environ.get("LEV_RENDER_CACHE", "") != "0"


def stamp(path: Path) -> list:
    """一个素材的身份：路径、大小、修改时间（换了同名新文件也认得出）。"""
    st = Path(path).stat()
    return [str(path), st.st_size, st.st_mtime_ns]


def key(*parts) -> str:
    exe = shutil.which("ffmpeg")
    raw = json.dumps([VERSION, stamp(Path(exe)) if exe else None, *parts], ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def _same_or_copy(src: Path, dst: Path) -> None:
    """硬链接（不多占空间，原来的删了也不影响这一份）；不行就拷贝。"""
    try:
        os.link(src, dst)
    except OSError:
        shutil.copyfile(src, dst)


def take(k: str, dst: Path) -> bool:
    """有就放到 dst，返回 True。"""
    src = FOLDER / f"{k}.mkv"
    if not on() or not src.is_file():
        return False
    try:
        _same_or_copy(src, dst)
        os.utime(src)  # 刚用过：清理时最后才轮到它
        return True
    except OSError:
        dst.unlink(missing_ok=True)
        return False


def keep(k: str, made: Path) -> None:
    """刚做好的留一份。留不下（磁盘满等）不影响出片。"""
    if not on():
        return
    tmp = FOLDER / f".{uuid.uuid4().hex}.part"
    try:
        FOLDER.mkdir(parents=True, exist_ok=True)
        _same_or_copy(made, tmp)
        os.replace(tmp, FOLDER / f"{k}.mkv")
    except OSError:
        pass
    finally:
        tmp.unlink(missing_ok=True)  # 同一个文件的两个硬链接之间 replace 什么也不做，临时名会留下


def drop(keys) -> None:
    for k in keys:
        (FOLDER / f"{k}.mkv").unlink(missing_ok=True)


def _limit() -> int:
    """能占多少字节：MAX_MB；有存储上限的（网页版）不超过上限的十分之一。"""
    cap = MAX_MB * 2**20
    quota = os.environ.get("LEV_QUOTA_MB", "")
    if quota.isdigit() and int(quota) > 0:
        cap = min(cap, int(quota) * 2**20 // 10)
    return cap


def prune() -> None:
    """删掉太久没用的和超出上限的（每次出片之后做一次，很快）。磁盘紧时上限更低：剩下的空间加上缓存自己的，最多占四分之一。"""
    now, files = time.time(), []
    try:
        for f in FOLDER.iterdir():
            st = f.stat()
            if now - st.st_mtime > (3600 if f.name.startswith(".") else MAX_AGE):
                f.unlink(missing_ok=True)
            elif not f.name.startswith("."):
                files.append((st.st_mtime, st.st_size, f))
        used = sum(x[1] for x in files)
        cap = min(_limit(), (used + shutil.disk_usage(FOLDER).free) // 4)
        for _, size, f in sorted(files, key=lambda x: x[0]):
            if used <= cap:
                break
            f.unlink(missing_ok=True)
            used -= size
    except OSError:
        pass
