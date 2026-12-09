#!/bin/sh
# 在这台服务器上装 / 更新开拍使用数据的接收服务。要 root。
# 证书只在第一次生成（自签，绑定公网 IP，10 年）；它的公开部分要和 lev/telemetry_cert.pem 一致，
# 换了证书就得把新的 cert.pem 拷进 lev/ 发新版，旧版开拍会因为认不出证书而发不过来。
set -e
IP="${IP:-61.111.252.156}"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p /etc/kaipai-telemetry /usr/local/lib/kaipai-telemetry
if [ ! -f /etc/kaipai-telemetry/key.pem ]; then
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:prime256v1 -nodes -days 3650 \
    -keyout /etc/kaipai-telemetry/key.pem -out /etc/kaipai-telemetry/cert.pem \
    -subj "/CN=kaipai-telemetry" -addext "subjectAltName=IP:$IP"
  chmod 600 /etc/kaipai-telemetry/key.pem
fi
install -m 644 "$HERE/recv.py" /usr/local/lib/kaipai-telemetry/recv.py
install -m 644 "$HERE/kaipai-telemetry.service" /etc/systemd/system/kaipai-telemetry.service
systemctl daemon-reload
systemctl enable kaipai-telemetry >/dev/null 2>&1
systemctl restart kaipai-telemetry
echo "kaipai-telemetry running; cert: /etc/kaipai-telemetry/cert.pem"
