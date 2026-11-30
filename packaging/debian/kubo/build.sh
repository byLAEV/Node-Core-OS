#!/bin/sh
set -eu

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../../.." && pwd)
VERSION=0.43.1
ARCH=$(dpkg --print-architecture 2>/dev/null || true)

if [ "$ARCH" != "arm64" ]; then
    echo "Error: build this package on native Debian ARM64 (detected: ${ARCH:-unknown})." >&2
    exit 1
fi

for command_name in curl tar sha512sum dpkg-deb; do
    command -v "$command_name" >/dev/null 2>&1 || {
        echo "Error: $command_name is required." >&2
        exit 1
    }
done

WORK="$ROOT/.deb-build/node-core-os-kubo"
OUT="$ROOT/dist"
ASSET="kubo_v${VERSION}_linux-arm64.tar.gz"
mkdir -p "$WORK/usr/lib/node-core-os/kubo" "$WORK/DEBIAN" "$OUT"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT HUP INT TERM

download_verified() {
    base="$1"
    rm -f "$TMP/$ASSET" "$TMP/$ASSET.sha512"
    curl --fail --location --silent --show-error --connect-timeout 15 --retry 3 --retry-delay 2 "$base/$ASSET" -o "$TMP/$ASSET" &&
    curl --fail --location --silent --show-error --connect-timeout 15 --retry 3 --retry-delay 2 "$base/$ASSET.sha512" -o "$TMP/$ASSET.sha512" &&
    (cd "$TMP" && sha512sum --check "$ASSET.sha512")
}

PRIMARY="https://github.com/ipfs/kubo/releases/download/v${VERSION}"
FALLBACK="https://dist.ipfs.tech/kubo/v${VERSION}"
if ! download_verified "$PRIMARY"; then
    echo "Primary Kubo release source failed verification; trying official distribution mirror." >&2
    download_verified "$FALLBACK" || {
        echo "Unable to download and verify official Kubo ${VERSION} ARM64 archive." >&2
        exit 1
    }
fi

tar -xzf "$TMP/$ASSET" -C "$TMP"
test -x "$TMP/kubo/ipfs" || {
    echo "The verified Kubo archive does not contain an executable kubo/ipfs." >&2
    exit 1
}
install -m 0755 "$TMP/kubo/ipfs" "$WORK/usr/lib/node-core-os/kubo/ipfs"
"$WORK/usr/lib/node-core-os/kubo/ipfs" version | grep -F "ipfs version ${VERSION}" >/dev/null || {
    echo "Kubo executable version does not match pinned version ${VERSION}." >&2
    exit 1
}

cp "$(dirname "$0")/control" "$WORK/DEBIAN/control"
sed -i "s/^Version:.*/Version: ${VERSION}-1/" "$WORK/DEBIAN/control"

dpkg-deb --root-owner-group --build "$WORK" "$OUT/node-core-os-kubo_${VERSION}-1_arm64.deb"
dpkg-deb --info "$OUT/node-core-os-kubo_${VERSION}-1_arm64.deb"
(cd "$OUT" && sha256sum "node-core-os-kubo_${VERSION}-1_arm64.deb" > "node-core-os-kubo_${VERSION}-1_arm64.deb.sha256")
echo "Package created: $OUT/node-core-os-kubo_${VERSION}-1_arm64.deb"
