"""個人頁圖片：把頭像和經歷、技術畫成 src/Profile 底下的 SVG"""
import hashlib
import re
import sys
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "src" / "Profile"
AVATAR = Path(__file__).resolve().parent / "avatar.png"

BG = "#111114"
LINE = "#26262b"
TEXT1 = "#e8e8ea"
TEXT2 = "#a9a9b0"
TEXT3 = "#74747c"
ACCENT = "#e0453f"
REDS = ["#7d1f1d", "#a62a26", "#c8352f", "#e0453f", "#f0635a"]
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"

GLYPHS = {
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#", ".....", "....."],
    "u": [".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#", ".....", "....."],
    "a": [".....", ".....", ".###.", "....#", ".####", "#...#", ".####", ".....", "....."],
    "n": [".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#", ".....", "....."],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####", ".....", "....."],
    "o": [".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###.", ".....", "....."],
    "j": ["....#", ".....", "...##", "....#", "....#", "....#", "....#", "#...#", ".###."],
    "i": ["..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###.", ".....", "....."],
    "e": [".....", ".....", ".###.", "#...#", "#####", "#....", ".###.", ".....", "....."],
}

LOG = [
    ("0fc4b73", "nginx", ["Claude Code plugin marketplace:", "ssot, wei, disegno"], "2026-12"),
    ("53f144d", "CoBox", ["Desktop platform, tools added", "one by one"], "2026-12"),
    ("4e1998a", "VA_ASCII", ["Turns images into ASCII art"], "2026-11"),
    ("d26c747", "Vaeron-web", ["Vaeron Technology website and", "the staff portal Vaeron One"], "2026-05"),
    ("0212544", "Nova-Software", ["WPF desktop software"], "2026-05"),
    ("035ad4a", "Horizon_Nova", ["ASP.NET Core project template"], "2025-07"),
]

STACK = [("C#", "csharp"), ("ASP.NET Core", "dotnet"), ("WPF", "windows"), ("PostgreSQL", "postgresql"),
         ("JavaScript", "javascript"), ("Python", "python"), ("Docker", "docker"),
         ("GitHub Actions", "githubactions"), ("PowerShell", "powershell"), ("Cloudflare", "cloudflare")]
ICONS = Path(__file__).resolve().parent / "icons"

PANEL_W = 380
FONT = 15
LH = 24
CH = FONT * 0.6


def shade(key):
    """像素深淺：同一格每次畫出來都一樣"""
    return REDS[1 + hashlib.md5(key.encode()).digest()[0] % (len(REDS) - 1)]


FLICK = [(2.3, 0.4), (3.1, 1.7), (3.7, 2.9), (4.3, 0.9), (2.9, 2.2), (5.1, 3.6)]


def flick(key):
    """閃爍：約三分之一的格子各自照一種節奏閃，同一格每次畫出來都一樣"""
    b = hashlib.md5(("f" + key).encode()).digest()
    return f' class="f{b[1] % len(FLICK)}"' if b[0] % 3 == 0 else ""


def avatar_cells(cols, rows, box):
    """頭像取樣：深色的格子回傳 (x, y)"""
    pix = fitz.Pixmap(str(AVATAR))
    x0, y0, x1, y1 = box
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    cells = []
    for r in range(rows):
        for c in range(cols):
            dark = 0
            for sy in range(3):
                for sx in range(3):
                    px = int(x0 + (c + (sx + 0.5) / 3) * cw)
                    py = int(y0 + (r + (sy + 0.5) / 3) * ch)
                    o = (py * pix.width + px) * pix.n
                    lum = 0.299 * pix.samples[o] + 0.587 * pix.samples[o + 1] + 0.114 * pix.samples[o + 2]
                    dark += lum < 120
            if dark >= 4:
                cells.append((c, r))
    return cells


def header():
    """最上面：像素頭像和像素字的名字"""
    w, h = 780, 230
    cell = 5
    cols, rows = 34, 40
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="RuanLuojie">',
           "<style>@keyframes flick{0%,44%,56%,100%{opacity:1}48%{opacity:.2}52%{opacity:.6}}"
           + "".join(f".f{k}{{animation:flick {d}s steps(1) {-delay}s infinite}}" for k, (d, delay) in enumerate(FLICK))
           + "@media (prefers-reduced-motion:reduce){[class^=f]{animation:none}}</style>",
           f'<rect width="{w}" height="{h}" rx="12" fill="{BG}"/>']
    ax, ay = 34, (h - rows * cell) // 2
    for c, r in avatar_cells(cols, rows, (95, 40, 365, 358)):
        out.append(f'<rect{flick(f"a{c},{r}")} x="{ax + c * cell}" y="{ay + r * cell}" width="{cell - 1}" height="{cell - 1}" fill="{shade(f"a{c},{r}")}"/>')
    name = "RuanLuojie"
    gc = 8
    nx = 260
    ny = (h - 9 * gc) // 2 + gc
    for i, ch in enumerate(name):
        for r, line in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(line):
                if bit == "#":
                    out.append(f'<rect{flick(f"n{i},{c},{r}")} x="{nx + (i * 6 + c) * gc}" y="{ny + r * gc}" width="{gc - 1}" height="{gc - 1}" fill="{shade(f"n{i},{c},{r}")}"/>')
    out.append("</svg>")
    return "\n".join(out)


def title(y, label, cmd):
    """區塊標題：紅色小方塊、名稱、指令"""
    return (f'<rect x="20" y="{y - 9}" width="8" height="8" fill="{ACCENT}"/>'
            f'<text x="36" y="{y}" font-family="{MONO}" font-size="{FONT}" font-weight="700" fill="{TEXT1}">{label}</text>'
            f'<text x="{36 + len(label) * CH + 13:.1f}" y="{y}" font-family="{MONO}" font-size="{FONT}" fill="{TEXT3}">{cmd}</text>')


def log_height():
    """經歷的高度：每個專案一行名稱加說明的行數"""
    return 54 + sum(LH * (1 + len(d)) + 13 for _, _, d, _ in LOG) + 8


def log(h):
    """經歷：照 git log --graph 的樣子"""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PANEL_W}" height="{h}" viewBox="0 0 {PANEL_W} {h}" role="img" aria-label="git log of projects">',
           f'<rect width="{PANEL_W}" height="{h}" rx="12" fill="{BG}"/>',
           title(32, "about", "git log --graph")]
    y = 72
    gx = 26
    first_y = y - 4
    nodes = []
    for i, (sha, repo, desc, date) in enumerate(LOG):
        nodes.append(y - 4)
        out.append(f'<text x="44" y="{y}" font-family="{MONO}" font-size="{FONT}" fill="{TEXT3}">{sha}</text>')
        x = 44 + 8 * CH
        if i == 0:
            out.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{FONT}" fill="{ACCENT}">(HEAD)</text>')
            x += 7 * CH
        out.append(f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{FONT}" font-weight="700" fill="{TEXT1}">{repo}</text>')
        out.append(f'<text x="{PANEL_W - 20}" y="{y}" text-anchor="end" font-family="{MONO}" font-size="{FONT}" fill="{TEXT3}">{date}</text>')
        for j, line in enumerate(desc):
            out.append(f'<text x="44" y="{y + LH * (j + 1)}" font-family="{MONO}" font-size="{FONT}" fill="{TEXT2}">{line}</text>')
        y += LH * (1 + len(desc)) + 13
    out.insert(3, f'<line x1="{gx}" y1="{first_y}" x2="{gx}" y2="{nodes[-1]}" stroke="{LINE}" stroke-width="2"/>')
    for i, ny in enumerate(nodes):
        if i == 0:
            out.append(f'<rect x="{gx - 5}" y="{ny - 5}" width="10" height="10" fill="{ACCENT}"/>')
        else:
            out.append(f'<rect x="{gx - 4}" y="{ny - 4}" width="8" height="8" fill="{BG}" stroke="{REDS[1]}" stroke-width="2"/>')
    out.append("</svg>")
    return "\n".join(out)


def stack(h):
    """技術：ls ~/stack | wc -l 的數量，下面一格一個圖示和名字"""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{PANEL_W}" height="{h}" viewBox="0 0 {PANEL_W} {h}" role="img" aria-label="tech stack">',
           f'<rect width="{PANEL_W}" height="{h}" rx="12" fill="{BG}"/>',
           title(32, "stack", "ls ~/stack | wc -l"),
           f'<text x="{PANEL_W - 20}" y="32" text-anchor="end" font-family="{MONO}" font-size="{FONT}" fill="{TEXT1}">{len(STACK)}</text>']
    top, rows = 54, (len(STACK) + 1) // 2
    th = (h - top - 13) / rows
    cw = (PANEL_W - 40 - 8) / 2
    for i, (name, slug) in enumerate(STACK):
        c, r = i % 2, i // 2
        x = 20 + c * (cw + 8)
        y = top + r * th
        out.append(f'<rect x="{x}" y="{y}" width="{cw}" height="{th - 8}" rx="8" fill="none" stroke="{LINE}"/>')
        ix, iy = x + 9, y + (th - 8) / 2 - 9
        d = re.search(r'<path d="([^"]+)"', (ICONS / f"{slug}.svg").read_text(encoding="utf-8")).group(1)
        out.append(f'<path transform="translate({ix:.1f} {iy:.1f}) scale({18 / 24:.4f})" d="{d}" fill="{TEXT2}"/>')
        out.append(f'<text x="{ix + 26}" y="{y + (th - 8) / 2 + 5}" font-family="{MONO}" font-size="{FONT}" fill="{TEXT1}">{name}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    """畫出三張圖寫進 src/Profile"""
    OUT.mkdir(parents=True, exist_ok=True)
    h = log_height()
    (OUT / "header.svg").write_text(header(), encoding="utf-8")
    (OUT / "log.svg").write_text(log(h), encoding="utf-8")
    (OUT / "stack.svg").write_text(stack(h), encoding="utf-8")
    print(h)


if __name__ == "__main__":
    sys.exit(main())
