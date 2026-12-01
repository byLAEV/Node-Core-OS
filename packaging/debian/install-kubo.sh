#!/bin/sh
# Install the pinned official Kubo release for Linux ARM64.
set -eu

KUBO_VERSION="0.43.2"
KUBO_SHA256="5a9115f2d2ce64c60c3a9d0743c3e47d723bcd9b0fff76af730eab0b49c0be62"
KUBO_ARCHIVE="kubo_v${KUBO_VERSION}_linux-arm64.tar.gz"
KUBO_URL="https://github.com/ipfs/kubo/releases/download/v${KUBO_VERSION}/${KUBO_ARCHIVE}"
INSTALL_DIR="${KUBO_INSTALL_DIR:-/usr/lib/node-core-os/bin}"
IPFS_BIN="${INSTALL_DIR}/ipfs"

if [ "$(dpkg --print-architecture 2>/dev/null || true)" != "arm64" ]; then
    echo "Node Core OS Kubo installer supports Debian arm64 only." >&2
    exit 1
fi

if [ -x "$IPFS_BIN" ] && "$IPFS_BIN" version --number 2>/dev/null | grep -Fxq "$KUBO_VERSION"; then
    echo "Kubo v$KUBO_VERSION already installed at $IPFS_BIN"
    exit 0
fi

for tool in curl tar sha256sum install mktemp; do
    command -v "$tool" >/dev/null 2>&1 || {
        echo "Required installation tool not found: $tool" >&2
        exit 1
    }
done

TMP_DIR=$(mktemp -d)
trap 'rm -rf "$TMP_DIR"' EXIT HUP INT TERM
ARCHIVE_PATH="$TMP_DIR/$KUBO_ARCHIVE"

echo "Downloading official Kubo v$KUBO_VERSION for Linux ARM64..."
curl --fail --location --retry 3 --connect-timeout 20 --max-time 600 \
    "$KUBO_URL" --output "$ARCHIVE_PATH"

printf '%s  %s\n' "$KUBO_SHA256" "$ARCHIVE_PATH" | sha256sum --check --status || {
    echo "Kubo archive SHA-256 verification failed; refusing installation." >&2
    exit 1
}

tar -xzf "$ARCHIVE_PATH" -C "$TMP_DIR" kubo/ipfs
[ -f "$TMP_DIR/kubo/ipfs" ] || {
    echo "Official Kubo archive does not contain kubo/ipfs." >&2
    exit 1
}

install -d -m 0755 "$INSTALL_DIR"
install -m 0755 "$TMP_DIR/kubo/ipfs" "$IPFS_BIN.new"
"$IPFS_BIN.new" version --number | grep -Fxq "$KUBO_VERSION" || {
    rm -f "$IPFS_BIN.new"
    echo "Installed Kubo binary reported an unexpected version." >&2
    exit 1
}
mv -f "$IPFS_BIN.new" "$IPFS_BIN"
echo "Installed Kubo v$KUBO_VERSION at $IPFS_BIN"
