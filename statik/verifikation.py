#!/usr/bin/env python3
"""Unabhängige Nachrechnung der statischen Berechnung (Semesteraufgabe B3 Holzbau).

Rechnet alle Ergebnisse ohne Zwischenrundung in Gleitkomma neu – mit eigenen, ausgeschriebenen
Lastkombinationen – und vergleicht sie mit den im Dokument notierten Werten (rechnung.py).
    python3 statik/verifikation.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rechnung import R  # noqa: E402  (nur die notierten Werte zum Vergleich)

gM = 1.3
KMOD = {"ständig": 0.6, "mittel": 0.8, "kurz": 0.9, "kurz/sehr kurz": 1.0}
ergebnisse = []


def vergleich(name, exakt, notiert, tol_rel=0.005, tol_abs=0.0):
    notiert = float(notiert)
    abw = abs(notiert - exakt)
    ok = abw <= max(tol_abs, tol_rel * abs(exakt))
    ergebnisse.append((name, exakt, notiert, ok))


def kombi(tab):
    """tab: {Name: (E_d, KLED)} -> (Name, E_d, k_mod) mit max E_d/k_mod."""
    name = max(tab, key=lambda k: tab[k][0] / KMOD[tab[k][1]])
    return name, tab[name][0], KMOD[tab[name][1]]


# ------------------------------------------------------------------ Lasten
eUZ = 1.25 * 4.0                         # Mittelauflager Zweifeldträger
g = 2.5 * eUZ + 0.60                     # Decke + Eigenlast Unterzug (0,20·0,68·4,2·6,80/6,50 = 0,597)
q = 2.0 * eUZ
assert 0.20 * 0.68 * 4.2 * 6.80 / 6.50 <= 0.60
G1, S1, W1 = 10.0 + 0.25, 13.0, 2.0      # Stütze 1 (Eigenlast 0,12·0,12·4,0·4,2 = 0,242 kN)
assert 0.12 * 0.12 * 4.0 * 4.2 <= 0.25

# ------------------------------------------------------------------ Pos. 1
lf1 = {"G": (1.35 * G1, "ständig"), "G+S": (1.35 * G1 + 1.5 * S1, "kurz"),
       "G+W": (1.35 * G1 + 1.5 * W1, "kurz/sehr kurz"),
       "G+S+0,6W": (1.35 * G1 + 1.5 * S1 + 0.6 * 1.5 * W1, "kurz/sehr kurz"),
       "G+W+0,5S": (1.35 * G1 + 1.5 * W1 + 0.5 * 1.5 * S1, "kurz/sehr kurz")}
n1, N1, km1 = kombi(lf1)
assert n1 == "G+S"
lam1 = 4000 / (0.289 * 120)
kc1 = 0.234 + (lam1 - 115) / 5 * (0.216 - 0.234)        # Tabelle C24: 115 -> 0,234; 120 -> 0,216
eta1 = N1 * 1e3 / 120 ** 2 / (kc1 * km1 / gM * 21)
vergleich("Pos. 1  N_d [kN]", N1, R["p1_Nd"])
vergleich("Pos. 1  λ", lam1, R["p1_lam"])
vergleich("Pos. 1  k_c", kc1, R["p1_kc"])
vergleich("Pos. 1  η Knicken", eta1, R["p1_eta"], tol_abs=0.011)

# ------------------------------------------------------------------ Pos. 2
L = 6.5
MG, MQ, MS, MW = g * L ** 2 / 8 + G1 * L / 4, q * L ** 2 / 8, S1 * L / 4, W1 * L / 4
VG, VQ, VS, VW = (g * L + G1) / 2, q * L / 2, S1 / 2, W1 / 2


def lf9(G, Q, S, W):
    return {"G": (1.35 * G, "ständig"), "G+Q": (1.35 * G + 1.5 * Q, "mittel"), "G+S": (1.35 * G + 1.5 * S, "kurz"),
            "G+W": (1.35 * G + 1.5 * W, "kurz/sehr kurz"),
            "G+Q+0,5S": (1.35 * G + 1.5 * Q + 0.75 * S, "kurz"),
            "G+S+0,7Q": (1.35 * G + 1.5 * S + 1.05 * Q, "kurz"),
            "G+Q+0,5S+0,6W": (1.35 * G + 1.5 * Q + 0.75 * S + 0.9 * W, "kurz/sehr kurz"),
            "G+S+0,7Q+0,6W": (1.35 * G + 1.5 * S + 1.05 * Q + 0.9 * W, "kurz/sehr kurz"),
            "G+W+0,7Q+0,5S": (1.35 * G + 1.5 * W + 1.05 * Q + 0.75 * S, "kurz/sehr kurz")}


nM, Md, km2 = kombi(lf9(MG, MQ, MS, MW))
nV, Vd, km2v = kombi(lf9(VG, VQ, VS, VW))
assert nM == "G+Q" and nV == "G+Q" and km2 == km2v == 0.8
b, h = 200.0, 680.0
W, I, A = b * h ** 2 / 6, b * h ** 3 / 12, b * h
eta_m = Md * 1e6 / W / (km2 / gM * 24)                    # k_h = 1,0 (BSH, h > 600 mm)
eta_v = 1.5 * Vd * 1e3 / (0.714 * A) / (km2 / gM * 3.5)
# Kippen: Fall 1b (Halterung durch Deckenbalken e = 625 mm), Last oben -> + 2h
kipp1 = (625 + 2 * h) * h / b ** 2
kipp2 = (0.9 * 6500 + 2 * h) * h / b ** 2                # ohne Halterung, Fall 2
assert kipp1 <= 100 and kipp2 <= 180                     # GL24h: k_crit = 1,0 bis 180
eta_k = eta_m / 1.0
# Querdruck a) unter Stütze 1: lichter Abstand zu den Deckenbalken
l1 = 625 / 2 - 100 / 2 - 120 / 2
kc90_a = 1.75 if l1 >= 2 * h else 1.0
eta_qa = N1 * 1e3 / ((120 + 2 * 30) * 120) / (kc90_a * km1 / gM * 2.5)
# Querdruck b) Auflager auf Stütze 2: Einzelauflager, l = 200 <= 400, Überstand 50 >= 30
eta_qb = Vd * 1e3 / ((30 + 200 + 30) * 200) / (1.75 * km2 / gM * 2.5)
# Durchbiegung
E = 11500.0
kq, kp = 5 * 6500 ** 4 / (384 * E * I), 6500 ** 3 / (48 * E * I) * 1e3
wG, wQ, wS, wW = g * kq + G1 * kp, q * kq, S1 * kp, W1 * kp
winst = max(wG + wQ + 0.5 * wS + 0.6 * wW, wG + wS + 0.7 * wQ + 0.6 * wW, wG + wW + 0.7 * wQ + 0.5 * wS)
wqs = wG + 0.3 * wQ
wfin = winst + 0.6 * wqs
wnet = wqs + 0.6 * wqs
for name, ex, key, tol in (("Pos. 2  M_d [kNm]", Md, "p2_Md", 0), ("Pos. 2  V_d [kN]", Vd, "p2_Vd", 0),
                           ("Pos. 2  η Biegung", eta_m, "p2_eta_m", 0.011), ("Pos. 2  η Schub", eta_v, "p2_eta_v", 0.011),
                           ("Pos. 2  ℓ_ef·h/b² (Fall 1b)", kipp1, "p2_kipp1", 0),
                           ("Pos. 2  ℓ_ef·h/b² (Fall 2)", kipp2, "p2_kipp2", 0),
                           ("Pos. 2  η Kippen", eta_k, "p2_eta_k", 0.011),
                           ("Pos. 2  lichter Abstand ℓ1 [mm]", l1, "qd_l1", 0),
                           ("Pos. 2  η Querdruck unter Stütze 1", eta_qa, "qd_a_eta", 0.011),
                           ("Pos. 2  η Auflagerpressung", eta_qb, "qd_b_eta", 0.011),
                           ("Pos. 2  w_inst [mm]", winst, "w_inst", 0.02), ("Pos. 2  w_fin [mm]", wfin, "w_fin", 0.02),
                           ("Pos. 2  w_net,fin [mm]", wnet, "w_net", 0.02),
                           ("Pos. 2  η w_inst", winst / (6500 / 300), "eta_w1", 0.011),
                           ("Pos. 2  η w_fin", wfin / (6500 / 200), "eta_w2", 0.011),
                           ("Pos. 2  η w_net,fin", wnet / (6500 / 300), "eta_w3", 0.011)):
    vergleich(name, ex, R[key], tol_abs=tol)

# ------------------------------------------------------------------ Pos. 3
G3 = VG + 0.20 * 0.20 * 2.6 * 4.2
lf3 = lf9(G3, VQ, VS, VW)
n3, N3, km3 = kombi(lf3)
assert n3 == "G+Q"
lam3 = 2600 / (0.289 * 200)
eta3 = N3 * 1e3 / 200 ** 2 / (0.844 * km3 / gM * 21)     # k_c(45) = 0,844
NmaxF = max(v[0] for v in lf3.values())
assert max(lf3, key=lambda k: lf3[k][0]) == "G+Q+0,5S+0,6W"   # = LF 7
vergleich("Pos. 3  N_d [kN]", N3, R["p3_Nd"])
vergleich("Pos. 3  λ", lam3, R["p3_lam"])
vergleich("Pos. 3  η Knicken", eta3, R["p3_eta"], tol_abs=0.011)
vergleich("Pos. 3  max N_d Gründung [kN] (LF 7)", NmaxF, R["p3_NmaxF"])
assert R["p3_NmaxF_lf"] == 7

# ------------------------------------------------------------------ Bauteilliste
vol = 0.12 * 0.12 * 4.0 + 0.20 * 0.68 * 6.80 + 2 * 0.20 * 0.20 * 2.60
vergleich("Holzvolumen [m³]", vol, R["vol"], tol_rel=1e-9)

# ------------------------------------------------------------------ Ausgabe
print(f"{'Größe':40s} {'exakt':>11s} {'Dokument':>11s}")
for name, ex, no, ok in ergebnisse:
    print(f"{name:40s} {ex:11.4f} {no:11.4f}  {'ok' if ok else 'ABWEICHUNG'}")
fehler = [e for e in ergebnisse if not e[3]]
print(f"\nMaßgebend: Pos. 1 {n1} (k_mod {km1}), Pos. 2 {nM} (k_mod {km2}), Pos. 3 {n3} (k_mod {km3})")
print(f"Größte Ausnutzung: {max(eta1, eta_m, eta_v, eta_k, eta_qa, eta_qb, eta3):.3f} (Querdruck unter Stütze 1)")
if fehler:
    sys.exit(f"{len(fehler)} Abweichung(en)!")
print(f"Alle {len(ergebnisse)} Werte stimmen mit dem Dokument überein.")
