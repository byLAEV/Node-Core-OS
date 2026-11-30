# Node Core OS GUI 1.5.6 — ARM64 Debian package

This branch adds a separately named Debian package, `node-core-os-gui`, so it cannot downgrade, replace, or conflict with the existing `node-core-os` CLI package.

## Important implementation boundary

The current GUI is a desktop frontend/launcher. It provides a graphical status panel, opens local storage and the Kubo repository, and launches the original Node Core OS BIOS/menu in a desktop terminal. It does **not** yet reimplement every CLI menu and submenu as native graphical screens. The CLI remains the authoritative interface and is bundled unchanged.

The source is pinned to the historical Git tag `v1.5.6`, not the repository's newer `main` branch. The package build verifies that the checked-out `VERSION` is exactly `1.5.6`.

## Build

On Debian/Ubuntu with `dpkg-deb` installed:

```bash
bash packaging/build-gui-deb.sh
```

Output:

```
dist/node-core-os-gui_1.5.6-1_arm64.deb
```

The GitHub Actions workflow `.github/workflows/gui-arm64-deb.yml` builds and uploads the package as a workflow artifact.

## Install

Debian package installation is a system package-management operation and normally requires administrator authorization. That is separate from application execution. After installation, launch **Node Core OS** from the desktop menu or run:

```bash
node-core-os-gui
```

Do not launch the GUI with `sudo`. The launcher refuses UID 0. It does not invoke sudo, apt, dpkg, or system package managers.

The package is ARM64-only and does not depend on or replace `node-core-os`. It bundles the v1.5.6 source under `/opt/node-core-os-gui/app`; user data remains under `~/.node-core`.

## Current validation

The workflow validates the source version, Python syntax, shell syntax, package metadata, architecture field, and archive contents. Runtime GUI testing still requires a graphical ARM64 Debian/LinDesk environment. A successful package build is not evidence of a successful installation or GUI runtime test.
