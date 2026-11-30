"""Native Tk desktop interface for Node Core OS 1.5.6.

This is a presentation layer over NodeRuntime. It does not elevate privileges,
install system packages, or implement a second copy of Node Core business logic.
"""
from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk
from pathlib import Path
from typing import Callable, Any

from node_core.runtime import NodeRuntime


class NodeCoreDesktop:
    def __init__(self, root: tk.Tk) -> None:
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            raise RuntimeError("Node Core OS GUI is user-only. Do not run it as root or with sudo.")
        self.root = root
        self.root.title("NODE CORE OS · byLAEV")
        self.root.geometry("1120x760")
        self.root.minsize(820, 580)
        self.runtime = NodeRuntime()
        self.busy = False
        self._build_shell()
        self._run_task("Starting Node Core OS", self.runtime.boot, self.show_dashboard)

    def _build_shell(self) -> None:
        self.root.configure(bg="#111827")
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background="#111827")
        style.configure("Panel.TFrame", background="#1f2937")
        style.configure("TLabel", background="#111827", foreground="#e5e7eb", font=("Sans", 10))
        style.configure("Title.TLabel", font=("Sans", 20, "bold"), foreground="#ffffff")
        style.configure("Sub.TLabel", foreground="#9ca3af")
        style.configure("TButton", padding=(10, 7))
        style.configure("Nav.TButton", anchor="w", padding=(12, 10))
        shell = ttk.Frame(self.root)
        shell.pack(fill="both", expand=True)
        header = ttk.Frame(shell, padding=(18, 14))
        header.pack(fill="x")
        ttk.Label(header, text="NODE CORE OS", style="Title.TLabel").pack(side="left")
        ttk.Label(header, text="byLAEV · Desktop · 1.5.6", style="Sub.TLabel").pack(side="left", padx=14, pady=(8, 0))
        self.status_var = tk.StringVar(value="Initializing")
        ttk.Label(header, textvariable=self.status_var).pack(side="right")
        body = ttk.Frame(shell)
        body.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        nav = ttk.Frame(body, style="Panel.TFrame", padding=8)
        nav.pack(side="left", fill="y")
        self.workspace = ttk.Frame(body, padding=16)
        self.workspace.pack(side="left", fill="both", expand=True, padx=(12, 0))
        pages = [
            ("Dashboard", self.show_dashboard),
            ("Storage", self.show_storage),
            ("Kubo / IPFS", self.show_kubo),
            ("Node Core", self.show_content),
            ("My Life / Blog", self.show_life),
            ("Network / Nodes", self.show_network),
            ("BIOS / System", self.show_bios),
            ("Activity / Logs", self.show_logs),
        ]
        for label, callback in pages:
            ttk.Button(nav, text=label, style="Nav.TButton", command=callback).pack(fill="x", pady=3)
        ttk.Separator(nav).pack(fill="x", pady=10)
        ttk.Button(nav, text="Refresh all", command=self.refresh_all).pack(fill="x", pady=3)
        ttk.Button(nav, text="Exit", command=self.close).pack(fill="x", pady=3)
        self.show_dashboard()

    def _clear(self) -> None:
        for child in self.workspace.winfo_children():
            child.destroy()

    def _heading(self, title: str, description: str = "") -> None:
        ttk.Label(self.workspace, text=title, style="Title.TLabel").pack(anchor="w", pady=(0, 4))
        if description:
            ttk.Label(self.workspace, text=description, style="Sub.TLabel").pack(anchor="w", pady=(0, 14))

    def _output(self, initial: str = "") -> tk.Text:
        frame = ttk.Frame(self.workspace)
        frame.pack(fill="both", expand=True, pady=8)
        box = tk.Text(frame, wrap="word", bg="#0b1220", fg="#e5e7eb", insertbackground="white",
                      relief="flat", padx=12, pady=12, font=("Monospace", 10))
        scroll = ttk.Scrollbar(frame, command=box.yview)
        box.configure(yscrollcommand=scroll.set)
        box.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        if initial:
            box.insert("1.0", initial)
        box.configure(state="disabled")
        return box

    def _set_output(self, box: tk.Text, value: str) -> None:
        box.configure(state="normal")
        box.delete("1.0", "end")
        box.insert("1.0", value)
        box.configure(state="disabled")

    def _run_task(self, label: str, operation: Callable[[], Any], success: Callable[[Any], None] | None = None) -> None:
        if self.busy:
            return
        self.busy = True
        self.status_var.set(label)
        def worker() -> None:
            try:
                result = operation()
                error = None
            except Exception as exc:
                result, error = None, exc
            def finish() -> None:
                self.busy = False
                self.status_var.set("Ready" if error is None else "Operation failed")
                if error is not None:
                    messagebox.showerror("Node Core OS", str(error), parent=self.root)
                elif success is not None:
                    success(result)
            self.root.after(0, finish)
        threading.Thread(target=worker, daemon=True).start()

    def show_dashboard(self) -> None:
        self._clear()
        self._heading("Dashboard", "Observed runtime state. Discovery, authenticated P2P and IPFS are reported separately.")
        box = self._output("Loading runtime status…")
        def load() -> str:
            kubo = self.runtime.kubo.status()
            network = self.runtime.native_p2p_status()
            return (
                "Node Core OS 1.5.6\n"
                f"Data directory: {self.runtime.config.data_dir}\n"
                f"Local storage: {self.runtime.storage.root}\n"
                f"Kubo installed: {kubo.installed}\nKubo initialized: {kubo.initialized}\n"
                f"Kubo running: {kubo.running}\nKubo Peer ID: {kubo.peer_id or 'unavailable'}\n"
                f"Kubo version: {kubo.version or 'unavailable'}\n"
                f"Native P2P discovery: {network.get('discovery_running', False)}\n"
                f"Authenticated active peers: {len(network.get('active_peers', []))}\n"
                f"Recently authenticated peers: {len(network.get('recently_authenticated_peers', []))}\n"
                f"WAN discovery: {network.get('wan_discovery_running', False)}\n"
            )
        self._run_task("Refreshing dashboard", load, lambda value: self._set_output(box, value))

    def show_storage(self) -> None:
        self._clear()
        self._heading("Storage", "User-owned local storage. Private and shared namespaces remain separate.")
        controls = ttk.Frame(self.workspace)
        controls.pack(fill="x")
        area = tk.StringVar(value="private")
        ttk.Label(controls, text="Area").pack(side="left")
        ttk.Combobox(controls, textvariable=area, values=("private", "shared"), state="readonly", width=12).pack(side="left", padx=8)
        output = self._output()
        def refresh() -> None:
            root = self.runtime.storage.private_path if area.get() == "private" else self.runtime.storage.shared_path
            rows = [str(root), ""]
            for item in sorted(root.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())) if root.exists() else []:
                rows.append(("[DIR] " if item.is_dir() else "[FILE] ") + item.name)
            self._set_output(output, "\n".join(rows))
        def create_file() -> None:
            name = simpledialog.askstring("Create text file", "Filename:", parent=self.root)
            if not name:
                return
            body = simpledialog.askstring("Create text file", "Text content:", parent=self.root)
            if body is None:
                return
            if Path(name).name != name or name in {".", ".."}:
                messagebox.showerror("Invalid filename", "Use a filename without directory components.", parent=self.root)
                return
            base = "private" if area.get() == "private" else "shared"
            target = self.runtime.storage.path(base + "/" + name)
            if target.exists():
                messagebox.showerror("File exists", "The file already exists; choose another name.", parent=self.root)
                return
            self.runtime.storage.write_bytes(base + "/" + name, body.encode("utf-8"))
            refresh()
        def import_file() -> None:
            source = filedialog.askopenfilename(parent=self.root)
            if not source:
                return
            base = "private" if area.get() == "private" else "shared"
            target = self.runtime.storage.path(base + "/" + Path(source).name)
            if target.exists() and not messagebox.askyesno("Overwrite", "Replace existing file?", parent=self.root):
                return
            target.write_bytes(Path(source).read_bytes())
            refresh()
        ttk.Button(controls, text="Refresh", command=refresh).pack(side="left", padx=4)
        ttk.Button(controls, text="Create text file", command=create_file).pack(side="left", padx=4)
        ttk.Button(controls, text="Import file", command=import_file).pack(side="left", padx=4)
        refresh()

    def show_kubo(self) -> None:
        self._clear()
        self._heading("Kubo / IPFS", "Kubo is a separate service. The GUI uses the user-level executable and repository.")
        output = self._output()
        actions = ttk.Frame(self.workspace)
        actions.pack(fill="x", pady=8)
        def refresh() -> None:
            status = self.runtime.kubo.status()
            self._set_output(output, "\n".join([
                f"Executable: {self.runtime.kubo.executable_path() or 'not found'}",
                f"Repository: {self.runtime.config.ipfs_repo_path}",
                f"Installed: {status.installed}", f"Initialized: {status.initialized}",
                f"Running: {status.running}", f"Peer ID: {status.peer_id or 'unavailable'}",
                f"Version: {status.version or 'unavailable'}",
                f"RPC API: {self.runtime.config.ipfs_api}", f"Gateway: {self.runtime.config.ipfs_gateway}",
                f"Log: {self.runtime.kubo.log_path}",
            ]))
        def initialize() -> None:
            if self.runtime.kubo.is_initialized():
                messagebox.showinfo("Kubo", "The existing repository is already initialized.", parent=self.root)
                return
            if messagebox.askyesno("Initialize Kubo", "Initialize the user-owned Kubo repository?", parent=self.root):
                self._run_task("Initializing Kubo repository", self.runtime.kubo.initialize, lambda _: refresh())
        def start() -> None:
            self._run_task("Starting Kubo daemon", self.runtime.kubo.start, lambda _: refresh())
        def stop() -> None:
            if messagebox.askyesno("Stop Kubo", "Stop the Kubo daemon for this user?", parent=self.root):
                self._run_task("Stopping Kubo daemon", self.runtime.kubo.stop, lambda _: refresh())
        ttk.Button(actions, text="Refresh", command=refresh).pack(side="left", padx=3)
        ttk.Button(actions, text="Initialize repository", command=initialize).pack(side="left", padx=3)
        ttk.Button(actions, text="Start daemon", command=start).pack(side="left", padx=3)
        ttk.Button(actions, text="Stop daemon", command=stop).pack(side="left", padx=3)
        refresh()

    def show_content(self) -> None:
        self._clear()
        self._heading("Node Core · Content", "Add, retrieve, pin and share content through the existing ContentManager.")
        output = self._output()
        controls = ttk.Frame(self.workspace)
        controls.pack(fill="x", pady=8)
        def refresh() -> None:
            records = self.runtime.content.records()
            lines = ["CID registry", ""]
            for record in records:
                lines.append(f"{record.cid} | {record.name} | {record.size} bytes | pinned={record.pinned}")
            self._set_output(output, "\n".join(lines) if records else "No content records are registered.")
        def add() -> None:
            source = filedialog.askopenfilename(parent=self.root)
            if source:
                self._run_task("Adding content to IPFS", lambda: self.runtime.content.add(source, pin=False), lambda _: refresh())
        def cid_action(action: str) -> None:
            cid = simpledialog.askstring(action, "CID:", parent=self.root)
            if not cid:
                return
            destination = filedialog.asksaveasfilename(parent=self.root) if action == "Retrieve" else None
            if action == "Retrieve" and not destination:
                return
            def run() -> Any:
                if action == "Retrieve":
                    return self.runtime.content.retrieve(cid, destination)
                if action == "Pin":
                    return self.runtime.content.pin(cid)
                if action == "Unpin":
                    return self.runtime.content.unpin(cid)
                return self.runtime.content.share(cid)
            self._run_task(action + " content", run, lambda result: (refresh(), messagebox.showinfo(action, str(result), parent=self.root)))
        ttk.Button(controls, text="Refresh CID registry", command=refresh).pack(side="left", padx=3)
        ttk.Button(controls, text="Add file", command=add).pack(side="left", padx=3)
        for action in ("Retrieve", "Pin", "Unpin", "Share"):
            ttk.Button(controls, text=action, command=lambda a=action: cid_action(a)).pack(side="left", padx=3)
        refresh()

    def show_life(self) -> None:
        self._clear()
        self._heading("My Life / Node Blog", "Entries are local-first. Publication is an explicit action on one selected entry.")
        output = self._output()
        def refresh() -> None:
            entries = self.runtime.my_life.list_entries()
            self._set_output(output, "\n".join(f"{e.entry_id} | {e.title} | CID: {e.cid or 'local only'}" for e in entries) or "No entries yet.")
        def create() -> None:
            title = simpledialog.askstring("New entry", "Title:", parent=self.root)
            if not title:
                return
            body = simpledialog.askstring("New entry", "Content:", parent=self.root)
            if body is None:
                return
            self.runtime.my_life.create_entry(title=title, text=body)
            refresh()
        def publish() -> None:
            entry_id = simpledialog.askstring("Publish entry", "Entry ID:", parent=self.root)
            if not entry_id:
                return
            pin = messagebox.askyesno("Pin entry", "Pin this published entry on this node?", parent=self.root)
            self._run_task("Publishing selected entry", lambda: self.runtime.my_life.publish_entry(entry_id, pin=pin), lambda _: refresh())
        bar = ttk.Frame(self.workspace)
        bar.pack(fill="x", pady=8)
        ttk.Button(bar, text="Refresh", command=refresh).pack(side="left", padx=3)
        ttk.Button(bar, text="New local entry", command=create).pack(side="left", padx=3)
        ttk.Button(bar, text="Publish selected entry", command=publish).pack(side="left", padx=3)
        refresh()

    def show_network(self) -> None:
        self._clear()
        self._heading("Network / Nodes", "Native P2P and Kubo/IPFS peer status are separate evidence domains.")
        output = self._output()
        def refresh() -> str:
            data = self.runtime.refresh_network_status()
            return repr(data)
        bar = ttk.Frame(self.workspace)
        bar.pack(fill="x", pady=8)
        ttk.Button(bar, text="Refresh observed network status", command=lambda: self._run_task("Refreshing network", refresh, lambda value: self._set_output(output, value))).pack(side="left")
        ttk.Button(bar, text="Start native P2P listener", command=lambda: self._run_task("Starting native P2P", lambda: self.runtime.start_native_p2p())).pack(side="left", padx=4)
        ttk.Button(bar, text="Stop native P2P listener", command=lambda: self._run_task("Stopping native P2P", self.runtime.stop_native_p2p)).pack(side="left", padx=4)
        self._run_task("Refreshing network", refresh, lambda value: self._set_output(output, value))

    def show_bios(self) -> None:
        self._clear()
        self._heading("BIOS / System", "System administration modules from the official 1.5.6 BIOS.")
        sections = [
            ("Storage", "Storage paths and private/shared initialization."),
            ("Kubo", "Repository, daemon, API, gateway and logs."),
            ("Network", "Discovery, authenticated peers and network checks."),
            ("Services", "Managed listeners and background services."),
            ("Configuration", "User-owned configuration and paths."),
            ("Security", "Node identity, trusted peers and certificates."),
            ("Diagnostics", "Read-only system and runtime diagnostics."),
            ("Updates", "Protected application update."),
            ("Lifecycle", "Start, stop and restart managed services."),
            ("Identity Profile", "User-declared identity profile."),
            ("Domain Verification", "Independent P2P, mesh and IPFS evidence."),
            ("GitHub Identity Pool", "Legacy pool membership and records."),
            ("GitHub Node Binding", "GitHub App and node binding operations."),
        ]
        tree = ttk.Treeview(self.workspace, columns=("description",), show="tree headings")
        tree.heading("#0", text="BIOS module")
        tree.heading("description", text="Description")
        tree.column("#0", width=210)
        tree.column("description", width=650)
        for name, description in sections:
            tree.insert("", "end", text=name, values=(description,))
        tree.pack(fill="both", expand=True)
        ttk.Label(self.workspace, text="BIOS operations are being connected module-by-module to their original 1.5.6 handlers.", style="Sub.TLabel").pack(anchor="w", pady=8)

    def show_logs(self) -> None:
        self._clear()
        self._heading("Activity / Logs", "User-level runtime and Kubo logs.")
        output = self._output()
        paths = [self.runtime.kubo.log_path, self.runtime.config.data_dir / "logs"]
        lines = []
        for path in paths:
            lines.append(str(path))
            if path.is_file():
                try:
                    lines.extend(path.read_text(encoding="utf-8", errors="replace").splitlines()[-300:])
                except OSError as exc:
                    lines.append(str(exc))
            elif path.is_dir():
                lines.extend(item.name for item in sorted(path.iterdir()))
            else:
                lines.append("Not created yet.")
            lines.append("")
        self._set_output(output, "\n".join(lines))

    def refresh_all(self) -> None:
        self.show_dashboard()

    def close(self) -> None:
        try:
            self.runtime.shutdown()
        finally:
            self.root.destroy()


def main() -> None:
    root = tk.Tk()
    app = NodeCoreDesktop(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()


if __name__ == "__main__":
    main()
