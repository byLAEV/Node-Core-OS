#!/usr/bin/env bash
set -euo pipefail
if [[ "$(id -u)" == "0" ]]; then
  echo "Node Core OS is user-only. Run as the normal LinDesk user, without sudo or su." >&2
  exit 1
fi
SOURCE_ROOT="$(cd -- "$(dirname -- "\${BASH_SOURCE[0]}")/../../../../opt/node-core-os-gui/source" && pwd)"
[[ -f "$SOURCE_ROOT/installer/install.sh" && -f "$SOURCE_ROOT/node_core/runtime.py" ]] || { echo "Node Core OS source payload is incomplete." >&2; exit 1; }
command -v python3 >/dev/null 2>&1 || { echo "Python 3 is required." >&2; exit 1; }
python3 -c 'import tkinter' >/dev/null 2>&1 || {
  echo "Tkinter is missing. Ask the LinDesk image maintainer to provide python3-tk; no sudo or system package manager will be used." >&2
  exit 1
}
bash "$SOURCE_ROOT/installer/install.sh"
DATA_DIR="\${NODE_CORE_DATA_DIR:-$HOME/.node-core}"
PYTHON="$DATA_DIR/runtime/node-core-venv/bin/python"
[[ -x "$PYTHON" ]] || { echo "Official Node Core OS Python runtime was not installed." >&2; exit 1; }
PYTHONPATH="$DATA_DIR/app" "$PYTHON" -c 'import tkinter; import node_core.desktop' || { echo "Desktop GUI runtime verification failed." >&2; exit 1; }
mkdir -p "$HOME/.local/bin" "$HOME/.local/share/applications"
cat > "$HOME/.local/bin/node-core-gui" <<'LAUNCHER'
#!/usr/bin/env bash
set -euo pipefail
if [[ "$(id -u)" == "0" ]]; then echo "Node Core OS GUI refuses root execution." >&2; exit 1; fi
DATA_DIR="\${NODE_CORE_DATA_DIR:-$HOME/.node-core}"
PYTHON="$DATA_DIR/runtime/node-core-venv/bin/python"
[[ -x "$PYTHON" ]] || { echo "Run install-user.sh first." >&2; exit 1; }
export PYTHONPATH="$DATA_DIR/app\${PYTHONPATH:+:$PYTHONPATH}"
exec "$PYTHON" -m node_core.desktop
LAUNCHER
chmod 755 "$HOME/.local/bin/node-core-gui"
cat > "$HOME/.local/share/applications/node-core-os.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=Node Core OS
Comment=Node Core OS byLAEV 1.5.6
Exec=$HOME/.local/bin/node-core-gui
Icon=applications-system
Terminal=false
Categories=System;Network;
StartupNotify=true
DESKTOP
chmod 644 "$HOME/.local/share/applications/node-core-os.desktop"
echo "Node Core OS 1.5.6 desktop launcher installed for user $USER."
echo "No sudo, root, system-wide installation, or global package manager was used."
