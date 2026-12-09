"""开拍使用数据的接收服务：开拍（lev/telemetry.py）每天最多 POST 一次整份报告（lev.telemetry@1），存下来。

只用标准库。HTTPS 用自签证书（客户端只认随包发的那张，见 lev/telemetry_cert.pem）。

    POST /v1/report   body = 报告 JSON（最大 MAX_BODY）  -> 204；格式不对 400；太频繁 429
    GET  /v1/ping     -> 200 "ok"

存储（DATA，默认 /var/lib/kaipai-telemetry）：
    days/YYYY-MM-DD.jsonl    每收到一份追加一行 {"received", "report"}
    latest/<install_id>.json  每个安装最新的一份（统计时读这里）

不保存 IP（日志里也不打）；同一 IP 每小时最多 RATE 次，只在内存里计数。
运行：python3 recv.py --port 443 --cert cert.pem --key key.pem [--data DIR]（安装见 install.sh）
"""

import argparse
import json
import os
import re
import ssl
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

MAX_BODY = 1 << 20
RATE = 20
DATA = Path(os.environ.get("STATE_DIRECTORY", "/var/lib/kaipai-telemetry"))
ID = re.compile(r"^[0-9a-f]{32}$")

_hits: dict[str, list[float]] = {}
_lock = threading.Lock()


def _limited(ip: str) -> bool:
    now = time.time()
    with _lock:
        if len(_hits) > 10000:  # 别让内存无限长
            _hits.clear()
        ts = [t for t in _hits.get(ip, []) if now - t < 3600]
        ts.append(now)
        _hits[ip] = ts
        return len(ts) > RATE


def save(report: dict) -> None:
    now = datetime.now(timezone.utc)
    line = json.dumps({"received": now.isoformat(timespec="seconds"), "report": report}, ensure_ascii=False)
    with _lock:
        (DATA / "days").mkdir(parents=True, exist_ok=True)
        (DATA / "latest").mkdir(parents=True, exist_ok=True)
        with open(DATA / "days" / f"{now:%Y-%m-%d}.jsonl", "a", encoding="utf-8") as f:
            f.write(line + "\n")
        tmp = DATA / "latest" / f".{report['install_id']}.tmp"
        tmp.write_text(line, encoding="utf-8")
        tmp.replace(DATA / "latest" / f"{report['install_id']}.json")


class Handler(BaseHTTPRequestHandler):
    server_version = "kaipai-telemetry"
    sys_version = ""
    timeout = 30

    def log_message(self, fmt, *args):  # 不打 IP
        sys.stderr.write(f"{self.command} {self.path} -> {args[1] if len(args) > 1 else ''}\n")

    def _reply(self, code: int, body: bytes = b"") -> None:
        self.send_response(code)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        self._reply(200, b"ok") if self.path == "/v1/ping" else self._reply(404)

    def do_POST(self):
        if self.path != "/v1/report":
            return self._reply(404)
        if _limited(self.client_address[0]):
            return self._reply(429)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            n = -1
        if not 0 < n <= MAX_BODY:
            return self._reply(413 if n > MAX_BODY else 400)
        try:
            report = json.loads(self.rfile.read(n))
        except ValueError:
            return self._reply(400)
        if not (isinstance(report, dict) and str(report.get("format", "")).startswith("lev.telemetry@")
                and ID.match(str(report.get("install_id", "")))):
            return self._reply(400)
        try:
            save(report)
        except OSError as e:
            sys.stderr.write(f"save failed: {e}\n")
            return self._reply(500)
        self._reply(204)


class Server(ThreadingHTTPServer):
    """TLS 握手放在每个连接自己的线程里做，慢的客户端卡不住别人。"""
    daemon_threads = True
    ctx: ssl.SSLContext

    def finish_request(self, request, client_address):
        request.settimeout(30)
        try:
            conn = self.ctx.wrap_socket(request, server_side=True)
        except (ssl.SSLError, OSError):
            return
        try:
            self.RequestHandlerClass(conn, client_address, self)
        finally:
            conn.close()


def main() -> None:
    global DATA
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=443)
    ap.add_argument("--cert", required=True)
    ap.add_argument("--key", required=True)
    ap.add_argument("--data", default=str(DATA))
    a = ap.parse_args()
    DATA = Path(a.data)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.minimum_version = ssl.TLSVersion.TLSv1_2
    ctx.load_cert_chain(a.cert, a.key)
    httpd = Server((a.host, a.port), Handler)
    httpd.ctx = ctx
    print(f"kaipai-telemetry on {a.host}:{a.port}, data in {DATA}", flush=True)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
