"""Local desktop control surface for Node Core OS. No third-party web framework."""
import argparse
import json
import mimetypes
import os
import secrets
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from .kubo import KuboError, KuboManager

DATA_DIR = Path(os.environ.get("NODE_CORE_DATA_DIR", Path.home() / ".local/share/node-core-os")).expanduser()
CONFIG_FILE = DATA_DIR / "config.json"
DEFAULTS = {"data_dir": str(DATA_DIR), "local_storage_path": str(DATA_DIR / "storage"),
            "ipfs_repo_path": str(DATA_DIR / "ipfs"), "ipfs_api": "http://127.0.0.1:5001",
            "ipfs_executable": "ipfs", "ipfs_profile": "unixfs-v1-2025"}

def load_config():
    if not CONFIG_FILE.exists():
        return dict(DEFAULTS)
    data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return {**DEFAULTS, **data}

def save_registry(record):
    path = DATA_DIR / "registry" / "content.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    records = {}
    if path.exists():
        records = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(records, dict):
            raise ValueError("Content registry is not a JSON object")
    records[record["cid"]] = record
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(records, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)

def create_handler(token, manager):
    class Handler(BaseHTTPRequestHandler):
        server_version = "NodeCoreDesktop/1.6"
        def log_message(self, fmt, *args):
            print("[Node Core OS] " + (fmt % args))
        def send_json(self, status, value):
            body = json.dumps(value, ensure_ascii=False).encode()
            self.send_response(status); self.send_header("Content-Type","application/json; charset=utf-8")
            self.send_header("Cache-Control","no-store"); self.send_header("Content-Length",str(len(body)))
            self.end_headers(); self.wfile.write(body)
        def authorized(self):
            host = self.headers.get("Host","").split(":")[0].strip("[]")
            origin = self.headers.get("Origin")
            return self.client_address[0] in ("127.0.0.1","::1") and host in ("127.0.0.1","localhost","::1") and (origin is None or origin in (f"http://127.0.0.1:{self.server.server_port}", f"http://localhost:{self.server.server_port}"))
        def do_GET(self):
            if not self.authorized():
                self.send_json(403,{"error":"Loopback access only"}); return
            path=urlsplit(self.path).path
            if path=="/api/status":
                s=manager.status()
                self.send_json(200,{"application":"Node Core OS","version":"1.6.0","data_dir":str(DATA_DIR),
                    "kubo":{"installed":s.installed,"initialized":s.initialized,"running":s.running,
                    "peer_id":s.peer_id,"version":s.version,"detail":s.detail},
                    "api":manager.api,"repo_path":str(manager.repo_path)}); return
            if path=="/api/pins":
                try:self.send_json(200,{"pins":manager.pin_list()})
                except Exception as e:self.send_json(503,{"error":str(e)})
                return
            if path=="/api/registry":
                p=DATA_DIR/"registry/content.json"
                try: records=json.loads(p.read_text()) if p.exists() else {}
                except Exception as e:self.send_json(500,{"error":str(e)});return
                self.send_json(200,{"records":records});return
            if path=="/":
                target=Path(__file__).with_name("web")/"index.html"
            elif path in ("/app.js","/style.css"):
                target=Path(__file__).with_name("web")/path.lstrip("/")
            else:
                self.send_json(404,{"error":"Not found"});return
            try: body=target.read_bytes()
            except OSError:self.send_json(500,{"error":"Desktop assets are missing"});return
            self.send_response(200);self.send_header("Content-Type",mimetypes.guess_type(str(target))[0] or "text/html")
            self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
        def do_POST(self):
            if not self.authorized():
                self.send_json(403,{"error":"Loopback access only"});return
            if self.headers.get("X-Node-Core-Token") != token:
                self.send_json(403,{"error":"Invalid local session token"});return
            path=urlsplit(self.path).path
            try:
                if path=="/api/kubo/start":
                    manager.start(); self.send_json(200,{"ok":True,"status":manager.status().__dict__});return
                if path=="/api/kubo/stop":
                    manager.stop(); self.send_json(200,{"ok":True,"status":manager.status().__dict__});return
                if path=="/api/kubo/init":
                    if manager.is_initialized():
                        self.send_json(200,{"ok":True,"message":"Existing repository preserved"});return
                    manager.initialize();self.send_json(200,{"ok":True,"message":"Repository initialized"});return
                if path=="/api/files/add":
                    length=int(self.headers.get("Content-Length","0"))
                    if length<=0 or length>100*1024*1024: self.send_json(413,{"error":"Upload must be 1 byte to 100 MiB"});return
                    name=self.headers.get("X-File-Name","upload.bin")
                    import urllib.parse
                    name=Path(urllib.parse.unquote(name)).name
                    if not name or name in (".",".."): raise ValueError("Invalid filename")
                    incoming=self.rfile.read(length)
                    if len(incoming)!=length: raise ValueError("Incomplete upload")
                    temp=DATA_DIR/"uploads";temp.mkdir(parents=True,exist_ok=True)
                    source=temp/(secrets.token_hex(8)+"-"+name);source.write_bytes(incoming)
                    try: result=manager.add_file(source,pin=False)
                    finally: source.unlink(missing_ok=True)
                    record={"cid":result.cid,"name":result.name,"size":result.size,"pinned":False}
                    save_registry(record);self.send_json(201,record);return
                payload=json.loads(self.rfile.read(min(int(self.headers.get("Content-Length","0")),65536)) or b"{}")
                cid=str(payload.get("cid",""))
                if path=="/api/pins/add": manager.pin_add(cid)
                elif path=="/api/pins/remove": manager.pin_remove(cid)
                else:self.send_json(404,{"error":"Not found"});return
                self.send_json(200,{"ok":True,"cid":cid,"pinned":path.endswith("/add")})
            except (ValueError, KuboError, OSError, json.JSONDecodeError) as exc:
                self.send_json(400,{"error":str(exc)})
    return Handler

def main():
    if hasattr(os,"geteuid") and os.geteuid()==0:
        raise SystemExit("Run Node Core OS as a normal user, never with sudo.")
    parser=argparse.ArgumentParser(description="Node Core OS desktop")
    parser.add_argument("--port",type=int,default=0,help="Local webview port (default: random)")
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args()
    DATA_DIR.mkdir(parents=True,exist_ok=True)
    config=load_config()
    repo=Path(config["ipfs_repo_path"]).expanduser()
    manager=KuboManager(config["ipfs_executable"],repo,config["ipfs_api"],config["ipfs_profile"])
    token=secrets.token_urlsafe(32)
    class Server(ThreadingHTTPServer): daemon_threads=True
    server=Server(("127.0.0.1",args.port),create_handler(token,manager))
    server.token=token
    url=f"http://127.0.0.1:{server.server_port}/"
    print(f"Node Core OS desktop: {url}")
    print("Loopback only. Kubo RPC is not exposed to the browser or LAN.")
    if not args.no_browser: threading.Timer(0.5,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:print("\nClosing desktop interface.")
    finally:server.server_close()

if __name__=="__main__": main()
