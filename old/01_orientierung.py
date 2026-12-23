"""
01_orientierung.py - Werkzeugkasten fuer Orientierung, Rotationen & Quaternionen
ZHAW ROME1 (Offline-Nutzung in VS Code, kein Browser noetig)

Benoetigte Pakete: sympy, numpy
Ausfuehren: In VS Code einfach auf "Play" druecken.
"""

import numpy as np
import sympy as sp


# ------------------------------------------------------------------------------
# 1. Symbolische Elementardrehmatrizen
# ------------------------------------------------------------------------------
def Rx(winkel):
    c, s = sp.cos(winkel), sp.sin(winkel)
    return sp.Matrix([
        [1, 0,  0],
        [0, c, -s],
        [0, s,  c],
    ])


def Ry(winkel):
    c, s = sp.cos(winkel), sp.sin(winkel)
    return sp.Matrix([
        [ c, 0, s],
        [ 0, 1, 0],
        [-s, 0, c],
    ])


def Rz(winkel):
    c, s = sp.cos(winkel), sp.sin(winkel)
    return sp.Matrix([
        [c, -s, 0],
        [s,  c, 0],
        [0,  0, 1],
    ])


ACHSE_ZU_ROT = {"X": Rx, "Y": Ry, "Z": Rz}


# ------------------------------------------------------------------------------
# 2. Beliebige Euler- / Kardanwinkel-Multiplikation (mit Zwischenschritten)
# ------------------------------------------------------------------------------
def euler_matrix(reihenfolge, winkel, intrinsisch=True, zeige_schritte=True):
    """
    Berechnet die symbolische 3x3-Rotationsmatrix fuer eine beliebige Sequenz
    aus 3 Achsen, z. B. "XYZ", "ZYZ", "XZY" oder "ZYX".

    intrinsisch=True  -> Drehungen um die jeweils MITGEDREHTEN Achsen
                         (Reihenfolge: R_a(w1) * R_b(w2) * R_c(w3))
    intrinsisch=False -> Drehungen um die FESTEN Basisachsen
                         (Reihenfolge: R_c(w3) * R_b(w2) * R_a(w1))
    """
    seq = reihenfolge.upper().strip()
    if len(seq) != 3 or any(ch not in ACHSE_ZU_ROT for ch in seq):
        raise ValueError("reihenfolge muss 3 Zeichen aus X, Y, Z enthalten, z. B. 'XYZ'.")
    if len(winkel) != 3:
        raise ValueError("winkel muss genau 3 Symbole oder Zahlen enthalten.")

    R1 = ACHSE_ZU_ROT[seq[0]](winkel[0])
    R2 = ACHSE_ZU_ROT[seq[1]](winkel[1])
    R3 = ACHSE_ZU_ROT[seq[2]](winkel[2])

    if zeige_schritte:
        modus = "intrinsisch (mitgedreht)" if intrinsisch else "extrinsisch (feste Basis)"
        print(f"\n=== Euler-Matrix {seq[0]}-{seq[1]}-{seq[2]} [{modus}] ===")
        print(f"Winkel: {winkel[0]}, {winkel[1]}, {winkel[2]}")

    if intrinsisch:
        R12 = sp.simplify(R1 * R2)
        if zeige_schritte:
            print(f"\nZwischenschritt R_{seq[0]}({winkel[0]}) * R_{seq[1]}({winkel[1]}):")
            sp.pprint(R12)
        R_ges = sp.simplify(R12 * R3)
    else:
        R32 = sp.simplify(R3 * R2)
        if zeige_schritte:
            print(f"\nZwischenschritt R_{seq[2]}({winkel[2]}) * R_{seq[1]}({winkel[1]}):")
            sp.pprint(R32)
        R_ges = sp.simplify(R32 * R1)

    if zeige_schritte:
        print("\nGesamte Rotationsmatrix R:")
        sp.pprint(R_ges)
        print("\nLaTeX-Darstellung (optional):")
        print(sp.latex(R_ges))

    return R_ges


# ------------------------------------------------------------------------------
# 3. Matrix aus abgelesenen Achsen + Orthonormalitaets-Check
# ------------------------------------------------------------------------------
def matrix_aus_achsen(x1_in_0, y1_in_0, z1_in_0):
    """
    Setzt 3 Spaltenvektoren (Einheitsachsen von System 1 in Basis 0) zu R_0_1 zusammen.
    Prueft automatisch auf Rechtssystem und Orthonormalitaet.
    """
    R = np.column_stack([
        np.asarray(x1_in_0, dtype=float),
        np.asarray(y1_in_0, dtype=float),
        np.asarray(z1_in_0, dtype=float),
    ])
    check_orthonormal(R, name="matrix_aus_achsen")
    return R


def check_orthonormal(R_num, tol=1e-6, name="R"):
    """Prueft, ob eine 3x3-Matrix eine gueltige Rotationsmatrix (SO(3)) ist."""
    R = np.asarray(R_num, dtype=float)
    if R.shape != (3, 3):
        raise ValueError(f"{name} muss Form (3, 3) haben, hat aber {R.shape}.")

    laengen = np.linalg.norm(R, axis=0)
    spalten_ok = np.allclose(laengen, 1.0, atol=tol)
    ortho_ok = np.allclose(R.T @ R, np.eye(3), atol=tol)
    det_val = float(np.linalg.det(R))
    det_ok = np.isclose(det_val, 1.0, atol=tol)

    gueltig = spalten_ok and ortho_ok and det_ok
    print(f"\n=== Orthonormalitaets-Check fuer {name} ===")
    print(f"Spaltenlaengen: {np.round(laengen, 6)}  (OK: {spalten_ok})")
    print(f"R^T @ R == I:   {ortho_ok}")
    print(f"det(R):         {det_val:.6f}  (OK: {det_ok})")
    print(f"=> Gueltige Rotationsmatrix: {gueltig}")
    return gueltig


# ------------------------------------------------------------------------------
# 4. Drehvektor / Drehwinkel (Achse-Winkel, Rodrigues-Formel)
# ------------------------------------------------------------------------------
def drehvektor_zu_rot(achse, winkel_rad):
    """Konvertiert Einheitsachse w und Winkel (rad) in eine 3x3-Rotationsmatrix."""
    w = np.asarray(achse, dtype=float)
    norm_w = np.linalg.norm(w)
    if norm_w < 1e-12:
        raise ValueError("Drehachse darf nicht der Nullvektor sein.")
    w = w / norm_w
    K = np.array([
        [0.0,   -w[2],  w[1]],
        [w[2],   0.0,  -w[0]],
        [-w[1],  w[0],  0.0],
    ])
    return np.eye(3) + np.sin(winkel_rad) * K + (1.0 - np.cos(winkel_rad)) * (K @ K)


def rot_zu_drehvektor(R_num, tol=1e-7):
    """Berechnet (achse, winkel_rad) aus einer 3x3-Rotationsmatrix inkl. Sonderfaelle."""
    R = np.asarray(R_num, dtype=float)
    cos_t = np.clip((np.trace(R) - 1.0) / 2.0, -1.0, 1.0)
    theta = float(np.arccos(cos_t))

    if abs(theta) < tol:
        return np.array([1.0, 0.0, 0.0]), 0.0

    if abs(np.pi - theta) < tol:
        # Sonderfall theta = 180 Grad: Spalte von (R + I) mit groesster Norm nutzen
        M = R + np.eye(3)
        norms = np.linalg.norm(M, axis=0)
        idx = int(np.argmax(norms))
        w = M[:, idx] / norms[idx]
        return w, np.pi

    w = np.array([
        R[2, 1] - R[1, 2],
        R[0, 2] - R[2, 0],
        R[1, 0] - R[0, 1],
    ]) / (2.0 * np.sin(theta))
    return w / np.linalg.norm(w), theta


# ------------------------------------------------------------------------------
# 5. Quaternionen (skalarzuerst: [eps0, eps1, eps2, eps3], wie in der Formelsammlung)
# ------------------------------------------------------------------------------
def drehvektor_zu_quaternion(achse, winkel_rad):
    """Berechnet Einheitsquaternion [eps0, eps1, eps2, eps3] aus Achse und Winkel."""
    w = np.asarray(achse, dtype=float)
    w = w / np.linalg.norm(w)
    halb = winkel_rad / 2.0
    s = np.sin(halb)
    return np.array([np.cos(halb), w[0] * s, w[1] * s, w[2] * s])


def quaternion_zu_rot(q):
    """Konvertiert Quaternion [eps0, eps1, eps2, eps3] in eine 3x3-Rotationsmatrix."""
    q = np.asarray(q, dtype=float)
    q = q / np.linalg.norm(q)
    e0, e1, e2, e3 = q
    return np.array([
        [1 - 2 * (e2**2 + e3**2), 2 * (e1 * e2 - e0 * e3), 2 * (e1 * e3 + e0 * e2)],
        [2 * (e1 * e2 + e0 * e3), 1 - 2 * (e1**2 + e3**2), 2 * (e2 * e3 - e0 * e1)],
        [2 * (e1 * e3 - e0 * e2), 2 * (e2 * e3 + e0 * e1), 1 - 2 * (e1**2 + e2**2)],
    ])


def rot_zu_quaternion(R_num):
    """
    Numerisch stabile Umrechnung (Shepperd-Verfahren) in [eps0, eps1, eps2, eps3].
    Vermeidet Division durch 0 bei theta = 180 Grad.
    """
    R = np.asarray(R_num, dtype=float)
    spur = np.trace(R)
    if spur > 0.0:
        s = 2.0 * np.sqrt(spur + 1.0)
        e0 = 0.25 * s
        e1 = (R[2, 1] - R[1, 2]) / s
        e2 = (R[0, 2] - R[2, 0]) / s
        e3 = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2])
        e0 = (R[2, 1] - R[1, 2]) / s
        e1 = 0.25 * s
        e2 = (R[0, 1] + R[1, 0]) / s
        e3 = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = 2.0 * np.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2])
        e0 = (R[0, 2] - R[2, 0]) / s
        e1 = (R[0, 1] + R[1, 0]) / s
        e2 = 0.25 * s
        e3 = (R[1, 2] + R[2, 1]) / s
    else:
        s = 2.0 * np.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1])
        e0 = (R[1, 0] - R[0, 1]) / s
        e1 = (R[0, 2] + R[2, 0]) / s
        e2 = (R[1, 2] + R[2, 1]) / s
        e3 = 0.25 * s
    q = np.array([e0, e1, e2, e3])
    return q / np.linalg.norm(q)


# ------------------------------------------------------------------------------
# 6. Pruefhelfer fuer deine selbst hergeleitete Euler-Rueckrechnungsformel
# ------------------------------------------------------------------------------
def pruefe_euler_rueckrechnung(reihenfolge, rueck_func, intrinsisch=True, n_tests=5, seed=42):
    """
    Setzt zufaellige Winkel in die Vorwaerts-Rotationsmatrix R ein, ruft dann DEINE
    hergeleitete Funktion rueck_func(R) auf und prueft, ob die berechneten Winkel
    wieder exakt dieselbe Matrix R ergeben.

    rueck_func(R) muss (w1, w2, w3) in Radiant zurueckgeben (R ist ein 3x3 numpy-Array).
    """
    rng = np.random.default_rng(seed)
    a, b, c = sp.symbols("a b c")
    R_sym = euler_matrix(reihenfolge, (a, b, c), intrinsisch=intrinsisch, zeige_schritte=False)
    R_num_fn = sp.lambdify((a, b, c), R_sym, modules="numpy")

    print(f"\n=== Test deiner Euler-Rueckrechnung ({reihenfolge}) ===")
    alle_ok = True
    for i in range(n_tests):
        w1 = rng.uniform(-np.pi, np.pi)
        w2 = rng.uniform(-1.2, 1.2)
        w3 = rng.uniform(-np.pi, np.pi)
        R_soll = np.asarray(R_num_fn(w1, w2, w3), dtype=float)
        r1, r2, r3 = rueck_func(R_soll)
        R_ist = np.asarray(R_num_fn(r1, r2, r3), dtype=float)
        fehler = float(np.max(np.abs(R_soll - R_ist)))
        ok = fehler < 1e-8
        alle_ok = alle_ok and ok
        print(
            f"Test {i+1}: Soll=({np.degrees(w1):6.1f}, {np.degrees(w2):5.1f}, {np.degrees(w3):6.1f}) deg "
            f"-> Ist=({np.degrees(r1):6.1f}, {np.degrees(r2):5.1f}, {np.degrees(r3):6.1f}) deg "
            f"| max|R_soll-R_ist|={fehler:.2e} | OK={ok}"
        )
    print(f"=> Gesamtergebnis: {'ALLE OK' if alle_ok else 'FEHLER GEFUNDEN'}")
    return alle_ok


# ==============================================================================
# DEMO / HIER FUER DIE PRUEFUNG ANPASSEN
# ==============================================================================
if __name__ == "__main__":
    # --- A) Symbolische Euler-Matrix ausmultiplizieren ---
    # Reihenfolge einfach aendern, z. B. "XYZ", "ZYZ", "XZY", "ZYX", ...
    alpha, beta, gamma = sp.symbols("alpha beta gamma")
    R_sym = euler_matrix("XYZ", (alpha, beta, gamma), intrinsisch=True)

    # --- B) Abgelesene 90-Grad-Matrix schnell auf Orthonormalitaet pruefen ---
    # Beispiel: X1 = [1,0,0], Y1 = [0,0,1], Z1 = [0,-1,0] (in Basis 0)
    R_test = matrix_aus_achsen([1, 0, 0], [0, 0, 1], [0, -1, 0])
    print("R_test =\n", R_test)

    # --- C) Achse-Winkel <-> Matrix <-> Quaternion ---
    w_demo = np.array([1.0, 2.0, -1.0])
    th_demo = np.radians(65.0)
    R_d = drehvektor_zu_rot(w_demo, th_demo)
    w_out, th_out = rot_zu_drehvektor(R_d)
    q_out = rot_zu_quaternion(R_d)
    R_aus_q = quaternion_zu_rot(q_out)
    print("\n=== Drehvektor & Quaternion (Demo) ===")
    print(f"Drehwinkel zurueck: {np.degrees(th_out):.2f} deg (Soll: 65.00 deg)")
    print(f"Drehachse zurueck:  {np.round(w_out, 4)} (Soll: {np.round(w_demo/np.linalg.norm(w_demo), 4)})")
    print(f"Quaternion [e0..e3]: {np.round(q_out, 5)}")
    print(f"Max. Fehler R vs. R(q): {np.max(np.abs(R_d - R_aus_q)):.2e}")

    # --- D) Beispiel: Eigene Rueckrechnungsformel (hier fuer XYZ intrinsisch) testen ---
    def eigene_xyz_formel(R):
        # ACHTUNG: Nur Platzhalter-Beispiel fuer intrinsisches XYZ!
        # Fuer eine andere Reihenfolge deine selbst hergeleitete Formel einsetzen.
        b = np.arcsin(np.clip(R[0, 2], -1.0, 1.0))
        a = np.arctan2(-R[1, 2], R[2, 2])
        c = np.arctan2(-R[0, 1], R[0, 0])
        return a, b, c

    pruefe_euler_rueckrechnung("XYZ", eigene_xyz_formel, intrinsisch=True)
