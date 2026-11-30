#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "\${BASH_SOURCE[0]}")/../../.." && pwd)"
VERSION="$(tr -d '\r\n' < "$ROOT/VERSION")"
ARCH="$(dpkg --print-architecture)"
[[ "$ARCH" == "arm64" ]] || { echo "Native ARM64 build required; found $ARCH." >&2; exit 1; }
command -v dpkg-deb >/dev/null 2>&1 || { echo "dpkg-deb is required." >&2; exit 1; }
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
PKG="$WORK/package"
mkdir -p "$PKG/DEBIAN" "$PKG/opt/node-core-os-gui/source" "$PKG/usr/share/node-core-os-gui"
tar --exclude=.git --exclude=dist --exclude=.venv -cf - -C "$ROOT" . | tar -xf - -C "$PKG/opt/node-core-os-gui/source"
install -m 755 "$ROOT/packaging/user-deb/install-user.sh" "$PKG/usr/share/node-core-os-gui/install-user.sh"
cat > "$PKG/DEBIAN/control" <<CONTROL
Package: node-core-os-gui-user
Version: \${VERSION}-1
Section: utils
Priority: optional
Architecture: arm64
Maintainer: byLAEV
Description: Node Core OS 1.5.6 desktop application, installed in the current user's HOME.
 This is a user-extractable Debian data package. It intentionally has no maintainer
 scripts and no system-wide dependencies. Extract it with dpkg-deb -x and run
 install-user.sh as the ordinary user. Never install it with dpkg -i or sudo.
CONTROL
mkdir -p "$ROOT/dist"
dpkg-deb --root-owner-group --build "$PKG" "$ROOT/dist/node-core-os-gui_\${VERSION}-1_arm64.deb"
dpkg-deb --info "$ROOT/dist/node-core-os-gui_\${VERSION}-1_arm64.deb"
echo "Built user-extractable package in $ROOT/dist"
