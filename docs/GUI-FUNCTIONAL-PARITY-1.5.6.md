# Node Core OS GUI Functional Parity Plan — 1.5.6

**Status:** implementation plan; not a claim that GUI parity is complete.  
**Baseline inspected:** `historial/node_core/` and `historial/docs/INSTALLER.md` on the repository's current `main` branch.  
**Target:** Debian ARM64 GUI package for LinDesk-compatible GNU/Linux, subject to platform verification.

## 1. Repository baseline and migration boundary

The active `main` branch is the 1.6.0 restructuring line. Its current CLI entry point exposes only `status` and `init`. The root README explicitly says the historical tree under `historial/` is preserved as reference material and is not automatically installed or executed.

The complete 1.5.6 terminal interface is in the historical `historial/node_core/ui.py`, with BIOS actions in `historial/node_core/bios.py` and runtime/service behavior in `historial/node_core/runtime.py`. The current 1.6.0 Debian builder packages only `src/node_core_os` and installs a CLI launcher. It does not package the historical runtime, the GUI, or Kubo.

The GUI package observed on the user's LinDesk device is `node-core-os-gui_1.5.6-1_arm64.deb`. Its source/build recipe was not found in the inspected active repository paths. Before changing that GUI code, locate/import its exact source and record its commit/version. Do not infer that its current buttons invoke historical CLI handlers.

## 2. Functional menu inventory from the 1.5.6 terminal source

### Main menu — `historial/node_core/ui.py:MainMenu`

- Node Core BIOS
- Node Core
- My Life / Node Blog
- Applications
- Network / Nodes
- Refresh network status
- Update check and protected updater
- Main status report: native P2P, Kubo/IPFS, bootstrap entries, interfaces, default route, DNS, TCP reachability, warnings and errors
- Identity summary

### Node Core BIOS — 13 sections

1. **Storage** — initialize local storage; private and shared areas.
2. **Kubo** — installed/initialized/running status, Peer ID, version, repository, RPC API, gateway, daemon log; initialize repository, start/stop daemon, show configuration.
3. **Network** — read-only refresh, native P2P status, Kubo peers/bootstrap, network-domain explanation.
4. **Services** — LAN discovery, authenticated P2P listener, peer monitor, local Node Core Web API; start/stop operations and Web API log.
5. **Configuration** — auto-start Kubo, RPC URL, Gateway URL, executable, init profile, local storage path, Kubo repository path; validate and save.
6. **Security** — technical node identity/key permissions, trusted/revoked peers, trust peer certificate after independent fingerprint verification, revoke peer.
7. **Diagnostics** — read-only system/storage/Kubo/runtime checks and version.
8. **Updates** — compare versions and run protected updater with explicit confirmation and data-preservation contract.
9. **Lifecycle** — start/stop/restart Kubo, start LAN discovery, stop all managed runtime services.
10. **Identity Profile** — enter/edit declared profile, associate it with this node, view masked document details. This is declared data, not verified identity.
11. **Domain Verification** — distinguish local P2P, mesh/state synchronization and IPFS verification domains.
12. **GitHub Identity Pool** — inspect/init pool, configure client repository, pending admission, list/revoke members, export client, synchronize encrypted records, show public encryption key. Legacy paths are explicitly disabled/deprecated where indicated in source.
13. **GitHub Node Binding** — operator authorization via GitHub App Device Flow, check authorization, configure repository/Pages/installation/API URL, export Pages client, sync pending records, list records, replicate to a trusted peer, refresh token.

### Storage submenus — `ui.py:storage_bios`

- Storage root and readiness.
- Private Local Storage / Shared Node Storage.
- Create text file / browse files.
- File creation: safe filename, no overwrite, multiline text save/cancel.
- Upload/copy a local file into selected storage.
- Browse folders/files with pagination.
- Keep private/shared local namespaces distinct.

### Kubo / IPFS operations

- Kubo status, initialization, daemon start/stop, configuration and log.
- Core actions: add evidence, add/upload file, IPFS status, files, CID registry, publish, retrieve, pin, unpin, share.
- External CID Library: add reference, browse history, search, details, retrieve/read, pin, check local pin status, unpin, edit metadata, remove local reference without unpinning/deleting content.
- Publication and pinning must always be explicit user actions.
- Kubo peers and Node Core native P2P peers are distinct evidence domains.

### Node Core content and My Life / Node Blog

- Add Evidence: save local evidence and publish/pin through Kubo as implemented by the historical backend.
- Add file: add content, register CID, ask before publishing.
- CID Registry: CID, name, size, pin/publication state, created time and owner.
- Publish by CID; retrieve to a chosen destination; pin/unpin; share IPFS URI, gateway URL and path.
- My Life: create local entry, browse paginated entries, search by title/content/entry ID, open local content, publish one selected entry only, choose whether to pin.
- Local entry must remain preserved if publication fails. New entries are local-only by default.

### Network / Nodes — 14 actions

1. Native P2P status.
2. List trusted native peers.
3. Trust peer certificate (after out-of-band fingerprint check).
4. Revoke trusted peer (typed confirmation).
5. Start native P2P listener (host/port).
6. Stop native P2P listener.
7. Refresh Kubo/IPFS network status and direct peers.
8. Connect to Kubo peer by multiaddress.
9. Ping Kubo peer.
10. Identity Presence / Shared Report: publish/import declarations, create report, publish/pin report, import/pin report, inspect local state.
11. Query trusted native peer status.
12. Exchange known native peer IDs.
13. General node-network overview.
14. List detected native P2P identities; detection does not grant trust.

### Applications

The 1.5.6 historical main menu marks HashPaper and P2P Contracts as **SUSPENDED**. The GUI must show these as suspended/unavailable, not launch them or imply they are operational, until the source release explicitly reactivates and validates them.

## 3. GUI information architecture

Use a persistent left navigation rail/sidebar on desktop, responsive drawer on narrow screens, top status strip, breadcrumb, central workspace, and contextual action area. Do not reproduce a long row of cramped tabs.

1. **Dashboard**
   - Runtime readiness, update status, storage health, Kubo health, native P2P health, latest diagnostic report.
   - Refresh action; each status includes timestamp and source/evidence domain.
2. **Storage**
   - Overview
   - Private
     - Browse
     - Create text file
     - Import/copy file
   - Shared
     - Browse
     - Create text file
     - Import/copy file
3. **Kubo / IPFS**
   - Overview / status
   - Repository initialize
   - Daemon start / stop
   - Configuration and log
   - Files / add content
   - CID Registry
   - Publish / retrieve
   - Pins
   - Share
   - External CID Library
4. **Network / Nodes**
   - Network overview and refresh
   - Native P2P status and LAN discovery
   - Detected identities
   - Trusted peers
   - Trust certificate / revoke peer
   - Listener controls
   - Kubo peers / connect / ping
   - Identity Presence / Shared Report
   - Domain verification
5. **Node Core**
   - Add Evidence
   - Content / Files
   - CID Registry
   - Publish / Retrieve / Pin / Unpin / Share
   - Identity
   - Reputation, Protocols, Services and Utilities appear only if their backend operation is present; otherwise show a clearly labeled unavailable/roadmap state, not a fake button.
   - External CID Library
6. **My Life / Node Blog**
   - New entry
   - Browse and paginate
   - Search
   - Entry detail
   - Publish selected entry / pin choice
7. **BIOS / System**
   - Storage
   - Kubo
   - Network
   - Services
   - Configuration
   - Security
   - Diagnostics
   - Updates
   - Lifecycle
   - Identity Profile
   - Domain Verification
   - GitHub Identity Pool
   - GitHub Node Binding
8. **Applications**
   - Show availability and suspension reason; do not expose suspended applications as executable.
9. **Activity / Logs**
   - Operation history, Kubo log, Web API log, diagnostics and exportable reports.
10. **About / Updates**
   - Version, architecture, package version, source commit, check update, protected update.

## 4. Backend integration contract

- GUI is a presentation layer over one shared Node Core runtime/service API. Do not reimplement business logic in button callbacks.
- Each GUI action maps to a named backend operation with typed inputs, typed results, bounded timeout, cancellation where safe, and structured errors.
- Long operations run asynchronously; UI remains responsive and displays progress/output.
- Read-only inspection and mutating operations must be visibly distinguished.
- Mutations require clear confirmation, especially publish, pin/unpin, trust/revoke, lifecycle stop/restart, GitHub synchronization and deletion.
- No GUI action invokes `sudo`, silently elevates privileges, or writes outside the user's approved data directories.
- Do not silently publish local/private data.
- Display configured intent separately from observed/verified status.
- Native P2P, Kubo/IPFS, mesh convergence and identity verification remain separate evidence domains.
- Never log GitHub tokens, private keys, document numbers or secret configuration values.

## 5. Debian ARM64 package and Kubo requirements

The currently inspected 1.6.0 Debian builder creates a CLI-only package. The GUI package must be a separate, reproducible build target with an explicit source tree, desktop entry, icon, launcher, runtime modules, translations/assets and package metadata.

Kubo is missing from the observed GUI package installation and must be addressed as a first-class dependency:
- Bundle a pinned, official GNU/Linux ARM64 Kubo release or install a separate first-party Kubo dependency package. The build must record upstream version, source URL and SHA-512 checksum.
- Do not fetch an unpinned latest binary at install/runtime.
- Install the executable in a package-owned, stable location and let the user-owned runtime select it deterministically.
- Keep the repository at the configured user data path; never put user IPFS data in package-managed directories.
- Initialize the repository only through an explicit first-run action or a clearly consented setup flow; do not overwrite an existing repository.
- Start Kubo as the normal user. systemd --user may be an optional adapter, not a hard dependency.
- Verify executable architecture, `ipfs version`, repository initialization, RPC `/api/v0/id`, version response and daemon readiness.
- Show distinct states: binary missing, repo uninitialized, daemon stopped, API unavailable, running/healthy.
- Package install/upgrade/uninstall must preserve user storage, config, identity, Kubo repo, CID registry and My Life content.
- Avoid port exposure: RPC and gateway default to loopback; changing bind addresses requires explicit warning/confirmation.

## 6. Compatibility and installer safeguards

- Build native `arm64` .deb for GNU/Linux/glibc. Do not infer Android Termux compatibility from the shared AArch64 CPU.
- Validate LinDesk's distribution, architecture, libc and package manager on-device before claiming support.
- Declare and verify all dependencies in Debian control metadata; do not rely on packages left from earlier installs.
- Install desktop launcher and refresh desktop database where supported.
- Do not remove the old working GUI until the replacement package has passed installation and smoke tests.
- Preserve configuration/data on upgrade; uninstall code and purge user data must be separate explicit operations.

## 7. Acceptance test matrix

### Menu-to-backend coverage
Every active terminal menu action has a GUI action and a test asserting the correct backend method, input validation, result rendering and error rendering. No active terminal action is omitted. Suspended/roadmap items are explicitly labeled and excluded from execution.

### Core tests
- Storage initialization, private/shared separation, traversal protection, create/copy/browse/pagination/no-overwrite.
- Kubo detection, initialize-preserves-existing, start/stop, status, peers, add/retrieve byte equality, pin/unpin, CID validation, timeout and RPC failures.
- Content registry and External CID Library add/search/edit/remove semantics.
- My Life local-first creation, search/pagination, selected-entry publication and failure preservation.
- Native P2P discovery, authenticated sessions, trust/revocation, listener lifecycle, peer status/peer exchange.
- Configuration validation and persistence.
- Identity profile local storage, masking and explicit node association.
- GitHub Device Flow, binding, client export, record sync and token refresh with secrets redacted.
- Diagnostics are read-only; domain verification never conflates P2P, mesh and IPFS evidence.
- Updater rollback and persistent-data preservation.

### Package tests
- Build on native Debian ARM64.
- Inspect `dpkg-deb --info` and archive contents.
- Install on a clean ARM64 Debian-family environment.
- Verify all dependencies and GUI launch.
- Verify Kubo binary and health checks.
- Upgrade from GUI 1.5.6 without losing data.
- Uninstall application without deleting user data.
- Run GUI smoke tests under a normal user without sudo.

## 8. Delivery sequence

1. Recover/import the exact GUI 1.5.6 source and identify the backend it currently calls.
2. Freeze a feature inventory from the 1.5.6 terminal source and map every operation to backend methods.
3. Establish one shared runtime/API layer and test it independently of GUI.
4. Implement navigation and GUI modules in small feature groups.
5. Integrate pinned Kubo ARM64 installation and user-level lifecycle.
6. Add automated unit, integration, GUI smoke and package tests.
7. Build a new versioned ARM64 .deb only after all mandatory checks pass.
8. Test installation/upgrade on LinDesk and retain the previous installer as rollback.

## 9. Source files inspected

- `historial/node_core/ui.py`
- `historial/node_core/bios.py`
- `historial/node_core/runtime.py`
- `historial/node_core/ipfs.py`
- `historial/node_core/storage.py`
- `historial/docs/INSTALLER.md`
- `historial/docs/RELEASE-1.5.6.md`
- `historial/CHANGELOG.md`
- `README.md`
- `src/node_core_os/__main__.py`
- `packaging/debian/control`
- `packaging/debian/build.sh`
- `docs/ARCHITECTURE.md`
- `docs/PLATFORM-MATRIX.md`
- `docs/RELEASE.md`
