# Node Core OS Desktop

The desktop interface is an adapter over the installed Node Core OS runtime.
It invokes the same `node-core-os` command for core operations.

## Build and install

Build the Debian package on native Debian/Ubuntu ARM64:

```sh
./packaging/debian/build.sh
```

The package installs `node-core-os-gui` and an XDG desktop entry. Python Tk
must be available on the target system. The GUI does not use sudo, install
system packages, or download Kubo automatically.

## Current functional boundary

The GUI currently supports runtime status, explicit local-data initialization,
a read-only local directory view, Kubo CLI detection/status, user-confirmed
start/stop of a daemon started by this GUI, and read-only network diagnostics.

The 1.5.5/1.5.6 BIOS and distributed runtime capabilities are not all present
in the clean 1.6.0 core. Those modules must be ported and tested before their
controls can be enabled. See the BIOS tab in the application.
