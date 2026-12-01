# Node Core OS GUI 1.5.6 — ARM64 Debian package

This branch adds a separately named ARM64 Debian desktop package, `node-core-os-gui`. It does not replace the existing CLI package or run Node Core as root.

## Important implementation boundary

The GUI is an administrative frontend to the original Node Core OS 1.5.6 runtime. It uses the same user-owned data directory, private Python virtual environment, Kubo executable/repository and original service managers as the terminal application. The GUI does not create a second runtime or IPFS repository. Some BIOS submenus and the two suspended applications remain pending migration to native GUI controls.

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

The package is ARM64-only. It bundles the v1.5.6 source, installer, tests and application modules under `/opt/node-core-os-gui/app`; user data for this 1.5.6 desktop runtime remains under `~/.node-core-1.5.6` by default, isolated from newer releases. On first launch, the desktop launcher runs the canonical `installer/install.sh` as the regular user. That installer creates the private Python environment, installs and verifies `cryptography>=42.0.0`, downloads and verifies Kubo v0.43.1 for GNU/Linux ARM64, initializes the shared repository, starts Kubo and verifies the original runtime before the GUI opens. The DEB package manager installs only declared host packages; the application installer never invokes apt or sudo. If a different Node Core OS version is already installed in the selected data directory, the launcher refuses to overwrite it. Use `NODE_CORE_DATA_DIR="$HOME/.node-core" node-core-os-gui` only when that directory already contains the 1.5.6 runtime and you intentionally want to share it. The terminal launcher for the default isolated installation is `$HOME/.node-core-1.5.6/bin/node-core`.

## Current validation

The workflow validates the source version, Python syntax, shell syntax, package metadata, architecture field, and archive contents. Runtime GUI testing still requires a graphical ARM64 Debian/LinDesk environment. A successful package build is not evidence of a successful installation or GUI runtime test.


## Shared runtime integration status

The desktop GUI is an administrative frontend to the original Node Core OS 1.5.6 runtime. It creates one `NodeRuntime` and passes it to `DesktopServices`; the facade delegates to the existing `StorageManager`, `ContentManager`, `EvidenceManager`, `MyLifeBlog`, `IdentityProfileStore`, `NodeNetwork`, and `KuboManager`. It does not create a second storage engine or Kubo repository.

| GUI section | Original service | Operations connected |
|---|---|---|
| Overview | NodeRuntime / NodeConfig | Runtime and paths, Kubo status |
| BIOS | NodeRuntime diagnostics | Runtime, storage, identity and native P2P status |
| Storage | StorageManager | List private/shared files, create UTF-8 text file, open managed directory |
| Content / CID | ContentManager | Add, list, retrieve, pin, unpin, publish CID and share reference |
| Evidence | EvidenceManager | Create evidence and add/pin using the existing content manager |
| My Life | MyLifeBlog | Create/list local entries and explicitly publish/pin selected entry |
| Identity | IdentityProfileStore / NodeNetwork | Read declared profile summary and associate with actual technical Peer ID |
| Kubo / IPFS | KuboManager | Status, initialize, start, stop, repository path |
| Network / Nodes | NodeRuntime.refresh_network_status | Kubo peers, native LAN discovery, authenticated peer status and warnings |
| Applications | Desktop application status | HashPaper and P2P Contracts visible as PENDING |

My Life entries are local by default. The EvidenceManager's existing operation adds and pins evidence in IPFS, so the GUI requests confirmation before calling it. Every publication or pin action is explicit.

## Pending application modules

HashPaper and P2P Contracts are included in the desktop application's scope and source bundle. The 1.5.6 release contract suspended both modules. This branch does not silently reactivate them or claim their acceptance tests passed. Their GUI status remains `PENDING` until application-specific adapters and their original test matrices pass against the shared runtime.

## Runtime dependencies

The authoritative 1.5.6 dependency contract is `docs/DEPENDENCIES.md`:

- Python 3.10 or newer.
- `cryptography >=42.0.0` for node identity, certificates, TLS, signed policy and secure messaging.
- Python standard library for HTTP, JSON, hashing, filesystem and process operations.
- Kubo v0.43.1 on GNU/Linux ARM64, downloaded from the official release distribution and checked against SHA-512.
- Native Termux `kubo` package on Android/Bionic; never install the GNU/Linux ARM64 executable into Bionic.
- Desktop GUI: Tkinter, supplied by the distribution's Python Tk package; `xdg-utils` for opening managed folders.
- Installer/build utilities: Bash, curl or wget, tar, sha512sum, awk, find, grep, sed, stat, realpath, mktemp and core file/process utilities.

Do not treat `python3-cryptography` as sufficient unless its installed version satisfies the documented minimum. Do not mix Android/Bionic Python wheels with GNU/Linux/glibc Python packages.

## Kubo / LinDesk validation contract

A Linux ARM64 Kubo archive and a Termux/Bionic Kubo package are different binaries. Before choosing the installer path, record:

```sh
uname -a
uname -m
cat /etc/os-release 2>/dev/null || true
getconf GNU_LIBC_VERSION 2>/dev/null || true
ldd --version 2>&1 | head -n 2
command -v ipfs || true
ipfs version 2>&1 || true
python3 --version
python3 -c 'import cryptography; print(cryptography.__version__)' 2>&1 || true
```

For GNU/Linux ARM64, the installer uses `kubo_v0.43.1_linux-arm64.tar.gz`, verifies the official SHA-512 checksum, installs it under the user-owned Node Core data directory and uses the configured Kubo repository. For native Termux, it uses `$PREFIX/bin/ipfs` supplied by the Termux package repository.

Never overwrite an existing Kubo repository without an explicit migration plan. Never bind the Kubo administrative RPC to a public interface. Keep the API loopback-only.

## Tests and release gate

The desktop facade tests are in `tests/test_desktop_services.py`. CI must validate Python syntax, imports, facade unit tests, DEB metadata and payload. Target-device validation must additionally test installation and graphical execution on ARM64 LinDesk, live Kubo status and daemon lifecycle, storage create/list/read, CID add/retrieve, pin/unpin, local My Life entry, explicit publication and identity association.

A successful DEB build is not a successful device test. A successful module import is not proof that operations work against a live Kubo daemon. Keep the PR in draft until the target-device gate is complete.


## Preserving pending applications

The 1.5.6 installer and updater now preserve the original HashPaper and P2P Contracts source, documentation and test suites in the installed application tree. The CLI application menu remains suspended, and the desktop Applications panel reports both as `PENDING`. No HashPaper or P2P Contracts feature is counted as approved until its original application test suite and live integration gates pass.

The desktop package launcher refuses root execution and refuses to overwrite a different installed Node Core OS version. It always launches the private interpreter created by the canonical installer; it does not silently fall back to a possibly incompatible system Python.


## LinDesk terminal diagnostics

The package bundles the read-only diagnostic script `tools/diagnose-lindesk.sh`. After installing Node Core OS 1.5.6, run:

```sh
bash "$HOME/.node-core/app/tools/diagnose-lindesk.sh"
```

It records the Linux/Android environment, architecture, libc, Python versions, private cryptography self-test, runtime compatibility, Kubo executable/version, repository initialization and local RPC reachability. It does not change system packages, start or stop daemons, or modify the IPFS repository.


## Engine inventory and proof boundaries

See [Functional validation inventory](../../docs/FUNCTIONAL-VALIDATION-1.5.6.md) for the original engine map, dependencies, existing unit-test evidence, pending application modules and acceptance gates. It explicitly separates implementation and mocked tests from live Kubo and LinDesk ARM64 proof.
