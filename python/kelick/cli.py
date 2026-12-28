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


def _menu():
    banner()
    type_out(c(GOLD, "\n  Welcome. Pick a button:\n")) if WIDTH >= 50 else None
    lines = []
    for num, _cmd, label in MENU:
        if WIDTH < 50 and num == "4":
            label = "Links — IG, TikTok, website"
        lines.append(f"{c(f'{GOLD_BG};{BLACK}', ' ' + num + ' ')}  {label}")
    card(lines, title="☰  MENU")
    while True:
        try:
            choice = input(c(GOLD, "  Tap a number › " if WIDTH < 50 else "\n  Tap a number › ")).strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        picked = {num: cmd for num, cmd, _ in MENU}.get(choice)
        if picked == "exit" or choice.lower() in ("q", "quit", "exit"):
            type_out(c(GOLD, "\n  Thanks for stopping by — kelickhub.com.ng\n"))
            return 0
        if picked:
            print()
            show(picked)
        else:
            print(c(RED, "  Pick 1–5, or 0 to exit."))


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
