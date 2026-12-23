"""
launcher_gui.py - Mini-GUI zum schnellen Starten und Oeffnen der ROME1-Skripte
ZHAW ROME1 (100% offline, reine Python-Standardbibliothek - kein pip install noetig)

Start:
  - Doppelklick auf start_launcher.bat (Windows)
  - oder im Terminal: python launcher_gui.py
"""

import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

SKRIPTE = [
    ("01_orientierung.py", "01 Orientierung", "Rx/Ry/Rz, Euler (symbolisch), Drehvektor, Quaternionen, Orthonormalitaet"),
    ("02_kinematik_mdh.py", "02 Kinematik & MDH", "Homogene 4x4-Matrizen, MDH nach Craig, Kettenmultiplikation, Kreuzcheck"),
    ("03_ik_check.py", "03 IK-Check", "Kosinussatz, atan2-/Quadranten-Test (seriell & parallel)"),
    ("04_jacobi.py", "04 Jacobi & Singularitaeten", "Symbolisches J = dx/dq, det(J), Singularitaeten, Differenzen-Check"),
    ("05_bahnplanung.py", "05 Bahnplanung", "Trapez vs. Dreieck, x1 < x0, sin^2, Polynom 5. Ord., Sync"),
]


def finde_python_befehl():
    """Findet einen ausfuehrbaren Python-Interpreter (auch wenn als .exe gebaut)."""
    if not getattr(sys, "frozen", False):
        return [sys.executable]
    for kandidat in ("python", "python3"):
        pfad = shutil.which(kandidat)
        if pfad:
            return [pfad]
    if shutil.which("py"):
        return [shutil.which("py"), "-3"]
    return ["python"]


def erstelle_prozess_flags():
    """Verhindert unter Windows das Aufblitzen eines Konsolenfensters."""
    if sys.platform.startswith("win"):
        return getattr(subprocess, "CREATE_NO_WINDOW", 0)
    return 0


class Rome1LauncherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ROME1 Pruefung - Skript-Launcher (Offline)")
        self.geometry("1080x660")
        self.minsize(820, 520)

        self.aktiver_prozess = None
        self.output_queue = queue.Queue()
        self.ausgewaehltes_skript = tk.StringVar(value=SKRIPTE[0][0])
        self.status_var = tk.StringVar(value="Bereit")
        self.skript_buttons = {}

        self._baue_ui()
        self._aktualisiere_info(SKRIPTE[0][0])
        self.after(80, self._leere_queue)
        self.protocol("WM_DELETE_WINDOW", self._beim_schliessen)

    def _baue_ui(self):
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            try:
                style.theme_use("vista" if sys.platform.startswith("win") else "clam")
            except tk.TclError:
                style.theme_use("clam")

        # Kopfzeile
        header = ttk.Frame(self, padding=(12, 10, 12, 6))
        header.pack(fill="x")

        ttk.Label(
            header,
            text="ROME1 Offline-Werkzeugkasten",
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left")

        ttk.Label(
            header,
            text=f"Ordner: {BASE_DIR}",
            foreground="#555555",
        ).pack(side="left", padx=(14, 0))

        ttk.Button(header, text="README oeffnen", command=self._oeffne_readme).pack(side="right", padx=(6, 0))
        ttk.Button(header, text="Ordner oeffnen", command=self._oeffne_ordner).pack(side="right", padx=(6, 0))
        ttk.Button(header, text="Pakete pruefen", command=self._pruefe_pakete).pack(side="right")

        ttk.Separator(self, orient="horizontal").pack(fill="x")

        # Hauptbereich
        main = ttk.Panedwindow(self, orient="horizontal")
        main.pack(fill="both", expand=True, padx=12, pady=10)

        # Linke Spalte: Skriptauswahl
        links = ttk.Frame(main, padding=(0, 0, 8, 0))
        main.add(links, weight=0)

        ttk.Label(links, text="Skripte (Klick = auswaehlen, Doppelklick = starten)", font=("Segoe UI", 9, "bold")).pack(
            anchor="w", pady=(0, 6)
        )

        for dateiname, titel, _ in SKRIPTE:
            btn = ttk.Radiobutton(
                links,
                text=f"{titel}  ({dateiname})",
                variable=self.ausgewaehltes_skript,
                value=dateiname,
                command=lambda d=dateiname: self._aktualisiere_info(d),
            )
            btn.pack(fill="x", anchor="w", pady=3)
            btn.bind("<Double-Button-1>", lambda _e, d=dateiname: self._waehle_und_starte(d))
            self.skript_buttons[dateiname] = btn

        ttk.Separator(links, orient="horizontal").pack(fill="x", pady=10)

        self.info_label = ttk.Label(links, text="", wraplength=280, justify="left", foreground="#333333")
        self.info_label.pack(fill="x", anchor="w", pady=(0, 12))

        # Aktionsbuttons links
        self.btn_run = ttk.Button(links, text="▶  Ausfuehren", command=self._starte_ausgewaehlt)
        self.btn_run.pack(fill="x", pady=3)

        self.btn_stop = ttk.Button(links, text="■  Stopp", command=self._stoppe_prozess, state="disabled")
        self.btn_stop.pack(fill="x", pady=3)

        ttk.Button(links, text="In VS Code oeffnen", command=self._oeffne_in_vscode).pack(fill="x", pady=(10, 3))
        ttk.Button(links, text="Im Terminal starten", command=self._starte_im_terminal).pack(fill="x", pady=3)

        ttk.Label(
            links,
            text=(
                "Tipp:\n"
                "Werte im jeweiligen Skript ganz unten\n"
                "unter 'if __name__ == \"__main__\":'\n"
                "anpassen, speichern und hier starten.\n\n"
                "Tastenkuerzel: F5 = Ausfuehren"
            ),
            foreground="#666666",
            font=("Segoe UI", 8),
            justify="left",
        ).pack(anchor="w", pady=(16, 0))

        # Rechte Spalte: Ausgabe mit Scrollbars (kein Zeilenumbruch fuer saubere Matrizen!)
        rechts = ttk.Frame(main)
        main.add(rechts, weight=1)

        out_bar = ttk.Frame(rechts)
        out_bar.pack(fill="x", pady=(0, 4))
        ttk.Label(out_bar, text="Ausgabe", font=("Segoe UI", 9, "bold")).pack(side="left")
        ttk.Button(out_bar, text="Kopieren", command=self._kopiere_ausgabe).pack(side="right", padx=(6, 0))
        ttk.Button(out_bar, text="Leeren", command=self._leere_ausgabe).pack(side="right")

        text_frame = ttk.Frame(rechts)
        text_frame.pack(fill="both", expand=True)

        mono_font = ("Consolas", 10) if sys.platform.startswith("win") else ("DejaVu Sans Mono", 10)
        self.output_text = tk.Text(
            text_frame,
            wrap="none",
            font=mono_font,
            bg="#1e1e1e",
            fg="#eaeaea",
            insertbackground="#eaeaea",
            relief="flat",
            padx=8,
            pady=8,
        )
        y_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=self.output_text.yview)
        x_scroll = ttk.Scrollbar(text_frame, orient="horizontal", command=self.output_text.xview)
        self.output_text.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)

        self.output_text.grid(row=0, column=0, sticky="nsew")
        y_scroll.grid(row=0, column=1, sticky="ns")
        x_scroll.grid(row=1, column=0, sticky="ew")
        text_frame.rowconfigure(0, weight=1)
        text_frame.columnconfigure(0, weight=1)

        # Statuszeile
        status_bar = ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w", padding=(10, 3))
        status_bar.pack(fill="x", side="bottom")

        self.bind("<F5>", lambda _e: self._starte_ausgewaehlt())

    def _aktualisiere_info(self, dateiname):
        for name, titel, beschr in SKRIPTE:
            if name == dateiname:
                pfad = BASE_DIR / name
                status = "vorhanden" if pfad.exists() else "FEHLT in diesem Ordner!"
                self.info_label.configure(text=f"{titel}\n{beschr}\n\nDatei: {name} ({status})")
                return

    def _waehle_und_starte(self, dateiname):
        self.ausgewaehltes_skript.set(dateiname)
        self._aktualisiere_info(dateiname)
        self._starte_ausgewaehlt()

    def _schreibe(self, text):
        self.output_text.insert("end", text)
        self.output_text.see("end")

    def _leere_ausgabe(self):
        self.output_text.delete("1.0", "end")

    def _kopiere_ausgabe(self):
        inhalt = self.output_text.get("1.0", "end-1c")
        self.clipboard_clear()
        self.clipboard_append(inhalt)
        self.status_var.set("Ausgabe in Zwischenablage kopiert.")

    def _starte_befehl_in_thread(self, befehl, titel):
        if self.aktiver_prozess is not None and self.aktiver_prozess.poll() is None:
            messagebox.showinfo("Laeuft noch", "Bitte zuerst den laufenden Prozess abwarten oder stoppen.")
            return

        self._leere_ausgabe()
        self._schreibe(f">>> {titel}\n\n")
        self.status_var.set(f"Laeuft: {titel} ...")
        self.btn_run.configure(state="disabled")
        self.btn_stop.configure(state="normal")

        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        def worker():
            try:
                proc = subprocess.Popen(
                    befehl,
                    cwd=str(BASE_DIR),
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    env=env,
                    creationflags=erstelle_prozess_flags(),
                )
                self.aktiver_prozess = proc
                for zeile in proc.stdout:
                    self.output_queue.put(("text", zeile))
                rc = proc.wait()
                self.output_queue.put(("done", (titel, rc)))
            except Exception as err:
                self.output_queue.put(("text", f"\nFEHLER beim Starten: {err}\n"))
                self.output_queue.put(("done", (titel, -1)))

        threading.Thread(target=worker, daemon=True).start()

    def _starte_ausgewaehlt(self):
        dateiname = self.ausgewaehltes_skript.get()
        pfad = BASE_DIR / dateiname
        if not pfad.exists():
            messagebox.showerror("Datei fehlt", f"{pfad}\nwurde nicht gefunden.")
            return
        cmd = finde_python_befehl() + [str(pfad)]
        self._starte_befehl_in_thread(cmd, dateiname)

    def _pruefe_pakete(self):
        snippet = (
            "import sys\n"
            "print('Python:', sys.version.split()[0], '(', sys.executable, ')')\n"
            "for pkg in ['numpy', 'sympy', 'roboticstoolbox']:\n"
            "    try:\n"
            "        m = __import__(pkg)\n"
            "        ver = getattr(m, '__version__', 'installiert')\n"
            "        print(f'  OK    {pkg}: {ver}')\n"
            "    except ImportError:\n"
            "        hint = '(optional)' if pkg == 'roboticstoolbox' else '(FEHLT -> pip install ' + pkg + ')'\n"
            "        print(f'  FEHLT {pkg} {hint}')\n"
        )
        cmd = finde_python_befehl() + ["-c", snippet]
        self._starte_befehl_in_thread(cmd, "Paket-Check")

    def _stoppe_prozess(self):
        if self.aktiver_prozess is not None and self.aktiver_prozess.poll() is None:
            self.aktiver_prozess.terminate()
            self._schreibe("\n[Prozess durch Benutzer gestoppt.]\n")
            self.status_var.set("Gestoppt")

    def _leere_queue(self):
        try:
            while True:
                typ, payload = self.output_queue.get_nowait()
                if typ == "text":
                    self._schreibe(payload)
                elif typ == "done":
                    titel, rc = payload
                    self.aktiver_prozess = None
                    self.btn_run.configure(state="normal")
                    self.btn_stop.configure(state="disabled")
                    if rc == 0:
                        self.status_var.set(f"Fertig (OK): {titel}")
                    else:
                        self.status_var.set(f"Beendet mit Code {rc}: {titel}")
        except queue.Empty:
            pass
        self.after(80, self._leere_queue)

    def _oeffne_in_vscode(self):
        pfad = BASE_DIR / self.ausgewaehltes_skript.get()
        if not pfad.exists():
            messagebox.showerror("Datei fehlt", f"{pfad}\nwurde nicht gefunden.")
            return
        code_bin = shutil.which("code") or shutil.which("code.cmd")
        if code_bin:
            subprocess.Popen([code_bin, str(pfad)], cwd=str(BASE_DIR))
            self.status_var.set(f"In VS Code geoeffnet: {pfad.name}")
        elif sys.platform.startswith("win"):
            os.startfile(str(pfad))
            self.status_var.set(f"VS Code CLI nicht gefunden - mit Standard-App geoeffnet: {pfad.name}")
        else:
            messagebox.showinfo("VS Code nicht gefunden", f"Bitte manuell oeffnen:\n{pfad}")

    def _starte_im_terminal(self):
        pfad = BASE_DIR / self.ausgewaehltes_skript.get()
        if not pfad.exists():
            messagebox.showerror("Datei fehlt", f"{pfad}\nwurde nicht gefunden.")
            return
        if sys.platform.startswith("win"):
            subprocess.Popen(
                ["cmd", "/k"] + finde_python_befehl() + [str(pfad)],
                cwd=str(BASE_DIR),
                creationflags=getattr(subprocess, "CREATE_NEW_CONSOLE", 0),
            )
        elif sys.platform == "darwin":
            subprocess.Popen(["open", "-a", "Terminal", str(pfad)])
        else:
            self._starte_ausgewaehlt()
        self.status_var.set(f"Im Terminal gestartet: {pfad.name}")

    def _oeffne_ordner(self):
        if sys.platform.startswith("win"):
            os.startfile(str(BASE_DIR))
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(BASE_DIR)])
        else:
            subprocess.Popen(["xdg-open", str(BASE_DIR)])

    def _oeffne_readme(self):
        readme = BASE_DIR / "README.md"
        if not readme.exists():
            messagebox.showinfo("README fehlt", "README.md wurde in diesem Ordner nicht gefunden.")
            return
        code_bin = shutil.which("code") or shutil.which("code.cmd")
        if code_bin:
            subprocess.Popen([code_bin, str(readme)], cwd=str(BASE_DIR))
        elif sys.platform.startswith("win"):
            os.startfile(str(readme))
        else:
            subprocess.Popen(["xdg-open", str(readme)])

    def _beim_schliessen(self):
        if self.aktiver_prozess is not None and self.aktiver_prozess.poll() is None:
            self.aktiver_prozess.terminate()
        self.destroy()


if __name__ == "__main__":
    app = Rome1LauncherApp()
    app.mainloop()
