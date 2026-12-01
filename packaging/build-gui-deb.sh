#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
OUT="${1:-$ROOT/dist}"
WORK="$ROOT/.build/node-core-os-gui"
PKG="$WORK/pkg"
rm -rf "$WORK"
mkdir -p "$PKG/DEBIAN" "$PKG/usr/lib/node-core-os-gui" "$PKG/usr/share/applications" "$PKG/usr/bin" "$OUT"
install -m 0644 "$ROOT/packaging/gui/gui.py" "$PKG/usr/lib/node-core-os-gui/gui.py"
install -m 0644 "$ROOT/packaging/gui/services.py" "$PKG/usr/lib/node-core-os-gui/services.py"
install -m 0644 "$ROOT/packaging/gui/control" "$PKG/DEBIAN/control"
install -m 0755 "$ROOT/packaging/gui/node-core-os-gui" "$PKG/usr/bin/node-core-os-gui"
install -m 0644 "$ROOT/packaging/gui/node-core-os-gui.desktop" "$PKG/usr/share/applications/node-core-os-gui.desktop"
mkdir -p "$PKG/opt/node-core-os-gui/app"
for item in main.py node_core applications installer docs tests tools requirements.txt VERSION; do
    if [ -e "$ROOT/$item" ]; then cp -a "$ROOT/$item" "$PKG/opt/node-core-os-gui/app/"; fi
done
dpkg-deb --root-owner-group --build --uniform-compression "$PKG" "$OUT/node-core-os-gui_1.5.6-1_arm64.deb"
dpkg-deb --info "$OUT/node-core-os-gui_1.5.6-1_arm64.deb"
dpkg-deb --contents "$OUT/node-core-os-gui_1.5.6-1_arm64.deb" >/dev/null
printf 'Built package: %s\n' "$OUT/node-core-os-gui_1.5.6-1_arm64.deb"
