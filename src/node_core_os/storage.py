"""Safe local storage rooted inside the Node Core OS data directory."""
from __future__ import annotations

from pathlib import Path


class StorageManager:
    def __init__(self, root: Path) -> None:
        self.root = Path(root).expanduser()

    def initialize(self) -> None:
        self.root.mkdir(parents=True, exist_ok=True)
        (self.root / "private").mkdir(exist_ok=True)
        (self.root / "shared").mkdir(exist_ok=True)

    def path(self, relative: str | Path) -> Path:
        candidate = Path(relative)
        if candidate.is_absolute():
            raise ValueError("Storage paths must be relative.")
        root = self.root.resolve()
        current = root
        for part in candidate.parts:
            current = current / part
            if current.is_symlink():
                raise ValueError("Storage paths must not traverse symbolic links.")
        target = (root / candidate).resolve()
        if target != root and root not in target.parents:
            raise ValueError("Storage path escapes the Node Core OS storage root.")
        return target

    def write_bytes(self, relative: str | Path, data: bytes, *, overwrite: bool = False) -> Path:
        target = self.path(relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        mode = "wb" if overwrite else "xb"
        with target.open(mode) as stream:
            stream.write(data)
        return target

    def read_bytes(self, relative: str | Path) -> bytes:
        return self.path(relative).read_bytes()

    def delete(self, relative: str | Path) -> None:
        target = self.path(relative)
        if target.is_dir():
            raise IsADirectoryError(str(relative))
        target.unlink()
