"""Local desktop control surface for Node Core OS. No third-party web framework."""
import argparse, json, mimetypes, os, secrets, threading, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, unquote, parse_qs
from .kubo import KuboError, KuboManager

DATA_DIR=Path(os.environ.get("NODE_CORE_DATA_DIR",Path.home()/".local/share/node-core-os")).expanduser()
CONFIG_FILE=DATA_DIR/"config.json"
DEFAULTS={"data_dir":str(DATA_DIR),"local_storage_path":str(DATA_DIR/"storage"),"ipfs_repo_path":str(DATA_DIR/"ipfs"),"ipfs_api":"http://127.0.0.1:5001","ipfs_executable":"/usr/lib/node-core-os/bin/ipfs","ipfs_profile":""}

def load_config():
    config = {**DEFAULTS, **(json.loads(CONFIG_FILE.read_text()) if CONFIG_FILE.exists() else {})}
    managed_binary = Path("/usr/lib/node-core-os/bin/ipfs")
    # Upgrade legacy configs that stored only the PATH name "ipfs".
    if config.get("ipfs_executable") == "ipfs" and managed_binary.is_file():
        config["ipfs_executable"] = str(managed_binary)
    return config

def save_registry(record):
    path=DATA_DIR/"registry/content.json";path.parent.mkdir(parents=True,exist_ok=True)
    records=json.loads(path.read_text()) if path.exists() else {}
    if not isinstance(records,dict):raise ValueError("Invalid content registry")
    records[record["cid"]]=record;tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(records,indent=2,sort_keys=True)+"\n");tmp.replace(path)

def create_handler(token,manager):
    class Handler(BaseHTTPRequestHandler):
        server_version="NodeCoreDesktop/1.6.2"
        def log_message(self,fmt,*args):print("[Node Core OS] "+(fmt%args))
        def send_json(self,status,value):
            body=json.dumps(value,ensure_ascii=False).encode();self.send_response(status)
            self.send_header("Content-Type","application/json; charset=utf-8");self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body)
        def authorized(self):
            host=self.headers.get("Host","").split(":")[0].strip("[]");origin=self.headers.get("Origin")
            return self.client_address[0] in ("127.0.0.1","::1") and host in ("127.0.0.1","localhost","::1") and (origin is None or origin in (f"http://127.0.0.1:{self.server.server_port}",f"http://localhost:{self.server.server_port}"))
        def do_GET(self):
            if not self.authorized():self.send_json(403,{"error":"Loopback only"});return
            path=urlsplit(self.path).path
            if path=="/api/session":self.send_json(200,{"token":token});return
            if path=="/api/status":
                s=manager.status();self.send_json(200,{"application":"Node Core OS","version":"1.6.2","data_dir":str(DATA_DIR),"kubo":s.__dict__,"api":manager.api,"repo_path":str(manager.repo_path)});return
            if path=="/api/pins":
                try:self.send_json(200,{"pins":manager.pin_list()})
                except Exception as e:self.send_json(503,{"error":str(e)})
                return
            if path=="/api/files/get":
                cid=parse_qs(urlsplit(self.path).query).get("cid",[""])[0]
                try:
                    payload=manager.cat(cid)
                    self.send_response(200)
                    self.send_header("Content-Type","application/octet-stream")
                    self.send_header("Content-Disposition", "attachment; filename=node-core-content.bin")
                    self.send_header("Content-Length",str(len(payload)))
                    self.send_header("Cache-Control","no-store")
                    self.end_headers()
                    self.wfile.write(payload)
                except (ValueError,KuboError,OSError) as exc:
                    self.send_json(400,{"error":str(exc)})
                return
            if path=="/api/registry":
                p=DATA_DIR/"registry/content.json"
                try:records=json.loads(p.read_text()) if p.exists() else {}
                except Exception as e:self.send_json(500,{"error":str(e)});return
                self.send_json(200,{"records":records});return
            assets=Path(__file__).with_name("web")
            target=assets/"index.html" if path=="/" else assets/path.lstrip("/") if path in ("/app.js","/style.css") else None
            if target is None:self.send_json(404,{"error":"Not found"});return
            try:body=target.read_bytes()
            except OSError:self.send_json(500,{"error":"Desktop assets missing"});return
            self.send_response(200);self.send_header("Content-Type",mimetypes.guess_type(str(target))[0] or "text/html")
            self.send_header("Content-Length",str(len(body)));self.send_header("Cache-Control","no-store");self.end_headers();self.wfile.write(body)
        def do_POST(self):
            if not self.authorized():self.send_json(403,{"error":"Loopback only"});return
            if self.headers.get("X-Node-Core-Token")!=token:self.send_json(403,{"error":"Invalid session token"});return
            path=urlsplit(self.path).path
            try:
                if path=="/api/kubo/start":manager.start();self.send_json(200,{"ok":True,"status":manager.status().__dict__});return
                if path=="/api/kubo/stop":manager.stop();self.send_json(200,{"ok":True,"status":manager.status().__dict__});return
                if path=="/api/kubo/init":
                    if manager.is_initialized():self.send_json(200,{"ok":True,"message":"Existing repository preserved"});return
                    manager.initialize();self.send_json(200,{"ok":True,"message":"Initialized"});return
                if path=="/api/files/add":
                    length=int(self.headers.get("Content-Length","0"))
                    if not 0<length<=100*1024*1024:self.send_json(413,{"error":"File size must be 1 byte to 100 MiB"});return
                    name=Path(unquote(self.headers.get("X-File-Name","upload.bin"))).name
                    if name in ("",".",".."):raise ValueError("Invalid filename")
                    data=self.rfile.read(length)
                    if len(data)!=length:raise ValueError("Incomplete upload")
                    folder=DATA_DIR/"uploads";folder.mkdir(parents=True,exist_ok=True);source=folder/(secrets.token_hex(8)+"-"+name);source.write_bytes(data)
                    try:result=manager.add_file(source,pin=False)
                    finally:source.unlink(missing_ok=True)
                    record={"cid":result.cid,"name":result.name,"size":result.size,"pinned":False};save_registry(record);self.send_json(201,record);return
                payload=json.loads(self.rfile.read(min(int(self.headers.get("Content-Length","0")),65536)) or b"{}");cid=str(payload.get("cid",""))
                if path=="/api/pins/add":manager.pin_add(cid)
                elif path=="/api/pins/remove":manager.pin_remove(cid)
                else:self.send_json(404,{"error":"Not found"});return
                self.send_json(200,{"ok":True,"cid":cid,"pinned":path.endswith("/add")})
            except (ValueError,KuboError,OSError,json.JSONDecodeError) as exc:self.send_json(400,{"error":str(exc)})
    return Handler

def main(argv=None):
    if hasattr(os,"geteuid") and os.geteuid()==0:raise SystemExit("Run as normal user; sudo/root is not supported.")
    parser=argparse.ArgumentParser(description="Node Core OS desktop");parser.add_argument("--port",type=int,default=0);parser.add_argument("--no-browser",action="store_true");args=parser.parse_args(argv)
    DATA_DIR.mkdir(parents=True,exist_ok=True);c=load_config()
    manager=KuboManager(c["ipfs_executable"],Path(c["ipfs_repo_path"]).expanduser(),c["ipfs_api"],c["ipfs_profile"])
    token=secrets.token_urlsafe(32)
    class Server(ThreadingHTTPServer):daemon_threads=True
    server=Server(("127.0.0.1",args.port),create_handler(token,manager));url=f"http://127.0.0.1:{server.server_port}/"
    print("Node Core OS desktop:",url);print("Loopback only; Kubo RPC is not exposed to the browser or LAN.")
    if not args.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:print("\nClosing Node Core OS.")
    finally:server.server_close()

if __name__=="__main__":main()
