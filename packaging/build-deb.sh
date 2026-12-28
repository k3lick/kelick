#!/bin/sh
# Build kelick_<version>_all.deb (Debian/Ubuntu). Needs dpkg-deb.
# Version is read from python/kelick/__init__.py and must match
# packaging/debian/control — the build fails on drift.
set -eu
cd "$(dirname "$0")/.."
VERSION=$(sed -n 's/^__version__ = "\(.*\)"/\1/p' python/kelick/__init__.py)
CONTROL_VERSION=$(sed -n 's/^Version: //p' packaging/debian/control)
[ "$VERSION" = "$CONTROL_VERSION" ] || { echo "Version drift: __init__ $VERSION vs control $CONTROL_VERSION" >&2; exit 1; }
BUILD=$(mktemp -d)
trap 'rm -rf "$BUILD"' EXIT
mkdir -p "$BUILD/DEBIAN" "$BUILD/usr/lib/kelick" "$BUILD/usr/bin"
cp packaging/debian/control "$BUILD/DEBIAN/control"
mkdir -p "$BUILD/usr/lib/kelick/kelick"
cp python/kelick/__init__.py python/kelick/__main__.py python/kelick/cli.py python/kelick/data.py "$BUILD/usr/lib/kelick/kelick/"
cat > "$BUILD/usr/bin/kelick" << 'WRAP'
#!/bin/sh
PYTHONPATH=/usr/lib/kelick exec python3 -m kelick "$@"
WRAP
chmod 755 "$BUILD/usr/bin/kelick" "$BUILD/DEBIAN"
find "$BUILD" -type d -exec chmod 755 {} +
find "$BUILD" -type f -name "*.py" -exec chmod 644 {} +
dpkg-deb --build "$BUILD" "kelick_${VERSION}_all.deb"
echo "Built kelick_${VERSION}_all.deb — install: sudo apt install ./kelick_${VERSION}_all.deb"
