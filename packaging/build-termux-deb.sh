#!/bin/sh
# Build kelick_<version>_termux_all.deb. Needs dpkg-deb.
set -eu
cd "$(dirname "$0")/.."
VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' python/kelick/__init__.py)
CONTROL_VERSION=$(sed -n 's/^Version: //p' packaging/debian/control)
[ "$VERSION" = "$CONTROL_VERSION" ] || { echo "Version drift: __init__ $VERSION vs control $CONTROL_VERSION" >&2; exit 1; }
PREFIX=/data/data/com.termux/files/usr
BUILD=$(mktemp -d)
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$BUILD/DEBIAN" "$BUILD$PREFIX/lib/kelick/kelick" "$BUILD$PREFIX/bin"
sed 's/^Depends: python3/Depends: python/' packaging/debian/control > "$BUILD/DEBIAN/control"
cp python/kelick/__init__.py python/kelick/__main__.py python/kelick/cli.py python/kelick/data.py "$BUILD$PREFIX/lib/kelick/kelick/"
cat > "$BUILD$PREFIX/bin/kelick" << WRAP
#!$PREFIX/bin/sh
PYTHONPATH=$PREFIX/lib/kelick exec python3 -m kelick "\$@"
WRAP
chmod 755 "$BUILD$PREFIX/bin/kelick" "$BUILD/DEBIAN"
find "$BUILD" -type d -exec chmod 755 {} +
find "$BUILD" -type f -name "*.py" -exec chmod 644 {} +
dpkg-deb --build "$BUILD" "kelick_${VERSION}_termux_all.deb"
echo "Built kelick_${VERSION}_termux_all.deb — install: pkg install ./kelick_${VERSION}_termux_all.deb"
