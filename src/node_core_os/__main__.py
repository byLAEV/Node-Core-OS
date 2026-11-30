"""Command-line entry point for Node Core OS."""
import argparse
import json

from .config import NodeConfig
from .storage import StorageManager


def main() -> int:
    parser = argparse.ArgumentParser(prog="node-core-os", description="Node Core OS local-first runtime")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("status", help="Show runtime and storage locations")
    sub.add_parser("init", help="Create the local data directory")
    args = parser.parse_args()
    config = NodeConfig.load()

    if args.command == "status":
        print(json.dumps({
            "name": "Node Core OS",
            "version": "1.6.0",
            "data_dir": str(config.data_dir),
            "local_storage": str(config.local_storage_path),
            "ipfs_repo": str(config.ipfs_repo_path),
            "initialized": config.data_dir.is_dir() and config.local_storage_path.is_dir(),
            "ipfs": "optional external Kubo service; not configured",
        }, indent=2))
        return 0
    if args.command == "init":
        config.ensure_directories()
        StorageManager(config.local_storage_path).initialize()
        config.save()
        print(f"Initialized local data directory: {config.data_dir}")
        return 0
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
