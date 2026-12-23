# ROME1 Offline-Werkzeugkasten (ZHAW)

Interaktives **Offline-Browser-Tool** als einzelne HTML-Datei (**`rome1_tool.html`**) für Robotik und Mechatronik (ROME1).

- **100 % offline:** kein Internet, kein Server, kein `localhost`, keine Installation, keine externen Bibliotheken oder Schriftarten.
- **Direkt startbar:** einfach `rome1_tool.html` doppelt anklicken und im Browser öffnen.

---

## Schnellstart

1. **`rome1_tool.html`** per Doppelklick in einem modernen Browser öffnen (Chrome, Edge, Firefox oder Safari).
2. Auf der Startseite den gewünschten **Aufgabentyp** anklicken.
3. Parameter direkt eingeben — Matrizen, Checks, Kennwerte und Diagramme aktualisieren sich sofort lokal.

### Bedienung & Tastenkürzel
- **`Esc`** oder Klick auf das Logo / **← Übersicht**: zurück zur Aufgabentyp-Auswahl.
- **Hell / Dunkel**: Umschalter oben rechts für angenehmes Arbeiten in jeder Umgebung.
- **3D-Vorschau (Orientierung & MDH):** mit der Maus ziehen zum Drehen, Mausrad zum Zoomen.
- **Kopier-Buttons:** LaTeX-Code oder Matrix-Text direkt in die Zwischenablage kopieren.
- **Zeit-Schieberegler `t` (Bahnplanung):** zeigt Position `x(t)`, Geschwindigkeit `v(t)` und Beschleunigung `a(t)` live auf den Diagrammen.

---

## Enthaltene Module

| Modul | Funktionen |
| :--- | :--- |
| **01 • Orientierung & Rotationen** | Elementarmatrizen `Rx`/`Ry`/`Rz`, beliebige Euler-/Kardan-Sequenz (intrinsisch & extrinsisch) inkl. Zwischenschritt, LaTeX-Ausgabe und 3D-Koordinatensystem; Orthonormalitäts-Check (`SO(3)`); Drehvektor ↔ Quaternion (Shepperd, inkl. Sonderfall 180°) ↔ Matrix; Testhelfer für eigene Euler-Rückrechnungsformeln. |
| **02 • Homogene Matrizen & MDH (J. Craig)** | Dynamische MDH-Tabelle `(αᵢ₋₁, aᵢ₋₁, θᵢ, dᵢ)` mit symbolischer Ausmultiplikation, Einzelmatrizen, `p_TCP` und interaktiver 3D-Roboter-Vorschau; freie homogene Transformationskette; automatischer numerischer Kreuzcheck **Homogen vs. MDH** (5 Zufallstests). |
| **03 • Rückwärtskinematik-Check (IK)** | Kosinussatz-Rechner mit massstäblicher SVG-Dreiecksskizze und Reichweitenwarnung; interaktives 2-Achs-IK-Labor (Zielpunkt anklicken/ziehen); eigener serieller `FK → IK → FK`-Check über alle 4 Quadranten; Nebenbedingungscheck für Parallelroboter. |
| **04 • Jacobi-Matrix & Singularitäten** | Symbolische partielle Ableitung `J = ∂x/∂q`, Determinante `det(J)` (1×1 bis 3×3), numerischer Differenzen-Check (`h = 1e-6`), Geschwindigkeits-Umrechnung `ẋ ↔ q̇` inkl. Singularitätswarnung und Pseudoinverse. |
| **05 • Bahnplanung & Profile** | Geschwindigkeitstrapez inkl. automatischer Dreiecks-Fallunterscheidung, Rückwärtsfahrt (`x₁ < x₀`), asymmetrischer Verzögerung (`a_dec < 0`) und Weg-Check; `sin²`-Profil; Polynom 5. Ordnung (aus `T` oder `v_max`/`a_max`); Mehrachs-Synchronisation mit überlagertem `v(t)`-Diagramm. |
| **Kurzreferenz** | Kompakte Merkhilfen zu MDH vs. SDH, Vorzeichenkonventionen, Korrekturen der Formelsammlung und Prüfungstipps. |

---

## Wichtige Konventionen & Hinweise

- **MDH statt SDH:** Das Tool nutzt die **modifizierte Denavit-Hartenberg-Konvention nach J. Craig** (`αᵢ₋₁, aᵢ₋₁, θᵢ, dᵢ`):
  `T_{i-1}^i = Rot_x(αᵢ₋₁) · Trans_x(aᵢ₋₁) · Rot_z(θᵢ) · Trans_z(dᵢ)`.
- **Korrektur Formelsammlung (S. 3, Quaternionen):** In `2024_ROME1_daengsam-1.pdf` steht dort irrtümlich `ε₃ = wₓ · sin(θ/2)`. Korrekt ist **`ε₃ = w_z · sin(θ/2)`** (im Tool korrekt umgesetzt).
- **Verzögerung in der Bahnplanung:** `a_dec` wird konsequent **negativ** eingegeben (z. B. `-4.0`).
- **30-Sekunden-Regel:** Dauert das Eintippen länger als ca. 30 Sekunden, rechne von Hand und nutze das Tool nur zur Kontrolle.
- **Prüfungsregeln beachten:** Prüfe vor der Prüfung die aktuelle Wegleitung, ob ein lokaler Browser für reine Offline-Dateien (`file://`) zugelassen ist.

---

## Ordnerstruktur

```text
.
├── rome1_tool.html        # Haupt-Tool (einzelne Offline-Datei, alles enthalten)
├── README.md              # Diese Anleitung
└── old/                   # Archivierte Python-Skripte, Tkinter-Launcher & interne Notizen
    ├── 01_orientierung.py
    ├── 02_kinematik_mdh.py
    ├── 03_ik_check.py
    ├── 04_jacobi.py
    ├── 05_bahnplanung.py
    ├── launcher_gui.py
    ├── start_launcher.bat
    └── KONTEXT.md
```

### Optionales Python-Backup (`old/`)
Für die normale Nutzung wird Python **nicht** benötigt. Falls du bei sehr komplexen symbolischen Ausdrücken, Determinanten ab 4×4 oder für einen Abgleich mit `roboticstoolbox` auf SymPy/NumPy zurückgreifen möchtest, liegen die früheren Skripte sowie der Tkinter-Launcher unverändert im Ordner `old/`:

```powershell
pip install numpy sympy
python old/launcher_gui.py
```

---

## Hinweis zur Veröffentlichung (Release)
Für ein besonders schlankes Release reichen **`rome1_tool.html`** und **`README.md`**. Den Ordner `old/` kannst du vor dem Veröffentlichen bei Bedarf archivieren oder entfernen — **`KONTEXT.md`** war nur eine interne Übergabedatei und wird für das Tool nicht benötigt.
