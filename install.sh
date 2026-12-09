#!/bin/sh
# 开拍 Kaipai — 一步安装 / one-step install (macOS, Linux)
#   curl -fsSL https://raw.githubusercontent.com/seqi781/kaipai-app/master/install.sh | sh
# 下载最新版、装好、打开。再运行一次 = 升级到最新版；项目和设置（~/lev）不受影响。
# Downloads the latest version, installs it and opens it. Run it again to upgrade; ~/lev is left alone.
# KAIPAI_NO_OPEN=1: install only, don't open (the npm package uses this).
set -eu

REPO="seqi781/kaipai-app"
say() { printf '\033[1;34m==>\033[0m %s\n' "$1"; }
die() { printf '\033[1;31m✗\033[0m %s\n' "$1" >&2; exit 1; }

command -v curl >/dev/null 2>&1 || die "需要 curl · curl is needed"
OS="$(uname -s)"
ARCH="$(uname -m)"

TAG="$(curl -fsSI "https://github.com/$REPO/releases/latest" | tr -d '\r' | sed -n 's#^[Ll]ocation: .*/tag/##p')"
[ -n "$TAG" ] || die "找不到最新版本，请检查网络 · Can't find the latest version; check your connection"
VER="${TAG#v}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

fetch() {  # fetch FILE → $TMP/FILE, with a progress bar
  say "下载 · Downloading $1"
  curl -fL --progress-bar -o "$TMP/$1" "https://github.com/$REPO/releases/download/$TAG/$1" \
    || die "下载失败，请重试 · Download failed, please try again"
}

case "$OS" in
  Darwin)
    [ "$ARCH" = arm64 ] || die "目前只有 Apple 芯片（M1–M4）的版本 · Only Apple Silicon (M1–M4) Macs for now"
    FILE="Kaipai-$VER-macos-arm64.dmg"
    fetch "$FILE"
    DEST="/Applications"
    [ -w "$DEST" ] || { DEST="$HOME/Applications"; mkdir -p "$DEST"; }
    say "安装到 · Installing to $DEST/Kaipai.app"
    pkill -f "Kaipai.app/Contents/Resources/Kaipai/python" 2>/dev/null || true  # the old one, if it's running
    MNT="$TMP/mnt"
    mkdir -p "$MNT"
    hdiutil attach "$TMP/$FILE" -mountpoint "$MNT" -nobrowse -quiet
    rm -rf "$DEST/Kaipai.app"
    cp -R "$MNT/Kaipai.app" "$DEST/"
    hdiutil detach "$MNT" -quiet || true
    xattr -dr com.apple.quarantine "$DEST/Kaipai.app" 2>/dev/null || true
    if [ -z "${KAIPAI_NO_OPEN:-}" ]; then
      say "打开开拍 · Opening Kaipai"
      open "$DEST/Kaipai.app"
    fi
    printf '\n开拍装好了：以后在「应用程序」里打开 Kaipai。\nKaipai is installed: open Kaipai from Applications from now on.\n'
    ;;
  Linux)
    [ "$ARCH" = x86_64 ] || die "目前只有 x86-64 的 Linux 版本 · Only x86-64 Linux for now"
    FILE="Kaipai-$VER-linux-x64.tar.gz"
    fetch "$FILE"
    say "安装 · Installing"
    tar xzf "$TMP/$FILE" -C "$TMP"
    sh "$TMP/Kaipai/install.sh"
    DEST="${XDG_DATA_HOME:-$HOME/.local/share}/kaipai"
    printf '\n打开：应用菜单里的「开拍」，或运行 · Open: "Kaipai" in the app menu, or run:\n  %s/Kaipai\n' "$DEST"
    ;;
  *)
    die "这个脚本只支持 macOS 和 Linux；Windows 请看 README · This script is for macOS and Linux; Windows: see the README"
    ;;
esac
