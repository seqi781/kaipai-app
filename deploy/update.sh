#!/usr/bin/env bash
# 开拍 self-update: pull from GitHub, install deps, build the web UI, restart the service.
# Started by the web UI (POST /api/update) through systemd-run, so it survives the restart.
# Can also be run by hand:  bash /opt/lev/deploy/update.sh
# Set LEV_SERVICE="" to skip the restart (testing).
set -euo pipefail
cd "$(dirname "$0")/.."

LOG="${LEV_HOME:-$HOME/lev}/update.log"
mkdir -p "$(dirname "$LOG")"
exec >"$LOG" 2>&1
trap 'echo "LEV_UPDATE_FAILED (line $LINENO)"' ERR

echo "== $(date -Is) updating $(pwd) from $(git rev-parse --short HEAD)"
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
if ! command -v npm >/dev/null && [ -s "$NVM_DIR/nvm.sh" ]; then . "$NVM_DIR/nvm.sh"; fi

git fetch origin master
git merge --ff-only origin/master
.venv/bin/pip install -q -e .
(cd web && npm install --no-audit --no-fund && npm run build)

echo "LEV_UPDATE_OK $(git rev-parse --short HEAD)"
SERVICE="${LEV_SERVICE-lev-web}"
if [ -n "$SERVICE" ]; then systemctl restart "$SERVICE"; fi
