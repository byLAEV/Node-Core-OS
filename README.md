# Node Core OS byLAEV

Node Core OS is a modular, local-first runtime for managing local data and decentralized storage through Kubo/IPFS.

## Desktop preview (1.6.x)

The desktop control surface runs a responsive local web interface and uses the Python Kubo adapter. It is designed for a normal unprivileged Linux user and supports mobile browser keyboards for text fields.

```sh
python3 -m node_core_os --help
python3 -m node_core_os status
python3 -m node_core_os init
python3 -m node_core_os desktop
```

The desktop command opens a browser at a loopback-only address. It currently provides real Kubo detection/status, explicit init/start/stop, file import with CID creation, pin/unpin, and a persistent local CID registry. The Kubo RPC endpoint remains bound to the configured loopback address and is never exposed by the desktop server.

**Kubo installation is not automated in this preview.** Install a trusted Kubo build for the current Linux architecture using its official distribution instructions, then ensure the `ipfs` executable is in the user's PATH. No root privileges are used by Node Core OS itself. The app will not overwrite an existing Kubo repository; initialization refuses to use an unrecognized non-empty directory.

The first desktop implementation is not yet certified on LinDesk hardware. CI and device validation are required before calling the Debian ARM64 package production-ready.

## Release line

The restructuring branch starts the **1.6.0** line. The previous repository tree is preserved under [historial/](historial/). Historical modules are reference material and are not automatically executed by the current runtime.

## Supported targets

- **GNU/Linux ARM64 (Debian-family):** native Debian package `.deb`, architecture `arm64`.
- **Termux Android (AArch64):** separate Android/Bionic adapter and Termux-native packaging. A Debian ARM64 package built for glibc is not compatible with Termux.
- **LinDesk:** pending device validation of distribution, libc, package manager, architecture, and browser integration.

## Build Debian package

On native Debian/Ubuntu ARM64:

```sh
./packaging/debian/build.sh
```

The package installs the CLI and desktop launcher. User data is stored under `~/.local/share/node-core-os` by default and is not removed by package removal.

## Design rules

- Preserve user data across upgrades and uninstall operations.
- Never publish local files to IPFS without an explicit user action.
- Keep platform-specific paths and dependencies in adapters.
- Treat CIDs as content identifiers, not proof of identity or permanence.
- Mark features as verified only after automated and target-device tests pass.
