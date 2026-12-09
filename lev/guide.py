"""新手引导（网页）用的示例素材：7 张照片 + 一首曲子的前 60 秒，打成一个不到 3 MB 的 zip，放在公开仓库
kaipai-app 的 Release「guide-samples-v1」里（预发布，安装和更新只认最新版，不受它影响）。

- 引导走到「放素材」时调 add_to(项目)：下载到 ~/lev/samples/（和教程共用；下过、校验对了就不再下，断了下次接着下），
  解开 zip，把里面的照片和音乐拷进项目的 media/。
- 20 秒内拉不下来就放弃（GuideError），网页改让用户自己上传素材；没下完的在后台接着下，下次就快了。
- LEV_GUIDE_SAMPLES：换一个下载地址（测试用，比如本机的 http 服务）。
"""

from __future__ import annotations

import os
import shutil
import threading
import urllib.request
import zipfile
from pathlib import Path

from .tutorial import CHUNK, SAMPLES_DIR, file_sha

PACK = {
    "name": "kaipai-guide-samples-v1.zip",
    "url": "https://github.com/seqi781/kaipai-app/releases/download/guide-samples-v1/kaipai-guide-samples-v1.zip",
    "size": 2726622,
    "sha256": "fd47930796bd0b1e53b6314d4695c78465a6fee5399ce8f1920a09995dd00249",
}
TIMEOUT = 20  # 秒：拉不下来就放弃，改用用户自己的素材
MEDIA = (".jpg", ".jpeg", ".png", ".webp", ".mp3", ".m4a", ".wav", ".mp4", ".mov")
# 曲子是 CC BY 4.0：发出去要署名（网页引导最后一步提醒）
CREDIT = 'Music: "Village Consort" by Kevin MacLeod (incompetech.com), CC BY 4.0'

_lock = threading.Lock()  # 一次只有一个在下（引导点了两次、或者上次超时的还在后台下）


class GuideError(Exception):
    """拉不下来、文件不对：消息是英文，网页按状态码换成用户的语言。"""


def _ready() -> Path | None:
    dst = SAMPLES_DIR / PACK["name"]
    if dst.is_file() and dst.stat().st_size == PACK["size"] and file_sha(dst) == PACK["sha256"]:
        return dst
    return None


def _download() -> Path:
    """下载 zip 到 ~/lev/samples/（下过就直接用；.part 还在就接着下）。"""
    with _lock:
        if have := _ready():
            return have
        SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
        dst = SAMPLES_DIR / PACK["name"]
        part = dst.with_name(dst.name + ".part")
        have = part.stat().st_size if part.is_file() else 0
        if have >= PACK["size"]:
            part.unlink()
            have = 0
        req = urllib.request.Request(os.environ.get("LEV_GUIDE_SAMPLES") or PACK["url"], headers={"User-Agent": "Kaipai"})
        if have:
            req.add_header("Range", f"bytes={have}-")
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                if have and r.status != 206:  # 不支持接着下：从头来
                    have = 0
                with open(part, "ab" if have else "wb") as out:
                    while chunk := r.read(CHUNK):
                        out.write(chunk)
        except OSError as e:
            raise GuideError(f"Couldn't download the sample media: {e}") from None
        if part.stat().st_size != PACK["size"]:
            raise GuideError(f"The sample media download stopped at {part.stat().st_size} of {PACK['size']} bytes.")
        part.replace(dst)
        if file_sha(dst) != PACK["sha256"]:
            dst.unlink()
            raise GuideError("The downloaded sample media doesn't match the expected file and was deleted.")
        return dst


def add_to(workdir: Path, timeout: float = TIMEOUT) -> list[dict]:
    """把示例素材拷进项目的 media/：[{name, size}]。timeout 秒内拉不下来就 GuideError（后台接着下，下次快）。"""
    result: dict = {}

    def work() -> None:
        try:
            result["pack"] = _download()
        except Exception as e:  # noqa: BLE001
            result["error"] = e

    worker = threading.Thread(target=work, daemon=True)
    worker.start()
    worker.join(timeout)
    if worker.is_alive():
        raise GuideError(f"The sample media didn't download within {timeout:.0f} seconds.")
    if "error" in result:
        raise result["error"] if isinstance(result["error"], GuideError) else GuideError(str(result["error"]))
    media = Path(workdir) / "media"
    media.mkdir(parents=True, exist_ok=True)
    out = []
    with zipfile.ZipFile(result["pack"]) as z:
        for info in z.infolist():
            name = Path(info.filename).name
            if info.is_dir() or not name.lower().endswith(MEDIA) or name.startswith("."):
                continue
            dst = media / name
            if not dst.exists():  # 点了两次：已经在的不再拷
                tmp = media / f".{name}.copying"
                with z.open(info) as src, open(tmp, "wb") as f:
                    shutil.copyfileobj(src, f)
                tmp.rename(dst)
            out.append({"name": name, "size": dst.stat().st_size})
    return out
