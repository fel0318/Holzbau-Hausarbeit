#!/usr/bin/env python3
"""Rechenkette der statischen Berechnung – Semesteraufgabe B3 Holzbau (Holzhaus).

Jeder im Dokument notierte Zahlenwert entsteht hier. Wie bei einer Handrechnung werden
Zwischenergebnisse kaufmännisch gerundet und mit dem gerundeten Wert weitergerechnet, damit jede
notierte Gleichung exakt aufgeht. Am Ende wird die Kette gegen die ungerundete Rechnung geprüft.

    python3 rechnung.py      -> druckt die Kette und prüft sie
"""
from decimal import Decimal, ROUND_HALF_UP

D = Decimal


def d(x):
    return x if isinstance(x, Decimal) else Decimal(str(x))


def rd(x, n):
    """Kaufmännisch auf n Nachkommastellen runden (Decimal)."""
    return d(x).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)


def fz(x, n):
    """Deutsche Zahl mit n Nachkommastellen; ab 10 000 mit schmalem Tausenderabstand."""
    s = f"{rd(x, n):.{n}f}"
    neg = s.startswith("-")
    s = s.lstrip("-")
    ganz, _, rest = s.partition(".")
    if len(ganz) > 4:
        g = ""
        while len(ganz) > 3:
            g = " " + ganz[-3:] + g
            ganz = ganz[:-3]
        ganz += g
    return ("−" if neg else "") + ganz + ("," + rest if rest else "")


def tab_interp(tab, x):
    """Lineare Interpolation in einer Tabelle {x: y} (wie von Hand: auf 3 Stellen)."""
    xs = sorted(tab)
    for a, b in zip(xs, xs[1:]):
        if a <= x <= b:
            return a, b, tab[a], tab[b], rd(tab[a] + (tab[b] - tab[a]) * (d(x) - a) / (b - a), 3)
    raise ValueError(x)


# =====================================================================================
# Beiwerte, Baustoffe (Formelsammlung F6.1 Grundlagen Holzbau / DIN EN 1995-1-1/NA)
# =====================================================================================
gG, gQ, gM = D("1.35"), D("1.5"), D("1.3")
PSI0 = {"Q": D("0.7"), "S": D("0.5"), "W": D("0.6")}
PSI2 = {"Q": D("0.3"), "S": D("0"), "W": D("0")}
KMOD = {"ständig": D("0.6"), "lang": D("0.7"), "mittel": D("0.8"), "kurz": D("0.9"), "kurz/sehr kurz": D("1.0")}
KLED = {"G": "ständig", "Q": "mittel", "S": "kurz", "W": "kurz/sehr kurz"}
RANG = ["ständig", "lang", "mittel", "kurz", "kurz/sehr kurz"]
KDEF = D("0.6")
GAMMA_HOLZ = D("4.2")          # kN/m³

C24 = dict(fm=D(24), ft0=D(14), ft90=D("0.4"), fc0=D(21), fc90=D("2.5"), fv=D("4.0"), kcr=D("0.5"),
           E0=D(11000), E90=D(370), G=D(690), rk=D(350), rm=D(420))
GL24h = dict(fm=D(24), ft0=D("19.2"), ft90=D("0.5"), fc0=D(24), fc90=D("2.5"), fv=D("3.5"), kcr=D("0.714"),
             E0=D(11500), E90=D(300), G=D(650), rk=D(385), rm=D(420))

# Knickbeiwerte k_c C24 (Formelsammlung Folie 121, Auszug)
KC_C24 = {D(40): D("0.885"), D(45): D("0.844"), D(50): D("0.794"), D(110): D("0.254"), D(115): D("0.234"),
          D(120): D("0.216"), D(125): D("0.200"), D(130): D("0.186"), D(135): D("0.173"), D(140): D("0.162"),
          D(145): D("0.151"), D(150): D("0.142")}
# Kippbeiwerte k_crit GL24h (Folie 131, Auszug): bis 180 -> 1,000; 200 -> 0,995
KCRIT_GL24h = {D(100): D("1.000"), D(120): D("1.000"), D(140): D("1.000"), D(160): D("1.000"),
               D(180): D("1.000"), D(200): D("0.995")}


def fd(kmod, fk, n=2):
    return rd(kmod / gM * fk, n)


def kombinationen(akt):
    """Kombinationen nach DIN EN 1990 (6.10) für ständige Last G und veränderliche Q/S/W.
    akt: Liste der vorhandenen veränderlichen Einwirkungen in Reihenfolge, z. B. ["Q", "S", "W"].
    Rückgabe: Liste (Bezeichnung, Leit, [Begleit])."""
    if akt == ["S", "W"]:
        return [("G", None, []), ("G + S", "S", []), ("G + W", "W", []),
                ("G + S + 0,6·W", "S", ["W"]), ("G + W + 0,5·S", "W", ["S"])]
    return [("G", None, []), ("G + Q", "Q", []), ("G + S", "S", []), ("G + W", "W", []),
            ("G + Q + 0,5·S", "Q", ["S"]), ("G + S + 0,7·Q", "S", ["Q"]),
            ("G + Q + 0,5·S + 0,6·W", "Q", ["S", "W"]), ("G + S + 0,7·Q + 0,6·W", "S", ["Q", "W"]),
            ("G + W + 0,7·Q + 0,5·S", "W", ["Q", "S"])]


def anteile(Ek):
    """Bemessungsanteile je Einwirkung: voll (γ·E_k) und als Begleitwert (ψ0·γ·E_k), gerundet auf 0,01."""
    t = {"G": rd(gG * Ek["G"], 2)}
    for k in Ek:
        if k == "G":
            continue
        t[k] = rd(gQ * Ek[k], 2)
        t[k + "0"] = rd(PSI0[k] * t[k], 2)
    return t


def lk_tabelle(Ek, akt, terme=None):
    """Lastkombinationstabelle: E_d als Summe der gerundeten Anteile, KLED, k_mod, E_d/k_mod."""
    t = terme or anteile(Ek)
    zeilen = []
    for i, (name, leit, begl) in enumerate(kombinationen(akt), 1):
        summanden = [t["G"]] + ([t[leit]] if leit else []) + [t[b + "0"] for b in begl]
        # E_d ohne Zwischenrundung (nachrechenbar aus Faktor · E_k), erst am Ende auf 0,01 gerundet
        faktoren = [(gG, "G")] + ([(gQ, leit)] if leit else []) + [(PSI0[b] * gQ, b) for b in begl]
        Ed = rd(sum(f * Ek[k] for f, k in faktoren), 2)
        dauer = max([KLED["G"]] + [KLED[x] for x in ([leit] if leit else []) + begl], key=RANG.index)
        km = KMOD[dauer]
        zeilen.append(dict(lf=i, name=name, summanden=summanden, faktoren=faktoren, Ed=Ed, kled=dauer, kmod=km,
                           quot=rd(Ed / km, 1)))
    mg = max(zeilen, key=lambda z: Ed_q(z))
    return zeilen, mg


def Ed_q(z):
    return z["Ed"] / z["kmod"]


# =====================================================================================
R = {}      # gerundete Werte (Decimal) für Skizzen und Kontrolle
S = {}      # formatierte Platzhalter für die Vorlage


def put(key, val, n):
    R[key] = rd(val, n)
    S[key] = fz(val, n)
    return R[key]


# ------------------------------------------------------------------ Kap. 2: Lasten
L = D("6.50")           # Stützweite Unterzug
LD = D("4.00")          # Stützweite Deckenbalken (Zweifeldträger)
g_decke, q_decke = D("2.50"), D("2.00")
H1, H2 = D("4.00"), D("2.60")
b1 = h1 = D("0.12")
bU, hU = D("0.20"), D("0.68")
b2 = h2 = D("0.20")
UE = D("0.05")          # Überstand Unterzug über Außenkante Stütze 2
LU = L + b2 + 2 * UE    # Gesamtlänge Unterzug 6,80 m
E_DB = D("0.625")       # Achsabstand Deckenbalken
B_DB = D("0.10")        # Breite Deckenbalken

put("eUZ", D("1.25") * LD, 2)                         # Einzugsbreite 5,00 m
put("g1", g_decke * R["eUZ"], 2)                      # 12,50 kN/m
put("q", q_decke * R["eUZ"], 2)                       # 10,00 kN/m
put("g2_roh", bU * hU * GAMMA_HOLZ, 3)                # 0,571 kN/m
put("g2_ue", R["g2_roh"] * LU / L, 3)                 # 0,597 kN/m (inkl. Überstände)
put("g2", D("0.60"), 2)                               # angesetzt
assert R["g2"] >= R["g2_ue"]
put("g", R["g1"] + R["g2"], 2)                        # 13,10 kN/m
put("eg_st1", b1 * h1 * H1 * GAMMA_HOLZ, 3)           # 0,242 kN
put("eg_st1_a", D("0.25"), 2)
assert R["eg_st1_a"] >= R["eg_st1"]
put("G1", D("10.00") + R["eg_st1_a"], 2)              # 10,25 kN
put("S1", D("13.00"), 2)
put("W1", D("2.00"), 2)
put("eg_st2", b2 * h2 * H2 * GAMMA_HOLZ, 3)           # 0,437 kN
put("eg_st2_a", rd(R["eg_st2"], 2), 2)                # 0,44 kN

# Zweifeldträger: Auflagerkräfte je m Unterzug
put("A_dlt", D("0.375") * LD, 2)                      # 1,50 m
put("B_dlt", D("1.25") * LD, 2)                       # 5,00 m

# ------------------------------------------------------------------ Pos. 1: Stütze 1
E1 = {"G": R["G1"], "S": R["S1"], "W": R["W1"]}
T1 = anteile(E1)
LK1, MG1 = lk_tabelle(E1, ["S", "W"], T1)
assert MG1["lf"] == 2
put("p1_Nd", MG1["Ed"], 2)
put("p1_kmod", MG1["kmod"], 1)
put("p1_A", D(12) * D(12), 0)
put("p1_i", D("0.289") * 12, 2)                       # 3,47 cm
put("p1_lam", D(400) / R["p1_i"], 1)                  # 115,3
a_, b_, ka, kb, kc = tab_interp(KC_C24, R["p1_lam"])
R.update(p1_kc_a=a_, p1_kc_b=b_, p1_kc_ka=ka, p1_kc_kb=kb)
S.update(p1_kc_a=fz(a_, 0), p1_kc_b=fz(b_, 0), p1_kc_ka=fz(ka, 3), p1_kc_kb=fz(kb, 3))
put("p1_kc", kc, 3)                                   # 0,233
put("p1_fc0d", fd(R["p1_kmod"], C24["fc0"]), 2)       # 14,54
put("p1_sig", R["p1_Nd"] / R["p1_A"] * 10, 2)         # 2,32
put("p1_kcf", R["p1_kc"] * R["p1_fc0d"], 2)           # 3,39
put("p1_eta", R["p1_sig"] / R["p1_kcf"], 2)           # 0,68
put("p1_eta_d", R["p1_sig"] / R["p1_fc0d"], 2)        # Druck ohne Knicken
# Vordimensionierung 10/10
put("p1v_i", D("0.289") * 10, 2)
put("p1v_lam", D(400) / R["p1v_i"], 1)
a_, b_, ka, kb, kc = tab_interp(KC_C24, R["p1v_lam"])
S.update(p1v_kc_a=fz(a_, 0), p1v_kc_b=fz(b_, 0), p1v_kc_ka=fz(ka, 3), p1v_kc_kb=fz(kb, 3))
put("p1v_kc", kc, 3)
put("p1v_sig", R["p1_Nd"] / 100 * 10, 2)
put("p1v_kcf", R["p1v_kc"] * R["p1_fc0d"], 2)
put("p1v_eta", R["p1v_sig"] / R["p1v_kcf"], 2)
assert R["p1v_eta"] > 1
# Kontrolle LF mit Wind (k_mod = 1,0)
lf4 = next(z for z in LK1 if z["lf"] == 4)
put("p1_N4", lf4["Ed"], 2)
put("p1_fc0d4", fd(D("1.0"), C24["fc0"]), 2)
put("p1_sig4", R["p1_N4"] / R["p1_A"] * 10, 2)
put("p1_eta4", R["p1_sig4"] / rd(R["p1_kc"] * R["p1_fc0d4"], 2), 2)
S["p1_kcf4"] = fz(R["p1_kc"] * R["p1_fc0d4"], 2)
assert R["p1_eta4"] < R["p1_eta"]

# ------------------------------------------------------------------ Pos. 2: Unterzug
put("l2_8", L * L / 8, 3)                             # 5,281 m²
put("l_4", L / 4, 3)                                  # 1,625 m
put("l_2", L / 2, 2)                                  # 3,25 m
put("Mg", R["g"] * R["l2_8"], 2)                      # 69,18
put("MG", R["G1"] * R["l_4"], 2)                      # 16,66
put("MGk", R["Mg"] + R["MG"], 2)                      # 85,84
put("MQk", R["q"] * R["l2_8"], 2)                     # 52,81
put("MSk", R["S1"] * R["l_4"], 2)                     # 21,13
put("MWk", R["W1"] * R["l_4"], 2)                     # 3,25
put("gL", R["g"] * L, 2)                              # 85,15
put("VGk", (R["gL"] + R["G1"]) / 2, 2)                # 47,70
put("VQk", R["q"] * R["l_2"], 2)                      # 32,50
put("VSk", R["S1"] / 2, 2)                            # 6,50
put("VWk", R["W1"] / 2, 2)                            # 1,00
EM = {"G": R["MGk"], "Q": R["MQk"], "S": R["MSk"], "W": R["MWk"]}
EV = {"G": R["VGk"], "Q": R["VQk"], "S": R["VSk"], "W": R["VWk"]}
TM, TV = anteile(EM), anteile(EV)
LK2M, MG2 = lk_tabelle(EM, ["Q", "S", "W"], TM)
LK2V, MG2V = lk_tabelle(EV, ["Q", "S", "W"], TV)
assert MG2["lf"] == 2 and MG2V["lf"] == 2
put("p2_Md", MG2["Ed"], 2)                            # 195,10
put("p2_Vd", MG2V["Ed"], 2)                           # 113,15
put("p2_kmod", MG2["kmod"], 1)
put("p2_qd", gG * R["g"] + gQ * R["q"], 2)            # Bemessungslast LF 2 (nur Skizze)
put("p2_Pd", T1["G"], 2)                              # 13,84
put("p2_Vm", R["p2_Pd"] / 2, 2)                       # 6,92
# Vordimensionierung
put("p2_fmd", fd(R["p2_kmod"], GL24h["fm"]), 2)       # 14,77
put("p2_erfW", R["p2_Md"] * 1000 / R["p2_fmd"], 0)    # 13 209 cm³
put("p2_erfh", (6 * R["p2_erfW"] / 20).sqrt(), 1)     # 63,0 cm
put("p2_hfaust", L * 100 / 10, 0)                     # ℓ/10 = 65 cm
put("p2_A", D(20) * 68, 0)
put("p2_W", D(20) * 68 ** 2 / 6, 0)                   # 15 413
put("p2_I", D(20) * 68 ** 3 / 12, 0)                  # 524 053
# Biegung
put("p2_sig", R["p2_Md"] / R["p2_W"] * 1000, 2)       # 12,66
put("p2_eta_m", R["p2_sig"] / R["p2_fmd"], 2)         # 0,86
# Schub
put("p2_fvd", fd(R["p2_kmod"], GL24h["fv"]), 2)       # 2,15
put("p2_kcrA", GL24h["kcr"] * R["p2_A"], 1)           # 971,0
put("p2_15V", D("1.5") * R["p2_Vd"], 2)               # 169,73
put("p2_tau", R["p2_15V"] / R["p2_kcrA"] * 10, 2)     # 1,75
put("p2_eta_v", R["p2_tau"] / R["p2_fvd"], 2)         # 0,81
put("p2_bef", GL24h["kcr"] * 20, 1)                   # 14,3 cm
# Kippen
put("p2_lef1", D("62.5") + 2 * 68, 1)                 # 198,5 cm
put("p2_kipp1", R["p2_lef1"] * 10 * 680 / D(200) ** 2, 1)   # 33,7
put("p2_lef2", D("0.9") * 650 + 2 * 68, 0)            # 721 cm
put("p2_kipp2", R["p2_lef2"] * 10 * 680 / D(200) ** 2, 1)   # 122,6
assert R["p2_kipp1"] <= 100 and R["p2_kipp2"] <= 180     # k_crit = 1,0 (GL24h)
put("p2_kcrit", D("1.0"), 1)
put("p2_hb", D(68) / 20, 1)
put("p2_eta_k", R["p2_sig"] / (R["p2_kcrit"] * R["p2_fmd"]), 2)
# Querdruck a) unter Stütze 1 (benachbarte Deckenbalken -> l1 < 2h -> k_c,90 = 1,0)
put("qd_l1", (E_DB / 2 - B_DB / 2 - b1 / 2) * 1000, 1)   # lichter Abstand 202,5 mm
assert R["qd_l1"] < 2 * 680
put("qd_a_lef", D(120) + 2 * 30, 0)                   # 180 mm
put("qd_a_A", R["qd_a_lef"] * 120 / 100, 0)           # 216 cm²
put("qd_a_F", R["p1_Nd"], 2)
put("qd_a_sig", R["qd_a_F"] / R["qd_a_A"] * 10, 2)    # 1,54
put("qd_a_f", fd(R["p1_kmod"], GL24h["fc90"]), 2)     # 1,73
put("qd_a_kc90", D("1.0"), 2)
put("qd_a_eta", R["qd_a_sig"] / (R["qd_a_kc90"] * R["qd_a_f"]), 2)   # 0,89
# Querdruck b) Auflager auf Stütze 2 (Einzelauflager, l = 200 <= 400 mm, BSH -> k_c,90 = 1,75)
put("qd_b_lef", D(30) + 200 + 30, 0)                  # 260 mm
put("qd_b_A", R["qd_b_lef"] * 200 / 100, 0)           # 520 cm²
put("qd_b_F", R["p2_Vd"], 2)
put("qd_b_sig", R["qd_b_F"] / R["qd_b_A"] * 10, 2)    # 2,18
put("qd_b_f", fd(R["p2_kmod"], GL24h["fc90"]), 2)     # 1,54
put("qd_b_kc90", D("1.75"), 2)
put("qd_b_kf", R["qd_b_kc90"] * R["qd_b_f"], 2)       # 2,70
put("qd_b_eta", R["qd_b_sig"] / R["qd_b_kf"], 2)      # 0,81
# erforderliche Aufstandsfläche (für die Wahl von Stütze 2)
put("qd_b_erfA", R["qd_b_F"] * 10 / R["qd_b_kf"], 0)           # 419 cm²
put("qd_b_erfb", (-6 + (D(36) + 4 * R["qd_b_erfA"]).sqrt()) / 2, 1)   # b·(b + 6) >= erf A -> 17,7 cm
# Durchbiegung
put("p2_Imm", R["p2_I"] / D(10) ** 5, 4)              # 5,2405 (·10⁹ mm⁴)
put("kw_q", D(5) / 384 * D(6500) ** 4 / (D(11500) * R["p2_Imm"] * D(10) ** 9), 4)   # 0,3857
put("kw_P", D(6500) ** 3 / (48 * D(11500) * R["p2_Imm"] * D(10) ** 9) * 1000, 4)    # 0,0949
put("w_g", R["kw_q"] * R["g"], 2)
put("w_G", R["kw_P"] * R["G1"], 2)
put("w_q", R["kw_q"] * R["q"], 2)
put("w_S", R["kw_P"] * R["S1"], 2)
put("w_W", R["kw_P"] * R["W1"], 2)
WINST = {"Q": {}, "S": {}, "W": {}}
for leit in WINST:
    for k, w in (("Q", R["w_q"]), ("S", R["w_S"]), ("W", R["w_W"])):
        WINST[leit][k] = w if k == leit else rd(PSI0[k] * w, 2)
    WINST[leit]["sum"] = R["w_g"] + R["w_G"] + WINST[leit]["Q"] + WINST[leit]["S"] + WINST[leit]["W"]
leit_w = max(WINST, key=lambda k: WINST[k]["sum"])
assert leit_w == "Q"
put("w_inst", WINST["Q"]["sum"], 2)                   # 10,61
put("w_qsQ", rd(PSI2["Q"] * R["w_q"], 2), 2)          # 1,16
put("w_qs", R["w_g"] + R["w_G"] + R["w_qsQ"], 2)      # 7,18
put("w_creep", KDEF * R["w_qs"], 2)                   # 4,31
put("w_fin", R["w_inst"] + R["w_creep"], 2)           # 14,92
put("w_net", R["w_qs"] + R["w_creep"], 2)             # 11,49
put("l300", D(6500) / 300, 2)                         # 21,67
put("l200", D(6500) / 200, 2)                         # 32,50
put("eta_w1", R["w_inst"] / R["l300"], 2)
put("eta_w2", R["w_fin"] / R["l200"], 2)
put("eta_w3", R["w_net"] / R["l300"], 2)

# ------------------------------------------------------------------ Pos. 3: Stütze 2
put("G3", R["VGk"] + R["eg_st2_a"], 2)                # 48,14
E3 = {"G": R["G3"], "Q": R["VQk"], "S": R["VSk"], "W": R["VWk"]}
T3 = anteile(E3)
LK3, MG3 = lk_tabelle(E3, ["Q", "S", "W"], T3)
assert MG3["lf"] == 2
put("p3_Nd", MG3["Ed"], 2)                            # 113,74
put("p3_kmod", MG3["kmod"], 1)
put("p3_A", D(20) * 20, 0)
put("p3_i", D("0.289") * 20, 2)                       # 5,78
put("p3_lam", D(260) / R["p3_i"], 1)                  # 45,0
assert R["p3_lam"] == 45
put("p3_kc", KC_C24[D(45)], 3)                        # 0,844
put("p3_fc0d", fd(R["p3_kmod"], C24["fc0"]), 2)       # 12,92
put("p3_sig", R["p3_Nd"] / R["p3_A"] * 10, 2)         # 2,84
put("p3_kcf", R["p3_kc"] * R["p3_fc0d"], 2)           # 10,90
put("p3_eta", R["p3_sig"] / R["p3_kcf"], 2)           # 0,26
NmaxF = max(LK3, key=lambda z: z["Ed"])               # Gründung: größtes E_d (ohne k_mod)
put("p3_NmaxF", NmaxF["Ed"], 2)
R["p3_NmaxF_lf"] = NmaxF["lf"]
S["p3_NmaxF_lf"] = str(NmaxF["lf"])

# Bauteilliste
put("vol1", b1 * h1 * H1, 4)                          # exakt, daher 4 Stellen
put("vol2", bU * hU * LU, 4)
put("vol3", 2 * b2 * h2 * H2, 4)
put("vol", R["vol1"] + R["vol2"] + R["vol3"], 4)
assert R["vol"] == b1 * h1 * H1 + bU * hU * LU + 2 * b2 * h2 * H2
S["LU"] = fz(LU, 2)


# =====================================================================================
# Kontrolle gegen ungerundete Rechnung
# =====================================================================================
def exakt():
    G1 = 10.25
    Nd1 = 1.35 * G1 + 1.5 * 13
    i1 = 0.289 * 120
    lam1 = 4000 / i1
    kc1 = 0.234 + (lam1 - 115) / 5 * (0.216 - 0.234)
    eta1 = Nd1 * 1e3 / 14400 / (kc1 * 0.9 / 1.3 * 21)
    g, q, Lm = 13.1, 10.0, 6.5
    MG = g * Lm ** 2 / 8 + G1 * Lm / 4
    MQ = q * Lm ** 2 / 8
    Md = 1.35 * MG + 1.5 * MQ
    Vd = 1.35 * (g * Lm / 2 + G1 / 2) + 1.5 * q * Lm / 2
    W, I = 200 * 680 ** 2 / 6, 200 * 680 ** 3 / 12
    fmd = 0.8 / 1.3 * 24
    eta_m = Md * 1e6 / W / fmd
    eta_v = 1.5 * Vd * 1e3 / (0.714 * 200 * 680) / (0.8 / 1.3 * 3.5)
    eta_qa = Nd1 * 1e3 / (180 * 120) / (1.0 * 0.9 / 1.3 * 2.5)
    eta_qb = Vd * 1e3 / (260 * 200) / (1.75 * 0.8 / 1.3 * 2.5)
    kq = 5 * 6500 ** 4 / (384 * 11500 * I)
    kp = 6500 ** 3 / (48 * 11500 * I) * 1e3
    wG, wQ, wS, wW = g * kq + G1 * kp, q * kq, 13 * kp, 2 * kp
    winst = wG + wQ + 0.5 * wS + 0.6 * wW
    wqs = wG + 0.3 * wQ
    wfin = winst + 0.6 * wqs
    wnet = wqs * 1.6
    G3 = g * Lm / 2 + G1 / 2 + 0.2 * 0.2 * 2.6 * 4.2
    Nd3 = 1.35 * G3 + 1.5 * q * Lm / 2
    eta3 = Nd3 * 1e3 / 40000 / (0.844 * 0.8 / 1.3 * 21)
    return dict(p1_Nd=Nd1, p1_eta=eta1, p2_Md=Md, p2_Vd=Vd, p2_eta_m=eta_m, p2_eta_v=eta_v, qd_a_eta=eta_qa,
                qd_b_eta=eta_qb, w_inst=winst, w_fin=wfin, w_net=wnet, p3_Nd=Nd3, p3_eta=eta3,
                eta_w1=winst / (6500 / 300), eta_w2=wfin / 32.5, eta_w3=wnet / (6500 / 300))


def pruefen(ausgabe=False):
    ex = exakt()
    for k, v in ex.items():
        hv = float(R[k])
        abw = abs(hv - v) / abs(v) * 100
        if ausgabe:
            print(f"  {k:10s} Kette {hv:10.4f}   exakt {v:10.4f}   Abw. {abw:5.2f} %")
        grenze = 1.6 if k.startswith("eta") or "_eta" in k else 0.1
        assert abw < grenze, f"Handkette weicht ab: {k}"


pruefen()

if __name__ == "__main__":
    print("Pos. 1  Lastkombinationen:")
    for z in LK1:
        print(f"  LF {z['lf']} {z['name']:26s} {' + '.join(fz(s, 2) for s in z['summanden']):34s} = "
              f"{fz(z['Ed'], 2):>7s}  {z['kled']:15s} {fz(z['kmod'], 1)}  {fz(z['quot'], 1)}")
    print("Pos. 2  Lastkombinationen (M / V):")
    for zm, zv in zip(LK2M, LK2V):
        print(f"  LF {zm['lf']} {zm['name']:26s} Md = {fz(zm['Ed'], 2):>7s} ({fz(zm['quot'], 1):>6s})   "
              f"Vd = {fz(zv['Ed'], 2):>7s} ({fz(zv['quot'], 1):>6s})  kmod {fz(zm['kmod'], 1)}")
    print("Pos. 3  Lastkombinationen:")
    for z in LK3:
        print(f"  LF {z['lf']} {z['name']:26s} Nd = {fz(z['Ed'], 2):>7s}  ({fz(z['quot'], 1)})")
    print("Durchbiegung w_inst je Leiteinwirkung:", {k: fz(v["sum"], 2) for k, v in WINST.items()})
    for k in sorted(S):
        print(f"  {k:12s} {S[k]}")
    print("Kontrolle gegen ungerundete Rechnung:")
    pruefen(True)
    print("OK")
