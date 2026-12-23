"""
05_bahnplanung.py - Bahnplanung-Rechner (Trapez, Dreieck, sin^2, Polynom 5. Ord., Sync)
ZHAW ROME1 (Offline-Nutzung in VS Code, kein Browser noetig)

Benoetigte Pakete: numpy (optional: keine weiteren Pakete noetig!)
Deckt ab:
  1) Geschwindigkeitstrapez inkl. automatischer Dreiecks-Fallunterscheidung & x1 < x0
  2) sin^2-Beschleunigungsprofil (ebenfalls inkl. Fallunterscheidung)
  3) Polynom 5. Ordnung (Koeffizienten, T_min, v_max, a_max)
  4) Mehrachs-Synchronisation (Trapez & Polynom 5. Ordnung)
"""

import numpy as np


# ------------------------------------------------------------------------------
# 1. Geschwindigkeitstrapez (inkl. Dreieck-Sonderfall & negativer Fahrtrichtung)
# ------------------------------------------------------------------------------
def geschwindigkeitstrapez(x0, x1, v_max, a_acc, a_dec=None, t0=0.0, ausgeben=True):
    """
    Berechnet das Zeitprofil fuer eine Fahrt von x0 nach x1 mit Ruhelage an Start/Ziel.

    Parameter:
      x0, x1 : Start- und Endposition [m oder rad]
      v_max  : Betrag der maximal erlaubten Geschwindigkeit (> 0) [m/s oder rad/s]
      a_acc  : Maximal erlaubte Beschleunigung (> 0) [m/s^2]
      a_dec  : Maximal erlaubte Verzoegerung (< 0) [m/s^2].
               Wenn None, wird symmetrisch a_dec = -a_acc gesetzt.
      t0     : Startzeitpunkt [s]
    """
    if v_max <= 0:
        raise ValueError("v_max muss > 0 sein.")
    if a_acc <= 0:
        raise ValueError("a_acc muss > 0 sein.")
    if a_dec is None:
        a_dec = -a_acc
    if a_dec >= 0:
        raise ValueError("a_dec muss NEGATIV sein (z. B. -5.0), da Verzoegerung!")

    a_dec_abs = abs(a_dec)
    delta_x = x1 - x0
    richtung = 1.0 if delta_x >= 0 else -1.0
    s = abs(delta_x)

    if s == 0.0:
        erg = {
            "fall": "Stillstand (s = 0)",
            "richtung": 0.0, "s": 0.0, "s_min": 0.0,
            "v_spitze": 0.0, "a_acc": a_acc, "a_dec": a_dec,
            "t_acc": 0.0, "t_konst": 0.0, "t_dec": 0.0,
            "T_ges": 0.0, "t0": t0, "t1": t0, "t2": t0, "t3": t0,
        }
        if ausgeben:
            print(f"\n=== Geschwindigkeitstrapez {x0} -> {x1} ===\nKeine Bewegung (s = 0).")
        return erg

    # Mindestweg, um v_max voll zu erreichen und wieder auf 0 abzubremsen
    t_acc_voll = v_max / a_acc
    t_dec_voll = v_max / a_dec_abs
    s_acc_voll = 0.5 * v_max * t_acc_voll
    s_dec_voll = 0.5 * v_max * t_dec_voll
    s_min = s_acc_voll + s_dec_voll

    if s >= s_min:
        fall = "TRAPEZ (v_max wird erreicht)"
        v_spitze = v_max
        t_acc = t_acc_voll
        t_dec = t_dec_voll
        t_konst = (s - s_min) / v_max
    else:
        fall = "DREIECK (v_max wird NICHT erreicht)"
        # s = v_spitze^2 * (1/(2*a_acc) + 1/(2*a_dec_abs))
        v_spitze = float(np.sqrt(2.0 * s * (a_acc * a_dec_abs) / (a_acc + a_dec_abs)))
        t_acc = v_spitze / a_acc
        t_dec = v_spitze / a_dec_abs
        t_konst = 0.0

    T_ges = t_acc + t_konst + t_dec
    t1 = t0 + t_acc
    t2 = t1 + t_konst
    t3 = t2 + t_dec

    # Weg-Kontrolle (Flaeche unter v(t))
    s_check = 0.5 * v_spitze * t_acc + v_spitze * t_konst + 0.5 * v_spitze * t_dec
    x1_check = x0 + richtung * s_check

    erg = {
        "fall": fall,
        "x0": x0, "x1": x1, "richtung": richtung,
        "s": s, "s_min": s_min,
        "v_spitze": v_spitze,
        "v_spitze_vorzeichen": richtung * v_spitze,
        "a_acc": a_acc, "a_dec": a_dec,
        "t_acc": t_acc, "t_konst": t_konst, "t_dec": t_dec,
        "T_ges": T_ges,
        "t0": t0, "t1": t1, "t2": t2, "t3": t3,
        "x1_check": x1_check,
        "weg_fehler": abs(x1_check - x1),
    }

    if ausgeben:
        print(f"\n=== Geschwindigkeitstrapez: x0={x0} -> x1={x1} (v_max={v_max}, a_acc={a_acc}, a_dec={a_dec}) ===")
        print(f"Distanz s = |x1 - x0| = {s:.6f}  | Richtung = {'+' if richtung > 0 else '-'}")
        print(f"Mindestweg s_min      = {s_min:.6f}")
        print(f"Fallunterscheidung    : {fall}")
        print(f"Erreichte Spitzengeschw.: {richtung * v_spitze:.6f} (Betrag {v_spitze:.6f})")
        print(f"Phasendauern: t_acc = {t_acc:.6f} s | t_konst = {t_konst:.6f} s | t_dec = {t_dec:.6f} s")
        print(f"Zeitpunkte  : t0 = {t0:.4f}, t1 = {t1:.4f}, t2 = {t2:.4f}, t3 = {t3:.4f} s")
        print(f"GESAMTDAUER : T = {T_ges:.6f} s")
        print(f"Weg-Check   : x1_check = {x1_check:.6f} (Fehler: {erg['weg_fehler']:.2e})")

    return erg


def trapez_zustand_bei_t(erg, t):
    """Gibt (x(t), v(t), a(t)) fuer ein berechnetes Trapez-/Dreiecksergebnis zurueck."""
    r = erg["richtung"]
    t0, t1, t2, t3 = erg["t0"], erg["t1"], erg["t2"], erg["t3"]
    a_acc, a_dec = erg["a_acc"], erg["a_dec"]
    vp = erg["v_spitze"]
    x0 = erg["x0"]

    if t <= t0:
        return x0, 0.0, 0.0
    if t < t1:
        dt = t - t0
        x = x0 + r * (0.5 * a_acc * dt**2)
        v = r * (a_acc * dt)
        a = r * a_acc
        return x, v, a
    if t < t2:
        dt = t - t1
        s_acc = 0.5 * vp * erg["t_acc"]
        x = x0 + r * (s_acc + vp * dt)
        v = r * vp
        return x, v, 0.0
    if t < t3:
        dt = t - t2
        s_vor = 0.5 * vp * erg["t_acc"] + vp * erg["t_konst"]
        x = x0 + r * (s_vor + vp * dt + 0.5 * a_dec * dt**2)
        v = r * (vp + a_dec * dt)
        a = r * a_dec
        return x, v, a
    return erg["x1"], 0.0, 0.0


# ------------------------------------------------------------------------------
# 2. sin^2-Beschleunigungsprofil (Formelsammlung S. 5)
# ------------------------------------------------------------------------------
def sin2_profil(x0, x1, v_max, a_acc_max, a_dec_max=None, ausgeben=True):
    """
    sin^2-Profil mit a_max = (pi/2) * v_max / t_acc bzw. t_acc = pi * v_max / (2 * a_max).
    a_dec_max muss negativ sein (oder None -> -a_acc_max).
    """
    if v_max <= 0 or a_acc_max <= 0:
        raise ValueError("v_max und a_acc_max muessen > 0 sein.")
    if a_dec_max is None:
        a_dec_max = -a_acc_max
    if a_dec_max >= 0:
        raise ValueError("a_dec_max muss negativ sein.")

    a_dec_abs = abs(a_dec_max)
    s = abs(x1 - x0)
    t_acc_voll = np.pi * v_max / (2.0 * a_acc_max)
    t_dec_voll = np.pi * v_max / (2.0 * a_dec_abs)
    s_min = 0.5 * v_max * (t_acc_voll + t_dec_voll)

    if s >= s_min:
        fall = "sin^2 mit Konstantphase"
        vp = v_max
        t_acc, t_dec = t_acc_voll, t_dec_voll
        t_konst = (s - s_min) / v_max
    else:
        fall = "sin^2 ohne Konstantphase (v_max nicht erreicht)"
        vp = float(np.sqrt((4.0 * s / np.pi) * (a_acc_max * a_dec_abs) / (a_acc_max + a_dec_abs)))
        t_acc = np.pi * vp / (2.0 * a_acc_max)
        t_dec = np.pi * vp / (2.0 * a_dec_abs)
        t_konst = 0.0

    T_ges = t_acc + t_konst + t_dec
    if ausgeben:
        print(f"\n=== sin^2-Profil: {x0} -> {x1} ===")
        print(f"Fall: {fall} | s_min = {s_min:.6f}")
        print(f"v_spitze = {vp:.6f} | t_acc = {t_acc:.6f} s | t_konst = {t_konst:.6f} s | t_dec = {t_dec:.6f} s")
        print(f"GESAMTDAUER: T = {T_ges:.6f} s")
    return {"fall": fall, "v_spitze": vp, "t_acc": t_acc, "t_konst": t_konst, "t_dec": t_dec, "T_ges": T_ges}


# ------------------------------------------------------------------------------
# 3. Polynom 5. Ordnung (Formelsammlung S. 5)
# ------------------------------------------------------------------------------
def polynom_5(x0, x1, T=None, v_max=None, a_max=None, ausgeben=True):
    """
    Polynom 5. Ordnung mit Randbedingungen v(0)=v(T)=0, a(0)=a(T)=0.
    Gib entweder T vor ODER v_max (und/oder a_max), um die Mindestdauer zu berechnen.
    """
    dx = x1 - x0
    s = abs(dx)
    if T is None:
        kandidaten = []
        if v_max is not None and v_max > 0:
            kandidaten.append((15.0 / 8.0) * s / v_max)
        if a_max is not None and a_max > 0:
            kandidaten.append(float(np.sqrt((10.0 / np.sqrt(3.0)) * s / a_max)))
        if not kandidaten:
            raise ValueError("Entweder T oder v_max/a_max angeben.")
        T = max(kandidaten)

    v_spitze = (15.0 / 8.0) * s / T
    a_spitze = (10.0 / np.sqrt(3.0)) * s / (T**2)

    # x(t) = a*t^5 + b*t^4 + c*t^3 + x0
    koeff = {
        "a_t5": 6.0 * dx / (T**5),
        "b_t4": -15.0 * dx / (T**4),
        "c_t3": 10.0 * dx / (T**3),
        "d_t2": 0.0,
        "e_t1": 0.0,
        "f_t0": x0,
    }

    if ausgeben:
        print(f"\n=== Polynom 5. Ordnung: {x0} -> {x1} ===")
        print(f"Dauer T = {T:.6f} s | |v_max| = {v_spitze:.6f} | |a_max| = {a_spitze:.6f}")
        print(f"a={koeff['a_t5']:.4f}, b={koeff['b_t4']:.4f}, c={koeff['c_t3']:.4f}, f={x0}")
    return {"T": T, "v_max": v_spitze, "a_max": a_spitze, "koeff": koeff}


def poly5_zustand_bei_t(p_erg, t):
    T = p_erg["T"]
    k = p_erg["koeff"]
    t_c = float(np.clip(t, 0.0, T))
    x = k["a_t5"] * t_c**5 + k["b_t4"] * t_c**4 + k["c_t3"] * t_c**3 + k["f_t0"]
    v = 5 * k["a_t5"] * t_c**4 + 4 * k["b_t4"] * t_c**3 + 3 * k["c_t3"] * t_c**2
    a = 20 * k["a_t5"] * t_c**3 + 12 * k["b_t4"] * t_c**2 + 6 * k["c_t3"] * t_c
    return x, v, a


# ------------------------------------------------------------------------------
# 4. Mehrachs-Synchronisation (Trapez, wie Formelsammlung S. 5)
# ------------------------------------------------------------------------------
def synchronisiere_trapez_achsen(achsen_dict):
    """
    achsen_dict = {
        "X": (x0, x1, v_max, a_acc, a_dec),
        "Y": (y0, y1, v_max, a_acc, a_dec),
        ...
    }
    Bestimmt die langsamste Leitachse und skaliert alle anderen Achsen auf
    exakt dieselben Schaltzeitpunkte t1, t2, t3.
    """
    einzel = {
        name: geschwindigkeitstrapez(*params, ausgeben=False)
        for name, params in achsen_dict.items()
    }
    leit_name = max(einzel, key=lambda k: einzel[k]["T_ges"])
    leit = einzel[leit_name]
    t0, t1, t2, t3 = leit["t0"], leit["t1"], leit["t2"], leit["t3"]

    print(f"\n=== Mehrachs-Synchronisation (Leitachse: {leit_name}, T = {leit['T_ges']:.6f} s) ===")
    print(f"Gemeinsame Schaltzeiten: t0={t0:.4f}, t1={t1:.4f}, t2={t2:.4f}, t3={t3:.4f} s")

    ergebnis = {}
    for name, (x0, x1, *_) in achsen_dict.items():
        nenner = (t3 - t0) + (t2 - t1)
        v_sync = 2.0 * (x1 - x0) / nenner if nenner > 0 else 0.0
        a_acc_sync = v_sync / (t1 - t0) if (t1 - t0) > 0 else 0.0
        a_dec_sync = -v_sync / (t3 - t2) if (t3 - t2) > 0 else 0.0
        ergebnis[name] = {
            "v_sync": v_sync, "a_acc_sync": a_acc_sync, "a_dec_sync": a_dec_sync,
            "t1": t1, "t2": t2, "t3": t3,
        }
        print(f"Achse {name}: v = {v_sync:8.4f} | a_acc = {a_acc_sync:8.4f} | a_dec = {a_dec_sync:8.4f}")
    return leit_name, ergebnis


# ==============================================================================
# DEMO (NEUTRALE ZAHLENWERTE) - HIER AN DER PRUEFUNG EINFACH WERTE EINTRAGEN
# ==============================================================================
if __name__ == "__main__":
    # 1) Trapez-Fall (v_max wird erreicht)
    res_trap = geschwindigkeitstrapez(x0=1.0, x1=4.5, v_max=2.0, a_acc=4.0)

    # 2) Dreiecks-Fall (kurze Strecke, v_max wird NICHT erreicht)
    res_drei = geschwindigkeitstrapez(x0=0.0, x1=0.4, v_max=3.0, a_acc=4.0)

    # 3) Negative Richtung + asymmetrische Verzoegerung
    res_neg = geschwindigkeitstrapez(x0=2.0, x1=-1.0, v_max=2.5, a_acc=5.0, a_dec=-3.0)

    # 4) sin^2-Profil & Polynom 5. Ordnung
    sin2_profil(x0=0.0, x1=2.0, v_max=1.5, a_acc_max=4.0)
    p5 = polynom_5(x0=0.0, x1=2.0, v_max=1.5, a_max=4.0)

    # 5) Mehrachs-Synchronisation
    synchronisiere_trapez_achsen({
        "X": (0.0, 3.0, 1.5, 4.0, -4.0),
        "Y": (0.0, 1.0, 1.5, 4.0, -4.0),
        "Z": (0.5, 1.8, 1.2, 3.0, -3.0),
    })
