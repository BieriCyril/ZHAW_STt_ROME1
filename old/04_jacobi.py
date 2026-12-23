"""
04_jacobi.py - Jacobi-Matrix, Determinante, Singularitaeten & Geschwindigkeiten
ZHAW ROME1 (Offline-Nutzung in VS Code, kein Browser noetig)

Benoetigte Pakete: sympy, numpy
"""

import numpy as np
import sympy as sp


# ------------------------------------------------------------------------------
# 1. Symbolische Jacobi-Matrix & Singularitaeten
# ------------------------------------------------------------------------------
def analysiere_jacobi(x_vektor, q_vektor, loese_det=True):
    """
    x_vektor: Liste/Matrix der kartesischen Ausgangsgroessen, z. B. [x, y] oder [x, y, alpha]
    q_vektor: Liste/Matrix der Gelenkvariablen, z. B. [q1, q2]
    Berechnet J = dx/dq, vereinfacht det(J) und sucht analytisch det(J) == 0.
    """
    X = sp.Matrix(x_vektor)
    Q = sp.Matrix(q_vektor)

    J = sp.simplify(X.jacobian(Q))
    print("\n=== Jacobi-Matrix J = dx/dq ===")
    sp.pprint(J)

    m, n = J.shape
    det_J = None
    loesungen = None

    if m == n:
        det_roh = J.det()
        det_J = sp.simplify(sp.trigsimp(det_roh))
        print(f"\n=== Determinante det(J) [{m}x{n}] ===")
        sp.pprint(det_J)
        print("Faktorisiert:")
        sp.pprint(sp.factor(det_J))

        if loese_det:
            print("\n=== Analyse det(J) = 0 ===")
            print("Hinweis: Falls Faktoren wie sin(q) = 0 entstehen, IMMER alle")
            print("Loesungen im Vollkreis angeben (z. B. 0, pi bzw. k*pi) sowie")
            print("ausdruecklich sagen, welche Gelenkwinkel frei/beliebig sind!")
            try:
                loesungen = sp.solve(det_J, list(Q), dict=True)
                print("sympy.solve(det(J) = 0):", loesungen)
            except NotImplementedError:
                print("sympy konnte nicht geschlossen loesen - bitte faktorisiert ablesen.")
    else:
        print(f"\nHinweis: J ist nicht quadratisch ({m}x{n}).")
        print("Fuer Singularitaetspruefung wird det(J*J^T) bzw. det(J^T*J) verwendet:")
        G = sp.trigsimp(J * J.T) if m < n else sp.trigsimp(J.T * J)
        det_J = sp.simplify(sp.trigsimp(G.det()))
        sp.pprint(det_J)

    return J, det_J, loesungen


# ------------------------------------------------------------------------------
# 2. Numerische Approximation der Jacobi-Matrix (wie in der Formelsammlung S. 3)
# ------------------------------------------------------------------------------
def jacobi_numerisch(fk_func, q_val, h=1e-6):
    """
    Vorwaertsdifferenzen-Check: J[:, i] ≈ (f(q + h*e_i) - f(q)) / h
    """
    q0 = np.asarray(q_val, dtype=float)
    f0 = np.asarray(fk_func(q0), dtype=float)
    m, n = len(f0), len(q0)
    J_num = np.zeros((m, n))
    for i in range(n):
        dq = np.zeros(n)
        dq[i] = h
        fi = np.asarray(fk_func(q0 + dq), dtype=float)
        J_num[:, i] = (fi - f0) / h
    return J_num


def vergleiche_jacobi_numerisch(J_sym, x_sym, q_sym, test_werte, h=1e-6, tol=1e-4):
    """
    Vergleicht die analytische Jacobi-Matrix mit der numerischen Approximation
    an einem konkreten Punkt (test_werte = dict {Symbol: Zahlenwert}).
    """
    alle_syms = list(test_werte.keys())
    werte_liste = [test_werte[s] for s in alle_syms]

    J_num_analytisch = np.asarray(J_sym.subs(test_werte), dtype=float)

    f_raw = sp.lambdify(alle_syms, list(x_sym), modules="numpy")
    q_idx = [alle_syms.index(q) for q in q_sym]
    q0 = [test_werte[q] for q in q_sym]

    def fk_q(q_arr):
        args = list(werte_liste)
        for idx, val in zip(q_idx, q_arr):
            args[idx] = val
        return np.asarray(f_raw(*args), dtype=float)

    J_num_diff = jacobi_numerisch(fk_q, q0, h=h)
    max_diff = float(np.max(np.abs(J_num_analytisch - J_num_diff)))
    print(f"\n=== Numerischer Jacobi-Check (h={h}) ===")
    print(f"max |J_analytisch - J_numerisch| = {max_diff:.2e}  | OK={max_diff < tol}")
    return max_diff < tol


# ------------------------------------------------------------------------------
# 3. Kartesische Geschwindigkeit <-> Gelenkgeschwindigkeit
# ------------------------------------------------------------------------------
def berechne_gelenkgeschwindigkeiten(J_num, x_dot_num, sing_tol=1e-6):
    J = np.asarray(J_num, dtype=float)
    xd = np.asarray(x_dot_num, dtype=float)
    if J.shape[0] == J.shape[1]:
        det_val = float(np.linalg.det(J))
        print(f"\ndet(J) = {det_val:.6e}")
        if abs(det_val) < sing_tol:
            print("WARNUNG: Nahe einer Singularitaet! Inverse nicht sicher berechenbar.")
            return None
        return np.linalg.solve(J, xd)
    # Nicht quadratisch: Moore-Penrose-Pseudoinverse
    return np.linalg.pinv(J) @ xd


# ==============================================================================
# DEMO: EBENER 3-ACHS-ARM (RRR, analog Formelsammlung S. 3) - FUER PRUEFUNG ANPASSEN
# ==============================================================================
if __name__ == "__main__":
    q1, q2, q3 = sp.symbols("q1 q2 q3", real=True)
    L1, L2, L3 = sp.symbols("L1 L2 L3", positive=True)

    # Vorwaertskinematik des Demo-3-Achs-Arms
    x = L1 * sp.cos(q1) + L2 * sp.cos(q1 + q2) + L3 * sp.cos(q1 + q2 + q3)
    y = L1 * sp.sin(q1) + L2 * sp.sin(q1 + q2) + L3 * sp.sin(q1 + q2 + q3)
    alpha = q1 + q2 + q3

    J, det_J, _ = analysiere_jacobi([x, y, alpha], [q1, q2, q3])

    # Schneller numerischer Selbstcheck
    test_dict = {L1: 1.0, L2: 0.8, L3: 0.5, q1: 0.3, q2: 0.9, q3: -0.4}
    vergleiche_jacobi_numerisch(J, [x, y, alpha], [q1, q2, q3], test_dict)

    # Geschwindigkeitsbeispiel
    J_val = np.asarray(J.subs(test_dict), dtype=float)
    q_dot = berechne_gelenkgeschwindigkeiten(J_val, [0.2, -0.1, 0.0])
    print("Geloeste Gelenkgeschwindigkeiten q_dot:", np.round(q_dot, 4))
