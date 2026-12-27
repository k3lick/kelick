#!/bin/sh
# Build kelick_1.0.0_all.deb (Debian/Ubuntu). Needs dpkg-deb.
set -e
cd "$(dirname "$0")/.."
rm -rf /tmp/kelick-deb
mkdir -p /tmp/kelick-deb/DEBIAN /tmp/kelick-deb/usr/lib/kelick /tmp/kelick-deb/usr/bin
cp packaging/debian/control /tmp/kelick-deb/DEBIAN/control
cp -r python/kelick /tmp/kelick-deb/usr/lib/kelick/
cat > /tmp/kelick-deb/usr/bin/kelick << 'EOF'
#!/bin/sh
exec python3 -m kelick.cli "$@"
EOF
# python path wrapper
cat > /tmp/kelick-deb/usr/bin/kelick << 'EOF'
#!/bin/sh
PYTHONPATH=/usr/lib/kelick exec python3 -m kelick.cli "$@"
EOF
chmod 755 /tmp/kelick-deb/usr/bin/kelick
chmod -R go-w /tmp/kelick-deb 2>/dev/null; chmod 755 /tmp/kelick-deb/DEBIAN; dpkg-deb --build /tmp/kelick-deb kelick_1.0.0_all.deb
echo "Built kelick_1.0.0_all.deb — install: sudo apt install ./kelick_1.0.0_all.deb"
