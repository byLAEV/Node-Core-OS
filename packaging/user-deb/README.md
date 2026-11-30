# Desktop GUI on GNU/Linux ARM64 — user-only package

This build is derived from the official Node Core OS release tag v1.5.6
(source commit 08d994574775a0ec3d9dcc4b2e88862152d1ea3b).

## Important Debian packaging boundary

A normal Debian installation through dpkg/apt writes to system paths and requires
administrator privileges. This project explicitly forbids root and sudo.
Therefore this target is a Debian-format data package, not a package to install
with dpkg -i. Extract it into the current user's HOME and run the included
user-level installer.

## Build

On a native ARM64 Debian-family build host with dpkg-deb:

    bash packaging/user-deb/build.sh

Output:

    dist/node-core-os-gui_1.5.6-1_arm64.deb

## Install on LinDesk as the normal user

Extract the package into the user's private local prefix:

    mkdir -p "$HOME/.local"
    dpkg-deb -x node-core-os-gui_1.5.6-1_arm64.deb "$HOME/.local"

Run the included installer:

    bash "$HOME/.local/usr/share/node-core-os-gui/install-user.sh"

The script invokes the official v1.5.6 installer, which owns the runtime,
Kubo binary and repository under the user's ~/.node-core directory. It then
registers a desktop launcher under ~/.local/share/applications and
~/.local/bin/node-core-gui.

Launch:

    "$HOME/.local/bin/node-core-gui"

## No-root contract

- Never run dpkg -i, apt install, sudo, su or the installer as UID 0.
- No files are written to /usr, /etc, /opt or other system directories.
- The package itself is extracted into ~/.local by the current user.
- Node Core application state, configuration, local storage and Kubo repository
  remain under ~/.node-core.
- Tkinter must already be provided by the LinDesk Python installation. The
  installer checks for it and stops without attempting privileged installation.
- Kubo is selected and installed by the official v1.5.6 installer for the
  detected GNU/Linux architecture and verified using upstream SHA-512 data.

## Current implementation scope

The desktop module is a first GUI integration slice over the original
NodeRuntime. Dashboard, storage operations, Kubo lifecycle/status, content
registry operations, My Life local entries/publication, and basic network
status/listener controls call existing runtime managers.

The BIOS page currently documents all 13 official sections, but not all 13
sections have their full forms and action handlers connected yet. This package
must not be represented as complete functional parity until that work and the
test matrix are finished.
