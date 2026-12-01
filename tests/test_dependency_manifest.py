import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class DependencyManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((ROOT / "packaging/debian/dependency-manifest.json").read_text())
        cls.control = (ROOT / "packaging/debian/control").read_text()
        cls.installer = (ROOT / "packaging/debian/install-kubo.sh").read_text()

    def test_manifest_targets_arm64_and_active_release(self):
        self.assertEqual(self.manifest["product"]["target"], "debian-linux-arm64")
        kubo = self.manifest["active_runtime"]["kubo"]
        self.assertEqual(kubo["version"], "0.43.2")
        self.assertEqual(kubo["architecture"], "linux-arm64")

    def test_kubo_pin_and_checksum_match_installer(self):
        kubo = self.manifest["active_runtime"]["kubo"]
        self.assertIn(f'KUBO_VERSION="{kubo["version"]}"', self.installer)
        self.assertIn(f'KUBO_SHA256="{kubo["sha256"]}"', self.installer)
        self.assertRegex(kubo["sha256"], r"^[0-9a-f]{64}$")

    def test_control_declares_all_installer_runtime_tools(self):
        depends = re.search(r"^Depends:\s*(.+)$", self.control, re.M).group(1)
        for package in ("python3", "ca-certificates", "curl", "tar", "coreutils", "grep"):
            self.assertIn(package, depends)
        self.assertIn("Architecture: arm64", self.control)

    def test_active_runtime_does_not_claim_historical_python_packages(self):
        self.assertEqual(self.manifest["active_runtime"]["python_modules"]["third_party"], [])
        self.assertEqual(
            self.manifest["archived_1_5_6"]["core_python_dependencies"][0]["name"],
            "cryptography",
        )


if __name__ == "__main__":
    unittest.main()
