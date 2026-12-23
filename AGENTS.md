# AGENTS.md — Leitfaden für KI-Assistenten

Diese Datei richtet sich an KI-Assistenten (z. B. Antigravity, Cursor, Claude Code, Codex, Copilot, ChatGPT), die Nutzer beim Verwenden, Erweitern oder Anpassen dieses Repositories unterstützen.

## 1. Projektüberblick

**ROME1 Offline-Werkzeugkasten** ist eine eigenständige, **100 % offline lauffähige Einzeldatei** (`rome1_tool.html`) für Robotik & Mechatronik (ZHAW ROME1).

```text
.
├── rome1_tool.html        # Haupt-App (HTML + CSS + Vanilla JS in einer Datei)
├── README.md              # Benutzer-Dokumentation (GitHub)
├── AGENTS.md              # Diese Anleitung für KI-Assistenten
└── old/                   # Optionales Python-Backup (SymPy/NumPy) & Tkinter-Launcher
    ├── 01_orientierung.py
    ├── 02_kinematik_mdh.py
    ├── 03_ik_check.py
    ├── 04_jacobi.py
    ├── 05_bahnplanung.py
    ├── launcher_gui.py
    └── start_launcher.bat
```

## 2. Verbindliche Regeln & Architektur-Vorgaben

1. **100 % Offline-Einzeldatei:**
   - Keine CDNs, keine externen Scripts/Styles/Schriften, keine `fetch()`-Aufrufe, kein Webserver, kein `localhost`.
   - Alles bleibt direkt über `file://` in `rome1_tool.html` ausführbar.
2. **Sicherheit:**
   - Niemals `eval()` oder `new Function()` für Benutzereingaben verwenden.
   - Nutze ausschliesslich den vorhandenen rekursiven Formel-Parser (`tokenize`, `parseExpr`, `evalAst`).
3. **Sprache & Stil:**
   - Alle deutschen Texte, Kommentare und UI-Labels in **Schweizer Standardrechtschreibung ohne Eszett** (`ss` statt `ß`).
4. **Neutrale Standardwerte:**
   - Beim Hinzufügen von Presets oder Demos nur **neutrale Beispielwerte** verwenden (keine konkreten Prüfungsaufgaben fest einbauen, ausser der Nutzer verlangt es ausdrücklich).

## 3. Fachliche Konventionen (nicht verletzen!)

| Bereich | Verbindliche Konvention | Häufige Fehlerquelle |
| :--- | :--- | :--- |
| **DH-Parameter** | **MDH nach J. Craig:** `(αᵢ₋₁, aᵢ₋₁, θᵢ, dᵢ)` mit `T_{i-1}^i = Rot_x(αᵢ₋₁) · Trans_x(aᵢ₋₁) · Rot_z(θᵢ) · Trans_z(dᵢ)` | Nicht mit Standard-DH (SDH) vermischen! |
| **Quaternionen** | Skalarzuerst `[ε₀, ε₁, ε₂, ε₃]`, Shepperd-Verfahren | In `2024_ROME1_daengsam-1.pdf` (S. 3) steht irrtümlich `ε₃ = wₓ·sin(θ/2)` — korrekt ist **`w_z·sin(θ/2)`**. |
| **Bahnplanung** | Verzögerung `a_dec` ist **immer negativ** (z. B. `-4.0`), `v_max > 0`, `a_acc > 0` | Positives `a_dec` muss eine klare Fehlermeldung liefern. |
| **Euler-Winkel** | Intrinsisch: `R₁·R₂·R₃` · Extrinsisch: `R₃·R₂·R₁` | Multiplikationsreihenfolge nicht vertauschen. |
| **Winkel-Einheiten** | UI-Eingaben in Euler/MDH/2R-IK in Grad (`°`), `parseExpr` / Jacobi / `atan2` in Radiant (`rad`) | Grad/Radiant bei neuen Features explizit beschriften. |

## 4. Interne Struktur von `rome1_tool.html`

- **UI-Helfer:** `$`, `$$`, `toast()`, `copyText()`, `renderMatrix()`, `renderNumMatrix()`, `showView(id)`, Theme-Toggle (`data-theme="light|dark"`).
- **CSS-Variablen:** Alle Farben laufen über `:root` und `[data-theme="dark"]` (`--accent`, `--accent-2`, `--surface`, `--border`, `--axis-x/y/z`, …). Keine fest kodierten Hell/Dunkel-Farben einführen.
- **Formel-Parser & AST-Differenziation:** `tokenize`, `parseExpr`, `evalAst`, `parseAssignments`, `collectVars`, `astToStr`, `simplifyAst`, `diffAst`.
- **Symbolische Trig-Engine (`Sym`):** Stellt lineare Kombinationen von Produkten aus Variablen und `cos(...)`/`sin(...)` dar; vereinfacht `sin²+cos² = 1`, Winkeladdition/-subtraktion sowie exakte Vielfache von `90°`.
- **Numerische Lineare Algebra:** `matMul`, `matT`, `det3`, `detN`, `solveLinear`, `invMat`, `pinvSolve`, `axisAngleToRot`, `rotToAxisAngle`, `axisAngleToQuat`, `quatToRot`, `rotToQuat`, `maxAbsDiff`, `normRad`.
- **3D-Canvas-Kamera:** `make3DCam(canvas, yaw, pitch, scale)` + `drawArrow2D(...)`.
- **ID-Präfixe der Module:**
  - `01 Orientierung`: `ori-*` (Euler), `chk-*` (SO(3)), `dq-*` (Drehvektor/Quaternion), `inv-*` (Rückrechnung)
  - `02 Kinematik/MDH`: `mdh-*` (Tabelle & 3D), `hom-*` (homogene Kette), `cmp-*` (Kreuzcheck)
  - `03 IK-Check`: `cos-*` (Kosinussatz), `ik2r-*` (2R-Labor), `ikc-*` (FK→IK→FK), `par-*` (Parallel-IK)
  - `04 Jacobi`: `jac-*`
  - `05 Bahnplanung`: `tr-*` (Trapez/Dreieck), `s2-*` (`sin²`), `p5-*` (Polynom 5. Ord.), `sy-*` (Sync)

## 5. Typische Aufgaben & Vorgehen

### Neues Modul oder neuen Tab hinzufügen
1. Im `home`-Grid eine `.nav-card` mit `data-view="<id>"` und passender `<section id="view-<id>" class="view">` anlegen (bzw. `.tab-btn[data-tab="<tab-id>"]` + `#tab-<tab-id>`).
2. Falls ein Canvas gezeichnet wird, die Render-Funktion in `showView()`, im Tab-Click-Handler und im Theme-Toggle aufrufen.
3. Initialisierungsaufruf ganz unten im IIFE ergänzen.

### Neues Preset ergänzen (z. B. MDH-Roboter oder Jacobi-Vorlage)
- In das jeweilige `<select>` eine `<option>` aufnehmen und im `change`-Listener sauber alle Zeilen/Felder befüllen, danach die zugehörige `run*()`-Funktion aufrufen.

### Komplexe symbolische Berechnungen ausserhalb des Browsers
- Wenn ein Term die JS-Engine sprengt (z. B. symbolische Determinante ab `4×4`, `sympy.solve`, Faktorisierung oder `roboticstoolbox`-Vergleich), auf die Skripte in `old/` verweisen (`python old/02_kinematik_mdh.py`, `python old/04_jacobi.py`, …).

## 6. Prüf-Checkliste nach jeder Änderung

Vor dem Abschliessen einer Änderung an `rome1_tool.html` oder `README.md` kurz prüfen:
- [ ] Keine Eszett (`ß`) in geänderten deutschen Texten/Kommentaren
- [ ] Keine externen `http://`/`https://`-URLs im HTML/JS/CSS
- [ ] Keine doppelten HTML-IDs und keine fehlenden `#id`-Referenzen in `$()`
- [ ] Alle `data-tab`- und `data-view`-Ziele existieren
- [ ] Klammern, Strings, Template-Literals und Regexes im `<script>` balanciert
- [ ] Hell- und Dunkelmodus sowie Canvas-Darstellungen kurz im Browser (`file://`) getestet

## 7. Hilfreicher Umgang mit Nutzern

- Erkläre Rechenwege knapp und nachvollziehbar, nutze passende Fachbegriffe (z. B. MDH nach Craig, Singularität, Quadrantencheck mit `atan2`).
- Verweise bei passenden Fragestellungen direkt auf das richtige Modul/den richtigen Tab in `rome1_tool.html`.
- Halte Antworten bei deutschen Fragen strikt in Schweizer Standardrechtschreibung (`ss` statt `ß`).
