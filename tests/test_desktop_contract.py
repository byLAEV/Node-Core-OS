"""Contract tests for the desktop shell and official BIOS menu coverage."""
from __future__ import annotations

import ast
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def test_desktop_module_is_syntactically_valid():
    source = (ROOT / "node_core" / "desktop.py").read_text(encoding="utf-8")
    ast.parse(source)


def test_official_bios_declares_exactly_thirteen_sections():
    source = (ROOT / "node_core" / "bios.py").read_text(encoding="utf-8")
    tree = ast.parse(source)
    bios = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "BIOSMenu")
    run = next(n for n in bios.body if isinstance(n, ast.FunctionDef) and n.name == "run")
    actions = next(
        n.value for n in ast.walk(run)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "actions" for t in n.targets)
    )
    assert isinstance(actions, ast.Dict)
    assert [key.value for key in actions.keys] == [str(i) for i in range(1, 14)]


def test_desktop_has_explicit_user_only_guard():
    source = (ROOT / "node_core" / "desktop.py").read_text(encoding="utf-8")
    assert "os.geteuid()" in source
    assert "Node Core OS GUI is user-only" in source


def test_desktop_does_not_attempt_privileged_installation():
    source = (ROOT / "node_core" / "desktop.py").read_text(encoding="utf-8")
    forbidden = ("sudo ", "apt-get ", "dpkg -i", "pkexec ", "os.setuid")
    assert not any(token in source for token in forbidden)


@pytest.mark.parametrize("module", [
    "node_core.runtime", "node_core.bios", "node_core.ui",
    "node_core.ipfs", "node_core.content", "node_core.storage",
    "node_core.github_binding", "node_core.github_app_auth",
    "node_core.identity.github_pool", "node_core.web_service",
    "node_core.network_diagnostics", "node_core.updates",
])
def test_official_runtime_modules_import(module):
    __import__(module)
