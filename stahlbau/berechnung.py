#!/usr/bin/env python3
"""
Hausuebung bi3 - Grundlagen Stahlbau 2026/27, Matrikelnummer 3909852
Handrechnung aller Zahlenwerte (a bis f). Liefert das Dictionary R mit allen Ergebnissen.
Aufruf direkt: druckt einen Kontrollbericht.
"""
import math

# ------------------------------------------------------------------ Geometrie [m]
L1 = 18.30          # Feld E-B (Pos. 1)
a = 6.80            # Kragarm B-G (Pos. 1)
L2 = 8.10           # eingehaengter Traeger G-C (Pos. 2)
xQ = 10.00          # Lage Q2 ab Achse Pos. 3
h = 10.60           # Stuetzenhoehe
eB = 4.20           # Einflussbreite
LP1 = L1 + a        # 25.10 m Laenge Pos. 1
LT = LP1 + L2       # 33.20 m Gesamtlaenge

# ------------------------------------------------------------------ Lasten (charakteristisch)
g1k, g2k = 7.4, 11.4            # kN/m
qA = 2.0                        # kN/m^2, Kat. D1 (DIN EN 1991-1-1/NA Tab. 6.1DE)
q1k = qA * eB                   # 8.40 kN/m
Q2k = 75.0                      # kN
wA = 2.40                       # kN/m^2
wk = wA * eB                    # 10.08 kN/m

gG, gQ = 1.35, 1.50
psi0 = {"q": 0.7, "Q": 0.8, "w": 0.6}
E = 21000.0                     # kN/cm^2

# ------------------------------------------------------------------ Querschnittswerte (Schneider Bautabellen)
HEB450 = dict(h=45.0, b=30.0, tw=1.4, tf=2.6, r=2.7, A=218.0, Iy=79890.0, Wel=3551.0, Wpl=3982.0,
              Sy=1991.0, Avz=79.66, iy=19.14, Iz=11720.0, iz=7.33, G=171.0)
HEM600 = dict(h=62.0, b=30.5, tw=2.1, tf=4.0, r=2.7, A=363.7, Iy=237400.0, Wel=7660.0, Wpl=8772.0,
              iy=25.55, Iz=18980.0, iz=7.22, IT=1564.0, Iw=15910000.0, G=285.0)
HEB200 = dict(h=20.0, b=20.0, tw=0.9, tf=1.5, r=1.8, A=78.1, Iy=5696.0, iy=8.54, Iz=2003.0, iz=5.07,
              G=61.3)
# Kandidaten Pos. 2 (S460): Wpl bzw. Wel [cm^3], Geometrie fuer Klassifizierung [mm], Gewicht [kg/m]
PROFILE_POS2 = [
    # Reihe, Groesse, h, b, tw, tf, r, Wel, Wpl, Avz, G
    ("IPE", 270, 270, 135, 6.6, 10.2, 15, 428.9, 484.0, 22.14, 36.1),
    ("IPE", 300, 300, 150, 7.1, 10.7, 15, 557.1, 628.4, 25.68, 42.2),
    ("HEA", 200, 190, 200, 6.5, 10.0, 18, 388.6, 429.5, 18.08, 42.3),
    ("HEA", 220, 210, 220, 7.0, 11.0, 18, 515.2, 568.5, 20.67, 50.5),
    ("HEB", 180, 180, 180, 8.5, 14.0, 15, 425.7, 481.4, 20.24, 51.2),
    ("HEB", 200, 200, 200, 9.0, 15.0, 18, 569.6, 642.5, 24.83, 61.3),
    ("HEM", 140, 160, 146, 13.0, 22.0, 12, 411.4, 493.8, 30.39, 63.2),
    ("HEM", 160, 180, 166, 14.0, 23.0, 15, 566.5, 674.6, 35.33, 76.2),
]


def fy(steel):
    return {"S235": 23.5, "S355": 35.5, "S460": 46.0}[steel]


def eps(steel):
    return math.sqrt(23.5 / fy(steel))


# ------------------------------------------------------------------ Statik linker Rahmen (Pos. 3 + Pos. 1)
def rahmen(g1=0.0, qF=0.0, qK=0.0, RG=0.0, Q=0.0, wc=0.0):
    """Linker Rahmen: g1 auf 0..LP1, qF Feld 0..L1, qK Kragarm L1..LP1, RG Einzellast in G,
    Q bei xQ, wc Wind auf Pos. 3. Rueckgabe: Auflagerkraefte und Eckmoment."""
    sum_MB = (g1 * (L1 ** 2 / 2 - a ** 2 / 2) + qF * L1 ** 2 / 2 - qK * a ** 2 / 2
              + Q * (L1 - xQ) - RG * a - wc * h * h / 2)
    Av = sum_MB / L1
    Fv = g1 * LP1 + qF * L1 + qK * a + RG + Q
    Bv = Fv - Av
    return dict(Av=Av, Bv=Bv, HA=-wc * h, ME=wc * h ** 2 / 2, Fv=Fv, sum_MB=sum_MB)


def M_field(x, d):
    """Biegemoment Pos. 1 im Feld 0 <= x <= L1 (positiv = Zug unten)."""
    p = d["g1"] + d["qF"]
    return d["ME"] + d["Av"] * x - p * x ** 2 / 2 - d["Q"] * max(0.0, x - xQ)


def V_field(x, d, rechts=False):
    p = d["g1"] + d["qF"]
    v = d["Av"] - p * x
    if x > xQ or (rechts and abs(x - xQ) < 1e-12):
        v -= d["Q"]
    return v


def M_krag(x, d):
    s = LP1 - x
    return -(d["g1"] + d["qK"]) * s ** 2 / 2 - d["RG"] * s


def kombi(name, g=1.35, qF=0.0, qK=0.0, qP2=0.0, Q=0.0, w=0.0):
    """Bemessungskombination: Faktoren je Lastfall. qF/qK/qP2 = Faktor Nutzlast Feld / Kragarm / Pos.2."""
    d = dict(name=name)
    d["g1"] = g * g1k
    d["g2"] = g * g2k
    d["qF"] = qF * q1k
    d["qK"] = qK * q1k
    d["qP2"] = qP2 * q1k
    d["Q"] = Q * Q2k
    d["w"] = w * wk
    d["RG"] = (d["g2"] + d["qP2"]) * L2 / 2
    d["Cv"] = d["RG"]
    r = rahmen(d["g1"], d["qF"], d["qK"], d["RG"], d["Q"], d["w"])
    d.update(r)
    return d


def feldmax(d):
    """Maximales Feldmoment im Feld E-B und Stelle x0 (Querkraftnullstelle)."""
    p = d["g1"] + d["qF"]
    cands = []
    x1 = d["Av"] / p                       # Nullstelle vor Q
    if 0 <= x1 <= xQ:
        cands.append(x1)
    x2 = (d["Av"] - d["Q"]) / p            # Nullstelle hinter Q
    if xQ <= x2 <= L1:
        cands.append(x2)
    if V_field(xQ, d) >= 0 >= V_field(xQ, d, rechts=True):
        cands.append(xQ)
    cands += [0.0]
    xbest = max(cands, key=lambda x: M_field(x, d))
    return xbest, M_field(xbest, d)


# ------------------------------------------------------------------ Knicken
def chi_bk(lam, alpha):
    phi = 0.5 * (1 + alpha * (lam - 0.2) + lam ** 2)
    c = 1.0 / (phi + math.sqrt(phi ** 2 - lam ** 2))
    return min(1.0, c), phi


def chi_lt(lam, alpha, lam0=0.4, beta=0.75):
    phi = 0.5 * (1 + alpha * (lam - lam0) + beta * lam ** 2)
    c = 1.0 / (phi + math.sqrt(phi ** 2 - beta * lam ** 2))
    return min(1.0, c, 1.0 / lam ** 2), phi


def kappa_aus_ktank(cstar):
    """Loest kappa*tan(kappa) = c* (0 < kappa < pi/2) per Bisektion."""
    lo, hi = 1e-9, math.pi / 2 - 1e-12
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid * math.tan(mid) > cstar:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def kappa_exakt(cstar, n):
    """Exakte Knickbedingung Ein-Stiel-Rahmen mit angehaengten Pendelstuetzen:
    tan(k) = c* k / (k^2 + c* n/(1+n))."""
    m = n / (1 + n)
    f = lambda k: math.tan(k) - cstar * k / (k ** 2 + cstar * m)
    lo, hi = 1e-6, math.pi / 2 - 1e-9
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


# ================================================================== BERECHNUNG
R = {}

# ---------------- charakteristische Lastfaelle
RGg2 = g2k * L2 / 2
RGq = q1k * L2 / 2
LF = {
    "LF1": rahmen(g1=g1k),
    "LF2": rahmen(RG=RGg2),
    "LF3": rahmen(qF=q1k, qK=q1k, RG=RGq),
    "LF3a": rahmen(qF=q1k),
    "LF3b": rahmen(qK=q1k, RG=RGq),
    "LF4": rahmen(Q=Q2k),
    "LF5": rahmen(wc=wk),
}
LF["LF1"]["Cv"] = 0.0
LF["LF2"]["Cv"] = RGg2
LF["LF3"]["Cv"] = RGq
LF["LF3a"]["Cv"] = 0.0
LF["LF3b"]["Cv"] = RGq
LF["LF4"]["Cv"] = 0.0
LF["LF5"]["Cv"] = 0.0
LF["LF1"]["MB"] = -g1k * a ** 2 / 2
LF["LF2"]["MB"] = -RGg2 * a
LF["LF3"]["MB"] = -q1k * a ** 2 / 2 - RGq * a
LF["LF3a"]["MB"] = 0.0
LF["LF3b"]["MB"] = LF["LF3"]["MB"]
LF["LF4"]["MB"] = 0.0
LF["LF5"]["MB"] = 0.0
R["LF"] = LF
R["RGg2"], R["RGq"] = RGg2, RGq

# ---------------- b) maximales Feldmoment (Nutzlast nur im Feld E-B)
KF = {
    "KF1": kombi("KF1: q leitend", qF=gQ, Q=gQ * psi0["Q"], w=gQ * psi0["w"]),
    "KF2": kombi("KF2: Q2 leitend", qF=gQ * psi0["q"], Q=gQ, w=gQ * psi0["w"]),
    "KF3": kombi("KF3: Wind leitend", qF=gQ * psi0["q"], Q=gQ * psi0["Q"], w=gQ),
}
for k, d in KF.items():
    d["x0"], d["Mmax"] = feldmax(d)
    d["M_xQ"] = M_field(xQ, d)
R["KF"] = KF
kf = max(KF.values(), key=lambda d: d["Mmax"])
R["b_komb"] = kf["name"]
R["b_M"] = kf["Mmax"]
R["b_x0"] = kf["x0"]
R["b_V"] = V_field(kf["x0"], kf) if abs(kf["x0"] - xQ) > 1e-9 else max(abs(V_field(xQ, kf)), abs(V_field(xQ, kf, True)))
R["b_Av"] = kf["Av"]

# Querschnittsklasse HEB 450, S355 (Biegung)
e355 = eps("S355")
P = HEB450
c_f = (P["b"] * 10 - P["tw"] * 10 - 2 * P["r"] * 10) / 2
c_w = P["h"] * 10 - 2 * P["tf"] * 10 - 2 * P["r"] * 10
R["qk450"] = dict(eps=e355, cf=c_f, ctf=c_f / (P["tf"] * 10), lim_f1=9 * e355, cw=c_w,
                  ctw=c_w / (P["tw"] * 10), lim_w1=72 * e355)
R["Mpl450"] = P["Wpl"] * 35.5 / 100.0          # kNm
R["b_eta"] = R["b_M"] / R["Mpl450"]

# ---------------- c) Stuetzmoment ueber B
KS = kombi("KS: q leitend (voll) + Q2, w begleitend", qF=gQ, qK=gQ, qP2=gQ,
           Q=gQ * psi0["Q"], w=gQ * psi0["w"])
R["KS"] = KS
MB_d = -(KS["g1"] * a ** 2 / 2 + KS["qK"] * a ** 2 / 2 + KS["RG"] * a)
VBr = (KS["g1"] + KS["qK"]) * a + KS["RG"]
VBl = KS["Av"] - (KS["g1"] + KS["qF"]) * L1 - KS["Q"]
R["c_MB"] = MB_d
R["c_VBr"] = VBr
R["c_VBl"] = VBl
R["c_V"] = max(abs(VBl), abs(VBr))
# alternative Leiteinwirkungen fuer MB
KS2 = kombi("KS2: Q2 leitend", qF=gQ * psi0["q"], qK=gQ * psi0["q"], qP2=gQ * psi0["q"], Q=gQ, w=gQ * psi0["w"])
KS3 = kombi("KS3: Wind leitend", qF=gQ * psi0["q"], qK=gQ * psi0["q"], qP2=gQ * psi0["q"], Q=gQ * psi0["Q"], w=gQ)
for d in (KS2, KS3):
    d["MB"] = -(d["g1"] * a ** 2 / 2 + d["qK"] * a ** 2 / 2 + d["RG"] * a)
    d["VBl"] = d["Av"] - (d["g1"] + d["qF"]) * L1 - d["Q"]
R["KS2"], R["KS3"] = KS2, KS3

M_kNcm = abs(MB_d) * 100
R["c_sig"] = M_kNcm / P["Wel"]
R["c_sig_I"] = M_kNcm / P["Iy"] * P["h"] / 2
R["c_eta_sig"] = R["c_sig"] / 35.5
tauRd = 35.5 / math.sqrt(3)
R["tauRd"] = tauRd
R["c_tau"] = R["c_V"] * P["Sy"] / (P["Iy"] * P["tw"])
R["c_eta_tau"] = R["c_tau"] / tauRd
d_web = (P["h"] - 2 * P["tf"] - 2 * P["r"])            # cm
z1 = d_web / 2
S1 = P["Sy"] - P["tw"] * z1 ** 2 / 2
R["c_d"], R["c_z1"], R["c_S1"] = d_web, z1, S1
R["c_sig1"] = M_kNcm / P["Iy"] * z1
R["c_tau1"] = R["c_V"] * S1 / (P["Iy"] * P["tw"])
R["c_sigv"] = math.sqrt(R["c_sig1"] ** 2 + 3 * R["c_tau1"] ** 2)
R["c_eta_sigv"] = R["c_sigv"] / 35.5
R["Vpl450"] = P["Avz"] * tauRd
R["c_etaV"] = R["c_V"] / R["Vpl450"]
R["c_etaM"] = abs(MB_d) / R["Mpl450"]
R["c_hw_tw"] = (P["h"] - 2 * P["tf"]) / P["tw"]
R["c_lim_beul"] = 72 * e355 / 1.2

# ---------------- d) Pos. 2
qd2 = gG * g2k + gQ * q1k
R["d_qd"] = qd2
R["d_M"] = qd2 * L2 ** 2 / 8
R["d_V"] = qd2 * L2 / 2
e460 = eps("S460")
R["d_eps"] = e460
R["d_Werf"] = R["d_M"] * 100 / 46.0
rows = []
for (ser, size, hh, bb, tw, tf, rr, Wel, Wpl, Avz, G) in PROFILE_POS2:
    cf = (bb - tw - 2 * rr) / 2
    cw = hh - 2 * tf - 2 * rr
    ctf, ctw = cf / tf, cw / tw
    if ctf <= 9 * e460:
        kf_ = 1
    elif ctf <= 10 * e460:
        kf_ = 2
    elif ctf <= 14 * e460:
        kf_ = 3
    else:
        kf_ = 4
    kw_ = 1 if ctw <= 72 * e460 else (2 if ctw <= 83 * e460 else (3 if ctw <= 124 * e460 else 4))
    qk = max(kf_, kw_)
    W = Wpl if qk <= 2 else Wel
    MRd = W * 46.0 / 100
    rows.append(dict(ser=ser, size=size, ctf=ctf, ctw=ctw, qk=qk, W=W, MRd=MRd, eta=R["d_M"] / MRd, G=G,
                     Avz=Avz, Wel=Wel, Wpl=Wpl, cf=cf, cw=cw, tf=tf, tw=tw))
R["d_rows"] = rows
ipe300 = [r for r in rows if r["ser"] == "IPE" and r["size"] == 300][0]
ipe270 = [r for r in rows if r["ser"] == "IPE" and r["size"] == 270][0]
R["d_ipe300"], R["d_ipe270"] = ipe300, ipe270
R["d_Vpl"] = ipe300["Avz"] * 46.0 / math.sqrt(3)
R["d_etaV"] = R["d_V"] / R["d_Vpl"]

# ---------------- e) Pos. 4 (Pendelstuetze)
KN = {
    "KN1": kombi("KN1: q leitend (voll)", qF=gQ, qK=gQ, qP2=gQ, Q=gQ * psi0["Q"], w=gQ * psi0["w"]),
    "KN2": kombi("KN2: Q2 leitend", qF=gQ * psi0["q"], qK=gQ * psi0["q"], qP2=gQ * psi0["q"], Q=gQ, w=gQ * psi0["w"]),
    "KN3": kombi("KN3: Wind leitend", qF=gQ * psi0["q"], qK=gQ * psi0["q"], qP2=gQ * psi0["q"], Q=gQ * psi0["Q"], w=gQ),
}
R["KN"] = KN
kn = max(KN.values(), key=lambda d: d["Bv"])
R["e_N"] = kn["Bv"]
R["e_komb"] = kn["name"]
P4 = HEB200
e235 = 1.0
R["e_qk"] = dict(cf=(200 - 9 - 36) / 2, ctf=(200 - 9 - 36) / 2 / 15, cw=200 - 30 - 36, ctw=(200 - 30 - 36) / 9)
R["e_Npl"] = P4["A"] * 23.5
lam1_235 = 93.9
R["e_Lcry"], R["e_Lcrz"] = h, h / 2
R["e_lam_y"] = R["e_Lcry"] * 100 / P4["iy"]
R["e_lamb_y"] = R["e_lam_y"] / lam1_235
R["e_chi_y"], R["e_phi_y"] = chi_bk(R["e_lamb_y"], 0.34)
R["e_Nby"] = R["e_chi_y"] * R["e_Npl"] / 1.1
R["e_lam_z"] = R["e_Lcrz"] * 100 / P4["iz"]
R["e_lamb_z"] = R["e_lam_z"] / lam1_235
R["e_chi_z"], R["e_phi_z"] = chi_bk(R["e_lamb_z"], 0.49)
R["e_Nbz"] = R["e_chi_z"] * R["e_Npl"] / 1.1
R["e_eta_y"] = R["e_N"] / R["e_Nby"]
R["e_eta_z"] = R["e_N"] / R["e_Nbz"]
R["e_eta"] = max(R["e_eta_y"], R["e_eta_z"])

# ---------------- f) Bonus: Pos. 3 (Rahmenstiel HEM 600, S355)
P3 = HEM600
KP = {
    "K1": kombi("K1: q leitend, ohne Wind (max N)", qF=gQ, Q=gQ * psi0["Q"]),
    "K2": kombi("K2: q leitend, Wind begleitend", qF=gQ, Q=gQ * psi0["Q"], w=gQ * psi0["w"]),
    "K3": kombi("K3: Wind leitend (max M)", qF=gQ * psi0["q"], Q=gQ * psi0["Q"], w=gQ),
}
EIc = E * P3["Iy"]          # kNcm^2
EIb = E * HEB450["Iy"]
cstar = 3 * HEB450["Iy"] * h / (P3["Iy"] * L1)
cS = P3["Iy"] * L1 / (HEB450["Iy"] * h)          # Steifigkeitsverhaeltnis Stiel/Riegel
k0 = kappa_aus_ktank(cstar)
beta0 = math.pi / k0
cZ = 2 * cS
beta0_zgr = math.sqrt(4 + 1.4 * cZ + 0.02 * cZ ** 2)
R["f_cstar"], R["f_cS"], R["f_k0"], R["f_beta0"], R["f_cZ"], R["f_beta0_zgr"] = cstar, cS, k0, beta0, cZ, beta0_zgr
for k, d in KP.items():
    d["N"] = d["Av"]
    d["M"] = d["ME"]
    d["PL"] = d["Bv"] + d["Cv"]
    d["n"] = d["PL"] / d["N"]
    d["beta"] = beta0 * math.sqrt(1 + d["n"])
    d["kex"] = kappa_exakt(cstar, d["n"])
    d["beta_ex"] = math.pi / d["kex"]
R["KP"] = KP
kw = max(KP.values(), key=lambda d: d["beta"])
R["f_beta"] = kw["beta"]
R["f_beta_komb"] = kw["name"]
R["f_Lcry"] = R["f_beta"] * h
R["f_Lcrz"] = h
lam1_355 = 93.9 * e355
R["f_lam1"] = lam1_355
R["f_Npl"] = P3["A"] * 35.5
R["f_Mpl"] = P3["Wpl"] * 35.5 / 100
R["f_lam_y"] = R["f_Lcry"] * 100 / P3["iy"]
R["f_lamb_y"] = R["f_lam_y"] / lam1_355
R["f_chi_y"], R["f_phi_y"] = chi_bk(R["f_lamb_y"], 0.21)          # KSL a (h/b > 1,2; tf <= 40)
R["f_Nby"] = R["f_chi_y"] * R["f_Npl"] / 1.1
R["f_lam_z"] = R["f_Lcrz"] * 100 / P3["iz"]
R["f_lamb_z"] = R["f_lam_z"] / lam1_355
R["f_chi_z"], R["f_phi_z"] = chi_bk(R["f_lamb_z"], 0.34)          # KSL b
R["f_Nbz"] = R["f_chi_z"] * R["f_Npl"] / 1.1
# ideales Biegedrillknickmoment (DIN 18800-Formel, Gabellagerung oben/unten)
Lb = h * 100
R["f_Ncrz"] = math.pi ** 2 * E * P3["Iz"] / Lb ** 2
R["f_c2"] = (P3["Iw"] + 0.039 * Lb ** 2 * P3["IT"]) / P3["Iz"]
R["f_zp"] = -P3["h"] / 2
R["f_zeta"] = 1.12
R["f_wurzel"] = math.sqrt(R["f_c2"] + 0.25 * R["f_zp"] ** 2)
R["f_Mcr0"] = R["f_Ncrz"] * (R["f_wurzel"] + 0.5 * R["f_zp"]) / 100      # kNm, ohne zeta
R["f_Mcr"] = R["f_zeta"] * R["f_Mcr0"]
R["f_lamb_LT"] = math.sqrt(R["f_Mpl"] / R["f_Mcr"])
R["f_hb"] = P3["h"] / P3["b"]
R["f_chi_LT"], R["f_phi_LT"] = chi_lt(R["f_lamb_LT"], 0.49)         # BDK-Linie c (h/b > 2)
R["f_Mb"] = R["f_chi_LT"] * R["f_Mpl"] / 1.1
# Interaktion (DIN EN 1993-1-1, Anhang B, QK 1)
Cmy, CmLT = 0.9, 0.2 + 0.8 * 0.75
R["f_Cmy"], R["f_CmLT"] = Cmy, CmLT
for k, d in KP.items():
    ny = d["N"] / R["f_Nby"]
    nz = d["N"] / R["f_Nbz"]
    kyy1 = Cmy * (1 + (R["f_lamb_y"] - 0.2) * ny)
    kyy2 = Cmy * (1 + 0.8 * ny)
    kyy = min(kyy1, kyy2)
    kzy1 = 1 - 0.1 * R["f_lamb_z"] / (CmLT - 0.25) * nz
    kzy2 = 1 - 0.1 / (CmLT - 0.25) * nz
    kzy = max(kzy1, kzy2)
    m = d["M"] / R["f_Mb"]
    d.update(ny=ny, nz=nz, kyy1=kyy1, kyy2=kyy2, kyy=kyy, kzy1=kzy1, kzy2=kzy2, kzy=kzy, m=m,
             eta_y=ny + kyy * m, eta_z=nz + kzy * m)
R["f_N"] = KP["K1"]["N"]
R["f_M_zug"] = KP["K1"]["M"]
R["f_eta"] = max(max(d["eta_y"], d["eta_z"]) for d in KP.values())

R["Ltot"] = LT


def bericht():
    p = print
    p("=== Lastfaelle (charakteristisch) ===")
    for k, d in LF.items():
        p(f"{k:5s} Av={d['Av']:9.3f}  Bv={d['Bv']:9.3f}  Cv={d['Cv']:8.3f}  HA={d['HA']:9.3f}  ME={d['ME']:8.3f}  MB={d['MB']:9.3f}")
    p("\n=== b) Feldmoment ===")
    for k, d in KF.items():
        p(f"{d['name']:22s} Av={d['Av']:8.3f} ME={d['ME']:8.3f} RG={d['RG']:7.3f} x0={d['x0']:6.3f} Mmax={d['Mmax']:9.3f}  M(xQ)={d['M_xQ']:9.3f}")
    p(f"massg.: {R['b_komb']}  M={R['b_M']:.2f} kNm  x0={R['b_x0']:.3f} m  V={R['b_V']:.2f}  Av,d={R['b_Av']:.2f}")
    p(f"QK: c/tf={R['qk450']['ctf']:.2f} <= {R['qk450']['lim_f1']:.2f};  c/tw={R['qk450']['ctw']:.2f} <= {R['qk450']['lim_w1']:.2f}")
    p(f"Mpl,Rd={R['Mpl450']:.2f} kNm  eta={R['b_eta']:.4f}")
    p("\n=== c) Stuetze B ===")
    p(f"MB,d={R['c_MB']:.3f}  VBl={R['c_VBl']:.3f}  VBr={R['c_VBr']:.3f}  Av,d={KS['Av']:.3f}  RG,d={KS['RG']:.3f}")
    p(f"Alternativen: KS2 MB={KS2['MB']:.2f} VBl={KS2['VBl']:.2f};  KS3 MB={KS3['MB']:.2f} VBl={KS3['VBl']:.2f}")
    p(f"sig = {R['c_sig']:.3f} (W) / {R['c_sig_I']:.3f} (I,z)  eta={R['c_eta_sig']:.4f}")
    p(f"tau_max={R['c_tau']:.3f} tauRd={tauRd:.3f} eta={R['c_eta_tau']:.4f}")
    p(f"d={R['c_d']:.2f} z1={z1:.2f} S1={S1:.2f} sig1={R['c_sig1']:.3f} tau1={R['c_tau1']:.3f} sigv={R['c_sigv']:.3f} eta={R['c_eta_sigv']:.4f}")
    p(f"Vpl,Rd={R['Vpl450']:.2f} etaV={R['c_etaV']:.4f} etaM={R['c_etaM']:.4f} hw/tw={R['c_hw_tw']:.2f} <= {R['c_lim_beul']:.2f}")
    p("\n=== d) Pos. 2 ===")
    p(f"qd={qd2:.3f}  M={R['d_M']:.3f}  V={R['d_V']:.3f}  Werf={R['d_Werf']:.2f} eps={e460:.4f}")
    for r in rows:
        p(f"{r['ser']} {r['size']}: c/tf={r['ctf']:.2f} c/tw={r['ctw']:.2f} QK{r['qk']} W={r['W']} MRd={r['MRd']:.2f} eta={r['eta']:.3f} G={r['G']}")
    p(f"IPE300 Vpl={R['d_Vpl']:.1f} etaV={R['d_etaV']:.3f}")
    p("\n=== e) Pos. 4 ===")
    for k, d in KN.items():
        p(f"{d['name']:28s} Bv={d['Bv']:8.3f}")
    p(f"N={R['e_N']:.3f} Npl={R['e_Npl']:.2f} lam_y={R['e_lam_y']:.2f} lamb_y={R['e_lamb_y']:.4f} phi={R['e_phi_y']:.4f} chi_y={R['e_chi_y']:.4f} Nby={R['e_Nby']:.2f} eta={R['e_eta_y']:.4f}")
    p(f"lam_z={R['e_lam_z']:.2f} lamb_z={R['e_lamb_z']:.4f} phi={R['e_phi_z']:.4f} chi_z={R['e_chi_z']:.4f} Nbz={R['e_Nbz']:.2f} eta={R['e_eta_z']:.4f}")
    p("\n=== f) Pos. 3 (Bonus) ===")
    p(f"c*={cstar:.5f} cS={cS:.4f} k0={k0:.5f} beta0={beta0:.4f}  (Zweigelenkrahmen-Naeherung c={cZ:.3f}: {beta0_zgr:.4f})")
    for k, d in KP.items():
        p(f"{d['name']:36s} N={d['N']:8.3f} M={d['M']:8.3f} Bv={d['Bv']:8.3f} Cv={d['Cv']:7.3f} PL={d['PL']:8.3f} n={d['n']:.4f} beta={d['beta']:.4f} beta_ex={d['beta_ex']:.4f}")
    p(f"massg. beta={R['f_beta']:.4f} ({R['f_beta_komb']}) Lcr,y={R['f_Lcry']:.3f} m")
    p(f"lam1={lam1_355:.3f} Npl={R['f_Npl']:.2f} Mpl={R['f_Mpl']:.2f}")
    p(f"lam_y={R['f_lam_y']:.2f} lamb_y={R['f_lamb_y']:.4f} phi={R['f_phi_y']:.4f} chi_y={R['f_chi_y']:.5f} Nby={R['f_Nby']:.2f}")
    p(f"lam_z={R['f_lam_z']:.2f} lamb_z={R['f_lamb_z']:.4f} phi={R['f_phi_z']:.4f} chi_z={R['f_chi_z']:.5f} Nbz={R['f_Nbz']:.2f}")
    p(f"Ncrz={R['f_Ncrz']:.2f} c2={R['f_c2']:.2f} zp={R['f_zp']} wurzel={R['f_wurzel']:.3f} Mcr0={R['f_Mcr0']:.2f} Mcr={R['f_Mcr']:.2f}")
    p(f"lamb_LT={R['f_lamb_LT']:.4f} h/b={R['f_hb']:.3f} phi_LT={R['f_phi_LT']:.4f} chi_LT={R['f_chi_LT']:.4f} Mb={R['f_Mb']:.2f}")
    for k, d in KP.items():
        p(f"{k}: ny={d['ny']:.4f} nz={d['nz']:.4f} kyy={d['kyy']:.4f} ({d['kyy1']:.3f}/{d['kyy2']:.3f}) kzy={d['kzy']:.4f} ({d['kzy1']:.4f}/{d['kzy2']:.4f}) m={d['m']:.4f} eta_y={d['eta_y']:.4f} eta_z={d['eta_z']:.4f}")


if __name__ == "__main__":
    bericht()
