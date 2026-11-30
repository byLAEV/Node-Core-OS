#!/usr/bin/env python3
"""Node Core OS 1.5.6 native desktop control panel. User session only."""
from __future__ import annotations
import os
import threading
import sys
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
APP_ROOT = Path("/opt/node-core-os-gui/app")
if APP_ROOT.is_dir():
    sys.path.insert(0, str(APP_ROOT))
from node_core.runtime import NodeRuntime

class NodeCoreGUI(tk.Tk):
    def __init__(self):
        if os.geteuid() == 0:
            raise SystemExit("Node Core OS GUI is user-only; do not run as root.")
        super().__init__()
        self.title("Node Core OS 1.5.6 · byLAEV")
        self.geometry("940x680")
        self.minsize(720, 520)
        self.runtime = NodeRuntime()
        self.protocol("WM_DELETE_WINDOW", self.close)
        self.status = tk.StringVar(value="Starting…")
        header = ttk.Frame(self, padding=12)
        header.pack(fill="x")
        ttk.Label(header, text="NODE CORE OS", font=("Sans", 20, "bold")).pack(anchor="w")
        ttk.Label(header, text="byLAEV · Native desktop interface · 1.5.6").pack(anchor="w")
        ttk.Label(header, textvariable=self.status).pack(anchor="e")
        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.views = {}
        for name in ("Overview", "Storage", "Kubo / IPFS", "Network / Nodes", "BIOS"):
            frame = ttk.Frame(self.tabs, padding=12)
            self.tabs.add(frame, text=name)
            view = tk.Text(frame, wrap="word", height=18, state="disabled")
            view.pack(fill="both", expand=True, pady=(0, 8))
            self.views[name] = view
            if name == "Storage":
                ttk.Button(frame, text="Initialize local storage", command=lambda: self.task("Storage", self.init_storage)).pack(anchor="w")
            elif name == "Kubo / IPFS":
                row = ttk.Frame(frame); row.pack(anchor="w")
                ttk.Button(row, text="Refresh", command=lambda: self.task("Kubo / IPFS", self.kubo_report)).pack(side="left", padx=3)
                ttk.Button(row, text="Initialize repository", command=self.confirm_kubo_init).pack(side="left", padx=3)
                ttk.Button(row, text="Start daemon", command=lambda: self.task("Kubo / IPFS", self.start_kubo)).pack(side="left", padx=3)
                ttk.Button(row, text="Stop daemon", command=self.confirm_kubo_stop).pack(side="left", padx=3)
            elif name == "Network / Nodes":
                ttk.Button(frame, text="Refresh observed network status", command=lambda: self.task("Network / Nodes", self.network_report)).pack(anchor="w")
            elif name == "BIOS":
                ttk.Label(frame, text="BIOS modules").pack(anchor="w")
                ttk.Label(frame, text="This panel exposes the existing runtime modules below. Changes are made through the original NodeRuntime managers; no shell privilege escalation is used.").pack(anchor="w", pady=6)
                ttk.Button(frame, text="Open full original BIOS menu in terminal", command=self.open_terminal_bios).pack(anchor="w")
        footer = ttk.Frame(self, padding=10); footer.pack(fill="x")
        ttk.Button(footer, text="Refresh all", command=self.refresh_all).pack(side="left")
        ttk.Button(footer, text="Exit", command=self.close).pack(side="right")
        self.task("Overview", self.boot)

    def put(self, tab, value):
        widget = self.views[tab]
        widget.configure(state="normal"); widget.delete("1.0", "end")
        widget.insert("1.0", str(value)); widget.configure(state="disabled")

    def task(self, tab, fn):
        self.status.set("Working…")
        def run():
            try: value, error = fn(), None
            except Exception as exc: value, error = None, str(exc)
            self.after(0, lambda: self.done(tab, value, error))
        threading.Thread(target=run, daemon=True).start()

    def done(self, tab, value, error):
        if error:
            self.status.set("Operation failed")
            messagebox.showerror("Node Core OS", error)
        else:
            self.status.set("Ready")
            self.put(tab, value)

    def boot(self):
        self.runtime.boot()
        cfg = self.runtime.config
        return "\n".join([
            "Node Core OS 1.5.6 — runtime initialized",
            f"Execution UID: {os.getuid()}",
            f"Data directory: {cfg.data_dir}",
            f"Configuration: {cfg.config_path}",
            f"Local storage: {cfg.local_storage_path}",
            f"Kubo repository: {cfg.ipfs_repo_path}",
            "Privilege mode: current user; no sudo",
        ])

    def storage_report(self):
        s = self.runtime.storage
        return "\n".join([
            f"Storage root: {s.root}",
            f"Private directory: {s.private_path}",
            f"Private present: {s.private_path.is_dir()}",
            f"Shared directory: {s.shared_path}",
            f"Shared present: {s.shared_path.is_dir()}",
            "Read-only status check; no files changed.",
        ])

    def init_storage(self):
        self.runtime.storage.initialize()
        return self.storage_report()

    def kubo_report(self):
        s = self.runtime.kubo.status()
        return "\n".join([f"Installed: {s.installed}", f"Initialized: {s.initialized}",
            f"Running: {s.running}", f"Peer ID: {s.peer_id or 'unavailable'}",
            f"Version: {s.version or 'unavailable'}", f"Repository: {self.runtime.config.ipfs_repo_path}",
            f"RPC API: {self.runtime.config.ipfs_api}", f"Gateway: {self.runtime.config.ipfs_gateway}"])

    def confirm_kubo_init(self):
        if messagebox.askyesno("Initialize Kubo", "Initialize the configured Kubo repository?"):
            self.task("Kubo / IPFS", self.init_kubo)

    def init_kubo(self):
        self.runtime.kubo.initialize()
        return self.kubo_report()

    def start_kubo(self):
        self.runtime.kubo.start()
        return self.kubo_report()

    def confirm_kubo_stop(self):
        if messagebox.askyesno("Stop Kubo", "Stop the Node Core managed Kubo daemon?"):
            self.task("Kubo / IPFS", self.stop_kubo)

    def stop_kubo(self):
        self.runtime.kubo.stop()
        return self.kubo_report()

    def network_report(self):
        result = self.runtime.refresh_network_status()
        native = result.get("native_p2p") or {}
        kubo = result.get("kubo")
        lines = [
            f"LAN discovery: {'RUNNING' if native.get('discovery_running') else 'UNAVAILABLE'}",
            f"Discovered peers: {len(native.get('discovered_peers', []))}",
            f"Authenticated active peers: {len(native.get('active_peers', []))}",
            f"Recently authenticated peers: {len(native.get('recently_authenticated_peers', []))}",
            f"WAN discovery: {'RUNNING' if native.get('wan_discovery_running') else 'NOT CONFIGURED'}",
            f"Kubo daemon: {getattr(kubo, 'running', 'unknown')}",
            f"Kubo connected peers: {len(result.get('kubo_connected_peers', []))}",
            "", "Warnings / errors:", *[str(e) for e in result.get("errors", [])],
            "", "Discovery, authenticated sessions, mesh consensus and IPFS are separate evidence domains."
        ]
        return "\n".join(lines)

    def overview_report(self):
        cfg = self.runtime.config
        return "\\n".join([
            "Node Core OS 1.5.6 — runtime status",
            f"Execution UID: {os.getuid()}",
            f"Data directory: {cfg.data_dir}",
            f"Configuration: {cfg.config_path}",
            f"Local storage: {cfg.local_storage_path}",
            f"Kubo repository: {cfg.ipfs_repo_path}",
            "Privilege mode: current user; no sudo",
        ])

    def refresh_all(self):
        # One worker performs checks sequentially to avoid concurrent manager access.
        self.status.set("Refreshing all panels…")
        def run():
            try:
                values = {
                    "Overview": self.overview_report(),
                    "Storage": self.storage_report(),
                    "Kubo / IPFS": self.kubo_report(),
                    "Network / Nodes": self.network_report(),
                }
                error = None
            except Exception as exc:
                values, error = {}, str(exc)
            self.after(0, lambda: self.refresh_done(values, error))
        threading.Thread(target=run, daemon=True).start()

    def refresh_done(self, values, error):
        if error:
            self.status.set("Refresh failed")
            messagebox.showerror("Node Core OS", error)
            return
        for tab, value in values.items():
            self.put(tab, value)
        self.status.set("Ready")

    def open_terminal_bios(self):
        import shutil, subprocess
        terminal = next((shutil.which(x) for x in ("x-terminal-emulator","lxterminal","xfce4-terminal","xterm","konsole","gnome-terminal") if shutil.which(x)), None)
        if not terminal:
            messagebox.showerror("Terminal unavailable", "Install a desktop terminal emulator to open the original BIOS.")
            return
        app = Path("/opt/node-core-os-gui/app")
        name = Path(terminal).name
        if name == "gnome-terminal": cmd = [terminal, "--", "python3", str(app / "main.py")]
        elif name == "xfce4-terminal": cmd = [terminal, "--command", f"python3 '{app / 'main.py'}'"]
        else: cmd = [terminal, "-e", "python3", str(app / "main.py")]
        subprocess.Popen(cmd, cwd=str(app), start_new_session=True)

    def close(self):
        self.status.set("Stopping runtime services…")
        def stop():
            try: self.runtime.shutdown()
            finally: self.after(0, self.destroy)
        threading.Thread(target=stop, daemon=True).start()

if __name__ == "__main__":
    NodeCoreGUI().mainloop()
