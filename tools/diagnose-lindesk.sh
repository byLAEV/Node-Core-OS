#!/usr/bin/env bash
# Read-only diagnostics for Node Core OS 1.5.6 on GNU/Linux ARM64 / LinDesk.
set -u

DATA_DIR="${NODE_CORE_DATA_DIR:-$HOME/.node-core}"
APP_DIR="$DATA_DIR/app"
VENV_PYTHON="$DATA_DIR/runtime/node-core-venv/bin/python"
KUBO="${NODE_CORE_KUBO_EXECUTABLE:-$DATA_DIR/bin/ipfs}"
KUBO_API="${NODE_CORE_KUBO_API:-http://127.0.0.1:5001}"
FAILURES=0

section() { printf '\n=== %s ===\n' "$1"; }
pass() { printf '[OK] %s\n' "$1"; }
warn() { printf '[WARN] %s\n' "$1"; }
fail() { printf '[FAIL] %s\n' "$1"; FAILURES=$((FAILURES + 1)); }

section "HOST"
printf 'Kernel: '; uname -a
printf 'Architecture: '; uname -m
printf 'Debian architecture: '
if command -v dpkg >/dev/null 2>&1; then dpkg --print-architecture; else printf 'dpkg unavailable\n'; fi
if [ -r /etc/os-release ]; then
    . /etc/os-release
    printf 'Distribution: %s %s (%s)\n' "${NAME:-unknown}" "${VERSION_ID:-unknown}" "${ID:-unknown}"
else
    warn "/etc/os-release not found"
fi
printf 'glibc: '
if command -v getconf >/dev/null 2>&1; then getconf GNU_LIBC_VERSION 2>&1 || true; else printf 'getconf unavailable\n'; fi
printf 'Termux marker: %s\n' "${TERMUX_VERSION:-not set}"
printf 'PREFIX: %s\n' "${PREFIX:-not set}"

section "SYSTEM PYTHON"
if command -v python3 >/dev/null 2>&1; then
    python3 --version
    python3 -c 'import cryptography; print("system cryptography:", cryptography.__version__)' 2>&1 || warn "system cryptography is unavailable"
else
    fail "python3 not found"
fi

section "NODE CORE SOURCE AND PRIVATE RUNTIME"
printf 'Data directory: %s\n' "$DATA_DIR"
if [ -f "$APP_DIR/VERSION" ]; then
    printf 'Application version: '
    tr -d '\r\n' < "$APP_DIR/VERSION"
    printf '\n'
    if [ "$(tr -d '\r\n' < "$APP_DIR/VERSION")" = "1.5.6" ]; then pass "Node Core OS 1.5.6 source"; else warn "Installed source is not version 1.5.6"; fi
else
    fail "Node Core application source not found at $APP_DIR"
fi

if [ -x "$VENV_PYTHON" ]; then
    "$VENV_PYTHON" --version
    if PYTHONPATH="$APP_DIR" "$VENV_PYTHON" -c 'import cryptography; print("private cryptography:", cryptography.__version__); assert tuple(map(int, cryptography.__version__.split(".")[:2])) >= (42, 0)' 2>&1; then
        pass "Private Python cryptography minimum"
    else
        fail "Private Python cryptography is missing or older than 42.0.0"
    fi
    if PYTHONPATH="$APP_DIR" "$VENV_PYTHON" -m node_core.security.crypto_health --json; then
        pass "Node Core cryptographic self-test"
    else
        fail "Node Core cryptographic self-test"
    fi
    if PYTHONPATH="$APP_DIR" "$VENV_PYTHON" -m node_core.compatibility --mode runtime; then
        pass "Node Core runtime compatibility contract"
    else
        fail "Node Core runtime compatibility contract"
    fi
else
    fail "Private Node Core Python runtime not found at $VENV_PYTHON"
fi

section "KUBO / IPFS"
if [ ! -x "$KUBO" ]; then
    if command -v ipfs >/dev/null 2>&1; then KUBO="$(command -v ipfs)"; else fail "Kubo executable not found"; fi
fi
if [ -x "$KUBO" ]; then
    printf 'Executable: %s\n' "$KUBO"
    if IPFS_PATH="$DATA_DIR/ipfs" "$KUBO" version 2>&1; then pass "Kubo executable runs on this host"; else fail "Kubo executable failed"; fi
    if [ -f "$DATA_DIR/ipfs/config" ]; then pass "Kubo repository initialized"; else warn "Kubo repository config not found"; fi
    if command -v curl >/dev/null 2>&1; then
        if curl --fail --silent --show-error --max-time 4 -X POST "$KUBO_API/api/v0/id" >/dev/null 2>&1; then
            pass "Kubo RPC API reachable at $KUBO_API"
        else
            warn "Kubo RPC API not reachable at $KUBO_API"
        fi
    else
        warn "curl unavailable; Kubo RPC API not tested"
    fi
fi

section "PENDING APPLICATION MODULES"
for module in hashpaper p2p_contracts; do
    if [ -d "$APP_DIR/applications/$module" ]; then
        pass "$module source present; application acceptance remains PENDING"
    else
        warn "$module source absent from installed application tree"
    fi
done

section "SUMMARY"
printf 'Diagnostic failures: %s\n' "$FAILURES"
printf 'This script is read-only; it does not install packages, start/stop services, or modify repositories.\n'
if [ "$FAILURES" -eq 0 ]; then
    pass "Basic host/runtime checks completed"
    exit 0
fi
exit 1
