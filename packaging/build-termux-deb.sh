#!/bin/sh
# Build a Termux .deb (prefix /data/data/com.termux/files/usr). Needs dpkg-deb.
set -e
cd "$(dirname "$0")/.."
PREFIX=/data/data/com.termux/files/usr
rm -rf /tmp/kelick-termux-deb
mkdir -p /tmp/kelick-termux-deb/DEBIAN "/tmp/kelick-termux-deb$PREFIX/lib/kelick" "/tmp/kelick-termux-deb$PREFIX/bin"
sed 's/^Depends: python3/Depends: python/' packaging/debian/control > /tmp/kelick-termux-deb/DEBIAN/control
cp -r python/kelick "/tmp/kelick-termux-deb$PREFIX/lib/kelick/"
cat > "/tmp/kelick-termux-deb$PREFIX/bin/kelick" << EOF
#!$PREFIX/bin/sh
PYTHONPATH=$PREFIX/lib/kelick exec python3 -m kelick.cli "\$@"
EOF
chmod 755 "/tmp/kelick-termux-deb$PREFIX/bin/kelick"
chmod 755 /tmp/kelick-termux-deb/DEBIAN; dpkg-deb --build /tmp/kelick-termux-deb kelick_1.0.0_termux_all.deb
echo "Built kelick_1.0.0_termux_all.deb — install: pkg install ./kelick_1.0.0_termux_all.deb"
