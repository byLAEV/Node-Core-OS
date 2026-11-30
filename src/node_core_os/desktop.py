"""Desktop interface for Node Core OS.

This first desktop increment provides real local-storage workflows and honest
capability reporting. Optional subsystems are shown as unavailable until their
original managers are ported and covered by tests.
"""
from __future__ import annotations

import json
import os
import platform
import shutil
import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_DIR = Path.home() / ".local" / "share" / "node-core-os"
STORAGE = APP_DIR / "storage"
PRIVATE = STORAGE / "private"
SHARED = STORAGE / "shared"
REGISTRY = STORAGE / "registry" / "content.json"


def safe_path(root: Path, relative: str) -> Path:
    root = root.resolve()
    candidate = (root / relative).resolve()
    if candidate != root and root not in candidate.parents:
        raise ValueError("The selected path escapes the storage root.")
    return candidate


class DesktopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Node Core OS byLAEV")
        self.root.geometry("1080x720")
        self.root.minsize(760, 540)
        for directory in (PRIVATE, SHARED, REGISTRY.parent):
            directory.mkdir(parents=True, exist_ok=True)
        if not REGISTRY.exists():
            REGISTRY.write_text("[]\n", encoding="utf-8")
        self._style()
        self._layout()
        self.refresh_status()

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("TkDefaultFont", 18, "bold"))
        style.configure("Section.TLabel", font=("TkDefaultFont", 12, "bold"))
        style.configure("Status.TLabel", padding=8)

    def _layout(self):
        shell = ttk.Frame(self.root, padding=14)
        shell.pack(fill="both", expand=True)
        header = ttk.Frame(shell)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="NODE CORE OS", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="byLAEV · Desktop · Linux ARM64").pack(anchor="w")
        self.status = ttk.Label(shell, text="Loading status…", style="Status.TLabel")
        self.status.pack(fill="x", pady=(0, 10))

        body = ttk.Frame(shell)
        body.pack(fill="both", expand=True)
        nav = ttk.Frame(body)
        nav.pack(side="left", fill="y", padx=(0, 12))
        self.content = ttk.Frame(body)
        self.content.pack(side="left", fill="both", expand=True)
        pages = [
            ("Dashboard", self.show_dashboard),
            ("Local Storage", self.show_storage),
            ("Kubo / IPFS", self.show_kubo),
            ("Identity & Security", self.show_security),
            ("Network / P2P", self.show_network),
            ("GitHub", self.show_github),
            ("My Life", self.show_my_life),
            ("Applications", self.show_applications),
            ("BIOS & Maintenance", self.show_bios),
        ]
        for label, callback in pages:
            ttk.Button(nav, text=label, command=callback, width=22).pack(fill="x", pady=3)
        self.show_dashboard()

    def _clear(self):
        for child in self.content.winfo_children():
            child.destroy()

    def _heading(self, title: str, description: str):
        self._clear()
        ttk.Label(self.content, text=title, style="Title.TLabel").pack(anchor="w", pady=(0, 5))
        ttk.Label(self.content, text=description, wraplength=760).pack(anchor="w", pady=(0, 14))

    def refresh_status(self):
        kubo = shutil.which("ipfs")
        self.status.configure(
            text=f"OS: {platform.system()} {platform.machine()}   ·   "
                 f"Data: {APP_DIR}   ·   Kubo executable: {'detected' if kubo else 'not detected'}"
        )

    def show_dashboard(self):
        self._heading("Node Dashboard", "Local-first runtime status. Each subsystem reports only capabilities actually detected.")
        items = [
            ("Local storage", "READY", str(STORAGE)),
            ("Kubo executable", "DETECTED" if shutil.which("ipfs") else "NOT DETECTED", shutil.which("ipfs") or "Install Kubo separately; no automatic install in this build."),
            ("Node identity / Ed25519", "NOT MIGRATED", "Original 1.5.6 identity manager is not yet connected."),
            ("JWS certificates / Trust Store", "NOT MIGRATED", "No certificate issuance or trust decisions are simulated."),
            ("Native P2P / mesh", "NOT MIGRATED", "No peer or consensus status is fabricated."),
            ("GitHub pool / binding", "NOT CONFIGURED", "Authentication and synchronization are not connected."),
        ]
        for name, state, detail in items:
            row = ttk.LabelFrame(self.content, text=name, padding=10)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=state, style="Section.TLabel").pack(anchor="w")
            ttk.Label(row, text=detail, wraplength=740).pack(anchor="w")
        ttk.Button(self.content, text="Refresh diagnostics", command=self.refresh_status).pack(anchor="w", pady=10)

    def show_storage(self):
        self._heading("Local Storage", "Manage private and shared local files. Paths are confined to their respective storage roots.")
        for label, directory in (("Private", PRIVATE), ("Shared", SHARED)):
            group = ttk.LabelFrame(self.content, text=f"{label} · {directory}", padding=10)
            group.pack(fill="x", pady=7)
            ttk.Button(group, text=f"Open {label} folder", command=lambda p=directory: self._open_folder(p)).pack(side="left", padx=4)
            ttk.Button(group, text=f"Import file to {label}", command=lambda p=directory: self._import_file(p)).pack(side="left", padx=4)
        ttk.Label(self.content, text="CID Registry", style="Section.TLabel").pack(anchor="w", pady=(16, 4))
        ttk.Button(self.content, text="View registry", command=self._show_registry).pack(anchor="w")

    def _open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if shutil.which("xdg-open"):
                subprocess.Popen(["xdg-open", str(path)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                messagebox.showinfo("Storage path", str(path))
        except OSError as exc:
            messagebox.showerror("Cannot open folder", str(exc))

    def _import_file(self, destination: Path):
        source = filedialog.askopenfilename()
        if not source:
            return
        source_path = Path(source)
        target = safe_path(destination, source_path.name)
        if target.exists() and not messagebox.askyesno("Replace file?", f"{target.name} already exists. Replace it?"):
            return
        try:
            shutil.copy2(source_path, target)
            messagebox.showinfo("Imported", f"Copied locally to:\n{target}\n\nNothing was uploaded to IPFS.")
        except OSError as exc:
            messagebox.showerror("Import failed", str(exc))

    def _show_registry(self):
        try:
            data = json.loads(REGISTRY.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            messagebox.showerror("Registry error", str(exc))
            return
        win = tk.Toplevel(self.root)
        win.title("CID Registry")
        win.geometry("700x420")
        text = tk.Text(win, wrap="word")
        text.pack(fill="both", expand=True)
        text.insert("1.0", json.dumps(data, indent=2, ensure_ascii=False))
        text.configure(state="disabled")

    def show_kubo(self):
        self._heading("Kubo / IPFS", "Kubo is an optional external daemon. This screen detects the executable but does not assume that a daemon is running.")
        executable = shutil.which("ipfs")
        ttk.Label(self.content, text=f"Executable: {executable or 'Not found'}").pack(anchor="w", pady=4)
        ttk.Label(self.content, text="API and Gateway must remain bound to loopback (127.0.0.1).").pack(anchor="w")
        if executable:
            ttk.Button(self.content, text="Check Kubo version", command=lambda: self._kubo_version(executable)).pack(anchor="w", pady=8)
        ttk.Label(self.content, text="Daemon lifecycle, initialization, pins, add/cat and RPC controls are pending integration with the audited KuboManager.", wraplength=760).pack(anchor="w", pady=8)

    def _kubo_version(self, executable: str):
        try:
            result = subprocess.run([executable, "version"], capture_output=True, text=True, timeout=10, check=False)
            messagebox.showinfo("Kubo version", (result.stdout + result.stderr).strip() or f"Exit code: {result.returncode}")
        except (OSError, subprocess.TimeoutExpired) as exc:
            messagebox.showerror("Kubo check failed", str(exc))

    def _placeholder(self, title: str, description: str, functions: str):
        self._heading(title, description)
        ttk.Label(self.content, text="Migration status: NOT IMPLEMENTED / NOT VERIFIED", style="Section.TLabel").pack(anchor="w", pady=8)
        ttk.Label(self.content, text=functions, wraplength=760).pack(anchor="w")

    def show_security(self):
        self._placeholder("Identity & Security", "Preserve the existing Ed25519 identity and certificate formats; never silently regenerate keys.", "Pending: NodeIdentity, JWS EdDSA certificate issuance/verification, revocation inputs, TLS profiles, peer Trust Store, Shield credentials, certificate evidence matrix.")

    def show_network(self):
        self._placeholder("Network / Nodes", "Internet, Kubo, LAN discovery, authenticated peers and mesh synchronization are separate domains.", "Pending: network diagnostics, Native P2P discovery, TLS transport, authentication, sessions, secure messaging, rendezvous and presence manifests. No consensus claim is made.")

    def show_github(self):
        self._placeholder("GitHub Identity Pool & Node Binding", "These remain two independent subsystems. Tokens must never appear in logs or diagnostic screens.", "Pending: GitHub App Device Flow, pool members/revocation/envelopes, repository replication, node binding and synchronization.")

    def show_my_life(self):
        self._placeholder("My Life / Node Blog", "Personal entries remain local by default. Publishing must always be an explicit user action.", "Pending: create, list, search, inspect and selectively publish entries through the original MyLifeBlog and ContentManager.")

    def show_applications(self):
        self._placeholder("Applications", "Applications are independent entry points and are not represented as operational until their own launch and tests are integrated.", "Pending: HashPaper, OpenPGP, P2P Contracts and Eulora2 Transponder.")

    def show_bios(self):
        self._placeholder("Node Core BIOS & Maintenance", "BIOS sections remain separate; maintenance operations must preserve user data and node identity.", "Pending: storage, Kubo, network, services, configuration, security, diagnostics, updates, lifecycle, identity, domain verification, GitHub pool and binding.")


def main():
    root = tk.Tk()
    DesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
