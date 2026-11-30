"""Native Tk desktop interface for the Node Core OS 1.6 runtime.

The GUI is an adapter: it invokes the installed Node Core OS CLI and never
reimplements storage or identity logic. Unsupported legacy modules are shown
as unavailable rather than represented by placeholder actions.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog, ttk

from .config import NodeConfig

CONFIG = NodeConfig.load()
APP_DIR = CONFIG.data_dir


class NodeCoreDesktop(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Node Core OS")
        self.geometry("1040x700")
        self.minsize(760, 520)
        self.configure(bg="#101419")
        self._kubo_process: subprocess.Popen[str] | None = None
        self._build()
        self.refresh_status()

    def _build(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#101419")
        style.configure("TLabel", background="#101419", foreground="#e8eef4")
        style.configure("Title.TLabel", font=("TkDefaultFont", 20, "bold"),
                        foreground="#8dceff")
        style.configure("TButton", padding=8)
        style.configure("TNotebook", background="#101419", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8))
        header = ttk.Frame(self, padding=18)
        header.pack(fill="x")
        ttk.Label(header, text="NODE CORE OS", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Local-first runtime · Desktop interface · byLAEV").pack(anchor="w")
        self.status_var = tk.StringVar(value="Checking runtime…")
        ttk.Label(self, textvariable=self.status_var, padding=(18, 6)).pack(fill="x")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=12)
        self.dashboard = ttk.Frame(self.tabs, padding=16)
        self.storage = ttk.Frame(self.tabs, padding=16)
        self.kubo = ttk.Frame(self.tabs, padding=16)
        self.network = ttk.Frame(self.tabs, padding=16)
        self.bios = ttk.Frame(self.tabs, padding=16)
        for frame, label in ((self.dashboard, "Dashboard"), (self.storage, "Local storage"),
                             (self.kubo, "Kubo / IPFS"), (self.network, "Network"),
                             (self.bios, "BIOS / Modules")):
            self.tabs.add(frame, text=label)
        self._build_dashboard()
        self._build_storage()
        self._build_kubo()
        self._build_network()
        self._build_bios()

    def _build_dashboard(self) -> None:
        ttk.Label(self.dashboard, text="Runtime overview", style="Title.TLabel").pack(anchor="w")
        self.dashboard_text = tk.Text(self.dashboard, height=18, wrap="word",
                                      bg="#0d1217", fg="#dbe7f0", relief="flat")
        self.dashboard_text.pack(fill="both", expand=True, pady=12)
        buttons = ttk.Frame(self.dashboard)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Refresh status", command=self.refresh_status).pack(side="left")
        ttk.Button(buttons, text="Initialize local data", command=self.initialize).pack(side="left", padx=8)

    def _build_storage(self) -> None:
        ttk.Label(self.storage, text="Local storage", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.storage, text=f"Data root: {APP_DIR}").pack(anchor="w", pady=8)
        self.storage_text = tk.Text(self.storage, height=18, wrap="word",
                                    bg="#0d1217", fg="#dbe7f0", relief="flat")
        self.storage_text.pack(fill="both", expand=True, pady=8)
        actions = ttk.Frame(self.storage)
        actions.pack(fill="x")
        ttk.Button(actions, text="Refresh", command=self.refresh_storage).pack(side="left")
        ttk.Button(actions, text="Create text file", command=self.create_local_file).pack(side="left", padx=6)
        ttk.Button(actions, text="Open file", command=self.open_local_file).pack(side="left", padx=6)
        ttk.Button(actions, text="Delete file", command=self.delete_local_file).pack(side="left", padx=6)

    def _build_kubo(self) -> None:
        ttk.Label(self.kubo, text="Kubo / IPFS", style="Title.TLabel").pack(anchor="w")
        self.kubo_status = tk.StringVar(value="Not checked")
        ttk.Label(self.kubo, textvariable=self.kubo_status).pack(anchor="w", pady=8)
        self.kubo_output = tk.Text(self.kubo, height=16, wrap="word",
                                   bg="#0d1217", fg="#dbe7f0", relief="flat")
        self.kubo_output.pack(fill="both", expand=True, pady=8)
        buttons = ttk.Frame(self.kubo)
        buttons.pack(fill="x")
        ttk.Button(buttons, text="Check Kubo", command=self.check_kubo).pack(side="left")
        ttk.Button(buttons, text="Initialize repository", command=self.initialize_kubo).pack(side="left", padx=8)
        ttk.Button(buttons, text="Start daemon", command=self.start_kubo).pack(side="left")
        ttk.Button(buttons, text="Stop daemon", command=self.stop_kubo).pack(side="left", padx=8)
        ttk.Label(self.kubo, text="Kubo is optional. Publishing a file is an explicit operation and requires confirmation.",
                  wraplength=850).pack(anchor="w", pady=10)
        content_actions = ttk.Frame(self.kubo)
        content_actions.pack(fill="x")
        ttk.Button(content_actions, text="Add local file to IPFS", command=self.add_to_ipfs).pack(side="left")
        ttk.Button(content_actions, text="Retrieve CID", command=self.retrieve_from_ipfs).pack(side="left", padx=8)
        ttk.Button(content_actions, text="Pin CID", command=lambda: self.change_pin(True)).pack(side="left")
        ttk.Button(content_actions, text="Unpin CID", command=lambda: self.change_pin(False)).pack(side="left", padx=8)

    def _build_network(self) -> None:
        ttk.Label(self.network, text="Network diagnostics", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.network, text="Read-only checks of local interfaces, DNS and outbound HTTPS.").pack(anchor="w", pady=8)
        self.network_text = tk.Text(self.network, height=20, wrap="word",
                                    bg="#0d1217", fg="#dbe7f0", relief="flat")
        self.network_text.pack(fill="both", expand=True, pady=8)
        ttk.Button(self.network, text="Run diagnostics",
                   command=self.run_network_diagnostics).pack(anchor="w")

    def _build_bios(self) -> None:
        ttk.Label(self.bios, text="BIOS and legacy modules", style="Title.TLabel").pack(anchor="w")
        ttk.Label(self.bios, text=(
            "The current 1.6.0 main branch is a clean runtime baseline. "
            "The historical 1.5.5/1.5.6 BIOS modules are archived and have not yet "
            "been ported into the current runtime. They are intentionally not exposed "
            "as active controls until their implementations and tests are migrated."
        ), wraplength=900).pack(anchor="w", pady=10)
        self.bios_text = tk.Text(self.bios, height=16, wrap="word",
                                 bg="#0d1217", fg="#dbe7f0", relief="flat")
        self.bios_text.pack(fill="both", expand=True)
        self.bios_text.insert("end",
            "Migration status\n\n"
            "Available in 1.6.0: runtime status, local data initialization.\n"
            "Pending verified port: BIOS menu, service manager, identity, peer trust, "
            "GitHub binding/pool, lifecycle manager, updates, full Kubo integration, "
            "distributed storage workflows.\n\n"
            "No simulated success states are displayed."
        )
        self.bios_text.configure(state="disabled")



    def _storage_root(self):
        root = APP_DIR / "storage"
        root.mkdir(parents=True, exist_ok=True)
        return root.resolve()

    def _safe_storage_file(self, value):
        root = self._storage_root()
        path = Path(value)
        if path.is_symlink():
            raise ValueError("Symbolic links are not accepted.")
        resolved = path.resolve()
        if root not in resolved.parents or not resolved.is_file():
            raise ValueError("Select a regular file inside Node Core OS local storage.")
        return resolved

    def create_local_file(self):
        name = simpledialog.askstring("Create local file", "File name:", parent=self)
        if not name:
            return
        if Path(name).name != name or name in {".", ".."}:
            messagebox.showerror("Invalid name", "Use a simple file name.")
            return
        target = self._storage_root() / name
        try:
            with target.open("x", encoding="utf-8"):
                pass
            self.refresh_storage()
        except FileExistsError:
            messagebox.showerror("Local storage", "File already exists; no overwrite performed.")
        except OSError as exc:
            messagebox.showerror("Local storage", str(exc))

    def open_local_file(self):
        selected = filedialog.askopenfilename(initialdir=self._storage_root())
        if not selected:
            return
        try:
            path = self._safe_storage_file(selected)
            self._set_text(self.storage_text, "File: " + str(path) + "\\n\\n" + path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, ValueError) as exc:
            messagebox.showerror("Local storage", str(exc))

    def delete_local_file(self):
        selected = filedialog.askopenfilename(initialdir=self._storage_root())
        if not selected:
            return
        try:
            path = self._safe_storage_file(selected)
            if messagebox.askyesno("Delete local file", "Permanently delete " + str(path) + "?"):
                path.unlink()
                self.refresh_storage()
        except (OSError, ValueError) as exc:
            messagebox.showerror("Local storage", str(exc))

    def _cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        executable = shutil.which("node-core-os")
        if executable:
            command = [executable, *args]
        else:
            command = [shutil.which("python3") or "python3", "-m", "node_core_os", *args]
            source = Path(__file__).resolve().parents[1]
            env = {**os.environ, "PYTHONPATH": str(source) + os.pathsep + os.environ.get("PYTHONPATH", "")}
            return subprocess.run(command, capture_output=True, text=True, timeout=20, env=env, check=False)
        return subprocess.run(command, capture_output=True, text=True, timeout=20, check=False)

    def _set_text(self, widget: tk.Text, value: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("end", value)
        widget.configure(state="disabled")

    def refresh_status(self) -> None:
        def work() -> None:
            try:
                result = self._cli("status")
                if result.returncode:
                    raise RuntimeError(result.stderr or result.stdout)
                payload = json.loads(result.stdout)
                output = json.dumps(payload, indent=2, ensure_ascii=False)
                state = "Runtime available · " + str(payload.get("version", "version unknown"))
            except Exception as exc:
                output, state = f"Status check failed: {exc}", "Runtime status unavailable"
            self.after(0, lambda: (self.status_var.set(state), self._set_text(self.dashboard_text, output),
                                   self.refresh_storage()))
        threading.Thread(target=work, daemon=True).start()

    def initialize(self) -> None:
        if not messagebox.askyesno("Initialize Node Core OS",
                                   f"Create the local data directories under {APP_DIR}?"):
            return
        def work() -> None:
            try:
                result = self._cli("init")
                output = result.stdout if result.returncode == 0 else (result.stderr or result.stdout)
                ok = result.returncode == 0
            except Exception as exc:
                output, ok = str(exc), False
            self.after(0, lambda: (messagebox.showinfo("Node Core OS", output) if ok
                                   else messagebox.showerror("Node Core OS", output),
                                   self.refresh_status()))
        threading.Thread(target=work, daemon=True).start()

    def refresh_storage(self) -> None:
        if not hasattr(self, "storage_text"):
            return
        lines = [f"Root: {APP_DIR}", f"Initialized: {APP_DIR.is_dir()}"]
        if APP_DIR.is_dir():
            for child in sorted(APP_DIR.iterdir(), key=lambda p: p.name.lower()):
                kind = "directory" if child.is_dir() else "file"
                lines.append(f"{kind:10} {child.name}")
        else:
            lines.append("Not initialized. Use Dashboard → Initialize local data.")
        self._set_text(self.storage_text, "\n".join(lines))


    def _kubo_executable(self) -> str | None:
        return shutil.which(CONFIG.ipfs_executable)

    @staticmethod
    def _kubo_environment() -> dict[str, str]:
        environment = os.environ.copy()
        environment["IPFS_PATH"] = str(CONFIG.ipfs_repo_path)
        return environment

    @staticmethod
    def _valid_cid(cid: str) -> bool:
        import re
        return bool(re.fullmatch(r"(?:Qm[1-9A-HJ-NP-Za-km-z]{44}|b[a-z2-7]{20,})", cid.strip()))

    def add_to_ipfs(self) -> None:
        executable = self._kubo_executable()
        if not executable:
            messagebox.showerror("Kubo", "Kubo CLI not found.")
            return
        selected = filedialog.askopenfilename(initialdir=self._storage_root(), title="Select file to publish")
        if not selected:
            return
        try:
            path = self._safe_storage_file(selected)
        except (OSError, ValueError) as exc:
            messagebox.showerror("IPFS", str(exc))
            return
        warning = ("This sends the selected file to the configured Kubo node. "
                   "Anyone with its CID may retrieve it. Continue?\\n\\n" + str(path))
        if not messagebox.askyesno("Publish to IPFS", warning):
            return
        def work() -> None:
            try:
                result = subprocess.run([executable, "add", "-Q", str(path)],
                                        capture_output=True, text=True, timeout=180, check=True, env=self._kubo_environment())
                cid = result.stdout.strip().splitlines()[-1]
                self.after(0, lambda: self._set_text(
                    self.kubo_output, "Published file: " + str(path) + "\\nCID: " + cid))
            except (OSError, subprocess.SubprocessError, IndexError) as exc:
                self.after(0, lambda: messagebox.showerror("IPFS add failed", str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def retrieve_from_ipfs(self) -> None:
        executable = self._kubo_executable()
        if not executable:
            messagebox.showerror("Kubo", "Kubo CLI not found.")
            return
        cid = simpledialog.askstring("Retrieve CID", "Enter CID:", parent=self)
        if not cid:
            return
        if not self._valid_cid(cid):
            messagebox.showerror("CID", "CID format not recognized.")
            return
        destination = filedialog.asksaveasfilename(initialdir=self._storage_root(), title="Save retrieved content")
        if not destination:
            return
        target = Path(destination)
        if target.exists():
            messagebox.showerror("Retrieve CID", "Refusing to overwrite an existing file.")
            return
        if not messagebox.askyesno("Retrieve CID", "Retrieve this content from IPFS and save it locally?"):
            return
        def work() -> None:
            temporary = target.with_name(target.name + ".node-core-os-tmp")
            try:
                result = subprocess.run([executable, "cat", cid.strip()],
                                        capture_output=True, timeout=180, check=True, env=self._kubo_environment())
                with temporary.open("xb") as stream:
                    stream.write(result.stdout)
                temporary.replace(target)
                self.after(0, lambda: self._set_text(
                    self.kubo_output, "CID: " + cid + "\\nSaved: " + str(target)))
            except (OSError, subprocess.SubprocessError) as exc:
                temporary.unlink(missing_ok=True)
                self.after(0, lambda: messagebox.showerror("IPFS retrieval failed", str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def change_pin(self, pin: bool) -> None:
        executable = self._kubo_executable()
        if not executable:
            messagebox.showerror("Kubo", "Kubo CLI not found.")
            return
        cid = simpledialog.askstring("Pin CID" if pin else "Unpin CID", "Enter CID:", parent=self)
        if not cid:
            return
        if not self._valid_cid(cid):
            messagebox.showerror("CID", "CID format not recognized.")
            return
        action = "add" if pin else "rm"
        if not messagebox.askyesno("Confirm", ("Pin " if pin else "Unpin ") + cid + "?"):
            return
        def work() -> None:
            try:
                result = subprocess.run([executable, "pin", action, cid.strip()],
                                        capture_output=True, text=True, timeout=120, check=True, env=self._kubo_environment())
                self.after(0, lambda: self._set_text(
                    self.kubo_output, result.stdout or result.stderr or "Completed."))
            except (OSError, subprocess.SubprocessError) as exc:
                self.after(0, lambda: messagebox.showerror("IPFS pin operation failed", str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def initialize_kubo(self) -> None:
        executable = self._kubo_executable()
        if not executable:
            messagebox.showerror("Kubo", "Kubo CLI not found.")
            return
        if not messagebox.askyesno("Initialize Kubo repository", "Create the Kubo repository in the current user default IPFS path? Existing repositories will not be overwritten."):
            return
        def work() -> None:
            try:
                result = subprocess.run([executable, "init"], capture_output=True, text=True, timeout=60, check=False, env=self._kubo_environment())
                output = result.stdout or result.stderr or "No output"
                if result.returncode != 0:
                    raise RuntimeError(output)
                self.after(0, lambda: (self.kubo_status.set("Kubo repository initialized"), self._set_text(self.kubo_output, output)))
            except (OSError, subprocess.SubprocessError, RuntimeError) as exc:
                self.after(0, lambda: messagebox.showerror("Kubo initialization failed", str(exc)))

    def check_kubo(self) -> None:
        executable = shutil.which("ipfs") or shutil.which("kubo")
        if not executable:
            self.kubo_status.set("Kubo CLI not found")
            self._set_text(self.kubo_output, "Kubo is not installed or not present in PATH. No installation was attempted.")
            return
        def work() -> None:
            try:
                result = subprocess.run([executable, "id"], capture_output=True, text=True,
                                        timeout=8, check=False, env=self._kubo_environment())
                output = result.stdout or result.stderr or "No output"
                state = "Kubo API reachable" if result.returncode == 0 else "Kubo CLI found; daemon/API not confirmed"
            except Exception as exc:
                output, state = str(exc), "Kubo check failed"
            self.after(0, lambda: (self.kubo_status.set(state), self._set_text(self.kubo_output, output)))
        threading.Thread(target=work, daemon=True).start()

    def start_kubo(self) -> None:
        executable = shutil.which("ipfs") or shutil.which("kubo")
        if not executable:
            messagebox.showerror("Kubo unavailable", "Install Kubo using the official platform-specific procedure first.")
            return
        if self._kubo_process and self._kubo_process.poll() is None:
            messagebox.showinfo("Kubo", "This GUI already started a Kubo daemon.")
            return
        if not messagebox.askyesno("Start Kubo", "Start a Kubo daemon for this user session?"):
            return
        def work() -> None:
            try:
                process = subprocess.Popen([executable, "daemon"], stdout=subprocess.DEVNULL,
                                           stderr=subprocess.DEVNULL, text=True, env=self._kubo_environment())
                self._kubo_process = process
                self.after(0, lambda: self.kubo_status.set(f"Kubo daemon started (PID {process.pid})"))
            except Exception as exc:
                self.after(0, lambda: messagebox.showerror("Kubo", str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def stop_kubo(self) -> None:
        process = self._kubo_process
        if not process or process.poll() is not None:
            self.kubo_status.set("No daemon started by this GUI")
            return
        if not messagebox.askyesno("Stop Kubo", "Stop the Kubo daemon started by this GUI?"):
            return
        process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=2)
        self._kubo_process = None
        self.kubo_status.set("Stop requested")

    def run_network_diagnostics(self) -> None:
        def work() -> None:
            import socket
            report: dict[str, object] = {"hostname": __import__("socket").gethostname(),
                                        "interfaces": [], "dns": {}, "https": {}}
            try:
                report["interfaces"] = socket.if_nameindex()
            except OSError as exc:
                report["interfaces"] = str(exc)
            try:
                report["dns"] = sorted({item[4][0] for item in socket.getaddrinfo("github.com", 443)})
            except OSError as exc:
                report["dns"] = str(exc)
            try:
                with socket.create_connection(("github.com", 443), timeout=3):
                    report["https"] = "github.com:443 reachable"
            except OSError as exc:
                report["https"] = str(exc)
            rendered = json.dumps(report, indent=2, ensure_ascii=False, default=str)
            self.after(0, lambda: self._set_text(self.network_text, rendered))
        threading.Thread(target=work, daemon=True).start()


def main() -> int:
    app = NodeCoreDesktop()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
