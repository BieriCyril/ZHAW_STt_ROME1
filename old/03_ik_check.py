"""
03_ik_check.py - Rueckwaertskinematik-Pruefhelfer (seriell & parallel)
ZHAW ROME1 (Offline-Nutzung in VS Code, kein Browser noetig)

Idee fuer die Pruefung:
  Die IK-Gleichungen (Kosinussatz, atan2, Vorzeichen der Winkelpfeile) leitest du
  schnell auf Papier her. Dieses Skript prueft in Sekunden, ob deine Formel:
    1) alle Vorzeichen und Quadranten (X < 0, Y < 0) richtig trifft,
    2) beide Konfigurationen (z. B. Ellbogen oben/unten) sauber findet,
    3) bei Parallelrobotern alle Armlaengen-Nebenbedingungen erfuellt.
"""

import numpy as np


# ------------------------------------------------------------------------------
# 1. Winkel- und Trigonometrie-Helfer
# ------------------------------------------------------------------------------
def normiere_rad(winkel):
    """Bringt einen Winkel in Radiant in den Bereich (-pi, pi]."""
    return float((winkel + np.pi) % (2.0 * np.pi) - np.pi)


def deg(winkel_rad):
    """Kurzhilfe zur Ausgabe in Grad."""
    return float(np.degrees(winkel_rad))


def kosinussatz_winkel(gegenueber, seite_b, seite_c):
    """
    Berechnet den Winkel (rad) gegenueber von 'gegenueber' im Dreieck:
        gegenueber^2 = seite_b^2 + seite_c^2 - 2*seite_b*seite_c*cos(alpha)
    Wirft eine klare Warnung, falls der Punkt ausserhalb der Reichweite liegt.
    """
    nenner = 2.0 * seite_b * seite_c
    if abs(nenner) < 1e-12:
        raise ValueError("Seitenlaengen duerfen nicht 0 sein.")
    cos_val = (seite_b**2 + seite_c**2 - gegenueber**2) / nenner
    if cos_val < -1.0 - 1e-9 or cos_val > 1.0 + 1e-9:
        raise ValueError(f"Punkt nicht erreichbar! cos(winkel) = {cos_val:.4f} (ausserhalb [-1, 1]).")
    return float(np.arccos(np.clip(cos_val, -1.0, 1.0)))


# ------------------------------------------------------------------------------
# 2. Kreuzcheck fuer serielle Roboter: q_soll -> FK -> Ziel -> IK -> FK
# ------------------------------------------------------------------------------
def check_serielle_ik(fk_func, ik_func, test_q_liste, tol=1e-7, namen=None):
    """
    fk_func(q)       -> liefert Zielposition (z. B. np.array([x, y])) oder Matrix
    ik_func(ziel)    -> liefert Liste von Loesungskonfigurationen [q_lsg1, q_lsg2, ...]
    test_q_liste     -> Liste von Test-Gelenkvektoren (in rad)
    """
    print("\n=== Serieller IK-Kreuzcheck (FK -> IK -> FK) ===")
    alle_ok = True
    for i, q_soll in enumerate(test_q_liste):
        q_soll = np.asarray(q_soll, dtype=float)
        ziel = np.asarray(fk_func(q_soll), dtype=float)
        loesungen = ik_func(ziel)

        if not loesungen:
            print(f"Test {i+1}: KEINE IK-Loesung gefunden fuer Ziel={np.round(ziel, 4)}")
            alle_ok = False
            continue

        # Pruefe, ob jede gelieferte Loesung tatsaechlich das Ziel trifft
        fehler_fk = []
        trifft_q_soll = False
        for q_lsg in loesungen:
            q_lsg = np.asarray(q_lsg, dtype=float)
            ziel_ist = np.asarray(fk_func(q_lsg), dtype=float)
            fehler_fk.append(float(np.max(np.abs(ziel - ziel_ist))))
            diff_q = np.array([normiere_rad(a - b) for a, b in zip(q_lsg, q_soll)])
            if np.max(np.abs(diff_q)) < tol:
                trifft_q_soll = True

        max_fk_err = max(fehler_fk)
        ok = (max_fk_err < tol) and trifft_q_soll
        alle_ok = alle_ok and ok
        q_txt = ", ".join(f"{n}={deg(v):.1f}" for n, v in zip(namen, q_soll)) if namen else str(np.round(np.degrees(q_soll), 1))
        print(
            f"Test {i+1} [{q_txt} deg]: ziel={np.round(ziel, 3)} | "
            f"{len(loesungen)} Lsg. | max FK-Fehler={max_fk_err:.2e} | "
            f"Originalwinkel enthalten={trifft_q_soll} | OK={ok}"
        )

    print(f"=> Gesamtergebnis: {'ALLE OK' if alle_ok else 'PRUEFEN!'}")
    return alle_ok


# ------------------------------------------------------------------------------
# 3. Kreuzcheck fuer Parallelroboter (Armlaengen-/Abstandsbedingung pruefen)
# ------------------------------------------------------------------------------
def check_parallele_ik(ik_func, nebenbedingungen_func, test_ziele, tol=1e-7):
    """
    Fuer geschlossene Ketten (z. B. ebene Parallelkinematik, Delta, Hexapod):
      ik_func(ziel)                 -> gibt Gelenkwinkel/-laengen zurueck
      nebenbedingungen_func(ziel, q)-> gibt dict {"Name": abweichung_vom_soll} zurueck
                                       (z. B. {"Distanz_Arm1": dist1 - L2, ...})
    """
    print("\n=== Paralleler IK-Kreuzcheck (Geometrie / Laengenbedingungen) ===")
    alle_ok = True
    for i, ziel in enumerate(test_ziele):
        try:
            q_lsg = ik_func(ziel)
            residuen = nebenbedingungen_func(ziel, q_lsg)
            max_err = max(abs(v) for v in residuen.values())
            ok = max_err < tol
            alle_ok = alle_ok and ok
            res_txt = ", ".join(f"{k}={v:.2e}" for k, v in residuen.items())
            print(f"Ziel {i+1} {ziel}: q={np.round(np.degrees(q_lsg), 2)} deg | {res_txt} | OK={ok}")
        except ValueError as err:
            print(f"Ziel {i+1} {ziel}: Nicht erreichbar ({err})")
            alle_ok = False

    print(f"=> Gesamtergebnis: {'ALLE OK' if alle_ok else 'PRUEFEN!'}")
    return alle_ok


# ==============================================================================
# DEMO: STANDARD 2-ACHS-ARM (SERIELL) - HIER DEINE EIGENE FORMEL EINSETZEN
# ==============================================================================
if __name__ == "__main__":
    L1 = 1.0
    L2 = 0.8

    def demo_fk_2r(q):
        q1, q2 = q
        x = L1 * np.cos(q1) + L2 * np.cos(q1 + q2)
        y = L1 * np.sin(q1) + L2 * np.sin(q1 + q2)
        return np.array([x, y])

    def demo_ik_2r(xy):
        x, y = xy
        r = float(np.hypot(x, y))
        # Kosinussatz liefert Innenwinkel; q2 hat zwei Vorzeichen (Ellbogen unten/oben)
        q2_abs = np.pi - kosinussatz_winkel(r, L1, L2)
        loesungen = []
        for q2 in (q2_abs, -q2_abs):
            phi = np.arctan2(y, x)
            psi = np.arctan2(L2 * np.sin(q2), L1 + L2 * np.cos(q2))
            q1 = normiere_rad(phi - psi)
            loesungen.append(np.array([q1, normiere_rad(q2)]))
        return loesungen

    test_winkel = [
        [np.radians(30),  np.radians(45)],    # Quadrant I
        [np.radians(130), np.radians(-60)],   # Quadrant II (X < 0!)
        [np.radians(-145), np.radians(110)],  # Quadrant III (X < 0, Y < 0!)
        [np.radians(-35), np.radians(-90)],   # Quadrant IV
    ]
    check_serielle_ik(demo_fk_2r, demo_ik_2r, test_winkel, namen=["q1", "q2"])

    # Beispiel fuer unerreichbaren Punkt
    print("\n=== Reichweitentest ===")
    try:
        demo_ik_2r([2.5, 0.0])
    except ValueError as e:
        print("Erwartete Warnung:", e)
