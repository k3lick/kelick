#!/bin/sh
# One-line Kelick installer for Linux and Termux.
#   curl -fsSL https://raw.githubusercontent.com/k3lick/kelick/main/install.sh | sh
# Installs the published PyPI package over HTTPS only. Idempotent:
# re-running upgrades in place. No sudo, no shell-profile edits.
set -eu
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
