"""kelick — Obi Emeka in your terminal.

Interactive card menu with banner, typing animation and clickable
links. Direct commands: kelick bio|works|links|prices|cv|contact
One-tap open commands: kelick website|services|whatsapp|email|github|youtube|instagram|tiktok|x
Colour/animation disable automatically when not a terminal, when
NO_COLOR is set (any value, per no-color.org), on TERM=dumb, or with
KELICK_NO_ANIMATION=1. KELICK_REDUCED_MOTION=1 also skips the splash;
KELICK_NO_SPLASH=1 skips only the splash. Any key skips the splash.

Exit codes: 0 ok · 1 no search match / data problem / open failed ·
2 bad command line (argparse).
"""
# Startup: only cheap stdlib at import time. argparse/textwrap/
# unicodedata are imported lazily by the functions that need them,
# so `kelick --version` and contact keys start fast on a phone.
import os
import re
import shutil
import sys
import time

from . import __version__
from . import actions as _actions
from . import backend as _backend
from . import metrics as _metrics
from .data import BIO, CONTACT_ACTIONS, LINKS, PRICES, WORKS

TTY = sys.stdout.isatty() and sys.stdin.isatty()
_DUMB = os.environ.get("TERM", "") == "dumb"
COLOUR = sys.stdout.isatty() and "NO_COLOR" not in os.environ and not _DUMB
REDUCED_MOTION = _backend.env_flag("KELICK_REDUCED_MOTION")
NO_SPLASH = REDUCED_MOTION or _backend.env_flag("KELICK_NO_SPLASH")
ANIMATE = (TTY and not _DUMB and not REDUCED_MOTION
           and not _backend.env_flag("KELICK_NO_ANIMATION"))

RESET = "\033[0m"
GOLD = "1;38;5;220"      # gloomy yellow / gold
GOLD_BG = "48;5;220"
RED = "1;38;5;196"
RED_BG = "48;5;124"      # deep reddish background
DARK_BG = "48;2;18;7;7"  # dashboard panel body (_PANEL), near-black
BORDER = "38;2;255;38;2"  # dashboard panel border (motion red-orange)
CHAMP = "38;2;212;175;55"  # dashboard champagne (profile/link text)
BLACK = "1;30"
WHITE = "1;37"
CYAN = CHAMP  # links match dashboard profile gold, not cyan
GREEN = "38;2;0;255;90"  # dashboard terminal green
DIM = "38;2;170;145;95"  # dashboard dim tan
BOLD = "1"

def width():
    """Card width for the CURRENT terminal size (resize-safe).

    Never wider than the terminal itself, so a 34-column phone
    terminal gets a 32-wide card instead of an overflowing 34.
    """
    cols = shutil.get_terminal_size((64, 24)).columns
    return max(20, min(64, cols - 2)) if cols >= 22 else max(10, cols)


def inner():
    return max(8, width() - 4)


# Back-compat snapshots for anything importing these names.
WIDTH = width()
INNER = inner()


def c(code, text):
    return f"\033[{code}m{text}{RESET}" if COLOUR else text


def link(url, text=None):
    text = text or url
    # Only https/mailto links become OSC 8 hyperlinks; anything else
    # (or a URL carrying control characters) renders as plain text,
    # so a bad data entry can never inject terminal escape sequences.
    if not COLOUR or not url.startswith(("https://", "mailto:")) or any(ord(ch) <= 32 or ord(ch) == 127 for ch in url) or "\\" in url:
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


_OSC8_RE = re.compile(r"\033\]8;;[^\033]*\033\\")
_ANSI_RE = re.compile(r"\033\[[0-9;]*m")


def strip_ansi(s):
    return _ANSI_RE.sub("", _OSC8_RE.sub("", s))


_UNICODEDATA = None


def visible_len(s):
    """Terminal cell width: wide chars count 2, combining marks 0."""
    global _UNICODEDATA
    if _UNICODEDATA is None:
        import unicodedata
        _UNICODEDATA = unicodedata
    total = 0
    for ch in strip_ansi(s):
        if _UNICODEDATA.combining(ch):
            continue
        total += 2 if _UNICODEDATA.east_asian_width(ch) in "WF" else 1
    return total


def card(lines, title=None):
    """Panel card in the dashboard design language (Kel, 31 Dec 2026:
    cards must match the dashboard previews): near-black panel body,
    thin red-orange angular border, gold title set into the top
    border, gold/red corner ticks — same as _panel()."""
    w, inn = width(), inner()
    title = title or "KELICK // MAIN"
    t = f" {title} "[:max(0, w - 6)]
    top = (c(GOLD, "╱") + c(BORDER, "─") + c(GOLD, t)
           + c(BORDER, "─" * max(0, w - 3 - visible_len(t)))
           + c(GOLD, "╲"))
    bottom = c(RED, "╲") + c(BORDER, "─" * (w - 2)) + c(RED, "╱")
    print(top)
    import textwrap
    wrapped = []
    for line in lines:
        if visible_len(line) <= inn:
            wrapped.append(line)
        else:
            # Wrap the plain text: wrapping raw escape sequences would
            # split OSC 8 hyperlinks / colour codes mid-sequence.
            wrapped.extend(textwrap.wrap(
                strip_ansi(line), inn,
                break_long_words=True, break_on_hyphens=False) or [""])
    for i, line in enumerate(wrapped):
        pad = inn - visible_len(line)
        # Corner ticks inside the padding, like dashboard panels.
        left = "⌜" if i == 0 else "⌞" if i == len(wrapped) - 1 else " "
        right = "⌝" if i == 0 else "⌟" if i == len(wrapped) - 1 else " "
        tick = GOLD if i == 0 else RED
        body = (c(tick, left) + " " + line
                + " " * max(pad, 0) + " " + c(tick, right))
        if COLOUR:
            body = body.replace(RESET, RESET + f"\033[{DARK_BG}m")
        print(c(BORDER, "│") + c(DARK_BG, body) + c(BORDER, "│"))
    print(bottom)


BANNER = [
    " ██╗  ██╗███████╗██╗     ██╗ ██████╗██╗  ██╗",
    " ██║ ██╔╝██╔════╝██║     ██║██╔════╝██║ ██╔╝",
    " █████╔╝ █████╗  ██║     ██║██║     █████╔╝",
    " ██╔═██╗ ██╔══╝  ██║     ██║██║     ██╔═██╗",
    " ██║  ██║███████╗███████╗██║╚██████╗██║  ██╗",
    " ╚═╝  ╚═╝╚══════╝╚══════╝╚═╝ ╚═════╝╚═╝  ╚═╝",
]


def banner():
    """Dotted gold-to-red KELICK logo panel, same as dashboard MAIN."""
    def ctr(text, code=GOLD):
        pad = max(0, (inner() - visible_len(text)) // 2)
        return " " * pad + c(code, text)
    art_w = max(16, min(34, inner()))
    art = (_scale_braille(SPLASH_EMBLEM, art_w)
           + _scale_braille(SPLASH_TEXT, art_w, threshold=0.55))
    lines = []
    for i, line in enumerate(art):
        r, g, b = _logo_colour(i, len(art), 0.0)
        lines.append(ctr(line.rstrip(), f"38;2;{r};{g};{b}"))
    lines.append(ctr("KNOWLEDGE IS FREE", RED))
    lines.append(ctr("DIGITAL DEVELOPER \u2022 TECH", CHAMP))
    if width() < 50:
        lines.append(c(BOLD, "Obi Emeka") + c(DIM, " \u00b7 ")
                     + link("https://kelickhub.com.ng", "kelickhub.com.ng"))
        lines.append(link("https://www.instagram.com/k3lick", "IG @k3lick")
                     + c(DIM, " \u00b7 ")
                     + link("https://www.tiktok.com/@kelickhub", "TikTok @kelickhub"))
        lines.append(link("https://www.youtube.com/@Kel_ick", "YouTube @Kel_ick")
                     + c(DIM, " \u00b7 Mushin"))
    else:
        lines.append(c(BOLD, "Obi Emeka") + c(DIM, "  \u00b7  Mushin, Lagos  \u00b7  ")
                     + link("https://kelickhub.com.ng", "kelickhub.com.ng"))
        lines.append(c(DIM, "AI/LLM agents \u00b7 Cybersecurity \u00b7 Design \u00b7 Teacher"))
        lines.append(link("https://www.instagram.com/k3lick", "Instagram @k3lick")
                     + c(DIM, "   ")
                     + link("https://www.tiktok.com/@kelickhub", "TikTok @kelickhub")
                     + c(DIM, "   ")
                     + link("https://www.youtube.com/@Kel_ick", "YouTube @Kel_ick"))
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
                out.extend("  " + ln for ln in textwrap.wrap(item, max(10, inner() - 2)))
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
    key_w = max(len(k) for k in LINKS)
    out = []
    labels = {"Email": "hello@kelickhub.com.ng", "WhatsApp": "Chat on WhatsApp"}
    for key, value in LINKS.items():
        label = labels.get(key, value.replace("https://www.", "").replace("https://", "") if width() < 50 else value)
        shown = link(value, label)
        out.append(f"{c(GOLD, key.ljust(key_w))}  {shown}")
    return out


def prices_lines():
    name_w = max(len(name) for name, _ in PRICES)
    out = []
    for name, price in PRICES:
        amount = "₦" + format(price, ",")
        # Dotted leader sized to the current card, never overflowing it.
        dots = "." * max(1, min(name_w - len(name) + 3,
                                inner() - len(name) - len(amount) - 2))
        out.append(f"{name} {c(DIM, dots)} {c(GREEN, amount)}")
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
        c(RED, "[W]") + " Website   " + link(*CONTACT_ACTIONS["website"]),
        c(RED, "[S]") + " Services  " + link(*CONTACT_ACTIONS["services"]),
        c(RED, "[H]") + " WhatsApp  " + link(*CONTACT_ACTIONS["whatsapp"]),
        c(RED, "[E]") + " Email     " + link(*CONTACT_ACTIONS["email"]),
        c(RED, "[G]") + " GitHub    " + link(*CONTACT_ACTIONS["github"]),
        c(RED, "[Y]") + " YouTube   " + link(*CONTACT_ACTIONS["youtube"]),
        c(RED, "[I]") + " Instagram " + link(*CONTACT_ACTIONS["instagram"]),
        c(RED, "[T]") + " TikTok    " + link(*CONTACT_ACTIONS["tiktok"]),
        c(RED, "[X]") + " X         " + link(*CONTACT_ACTIONS["x"]),
        "",
        c(DIM, "WhatsApp/email open ready to send."),
        c(DIM, "Direct: kelick whatsapp"),
        c(DIM, "        kelick website|email|github"),
    ]


def help_lines():
    return [
        c(BOLD, "Menu keys"),
        "  1 About · 2 Work · 3 Prices · 4 Links",
        "  5 CV · 6 Hire/Contact · 0 Exit · ? Help",
        "  ↑/↓ + Enter select · /term search · q back",
        "",
        c(BOLD, "One-tap contact keys"),
        "  W Website · S Services · H WhatsApp",
        "  E Email · G GitHub · Y YouTube",
        "  I Instagram · T TikTok · X",
        "",
        c(BOLD, "Direct commands"),
        "  kelick bio|works|prices|links|cv|contact",
        "  kelick search <term> · kelick check · kelick doctor",
        "  kelick prices --json · kelick --quiet whatsapp",
        "  kelick website|whatsapp|email|github",
        "  kelick --version · kelick --help",
        "",
        c(DIM, "NO_COLOR=1 plain output"),
        c(DIM, "KELICK_NO_SPLASH=1 skip splash (any key does)"),
        c(DIM, "KELICK_REDUCED_MOTION=1 no splash/animation"),
        c(DIM, "KELICK_NO_ANIMATION=1 static dashboard"),
    ]


COMMANDS = _backend.COMMANDS
search_results = _backend.search_results
info_dict = _backend.info_dict
def validate_data():
    # Pass current module globals so tests/tools patching cli.*
    # still exercise the real validator.
    return _backend.validate_data(PRICES, WORKS, LINKS, CONTACT_ACTIONS)


def search_lines(term):
    hits = search_results(term)
    if not hits:
        return [f"No matches for '{term}'.",
                c(DIM, "Try: shop, linux, whatsapp, prices, github")]
    return [f"{c(GOLD, kind.ljust(7))} {text}" for kind, text in hits]



SECTIONS = {
    "help": ("[?] HELP", help_lines),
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
    def frame(heads):
        import random as _r
        size = shutil.get_terminal_size((64, 24))
        cols, rows = size.columns, size.lines
        # Scale the dotted logo to fit narrow/short terminals instead
        # of clipping its right/bottom edges.
        art_w = max(16, min(42, cols - 2, max(16, (rows - 4) * 2)))
        lines = (_scale_braille(SPLASH_EMBLEM, art_w)
                 + _scale_braille(SPLASH_TEXT, art_w, threshold=0.55))
        total = len(lines)
        pad = max(0, (cols - art_w) // 2)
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
                out.append(c(RED, "KNOWLEDGE IS FREE"[:cols].center(cols)))
            elif rr == top + total + 2:
                out.append(c(GOLD, "Press any key for menu \u203a"[:cols].center(cols)))
            else:
                out.append("".join(cells) + (RESET if COLOUR else ""))
        return "\n".join(out)

    if ANIMATE:
        import random, select
        cols = shutil.get_terminal_size((64, 24)).columns
        heads = [random.randint(-8, 40) for _ in range(max(cols, 44))]
        speeds = [random.choice([1, 1, 2]) for _ in heads]
        # cbreak so ANY key (not only Enter) skips the splash.
        old_term = None
        try:
            import termios, tty
            old_term = termios.tcgetattr(sys.stdin.fileno())
            tty.setcbreak(sys.stdin.fileno())
        except Exception:
            old_term = None
        try:
            while True:
                sys.stdout.write(frame(heads)); sys.stdout.flush()
                ready, _, _ = select.select([sys.stdin], [], [], 0.09)
                if ready:
                    os.read(sys.stdin.fileno(), 32); break
                rows = shutil.get_terminal_size((64, 24)).lines
                heads = [h + sp if h < rows + 10 else random.randint(-8, 0)
                         for h, sp in zip(heads, speeds)]
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            if old_term is not None:
                import termios
                termios.tcsetattr(sys.stdin.fileno(),
                                  termios.TCSADRAIN, old_term)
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


def _menu_simple():
    """Plain card menu for tiny terminals / reduced motion.

    The full dashboard needs roughly 36x22; below that panels would
    overlap the keyboard, so fall back to readable cards instead.
    """
    banner()
    note = ""
    while True:
        card([f"[{num}] {label}" for num, _cmd, label in MENU]
             + ["[?] HELP", "", c(DIM, "W web · H WhatsApp · E email · G GitHub")],
             title="KELICK MENU")
        try:
            choice = input(note + "  Tap 0-6 / ? / W/H/E/G/Y/I/T/X › ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        note = ""
        action = {"w": "website", "s": "services", "h": "whatsapp",
                  "e": "email", "g": "github", "y": "youtube",
                  "i": "instagram", "t": "tiktok",
                  "x": "x"}.get(choice.lower())
        if action:
            try:
                open_action(action)
                note = f"  Opening {action} ·"
            except Exception:
                note = f"  Could not open {action} ·"
            continue
        if choice in ("?", "help"):
            show("help")
            continue
        if choice.startswith("/"):
            card(search_lines(choice[1:]), title="SEARCH")
            continue
        if choice.lower() in ("b", "back"):
            note = "  Already at menu ·"
            continue
        picked = {num: cmd for num, cmd, _ in MENU}.get(choice)
        if picked == "exit" or choice.lower() in ("q", "quit", "exit"):
            return 0
        if picked:
            show(picked)
        elif choice:
            note = "  Invalid — tap 0-6/?/W/H/E/G/Y/I/T/X ·"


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
    size = shutil.get_terminal_size((64, 24))
    if size.columns < 36 or size.lines < 22:
        return _menu_simple()
    # Alternate screen: dashboard opens on a fresh page; exit returns
    # to the terminal exactly as it was before `kelick` ran.
    if TTY:
        # Hide cursor and disable autowrap: full-width lines must never
        # wrap/scroll, which caused the dashboard shake/double-print.
        sys.stdout.write("\033[?1049h\033[?25l\033[?7l\033[H\033[2J")
        sys.stdout.flush()
    try:
        if not NO_SPLASH:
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
        out.append("".join(line) + (RESET if COLOUR else ""))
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


_SCALE_CACHE = {}


def _scale_braille(lines, target_chars, threshold=0.34):
    """Scale dotted braille art to target width at natural aspect.

    Decodes to a dot grid, pools dots, re-encodes. Prevents the wide,
    squished logo seen when rows were simply dropped/cropped.
    """
    cache_key = (id(lines), target_chars, threshold)
    if cache_key in _SCALE_CACHE:
        return _SCALE_CACHE[cache_key]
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
    if len(_SCALE_CACHE) > 64:
        _SCALE_CACHE.clear()
    _SCALE_CACHE[cache_key] = out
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

_METRIC_STATE = _metrics.STATE
_read_text = _metrics.read_text
_battery_text = _metrics.battery_text


def _cpu_percent():
    return _metrics.cpu_percent(_read_text, _METRIC_STATE)


def _mem_percent():
    return _metrics.mem_percent(_read_text)


def _net_status():
    return _metrics.net_status(_read_text, _METRIC_STATE)


def _battery():
    return _metrics.battery(_read_text, _METRIC_STATE)


def _sysvals(phase):
    return _metrics.sysvals(_read_text, _METRIC_STATE)


def _clock_up():
    clock=time.strftime("%H:%M:%S")
    up=int(time.time()-_START)
    return clock,f"{up//3600:02d}:{up%3600//60:02d}:{up%60:02d}"

def _header_clock(cols):
    """Date + time on wide terminals, time only when space is tight."""
    if cols>=100:
        return time.strftime("%a %d %b %Y  %H:%M:%S")
    if cols>=64:
        return time.strftime("%d %b  %H:%M:%S")
    return time.strftime("%H:%M:%S")

def _putc(grid,cx,y,text,fg,bg=None):
    _put(grid,cx-len(text)//2,y,text,fg,bg)

def _logo_put(grid,cx,y,w,phase,emblem_only=False):
    emb=_scale_braille(SPLASH_EMBLEM,w)
    txt=[] if emblem_only else _scale_braille(SPLASH_TEXT,w,threshold=0.55)
    lines=emb+txt
    for i,line in enumerate(lines):
        _put(grid,cx-len(line)//2,y+i,line,_logo_colour(i,len(lines),phase),_PANEL)
    return len(lines)

_SELECTED = 0  # arrow-key menu cursor (dashboard)


def _menu_put(grid,x,y,phase,compact=False):
    # Compact (phone) panels are narrow: short labels fit without
    # spilling over the panel border into PROFILE.
    labels=(["ABOUT ME","MY WORK","PRICES","LINKS","MY CV","CONTACT","EXIT"]
            if compact else [label for _n,_c,label in MENU])
    for i,(num,_cmd,_label) in enumerate(MENU):
        yy=y+(i if compact else i*2)
        sel = i == _SELECTED
        bg = (90, 20, 10) if sel else _PANEL
        _put(grid,x,yy,"▸" if sel else " ",_GOLD,bg)
        _put(grid,x+1,yy,f"[{num}]",_motion(i/10+phase),(55,13,13))
        _put(grid,x+5,yy,labels[i],_GOLD if sel else _WHITE,bg)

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
    price = {name: amount for name, amount in PRICES}
    def fmt(name):
        return "₦" + format(price[name], ",")
    lines=["kelick@hub:~$ pricing",
           f"Starter {fmt('Starter website')} · Business {fmt('Business website')}",
           f"E-commerce {fmt('E-commerce')} · Booking {fmt('Booking site')}",
           f"Automation {fmt('Automation')} · Linux {fmt('Linux support')}",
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
        right=f"{_header_clock(cols)}  FORM: {form}"
        _put(grid,max(1,cols-len(right)-1),0,right,_DIM)
        _panel(grid,x,1,w,h,title.strip("◆▸↗₦▤ "),phase)
        for i,line in enumerate(page_lines[:h-4]):
            _put(grid,x+2,3+i,line[:w-4],_motion(i/12+phase) if i%3==0 else _WHITE,_PANEL)
        if page_note: _put(grid,x+2,1+h-2,page_note[:w-4],_RED,_PANEL)
        _keyboard(grid,kb_y,cols,phase)
        return _render_lines(grid,c(GOLD,prompt_text)),rows
    _put(grid,1,0,"KELICK-OS // COMMAND CENTRE" if cols>=64 else "KELICK-OS",_GOLD)
    right=f"{_header_clock(cols)}  FORM: {form}"
    _put(grid,max(1,cols-len(right)-1),0,right,_DIM)
    kb_y=gh-4; main_h=max(8,kb_y-1)
    if cols>=100:  # laptop three-column, capped+centred past 140
        total=min(cols,140); ox=(cols-total)//2
        lw=rw=28; cw=total-lw-rw-2; cx=ox+lw+1; rx=cx+cw+1
        _panel(grid,ox,1,lw,main_h,"SYSTEM",phase)
        _meter(grid,ox+2,3,"CPU",cpu,phase,11)
        _meter(grid,ox+2,5,"MEM",mem,phase,11,text=m["mem_text"])
        _put(grid,ox+2,7,"NET  "+(("UP "+",".join(m["net_up"]))[:20] if m["net_up"] else "DOWN/n/a"),_GREEN if m["net_up"] else _RED,_PANEL)
        if m["net_rate"] is not None:
            _put(grid,ox+2,8,f"     {m['net_rate']:.0f} KiB/s",_DIM,_PANEL)
        _meter(grid,ox+2,9,"BAT",m["batt"],phase,11,text=m["batt_text"])
        _put(grid,ox+2,11,f"CLOCK  {clock}",_WHITE,_PANEL)
        _put(grid,ox+2,12,f"SESSION {up}",_WHITE,_PANEL)
        _put(grid,ox+2,13,"STATUS ● ONLINE",_GREEN,_PANEL)
        _put(grid,ox+2,14,"LOC    LAGOS NG",_DIM,_PANEL)
        menu_y = 18 if main_h >= 34 else 15
        _put(grid,ox+2,menu_y-2,"─ MENU ─",_GOLD,_PANEL)
        _menu_put(grid,ox+2,menu_y,phase,compact=main_h<34)
        _put(grid,ox+2,1+main_h-3,f"kelick {__version__}",_DIM,_PANEL)
        th=max(8,main_h//3); lh=main_h-th
        _panel(grid,cx,1,cw,lh,"KELICK // MAIN",phase)
        logo_w=max(22,min(32,cw-24, (lh-5)*2))
        n=_logo_put(grid,cx+cw//2,2,logo_w,phase,emblem_only=lh<16)
        if 2+n<lh: _putc(grid,cx+cw//2,2+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
        if 3+n<lh: _putc(grid,cx+cw//2,3+n,"DIGITAL DEVELOPER • TECHNOLOGIST",_CHAMP,_PANEL)
        if 4+n<lh: _putc(grid,cx+cw//2,4+n,"CODE • INNOVATE • AUTOMATE • SECURE",_DIM,_PANEL)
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
        menu_y = 17 if main_h >= 32 else 15
        _put(grid,2,menu_y-2,"─ MENU ─",_GOLD,_PANEL)
        _menu_put(grid,2,menu_y,phase,compact=main_h<32)
        th=max(8,main_h//3); lh=main_h-th
        _panel(grid,cx,1,cw,lh,"KELICK // MAIN",phase)
        logo_w=max(20,min(30,cw-16,(lh-5)*2))
        n=_logo_put(grid,cx+cw//2,2,logo_w,phase,emblem_only=lh<16)
        if 2+n<lh: _putc(grid,cx+cw//2,2+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
        if 3+n<lh: _putc(grid,cx+cw//2,3+n,"Obi Emeka · Mushin, Lagos",_CHAMP,_PANEL)
        if 4+n<lh: _putc(grid,cx+cw//2,4+n,"IG @k3lick · TikTok @kelickhub",_DIM,_PANEL)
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
        # Reserve menu/profile 9, terminal >=4, keyboard 4. On short
        # phone terminals (e.g. 24 rows) drop the logo panel entirely
        # rather than letting panels overlap the keyboard.
        logo_h=gh-y-9-4-4
        if logo_h>=8:
            _panel(grid,0,y,cols,logo_h,"KELICK // MAIN",phase)
            logo_w=max(18,min(26,cols-14,(logo_h-4)*2))
            n=_logo_put(grid,cols//2,y+1,logo_w,phase,emblem_only=logo_h<14)
            if y+1+n<y+logo_h-1: _putc(grid,cols//2,y+1+n,"KNOWLEDGE IS FREE",_RED,_PANEL)
            if y+2+n<y+logo_h-1: _putc(grid,cols//2,y+2+n,"DIGITAL DEVELOPER • TECH",_CHAMP,_PANEL)
            y+=logo_h
        half=cols//2
        _panel(grid,0,y,half,9,"MENU",phase); _panel(grid,half,y,cols-half,9,"PROFILE",phase)
        _menu_put(grid,2,y+1,phase,compact=True)
        for i,s in enumerate(["Obi Emeka","Mushin, Lagos","IG @k3lick","TikTok @kelickhub","YT @Kel_ick","kelickhub.com.ng","W/H/E contact keys"]):
            _put(grid,half+2,y+1+i,s[:cols-half-3],_WHITE if i<2 else _CHAMP,_PANEL)
        y+=9
        term_h=max(4,gh-y-4)
        _panel(grid,0,y,cols,term_h,"TERMINAL",phase)
        _terminal_put(grid,2,y+1,cols-4,phase,max_lines=max(1,term_h-2))
    _keyboard(grid,kb_y,cols,phase)
    return _render_lines(grid,c(GOLD,prompt_text)),rows


def _move_selection(delta):
    """Move the menu cursor with wrap-around; returns new index."""
    global _SELECTED
    _SELECTED = (_SELECTED + delta) % len(MENU)
    return _SELECTED


def _instant_key(ch, buf, view, selectable):
    """Single-key actions that need no Enter, or None.

    Dashboard: digits and ? act on tap (letters still need Enter so
    typing "help" can never trigger the H WhatsApp key). Card views:
    q/b/0 go back at once; the exit confirm takes y/n at once.
    """
    if buf or len(ch) != 1:
        return None
    if view is not None:
        keys = "yn0" if view[0].startswith("[0]") else "qb0"
        return ch if ch.lower() in keys else None
    if selectable and ch in "0123456?":
        return ch
    return None


def _read_choice(rain, prompt_text, view=None, selectable=False):
    """Animate dashboard motion colours while waiting; return the line."""
    global _SELECTED
    if not ANIMATE:
        lines, _rows = _dashboard_frame(rain, 0.0, prompt_text, view)
        print("\n".join(lines))
        return input().strip()
    import select
    buf = ""
    last_key = None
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
            size = shutil.get_terminal_size((64, 24))
            rows = size.lines
            # Only rebuild/redraw when something visible can have
            # changed: the clock second, typed text, cursor, size or
            # view. Between seconds the dashboard is static, so
            # polling input no longer repaints (no flicker, less CPU
            # on the phone). Diff rendering still rewrites only the
            # lines that actually changed.
            key = (int(time.time()), buf, _SELECTED,
                   size.columns, size.lines,
                   view[0] if view else None,
                   tuple(view[1]) if view else None,
                   view[2] if view else None)
            if key != last_key:
                last_key = key
                lines, rows = _dashboard_frame(
                    rain, phase, prompt_text + buf, view)
                _draw_dashboard(lines, size.columns, size.lines)
            ready, _, _ = select.select([sys.stdin], [], [], 0.2)
            if ready:
                raw = os.read(sys.stdin.fileno(), 1)
                if not raw:
                    raise EOFError  # stdin closed: never busy-loop
                ch = raw.decode("utf-8", "ignore")
                if ch == "\x1b":
                    # Arrow keys move the menu cursor (dashboard) or
                    # page (card view); other sequences are swallowed
                    # so "[A" etc. never pollutes the typed choice.
                    seq = ""
                    while len(seq) < 8 and select.select(
                            [sys.stdin], [], [], 0.02)[0]:
                        nxt = os.read(sys.stdin.fileno(), 1)
                        if not nxt:
                            break
                        seq += nxt.decode("utf-8", "ignore")
                        if seq[-1].isalpha() or seq[-1] == "~":
                            break
                    if selectable and seq in ("[A", "OA"):
                        _move_selection(-1)
                    elif selectable and seq in ("[B", "OB"):
                        _move_selection(1)
                    elif view is not None and seq in ("[B", "OB", "[6~"):
                        return ""  # next page
                    elif view is not None and seq in ("[A", "OA", "[5~"):
                        return "__prev__"
                    continue
                instant = _instant_key(ch, buf, view, selectable)
                if instant is not None:
                    return instant
                if ch in ("\r", "\n"):
                    if selectable and not buf.strip():
                        return MENU[_SELECTED][0]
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


def _page_count(total, per):
    return max(1, -(-total // max(1, per)))


def _page_note(page, total_pages):
    return f"page {page + 1}/{total_pages}"


def _page_prompt(page, total_pages):
    if total_pages <= 1:
        return "  Enter/q › back  "
    nxt = "Enter/↓ next" if page + 1 < total_pages else "Enter back"
    prv = " · ↑ prev" if page > 0 else ""
    return f"  {nxt}{prv} · q back  "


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
        total_pages = _page_count(len(lines), per)
        more = page + 1 < total_pages
        choice = _read_choice(
            rain, _page_prompt(page, total_pages),
            view=(title, chunk, _page_note(page, total_pages)))
        if choice == "__prev__":
            page = max(0, page - 1)
        elif more and choice.lower() not in ("q", "0", "b", "back"):
            page += 1
        else:
            return


def _show_lines(rain, title, plain_lines):
    """Paged dashboard view for ad-hoc lines (search results)."""
    import textwrap
    width = max(30, min(52, shutil.get_terminal_size((64, 24)).columns - 8))
    lines = []
    for line in plain_lines:
        lines.extend(textwrap.wrap(strip_ansi(line), width) or [""])
    page = 0
    while True:
        rows = shutil.get_terminal_size((64, 24)).lines
        per = max(4, rows - 7)
        chunk = lines[page * per:(page + 1) * per]
        total_pages = _page_count(len(lines), per)
        more = page + 1 < total_pages
        choice = _read_choice(
            rain, _page_prompt(page, total_pages),
            view=(title, chunk, _page_note(page, total_pages)))
        if choice == "__prev__":
            page = max(0, page - 1)
        elif more and choice.lower() not in ("q", "0", "b", "back"):
            page += 1
        else:
            return


def _exit_sequence(rain):
    """Confirm, stop animation, closing emblem. True = exit."""
    lines = ["", "Shut down KELICK-OS?", "",
             c(RED, "[Y]") + " EXIT    [N] BACK TO DASHBOARD", ""]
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


# URL allowlist/opener backend lives in actions.py (strict:
# no credentials, ports, IDN lookalikes or extra mail recipients).
_ALLOWED_HOSTS = _actions.ALLOWED_HOSTS
_validate_action_url = _actions.validate_action_url
open_action = _actions.open_action


def _menu():
    rain = _Rain(shutil.get_terminal_size((64, 24)).columns)
    note = ""
    while True:
        try:
            cols = shutil.get_terminal_size((64, 24)).columns
            prompt = ("  Tap 0-6 · W web · H WhatsApp · E email · G GitHub · Y YouTube · I IG · T TikTok · X › "
                      if cols >= 100 else
                      "  ↑↓/0-6 · W/H/E/G/Y/I/T/X · /search › ")
            choice = _read_choice(rain, note + prompt, selectable=True)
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
        if choice.startswith("/"):
            try:
                _show_lines(rain, "SEARCH", search_lines(choice[1:]))
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
            continue
        if choice.lower() in ("b", "back"):
            note = "  Already at dashboard ·"
            continue
        if choice in ("?", "help"):
            try:
                _show_card(rain, "help")
            except (EOFError, KeyboardInterrupt):
                print()
                return 0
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
            note = "  Invalid — tap 0-6/?/W/H/E/G/Y/I/T/X ·"
        # empty/invalid choice: redraw dashboard with validation note


def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(
        prog="kelick",
        description="Obi Emeka (Kelick) — bio, works, links and services. "
                    "Run with no command for the interactive dashboard.",
        epilog="Contact keys in the dashboard: W website, S services, "
               "H WhatsApp, E email (hello@kelickhub.com.ng), G GitHub, "
               "Y YouTube, I Instagram, T TikTok, X. Environment: "
               "NO_COLOR=1 plain output; KELICK_NO_SPLASH=1 skip splash "
               "(any key also skips it); KELICK_REDUCED_MOTION=1 no "
               "splash/animation; KELICK_NO_ANIMATION=1 static "
               "dashboard. Exit codes: 0 ok, 1 no search match / data "
               "problem / open failed, 2 bad command line.",
    )
    parser.add_argument("--version", action="version", version=f"kelick {__version__}")
    parser.add_argument("--json", action="store_true",
                        help="structured JSON output (bio/works/prices/links/contact/all)")
    parser.add_argument("-q", "--quiet", action="store_true",
                        help="quiet: no banner/card, minimal output")
    sub = parser.add_subparsers(dest="cmd")
    help_text = {
        "bio": "about Obi Emeka", "works": "projects and work",
        "links": "all profile links", "prices": "service prices",
        "cv": "CV downloads", "contact": "hire/contact actions",
        "all": "bio, works, links, prices and contact",
        "info": "all info (use --json for scripting)",
        "search": "search prices/works/links/commands: kelick search shop",
        "check": "self-check data integrity (exit 1 on problems)",
        "doctor": "check + environment/metrics report",
        "help": "show this help",
        "website": "open kelickhub.com.ng",
        "services": "open services/prices page",
        "whatsapp": "open WhatsApp chat (number not shown)",
        "email": "open email to hello@kelickhub.com.ng",
        "github": "open GitHub profile", "youtube": "open YouTube channel",
        "instagram": "open Instagram profile",
        "tiktok": "open TikTok profile", "x": "open X profile",
    }
    for name, text in help_text.items():
        sp = sub.add_parser(name, help=text)
        sp.add_argument("--json", action="store_true", default=argparse.SUPPRESS)
        sp.add_argument("-q", "--quiet", action="store_true",
                        default=argparse.SUPPRESS)
        if name == "search":
            sp.add_argument("term", nargs="+", help="search term")
    args = parser.parse_args(argv)

    if args.cmd == "help":
        parser.print_help()
        return 0
    if args.cmd == "check":
        problems = validate_data()
        if getattr(args, "json", False):
            import json
            print(json.dumps({"schema_version": _backend.JSON_SCHEMA_VERSION,
                              "ok": not problems, "version": __version__,
                              "problems": problems}))
        elif problems:
            for prob in problems:
                print(f"PROBLEM: {prob}")
        elif not getattr(args, "quiet", False):
            print(f"kelick {__version__} data OK "
                  f"({len(PRICES)} prices, {len(WORKS)} works, "
                  f"{len(CONTACT_ACTIONS)} contact actions)")
        return 1 if problems else 0
    if args.cmd == "doctor":
        report = _backend.doctor_report()
        if getattr(args, "json", False):
            import json
            print(json.dumps(report, indent=2))
        elif not getattr(args, "quiet", False):
            print(f"kelick {report['version']} doctor: "
                  f"python {report['python']} · {report['platform']}"
                  f"{' · Termux' if report['termux'] else ''}")
            print(f"tty stdin={report['stdin_tty']} stdout={report['stdout_tty']}"
                  f" · NO_COLOR={report['no_color']}")
            m = report["metrics"]
            def _pct(v):
                return "n/a" if v is None else f"{v*100:.0f}%"
            print(f"cpu {_pct(m['cpu'])} · mem {_pct(m['mem'])} · "
                  f"battery {_pct(m['batt'])} · disk {_pct(m['disk'])} · "
                  f"net {','.join(m['net_up']) or 'down'}")
            if report["data"]["problems"]:
                for prob in report["data"]["problems"]:
                    print(f"PROBLEM: {prob}")
            else:
                print(f"data OK ({report['data']['prices']} prices, "
                      f"{report['data']['works']} works, "
                      f"{report['data']['contact_actions']} contact actions)")
        return 0 if report["ok"] else 1
    if args.cmd == "search":
        term = " ".join(args.term)
        if getattr(args, "json", False):
            import json
            hits = search_results(term)
            print(json.dumps([{"kind": k, "text": t} for k, t in hits]))
            return 0 if hits else 1
        if not getattr(args, "quiet", False):
            banner()
        card(search_lines(term), title=f"SEARCH: {term}"[:40])
        return 0 if search_results(term) else 1
    if getattr(args, "json", False) and args.cmd in (
            None, "all", "info", "bio", "works", "prices", "links", "contact", "cv"):
        import json
        print(json.dumps(info_dict(args.cmd or "all"), indent=2,
                         ensure_ascii=False))
        return 0

    if args.cmd is None:
        if TTY:
            return menu()
        banner()
        for cmd in ("bio", "works", "links", "prices", "contact"):
            show(cmd)
        return 0
    if args.cmd in CONTACT_ACTIONS:
        if not getattr(args, "quiet", False):
            banner()
            show("contact")
        try:
            opened = open_action(args.cmd)
        except Exception:
            opened = False
        # Print the display label only — never the raw URL, so the
        # WhatsApp number inside the wa.me link is never shown.
        label = CONTACT_ACTIONS[args.cmd][1]
        if opened and getattr(args, "quiet", False):
            pass  # quiet success: print nothing
        else:
            print(f"Opening {label} …" if opened else
                  f"Could not open automatically — {label}")
        return 0 if opened else 1
    if args.cmd in ("all", "info"):
        if getattr(args, "quiet", False):
            for cmd in ("bio", "works", "links", "prices", "contact"):
                show(cmd)
            return 0
        banner()
        for cmd in ("bio", "works", "links", "prices", "contact"):
            show(cmd)
        return 0
    if not getattr(args, "quiet", False):
        banner()
    show(args.cmd)
    return 0


def entrypoint():
    """Console-script entry: broken pipe / Ctrl-C exit quietly.

    `kelick all | head` must not traceback; the pip console script
    calls this, not main(), so the guard actually applies.
    """
    try:
        rc = main()
        sys.stdout.flush()  # surface EPIPE here, not at shutdown
        return rc
    except BrokenPipeError:
        try:
            devnull = os.open(os.devnull, os.O_WRONLY)
            os.dup2(devnull, sys.stdout.fileno())
            sys.stdout = open(os.devnull, "w")
        except Exception:
            pass
        return 0
    except KeyboardInterrupt:
        _restore_terminal()
        return 130


if __name__ == "__main__":
    sys.exit(entrypoint())
