"""Node Core OS command line entry point."""
import argparse
import json
import os
from pathlib import Path

APP_DIR=Path(os.environ.get("NODE_CORE_DATA_DIR",Path.home()/".local/share/node-core-os")).expanduser()

def main():
    parser=argparse.ArgumentParser(prog="node-core-os",description="Node Core OS local-first runtime")
    sub=parser.add_subparsers(dest="command")
    sub.add_parser("status",help="Show runtime and storage status")
    sub.add_parser("init",help="Create local directories without overwriting data")
    desktop=sub.add_parser("desktop",help="Launch local desktop interface")
    desktop.add_argument("--port",type=int,default=0,help="Local HTTP port (default: choose a free port)")
    desktop.add_argument("--no-browser",action="store_true",help="Do not open a browser automatically")
    args=parser.parse_args()
    if args.command=="status":
        print(json.dumps({"name":"Node Core OS","version":"1.6.1","data_dir":str(APP_DIR),"initialized":APP_DIR.is_dir()},indent=2));return 0
    if args.command=="init":
        for name in ("storage","config","registry","uploads"):(APP_DIR/name).mkdir(parents=True,exist_ok=True)
        print("Initialized local data directory:",APP_DIR);return 0
    if args.command=="desktop":
        from .desktop import main as desktop_main
        desktop_args=[]
        if args.port: desktop_args.extend(["--port",str(args.port)])
        if args.no_browser: desktop_args.append("--no-browser")
        desktop_main(desktop_args);return 0
    parser.print_help();return 0

if __name__=="__main__":raise SystemExit(main())
