"""Non-UI backend: env parsing, search, JSON info, validation, doctor.

cli.py is presentation; everything testable without a terminal
lives here (plus actions.py for openers, metrics.py for system
values, data.py as the single source of truth).
"""
import os
import sys

from . import __version__
from .actions import validate_action_url
from .data import BIO, CONTACT_ACTIONS, LINKS, PRICES, WORKS

JSON_SCHEMA_VERSION = 1
COMMANDS = ["bio", "works", "prices", "links", "cv", "contact", "all",
            "info", "search", "check", "doctor", "help", "website",
            "services", "whatsapp", "email", "github", "youtube",
            "instagram", "tiktok", "x"]
_FALSEY = {"", "0", "false", "no", "off"}


def env_flag(name, environ=None):
    """True unless unset or explicitly falsey (0/false/no/off).

    KELICK_REDUCED_MOTION=0 must mean OFF — bool("0") was a bug.
    NO_COLOR is the exception: no-color.org says presence, any
    value including empty, disables colour; cli.py handles that.
    """
    environ = os.environ if environ is None else environ
    return environ.get(name, "").strip().lower() not in _FALSEY


_ALIASES = {"shop": "e-commerce", "store": "e-commerce",
            "site": "website", "web": "website", "price": "prices",
            "cost": "prices", "hire": "contact", "mail": "email",
            "chat": "whatsapp", "repo": "github", "code": "github"}


def _rank(query, *fields):
    import re
    """0 exact, 1 prefix, 2 word-prefix, 3 substring, None no match."""
    best = None
    for field in fields:
        f = field.lower()
        if f == query:
            return 0
        if f.startswith(query):
            best = 1 if best is None else min(best, 1)
        elif any(w.startswith(query) for w in re.split(r"[^a-z0-9]+", f)):
            best = 2 if best is None else min(best, 2)
        elif query in f:
            best = 3 if best is None else min(best, 3)
    return best


def search_results(term):
    """Ranked search over prices/works/links/actions/commands.

    Returns [(kind, text)] best matches first (exact > prefix >
    word-prefix > substring; stable within a rank). WhatsApp
    appears as its label only — never the number.
    """
    q = " ".join(str(term).split()).lower()
    if not q:
        return []
    q = _ALIASES.get(q, q)
    scored = []

    def add(kind, text, *fields):
        rank = _rank(q, *fields)
        if rank is not None:
            scored.append((rank, len(scored), kind, text))

    for name, price in PRICES:
        add("price", f"{name} — \u20a6{price:,}", name, str(price),
            f"{price:,}")
    for name, url, desc in WORKS:
        add("work", f"{name} — {desc} ({url})", name, desc)
    for key, value in LINKS.items():
        label = "Chat on WhatsApp" if key == "WhatsApp" else value
        add("link", f"{key}: {label}", key, label)
    for name, (_url, label) in CONTACT_ACTIONS.items():
        add("action", f"kelick {name} — {label}", name, label)
    for cmd in COMMANDS:
        add("command", f"kelick {cmd}", cmd)
    scored.sort(key=lambda item: (item[0], item[1]))
    return [(kind, text) for _r, _i, kind, text in scored]


def info_dict(cmd="all"):
    """Structured data for --json (schema_version 1, see README).

    WhatsApp URL omitted entirely: the number is never shown.
    Raises ValueError for an unknown section.
    """
    contact = {name: {"label": label,
                      **({} if name == "whatsapp" else {"url": url})}
               for name, (url, label) in CONTACT_ACTIONS.items()}
    full = {
        "schema_version": JSON_SCHEMA_VERSION,
        "name": "Obi Emeka", "brand": "KELICK",
        "version": __version__, "bio": BIO,
        "prices_ngn": [{"service": n, "price": v} for n, v in PRICES],
        "payment_terms": "50% deposit, 50% before handover",
        "works": [{"name": n, "url": u, "description": d}
                  for n, u, d in WORKS],
        "links": {k: ("Chat on WhatsApp" if k == "WhatsApp" else v)
                  for k, v in LINKS.items()},
        "contact": contact,
        "cv": {"url": "https://github.com/k3lick/kelick/tree/main/cv",
               "tracks": ["AI and Automation", "Cybersecurity",
                          "Graphic Design and Video"]},
    }
    if cmd in ("all", "info"):
        return full
    key = {"prices": "prices_ngn"}.get(cmd, cmd)
    if key not in full or key in ("schema_version", "name", "brand",
                                  "version", "payment_terms"):
        raise ValueError(f"unknown info section: {cmd!r}")
    return {"schema_version": JSON_SCHEMA_VERSION, cmd: full[key]}


def validate_data(prices=PRICES, works=WORKS, links=LINKS,
                  actions=CONTACT_ACTIONS):
    """Single-source-of-truth checks; returns problems ([] = ok)."""
    import re
    problems = []
    names = [n for n, _ in prices]
    if len(names) != len(set(names)):
        problems.append("duplicate price names")
    for name, value in prices:
        # bool is an int subclass; True is not a price.
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            problems.append(f"bad price value: {name}")
        if not str(name).strip():
            problems.append("empty price name")
    for name, (url, label) in actions.items():
        try:
            validate_action_url(url)
        except Exception as exc:
            problems.append(f"contact {name}: {exc}")
        if name == "whatsapp" and any(ch.isdigit() for ch in label):
            problems.append("whatsapp label shows digits")
        if not label.strip():
            problems.append(f"empty contact label: {name}")
    for key, value in links.items():
        if not value.startswith(("https://", "mailto:")) or " " in value \
                or "\\" in value or any(ord(c) <= 32 for c in value):
            problems.append(f"bad link {key}")
            continue
        from urllib.parse import urlparse
        parsed = urlparse(value)
        if parsed.scheme == "https":
            try:
                port = parsed.port
            except ValueError:
                port = -1
            if (not parsed.hostname or "." not in parsed.hostname
                    or not parsed.hostname.isascii()
                    or parsed.username or parsed.password
                    or port not in (None, 443)):
                problems.append(f"bad link host {key}")
        if parsed.scheme == "mailto" and not re.fullmatch(
                r"[^@\s]+@[^@\s]+\.[^@\s]+", parsed.path):
            problems.append(f"bad email format {key}")
    labels = [label for _url, label in actions.values()]
    if len(labels) != len(set(labels)):
        problems.append("duplicate contact labels")
    work_names = [n for n, _u, _d in works]
    if len(work_names) != len(set(work_names)):
        problems.append("duplicate work names")
    for name, url, desc in works:
        if not url.startswith("https://") or " " in url or "\\" in url:
            problems.append(f"bad work url {name}")
        if not desc.strip():
            problems.append(f"empty work description: {name}")
    tiers = [v for _n, v in prices[:7]]
    if tiers != sorted(tiers):
        problems.append("website price tiers out of order")
    return problems


def doctor_report(environ=None, metrics=None):
    """check + environment report. Values measured or None (n/a)."""
    environ = os.environ if environ is None else environ
    problems = validate_data()
    if metrics is None:
        from . import metrics as _metrics
        vals = _metrics.sysvals()
    else:
        vals = metrics
    return {
        "schema_version": JSON_SCHEMA_VERSION,
        "ok": not problems,
        "version": __version__,
        "python": sys.version.split()[0],
        "platform": sys.platform,
        "termux": bool(environ.get("TERMUX_VERSION")
                       or "com.termux" in environ.get("PREFIX", "")),
        "stdin_tty": bool(getattr(sys.stdin, "isatty", lambda: False)()),
        "stdout_tty": bool(getattr(sys.stdout, "isatty", lambda: False)()),
        "env": {name: env_flag(name, environ) for name in (
            "KELICK_NO_SPLASH", "KELICK_REDUCED_MOTION",
            "KELICK_NO_ANIMATION")},
        "no_color": "NO_COLOR" in environ,
        "data": {"prices": len(PRICES), "works": len(WORKS),
                 "links": len(LINKS), "contact_actions": len(CONTACT_ACTIONS),
                 "problems": problems},
        "metrics": {k: vals.get(k) for k in (
            "cpu", "mem", "net_up", "net_rate", "batt", "disk", "uptime")},
    }
