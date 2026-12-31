"""Contact-action URL validation and OS-opener backend.

Security boundary: only fixed URLs from data.py may reach an OS
opener, and only after strict validation. Even if data.py is edited
badly, kelick can never launch file://, a shell scheme, an arbitrary
site, embedded credentials, or extra mail recipients.
"""
import os
import sys

from .data import CONTACT_ACTIONS

ALLOWED_HOSTS = {
    "kelickhub.com.ng", "wa.me", "github.com", "www.youtube.com",
    "www.instagram.com", "www.tiktok.com", "x.com",
}
COMPANY_EMAIL = "hello@kelickhub.com.ng"
_MAILTO_PARAMS = {"subject", "body"}


def validate_action_url(url):
    """Return url if it is safe to hand to an OS opener, else raise."""
    from urllib.parse import parse_qsl, urlparse
    if not isinstance(url, str) or not url or len(url) > 2048:
        raise ValueError("unsafe URL")
    # No whitespace/control/DEL/backslash anywhere: they enable
    # scheme/host confusion in some openers (e.g. https://a\@evil).
    if any(ord(ch) <= 32 or ord(ch) == 127 for ch in url) or "\\" in url:
        raise ValueError("unsafe URL")
    parsed = urlparse(url)
    if parsed.scheme == "mailto":
        if parsed.path != COMPANY_EMAIL or parsed.fragment:
            raise ValueError("unexpected mailto recipient")
        # Only subject/body may ride along — cc/bcc/to would add
        # recipients Kel never approved.
        params = parse_qsl(parsed.query, keep_blank_values=True)
        if any(k not in _MAILTO_PARAMS for k, _v in params):
            raise ValueError("unexpected mailto parameter")
        if len({k for k, _v in params}) != len(params):
            raise ValueError("duplicate mailto parameter")
        return url
    if parsed.scheme != "https":
        raise ValueError(f"URL scheme not allowlisted: {parsed.scheme}")
    host = parsed.hostname or ""
    # Exact ASCII host match: rejects IDN/punycode lookalikes,
    # trailing-dot and subdomain tricks by construction.
    if host not in ALLOWED_HOSTS or not host.isascii():
        raise ValueError(f"URL host not allowlisted: {host}")
    if parsed.username or parsed.password:
        raise ValueError("URL must not embed credentials")
    try:
        port = parsed.port
    except ValueError:
        raise ValueError("invalid URL port")
    if port not in (None, 443):
        raise ValueError("unexpected URL port")
    return url


def _spawn(argv):
    """Run an opener without a shell; True if it started cleanly.

    Openers (xdg-open/open/termux-open-url) normally exit at once;
    if one is still running after a short wait it has handed off to
    a browser, so report success and leave it detached.
    """
    import subprocess
    try:
        proc = subprocess.Popen(
            argv, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            stdin=subprocess.DEVNULL, close_fds=True,
            start_new_session=(os.name == "posix"))
    except OSError:
        return False
    try:
        return proc.wait(timeout=2) == 0
    except subprocess.TimeoutExpired:
        return True


def open_action(name, _spawn_fn=None, _which=None, _platform=None,
                _environ=None, _startfile=None, _webbrowser_open=None):
    """Open a fixed contact URL. Injectable seams are for tests."""
    if name not in CONTACT_ACTIONS:
        raise ValueError(f"unknown contact action: {name!r}")
    url = validate_action_url(CONTACT_ACTIONS[name].url)
    spawn = _spawn_fn or _spawn
    if _which is None:
        import shutil
        _which = shutil.which
    platform = sys.platform if _platform is None else _platform
    environ = os.environ if _environ is None else _environ
    if environ.get("TERMUX_VERSION") or "com.termux" in environ.get("PREFIX", ""):
        opener = _which("termux-open-url")
        if opener:
            return spawn([opener, url])
    if platform.startswith("win"):
        startfile = _startfile or getattr(os, "startfile", None)
        if startfile is None:
            return False
        try:
            startfile(url)  # fixed validated URL from data.py
            return True
        except OSError:
            return False
    opener = _which("open" if platform == "darwin" else "xdg-open")
    if opener:
        return spawn([opener, url])
    if _webbrowser_open is None:
        import webbrowser
        _webbrowser_open = webbrowser.open
    try:
        return bool(_webbrowser_open(url))
    except Exception:
        return False
