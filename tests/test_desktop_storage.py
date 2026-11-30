"""Tests for desktop storage path confinement and data layout."""
import tempfile
import unittest
from pathlib import Path

# Importing desktop.py does not create a Tk window.
from node_core_os.desktop import safe_path


class DesktopStorageTests(unittest.TestCase):
    def test_accepts_child_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.assertEqual(safe_path(root, "notes.txt"), root / "notes.txt")

    def test_rejects_parent_traversal(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "storage"
            root.mkdir()
            with self.assertRaises(ValueError):
                safe_path(root, "../outside.txt")

    def test_rejects_absolute_path_outside_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "storage"
            root.mkdir()
            with self.assertRaises(ValueError):
                safe_path(root, "/tmp/outside.txt")


if __name__ == "__main__":
    unittest.main()
