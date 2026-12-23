"""
02_kinematik_mdh.py - Homogene Transformationen & Modifizierte DH-Parameter (Craig)
ZHAW ROME1 (Offline-Nutzung in VS Code, kein Browser noetig)

Benoetigte Pakete: sympy, numpy (roboticstoolbox ist OPTIONAL)
Wichtig: Die Vorlesung nutzt die MODIFIZIERTE DH-Konvention (MDH nach J. Craig):
         T_{i-1}^i = Rot_x(alpha_{i-1}) * Trans_x(a_{i-1}) * Rot_z(theta_i) * Trans_z(d_i)
         Nicht mit Standard-DH (SDH) verwechseln!
"""

import numpy as np
import sympy as sp


# ------------------------------------------------------------------------------
# 1. Grundbausteine fuer homogene 4x4-Transformationsmatrizen
# ------------------------------------------------------------------------------
def T_trans(x=0, y=0, z=0):
    return sp.Matrix([
        [1, 0, 0, x],
        [0, 1, 0, y],
        [0, 0, 1, z],
        [0, 0, 0, 1],
    ])


def T_rot_x(theta):
    c, s = sp.cos(theta), sp.sin(theta)
    return sp.Matrix([
        [1, 0,  0, 0],
        [0, c, -s, 0],
        [0, s,  c, 0],
        [0, 0,  0, 1],
    ])


def T_rot_y(theta):
    c, s = sp.cos(theta), sp.sin(theta)
    return sp.Matrix([
        [ c, 0, s, 0],
        [ 0, 1, 0, 0],
        [-s, 0, c, 0],
        [ 0, 0, 0, 1],
    ])


def T_rot_z(theta):
    c, s = sp.cos(theta), sp.sin(theta)
    return sp.Matrix([
        [c, -s, 0, 0],
        [s,  c, 0, 0],
        [0,  0, 1, 0],
        [0,  0, 0, 1],
    ])


# ------------------------------------------------------------------------------
# 2. Modifizierte Denavit-Hartenberg-Matrix (MDH nach Craig)
# ------------------------------------------------------------------------------
def T_mdh(alpha_im1, a_im1, theta_i, d_i):
    """
    Erzeugt die 4x4-MDH-Matrix nach Craig aus den Parametern:
        alpha_{i-1} : Drehwinkel von z_{i-1} nach z_i um x_{i-1} [rad]
        a_{i-1}     : Versatz von z_{i-1} nach z_i entlang x_{i-1}
        theta_i     : Drehwinkel von x_{i-1} nach x_i um z_i [rad]
        d_i         : Versatz von x_{i-1} nach x_i entlang z_i
    """
    ca, sa = sp.cos(alpha_im1), sp.sin(alpha_im1)
    ct, st = sp.cos(theta_i), sp.sin(theta_i)
    return sp.Matrix([
        [ct,      -st,      0,   a_im1],
        [st * ca,  ct * ca, -sa, -d_i * sa],
        [st * sa,  ct * sa,  ca,  d_i * ca],
        [0,        0,        0,   1],
    ])


def T_sdh_nur_warnung(theta_i, d_i, a_i, alpha_i):
    """Nur zum Vergleich, falls du kontrollieren willst, ob du SDH erwischt hast."""
    return sp.simplify(T_rot_z(theta_i) * T_trans(0, 0, d_i) * T_trans(a_i, 0, 0) * T_rot_x(alpha_i))


# ------------------------------------------------------------------------------
# 3. Transformationskette ausmultiplizieren (mit Zwischenschritten)
# ------------------------------------------------------------------------------
def kette_multiplizieren(T_liste, namen=None, zeige_einzeln=True, zeige_zwischen=True):
    """
    Multipliziert [T_0_1, T_1_2, ..., T_{n-1}_n] zu T_0_n.
    Gibt T_ges sowie Position p_TCP (3x1) und Orientierung R_TCP (3x3) zurueck.
    """
    if not T_liste:
        raise ValueError("T_liste darf nicht leer sein.")
    if namen is None:
        namen = [f"T_{i}_{i+1}" for i in range(len(T_liste))]

    if zeige_einzeln:
        print("\n=== Einzelmatrizen ===")
        for name, M in zip(namen, T_liste):
            print(f"\n{name} =")
            sp.pprint(sp.simplify(M))

    T_ges = sp.eye(4)
    for idx, M in enumerate(T_liste):
        T_ges = sp.simplify(T_ges * M)
        if zeige_zwischen and idx > 0 and idx < len(T_liste) - 1:
            print(f"\n--- Zwischenprodukt T_0_{idx+1} ---")
            sp.pprint(T_ges)

    p_tcp = sp.simplify(T_ges[:3, 3])
    R_tcp = sp.simplify(T_ges[:3, :3])

    print("\n=== Gesamtmatrix T_0_TCP ===")
    sp.pprint(T_ges)
    print("\n=== Position p_TCP (letzte Spalte) ===")
    print("x =", p_tcp[0])
    print("y =", p_tcp[1])
    print("z =", p_tcp[2])
    print("\n=== Orientierung R_TCP (obere linke 3x3-Matrix) ===")
    sp.pprint(R_tcp)

    return T_ges, p_tcp, R_tcp


def mdh_tabelle_zu_matrizen(zeilen, zeige_einzeln=True, zeige_zwischen=True):
    """
    zeilen = Liste von Tupeln: (alpha_{i-1}, a_{i-1}, theta_i, d_i)
    Optional kann am Ende noch eine feste Tool-/TCP-Matrix separat angehaengt werden.
    """
    T_liste = [T_mdh(*z) for z in zeilen]
    namen = [f"MDH_T_{i}_{i+1}" for i in range(len(zeilen))]
    return kette_multiplizieren(T_liste, namen=namen, zeige_einzeln=zeige_einzeln, zeige_zwischen=zeige_zwischen)


# ------------------------------------------------------------------------------
# 4. Numerischer Kreuzcheck: Homogene Transformationen vs. MDH-Tabelle
# ------------------------------------------------------------------------------
def vergleiche_fk_numerisch(T_a, T_b, symbole, n_tests=5, seed=7, tol=1e-9, nur_position=False):
    """
    Prueft mit zufaelligen Zahlenwerten fuer alle Gelenkvariablen und Laengen,
    ob zwei 4x4-Transformationsmatrizen (z. B. aus homogener Herleitung und MDH)
    exakt uebereinstimmen.
    """
    rng = np.random.default_rng(seed)
    f_a = sp.lambdify(symbole, T_a, modules="numpy")
    f_b = sp.lambdify(symbole, T_b, modules="numpy")

    print(f"\n=== Numerischer Kreuzcheck (T_a vs. T_b, {n_tests} Tests) ===")
    alle_ok = True
    for i in range(n_tests):
        werte = rng.uniform(-1.5, 1.5, size=len(symbole))
        Ma = np.asarray(f_a(*werte), dtype=float)
        Mb = np.asarray(f_b(*werte), dtype=float)
        pos_diff = float(np.max(np.abs(Ma[:3, 3] - Mb[:3, 3])))
        rot_diff = float(np.max(np.abs(Ma[:3, :3] - Mb[:3, :3])))
        ok = (pos_diff < tol) if nur_position else (pos_diff < tol and rot_diff < tol)
        alle_ok = alle_ok and ok
        print(f"Test {i+1}: max|Delta p|={pos_diff:.2e}  max|Delta R|={rot_diff:.2e}  | OK={ok}")

    if alle_ok:
        print("=> PERFEKT: Beide Modelle sind mathematisch identisch!")
    else:
        print("=> ABWEICHUNG! Wenn nur Delta R != 0 ist, pruefe die TCP-Achsenausrichtung (Offset-Drehung).")
        print("   Wenn Delta p != 0 ist, pruefe Vorzeichen, Reihenfolge oder Laengen in der Tabelle.")
    return alle_ok


# ------------------------------------------------------------------------------
# 5. Selbstcheck der MDH-Matrixformel (Craig)
# ------------------------------------------------------------------------------
def pruefe_mdh_definition():
    al, a, th, d = sp.symbols("al a th d")
    M_explizit = T_mdh(al, a, th, d)
    M_produkt = sp.simplify(T_rot_x(al) * T_trans(a, 0, 0) * T_rot_z(th) * T_trans(0, 0, d))
    assert sp.simplify(M_explizit - M_produkt) == sp.zeros(4, 4), "MDH-Definition inkonsistent!"


# ==============================================================================
# DEMO: NEUTRALER 3-ACHS-ARM (RRP) - HIER FUER DIE PRUEFUNG ERSETZEN
# ==============================================================================
if __name__ == "__main__":
    pruefe_mdh_definition()

    # Symbole definieren
    q1, q2, q3 = sp.symbols("q1 q2 q3")
    L0, L1, L2 = sp.symbols("L0 L1 L2", positive=True)

    # --- Weg 1: Homogene Transformationen (direkt aus der Skizze ablesen) ---
    T_0_1 = T_trans(0, 0, L0) * T_rot_z(q1)
    T_1_2 = T_trans(L1, 0, 0) * T_rot_z(q2)
    T_2_3 = T_trans(L2, 0, q3)

    print("********** WEG 1: HOMOGENE TRANSFORMATIONEN **********")
    T_hom, _, _ = kette_multiplizieren([T_0_1, T_1_2, T_2_3], zeige_einzeln=True, zeige_zwischen=False)

    # --- Weg 2: Modifizierte DH-Tabelle nach Craig ---
    # Zeilenformat: (alpha_{i-1}, a_{i-1}, theta_i, d_i)
    mdh_zeilen = [
        (0, 0,  q1, L0),
        (0, L1, q2, 0),
        (0, L2, 0,  q3),
    ]

    print("\n********** WEG 2: MDH-TABELLE **********")
    T_dh, _, _ = mdh_tabelle_zu_matrizen(mdh_zeilen, zeige_einzeln=True, zeige_zwischen=False)

    # --- Abgleich Weg 1 vs. Weg 2 ---
    vergleiche_fk_numerisch(T_hom, T_dh, [q1, q2, q3, L0, L1, L2])

    # --- Optionaler Test mit roboticstoolbox (falls offline installiert) ---
    try:
        import roboticstoolbox as rtb

        demo_robot = rtb.DHRobot([
            rtb.RevoluteMDH(d=1.2),
            rtb.RevoluteMDH(a=0.7),
            rtb.PrismaticMDH(a=0.5, qlim=[-0.8, 0.0]),
        ], name="DemoRRP")
        q_val = [0.4, -0.6, -0.3]
        T_rtb = np.asarray(demo_robot.fkine(q_val).A, dtype=float)
        f_dh = sp.lambdify((q1, q2, q3, L0, L1, L2), T_dh, modules="numpy")
        T_sym_val = np.asarray(f_dh(q_val[0], q_val[1], q_val[2], 1.2, 0.7, 0.5), dtype=float)
        print(f"\nOptionaler RTB-Check max|Delta|: {np.max(np.abs(T_rtb - T_sym_val)):.2e}")
    except ImportError:
        print("\nHinweis: roboticstoolbox ist nicht installiert - sympy-Check reicht voellig aus.")
