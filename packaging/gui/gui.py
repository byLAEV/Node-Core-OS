#!/usr/bin/env python3
"""Node Core OS 1.5.6 native desktop administration. User session only."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, ttk

DATA_DIR = Path(os.environ.get("NODE_CORE_DATA_DIR", str(Path.home() / ".node-core"))).expanduser()
APP_ROOT = DATA_DIR / "app"
if not (APP_ROOT / "node_core" / "runtime.py").is_file():
    APP_ROOT = Path("/opt/node-core-os-gui/app")
if not (APP_ROOT / "node_core" / "runtime.py").is_file():
    APP_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(APP_ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from node_core.runtime import NodeRuntime
from services import DesktopServices


class NodeCoreGUI(tk.Tk):
    def __init__(self):
        if os.geteuid() == 0:
            raise SystemExit("Node Core OS GUI is user-only; do not run as root.")
        super().__init__()
        self.title("Node Core OS 1.5.6 · byLAEV")
        self.geometry("1120x760")
        self.minsize(820, 580)
        self.runtime = NodeRuntime()
        self.services = DesktopServices(self.runtime)
        self._closing = False
        self._runtime_booted = False
        self._runtime_lock = threading.Lock()
        self.protocol("WM_DELETE_WINDOW", self.close)

        header = ttk.Frame(self, padding=12)
        header.pack(fill="x")
        ttk.Label(header, text="NODE CORE OS", font=("Sans", 20, "bold")).pack(anchor="w")
        ttk.Label(header, text="byLAEV · Administración del runtime original 1.5.6").pack(anchor="w")
        self.status = tk.StringVar(value="Inicializando runtime…")
        ttk.Label(header, textvariable=self.status).pack(anchor="e")

        self.tabs = ttk.Notebook(self)
        self.tabs.pack(fill="both", expand=True, padx=12, pady=8)
        self.views = {}
        self._build_overview()
        self._build_bios()
        self._build_storage()
        self._build_content()
        self._build_evidence()
        self._build_my_life()
        self._build_identity()
        self._build_kubo()
        self._build_network()
        self._build_applications()

        footer = ttk.Frame(self, padding=10)
        footer.pack(fill="x")
        ttk.Button(footer, text="Actualizar todo", command=self.refresh_all).pack(side="left")
        ttk.Button(footer, text="Abrir BIOS original en terminal", command=self.open_terminal_bios).pack(side="left", padx=8)
        ttk.Button(footer, text="Salir", command=self.close).pack(side="right")
        self.after(100, self.refresh_all)

    def _tab(self, name):
        frame = ttk.Frame(self.tabs, padding=12)
        self.tabs.add(frame, text=name)
        view = tk.Text(frame, wrap="word", height=18, state="disabled")
        view.pack(fill="both", expand=True, pady=(0, 8))
        self.views[name] = view
        return frame

    def put(self, tab, value):
        widget = self.views[tab]
        widget.configure(state="normal")
        widget.delete("1.0", "end")
        widget.insert("1.0", str(value))
        widget.configure(state="disabled")

    def _ensure_runtime(self):
        with self._runtime_lock:
            if not self._runtime_booted:
                self.runtime.boot()
                self._runtime_booted = True

    def task(self, tab, fn):
        if self._closing:
            return
        self.status.set("Ejecutando operación real…")
        def run():
            try:
                self._ensure_runtime()
                value, error = fn(), None
            except Exception as exc:
                value, error = None, str(exc)
            self.after(0, lambda: self.done(tab, value, error))
        threading.Thread(target=run, daemon=True).start()

    def done(self, tab, value, error):
        if self._closing:
            return
        if error:
            self.status.set("Operación fallida")
            messagebox.showerror("Node Core OS", error, parent=self)
        else:
            self.status.set("Listo · servicios originales")
            self.put(tab, value)

    def _build_overview(self):
        frame = self._tab("Overview")
        ttk.Label(frame, text="Estado del runtime y rutas administradas").pack(anchor="w")
        ttk.Button(frame, text="Consultar runtime", command=lambda: self.task("Overview", self.overview_report)).pack(anchor="w")

    def _build_bios(self):
        frame = self._tab("BIOS")
        ttk.Label(frame, text="BIOS · diagnóstico, configuración y servicios del nodo").pack(anchor="w")
        ttk.Button(frame, text="Consultar estado BIOS", command=lambda: self.task("BIOS", self.bios_report)).pack(anchor="w", pady=4)
        ttk.Button(frame, text="Abrir BIOS completo original", command=self.open_terminal_bios).pack(anchor="w", pady=4)

    def _build_storage(self):
        frame = self._tab("Storage")
        row = ttk.Frame(frame); row.pack(fill="x", pady=4)
        self.storage_area = tk.StringVar(value="private")
        ttk.Label(row, text="Área").pack(side="left")
        ttk.Combobox(row, textvariable=self.storage_area, values=("private", "shared"), state="readonly", width=12).pack(side="left", padx=6)
        ttk.Button(row, text="Listar", command=lambda: self.task("Storage", lambda: self.storage_report(self.storage_area.get()))).pack(side="left")
        ttk.Button(row, text="Crear archivo TXT", command=self.create_storage_text).pack(side="left", padx=6)
        ttk.Button(row, text="Abrir carpeta", command=self.open_storage_folder).pack(side="left")

    def _build_content(self):
        frame = self._tab("Content / CID")
        row = ttk.Frame(frame); row.pack(fill="x", pady=4)
        ttk.Button(row, text="Listar registros", command=lambda: self.task("Content / CID", self.content_report)).pack(side="left")
        ttk.Button(row, text="Agregar archivo a IPFS", command=self.add_content).pack(side="left", padx=6)
        ttk.Button(row, text="Recuperar por CID", command=self.retrieve_content).pack(side="left")
        ttk.Button(row, text="Pin CID", command=lambda: self.cid_action("pin")).pack(side="left", padx=6)
        ttk.Button(row, text="Unpin CID", command=lambda: self.cid_action("unpin")).pack(side="left")
        ttk.Button(row, text="Publicar CID", command=lambda: self.cid_action("publish")).pack(side="left", padx=6)
        ttk.Button(row, text="Compartir CID", command=lambda: self.cid_action("share")).pack(side="left")

    def _build_evidence(self):
        frame = self._tab("Evidence")
        ttk.Label(frame, text="Crear evidencia textual. Esta operación guarda localmente y agrega/pinea en IPFS.").pack(anchor="w")
        ttk.Button(frame, text="Crear evidencia", command=self.create_evidence).pack(anchor="w", pady=6)

    def _build_my_life(self):
        frame = self._tab("My Life")
        row = ttk.Frame(frame); row.pack(fill="x", pady=4)
        ttk.Button(row, text="Listar entradas", command=lambda: self.task("My Life", self.my_life_report)).pack(side="left")
        ttk.Button(row, text="Crear entrada local", command=self.create_my_life).pack(side="left", padx=6)
        ttk.Button(row, text="Publicar entrada seleccionada", command=self.publish_my_life).pack(side="left")

    def _build_identity(self):
        frame = self._tab("Identity")
        ttk.Label(frame, text="El perfil personal se conserva localmente. Los campos declarados no equivalen a identidad civil verificada.").pack(anchor="w")
        row = ttk.Frame(frame); row.pack(fill="x", pady=4)
        ttk.Button(row, text="Consultar perfil", command=lambda: self.task("Identity", self.identity_report)).pack(side="left")
        ttk.Button(row, text="Asociar perfil al Peer ID actual", command=self.associate_identity).pack(side="left", padx=6)

    def _build_kubo(self):
        frame = self._tab("Kubo / IPFS")
        row = ttk.Frame(frame); row.pack(fill="x", pady=4)
        ttk.Button(row, text="Estado", command=lambda: self.task("Kubo / IPFS", self.kubo_report)).pack(side="left")
        ttk.Button(row, text="Inicializar repositorio", command=self.confirm_kubo_init).pack(side="left", padx=6)
        ttk.Button(row, text="Iniciar daemon", command=lambda: self.task("Kubo / IPFS", self.start_kubo)).pack(side="left")
        ttk.Button(row, text="Detener daemon", command=self.confirm_kubo_stop).pack(side="left", padx=6)
        ttk.Button(row, text="Abrir carpeta del repositorio", command=self.open_kubo_folder).pack(side="left")

    def _build_network(self):
        frame = self._tab("Network / Nodes")
        ttk.Button(frame, text="Actualizar diagnóstico de red y peers", command=lambda: self.task("Network / Nodes", self.network_report)).pack(anchor="w")

    def _build_applications(self):
        frame = self._tab("Applications")
        ttk.Label(frame, text="Módulos incluidos en el alcance; el estado pendiente no se contabiliza como funcionalidad aprobada.").pack(anchor="w")
        ttk.Button(frame, text="Consultar estado de aplicaciones", command=lambda: self.task("Applications", self.applications_report)).pack(anchor="w", pady=6)

    def boot(self):
        self.runtime.boot()
        return self.overview_report()

    def overview_report(self):
        data = self.services.overview()
        return "\n".join(f"{key}: {value}" for key, value in data.items())

    def bios_report(self):
        data = self.services.bios_status()
        return "\n".join([
            "BIOS / Node Core OS 1.5.6",
            f"Runtime: {data['runtime']}",
            f"Storage: {data['storage']}",
            f"Identity: {data['identity']}",
            f"Native P2P: {data['native_p2p']}",
            data["data_policy"],
        ])

    def storage_report(self, area):
        data = self.services.storage_status()
        items = self.services.list_storage(area)
        return "\n".join([
            f"Storage root: {data['root']}",
            f"Private: {data['private']} (exists={data['private_exists']})",
            f"Shared: {data['shared']} (exists={data['shared_exists']})",
            f"Selected area: {area}",
            *[f"{item['kind']}: {item['name']} ({item['size']} bytes)" for item in items],
        ])

    def create_storage_text(self):
        area = self.storage_area.get()
        name = simpledialog.askstring("Crear archivo", "Nombre del archivo:", parent=self)
        if not name: return
        body = simpledialog.askstring("Crear archivo", "Contenido de texto:", parent=self)
        if body is None: return
        self.task("Storage", lambda: self.services.create_storage_text(area, name, body))

    def open_storage_folder(self):
        data = self.services.storage_status()
        path = data["private"] if self.storage_area.get() == "private" else data["shared"]
        self.open_path(path)

    def content_report(self):
        rows = self.services.content_records()
        if not rows: return "No hay registros CID locales."
        return "\n\n".join("\n".join(f"{key}: {value}" for key, value in row.items()) for row in rows)

    def add_content(self):
        source = filedialog.askopenfilename(parent=self)
        if not source: return
        pin = messagebox.askyesno("Agregar contenido", "¿Pinear este contenido en este nodo?", parent=self)
        self.task("Content / CID", lambda: self.services.add_content(source, pin=pin))

    def retrieve_content(self):
        cid = simpledialog.askstring("Recuperar contenido", "CID:", parent=self)
        if not cid: return
        destination = filedialog.asksaveasfilename(parent=self)
        if not destination: return
        self.task("Content / CID", lambda: self.services.retrieve_content(cid, destination))

    def cid_action(self, action):
        cid = simpledialog.askstring(f"CID · {action}", "CID:", parent=self)
        if not cid: return
        if action in {"pin", "unpin", "publish"}:
            verb = {"pin": "Pinear", "unpin": "Quitar pin", "publish": "Publicar"}[action]
            if not messagebox.askyesno(verb, f"¿Confirmas {verb.lower()} {cid}?", parent=self): return
        def run():
            if action == "pin": self.services.pin_content(cid); return f"Pin confirmado: {cid}"
            if action == "unpin": self.services.unpin_content(cid); return f"Unpin confirmado: {cid}"
            if action == "publish": return self.services.publish_content(cid)
            return self.services.share_content(cid)
        self.task("Content / CID", run)

    def create_evidence(self):
        body = simpledialog.askstring("Crear evidencia", "Texto de evidencia:", parent=self)
        if not body: return
        if not messagebox.askyesno("Publicación IPFS", "Esta operación agregará y pineará la evidencia en IPFS. ¿Continuar?", parent=self): return
        self.task("Evidence", lambda: self.services.create_evidence(body))

    def my_life_report(self):
        rows = self.services.my_life_entries()
        return "\n\n".join(str(row) for row in rows) if rows else "No hay entradas My Life."

    def create_my_life(self):
        title = simpledialog.askstring("Nueva entrada", "Título:", parent=self)
        if not title: return
        body = simpledialog.askstring("Nueva entrada", "Texto:", parent=self)
        if body is None: return
        self.task("My Life", lambda: self.services.create_my_life_entry(title, body))

    def publish_my_life(self):
        entries = self.services.my_life_entries()
        if not entries:
            messagebox.showinfo("My Life", "No hay entradas locales para publicar.", parent=self); return
        choices = "\n".join(f"{item['entry_id']} · {item['title']}" for item in entries)
        entry_id = simpledialog.askstring("Publicar entrada", f"ID de entrada:\n{choices}", parent=self)
        if not entry_id: return
        if not messagebox.askyesno("Publicar entrada", "La entrada seleccionada será agregada y pineada en IPFS. ¿Continuar?", parent=self): return
        self.task("My Life", lambda: self.services.publish_my_life_entry(entry_id))

    def identity_report(self):
        return str(self.services.identity_summary())

    def associate_identity(self):
        if not messagebox.askyesno("Asociar identidad", "Se asociará el perfil declarado existente con el Peer ID técnico local. ¿Continuar?", parent=self): return
        self.task("Identity", self.services.associate_identity_with_node)

    def kubo_report(self):
        status = self.runtime.kubo.status()
        return "\n".join([
            f"Installed: {status.installed}", f"Initialized: {status.initialized}",
            f"Running: {status.running}", f"Version: {status.version}",
            f"Peer ID: {status.peer_id}", f"API: {self.runtime.config.ipfs_api}",
            f"Gateway: {self.runtime.config.ipfs_gateway}",
            f"Repository: {self.runtime.config.ipfs_repo_path}",
            f"Log: {self.runtime.kubo.log_path}", f"Detail: {status.detail}",
        ])

    def confirm_kubo_init(self):
        if messagebox.askyesno("Inicializar Kubo", "¿Inicializar el repositorio Kubo configurado? Se conservará si ya está inicializado.", parent=self):
            self.task("Kubo / IPFS", self.init_kubo)

    def init_kubo(self):
        self.runtime.kubo.initialize()
        return self.kubo_report()

    def start_kubo(self):
        self.runtime.kubo.start()
        return self.kubo_report()

    def confirm_kubo_stop(self):
        if messagebox.askyesno("Detener Kubo", "Detener el daemon interrumpirá operaciones IPFS en curso. ¿Continuar?", parent=self):
            self.task("Kubo / IPFS", self.stop_kubo)

    def stop_kubo(self):
        self.runtime.kubo.stop()
        return self.kubo_report()

    def open_kubo_folder(self):
        self.open_path(str(self.runtime.config.ipfs_repo_path))

    @staticmethod
    def open_path(path):
        target = Path(path).expanduser()
        target.mkdir(parents=True, exist_ok=True)
        opener = shutil.which("xdg-open")
        if opener: subprocess.Popen([opener, str(target)], start_new_session=True)
        else: messagebox.showerror("Administrador de archivos", "No se encontró xdg-open.")

    def network_report(self):
        data = self.services.network_status()
        native = data.get("native_p2p") or {}
        lines = [
            f"Kubo running: {data['kubo_running']}",
            f"Kubo Peer ID: {data['kubo_peer_id']}",
            f"Kubo version: {data['kubo_version']}",
            f"Kubo direct peers: {data['kubo_connected_peers']}",
            f"Native P2P: {native}",
            "Errors / warnings:",
            *[str(error) for error in data["errors"]],
            "LAN discovery, authenticated P2P, WAN discovery and IPFS are separate capabilities.",
        ]
        return "\n".join(lines)

    def applications_report(self):
        return "\n\n".join(
            f"{item['name']}\n"
            f"State: {item['state']}\n"
            f"Source: {item['source_path']} (present={item['source_present']})\n"
            f"Tests: {item['tests_path']} (present={item['tests_present']})\n"
            f"{item['reason']}"
            for item in self.services.applications_status()
        )

    def refresh_all(self):
        def run():
            try:
                self._ensure_runtime()
                values = {
                    "Overview": self.overview_report(),
                    "BIOS": self.bios_report(),
                    "Storage": self.storage_report("private"),
                    "Content / CID": self.content_report(),
                    "My Life": self.my_life_report(),
                    "Identity": self.identity_report(),
                    "Kubo / IPFS": self.kubo_report(),
                    "Network / Nodes": self.network_report(),
                    "Applications": self.applications_report(),
                    "Evidence": "EvidenceManager disponible; la publicación requiere acción explícita.",
                }
                error = None
            except Exception as exc:
                values, error = {}, str(exc)
            self.after(0, lambda: self.refresh_done(values, error))
        self.status.set("Actualizando servicios reales…")
        threading.Thread(target=run, daemon=True).start()

    def refresh_done(self, values, error):
        if self._closing: return
        if error:
            self.status.set("Error de actualización")
            messagebox.showerror("Node Core OS", error, parent=self)
            return
        for tab, value in values.items():
            self.put(tab, value)
        self.status.set("Runtime conectado · consultas completadas")

    def open_terminal_bios(self):
        terminal = next((shutil.which(name) for name in (
            "x-terminal-emulator", "lxterminal", "xfce4-terminal",
            "xterm", "konsole", "gnome-terminal"
        ) if shutil.which(name)), None)
        if not terminal:
            messagebox.showerror("Terminal no disponible", "No se encontró un emulador de terminal.")
            return
        app = APP_ROOT if APP_ROOT.is_dir() else Path(__file__).resolve().parents[2]
        name = Path(terminal).name
        command = [sys.executable, str(app / "main.py")]
        if name == "gnome-terminal": args = [terminal, "--", *command]
        elif name == "xfce4-terminal": args = [terminal, "--command", " ".join(command)]
        else: args = [terminal, "-e", " ".join(command)]
        subprocess.Popen(args, cwd=str(app), start_new_session=True)

    def close(self):
        if self._closing: return
        self._closing = True
        self.status.set("Cerrando servicios administrados…")
        def stop():
            try: self.runtime.shutdown()
            finally: self.after(0, self.destroy)
        threading.Thread(target=stop, daemon=True).start()


if __name__ == "__main__":
    NodeCoreGUI().mainloop()
