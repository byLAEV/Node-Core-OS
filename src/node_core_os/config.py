"""Persistent local-first Node Core OS configuration."""
from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path


DEFAULT_DATA_DIR = Path.home() / ".local" / "share" / "node-core-os"


@dataclass(frozen=True)
class NodeConfig:
    data_dir: Path = DEFAULT_DATA_DIR
    local_storage_path: Path = DEFAULT_DATA_DIR / "storage"
    ipfs_repo_path: Path = DEFAULT_DATA_DIR / "ipfs"
    ipfs_executable: str = "ipfs"
    ipfs_api: str = "http://127.0.0.1:5001"
    ipfs_gateway: str = "http://127.0.0.1:8080"

    @property
    def config_path(self) -> Path:
        override = os.environ.get("NODE_CORE_CONFIG")
        return Path(override).expanduser() if override else self.data_dir / "config.json"

    @classmethod
    def load(cls) -> "NodeConfig":
        env_root = Path(os.environ.get("NODE_CORE_DATA_DIR", str(DEFAULT_DATA_DIR))).expanduser()
        env_config = os.environ.get("NODE_CORE_CONFIG")
        config_path = Path(env_config).expanduser() if env_config else env_root / "config.json"
        defaults = cls(data_dir=env_root, local_storage_path=env_root / "storage",
                       ipfs_repo_path=env_root / "ipfs")
        if not config_path.is_file():
            return defaults
        data = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError(f"Invalid Node Core OS configuration: {config_path}")
        return cls(
            data_dir=Path(data.get("data_dir", defaults.data_dir)).expanduser(),
            local_storage_path=Path(data.get("local_storage_path", defaults.local_storage_path)).expanduser(),
            ipfs_repo_path=Path(data.get("ipfs_repo_path", defaults.ipfs_repo_path)).expanduser(),
            ipfs_executable=str(data.get("ipfs_executable", defaults.ipfs_executable)),
            ipfs_api=str(data.get("ipfs_api", defaults.ipfs_api)),
            ipfs_gateway=str(data.get("ipfs_gateway", defaults.ipfs_gateway)),
        )

    def ensure_directories(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.local_storage_path.mkdir(parents=True, exist_ok=True)
        self.ipfs_repo_path.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "config").mkdir(parents=True, exist_ok=True)

    def save(self) -> None:
        self.ensure_directories()
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        payload = {key: str(value) if isinstance(value, Path) else value
                   for key, value in asdict(self).items()}
        temporary = self.config_path.with_suffix(".json.tmp")
        temporary.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
        temporary.replace(self.config_path)
