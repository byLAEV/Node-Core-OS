"""Kubo lifecycle and RPC integration, adapted from historial/node_core/ipfs.py."""
from dataclasses import dataclass
import json
import os
import ipaddress
from pathlib import Path
import shutil
import subprocess
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen


class KuboError(RuntimeError):
    pass


@dataclass
class KuboStatus:
    installed: bool
    initialized: bool
    running: bool
    peer_id: str | None = None
    version: str | None = None
    detail: str | None = None


@dataclass(frozen=True)
class AddedContent:
    cid: str
    name: str
    size: int


class KuboManager:
    """Unprivileged Kubo adapter using an isolated, explicitly configured repo."""
    def __init__(self, executable: str, repo_path: Path, api: str,
                 profile: str = "") -> None:
        self.executable = executable
        self.repo_path = Path(repo_path).expanduser()
        parsed_api = urlsplit(api)
        if parsed_api.scheme != "http" or not parsed_api.hostname or parsed_api.username or parsed_api.password:
            raise ValueError("Kubo API must be an HTTP loopback URL")
        try:
            loopback = parsed_api.hostname == "localhost" or ipaddress.ip_address(parsed_api.hostname).is_loopback
        except ValueError:
            loopback = False
        if not loopback:
            raise ValueError("Kubo administrative API must remain on localhost")
        self.api = api.rstrip("/")
        self.profile = profile
        self.pid_path = self.repo_path / "node-core.pid"
        self.log_path = self.repo_path / "node-core-daemon.log"

    def executable_path(self) -> str | None:
        return shutil.which(self.executable)

    def is_installed(self) -> bool:
        return self.executable_path() is not None

    def is_initialized(self) -> bool:
        return (self.repo_path / "config").is_file()

    def _environment(self) -> dict[str, str]:
        env = os.environ.copy()
        env["IPFS_PATH"] = str(self.repo_path)
        return env

    def _run(self, *args: str, timeout: float = 60.0) -> subprocess.CompletedProcess[str]:
        if timeout <= 0:
            raise ValueError("timeout must be positive")
        if not self.is_installed():
            raise KuboError(f"Kubo executable '{self.executable}' not found in PATH")
        try:
            return subprocess.run([self.executable, *args], env=self._environment(),
                                  text=True, capture_output=True, check=True, timeout=timeout)
        except subprocess.CalledProcessError as exc:
            raise KuboError((exc.stderr or exc.stdout or str(exc)).strip()) from exc
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise KuboError(f"Kubo command failed: {exc}") from exc

    def initialize(self) -> None:
        if self.is_initialized():
            return
        if self.repo_path.exists() and any(self.repo_path.iterdir()):
            raise KuboError(f"Refusing to initialize non-empty unrecognized repository: {self.repo_path}")
        self.repo_path.mkdir(parents=True, exist_ok=True)
        self._run("init")
        if self.profile:
            self._run("config", "profile", "apply", self.profile)

    def _rpc(self, endpoint: str, *, params=None, body=None,
             content_type=None, timeout: float = 10.0) -> bytes:
        query = urlencode(params or [], doseq=True)
        url = self.api + endpoint + (("?" + query) if query else "")
        headers = {"Content-Type": content_type} if content_type else {}
        try:
            with urlopen(Request(url, data=body, headers=headers, method="POST"), timeout=timeout) as response:
                return response.read()
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace").strip()
            raise KuboError(f"Kubo RPC {endpoint} ({exc.code}): {detail or exc.reason}") from exc
        except URLError as exc:
            raise KuboError(f"Kubo RPC {endpoint} unavailable: {exc.reason}") from exc

    def _rpc_json(self, endpoint: str, *, params=None, timeout: float = 10.0) -> dict:
        try:
            value = json.loads(self._rpc(endpoint, params=params, timeout=timeout).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise KuboError(f"Invalid Kubo JSON response: {exc}") from exc
        if not isinstance(value, dict):
            raise KuboError("Unexpected Kubo response")
        return value

    def status(self, timeout: float = 1.5) -> KuboStatus:
        installed, initialized = self.is_installed(), self.is_initialized()
        if not installed:
            return KuboStatus(False, initialized, False, detail="Kubo not found in PATH")
        if not initialized:
            return KuboStatus(True, False, False, detail="Repository not initialized")
        try:
            identity = self._rpc_json("/api/v0/id", timeout=timeout)
            version = self._rpc_json("/api/v0/version", timeout=timeout)
            return KuboStatus(True, True, True, identity.get("ID"), version.get("Version"))
        except KuboError as exc:
            return KuboStatus(True, True, False, detail=str(exc))

    def start(self, wait_seconds: float = 12.0) -> None:
        current = self.status()
        if current.running:
            return
        if not current.installed:
            raise KuboError("Install Kubo for this user before starting it")
        if not current.initialized:
            self.initialize()
        self.repo_path.mkdir(parents=True, exist_ok=True)
        command = [self.executable, "daemon"]
        try:
            help_result = subprocess.run([self.executable, "daemon", "--help"],
                env=self._environment(), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, timeout=5, check=False)
            if "--enable-pubsub-experiment" in (help_result.stdout or ""):
                command.append("--enable-pubsub-experiment")
        except (OSError, subprocess.TimeoutExpired):
            pass
        with self.log_path.open("ab") as log:
            process = subprocess.Popen(command, env=self._environment(), stdin=subprocess.DEVNULL,
                stdout=log, stderr=subprocess.STDOUT, close_fds=True, start_new_session=True)
        self.pid_path.write_text(str(process.pid) + "\n", encoding="utf-8")
        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            if self.status().running:
                return
            if process.poll() is not None:
                break
            time.sleep(0.25)
        self._clear_pid()
        raise KuboError(f"Daemon did not become ready. Inspect {self.log_path}")

    def stop(self) -> None:
        if not self.status().running:
            self._clear_pid()
            return
        self._rpc("/api/v0/shutdown", timeout=3)
        deadline = time.monotonic() + 8
        while time.monotonic() < deadline:
            if not self.status().running:
                self._clear_pid()
                return
            time.sleep(0.25)
        raise KuboError("Kubo did not stop after shutdown request")

    def add_file(self, path: Path, *, pin: bool = False) -> AddedContent:
        path = Path(path).expanduser()
        if not path.is_file():
            raise ValueError(f"File does not exist: {path}")
        boundary = "----NodeCore" + os.urandom(12).hex()
        prefix = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
                  f"filename=\"{path.name}\"\r\nContent-Type: application/octet-stream\r\n\r\n").encode()
        suffix = f"\r\n--{boundary}--\r\n".encode()
        data = self._rpc("/api/v0/add", params=[("pin", str(pin).lower()),
            ("cid-version", "1"), ("cid-base", "base32")],
            body=prefix + path.read_bytes() + suffix,
            content_type=f"multipart/form-data; boundary={boundary}", timeout=120)
        try:
            records = [json.loads(line) for line in data.decode().splitlines() if line.strip()]
            record = records[-1]
            return AddedContent(record["Hash"], record.get("Name", path.name),
                                int(record.get("Size", path.stat().st_size)))
        except (ValueError, KeyError, IndexError, UnicodeDecodeError) as exc:
            raise KuboError(f"Invalid response from Kubo add: {exc}") from exc

    @staticmethod
    def _validate_cid(cid: str) -> str:
        value = cid.strip()
        valid_v0 = value.startswith("Qm") and len(value) == 46 and all(c in "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz" for c in value)
        valid_v1 = value.startswith("b") and len(value) >= 10 and all(c in "abcdefghijklmnopqrstuvwxyz234567" for c in value)
        if not (valid_v0 or valid_v1):
            raise ValueError("Enter a valid CIDv0 or base32 CIDv1")
        return value

    def pin_add(self, cid: str) -> None:
        self._rpc("/api/v0/pin/add", params=[("arg", self._validate_cid(cid))], timeout=60)

    def pin_remove(self, cid: str) -> None:
        self._rpc("/api/v0/pin/rm", params=[("arg", self._validate_cid(cid))], timeout=60)

    def pin_list(self) -> dict:
        result = self._rpc_json("/api/v0/pin/ls", params=[("type", "all")], timeout=30)
        keys = result.get("Keys", {})
        return keys if isinstance(keys, dict) else {}

    def cat(self, cid: str, timeout: float = 120) -> bytes:
        return self._rpc("/api/v0/cat", params=[("arg", self._validate_cid(cid))], timeout=timeout)

    def _clear_pid(self) -> None:
        try:
            self.pid_path.unlink()
        except FileNotFoundError:
            pass
