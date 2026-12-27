#!/bin/sh
# One-line Kelick installer for Linux and Termux.
#   curl -fsSL https://raw.githubusercontent.com/k3lick/kelick/main/install.sh | sh
set -e
if command -v pip3 >/dev/null 2>&1; then
  pip3 install --user --upgrade "git+https://github.com/k3lick/kelick.git#subdirectory=python" 2>/dev/null \
    || pip3 install --user --upgrade kelick
elif command -v pkg >/dev/null 2>&1; then
  pkg install -y python
  pip install --upgrade kelick
else
  echo "Install Python 3 first, then: pip install kelick" >&2
  exit 1
fi
echo "Done. Run: kelick"
