"""Turn the desktop folder (deploy/desktop/build.py) into what people download and install.

    python deploy/desktop/installer.py [--app build/desktop/Kaipai] [--version 0.1.0]

  Windows  Kaipai-Setup-<version>-windows-x64.exe   Inno Setup; installs for this user only (no admin),
                                                    Start menu + desktop shortcut, uninstaller, 中文 / English
  macOS    Kaipai-<version>-macos-arm64.dmg         Kaipai.app (starts 开拍 in the background, opens the browser;
                                                    open it again = open the browser again), drag to Applications
  Linux    Kaipai-<version>-linux-x64.tar.gz        the folder + install.sh (app menu entry, `lev` command)

Needs Pillow (the icon); on Windows Inno Setup 6 (on GitHub's runners already, else choco install innosetup).
"""

import argparse
import os
import platform
import plistlib
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE))
import icon  # noqa: E402

WIN = os.name == "nt"
MAC = sys.platform == "darwin"
ARCH = {"amd64": "x64", "x86_64": "x64", "arm64": "arm64", "aarch64": "arm64"}[platform.machine().lower()]
APP_ID = "{8F3C2A51-6B7E-4E0A-9C1D-4A5B6C7D8E9F}"  # Windows: same id = upgrade in place; never change it


def log(s: str) -> None:
    print(f"[installer] {s}", flush=True)


def windows(app: Path, out: Path, version: str) -> Path:
    shutil.copy2(out / "icon" / "kaipai.ico", app / "kaipai.ico")
    name = f"Kaipai-Setup-{version}-windows-{ARCH}"
    iss = out / "kaipai.iss"
    iss.write_text(f'''; made by deploy/desktop/installer.py
[Setup]
AppId={{{APP_ID}
AppName=开拍 Kaipai
AppVersion={version}
AppVerName=开拍 Kaipai {version}
AppPublisher=Kaipai
DefaultDirName={{localappdata}}\\Programs\\Kaipai
DefaultGroupName=开拍 Kaipai
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir={out}
OutputBaseFilename={name}
SetupIconFile={out / "icon" / "kaipai.ico"}
UninstallDisplayIcon={{app}}\\kaipai.ico
Compression=lzma2/normal
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
CloseApplications=yes

[Languages]
#if FileExists(AddBackslash(CompilerPath) + "Languages\\ChineseSimplified.isl")
Name: "zh"; MessagesFile: "compiler:Languages\\ChineseSimplified.isl"
#endif
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{{cm:CreateDesktopIcon}}"; GroupDescription: "{{cm:AdditionalIcons}}"

[InstallDelete]
; an upgrade replaces these whole (old libraries must not linger); projects and settings live in %USERPROFILE%\\lev
Type: filesandordirs; Name: "{{app}}\\python"
Type: filesandordirs; Name: "{{app}}\\web"
Type: filesandordirs; Name: "{{app}}\\ffmpeg"

[Files]
Source: "{app}\\*"; DestDir: "{{app}}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{{autoprograms}}\\开拍 Kaipai"; Filename: "{{app}}\\Kaipai.cmd"; WorkingDir: "{{app}}"; IconFilename: "{{app}}\\kaipai.ico"
Name: "{{autodesktop}}\\开拍 Kaipai"; Filename: "{{app}}\\Kaipai.cmd"; WorkingDir: "{{app}}"; IconFilename: "{{app}}\\kaipai.ico"; Tasks: desktopicon

[Run]
Filename: "{{app}}\\Kaipai.cmd"; Description: "{{cm:LaunchProgram,开拍 Kaipai}}"; Flags: nowait postinstall skipifsilent shellexec

[UninstallDelete]
Type: filesandordirs; Name: "{{app}}"
''', encoding="utf-8-sig")  # Inno reads UTF-8 only with the BOM
    iscc = shutil.which("iscc") or next((str(p) for p in [
        Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Inno Setup 6" / "ISCC.exe",
        Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Inno Setup 6" / "ISCC.exe"] if p.is_file()), None)
    if not iscc:
        subprocess.run(["choco", "install", "innosetup", "-y", "--no-progress"], check=True)
        iscc = str(Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Inno Setup 6" / "ISCC.exe")
    log(f"{iscc} {iss}")
    subprocess.run([iscc, "/Q", str(iss)], check=True)
    return out / f"{name}.exe"


def macos(app: Path, out: Path, version: str) -> Path:
    bundle = out / "dmg" / "Kaipai.app"
    contents = bundle / "Contents"
    (contents / "MacOS").mkdir(parents=True)
    res = contents / "Resources"
    res.mkdir()
    shutil.copy2(out / "icon" / "kaipai.icns", res / "kaipai.icns")
    shutil.copytree(app, res / "Kaipai", symlinks=True)
    with open(contents / "Info.plist", "wb") as f:
        plistlib.dump({
            "CFBundleName": "Kaipai", "CFBundleDisplayName": "开拍", "CFBundleIdentifier": "app.kaipai.desktop",
            "CFBundleExecutable": "Kaipai", "CFBundleIconFile": "kaipai.icns", "CFBundlePackageType": "APPL",
            "CFBundleShortVersionString": version, "CFBundleVersion": version,
            "LSMinimumSystemVersion": "11.0", "NSHighResolutionCapable": True,
            # no window of its own yet (the page opens in the browser): stay out of the Dock, so it never looks
            # stuck. Open the app again = open the page again.
            "LSUIElement": True,
        }, f)
    exe = contents / "MacOS" / "Kaipai"
    exe.write_text('#!/bin/sh\nD="$(cd "$(dirname "$0")/../Resources/Kaipai" && pwd)"\n'
                   'mkdir -p "$HOME/lev"\n'
                   'exec "$D/python/bin/python3" -P -c "from lev.desktop import web; web()" >> "$HOME/lev/desktop.log" 2>&1\n',
                   encoding="utf-8")
    exe.chmod(0o755)
    (out / "dmg" / "Applications").symlink_to("/Applications")
    dmg = out / f"Kaipai-{version}-macos-{ARCH}.dmg"
    log(f"hdiutil → {dmg}")
    subprocess.run(["hdiutil", "create", "-volname", "开拍 Kaipai", "-srcfolder", str(out / "dmg"), "-ov",
                    "-format", "ULMO", str(dmg)], check=True)
    return dmg


LINUX_INSTALL = r'''#!/bin/sh
# 开拍 (Kaipai): install for this user — copies this folder to ~/.local/share/kaipai, adds it to the app menu
# and puts the `lev` command in ~/.local/bin. Run it again from a newer download to upgrade.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
DATA="${XDG_DATA_HOME:-$HOME/.local/share}"
DEST="$DATA/kaipai"
mkdir -p "$DATA" "$HOME/.local/bin" "$DATA/applications" "$DATA/icons/hicolor/256x256/apps"
if [ "$SRC" != "$DEST" ]; then
  rm -rf "$DEST.new"
  cp -a "$SRC" "$DEST.new"
  rm -rf "$DEST"
  mv "$DEST.new" "$DEST"
fi
ln -sf "$DEST/lev" "$HOME/.local/bin/lev"
cp "$DEST/kaipai.png" "$DATA/icons/hicolor/256x256/apps/kaipai.png"
cat > "$DATA/applications/kaipai.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=Kaipai
Name[zh_CN]=开拍
Comment=AI video editing
Comment[zh_CN]=AI 剪辑视频
Exec="$DEST/Kaipai"
Icon=kaipai
Terminal=true
Categories=AudioVideo;Video;
EOF
echo "开拍 installed: $DEST"
echo "Open it from the app menu (开拍 / Kaipai), or run: $DEST/Kaipai"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "To use the lev command, add ~/.local/bin to PATH.";; esac
'''


def linux(app: Path, out: Path, version: str) -> Path:
    from PIL import Image
    Image.open(out / "icon" / "kaipai.png").resize((256, 256), Image.LANCZOS).save(app / "kaipai.png")
    p = app / "install.sh"
    p.write_text(LINUX_INSTALL, encoding="utf-8")
    p.chmod(0o755)
    dst = out / f"Kaipai-{version}-linux-{ARCH}.tar.gz"
    log(f"tar → {dst}")
    with tarfile.open(dst, "w:gz", compresslevel=6) as t:
        t.add(app, "Kaipai")
    return dst


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--app", default=str(REPO / "build" / "desktop" / "Kaipai"))
    a.add_argument("--out", default=str(REPO / "build" / "installer"))
    a.add_argument("--version", default=os.environ.get("KAIPAI_VERSION") or "0.1.0")
    args = a.parse_args()
    app, out = Path(args.app).resolve(), Path(args.out).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    icon.main(str(out / "icon"))
    (app / "VERSION").write_text(args.version + "\n", encoding="utf-8")
    dst = (windows if WIN else macos if MAC else linux)(app, out, args.version)
    log(f"{dst}: {dst.stat().st_size / 2**20:.0f} MB")


if __name__ == "__main__":
    main()
