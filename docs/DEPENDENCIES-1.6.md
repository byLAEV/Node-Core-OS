# Node Core OS 1.6.x — Dependency and installation contract

This document inventories dependencies of the current desktop package. Historical modules under `historial/` are not automatically imported or executed by the 1.6.x desktop runtime; their dependencies must not be installed unless those modules are explicitly ported into the active runtime.

## Active desktop runtime

| Component | Dependency | Installation source | Required |
|---|---|---|---|
| CLI and desktop server | Python 3.10+ | Debian package dependency | Yes |
| HTTP server, JSON, URL parsing, file operations, process control, cryptography primitives exposed by Python stdlib | Python standard library | Bundled with Python | Yes |
| Desktop assets | HTML, CSS, JavaScript | Bundled inside Node Core OS DEB | Yes |
| Browser | Browser registered in LinDesk desktop environment | Host desktop environment | To display GUI; not bundled |
| Kubo engine | Official Kubo Linux ARM64 release v0.43.2 | Downloaded by Debian postinst; SHA-256 checked | Yes for IPFS functions |
| Download transport | curl + CA certificates | Debian dependencies | Yes for Kubo bootstrap |
| Archive extraction | tar | Debian dependency | Yes for Kubo bootstrap |
| SHA-256 verification and filesystem install | sha256sum, install, mktemp | coreutils | Yes for Kubo bootstrap |
| Installer version/architecture checks | dpkg, grep | Debian base packages / explicit grep dependency | Yes |

The active `src/node_core_os` runtime uses Python standard-library modules and does not currently declare a third-party Python package. Do not install the historical `cryptography`, OpenTimestamps, Node.js, npm, Git, compiler toolchain, or development/test packages merely because they exist elsewhere in the repository. Reassess them when those modules are ported into the active runtime.

## Debian ARM64 package dependencies

The Debian control file is the authoritative package dependency declaration. It must include Python 3.10+, CA certificates, curl, tar, coreutils and grep. Add a Debian dependency whenever a package-installed script invokes a non-essential external executable not provided by another declared dependency.

The package's `postinst configure` phase downloads Kubo v0.43.2 from the official IPFS Kubo GitHub release. The expected SHA-256 is pinned in `packaging/debian/install-kubo.sh`. The installer verifies the archive before extraction, checks the extracted binary's reported version, stages the executable, and atomically renames it into `/usr/lib/node-core-os/bin/ipfs`.

No Python pip installation, compiler, Node.js runtime, or system-wide Python library installation is required for the current desktop application.

## Runtime and data boundaries

- The Kubo executable is installed as a package-managed system binary; running Node Core OS and its Kubo daemon does not require root.
- Kubo's repository and Node Core OS data remain under the user's home directory. Package upgrades must not initialize, replace, or delete an existing repository.
- Kubo administrative API must remain bound to loopback (127.0.0.1).
- Browser availability is a desktop-environment prerequisite, not a reason to pull in an arbitrary browser package.
- A failed Kubo download or checksum must fail package configuration with a clear error. Never execute an unverified archive.
- Removing Node Core OS must not delete the user's Kubo repository or local content.

## Scope and validation

This contract describes the active desktop package only. The much larger historical 1.5.6 runtime contains additional cryptographic, identity, P2P, OpenTimestamps, HashPaper and application dependencies. They are not active features in the current desktop preview simply because their source remains archived.

Before release, CI must validate shell syntax, package control metadata, installer inclusion, desktop entry/icon inclusion, Kubo version pin, and package architecture. Device validation on LinDesk ARM64 must additionally verify a clean install, download and checksum, Kubo version, daemon lifecycle, loopback-only API, and preservation of existing user data.
