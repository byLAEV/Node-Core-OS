#!/usr/bin/env python3
"""Node Core OS 1.5.6 graphical desktop launcher.

The GUI is a user-session frontend. It never invokes sudo, su, apt, or dpkg.
The full, existing BIOS/menu remains available in its original terminal UI.
"""
from __future__ import annotations
import os
from pathlib import Path
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox, ttk

APP_ROOT = Path("/opt/node-core-os-gui/app")
MAIN = APP_ROOT / "main.py"
DATA = Path.home() / ".node-core"
IPFS = DATA / "ipfs"
STORAGE = DATA / "storage"

class NodeCoreGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Node Core OS 1.5.6 · byLAEV")
        self.geometry("760x560")
        self.minsize(620, 460)
        self.configure(bg="#101820")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#101820")
        style.configure("TLabel", background="#101820", foreground="#e8f0f7")
        style.configure("Title.TLabel", font=("Sans", 22, "bold"), foreground="#8dceff")
        style.configure("TButton", padding=9)
        root = ttk.Frame(self, padding=22)
        root.pack(fill="both", expand=True)
        ttk.Label(root, text="NODE CORE OS", style="Title.TLabel").pack(anchor="w")
        ttk.Label(root, text="byLAEV · Desktop interface · Version 1.5.6").pack(anchor="w", pady=(2, 18))
        self.status = tk.Text(root, height=11, bg="#17232e", fg="#d9e7f2",
                              insertbackground="white", relief="flat", wrap="word")
        self.status.pack(fill="both", expand=True, pady=(0, 16))
        buttons = ttk.Frame(root)
        buttons.pack(fill="x")
        actions = [
            ("Refresh status", self.refresh),
            ("Open full BIOS / terminal menu", self.open_cli),
            ("Open local storage", lambda: self.open_path(STORAGE)),
            ("Open Kubo repository", lambda: self.open_path(IPFS)),
            ("Documentation / repository", self.open_repo),
        ]
        for i, (label, command) in enumerate(actions):
            ttk.Button(buttons, text=label, command=command).grid(
                row=i // 2, column=i % 2, sticky="ew", padx=4, pady=4)
        buttons.columnconfigure(0, weight=1)
        buttons.columnconfigure(1, weight=1)
        self.refresh()

    def refresh(self):
        lines = [
            "Application: Node Core OS GUI 1.5.6",
            f"Execution user: {os.environ.get('USER', 'unknown')} (UID {os.getuid()})",
            f"Core source: {'available' if MAIN.is_file() else 'MISSING'} ({MAIN})",
            f"Node Core data: {DATA}",
            f"Local storage: {'present' if STORAGE.is_dir() else 'not initialized'}",
            f"Kubo repository: {'present' if IPFS.is_dir() else 'not initialized'}",
            f"Kubo executable: {shutil.which('ipfs') or 'not found in PATH'}",
            "",
            "The GUI is a frontend, not a replacement for the verified 1.5.6 core.",
            "Use 'Open full BIOS / terminal menu' for the complete existing menu tree.",
            "No operation in this window requires root privileges.",
        ]
        self.status.delete("1.0", "end")
        self.status.insert("1.0", "\n".join(lines))

    def open_cli(self):
        if os.getuid() == 0:
            messagebox.showerror("User-only application",
                "Node Core OS must run as your normal user, never as root.")
            return
        if not MAIN.is_file():
            messagebox.showerror("Core not found",
                "The bundled Node Core OS 1.5.6 source is missing.")
            return
        terminals = ["x-terminal-emulator", "xterm", "lxterminal", "xfce4-terminal", "konsole", "gnome-terminal"]
        terminal = next((shutil.which(x) for x in terminals if shutil.which(x)), None)
        if not terminal:
            messagebox.showerror("Terminal not found",
                "Install a desktop terminal emulator to open the original BIOS menu.")
            return
        name = Path(terminal).name
        if name == "gnome-terminal":
            cmd = [terminal, "--", "python3", str(MAIN)]
        elif name == "xfce4-terminal":
            cmd = [terminal, "--command", f"python3 '{MAIN}'"]
        elif name == "konsole":
            cmd = [terminal, "-e", "python3", str(MAIN)]
        else:
            cmd = [terminal, "-e", "python3", str(MAIN)]
        try:
            subprocess.Popen(cmd, cwd=str(APP_ROOT), start_new_session=True)
        except OSError as exc:
            messagebox.showerror("Could not open terminal", str(exc))

    def open_path(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        opener = shutil.which("xdg-open")
        if not opener:
            messagebox.showerror("File manager unavailable", "xdg-open was not found.")
            return
        subprocess.Popen([opener, str(path)], start_new_session=True)

    def open_repo(self):
        opener = shutil.which("xdg-open")
        if opener:
            subprocess.Popen([opener, "https://github.com/byLAEV/Node-Core-OS"], start_new_session=True)

if __name__ == "__main__":
    if os.getuid() == 0:
        raise SystemExit("Node Core OS GUI is user-only; do not run as root.")
    NodeCoreGUI().mainloop()
