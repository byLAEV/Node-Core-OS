#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
VERSION=$(cat "$ROOT/VERSION")
ARCH=$(dpkg --print-architecture 2>/dev/null || true)
[ "$ARCH" = arm64 ] || { echo "Build on native Debian ARM64 (detected: ${ARCH:-unknown})." >&2; exit 1; }
command -v dpkg-deb >/dev/null 2>&1 || { echo "dpkg-deb is required." >&2; exit 1; }
WORK="$ROOT/.deb-build/node-core-os"; OUT="$ROOT/dist"
rm -rf "$WORK"
mkdir -p "$WORK/usr/lib/node-core-os" "$WORK/usr/lib/node-core-os/packaging" "$WORK/usr/bin" "$WORK/usr/share/applications" "$WORK/usr/share/icons/hicolor/scalable/apps" "$WORK/usr/share/node-core-os" "$WORK/DEBIAN" "$OUT"
cp -R "$ROOT/src/node_core_os" "$WORK/usr/lib/node-core-os/"
install -m 0755 "$ROOT/packaging/debian/install-kubo.sh" "$WORK/usr/lib/node-core-os/packaging/install-kubo.sh"
install -m 0644 "$ROOT/packaging/debian/dependency-manifest.json" "$WORK/usr/share/node-core-os/dependency-manifest.json"
# Fail the build if the Kubo bootstrap is missing or has invalid shell syntax.
sh -n "$ROOT/packaging/debian/install-kubo.sh"
python3 -m json.tool "$ROOT/packaging/debian/dependency-manifest.json" >/dev/null

cat > "$WORK/usr/bin/node-core-os" <<'LAUNCHER'
#!/bin/sh
set -eu
PYTHONPATH=/usr/lib/node-core-os${PYTHONPATH:+:$PYTHONPATH}
export PYTHONPATH
exec python3 -m node_core_os "$@"
LAUNCHER
cat > "$WORK/usr/bin/node-core-os-desktop" <<'LAUNCHER'
#!/bin/sh
set -eu
PYTHONPATH=/usr/lib/node-core-os${PYTHONPATH:+:$PYTHONPATH}
export PYTHONPATH
exec python3 -m node_core_os desktop "$@"
LAUNCHER
cat > "$WORK/usr/share/applications/node-core-os.desktop" <<'DESKTOP'
[Desktop Entry]
Version=1.0
Type=Application
Name=Node Core OS
GenericName=Decentralized Node Manager
Comment=Manage local storage and Kubo IPFS node
Exec=node-core-os-desktop
Icon=node-core-os
Terminal=false
Categories=Development;Utility;Network;
StartupNotify=true
DESKTOP
cat > "$WORK/usr/share/icons/hicolor/scalable/apps/node-core-os.svg" <<'ICON'
<svg xmlns="http://www.w3.org/2000/svg" width="128" height="128" viewBox="0 0 128 128">
 <rect x="5" y="5" width="118" height="118" rx="26" fill="#101827"/>
 <path d="M64 17 104 40v48L64 111 24 88V40z" fill="none" stroke="#55d6be" stroke-width="5" stroke-linejoin="round"/>
 <circle cx="64" cy="64" r="10" fill="#55d6be"/>
 <g stroke="#55d6be" stroke-width="5" stroke-linecap="round">
  <path d="m64 54 0-22M73 59l19-11M73 69l19 11M55 69 36 80M55 59 36 48M64 74v22"/>
 </g>
 <g fill="#f3f7fb">
  <circle cx="64" cy="27" r="5"/><circle cx="97" cy="44" r="5"/><circle cx="97" cy="84" r="5"/>
  <circle cx="31" cy="44" r="5"/><circle cx="31" cy="84" r="5"/><circle cx="64" cy="101" r="5"/>
 </g>
</svg>
ICON
chmod 0755 "$WORK/usr/bin/node-core-os" "$WORK/usr/bin/node-core-os-desktop"
chmod 0644 "$WORK/usr/share/applications/node-core-os.desktop" "$WORK/usr/share/icons/hicolor/scalable/apps/node-core-os.svg"
cat > "$WORK/DEBIAN/postinst" <<'POSTINST'
#!/bin/sh
set -e
if [ "$1" = configure ]; then
    /usr/lib/node-core-os/packaging/install-kubo.sh
fi
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database -q /usr/share/applications || true; fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true; fi
exit 0
POSTINST
cat > "$WORK/DEBIAN/postrm" <<'POSTRM'
#!/bin/sh
set -e
if command -v update-desktop-database >/dev/null 2>&1; then update-desktop-database -q /usr/share/applications || true; fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true; fi
exit 0
POSTRM
chmod 0755 "$WORK/DEBIAN/postinst" "$WORK/DEBIAN/postrm"
cp "$ROOT/packaging/debian/control" "$WORK/DEBIAN/control"
sed -i "s/^Version:.*/Version: $VERSION/" "$WORK/DEBIAN/control"
dpkg-deb --root-owner-group --build "$WORK" "$OUT/node-core-os_${VERSION}_arm64.deb"
dpkg-deb --info "$OUT/node-core-os_${VERSION}_arm64.deb"
CONTENTS=$(dpkg-deb -c "$OUT/node-core-os_${VERSION}_arm64.deb")
printf "%s\n" "$CONTENTS" | grep -q "./usr/lib/node-core-os/packaging/install-kubo.sh"
printf "%s\n" "$CONTENTS" | grep -q "./usr/share/applications/node-core-os.desktop"
printf "%s\n" "$CONTENTS" | grep -q "./usr/share/icons/hicolor/scalable/apps/node-core-os.svg"
printf "%s\n" "$CONTENTS" | grep -q "./usr/share/node-core-os/dependency-manifest.json"
(cd "$OUT" && sha256sum "node-core-os_${VERSION}_arm64.deb" > "node-core-os_${VERSION}_arm64.deb.sha256")
echo "Package created: $OUT/node-core-os_${VERSION}_arm64.deb"
