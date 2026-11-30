# Node Core OS Kubo dependency package

This package is the pinned ARM64 Kubo binary dependency for Debian-family
GNU/Linux installations.

## Build

Run on native Debian ARM64:

```sh
sh packaging/debian/kubo/build.sh
```

The build downloads Kubo 0.43.1 from the official GitHub release endpoint,
falls back to the official dist.ipfs.tech mirror, verifies the upstream
SHA-512 checksum, verifies the executable reports the pinned version, and
creates:

`dist/node-core-os-kubo_0.43.1-1_arm64.deb`

The package installs the binary at:

`/usr/lib/node-core-os/kubo/ipfs`

It does not initialize a repository, start a daemon, open network ports, or
write to a user's home directory. Those are explicit runtime operations.
The GUI/runtime must configure its Kubo executable to this path and keep
IPFS_PATH in the user's Node Core OS data directory.

## Safety and upgrade contract

- Never run `ipfs init` from package maintainer scripts.
- Never start the daemon as root from package maintainer scripts.
- Never delete a user's IPFS repository during package removal or upgrade.
- Keep RPC and Gateway bound to loopback unless the user explicitly changes
  the setting after seeing a network-exposure warning.
- A successful package installation proves only that the binary is installed;
  it does not prove repository initialization, daemon readiness, or peer
  connectivity.
