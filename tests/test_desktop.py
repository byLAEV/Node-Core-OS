import ast
import unittest
from pathlib import Path


class DesktopContractTests(unittest.TestCase):
    def test_desktop_module_parses(self):
        source = Path("src/node_core_os/desktop.py").read_text(encoding="utf-8")
        ast.parse(source)

    def test_desktop_uses_runtime_cli_not_shell(self):
        source = Path("src/node_core_os/desktop.py").read_text(encoding="utf-8")
        self.assertIn('self._cli("status")', source)
        self.assertIn('self._cli("init")', source)
        self.assertNotIn("shell=True", source)

    def test_local_storage_operations_are_present_and_guarded(self):
        source = Path("src/node_core_os/desktop.py").read_text(encoding="utf-8")
        self.assertIn("def create_local_file", source)
        self.assertIn("def open_local_file", source)
        self.assertIn("def delete_local_file", source)
        self.assertIn('target.open("x"', source)
        self.assertIn("Symbolic links are not accepted", source)

    def test_kubo_operations_are_explicit_and_use_argument_lists(self):
        source = Path("src/node_core_os/desktop.py").read_text(encoding="utf-8")
        self.assertIn("def initialize_kubo", source)
        self.assertIn("[executable, \"init\"]", source)
        self.assertIn("[executable, \"add\", \"-Q\", str(path)]", source)
        self.assertIn("[executable, \"cat\", cid.strip()]", source)
        self.assertIn("[executable, \"pin\", action, cid.strip()]", source)
        self.assertIn("Publish to IPFS", source)
        self.assertIn("Refusing to overwrite", source)

    def test_legacy_modules_are_not_claimed_as_available(self):
        source = Path("src/node_core_os/desktop.py").read_text(encoding="utf-8")
        self.assertIn("have not yet", source)
        self.assertIn("No simulated success states", source)


if __name__ == "__main__":
    unittest.main()
