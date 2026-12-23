# ROME1 Offline-Werkzeugkasten

**Interaktive Offline-Web-App als einzelne HTML-Datei für Robotik & Mechatronik (ZHAW ROME1).**

`100 % Offline` · `Keine Installation` · `Kein Server / kein localhost` · `Einzeldatei (HTML + CSS + JS)` · `Hell-/Dunkel-Modus`

Das Tool fasst die zentralen Rechen-, Kontroll- und Visualisierungshilfen rund um **Orientierung, MDH-Kinematik, Rückwärtskinematik, Jacobi-Matrizen und Bahnplanung** in einer einzigen, direkt im Browser öffenbaren Datei zusammen — komplett ohne Internetverbindung, externe Bibliotheken oder Python-Setup.

---

## Inhalt

- [Schnellstart](#schnellstart)
- [Module im Überblick](#module-im-überblick)
- [Bedienung & Tastenkürzel](#bedienung--tastenkürzel)
- [Wichtige Konventionen & Hinweise](#wichtige-konventionen--hinweise)
- [Projektstruktur](#projektstruktur)
- [Optionales Python-Backup (`old/`)](#optionales-python-backup-old)
- [Für KI-Assistenten (`AGENTS.md`)](#für-ki-assistenten-agentsmd)
- [Browser-Kompatibilität & Hinweis](#browser-kompatibilität--hinweis)

---

## Schnellstart

### Direkt nutzen (empfohlen)
1. **`rome1_tool.html`** herunterladen (oder dieses Repository klonen).
2. Datei per **Doppelklick** im Browser öffnen — fertig.
3. Auf der Startseite den gewünschten **Aufgabentyp** wählen und Parameter direkt eingeben.

### Per Git klonen
```powershell
git clone https://github.com/<dein-user>/ZHAW_STt_ROME1.git
cd ZHAW_STt_ROME1
start rome1_tool.html
```

> [!NOTE]
> Die gesamte Anwendung läuft lokal über `file://`. Es werden weder ein Webserver (`localhost`), noch Python, noch externe CDNs oder Schriftarten geladen.

---

## Module im Überblick

| # | Modul | Highlights |
| :---: | :--- | :--- |
| **01** | **Orientierung & Rotationen** | Beliebige Euler-/Kardan-Sequenzen (intrinsisch & extrinsisch) inkl. Zwischenschritt, LaTeX-Export und 3D-Vorschau · Orthonormalitäts-Check (`SO(3)`) · Drehvektor ↔ Quaternion (Shepperd) ↔ Matrix · Testhelfer für eigene Rückrechnungsformeln |
| **02** | **Homogene Matrizen & MDH** | Editierbare MDH-Tabelle nach **J. Craig** · symbolische Ausmultiplikation inkl. Winkeladdition · freie homogene Kette · drehbare 3D-Roboter-Vorschau · automatischer Kreuzcheck **Homogen vs. MDH** |
| **03** | **Rückwärtskinematik (IK)** | Kosinussatz-Rechner mit massstäblicher SVG-Skizze · interaktives 2-Achs-Labor (Klicken/Ziehen im Arbeitsraum) · eigener serieller `FK → IK → FK`-Quadrantencheck · Parallel-IK-Nebenbedingungscheck |
| **04** | **Jacobi-Matrix & Singularitäten** | Symbolische partielle Ableitung `J = ∂x/∂q` · Determinante `det(J)` (1×1 bis 3×3) · numerischer Differenzen-Check (`h = 1e-6`) · Geschwindigkeits-Umrechnung `ẋ ↔ q̇` inkl. Singularitätswarnung & Pseudoinverse |
| **05** | **Bahnplanung & Profile** | Geschwindigkeitstrapez (inkl. Dreiecks-Fallunterscheidung, `x₁ < x₀`, asymmetrischem `a_dec < 0` und Weg-Check) · `sin²`-Profil · Polynom 5. Ordnung · Mehrachs-Synchronisation · interaktiver Zeit-Schieberegler `t` |
| **—** | **Kurzreferenz** | Kompakte Merkhilfen zu MDH vs. SDH, Vorzeichenkonventionen, Formelsammlungs-Korrekturen und Prüfungstipps |

<details>
<summary><strong>Details zu allen 6 Modulen aufklappen</strong></summary>

#### 01 • Orientierung, Rotationen & Quaternionen
- **Euler-Matrix (symbolisch & numerisch):** Auswahl beliebiger 3-Achsen-Sequenzen (`XYZ`, `ZYX`, `ZYZ`, `XZY`, …), Umschaltung zwischen intrinsisch (`R₁·R₂·R₃`) und extrinsisch (`R₃·R₂·R₁`), Zwischenschritt, Gesamtmatrix, kopierbarer LaTeX-Code und interaktives 3D-Koordinatensystem.
- **Achsen → Matrix & SO(3)-Check:** Eingabe über 3 Spaltenvektoren oder eine 3×3-Matrix. Prüft Spaltennormen, `Rᵀ·R = I` und `det(R) = +1` (Rechtssystem).
- **Drehvektor ↔ Quaternion ↔ Matrix:** Numerisch stabiles Shepperd-Verfahren inklusive Sonderfall `θ = 180°` und automatischer Rundungsfehler-Kontrolle.
- **Euler-Rückrechnung testen:** Prüft selbst eingegebene Formeln (`r11..r33`, `atan2`, `asin`, `acos`, `sqrt`) gegen 6 Zufallsmatrizen.

#### 02 • Homogene Transformationen & MDH (J. Craig)
- **MDH-Tabelle:** Zeilen beliebig hinzufügen, umsortieren und löschen; Winkel in Grad oder als Symbol (z. B. `q1`, `q2+90`), Längen als Zahl oder Symbol.
- **Homogene Kette:** Elementare `Trans_x/y/z`- und `Rot_x/y/z`-Schritte frei kombinieren.
- **Kreuzcheck:** Vergleicht beide Modelle an 5 zufälligen Zahlenkonfigurationen (`max|Δp|` und `max|ΔR|`).
- **3D-Vorschau:** Interaktive Stockfigur mit Koordinatensystemen an jedem Gelenk und am TCP.

#### 03 • Rückwärtskinematik-Check (IK)
- **Kosinussatz:** Berechnet `cos(α)`, `α` in rad/° und `180° − α` inkl. SVG-Dreieck und Reichweitenwarnung.
- **2-Achs-Labor (RR):** Zielpunkt direkt im Arbeitsraum ziehen; zeigt beide Ellbogen-Konfigurationen und den `FK`-Restfehler live an.
- **Eigener `FK → IK → FK`-Check:** Prüft eigene Formeln über alle 4 Quadranten.
- **Parallel-IK-Check:** Kontrolliert die Abstandsbedingungen (`d − L₂ = 0`) für geschlossene Zweiarmsysteme mit Skizze.

#### 04 • Jacobi-Matrix & Singularitäten
- Eigener sicherer Formel-Parser (kein `eval`) mit exakter symbolischer Ableitung `∂xᵢ/∂qⱼ`.
- Symbolische Determinante für 1×1 bis 3×3 sowie numerischer Vorwärtsdifferenzen-Check (`h = 1e-6`).
- Vorwärts- (`ẋ = J·q̇`) und Rückwärtsrechnung (`q̇ = J⁻¹·ẋ`) mit Singularitätswarnung bzw. Pseudoinverse bei nicht-quadratischem `J`.

#### 05 • Bahnplanung & Profile
- **Geschwindigkeitstrapez:** Automatische Erkennung von Trapez vs. Dreieck (`s` vs. `s_min`), Rückwärtsfahrt (`x₁ < x₀`), asymmetrischer Verzögerung (`a_dec < 0`) und Weg-Check.
- **`sin²`-Beschleunigungsprofil:** Mit und ohne Konstantphase.
- **Polynom 5. Ordnung:** Wahlweise aus fester Dauer `T` oder aus Grenzwerten (`v_max` / `a_max`).
- **Mehrachs-Synchronisation:** Bestimmt automatisch die langsamste Leitachse und skaliert alle übrigen Achsen auf gemeinsame Schaltzeiten mit überlagertem `v(t)`-Diagramm.

</details>

---

## Bedienung & Tastenkürzel

| Aktion | Steuerung |
| :--- | :--- |
| Zurück zur Aufgabentyp-Übersicht | <kbd>Esc</kbd> oder **← Übersicht** |
| Hell / Dunkel umschalten | Button oben rechts |
| 3D-Ansicht drehen / zoomen | Maus ziehen / Mausrad |
| LaTeX oder Matrix-Text übernehmen | Button **LaTeX kopieren** / **Matrix-Text kopieren** |
| Zeitpunkt `t` auf Plots untersuchen | Schieberegler über den `x(t)`-, `v(t)`-, `a(t)`-Diagrammen |
| 2-Achs-Zielpunkt setzen | Klick oder Ziehen direkt im Arbeitsraum-Canvas |

---

## Wichtige Konventionen & Hinweise

> [!WARNING]
> **Tippfehler in der Formelsammlung (`2024_ROME1_daengsam-1.pdf`, S. 3):**  
> Bei den Quaternionen steht dort irrtümlich `ε₃ = wₓ · sin(θ/2)`. Korrekt ist **`ε₃ = w_z · sin(θ/2)`** — in diesem Tool ist `w_z` korrekt umgesetzt.

> [!IMPORTANT]
> **MDH nach J. Craig ≠ Standard-DH (SDH):**  
> Alle Tabellen und Matrizen verwenden die Parameterreihenfolge `(αᵢ₋₁, aᵢ₋₁, θᵢ, dᵢ)` mit:
> ```text
> T_{i-1}^i = Rot_x(αᵢ₋₁) · Trans_x(aᵢ₋₁) · Rot_z(θᵢ) · Trans_z(dᵢ)
> ```

- **Vorzeichen in der Bahnplanung:** Die Verzögerung `a_dec` wird konsequent **negativ** übergeben (z. B. `-4.0`).
- **Offline-Einsatz:** Prüfe bei Prüfungen die jeweilige Wegleitung bezüglich lokalem Browser (`file://`).

---

## Projektstruktur

```text
.
├── rome1_tool.html        # Haupt-Tool (einzelne Offline-Datei)
├── README.md              # Diese Dokumentation
├── AGENTS.md              # Kontext & Regeln für KI-Assistenten
└── old/                   # Archivierte Python-Skripte & Tkinter-Launcher
    ├── 01_orientierung.py
    ├── 02_kinematik_mdh.py
    ├── 03_ik_check.py
    ├── 04_jacobi.py
    ├── 05_bahnplanung.py
    ├── launcher_gui.py
    └── start_launcher.bat
```

---

## Optionales Python-Backup (`old/`)

Für die normale Nutzung von `rome1_tool.html` wird **kein Python** benötigt. Falls du bei sehr komplexen symbolischen Vereinfachungen, Determinanten ab `4×4`, `sympy.solve(det(J) = 0)` oder einem Abgleich mit `roboticstoolbox` auf Python zurückgreifen möchtest, liegen die früheren Skripte im Ordner `old/`:

```powershell
pip install numpy sympy
python old/launcher_gui.py
```

*(Optional für den Zusatzcheck in `old/02_kinematik_mdh.py`: `roboticstoolbox-python`.)*

---

## Für KI-Assistenten (`AGENTS.md`)

Wenn du dieses Repository zusammen mit einem KI-Assistenten (z. B. Antigravity, Cursor, Claude Code, Codex, Copilot oder ChatGPT) nutzt, um eigene Roboter-Presets hinzuzufügen, Formeln zu prüfen oder das Tool zu erweitern, verweise den Assistenten einfach auf **[`AGENTS.md`](AGENTS.md)**.

Darin sind alle Konventionen (MDH nach Craig, Quaternion-Korrektur, `a_dec < 0`), die Offline-Regeln, die interne Struktur von `rome1_tool.html` und eine Prüf-Checkliste kompakt zusammengefasst.

---

## Browser-Kompatibilität & Hinweis

- Läuft in allen aktuellen Desktop-Browsern (Chrome, Edge, Firefox, Safari) direkt von der Festplatte.
- Nutzung auf eigene Verantwortung; Ergebnisse bei Bedarf kurz auf Plausibilität prüfen.
