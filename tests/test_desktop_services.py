"""Tests for the desktop facade over the original NodeRuntime managers."""
import importlib.util
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from node_core.storage import StorageManager

MODULE_PATH = Path(__file__).resolve().parents[1] / "packaging" / "gui" / "services.py"
SPEC = importlib.util.spec_from_file_location("node_core_desktop_services", MODULE_PATH)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
DesktopServices = MODULE.DesktopServices


class FakeContent:
    def __init__(self):
        self.rows = []

    def records(self):
        return list(self.rows)

    def add(self, source, pin=False):
        path = Path(source)
        record = SimpleNamespace(cid="bafybeitestcid", name=path.name,
            size=path.stat().st_size, pinned=pin, created_at="2026-01-01T00:00:00Z",
            published_at=None, source_path=str(path))
        self.rows.append(record)
        return record

    def publish(self, cid):
        return SimpleNamespace(cid=cid, pinned=True, published_at="2026-01-01T00:00:00Z")

    def retrieve(self, cid, destination):
        Path(destination).write_bytes(b"retrieved")
        return Path(destination)

    def pin(self, cid): pass
    def unpin(self, cid): pass
    def share(self, cid):
        return SimpleNamespace(cid=cid, ipfs_uri=f"ipfs://{cid}",
            gateway_url=f"http://127.0.0.1:8080/ipfs/{cid}", path=f"/ipfs/{cid}")


class DesktopServicesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        storage = StorageManager(self.root / "storage")
        storage.initialize()
        self.runtime = SimpleNamespace(
            config=SimpleNamespace(data_dir=self.root, config_path=self.root / "config.json",
                local_storage_path=storage.root, ipfs_repo_path=self.root / "ipfs",
                ipfs_api="http://127.0.0.1:5001", ipfs_gateway="http://127.0.0.1:8080"),
            storage=storage, content=FakeContent(),
            identity_profile=SimpleNamespace(load=lambda: None),
            network=SimpleNamespace(identity=lambda: SimpleNamespace(peer_id="peer-test")),
            kubo=SimpleNamespace(status=lambda: SimpleNamespace(installed=True, initialized=True,
                running=False, version="0.43.1", peer_id=None)),
            evidence=SimpleNamespace(create_text=lambda text: SimpleNamespace(
                path=str(self.root / "evidence.txt"),
                content=SimpleNamespace(cid="bafybeievidence", pinned=True))),
            my_life=SimpleNamespace(list_entries=lambda: [], create_entry=lambda title, text,
                add_to_ipfs=False: SimpleNamespace(entry_id="entry-1", title=title,
                    text_path="entry.md", created_at="2026-01-01T00:00:00Z", cid=None, pinned=False),
                publish_entry=lambda entry_id, pin=True: SimpleNamespace(entry_id=entry_id,
                    title="Entry", cid="bafybeientry", pinned=True)),
            refresh_network_status=lambda: {"kubo": SimpleNamespace(running=False, version="0.43.1",
                peer_id=None), "kubo_connected_peers": [], "native_p2p": {}, "errors": []},
            native_p2p_status=lambda: {"discovery_running": False})
        self.service = DesktopServices(self.runtime)

    def tearDown(self):
        self.temp.cleanup()

    def test_storage_file_is_created_under_managed_area(self):
        result = self.service.create_storage_text("private", "note", "hello")
        self.assertEqual(Path(result).read_text(), "hello")

    def test_storage_rejects_path_traversal(self):
        with self.assertRaises(ValueError):
            self.service.create_storage_text("private", "../outside", "bad")

    def test_content_add_uses_shared_manager(self):
        source = self.root / "sample.txt"
        source.write_text("sample")
        result = self.service.add_content(source, pin=True)
        self.assertEqual(result["cid"], "bafybeitestcid")
        self.assertTrue(result["pinned"])

    def test_content_retrieve_delegates_to_manager(self):
        target = self.root / "received.txt"
        result = self.service.retrieve_content("bafybeitestcid", target)
        self.assertEqual(Path(result).read_bytes(), b"retrieved")

    def test_identity_association_uses_runtime_peer_id(self):
        self.runtime.identity_profile.associate_node = lambda node_id: {
            "identity_id": "identity-1", "node_id": node_id, "identity_status": "declared"}
        result = self.service.associate_identity_with_node()
        self.assertEqual(result["node_id"], "peer-test")

    def test_installer_preserves_pending_application_sources(self):
        root = Path(__file__).resolve().parents[1]
        for relative in ("applications/hashpaper", "applications/p2p_contracts"):
            self.assertTrue((root / relative).is_dir())
        for relative in ("installer/install.sh", "installer/update.sh"):
            script = (root / relative).read_text(encoding="utf-8")
            self.assertNotIn('rm -rf "$NODE_CORE_DATA_DIR/app/applications/hashpaper"', script)
            self.assertNotIn('rm -rf "$NODE_CORE_APP_DIR/applications/hashpaper"', script)
            self.assertIn("PENDING", script)

    def test_suspended_apps_are_pending_and_report_source_test_presence(self):
        for module in ("hashpaper", "p2p_contracts"):
            (self.root / "app" / "applications" / module / "tests").mkdir(parents=True)
        result = self.service.applications_status()
        self.assertEqual([x["state"] for x in result], ["PENDING", "PENDING"])
        self.assertTrue(all(x["source_present"] for x in result))
        self.assertTrue(all(x["tests_present"] for x in result))


if __name__ == "__main__":
    unittest.main()
