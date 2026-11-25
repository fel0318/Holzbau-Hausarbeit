#!/usr/bin/env python3
"""
Hausuebung bi3 - Grundlagen Stahlbau 2026/27 (Variante C): Handrechnung aller Zahlenwerte a) bis f).
Aufruf:  setze("3893733")  -> belegt die Modulvariablen und liefert das Ergebnis-Dictionary R.
Direktaufruf:  python3 berechnung.py 3893733   (druckt Kontrollbericht und Referenzvergleich)

Teilsicherheitsbeiwerte wie in der Musterloesung (Ergebnistabelle): jeder staendige Lastfall
(g1, g2) erhaelt gamma_G,sup = 1,35, wenn er ungünstig wirkt, sonst gamma_G,inf = 1,00.
"""
import math
import sys

from daten import AUFGABEN

E = 21000.0          # kN/cm^2
GG_SUP, GG_INF, GQ = 1.35, 1.00, 1.50
PSI0 = {"q": 0.7, "Q": 0.8, "w": 0.6}
ZETA = 1.77          # Momentenbeiwert BDK (Maximum am Stabende, psi = 0)
CMY = CMLT = 1.0     # Interaktion auf der sicheren Seite (vereinfachte Beiwerte)

HEB450 = dict(h=45.0, b=30.0, tw=1.4, tf=2.6, r=2.7, A=218.0, Iy=79890.0, Wel=3551.0, Wpl=3982.0,
              Sy=1991.0, Avz=79.66, iy=19.14, Iz=11720.0, iz=7.33)
HEM600 = dict(h=62.0, b=30.5, tw=2.1, tf=4.0, r=2.7, A=363.7, Iy=237400.0, Wel=7660.0, Wpl=8772.0,
              iy=25.55, Iz=18980.0, iz=7.22, IT=1564.0, Iw=15910000.0)
HEB200 = dict(h=20.0, b=20.0, tw=0.9, tf=1.5, r=1.8, A=78.1, Iy=5696.0, iy=8.54, Iz=2003.0, iz=5.07)

# Profiltabelle Pos. 2: Reihe, Groesse, h, b, tw, tf, r [mm], A [cm2], Wel, Wpl [cm3], G [kg/m]
PROFILE = [
    ("IPE", 200, 200, 100, 5.6, 8.5, 12, 28.48, 194.3, 220.6, 22.4),
    ("IPE", 220, 220, 110, 5.9, 9.2, 12, 33.37, 252.0, 285.4, 26.2),
    ("IPE", 240, 240, 120, 6.2, 9.8, 15, 39.12, 324.3, 366.6, 30.7),
    ("IPE", 270, 270, 135, 6.6, 10.2, 15, 45.94, 428.9, 484.0, 36.1),
    ("IPE", 300, 300, 150, 7.1, 10.7, 15, 53.81, 557.1, 628.4, 42.2),
    ("IPE", 330, 330, 160, 7.5, 11.5, 18, 62.61, 713.1, 804.3, 49.1),
    ("IPE", 360, 360, 170, 8.0, 12.7, 18, 72.73, 903.6, 1019.0, 57.1),
    ("IPE", 400, 400, 180, 8.6, 13.5, 21, 84.46, 1156.0, 1307.0, 66.3),
    ("HEA", 160, 152, 160, 6.0, 9.0, 15, 38.77, 220.1, 245.1, 30.4),
    ("HEA", 180, 171, 180, 6.0, 9.5, 15, 45.25, 293.6, 324.9, 35.5),
    ("HEA", 200, 190, 200, 6.5, 10.0, 18, 53.83, 388.6, 429.5, 42.3),
    ("HEA", 220, 210, 220, 7.0, 11.0, 18, 64.34, 515.2, 568.5, 50.5),
    ("HEA", 240, 230, 240, 7.5, 12.0, 21, 76.84, 675.1, 744.6, 60.3),
    ("HEA", 260, 250, 260, 7.5, 12.5, 24, 86.82, 836.4, 919.8, 68.2),
    ("HEA", 280, 270, 280, 8.0, 13.0, 24, 97.26, 1013.0, 1112.0, 76.4),
    ("HEA", 300, 290, 300, 8.5, 14.0, 27, 112.5, 1260.0, 1383.0, 88.3),
    ("HEB", 140, 140, 140, 7.0, 12.0, 12, 42.96, 215.6, 245.4, 33.7),
    ("HEB", 160, 160, 160, 8.0, 13.0, 15, 54.25, 311.5, 354.0, 42.6),
    ("HEB", 180, 180, 180, 8.5, 14.0, 15, 65.25, 425.7, 481.4, 51.2),
    ("HEB", 200, 200, 200, 9.0, 15.0, 18, 78.08, 569.6, 642.5, 61.3),
    ("HEB", 220, 220, 220, 9.5, 16.0, 18, 91.04, 735.5, 827.0, 71.5),
    ("HEB", 240, 240, 240, 10.0, 17.0, 21, 106.0, 938.3, 1053.0, 83.2),
    ("HEB", 260, 260, 260, 10.0, 17.5, 24, 118.4, 1148.0, 1283.0, 93.0),
    ("HEB", 280, 280, 280, 10.5, 18.0, 24, 131.4, 1376.0, 1534.0, 103.0),
    ("HEM", 100, 120, 106, 12.0, 20.0, 12, 53.24, 190.4, 235.8, 41.8),
    ("HEM", 120, 140, 126, 12.5, 21.0, 12, 66.41, 288.2, 350.6, 52.1),
    ("HEM", 140, 160, 146, 13.0, 22.0, 12, 80.56, 411.4, 493.8, 63.2),
    ("HEM", 160, 180, 166, 14.0, 23.0, 15, 97.05, 566.5, 674.6, 76.2),
    ("HEM", 180, 200, 186, 14.5, 24.0, 15, 113.3, 748.3, 883.4, 88.9),
    ("HEM", 200, 220, 206, 15.0, 25.0, 18, 131.3, 967.4, 1135.0, 103.0),
    ("HEM", 220, 240, 226, 15.5, 26.0, 18, 149.4, 1217.0, 1419.0, 117.0),
    ("HEM", 240, 270, 248, 18.0, 32.0, 21, 199.6, 1799.0, 2117.0, 157.0),
]
FY = {"S235": 23.5, "S355": 35.5, "S420": 42.0, "S460": 46.0}

# Modulvariablen (werden durch setze() belegt)
MATRIKEL = None
L1 = a = L2 = xQ = h = eB = LP1 = LT = None
g1k = g2k = qA = q1k = Q2k = wA = wk = None
STAHL2 = None
REF = None
R = {}


def eps(fy):
    return math.sqrt(23.5 / fy)


# ------------------------------------------------------------------ Statik linker Rahmen (Pos. 3 + Pos. 1)
def rahmen(g1=0.0, qF=0.0, qK=0.0, RG=0.0, Q=0.0, wc=0.0):
    """g1 auf 0..LP1, qF Feld 0..L1, qK Kragarm L1..LP1, RG Einzellast in G, Q bei xQ, wc Wind auf Pos. 3."""
    sum_MB = (g1 * (L1 ** 2 / 2 - a ** 2 / 2) + qF * L1 ** 2 / 2 - qK * a ** 2 / 2
              + Q * (L1 - xQ) - RG * a - wc * h * h / 2)
    Av = sum_MB / L1
    Fv = g1 * LP1 + qF * L1 + qK * a + RG + Q
    return dict(Av=Av, Bv=Fv - Av, HA=-wc * h, ME=wc * h ** 2 / 2, Fv=Fv, sum_MB=sum_MB)


def M_field(x, d):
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


def kombi(name, gG1=GG_SUP, gG2=GG_SUP, qF=0.0, qK=0.0, qP2=0.0, Q=0.0, w=0.0):
    d = dict(name=name, gG1=gG1, gG2=gG2, fqF=qF, fqK=qK, fqP2=qP2, fQ=Q, fw=w)
    d["g1"] = gG1 * g1k
    d["g2"] = gG2 * g2k
    d["qF"] = qF * q1k
    d["qK"] = qK * q1k
    d["qP2"] = qP2 * q1k
    d["Q"] = Q * Q2k
    d["w"] = w * wk
    d["RG"] = (d["g2"] + d["qP2"]) * L2 / 2
    d["Cv"] = d["RG"]
    d.update(rahmen(d["g1"], d["qF"], d["qK"], d["RG"], d["Q"], d["w"]))
    return d


def feldmax(d):
    p = d["g1"] + d["qF"]
    cands = [0.0]
    x1 = d["Av"] / p
    if 0 <= x1 <= xQ:
        cands.append(x1)
    x2 = (d["Av"] - d["Q"]) / p
    if xQ <= x2 <= L1:
        cands.append(x2)
    if V_field(xQ, d) >= 0 >= V_field(xQ, d, rechts=True):
        cands.append(xQ)
    xbest = max(cands, key=lambda x: M_field(x, d))
    return xbest, M_field(xbest, d)


def chi_bk(lam, alpha):
    phi = 0.5 * (1 + alpha * (lam - 0.2) + lam ** 2)
    return min(1.0, 1.0 / (phi + math.sqrt(phi ** 2 - lam ** 2))), phi


def chi_lt(lam, alpha, lam0=0.4, beta=0.75):
    phi = 0.5 * (1 + alpha * (lam - lam0) + beta * lam ** 2)
    c = 1.0 / (phi + math.sqrt(phi ** 2 - beta * lam ** 2))
    return min(1.0, c, 1.0 / lam ** 2), phi


def kappa_aus_ktank(cstar):
    lo, hi = 1e-9, math.pi / 2 - 1e-12
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if mid * math.tan(mid) > cstar:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def kappa_exakt(cstar, n):
    m = n / (1 + n)
    lo, hi = 1e-6, math.pi / 2 - 1e-9
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if math.tan(mid) - cstar * mid / (mid ** 2 + cstar * m) > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def klassifiziere(hh, bb, tw, tf, rr, e):
    cf = (bb - tw - 2 * rr) / 2
    cw = hh - 2 * tf - 2 * rr
    ctf, ctw = cf / tf, cw / tw
    kf = 1 if ctf <= 9 * e else (2 if ctf <= 10 * e else (3 if ctf <= 14 * e else 4))
    kw = 1 if ctw <= 72 * e else (2 if ctw <= 83 * e else (3 if ctw <= 124 * e else 4))
    return cf, cw, ctf, ctw, max(kf, kw)


# ================================================================== Gesamtberechnung
def rechne():
    R = {}
    RGg2, RGq = g2k * L2 / 2, q1k * L2 / 2
    LF = {
        "LF1": rahmen(g1=g1k), "LF2": rahmen(RG=RGg2), "LF3": rahmen(qF=q1k, qK=q1k, RG=RGq),
        "LF3a": rahmen(qF=q1k), "LF3b": rahmen(qK=q1k, RG=RGq), "LF4": rahmen(Q=Q2k), "LF5": rahmen(wc=wk),
    }
    for k, cv in (("LF1", 0), ("LF2", RGg2), ("LF3", RGq), ("LF3a", 0), ("LF3b", RGq), ("LF4", 0), ("LF5", 0)):
        LF[k]["Cv"] = cv
    LF["LF1"]["MB"] = -g1k * a ** 2 / 2
    LF["LF2"]["MB"] = -RGg2 * a
    LF["LF3"]["MB"] = -q1k * a ** 2 / 2 - RGq * a
    LF["LF3a"]["MB"] = 0.0
    LF["LF3b"]["MB"] = LF["LF3"]["MB"]
    LF["LF4"]["MB"] = LF["LF5"]["MB"] = 0.0
    R["LF"], R["RGg2"], R["RGq"] = LF, RGg2, RGq

    # ---------------- b) Feldmoment: g1 ungünstig (1,35), g2 günstig (1,00), q nur Feld
    KF = {
        "KF1": kombi("KF1: q leitend", GG_SUP, GG_INF, qF=GQ, Q=GQ * PSI0["Q"], w=GQ * PSI0["w"]),
        "KF2": kombi("KF2: Q2 leitend", GG_SUP, GG_INF, qF=GQ * PSI0["q"], Q=GQ, w=GQ * PSI0["w"]),
        "KF3": kombi("KF3: Wind leitend", GG_SUP, GG_INF, qF=GQ * PSI0["q"], Q=GQ * PSI0["Q"], w=GQ),
    }
    for d in KF.values():
        d["x0"], d["Mmax"] = feldmax(d)
        d["M_xQ"] = M_field(xQ, d)
    kfm = max(KF, key=lambda k: KF[k]["Mmax"])
    R["KF"], R["b_k"] = KF, kfm
    kf = KF[kfm]
    R["b_M"], R["b_x0"], R["b_Av"] = kf["Mmax"], kf["x0"], kf["Av"]
    R["b_V"] = 0.0 if abs(kf["x0"] - xQ) > 1e-9 else max(abs(V_field(xQ, kf)), abs(V_field(xQ, kf, True)))
    e355 = eps(35.5)
    P = HEB450
    cf, cw, ctf, ctw, qk = klassifiziere(450, 300, 14, 26, 27, e355)
    R["qk450"] = dict(cf=cf, cw=cw, ctf=ctf, ctw=ctw, qk=qk)
    R["Mpl450"] = P["Wpl"] * 35.5 / 100
    R["b_eta"] = R["b_M"] / R["Mpl450"]

    # ---------------- c) Stuetze B: q leitend (voll), Q2 und Wind begleitend (nur fuer V)
    KS = kombi("KS", GG_SUP, GG_SUP, qF=GQ, qK=GQ, qP2=GQ, Q=GQ * PSI0["Q"], w=GQ * PSI0["w"])
    KS2 = kombi("KS2", GG_SUP, GG_SUP, qF=GQ * PSI0["q"], qK=GQ * PSI0["q"], qP2=GQ * PSI0["q"], Q=GQ, w=GQ * PSI0["w"])
    KS3 = kombi("KS3", GG_SUP, GG_SUP, qF=GQ * PSI0["q"], qK=GQ * PSI0["q"], qP2=GQ * PSI0["q"], Q=GQ * PSI0["Q"], w=GQ)
    for d in (KS, KS2, KS3):
        d["MB"] = -(d["g1"] * a ** 2 / 2 + d["qK"] * a ** 2 / 2 + d["RG"] * a)
        d["VBl"] = d["Av"] - (d["g1"] + d["qF"]) * L1 - d["Q"]
        d["VBr"] = (d["g1"] + d["qK"]) * a + d["RG"]
    R["KS"], R["KS2"], R["KS3"] = KS, KS2, KS3
    R["c_MB"], R["c_VBl"], R["c_VBr"] = KS["MB"], KS["VBl"], KS["VBr"]
    R["c_V"] = max(abs(KS["VBl"]), abs(KS["VBr"]))
    Mk = abs(KS["MB"]) * 100
    R["c_Mkncm"] = Mk
    R["c_sig"] = Mk / P["Wel"]
    R["c_sig_I"] = Mk / P["Iy"] * P["h"] / 2
    R["c_eta_sig"] = R["c_sig"] / 35.5
    R["tauRd"] = 35.5 / math.sqrt(3)
    R["c_tau"] = R["c_V"] * P["Sy"] / (P["Iy"] * P["tw"])
    R["c_eta_tau"] = R["c_tau"] / R["tauRd"]
    R["c_d"] = P["h"] - 2 * P["tf"] - 2 * P["r"]
    R["c_z1"] = R["c_d"] / 2
    R["c_S1"] = P["Sy"] - P["tw"] * R["c_z1"] ** 2 / 2
    R["c_sig1"] = Mk / P["Iy"] * R["c_z1"]
    R["c_tau1"] = R["c_V"] * R["c_S1"] / (P["Iy"] * P["tw"])
    R["c_sigv"] = math.sqrt(R["c_sig1"] ** 2 + 3 * R["c_tau1"] ** 2)
    R["c_eta_sigv"] = R["c_sigv"] / 35.5
    R["Vpl450"] = P["Avz"] * R["tauRd"]
    R["c_etaV"] = R["c_V"] / R["Vpl450"]
    R["c_etaM"] = abs(KS["MB"]) / R["Mpl450"]

    # ---------------- d) Pos. 2
    fy2 = FY[STAHL2]
    e2 = eps(fy2)
    R["fy2"], R["eps2"] = fy2, e2
    R["d_qd"] = GG_SUP * g2k + GQ * q1k
    R["d_M"] = R["d_qd"] * L2 ** 2 / 8
    R["d_V"] = R["d_qd"] * L2 / 2
    R["d_Werf"] = R["d_M"] * 100 / fy2
    alle = []
    for (ser, size, hh, bb, tw, tf, rr, A, Wel, Wpl, G) in PROFILE:
        cf, cw, ctf, ctw, qk = klassifiziere(hh, bb, tw, tf, rr, e2)
        W = Wpl if qk <= 2 else Wel
        MRd = W * fy2 / 100
        Avz = A - 2 * bb / 10 * tf / 10 + (tw / 10 + 2 * rr / 10) * tf / 10
        alle.append(dict(ser=ser, size=size, h=hh, b=bb, tw=tw, tf=tf, r=rr, A=A, Wel=Wel, Wpl=Wpl, G=G,
                         cf=cf, cw=cw, ctf=ctf, ctw=ctw, qk=qk, W=W, MRd=MRd, eta=R["d_M"] / MRd, Avz=Avz))
    rows = []
    for ser in ("IPE", "HEA", "HEB", "HEM"):
        reihe = [p for p in alle if p["ser"] == ser]
        ok = [p for p in reihe if p["eta"] <= 1.0]
        assert ok and ok[0] is not reihe[0], f"Profilreihe {ser}: Tabelle zu kurz"
        k = reihe.index(ok[0])
        rows += [reihe[k - 1], reihe[k]]
    R["d_rows"] = rows
    min_ok = [p for p in rows if p["eta"] <= 1.0]
    wahl = min(min_ok, key=lambda p: p["G"])
    assert wahl["ser"] == "IPE" and wahl["qk"] <= 2
    R["d_wahl"] = wahl
    R["d_klein"] = [p for p in rows if p["ser"] == wahl["ser"] and p["eta"] > 1.0][0]
    R["d_Vpl"] = wahl["Avz"] * fy2 / math.sqrt(3)
    R["d_etaV"] = R["d_V"] / R["d_Vpl"]

    # ---------------- e) Pos. 4: alle Lastfaelle ungünstig
    KN = {
        "KN1": kombi("KN1: q leitend", GG_SUP, GG_SUP, qF=GQ, qK=GQ, qP2=GQ, Q=GQ * PSI0["Q"], w=GQ * PSI0["w"]),
        "KN2": kombi("KN2: Q2 leitend", GG_SUP, GG_SUP, qF=GQ * PSI0["q"], qK=GQ * PSI0["q"], qP2=GQ * PSI0["q"], Q=GQ, w=GQ * PSI0["w"]),
        "KN3": kombi("KN3: Wind leitend", GG_SUP, GG_SUP, qF=GQ * PSI0["q"], qK=GQ * PSI0["q"], qP2=GQ * PSI0["q"], Q=GQ * PSI0["Q"], w=GQ),
    }
    R["KN"] = KN
    knm = max(KN, key=lambda k: KN[k]["Bv"])
    R["e_k"], R["e_N"] = knm, KN[knm]["Bv"]
    P4 = HEB200
    R["e_Npl"] = P4["A"] * 23.5
    R["e_Lcry"], R["e_Lcrz"] = h, h / 2
    R["e_lamb_y"] = R["e_Lcry"] * 100 / P4["iy"] / 93.9
    R["e_chi_y"], R["e_phi_y"] = chi_bk(R["e_lamb_y"], 0.34)
    R["e_Nby"] = R["e_chi_y"] * R["e_Npl"] / 1.1
    R["e_lamb_z"] = R["e_Lcrz"] * 100 / P4["iz"] / 93.9
    R["e_chi_z"], R["e_phi_z"] = chi_bk(R["e_lamb_z"], 0.49)
    R["e_Nbz"] = R["e_chi_z"] * R["e_Npl"] / 1.1
    R["e_eta_y"] = R["e_N"] / R["e_Nby"]
    R["e_eta_z"] = R["e_N"] / R["e_Nbz"]
    R["e_eta"] = max(R["e_eta_y"], R["e_eta_z"])

    # ---------------- f) Bonus Pos. 3: g1 ungünstig, g2 günstig (Druckkraft), q nur Feld
    P3 = HEM600
    KP = {
        "K1": kombi("K1", GG_SUP, GG_INF, qF=GQ, Q=GQ * PSI0["Q"]),
        "K2": kombi("K2", GG_SUP, GG_INF, qF=GQ, Q=GQ * PSI0["Q"], w=GQ * PSI0["w"]),
        "K3": kombi("K3", GG_SUP, GG_INF, qF=GQ * PSI0["q"], Q=GQ * PSI0["Q"], w=GQ),
    }
    cstar = 3 * HEB450["Iy"] * h / (P3["Iy"] * L1)
    k0 = kappa_aus_ktank(cstar)
    beta0 = math.pi / k0
    R.update(f_cstar=cstar, f_k0=k0, f_beta0=beta0)
    for d in KP.values():
        d["N"], d["M"] = d["Av"], d["ME"]
        d["PL"] = d["Bv"] + d["Cv"]
        d["n"] = d["PL"] / d["N"]
        d["beta"] = beta0 * math.sqrt(1 + d["n"])
        d["beta_ex"] = math.pi / kappa_exakt(cstar, d["n"])
    R["KP"] = KP
    kw = max(KP, key=lambda k: KP[k]["beta"])
    R["f_kbeta"] = kw
    R["f_beta"] = KP[kw]["beta"]
    R["f_Lcry"] = R["f_beta"] * h
    R["f_lam1"] = 93.9 * e355
    R["f_Npl"] = P3["A"] * 35.5
    R["f_Mpl"] = P3["Wpl"] * 35.5 / 100
    R["f_lamb_y"] = R["f_Lcry"] * 100 / P3["iy"] / R["f_lam1"]
    R["f_chi_y"], R["f_phi_y"] = chi_bk(R["f_lamb_y"], 0.21)
    R["f_Nby"] = R["f_chi_y"] * R["f_Npl"] / 1.1
    R["f_lamb_z"] = h * 100 / P3["iz"] / R["f_lam1"]
    R["f_chi_z"], R["f_phi_z"] = chi_bk(R["f_lamb_z"], 0.34)
    R["f_Nbz"] = R["f_chi_z"] * R["f_Npl"] / 1.1
    Lb = h * 100
    R["f_Ncrz"] = math.pi ** 2 * E * P3["Iz"] / Lb ** 2
    R["f_c2"] = (P3["Iw"] + 0.039 * Lb ** 2 * P3["IT"]) / P3["Iz"]
    R["f_zp"] = -P3["h"] / 2
    R["f_wurzel"] = math.sqrt(R["f_c2"] + 0.25 * R["f_zp"] ** 2)
    R["f_Mcr0"] = R["f_Ncrz"] * (R["f_wurzel"] + 0.5 * R["f_zp"]) / 100
    R["f_Mcr"] = ZETA * R["f_Mcr0"]
    R["f_lamb_LT"] = math.sqrt(R["f_Mpl"] / R["f_Mcr"])
    R["f_chi_LT"], R["f_phi_LT"] = chi_lt(R["f_lamb_LT"], 0.49)
    R["f_Mb"] = R["f_chi_LT"] * R["f_Mpl"] / 1.1
    for d in KP.values():
        ny, nz = d["N"] / R["f_Nby"], d["N"] / R["f_Nbz"]
        kyy = CMY * (1 + min(R["f_lamb_y"] - 0.2, 0.8) * ny)
        kzy1 = 1 - 0.1 * R["f_lamb_z"] / (CMLT - 0.25) * nz
        kzy2 = 1 - 0.1 / (CMLT - 0.25) * nz
        kzy = max(kzy1, kzy2) if R["f_lamb_z"] >= 0.4 else min(0.6 + R["f_lamb_z"], kzy1)
        m = d["M"] / R["f_Mb"]
        d.update(ny=ny, nz=nz, kyy=kyy, kzy=kzy, m=m, eta_y=ny + kyy * m, eta_z=nz + kzy * m)
    R["f_eta_y"] = max(d["eta_y"] for d in KP.values())
    R["f_eta_z"] = max(d["eta_z"] for d in KP.values())
    return R


def setze(matrikel):
    global MATRIKEL, L1, a, L2, xQ, h, eB, LP1, LT, g1k, g2k, qA, q1k, Q2k, wA, wk, STAHL2, REF, R
    D = AUFGABEN[matrikel]
    MATRIKEL = matrikel
    L1, a, L2, xQ, h, eB = D["L1"], D["a"], D["L2"], D["xQ"], D["h"], D["eB"]
    LP1, LT = L1 + a, L1 + a + L2
    g1k, g2k, qA, Q2k, wA = D["g1k"], D["g2k"], D["qA"], D["Q2k"], D["wA"]
    q1k, wk = qA * eB, wA * eB
    STAHL2, REF = D["stahl2"], D["referenz"]
    R = rechne()
    return R


def referenzvergleich():
    if not REF:
        return []
    KP = R["KP"]
    paare = [
        ("max M Feld [kNm]", R["b_M"], REF["Mmax"]), ("x0 [m]", R["b_x0"], REF["x0"]),
        ("min M Auflager [kNm]", R["c_MB"], REF["MB"]), ("max |Vz| [kN]", R["c_V"], REF["V"]),
        ("max sig-v [N/mm2]", R["c_sigv"] * 10, REF["sigv"]), ("Pos. 4 max |N| [kN]", R["e_N"], REF["N4"]),
        ("Pos. 4 eta", R["e_eta"], REF["eta4"]), ("Pos. 3 max |N| [kN]", KP["K1"]["N"], REF["N3"]),
        ("Pos. 3 max |M| [kNm]", KP["K3"]["M"], REF["M3"]), ("Mcr,y,k [kNm]", R["f_Mcr"], REF["Mcr"]),
        ("max lcr-y [m]", R["f_Lcry"], REF["lcr"]), ("BDK y-y", R["f_eta_y"], REF["bdk_y"]),
        ("BDK z-z", R["f_eta_z"], REF["bdk_z"]),
    ]
    return [(n, s, r, 100 * (s - r) / r) for n, s, r in paare]


if __name__ == "__main__":
    setze(sys.argv[1] if len(sys.argv) > 1 else "3893733")
    print(f"Matrikel {MATRIKEL}: b) {R['b_k']} M={R['b_M']:.2f} x0={R['b_x0']:.3f} Av={R['b_Av']:.2f} eta={R['b_eta']:.4f}")
    print(f"c) MB={R['c_MB']:.2f} VBl={R['c_VBl']:.2f} sig={R['c_sig']:.3f} sigv={R['c_sigv']:.3f} etaV={R['c_etaV']:.4f} etaM={R['c_etaM']:.4f}")
    print(f"d) M={R['d_M']:.2f} Wahl {R['d_wahl']['ser']} {R['d_wahl']['size']} eta={R['d_wahl']['eta']:.4f}")
    print(f"e) N={R['e_N']:.2f} Nby={R['e_Nby']:.2f} Nbz={R['e_Nbz']:.2f} eta={R['e_eta']:.4f}")
    KP = R["KP"]
    print(f"f) N1={KP['K1']['N']:.2f} M3={KP['K3']['M']:.2f} beta={R['f_beta']:.4f} Lcr={R['f_Lcry']:.2f} Mcr={R['f_Mcr']:.1f} "
          f"eta_y={R['f_eta_y']:.4f} eta_z={R['f_eta_z']:.4f}")
    for n, s, r, p in referenzvergleich():
        print(f"   {n:24s} Rechnung {s:10.3f}   Referenz {r:9.3f}   Abw. {p:+6.2f} %")
