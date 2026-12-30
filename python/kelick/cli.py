"""kelick — Obi Emeka in your terminal.

Interactive card menu with banner, typing animation and clickable
links. Direct commands: kelick bio|works|links|prices|cv|contact
One-tap open commands: kelick website|services|whatsapp|email|github|youtube|instagram|tiktok|x
Colour/animation disable automatically when not a terminal, when
NO_COLOR is set, or with KELICK_NO_ANIMATION=1.
"""
import argparse
import os
import sys
import time

from . import __version__
from .data import BIO, CONTACT_ACTIONS, LINKS, PRICES, WORKS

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
    # Only https/mailto links become OSC 8 hyperlinks; anything else
    # (or a URL carrying control characters) renders as plain text,
    # so a bad data entry can never inject terminal escape sequences.
    if not COLOUR or not url.startswith(("https://", "mailto:")) or any(ord(ch) < 32 for ch in url):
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
    """Structured profile — existing BIO/WORKS/LINKS facts only."""
    import textwrap
    sections = [
        ("IDENTITY", [
            "Obi Emeka (Kelick) — Mushin, Lagos, Nigeria.",
            "Runs KELICK and Kelick Tech Hub (kelickhub.com.ng).",
        ]),
        ("PROFESSIONAL EXPERTISE", [
            "AI/LLM agent specialist · Cybersecurity · Design.",
            "Free C++/Linux teaching and daily tech news.",
            "Websites and automation for businesses.",
        ]),
        ("EDUCATION", [
            "Computer Science graduate, YABATECH.",
        ]),
        ("PROJECTS", [f"{name} — {desc}" for name, _url, desc in WORKS]),
        ("EXPERIENCE", [
            "Bug bounty hunter and graphic designer since 2017.",
            "Author and musician.",
        ]),
        ("CONTACT", [
            "Website   " + link(*CONTACT_ACTIONS["website"]),
            "Services  " + link(*CONTACT_ACTIONS["services"]),
            "Email     " + link(*CONTACT_ACTIONS["email"]),
            "WhatsApp  " + link(*CONTACT_ACTIONS["whatsapp"]),
            "GitHub    " + link("https://github.com/k3lick", "github.com/k3lick"),
        ]),
    ]
    out = []
    for title, items in sections:
        out.append(c(GOLD, title))
        for item in items:
            if "\033" in item:
                out.append("  " + item)
            else:
                out.extend("  " + ln for ln in textwrap.wrap(item, INNER - 2))
        out.append("")
    return out[:-1]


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
    labels = {"Email": "obie22221@gmail.com", "WhatsApp": "Chat on WhatsApp"}
    for key, value in LINKS.items():
        label = labels.get(key, value.replace("https://", "") if WIDTH < 50 else value)
        shown = link(value, label)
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
    out.append("Estimator  " + link(*CONTACT_ACTIONS["services"]))
    out.append("WhatsApp   " + link(*CONTACT_ACTIONS["whatsapp"]))
    out.append("Email      " + link(*CONTACT_ACTIONS["email"]))
    return out


def cv_lines():
    return [
        link("https://github.com/k3lick/kelick/tree/main/cv"),
        "AI and Automation · Cybersecurity · Graphic Design and Video",
    ]


def contact_lines():
    return [
        c(BOLD, "Interested? Tap a link, or type its letter:"),
        "",
        "[W] Website   " + link(*CONTACT_ACTIONS["website"]),
        "[S] Services  " + link(*CONTACT_ACTIONS["services"]),
        "[H] WhatsApp  " + link(*CONTACT_ACTIONS["whatsapp"]),
        "[E] Email     " + link(*CONTACT_ACTIONS["email"]),
        "[G] GitHub    " + link(*CONTACT_ACTIONS["github"]),
        "[Y] YouTube   " + link(*CONTACT_ACTIONS["youtube"]),
        "[I] Instagram " + link(*CONTACT_ACTIONS["instagram"]),
        "[T] TikTok    " + link(*CONTACT_ACTIONS["tiktok"]),
        "[X] X         " + link(*CONTACT_ACTIONS["x"]),
        "",
        c(DIM, "WhatsApp and email open with a message ready to send."),
        c(DIM, "Direct: kelick website|whatsapp|email"),
        c(DIM, "        kelick github|youtube|instagram"),
        c(DIM, "        kelick tiktok|x"),
    ]


SECTIONS = {
    "bio": ("[1] ABOUT ME", bio_lines),
    "works": ("[2] MY WORK", works_lines),
    "prices": ("[3] SERVICE PRICES", prices_lines),
    "links": ("[4] LINKS", links_lines),
    "cv": ("[5] MY CV", cv_lines),
    "contact": ("[6] HIRE / CONTACT", contact_lines),
}

MENU = [
    ("1", "bio", "ABOUT ME"),
    ("2", "works", "MY WORK"),
    ("3", "prices", "SERVICE PRICES"),
    ("4", "links", "LINKS"),
    ("5", "cv", "MY CV"),
    ("6", "contact", "HIRE / CONTACT"),
    ("0", "exit", "EXIT"),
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

def _restore_terminal():
    if TTY:
        try:
            sys.stdout.write("\033[?7h\033[?25h\033[?1049l")
            sys.stdout.flush()
        except Exception:
            pass


def menu():
    # Restore the terminal even if killed (SIGTERM/SIGHUP), not only
    # on clean exit — otherwise the shell is left in alternate screen
    # with hidden cursor and autowrap off.
    import signal
    def _on_signal(signum, _frame):
        _restore_terminal()
        raise SystemExit(128 + signum)
    for sig in (signal.SIGTERM, getattr(signal, "SIGHUP", signal.SIGTERM)):
        try:
            signal.signal(sig, _on_signal)
        except (ValueError, OSError):
            pass  # not main thread / unsupported: finally still covers exit
    # Alternate screen: dashboard opens on a fresh page; exit returns
    # to the terminal exactly as it was before `kelick` ran.
    if TTY:
        # Hide cursor and disable autowrap: full-width lines must never
        # wrap/scroll, which caused the dashboard shake/double-print.
        sys.stdout.write("\033[?1049h\033[?25l\033[?7l\033[H\033[2J")
        sys.stdout.flush()
    try:
        splash()
        return _menu()
    finally:
        _restore_terminal()



# --- eDEX dashboard (layout 1.2.0; matrix stopped 1.2.1; diff render 1.2.2) ---
# Clean dark background on the main dashboard: no falling matrix rain
# here (splash keeps it). Dotted gold<->red logo/borders, motion colour.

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


def _grid(cols, rows, rain=None):
    # Main dashboard: clean dark background, no matrix rain (1.2.1).
    # Matrix rain lives only on the opening splash logo screen.
    return [[[" ", None, None] for _ in range(cols)] for _ in range(rows)]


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


def _render_lines(grid, prompt):
    out = []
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
    return out


def _render(grid, prompt):
    return "\033[H" + "\n".join(_render_lines(grid, prompt))


# Diff rendering (1.2.2): remember the last dashboard frame and only
# rewrite lines that changed, by absolute cursor positioning. No
# full-screen clear/redraw per frame, so no shake or double-print.
_PREV_FRAME = None  # (cols, rows, tuple-of-lines)


def _draw_dashboard(lines, cols, rows):
    global _PREV_FRAME
    prev = _PREV_FRAME
    if prev is None or prev[0] != cols or prev[1] != rows:
        out = ["\033[H\033[2J"]
        for i, line in enumerate(lines):
            out.append(f"\033[{i + 1};1H{line}{RESET}\033[K")
        sys.stdout.write("".join(out)); sys.stdout.flush()
    else:
        out = []
        for i, line in enumerate(lines):
            if i >= len(prev[2]) or prev[2][i] != line:
                out.append(f"\033[{i + 1};1H{line}{RESET}\033[K")
        if out:
            sys.stdout.write("".join(out)); sys.stdout.flush()
    _PREV_FRAME = (cols, rows, tuple(lines))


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



# --- eDEX-pattern dashboard (1.2.0) ----------------------------------
# Layout inspiration: eDEX-UI command centre, original code.
# Laptop >=100 cols three-column, tablet two-column, phone stacked.
_START = time.time()
_GOLD=(255,215,0); _CHAMP=(212,175,55); _RED=(255,30,36)
_WHITE=(245,245,245); _DIM=(170,145,95); _GREEN=(0,255,90)
_PANEL=(18,7,7); _KEYBG=(45,11,11)

def _panel(grid,x,y,w,h,title,phase):
    if w<4 or h<3: return
    for rr in range(y,y+h):
        for cx in range(x,x+w):
            if 0<=rr<len(grid) and 0<=cx<len(grid[rr]):
                grid[rr][cx]=[" ",None,_PANEL]
    col=_motion(0.18+phase)
    for cx in range(x+2,x+w-2):
        _put(grid,cx,y,"─",col,_PANEL); _put(grid,cx,y+h-1,"─",col,_PANEL)
    for rr in range(y+1,y+h-1):
        _put(grid,x,rr,"│",col,_PANEL); _put(grid,x+w-1,rr,"│",col,_PANEL)
    _put(grid,x,y,"╱",_GOLD,_PANEL); _put(grid,x+w-1,y,"╲",_GOLD,_PANEL)
    _put(grid,x,y+h-1,"╲",_RED,_PANEL); _put(grid,x+w-1,y+h-1,"╱",_RED,_PANEL)
    if h>4 and w>6:
        _put(grid,x+1,y+1,"⌜",_GOLD,_PANEL); _put(grid,x+w-2,y+1,"⌝",_GOLD,_PANEL)
        _put(grid,x+1,y+h-2,"⌞",_RED,_PANEL); _put(grid,x+w-2,y+h-2,"⌟",_RED,_PANEL)
    _put(grid,x+3,y,f" {title} "[:max(0,w-6)],_GOLD,_PANEL)

def _meter(grid,x,y,label,val,phase,w=12,text=None):
    """Bar with numerical value beside it. val=None -> n/a, empty bar."""
    _put(grid,x,y,label,_DIM,_PANEL)
    bx=x+len(label)+1
    if val is None:
        filled=0; shown=text or "n/a"
    else:
        val=max(0.0,min(1.0,val)); filled=int(round(w*val))
        shown=text or f"{val*100:.0f}%"
    for i in range(w):
        _put(grid,bx+i,y,"█" if i<filled else "░",
             _motion(i/max(w,1)*0.5+phase) if i<filled else (80,55,40),_PANEL)
    _put(grid,bx+w+1,y,shown,_WHITE,_PANEL)

_METRIC_STATE={}
def _read_text(path):
    with open(path, encoding="utf-8", errors="ignore") as fh:
        return fh.read()


def _cpu_percent():
    """Actual CPU utilisation from /proc/stat jiffy deltas."""
    try:
        parts=[int(v) for v in _read_text("/proc/stat").splitlines()[0].split()[1:]]
    except Exception:
        return None
    idle=parts[3]+(parts[4] if len(parts)>4 else 0); total=sum(parts)
    prev=_METRIC_STATE.get("cpu")
    _METRIC_STATE["cpu"]=(idle,total)
    if not prev or total<=prev[1]:
        return None  # first frame: no delta yet, honest n/a
    return min(1.0, max(0.0, 1-(idle-prev[0])/(total-prev[1])))

def _mem_percent():
    try:
        info={}
        for line in _read_text("/proc/meminfo").splitlines():
            k,v=line.split(":",1); info[k]=float(v.split()[0])
        total=info.get("MemTotal",0); avail=info.get("MemAvailable",0)
        if total:
            return 1-avail/total, f"{(total-avail)/1048576:.1f}/{total/1048576:.1f}G"
    except Exception:
        pass
    return None,None

def _net_status():
    """Real interface state + throughput delta. No fabricated values."""
    import glob
    up=[]; rx=tx=0
    for path in sorted(glob.glob("/sys/class/net/*")):
        name=path.rsplit("/",1)[-1]
        if name=="lo": continue
        try:
            state=_read_text(path+"/operstate").strip()
            rx+=int(_read_text(path+"/statistics/rx_bytes"))
            tx+=int(_read_text(path+"/statistics/tx_bytes"))
        except Exception:
            continue
        if state=="up": up.append(name)
    now=time.time(); prev=_METRIC_STATE.get("net")
    _METRIC_STATE["net"]=(now,rx,tx)
    rate=None
    if prev and now>prev[0]:
        rate=max(0.0, ((rx-prev[1])+(tx-prev[2]))/(now-prev[0])/1024)  # KiB/s
    return up,rate

def _battery():
    """Battery % where supported: sysfs, else Termux API, else n/a."""
    import glob, json, shutil as _sh, subprocess
    for cap in sorted(glob.glob("/sys/class/power_supply/*/capacity")):
        try:
            pct=min(100,max(0,int(_read_text(cap))))
            status=""
            try: status=_read_text(cap.replace("capacity","status")).strip()
            except Exception: pass
            return pct/100, f"{pct}%{chr(32)+status[:4] if status else chr(39)+chr(39)}"
        except Exception:
            continue
    now=time.time(); cached=_METRIC_STATE.get("batt")
    if cached and now-cached[0]<15:
        return cached[1],cached[2]
    result=(None,None)
    exe=_sh.which("termux-battery-status")
    if exe:
        try:
            out=subprocess.run([exe],capture_output=True,text=True,timeout=3)
            data=json.loads(out.stdout); pct=min(100,max(0,int(data["percentage"])))
            result=(pct/100,f"{pct}% {str(data.get('status',''))[:4]}".strip())
        except Exception:
            pass
    _METRIC_STATE["batt"]=(now,result[0],result[1])
    return result

def _sysvals(phase):
    # Cache 1s: dashboard redraws at 5fps, /proc + sysfs reads and
    # the battery subprocess must not run on every frame.
    now=time.time(); cached=_METRIC_STATE.get("sysvals")
    if cached and now-cached[0]<1.0:
        return cached[1]
    cpu=_cpu_percent(); mem,mem_text=_mem_percent()
    up,rate=_net_status(); batt,batt_text=_battery()
    vals={"cpu":cpu,"mem":mem,"mem_text":mem_text,"net_up":up,
            "net_rate":rate,"batt":batt,"batt_text":batt_text}
    _METRIC_STATE["sysvals"]=(now,vals)
    return vals

def _clock_up():
    clock=time.strftime("%H:%M:%S")
    up=int(time.time()-_START)
    return clock,f"{up//3600:02d}:{up%3600//60:02d}:{up%60:02d}"

def _putc(grid,cx,y,text,fg,bg=None):
    _put(grid,cx-len(text)//2,y,text,fg,bg)

def _logo_put(grid,cx,y,w,phase,emblem_only=False):
    emb=_scale_braille(SPLASH_EMBLEM,w)
    txt=[] if emblem_only else _scale_braille(SPLASH_TEXT,w,threshold=0.55)
    lines=emb+txt
    for i,line in enumerate(lines):
        _put(grid,cx-len(line)//2,y+i,line,_logo_colour(i,len(lines),phase),_PANEL)
    return len(lines)

def _menu_put(grid,x,y,phase,compact=False):
    labels=[label for _n,_c,label in MENU]
    for i,(num,_cmd,_label) in enumerate(MENU):
        yy=y+(i if compact else i*2)
        _put(grid,x,yy,f"[{num}]",_motion(i/10+phase),(55,13,13))
        _put(grid,x+4,yy,labels[i],_WHITE,_PANEL)

def _keyboard(grid,y,cols,phase):
    _panel(grid,0,y,cols,4,"COMMAND KEYBOARD" if cols>=64 else "COMMAND",phase)
    keys=["1 ABOUT ME","2 MY WORK","3 PRICES","4 LINKS","5 MY CV","6 CONTACT","0 EXIT"] if cols>=100 else ["1 ABOUT","2 WORK","3 PRICES","4 LINKS","5 CV","6 CONTACT","0 EXIT"]
    if cols>=64:
        kw=(cols-2)//7
        for i,k in enumerate(keys):
            _put(grid,1+i*kw,y+1,f"[ {k} ]".center(kw-1),_motion(i/10+phase),_KEYBG)
            _put(grid,1+i*kw,y+2,"▔"*(kw-2),_DIM,_PANEL)
    else:
        kw=(cols-2)//4
        for i,k in enumerate(keys):
            _put(grid,1+(i%4)*kw,y+1+i//4,f"[{k}]".center(kw-1),_motion(i/10+phase),_KEYBG)

def _terminal_put(grid,x,y,w,phase,max_lines=6):
    lines=["kelick@hub:~$ pricing",
           "Starter ₦75,000 · Business ₦150,000",
           "E-commerce ₦300,000 · Booking ₦250,000",
           "Automation ₦50,000 · Linux ₦25,000",
           "50% deposit / 50% before handover",
           "kelick@hub:~$ ▊"]
    for i,s in enumerate(lines[:max_lines]):
        _put(grid,x,y+i,s[:w],_GREEN if s.startswith("kelick") else _WHITE,_PANEL)

def _dashboard_frame(rain, phase, prompt_text, view=None):
    size=shutil.get_terminal_size((64,24)); cols,rows=size.columns,size.lines
    gh=max(1,rows-1); grid=_grid(cols,gh,rain)
    m=_sysvals(phase); cpu,mem=m['cpu'],m['mem']; clock,up=_clock_up()
    form="LAPTOP" if cols>=100 else "TABLET" if cols>=64 else "MOBILE"
    if view is not None:
        title,page_lines,page_note=view
        kb_y=gh-4; h=max(6,kb_y-1)
        w=min(cols,72) if cols>=64 else cols; x=max(0,(cols-w)//2)
        _put(grid,1,0,"KELICK-OS // TERMINAL",_GOLD)
        _put(grid,max(1,cols-24),0,f"{clock}  FORM: {form}",_DIM)
        _panel(grid,x,1,w,h,title.strip("◆▸↗₦▤ "),phase)
        for i,line in enumerate(page_lines[:h-4]):
            _put(grid,x+2,3+i,line[:w-4],_motion(i/12+phase) if i%3==0 else _WHITE,_PANEL)
        if page_note: _put(grid,x+2,1+h-2,page_note[:w-4],_RED,_PANEL)
        _keyboard(grid,kb_y,cols,phase)
        return _render_lines(grid,c(GOLD,prompt_text)),rows
    _put(grid,1,0,"KELICK-OS // COMMAND CENTRE" if cols>=64 else "KELICK-OS",_GOLD)
    right=f"{clock}  FORM: {form}"
    _put(grid,max(1,cols-len(right)-1),0,right,_DIM)
    kb_y=gh-4; main_h=max(8,kb_y-1)
    if cols>=100:  # laptop three-column
        lw=rw=28; cw=cols-lw-rw-2; cx=lw+1; rx=cx+cw+1
        _panel(grid,0,1,lw,main_h,"SYSTEM",phase)
        _meter(grid,2,3,"CPU",cpu,phase,11)
        _meter(grid,2,5,"MEM",mem,phase,11,text=m["mem_text"])
        _put(grid,2,7,"NET  "+(("UP "+",".join(m["net_up"]))[:20] if m["net_up"] else "DOWN/n/a"),_GREEN if m["net_up"] else _RED,_PANEL)
        if m["net_rate"] is not None:
            _put(grid,2,8,f"     {m['net_rate']:.0f} KiB/s",_DIM,_PANEL)
        _meter(grid,2,9,"BAT",m["batt"],phase,11,text=m["batt_text"])
        _put(grid,2,11,f"CLOCK  {clock}",_WHITE,_PANEL)
        _put(grid,2,12,f"SESSION {up}",_WHITE,_PANEL)
        _put(grid,2,13,"STATUS ● ONLINE",_GREEN,_PANEL)
        _put(grid,2,14,"LOC    LAGOS NG",_DIM,_PANEL)
        _put(grid,2,16,"─ MENU ─",_GOLD,_PANEL)
        _menu_put(grid,2,18,phase)
        _put(grid,2,1+main_h-3,f"kelick {__version__}",_DIM,_PANEL)
        th=max(8,main_h//3); lh=main_h-th
        _panel(grid,cx,1,cw,lh,"KELICK // MAIN",phase)
        logo_w=max(22,min(32,cw-24, (lh-5)*2))
        n=_logo_put(grid,cx+cw//2,2,logo_w,phase,emblem_only=lh<16)
        _putc(grid,cx+cw//2,2+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
        if 3+n<1+lh: _putc(grid,cx+cw//2,3+n,"DIGITAL DEVELOPER • TECHNOLOGIST",_CHAMP,_PANEL)
        if 4+n<1+lh: _putc(grid,cx+cw//2,4+n,"CODE • INNOVATE • AUTOMATE • SECURE",_DIM,_PANEL)
        _panel(grid,cx,1+lh,cw,th,"TERMINAL",phase)
        _terminal_put(grid,cx+2,3+lh,cw-4,phase)
        ph=main_h//2
        _panel(grid,rx,1,rw,ph,"PROFILE",phase)
        for i,s in enumerate(["Obi Emeka","AI/LLM Agent Dev","C++ · Linux Teacher","Mushin, Lagos","","IG     @k3lick","TikTok @kelickhub","YT     @Kel_ick","Web [W] kelickhub","       .com.ng","WhatsApp [H]","Email [E]"]):
            if 3+i<1+ph: _put(grid,rx+2,3+i,s,_WHITE if i<4 else _CHAMP,_PANEL)
        _panel(grid,rx,1+ph,rw,main_h-ph,"NETWORK",phase)
        _put(grid,rx+2,3+ph,"LINK "+(("UP "+",".join(m["net_up"]))[:18] if m["net_up"] else "DOWN/n/a"),_GREEN if m["net_up"] else _RED,_PANEL)
        if m["net_rate"] is not None:
            _put(grid,rx+2,4+ph,f"RATE {m['net_rate']:.0f} KiB/s",_WHITE,_PANEL)
        _meter(grid,rx+2,5+ph,"BAT",m["batt"],phase,11,text=m["batt_text"])
        for i,s in enumerate(["NODES 6 COUNTRIES","OKAVANGO ● SYNC","GITHUB k3lick",f"PYPI kelick {__version__}","PACKAGES ● LIVE"]):
            yy=7+ph+i*2
            if yy<1+main_h: _put(grid,rx+2,yy,s,_DIM,_PANEL)
    elif cols>=64:  # tablet two-column
        lw=30; cw=cols-lw-1; cx=lw+1
        _panel(grid,0,1,lw,main_h,"SYSTEM",phase)
        _meter(grid,2,3,"CPU",cpu,phase,12)
        _meter(grid,2,5,"MEM",mem,phase,12,text=m["mem_text"])
        _put(grid,2,7,"NET  "+(("UP "+",".join(m["net_up"]))[:22] if m["net_up"] else "DOWN/n/a"),_GREEN if m["net_up"] else _RED,_PANEL)
        if m["net_rate"] is not None:
            _put(grid,2,8,f"     {m['net_rate']:.0f} KiB/s",_DIM,_PANEL)
        _meter(grid,2,9,"BAT",m["batt"],phase,12,text=m["batt_text"])
        _put(grid,2,11,f"CLOCK  {clock}",_WHITE,_PANEL)
        _put(grid,2,12,f"SESSION {up}",_WHITE,_PANEL)
        _put(grid,2,13,"STATUS ● ONLINE",_GREEN,_PANEL)
        _put(grid,2,15,"─ MENU ─",_GOLD,_PANEL)
        _menu_put(grid,2,17,phase,compact=main_h<30)
        th=max(8,main_h//3); lh=main_h-th
        _panel(grid,cx,1,cw,lh,"KELICK // MAIN",phase)
        logo_w=max(20,min(30,cw-16,(lh-5)*2))
        n=_logo_put(grid,cx+cw//2,2,logo_w,phase,emblem_only=lh<16)
        _putc(grid,cx+cw//2,2+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
        if 3+n<1+lh: _putc(grid,cx+cw//2,3+n,"Obi Emeka · Mushin, Lagos",_CHAMP,_PANEL)
        if 4+n<1+lh: _putc(grid,cx+cw//2,4+n,"IG @k3lick · TikTok @kelickhub",_DIM,_PANEL)
        _panel(grid,cx,1+lh,cw,th,"TERMINAL",phase)
        _terminal_put(grid,cx+2,3+lh,cw-4,phase)
    else:  # phone stacked, preview proportions scaled to height
        y=1
        sys_h=7 if gh>=44 else 5
        _panel(grid,0,y,cols,sys_h,"SYSTEM",phase)
        mw=max(4,(cols-24)//2)
        _meter(grid,2,y+1,"CPU",cpu,phase,mw); _meter(grid,cols//2+2,y+1,"MEM",mem,phase,mw)
        if sys_h>=7:
            _put(grid,2,y+2,"NET "+(("UP "+",".join(m["net_up"]))[:16] if m["net_up"] else "DOWN/n/a"),_GREEN if m["net_up"] else _RED,_PANEL)
            _meter(grid,cols//2+2,y+2,"BAT",m["batt"],phase,mw,text=m["batt_text"])
            _put(grid,2,y+3,f"SESSION {up}  LAGOS NG",_WHITE,_PANEL)
            _put(grid,2,y+4,"STATUS ● ONLINE",_GREEN,_PANEL)
            _put(grid,2,y+5,f"kelick {__version__}",_DIM,_PANEL)
        else:
            _put(grid,2,y+2,f"{clock} ● ONLINE",_GREEN,_PANEL)
            _put(grid,2,y+3,f"kelick {__version__}  SESSION {up}",_DIM,_PANEL)
        y+=sys_h
        # Reserve menu/profile 8, terminal 6, keyboard 4, prompt row.
        logo_h=max(9,gh-y-9-6-4)
        _panel(grid,0,y,cols,logo_h,"KELICK // MAIN",phase)
        logo_w=max(18,min(26,cols-14,(logo_h-4)*2))
        n=_logo_put(grid,cols//2,y+1,logo_w,phase,emblem_only=logo_h<14)
        if y+1+n<y+logo_h: _putc(grid,cols//2,y+1+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
        if y+2+n<y+logo_h: _putc(grid,cols//2,y+2+n,"DIGITAL DEVELOPER • TECH",_CHAMP,_PANEL)
        y+=logo_h
        half=cols//2
        _panel(grid,0,y,half,9,"MENU",phase); _panel(grid,half,y,cols-half,9,"PROFILE",phase)
        _menu_put(grid,2,y+1,phase,compact=True)
        for i,s in enumerate(["Obi Emeka","Mushin, Lagos","IG @k3lick","TikTok @kelickhub","YT @Kel_ick","kelickhub.com.ng","[W]Web [H]WA [E]Mail"]):
            _put(grid,half+2,y+1+i,s[:cols-half-3],_WHITE if i<2 else _CHAMP,_PANEL)
        y+=9
        term_h=max(4,gh-y-4)
        _panel(grid,0,y,cols,term_h,"TERMINAL",phase)
        _terminal_put(grid,2,y+1,cols-4,phase,max_lines=max(1,term_h-2))
    _keyboard(grid,kb_y,cols,phase)
    return _render_lines(grid,c(GOLD,prompt_text)),rows


def _read_choice(rain, prompt_text, view=None):
    """Animate dashboard motion colours while waiting; return the line."""
    if not ANIMATE:
        lines, _rows = _dashboard_frame(rain, 0.0, prompt_text, view)
        print("\n".join(lines))
        return input().strip()
    import select
    buf = ""
    old = None
    try:
        import termios, tty
        old = termios.tcgetattr(sys.stdin.fileno())
        tty.setcbreak(sys.stdin.fileno())
    except Exception:
        old = None
    try:
        while True:
            # Fixed phase: motion-colour cycling rewrote most lines
            # every frame and shook the dashboard. The gold->red
            # gradient stays; only clock/session/meter lines change,
            # once a second, and diff rendering rewrites just those.
            phase = 0.0
            lines, rows = _dashboard_frame(
                rain, phase, prompt_text + buf, view)
            size = shutil.get_terminal_size((64, 24))
            _draw_dashboard(lines, size.columns, size.lines)
            ready, _, _ = select.select([sys.stdin], [], [], 0.2)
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


def _exit_sequence(rain):
    """Confirm, stop animation, closing emblem. True = exit."""
    lines = ["", "Shut down KELICK-OS?", "",
             "[Y] EXIT    [N] BACK TO DASHBOARD", ""]
    try:
        choice = _read_choice(rain, "  Confirm exit? Y/N › ",
                              view=("[0] EXIT", lines, ""))
    except (EOFError, KeyboardInterrupt):
        return True
    if choice.lower() not in ("y", "yes", "0"):
        return False
    # Closing emblem: static frame (animation stopped), then cleanup
    # happens in menu()'s finally (cursor/autowrap/alternate screen).
    size = shutil.get_terminal_size((64, 24))
    cols, rows = size.columns, size.lines
    grid = _grid(cols, max(1, rows - 1))
    logo_w = max(18, min(30, cols - 14))
    n = _logo_put(grid, cols // 2, max(1, rows // 2 - 8), logo_w, 0.0)
    _putc(grid, cols // 2, max(1, rows // 2 - 8) + n, "KNOWLEDGE IS FREE", _RED, _PANEL)
    _putc(grid, cols // 2, max(1, rows // 2 - 8) + n + 2,
          "KELICK-OS closed · kelickhub.com.ng", _CHAMP, _PANEL)
    _draw_dashboard(_render_lines(grid, ""), cols, rows)
    time.sleep(1.2)
    return True


def open_action(name):
    """Open a fixed contact URL in the browser/WhatsApp/mail app."""
    url, label = CONTACT_ACTIONS[name]
    import shutil as _sh
    import subprocess
    opener = None
    if os.environ.get("TERMUX_VERSION") or "com.termux" in os.environ.get("PREFIX", ""):
        opener = _sh.which("termux-open-url")
    if opener:
        subprocess.Popen([opener, url], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return True
    if sys.platform.startswith("win"):
        os.startfile(url)  # noqa: S606 - fixed URL from data.py
        return True
    opener = _sh.which("open" if sys.platform == "darwin" else "xdg-open")
    if opener:
        subprocess.Popen([opener, url], stdout=subprocess.DEVNULL,
                         stderr=subprocess.DEVNULL)
        return True
    import webbrowser
    return bool(webbrowser.open(url))


def _menu():
    rain = _Rain(shutil.get_terminal_size((64, 24)).columns)
    note = ""
    while True:
        try:
            choice = _read_choice(rain, note + "  Tap 0-6 · W web · H WhatsApp · E email · G GitHub · Y YouTube · I IG · T TikTok · X › ")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        note = ""
        action = {"w": "website", "s": "services", "h": "whatsapp",
                  "e": "email", "g": "github",
                  "y": "youtube", "i": "instagram", "t": "tiktok",
                  "x": "x"}.get(choice.lower())
        if action:
            try:
                open_action(action)
                note = f"  Opening {action} ·"
            except Exception:
                note = f"  Could not open {action} ·"
            continue
        picked = {num: cmd for num, cmd, _ in MENU}.get(choice)
        if picked == "exit" or choice.lower() in ("q", "quit", "exit"):
            if _exit_sequence(rain):
                return 0
            continue
        if picked:
            try:
                _show_card(rain, picked)
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
        elif choice:
            note = "  Invalid — tap 0-6/W/H/E/G/Y/I/T/X ·"
        # empty/invalid choice: redraw dashboard with validation note


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="kelick",
        description="Obi Emeka (Kelick) — bio, works, links and services.",
    )
    parser.add_argument("--version", action="version", version=f"kelick {__version__}")
    sub = parser.add_subparsers(dest="cmd")
    for name in ("bio", "works", "links", "prices", "cv", "contact", "all", "website", "services", "whatsapp", "email", "github", "youtube", "instagram", "tiktok", "x"):
        sub.add_parser(name)
    args = parser.parse_args(argv)

    if args.cmd is None:
        if TTY:
            return menu()
        banner()
        for cmd in ("bio", "works", "links", "prices", "contact"):
            show(cmd)
        return 0
    if args.cmd in CONTACT_ACTIONS:
        banner()
        show("contact")
        try:
            opened = open_action(args.cmd)
        except Exception:
            opened = False
        print(f"Opening {args.cmd}: {CONTACT_ACTIONS[args.cmd][0]}"
              if opened else
              f"Open this link: {CONTACT_ACTIONS[args.cmd][0]}")
        return 0 if opened else 1
    if args.cmd == "all":
        banner()
        for cmd in ("bio", "works", "links", "prices", "contact"):
            show(cmd)
        return 0
    banner()
    show(args.cmd)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        # e.g. `kelick all | head` — exit quietly, no traceback.
        try:
            sys.stdout.close()
        except Exception:
            pass
        sys.exit(0)
