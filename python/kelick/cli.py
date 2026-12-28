"""kelick — Obi Emeka in your terminal.

Interactive card menu with banner, typing animation and clickable
links. Direct commands still work: kelick bio|works|links|prices|cv
Colour/animation disable automatically when not a terminal, when
NO_COLOR is set, or with KELICK_NO_ANIMATION=1.
"""
import argparse
import os
import sys
import time

from . import __version__
from .data import BIO, LINKS, PRICES, WORKS

TTY = sys.stdout.isatty() and sys.stdin.isatty()
COLOUR = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
ANIMATE = TTY and COLOUR and not os.environ.get("KELICK_NO_ANIMATION")

RESET = "\033[0m"
GOLD = "1;38;5;220"      # gloomy yellow / gold
GOLD_BG = "48;5;220"
RED = "1;38;5;196"
RED_BG = "48;5;124"      # deep reddish background
DARK_BG = "48;5;52"      # dark red card body
BLACK = "1;30"
WHITE = "1;37"
CYAN = "38;5;81"
GREEN = "38;5;84"
DIM = "2"
BOLD = "1"

import shutil
WIDTH = max(34, min(64, shutil.get_terminal_size((64, 24)).columns - 2))
INNER = WIDTH - 4


def c(code, text):
    return f"\033[{code}m{text}{RESET}" if COLOUR else text


def link(url, text=None):
    text = text or url
    if not COLOUR:
        return text
    # OSC 8 hyperlink — clickable in Termux and modern terminals.
    return f"\033]8;;{url}\033\\{c(CYAN, text)}\033]8;;\033\\"


def type_out(text, delay=0.012):
    if not ANIMATE:
        print(text)
        return
    for ch in text:
        sys.stdout.write(ch)
        sys.stdout.flush()
        if ch not in " \n":
            time.sleep(delay)
    sys.stdout.write("\n")


def visible_len(s):
    import re
    s = re.sub(r"\033\]8;;[^\033]*\033\\", "", s)
    s = re.sub(r"\033\[[0-9;]*m", "", s)
    return len(s)


def card(lines, title=None):
    """Box card with gold border and deep-red body."""
    top = "╔" + "═" * (WIDTH - 2) + "╗"
    bottom = "╚" + "═" * (WIDTH - 2) + "╝"
    print(c(GOLD, top))
    if title:
        t = f"  {title}  "
        pad = WIDTH - 2 - visible_len(t)
        print(c(GOLD, "║") + c(f"{RED_BG};{WHITE}", t + " " * pad) + c(GOLD, "║"))
        print(c(GOLD, "╠" + "═" * (WIDTH - 2) + "╣"))
    import textwrap as _tw
    wrapped = []
    for line in lines:
        if visible_len(line) <= INNER:
            wrapped.append(line)
        else:
            # wrap plain text; coloured long lines are shortened by caller
            wrapped.extend(_tw.wrap(line, INNER) or [""])
    for line in wrapped:
        pad = INNER - visible_len(line)
        body = "  " + line + " " * max(pad, 0) + "  "
        if COLOUR:
            body = body.replace(RESET, RESET + f"\033[{DARK_BG}m")
        print(c(GOLD, "║") + c(DARK_BG, body) + c(GOLD, "║"))
    print(c(GOLD, bottom))


BANNER = [
    " ██╗  ██╗███████╗██╗     ██╗ ██████╗██╗  ██╗",
    " ██║ ██╔╝██╔════╝██║     ██║██╔════╝██║ ██╔╝",
    " █████╔╝ █████╗  ██║     ██║██║     █████╔╝",
    " ██╔═██╗ ██╔══╝  ██║     ██║██║     ██╔═██╗",
    " ██║  ██║███████╗███████╗██║╚██████╗██║  ██╗",
    " ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝ ╚═════╝╚═╝  ╚═╝",
]


def banner():
    lines = []
    if WIDTH < 50:
        # Kel's actual logo: gold <K> with lightbulb + {} mark, bold
        lines = [
            c(GOLD, "              \\ | /"),
            c(GOLD, "               ({})"),
            c(GOLD, "  ██       █  █       ██"),
            c(GOLD, "   ██      █ █       ██"),
            c(GOLD, "    ██     ██       ██"),
            c(GOLD, "   ██      █ █       ██"),
            c(GOLD, "  ██       █  █       ██"),
            c(GOLD, "        K E L I C K"),
            c(DIM, "     KNOWLEDGE IS FREE"),
        ]
        lines.append(c(BOLD, "Obi Emeka") + c(DIM, " · ") + link("https://kelickhub.com.ng", "kelickhub.com.ng"))
        lines.append(link("https://www.instagram.com/k3lick", "IG @k3lick") + c(DIM, " · ") + link("https://www.tiktok.com/@kelickhub", "TikTok @kelickhub"))
        lines.append(link("https://www.youtube.com/@Kel_ick", "YouTube @Kel_ick") + c(DIM, " · Mushin"))
        card(lines)
        return
    for i, line in enumerate(BANNER):
        lines.append(c(RED if i == len(BANNER) - 1 else GOLD, line))
    lines.append("")
    lines.append(
        c(BOLD, "Obi Emeka") + c(DIM, "  ·  Mushin, Lagos  ·  ")
        + link("https://kelickhub.com.ng", "kelickhub.com.ng")
    )
    lines.append(c(DIM, "AI/LLM agents · Cybersecurity · Design · Teacher"))
    lines.append(
        link("https://www.instagram.com/k3lick", "Instagram @k3lick")
        + c(DIM, "   ")
        + link("https://www.tiktok.com/@kelickhub", "TikTok @kelickhub")
        + c(DIM, "   ")
        + link("https://www.youtube.com/@Kel_ick", "YouTube @Kel_ick")
    )
    card(lines)


def bio_lines():
    import textwrap
    out = []
    for para in BIO.split("\n"):
        out.extend(textwrap.wrap(para, INNER) or [""])
    return out


def works_lines():
    out = []
    for name, url, desc in WORKS:
        out.append(f"{c(GREEN, '●')} {c(BOLD, name)}")
        out.append(f"  {desc}")
        out.append(f"  {link(url)}")
    return out


def links_lines():
    width = max(len(k) for k in LINKS)
    out = []
    for key, value in LINKS.items():
        shown = link(value, value.replace("https://", "") if WIDTH < 50 else value) if value.startswith("http") else c(CYAN, value)
        out.append(f"{c(GOLD, key.ljust(width))}  {shown}")
    return out


def prices_lines():
    width = max(len(name) for name, _ in PRICES)
    out = []
    for name, price in PRICES:
        dots = "." * (width - len(name) + 3)
        out.append(f"{name} {c(DIM, dots)} {c(GREEN, '₦' + format(price, ','))}")
    out.append("")
    out.append(c(DIM, "50% deposit · 50% before handover"))
    out.append("Estimator  " + link("https://kelickhub.com.ng/services", "kelickhub.com.ng/services"))
    out.append("WhatsApp   " + c(CYAN, "0806 604 8530"))
    return out


def cv_lines():
    return [
        link("https://github.com/k3lick/kelick/tree/main/cv"),
        "AI and Automation · Cybersecurity · Graphic Design and Video",
    ]


SECTIONS = {
    "bio": ("◆  ABOUT ME", bio_lines),
    "works": ("▸  SELECTED WORK", works_lines),
    "links": ("↗  FIND ME — tap a link", links_lines),
    "prices": ("₦  KELICK SERVICES", prices_lines),
    "cv": ("▤  MY CVs", cv_lines),
}

MENU = [
    ("1", "bio", "About me"),
    ("2", "works", "My work"),
    ("3", "prices", "Service prices"),
    ("4", "links", "Links — Instagram, TikTok, website"),
    ("5", "cv", "My CVs"),
    ("0", "exit", "Exit"),
]


def show(cmd):
    title, fn = SECTIONS[cmd]
    card(fn(), title=title)


# Full-screen splash: Kel's exact logo as gold-to-red dotted art
SPLASH_EMBLEM = ['⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⣶⡄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠘⠷⣄⣀⣠⣭⣧⣀⠀⣾⠷⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣾⠟⢋⠉⣉⠙⢻⣄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠙⠛⠓⢺⡏⢠⣿⠁⠹⣇⠀⣿⡆⠛⠛⠂⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⢿⡈⢷⡀⢼⡏⣠⡿⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⢠⣤⣤⣤⣄⡀⢻⡆⢺⡆⣼⠏⠀⢀⣤⣤⣤⣤⣤⡤⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⢀⣴⣷⠀⠸⣿⣿⣿⣿⡇⢐⣿⣾⣷⡿⢀⣴⣿⣿⣿⣿⡿⠋⣠⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⢀⣴⣿⣿⡿⠀⠠⣿⣿⡷⠿⡇⠀⠹⢿⣯⣿⣿⣿⣿⣿⠿⠋⠀⠀⢿⣽⣦⡀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⢀⡴⢟⣵⠟⠉⠀⠀⢀⣿⣿⣆⣴⡇⠀⣠⣾⣿⣿⢿⣿⠟⠁⠀⠀⠀⠀⠀⠘⢿⡙⢦⣄⠀⠀⠀⠀⠀', '⠀⠀⠀⠐⢏⡁⢿⡁⠀⠀⠀⠀⠀⣿⠿⣿⢿⣿⣾⣿⣿⣿⣵⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⣠⣽⠆⢹⡇⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠑⠀⠹⢶⡄⠀⠀⠀⣿⠄⢰⠟⣯⠙⢿⡿⠿⡿⣷⣄⡀⠀⠀⠀⠀⠀⣠⣾⠟⣡⠔⠉⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠑⢤⡙⣷⠀⠀⡏⠀⢸⠀⣯⢸⡆⡙⢦⡀⠉⠍⡿⣦⡀⠀⠀⢸⣟⣡⠞⠁⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠿⢠⣤⣧⡴⣾⠀⡇⢸⡇⣿⠀⠙⢦⣀⠉⠛⠻⣦⠀⠘⠟⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⡀⣀⡴⠛⠁⣠⠾⠋⣤⠏⣼⠇⣿⠀⠀⠀⠈⠢⡀⠀⠀⠱⢦⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⢺⣿⣏⣤⣴⢞⣥⣴⠞⠁⠈⠁⢰⢟⡆⠀⠀⠀⠀⠈⢢⣤⣤⣤⣽⣶⡀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠈⠳⠏⠀⠳⠟⠀⠀⠀⠀⠀⠉⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀']
SPLASH_TEXT = ['⠀⠀⠀⠀⠀⠀⠀⠀⠀⢀⣀⠀⢀⣀⢀⣀⣀⡀⢀⡀⠀⠀⣀⡀⠀⢀⣀⡀⢀⣀⠀⣀⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣴⡿⠃⣿⡿⠛⠃⣿⡇⠀⠀⣿⡇⣼⡿⠛⠻⢸⣿⣴⡿⠁⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⣿⡄⠀⣿⡿⠿⠇⣿⡇⠀⠀⣿⡇⣿⡇⠀⠀⢸⣿⣿⡀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⢸⣿⠙⢿⣆⣿⣷⣶⡆⣿⣷⣶⡆⣿⡇⠹⣷⣶⣶⢸⣿⠙⣿⣆⠀⠀⠀⠀⠀⠀⠀⠀⠀', '⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠉⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀']


def splash():
    lines = SPLASH_EMBLEM + SPLASH_TEXT
    total = len(lines)

    def frame(heads):
        import random as _r
        size = shutil.get_terminal_size((64, 24))
        cols, rows = size.columns, size.lines
        pad = max(0, (cols - 42) // 2)
        top = max(0, (rows - (total + 3)) // 2)
        out = ["\033[H"]
        for rr in range(rows):
            li = rr - top
            cells = []
            for cx in range(cols):
                ch = lines[li][cx - pad] if 0 <= li < total and pad <= cx < pad + len(lines[li]) else "\u2800"
                if ch == "\u2800":
                    dist = heads[cx % len(heads)] - rr
                    if 0 <= dist < 9:
                        shade = "38;2;140;255;160" if dist == 0 else f"38;2;0;{max(40, 170 - dist * 16)};60"
                        cells.append(f"\033[{shade}m{_r.choice('01<>{}[]$#')}" if COLOUR else " ")
                    else:
                        cells.append(" ")
                else:
                    t = li / max(total - 1, 1)
                    r, g, b = 255, int(200 * (1 - t) + 30 * t), int(40 * (1 - t))
                    cells.append(f"\033[38;2;{r};{g};{b}m{ch}" if COLOUR else ch)
            if rr == top + total:
                out.append(c(RED, "KNOWLEDGE IS FREE".center(cols)))
            elif rr == top + total + 2:
                out.append(c(GOLD, "      Press Enter for menu \u203a "))
            else:
                out.append("".join(cells) + RESET)
        return "\n".join(out)

    if ANIMATE:
        import random, select
        cols = shutil.get_terminal_size((64, 24)).columns
        heads = [random.randint(-8, 40) for _ in range(max(cols, 44))]
        speeds = [random.choice([1, 1, 2]) for _ in heads]
        try:
            while True:
                sys.stdout.write(frame(heads)); sys.stdout.flush()
                ready, _, _ = select.select([sys.stdin], [], [], 0.09)
                if ready:
                    sys.stdin.readline(); break
                rows = shutil.get_terminal_size((64, 24)).lines
                heads = [h + sp if h < rows + 10 else random.randint(-8, 0)
                         for h, sp in zip(heads, speeds)]
        except (EOFError, KeyboardInterrupt):
            pass
    else:
        print(frame([-99] * 80))
        try:
            input()
        except (EOFError, KeyboardInterrupt):
            pass
    sys.stdout.write("\033[H\033[2J"); sys.stdout.flush()

def menu():
    # Alternate screen: dashboard opens on a fresh page; exit returns
    # to the terminal exactly as it was before `kelick` ran.
    if TTY:
        sys.stdout.write("\033[?1049h\033[H\033[2J")
        sys.stdout.flush()
    try:
        splash()
        return _menu()
    finally:
        if TTY:
            sys.stdout.write("\033[?1049l")
            sys.stdout.flush()



# --- 3D matrix dashboard (1.1.8) -------------------------------------
# Green matrix rain falls behind floating 3D cards; dotted gold<->red
# logo and borders, colours in motion, no solid flat background.

def _motion(t):
    """Gold <-> red motion colour, t in [0,1)."""
    import math
    s = (math.sin(t * 2 * math.pi) + 1) / 2
    return (255, int(200 * (1 - s) + 30 * s), int(40 * (1 - s)))


class _Rain:
    def __init__(self, cols):
        import random
        self.random = random
        n = max(cols, 44)
        # Two falling streams per column: dense cmatrix rain.
        self.heads = [[random.randint(-8, 40), random.randint(-30, 10)]
                      for _ in range(n)]
        self.speeds = [[random.choice([1, 1, 2]), random.choice([1, 2])]
                       for _ in range(n)]

    def advance(self, rows):
        for ci, col in enumerate(self.heads):
            for i in range(len(col)):
                col[i] = (col[i] + self.speeds[ci][i]
                          if col[i] < rows + 14
                          else self.random.randint(-14, 0))


def _grid(cols, rows, rain):
    import random as _r
    grid = []
    for rr in range(rows):
        row = []
        for cx in range(cols):
            dists = [h - rr for h in rain.heads[cx % len(rain.heads)]]
            dist = min((d for d in dists if d >= 0), default=99)
            if dist < 14:
                fg = (170, 255, 190) if dist == 0 else (0, max(50, 210 - dist * 12), 70)
                row.append([_r.choice("01<>{}[]$#"), fg, None])
            else:
                row.append([" ", None, None])
        grid.append(row)
    return grid


def _put(grid, x, y, text, fg=None, bg=None):
    if y < 0 or y >= len(grid):
        return
    for i, ch in enumerate(text):
        cx = x + i
        if 0 <= cx < len(grid[y]):
            grid[y][cx] = [ch, fg, bg]


def _card(grid, x, y, w, h, phase):
    """Floating 3D card: offset shadow, dotted border, gradient body."""
    # 3D shadow layers, bottom-right
    for off, col in ((2, (30, 0, 0)), (1, (70, 6, 0))):
        for rr in range(y + off, y + h + off):
            for cx in range(x + off, x + w + off):
                if 0 <= rr < len(grid) and 0 <= cx < len(grid[rr]):
                    grid[rr][cx] = ["▓", col, None]
    for rr in range(h):
        # motion gradient body: deep red melting to dark gold, never solid
        s = (rr / max(h - 1, 1) + phase) % 1.0
        bg = (int(55 + 45 * s), int(6 + 14 * (1 - s)), 8)
        for cx in range(w):
            if 0 <= y + rr < len(grid) and 0 <= x + cx < len(grid[y + rr]):
                grid[y + rr][x + cx] = [" ", None, bg]
    for cx in range(w):
        col = _motion(cx / max(w - 1, 1) * 0.5 + phase)
        dot = "•" if cx % 2 == 0 else "·"
        _put(grid, x + cx, y, dot, col, (40, 0, 0))
        _put(grid, x + cx, y + h - 1, dot, col, (40, 0, 0))
    for rr in range(h):
        col = _motion(rr / max(h - 1, 1) * 0.5 + phase)
        _put(grid, x, y + rr, "║", col, (40, 0, 0))
        _put(grid, x + w - 1, y + rr, "║", col, (40, 0, 0))
    for cx, cy, ch in ((x, y, "╔"), (x + w - 1, y, "╗"),
                       (x, y + h - 1, "╚"), (x + w - 1, y + h - 1, "╝")):
        _put(grid, cx, cy, ch, _motion(phase), (40, 0, 0))


def _render(grid, prompt):
    out = ["\033[H"]
    for row in grid:
        line, last = [], None
        for ch, fg, bg in row:
            key = (fg, bg)
            if COLOUR and key != last:
                codes = []
                if fg:
                    codes.append(f"38;2;{fg[0]};{fg[1]};{fg[2]}")
                if bg:
                    codes.append(f"48;2;{bg[0]};{bg[1]};{bg[2]}")
                line.append("\033[" + ";".join(codes or ["0"]) + "m")
                last = key
            line.append(ch)
        out.append("".join(line) + RESET)
    out.append(prompt)
    return "\n".join(out)


_BRAILLE_DOTS = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (0, 3), (1, 3)]


def _scale_braille(lines, target_chars, threshold=0.34):
    """Scale dotted braille art to target width at natural aspect.

    Decodes to a dot grid, pools dots, re-encodes. Prevents the wide,
    squished logo seen when rows were simply dropped/cropped.
    """
    in_w = max(len(x) for x in lines) * 2
    in_h = len(lines) * 4
    dots = [[False] * in_w for _ in range(in_h)]
    for ry, line in enumerate(lines):
        for cx, ch in enumerate(line):
            code = ord(ch) - 0x2800
            if 0 <= code <= 0xFF:
                for bit, (dx, dy) in enumerate(_BRAILLE_DOTS):
                    if code & (1 << bit):
                        dots[ry * 4 + dy][cx * 2 + dx] = True
    # Trim empty margins so the emblem itself is centred.
    xs = [x for row in dots for x, v in enumerate(row) if v]
    ys = [y for y, row in enumerate(dots) if any(row)]
    if not xs:
        return lines
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    dots = [row[x0:x1 + 1] for row in dots[y0:y1 + 1]]
    in_w, in_h = x1 - x0 + 1, y1 - y0 + 1
    out_w = target_chars * 2
    out_h = max(4, round(in_h * out_w / in_w))
    out = []
    for oy in range((out_h + 3) // 4):
        chars = []
        for ox in range(target_chars):
            code = 0
            for bit, (dx, dy) in enumerate(_BRAILLE_DOTS):
                px, py = ox * 2 + dx, oy * 4 + dy
                # Pool source dots covered by this output dot.
                sx0, sx1 = px * in_w // out_w, max(px * in_w // out_w + 1, (px + 1) * in_w // out_w)
                sy0, sy1 = py * in_h // out_h, max(py * in_h // out_h + 1, (py + 1) * in_h // out_h)
                cells = [dots[sy][sx] for sy in range(sy0, min(sy1, in_h))
                         for sx in range(sx0, min(sx1, in_w))]
                if cells and sum(cells) / len(cells) >= threshold:
                    code |= 1 << bit
            chars.append(chr(0x2800 + code))
        out.append("".join(chars))
    return out


def _logo_colour(i, total, phase):
    """Fixed gold (top) to red (base) gradient, gentle shimmer only."""
    import math
    t = i / max(total - 1, 1)
    shimmer = int(12 * math.sin(phase * 6.283 + i * 0.6))
    return (255, max(25, min(215, int(205 * (1 - t) + 32 * t) + shimmer)),
            int(45 * (1 - t)))


def _dashboard_frame(rain, phase, prompt_text, view=None):
    size = shutil.get_terminal_size((64, 24))
    cols, rows = size.columns, size.lines
    grid = _grid(cols, max(1, rows - 1), rain)
    w = min(56, cols - 4)
    x = max(0, (cols - w - 2) // 2)
    if view is not None:
        title, page_lines, page_note = view
        h = min(rows - 2, len(page_lines) + 4)
        y = max(0, (rows - h - 1) // 2)
        _card(grid, x, y, w, h, phase)
        _put(grid, x + 2, y + 1, title[:w - 4], _motion(phase))
        for i, line in enumerate(page_lines[:h - 4]):
            _put(grid, x + 2, y + 2 + i, line[:w - 4],
                 _motion(i / 12 + phase) if i % 3 == 0 else (245, 245, 245))
        if page_note:
            _put(grid, x + 2, y + h - 2, page_note[:w - 4], (255, 40, 40))
    else:
        # Logo at natural aspect, sized to the card (preview proportions):
        # emblem ~70% of card width, KELICK text matching, never cropped.
        logo_w = max(20, min(28, w - 12))
        if rows < 42:
            logo_w = min(logo_w, 22)
        if rows < 32:
            logo_w = min(logo_w, 18)
        emblem = _scale_braille(SPLASH_EMBLEM, logo_w)
        # Keyboard-open heights: emblem only so menu+prompt stay visible.
        text = ([] if rows < 28 else
                _scale_braille(SPLASH_TEXT, logo_w, threshold=0.55))
        info = ["Obi Emeka · kelickhub.com.ng",
                "IG @k3lick · TikTok @kelickhub",
                "YouTube @Kel_ick · Mushin, Lagos"]
        info = [ln for ln in info if len(ln) <= w - 4]
        if rows < 34:
            info = info[:2]
        if rows < 30:
            info = info[:1]
        if rows < 28:
            info = []
        header_h = 2 + len(emblem) + len(text) + 1 + len(info)
        menu_h = 9
        total_h = header_h + 2 + menu_h
        # Preview layout: cards anchored near the top, prompt directly
        # under the menu, dense rain filling the rest of the screen.
        y = 1 if rows >= total_h + 4 else max(0, (rows - total_h - 1) // 2)
        _card(grid, x, y, w, header_h, phase)
        logo_lines = emblem + text
        for i, line in enumerate(logo_lines):
            _put(grid, x + max(1, (w - len(line)) // 2), y + 1 + i,
                 line, _logo_colour(i, len(logo_lines), phase))
        ky = y + 1 + len(logo_lines)
        _put(grid, x + max(0, (w - 17) // 2), ky, "KNOWLEDGE IS FREE", (255, 30, 36))
        for i, line in enumerate(info):
            _put(grid, x + max(1, (w - len(line)) // 2), ky + 1 + i,
                 line, (120, 220, 255))
        my = y + header_h + 2
        _card(grid, x, my, w, menu_h, phase + 0.25)
        _put(grid, x + 2, my + 1, "☰  M E N U", _motion(phase + 0.25))
        for i, (num, _cmd, label) in enumerate(MENU):
            if w < 50 and num == "4":
                label = "Links — IG, TikTok, website"
            yy = my + 2 + i
            _put(grid, x + 3, yy, "▓▓▓", (60, 0, 0))          # button shadow
            _put(grid, x + 2, yy, f" {num} ", (20, 0, 0))     # 3D button face
            for cx in range(x + 2, x + 5):
                if 0 <= yy < rows and cx < cols:
                    grid[yy][cx][2] = _motion(i / 6 + phase)
            _put(grid, x + 7, yy, label[:w - 9], _motion(i / 10 + phase))
        # Prompt inside the rain, right below the menu like the preview.
        py = my + menu_h + 1
        if py < rows:
            _put(grid, x, py, prompt_text.strip()[:w], (255, 200, 40))
            prompt_text = ""
    prompt = c(GOLD, prompt_text)
    return _render(grid, prompt), rows


def _read_choice(rain, prompt_text, view=None):
    """Animate matrix while waiting; return the entered line."""
    if not ANIMATE:
        frame, _rows = _dashboard_frame(rain, 0.0, prompt_text, view)
        print(frame)
        return input().strip()
    import select
    buf = ""
    phase = 0.0
    old = None
    try:
        import termios, tty
        old = termios.tcgetattr(sys.stdin.fileno())
        tty.setcbreak(sys.stdin.fileno())
    except Exception:
        old = None
    try:
        while True:
            frame, rows = _dashboard_frame(
                rain, phase, prompt_text + buf, view)
            sys.stdout.write(frame); sys.stdout.flush()
            ready, _, _ = select.select([sys.stdin], [], [], 0.09)
            if ready:
                ch = os.read(sys.stdin.fileno(), 1).decode("utf-8", "ignore")
                if ch in ("\r", "\n"):
                    return buf.strip()
                if ch in ("\x03", "\x04"):
                    raise KeyboardInterrupt
                if ch in ("\x7f", "\x08"):
                    buf = buf[:-1]
                elif ch.isprintable() and len(buf) < 20:
                    buf += ch
            rain.advance(rows)
            phase = (phase + 0.02) % 1.0
    finally:
        if old is not None:
            import termios
            termios.tcsetattr(sys.stdin.fileno(), termios.TCSADRAIN, old)


def _show_card(rain, cmd):
    import re, textwrap
    title, fn = SECTIONS[cmd]
    plain = [re.sub(r"\033\]8;;[^\033]*\033\\", "",
                    re.sub(r"\033\[[0-9;]*m", "", line)) for line in fn()]
    width = max(30, min(52, shutil.get_terminal_size((64, 24)).columns - 8))
    lines = []
    for line in plain:
        lines.extend(textwrap.wrap(line, width) or [""])
    page = 0
    while True:
        rows = shutil.get_terminal_size((64, 24)).lines
        per = max(4, rows - 7)
        chunk = lines[page * per:(page + 1) * per]
        more = (page + 1) * per < len(lines)
        note = f"page {page + 1} — Enter for more" if more else ""
        choice = _read_choice(
            rain, "  Enter › more  ·  q back  " if more else "  Enter › back  ",
            view=(title, chunk, note))
        if more and choice.lower() not in ("q", "0", "back"):
            page += 1
        else:
            return


def _menu():
    rain = _Rain(shutil.get_terminal_size((64, 24)).columns)
    while True:
        try:
            choice = _read_choice(rain, "  Tap a number › ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        picked = {num: cmd for num, cmd, _ in MENU}.get(choice)
        if picked == "exit" or choice.lower() in ("q", "quit", "exit"):
            return 0
        if picked:
            try:
                _show_card(rain, picked)
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
        # invalid choice: redraw dashboard (matrix keeps falling)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="kelick",
        description="Obi Emeka (Kelick) — bio, works, links and services.",
    )
    parser.add_argument("--version", action="version", version=f"kelick {__version__}")
    sub = parser.add_subparsers(dest="cmd")
    for name in ("bio", "works", "links", "prices", "cv", "all"):
        sub.add_parser(name)
    args = parser.parse_args(argv)

    if args.cmd is None:
        if TTY:
            return menu()
        banner()
        for cmd in ("bio", "works", "links", "prices"):
            show(cmd)
        return 0
    if args.cmd == "all":
        banner()
        for cmd in ("bio", "works", "links", "prices"):
            show(cmd)
        return 0
    banner()
    show(args.cmd)
    return 0


if __name__ == "__main__":
    sys.exit(main())
