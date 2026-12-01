# Node Core OS 1.5.6 — Functional validation inventory

**Scope:** historical 1.5.6 runtime, its original service managers, LinDesk desktop integration and application modules.

**Evidence rule:** source code and unit tests demonstrate implementation and isolated behavior. They do not by themselves prove that a service works against a live Kubo daemon or on the target ARM64 LinDesk host. The status below distinguishes implementation, automated test coverage and device acceptance.

## Engine inventory

| Engine / manager | Original implementation | Dependencies | Existing test evidence | Current acceptance |
|---|---|---|---|---|
| Local Storage BIOS | `node_core/storage.py`, `StorageManager` | Python standard library; writable user-owned data directory | `tests/test_storage_bios.py` (6 tests); storage checks in `tests/test_runtime.py` | Implemented; desktop create/list connected. ARM64 filesystem behavior still requires device test |
| Content / CID Registry | `node_core/content.py`, `ContentManager` | `StorageManager`; Kubo CLI/API for add, retrieve, pin and publish | `tests/test_runtime.py` includes fake-Kubo content flow | Implemented; desktop operations delegate to original manager. Live Kubo acceptance pending on LinDesk |
| Kubo / IPFS | `node_core/ipfs.py`, `KuboManager` | Kubo v0.43.1 GNU/Linux ARM64 binary or native Termux Kubo; loopback RPC; configured repository | `tests/test_ipfs_daemon.py` (6 unit tests); installer E2E exercises a real daemon | Implemented; CI live-daemon test runs on Ubuntu x86_64. LinDesk ARM64/Bionic-vs-glibc compatibility remains unverified |
| Evidence | `node_core/evidence.py`, `EvidenceManager` | ContentManager, local storage and Kubo | Runtime tests cover text evidence creation and fake-Kubo storage | Implemented; GUI asks before the existing operation that adds and pins evidence |
| My Life / Node Blog | `node_core/my_life.py` | Local storage; ContentManager/Kubo only for explicit publication | `tests/test_my_life.py` (6 tests) | Implemented; local-first create/list and explicit selected-entry publication connected |
| Declared identity profile | `node_core/identity/profile.py`, `IdentityProfileStore` | Python standard library; private local filesystem permissions | `tests/test_identity_profile.py` (8 tests) | Implemented; GUI reads a restricted summary and associates profile with the actual node peer ID |
| Technical node identity | `node_core/identity/node_identity.py`, `NodeIdentityStore` | `cryptography >=42.0.0`, Ed25519; private PEM file | `tests/test_node_identity.py`, `tests/test_crypto_health.py` | Core cryptographic tests exist; runtime self-test required on installed private interpreter |
| Kubo network adapter | `node_core/network.py`, `NodeNetwork` | Running Kubo daemon and loopback RPC | `tests/test_network.py` (6 tests) | Implemented; direct peer and connect/ping operations are covered with controlled test doubles |
| Native authenticated P2P | `node_core/runtime.py` and `node_core/p2p/` services | `cryptography >=42.0.0`, Ed25519 identity, TLS, trust store, sockets and LAN discovery | `tests/test_native_p2p_runtime.py` (9 tests) plus dedicated P2P authentication, TLS, trust, discovery and message tests | Implemented components; WAN discovery needs configured rendezvous/bootstrap. Three-node P2P Contracts E2E remains disabled and unapproved |
| Local web service / GUI assets | `node_core/web_service.py`, `node_core/web_ui.py` | Python standard library; configured local bind | `tests/test_web_ui.py` (22 tests) | Existing web UI has its own tests; native desktop GUI now calls shared managers through `packaging/gui/services.py` |
| BIOS / terminal menus | `node_core/ui.py` and BIOS manager modules | Original runtime services above | BIOS and storage menu tests | Original terminal BIOS remains authoritative. GUI exposes diagnostics and terminal handoff; full native GUI migration of every BIOS submenu is pending |

## Application modules retained as pending

| Application | Source and tests | Additional dependencies / services | Status |
|---|---|---|---|
| HashPaper | `applications/hashpaper/`, six application test modules | OpenTimestamps CLI for timestamp operations; Kubo for IPFS publication; Node Core identity integration | **PENDING**. Source, docs and tests are retained. No GUI launch or approval claim |
| P2P Contracts | `applications/p2p_contracts/`, service, propagation, genesis and CLI tests plus multi-node plans | Shared Kubo PubSub, Node Core native P2P/identity, three independent nodes for distributed acceptance | **PENDING**. Source, docs and tests are retained. Three-node workflows remain disabled |

The canonical installer and updater must preserve these application directories. They must not create active launchers or report either application as approved. The desktop Applications panel reports the source/test paths and their presence while retaining the PENDING state.

## Dependency contract

The core runtime dependency manifest is `requirements.txt`:

- Python 3.10 or newer.
- `cryptography >=42.0.0`.

The installed application must use `$NODE_CORE_DATA_DIR/runtime/node-core-venv/bin/python`. The system package `python3-cryptography` is not an acceptable substitute unless its version meets the declared minimum. Ubuntu 24.04 in the observed CI runner provides version 41.0.7, which is why the desktop DEB does not depend on that system package; it depends on `python3-venv` and `python3-pip`, then invokes the canonical installer to populate and verify the private environment.

Infrastructure and desktop dependencies:

- Kubo v0.43.1, official GNU/Linux ARM64 archive plus SHA-512 verification; Termux uses the native Termux package and must not use a glibc archive.
- Tkinter / `python3-tk`.
- `curl` (or `wget` in the canonical installer), `tar`, `sha512sum` from coreutils and normal Linux process/filesystem tools.
- `xdg-utils` for opening managed directories from the desktop.
- `python3-venv` and `python3-pip` for the canonical private Python environment.

HashPaper's OpenTimestamps client is an application-specific dependency and is not part of the core `requirements.txt`. It must be installed and validated only when HashPaper is deliberately activated in a later phase.

## Validation gates

1. Run the full original terminal suite with the installed private interpreter.
2. Run installer/update preservation tests and verify pending application source remains present.
3. Verify Kubo binary execution, version, repository and local API on actual ARM64 LinDesk.
4. Exercise real add/retrieve/pin/unpin/publish against a disposable Kubo repository.
5. Exercise GUI create/list/read and publication operations against the same data directory and Kubo daemon as the terminal CLI.
6. Run HashPaper and P2P Contracts application acceptance suites separately before changing their state from PENDING.
7. Migrate the remaining BIOS menus into native GUI controls without replacing the original service implementations.

## Current proof boundary

The desktop CI validates syntax, imports, seven facade regression tests and the ARM64 DEB metadata/payload. The GNU/Linux terminal CI and Ubuntu installer E2E are separate gates. Neither an amd64 CI result nor a DEB architecture field proves execution on LinDesk ARM64. The target-device diagnostic report is required before certifying Kubo compatibility.
