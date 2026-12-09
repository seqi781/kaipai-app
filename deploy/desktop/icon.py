"""The app icon, drawn in code (Pillow): 开拍 blue rounded square, white play triangle, red recording dot.

    python deploy/desktop/icon.py OUT_DIR   → kaipai.png (1024), kaipai.ico (Windows), kaipai.icns (macOS)
"""

import sys
from pathlib import Path

from PIL import Image, ImageDraw

BLUE = (21, 52, 209)  # --blue in web/src/style.css
RED = (230, 36, 52)
S = 1024


def draw(size: int = S) -> Image.Image:
    k = 4  # draw big, shrink: smooth edges
    n = size * k
    im = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = round(n * 0.06)  # margin like macOS icons
    d.rounded_rectangle([m, m, n - m, n - m], radius=round(n * 0.2), fill=BLUE)
    cx, cy, r = n * 0.47, n * 0.53, n * 0.24  # play triangle, a bit left so it looks centred
    d.polygon([(cx - r * 0.75, cy - r), (cx - r * 0.75, cy + r), (cx + r * 1.0, cy)], fill="white")
    dr = n * 0.075
    dx, dy = n * 0.74, n * 0.26
    d.ellipse([dx - dr, dy - dr, dx + dr, dy + dr], fill=RED)
    return im.resize((size, size), Image.LANCZOS)


def main(out: str) -> None:
    o = Path(out)
    o.mkdir(parents=True, exist_ok=True)
    im = draw()
    im.save(o / "kaipai.png")
    im.save(o / "kaipai.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    im.save(o / "kaipai.icns")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
