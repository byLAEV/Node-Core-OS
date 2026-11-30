import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from node_core_os.config import NodeConfig
from node_core_os.storage import StorageManager


class ConfigTests(unittest.TestCase):
    def test_environment_data_root_and_persistence(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "node-data"
            with patch.dict(os.environ, {"NODE_CORE_DATA_DIR": str(root)}, clear=False):
                config = NodeConfig.load()
                self.assertEqual(config.data_dir, root)
                config.save()
                loaded = NodeConfig.load()
            self.assertEqual(loaded.local_storage_path, root / "storage")
            self.assertEqual(loaded.ipfs_repo_path, root / "ipfs")
            payload = json.loads((root / "config.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["data_dir"], str(root))

    def test_custom_config_path_is_supported(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config_file = root / "custom.json"
            config_file.write_text(json.dumps({
                "data_dir": str(root / "data"),
                "local_storage_path": str(root / "local"),
                "ipfs_repo_path": str(root / "repo"),
                "ipfs_executable": "ipfs-test",
            }), encoding="utf-8")
            with patch.dict(os.environ, {"NODE_CORE_CONFIG": str(config_file)}, clear=False):
                loaded = NodeConfig.load()
            self.assertEqual(loaded.ipfs_executable, "ipfs-test")
            self.assertEqual(loaded.ipfs_repo_path, root / "repo")


class StorageTests(unittest.TestCase):
    def test_write_read_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as directory:
            storage = StorageManager(Path(directory) / "storage")
            storage.initialize()
            target = storage.write_bytes("private/example.bin", b"first")
            self.assertEqual(storage.read_bytes("private/example.bin"), b"first")
            with self.assertRaises(FileExistsError):
                storage.write_bytes("private/example.bin", b"second")
            storage.write_bytes("private/example.bin", b"second", overwrite=True)
            self.assertEqual(target.read_bytes(), b"second")

    def test_rejects_absolute_and_parent_traversal(self):
        with tempfile.TemporaryDirectory() as directory:
            storage = StorageManager(Path(directory) / "storage")
            storage.initialize()
            with self.assertRaises(ValueError):
                storage.path("../outside.txt")
            with self.assertRaises(ValueError):
                storage.path(Path(directory) / "outside.txt")

    def test_rejects_symlink_escape(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            storage = StorageManager(root / "storage")
            storage.initialize()
            outside = root / "outside.txt"
            outside.write_text("protected", encoding="utf-8")
            link = storage.root / "outside-link"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks are unavailable on this platform")
            with self.assertRaisesRegex(ValueError, "symbolic links"):
                storage.read_bytes("outside-link")
            self.assertEqual(outside.read_text(encoding="utf-8"), "protected")


if __name__ == "__main__":
    unittest.main()
