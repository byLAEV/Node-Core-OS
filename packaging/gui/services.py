"""Testable desktop facade over the original Node Core OS runtime services.

The facade never creates a second runtime or a parallel storage/content engine.
All operations delegate to the managers owned by the shared NodeRuntime.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


class DesktopServices:
    """Expose the original NodeRuntime services to the native desktop GUI."""

    APPLICATIONS = (
        {
            "id": "hashpaper",
            "name": "HashPaper",
            "state": "PENDING",
            "source_path": "applications/hashpaper",
            "tests_path": "applications/hashpaper/tests",
            "reason": "Suspended in the 1.5.6 release contract; included in desktop scope, not certified.",
        },
        {
            "id": "p2p_contracts",
            "name": "P2P Contracts",
            "state": "PENDING",
            "source_path": "applications/p2p_contracts",
            "tests_path": "applications/p2p_contracts/tests",
            "reason": "Suspended in the 1.5.6 release contract; included in desktop scope, not certified.",
        },
    )

    def __init__(self, runtime: Any) -> None:
        self.runtime = runtime

    def overview(self) -> dict[str, Any]:
        config = self.runtime.config
        kubo = self.runtime.kubo.status()
        return {
            "version": "1.5.6",
            "data_dir": str(config.data_dir),
            "config_path": str(config.config_path),
            "storage_path": str(config.local_storage_path),
            "kubo_repo": str(config.ipfs_repo_path),
            "kubo_installed": kubo.installed,
            "kubo_initialized": kubo.initialized,
            "kubo_running": kubo.running,
            "kubo_version": kubo.version,
            "kubo_peer_id": kubo.peer_id,
        }

    def storage_status(self) -> dict[str, Any]:
        storage = self.runtime.storage
        return {
            "root": str(storage.root),
            "private": str(storage.private_path),
            "private_exists": storage.private_path.is_dir(),
            "shared": str(storage.shared_path),
            "shared_exists": storage.shared_path.is_dir(),
        }

    @staticmethod
    def _storage_area(area: str) -> str:
        if area not in {"private", "shared"}:
            raise ValueError("Storage area must be 'private' or 'shared'.")
        return area

    def list_storage(self, area: str) -> list[dict[str, Any]]:
        area = self._storage_area(area)
        root = self.runtime.storage.private_path if area == "private" else self.runtime.storage.shared_path
        if not root.is_dir():
            return []
        result = []
        for item in sorted(root.iterdir(), key=lambda value: (not value.is_dir(), value.name.casefold())):
            result.append({
                "name": item.name,
                "kind": "directory" if item.is_dir() else "file",
                "size": item.stat().st_size if item.is_file() else None,
                "path": str(item),
            })
        return result

    def create_storage_text(self, area: str, filename: str, text: str) -> str:
        area = self._storage_area(area)
        name = filename.strip()
        if not name or name in {".", ".."} or Path(name).name != name or "/" in name or "\\" in name:
            raise ValueError("Filename must be a single safe path component.")
        if not name.lower().endswith(".txt"):
            name += ".txt"
        target = self.runtime.storage.path(f"{area}/{name}")
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("x", encoding="utf-8", newline="") as handle:
            handle.write(text)
        return str(target)

    def content_records(self) -> list[dict[str, Any]]:
        records = self.runtime.content.records()
        return [
            {
                "cid": item.cid,
                "name": item.name,
                "size": item.size,
                "created_at": item.created_at,
                "pinned": item.pinned,
                "published_at": item.published_at,
                "source_path": item.source_path,
            }
            for item in records
        ]

    def add_content(self, source: str | Path, *, pin: bool = False) -> dict[str, Any]:
        record = self.runtime.content.add(source, pin=pin)
        return {"cid": record.cid, "name": record.name, "size": record.size, "pinned": record.pinned}

    def publish_content(self, cid: str) -> dict[str, Any]:
        record = self.runtime.content.publish(cid)
        return {"cid": record.cid, "pinned": record.pinned, "published_at": record.published_at}

    def retrieve_content(self, cid: str, destination: str | Path) -> str:
        return str(self.runtime.content.retrieve(cid, destination))

    def pin_content(self, cid: str) -> None:
        self.runtime.content.pin(cid)

    def unpin_content(self, cid: str) -> None:
        self.runtime.content.unpin(cid)

    def share_content(self, cid: str) -> dict[str, str]:
        value = self.runtime.content.share(cid)
        return {
            "cid": value.cid,
            "ipfs_uri": value.ipfs_uri,
            "gateway_url": value.gateway_url,
            "path": value.path,
        }

    def create_evidence(self, text: str) -> dict[str, Any]:
        result = self.runtime.evidence.create_text(text)
        return {"path": result.path, "cid": result.content.cid, "pinned": result.content.pinned}

    def my_life_entries(self) -> list[dict[str, Any]]:
        return [
            {
                "entry_id": entry.entry_id,
                "title": entry.title,
                "text_path": entry.text_path,
                "created_at": entry.created_at,
                "cid": entry.cid,
                "pinned": entry.pinned,
            }
            for entry in self.runtime.my_life.list_entries()
        ]

    def create_my_life_entry(self, title: str, text: str) -> dict[str, Any]:
        entry = self.runtime.my_life.create_entry(title, text, add_to_ipfs=False)
        return {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "text_path": entry.text_path,
            "created_at": entry.created_at,
            "cid": entry.cid,
            "pinned": entry.pinned,
        }

    def publish_my_life_entry(self, entry_id: str) -> dict[str, Any]:
        entry = self.runtime.my_life.publish_entry(entry_id, pin=True)
        return {
            "entry_id": entry.entry_id,
            "title": entry.title,
            "cid": entry.cid,
            "pinned": entry.pinned,
        }

    def identity_summary(self) -> dict[str, Any]:
        profile = self.runtime.identity_profile.load()
        if profile is None:
            return {"exists": False, "identity_status": "not_created"}
        # Do not expose document number, birth date, nationality or other sensitive
        # profile fields in the overview panel.
        return {
            "exists": True,
            "identity_status": profile.get("identity_status", "declared"),
            "identity_id": profile.get("identity_id"),
            "full_name": profile.get("full_name"),
            "alias": profile.get("alias"),
            "node_id": profile.get("node_id"),
            "created_at": profile.get("created_at"),
            "updated_at": profile.get("updated_at"),
            "notice": "Declared profile; not civil-identity verification.",
        }

    def associate_identity_with_node(self) -> dict[str, Any]:
        node_id = self.runtime.network.identity().peer_id
        profile = self.runtime.identity_profile.associate_node(node_id)
        return {
            "identity_id": profile.get("identity_id"),
            "node_id": profile.get("node_id"),
            "identity_status": profile.get("identity_status", "declared"),
        }

    def network_status(self) -> dict[str, Any]:
        result = self.runtime.refresh_network_status()
        kubo = result.get("kubo")
        return {
            "kubo_running": bool(kubo and kubo.running),
            "kubo_peer_id": getattr(kubo, "peer_id", None),
            "kubo_version": getattr(kubo, "version", None),
            "kubo_connected_peers": list(result.get("kubo_connected_peers", [])),
            "native_p2p": result.get("native_p2p"),
            "errors": list(result.get("errors", [])),
        }

    def bios_status(self) -> dict[str, Any]:
        overview = self.overview()
        try:
            native_p2p = self.runtime.native_p2p_status()
        except Exception as exc:
            native_p2p = {"available": False, "error": str(exc)}
        return {
            "runtime": overview,
            "storage": self.storage_status(),
            "identity": self.identity_summary(),
            "native_p2p": native_p2p,
            "data_policy": "Local-first; IPFS publication requires an explicit operator action.",
        }

    def applications_status(self) -> list[dict[str, Any]]:
        app_root = Path(self.runtime.config.data_dir) / "app"
        result = []
        for item in self.APPLICATIONS:
            record: dict[str, Any] = dict(item)
            record["source_present"] = (app_root / record["source_path"]).is_dir()
            record["tests_present"] = (app_root / record["tests_path"]).is_dir()
            result.append(record)
        return result
