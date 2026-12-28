#!/bin/sh
# One-line Kelick installer for Linux, macOS and Termux.
# macOS: uses python3/pip3 if present; otherwise suggests Homebrew:
#   brew tap k3lick/kelick && brew install kelick   (once tap exists)
#   or: brew install pipx && pipx install kelick
#   curl -fsSL https://raw.githubusercontent.com/k3lick/kelick/main/install.sh | sh
# Installs the published PyPI package over HTTPS only. Idempotent:
# re-running upgrades in place. No sudo, no shell-profile edits.
set -eu
OS="$(uname -s 2>/dev/null || echo unknown)"
if [ "$OS" = "Darwin" ] && ! command -v pip3 >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "No pip3 found. Install with Homebrew: brew install pipx && pipx install kelick" >&2
  else
    echo "Install Python 3 from https://www.python.org/downloads/macos/ then: pip3 install kelick" >&2
  fi
  exit 1
fi
if command -v pipx >/dev/null 2>&1; then
  pipx install --force kelick
  kelick --version
  echo "Done. Run: kelick"
  exit 0
fi
if command -v pip3 >/dev/null 2>&1; then
  PIP=pip3
elif command -v pkg >/dev/null 2>&1; then
  pkg install -y python
  PIP=pip
else
  echo "Install Python 3 first, then: pip install kelick" >&2
  exit 1
fi
# --user where supported; externally-managed environments (PEP 668)
# reject it, so fall back to a plain user install attempt and fail
# loudly rather than silently (previous version hid stderr).
"$PIP" install --user --upgrade kelick || "$PIP" install --upgrade kelick
if command -v kelick >/dev/null 2>&1; then
  kelick --version
else
  echo "Installed. If 'kelick' is not found, add ~/.local/bin to PATH or run: python3 -m kelick" >&2
fi
echo "Done. Run: kelick"
