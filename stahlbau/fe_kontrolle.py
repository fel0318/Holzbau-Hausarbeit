#!/usr/bin/env python3
"""
Eigenkontrolle per Stabwerksberechnung (2D-FE, Euler-Bernoulli-Balken + Pendelstaebe).
Unabhaengig von der Handrechnung: Modell nur aus Geometrie, Gelenken, Lagern und Lasten.
Liefert Auflagerkraefte, Schnittgroessen und den Verzweigungslastfaktor alpha_cr (Rahmenknicken).
"""
import math
import numpy as np
import scipy.linalg as sla

import berechnung as B

E = 21000.0  # kN/cm^2
# Einheiten im Modell: kN, m  ->  EI in kNm^2, EA in kN
EI = {"HEB450": E * 79890 / 1e4, "HEM600": E * 237400 / 1e4, "IPE300": E * 8356 / 1e4, "HEB200": E * 5696 / 1e4}
EA = {"HEB450": E * 218.0, "HEM600": E * 363.7, "IPE300": E * 53.8, "HEB200": E * 78.1, "PEND": E * 78.1}


class Modell:
    def __init__(self):
        self.xy = {}
        self.dof = {}
        self.n = 0
        self.el = []
        self.fix = set()

    def knoten(self, name, x, y, rot=True, teile_mit=None):
        self.xy[name] = (x, y)
        if teile_mit:  # Gelenk: Verschiebungen gemeinsam, Verdrehung eigen
            self.dof[(name, 0)] = self.dof[(teile_mit, 0)]
            self.dof[(name, 1)] = self.dof[(teile_mit, 1)]
        else:
            for c in (0, 1):
                self.dof[(name, c)] = self.n
                self.n += 1
        if rot:
            self.dof[(name, 2)] = self.n
            self.n += 1

    def stab(self, i, j, typ, qs, art="frame", qy_glob=0.0, qx_glob=0.0, pos=""):
        self.el.append(dict(i=i, j=j, typ=typ, art=art, qy=qy_glob, qx=qx_glob, pos=pos))

    def lager(self, name, comps):
        for c in comps:
            self.fix.add(self.dof[(name, c)])


def geo(m, e):
    (x1, y1), (x2, y2) = m.xy[e["i"]], m.xy[e["j"]]
    L = math.hypot(x2 - x1, y2 - y1)
    c, s = (x2 - x1) / L, (y2 - y1) / L
    return L, c, s


def k_lokal(e, L):
    if e["art"] == "truss":
        k = EA["PEND"] / L
        return np.array([[k, 0, -k, 0], [0, 0, 0, 0], [-k, 0, k, 0], [0, 0, 0, 0]], float)
    ei, ea = EI[e["typ"]], EA[e["typ"]]
    return np.array([
        [ea / L, 0, 0, -ea / L, 0, 0],
        [0, 12 * ei / L ** 3, 6 * ei / L ** 2, 0, -12 * ei / L ** 3, 6 * ei / L ** 2],
        [0, 6 * ei / L ** 2, 4 * ei / L, 0, -6 * ei / L ** 2, 2 * ei / L],
        [-ea / L, 0, 0, ea / L, 0, 0],
        [0, -12 * ei / L ** 3, -6 * ei / L ** 2, 0, 12 * ei / L ** 3, -6 * ei / L ** 2],
        [0, 6 * ei / L ** 2, 2 * ei / L, 0, -6 * ei / L ** 2, 4 * ei / L]], float)


def kg_lokal(e, L, N):
    if e["art"] == "truss":
        k = N / L
        return np.array([[0, 0, 0, 0], [0, k, 0, -k], [0, 0, 0, 0], [0, -k, 0, k]], float)
    f = N / L
    return f * np.array([
        [0, 0, 0, 0, 0, 0],
        [0, 6 / 5, L / 10, 0, -6 / 5, L / 10],
        [0, L / 10, 2 * L ** 2 / 15, 0, -L / 10, -L ** 2 / 30],
        [0, 0, 0, 0, 0, 0],
        [0, -6 / 5, -L / 10, 0, 6 / 5, -L / 10],
        [0, L / 10, -L ** 2 / 30, 0, -L / 10, 2 * L ** 2 / 15]], float)


def T_mat(e, c, s):
    if e["art"] == "truss":
        return np.array([[c, s, 0, 0], [-s, c, 0, 0], [0, 0, c, s], [0, 0, -s, c]], float)
    t = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], float)
    T = np.zeros((6, 6))
    T[:3, :3] = t
    T[3:, 3:] = t
    return T


def idx(m, e):
    comps = (0, 1) if e["art"] == "truss" else (0, 1, 2)
    return [m.dof[(e["i"], c)] for c in comps] + [m.dof[(e["j"], c)] for c in comps]


def q_lokal(e, c, s):
    qx = e["qx"] * c + e["qy"] * s
    qy = -e["qx"] * s + e["qy"] * c
    return qx, qy


def f_aeq(e, L, c, s):
    qx, qy = q_lokal(e, c, s)
    if e["art"] == "truss":
        return np.zeros(4)
    return np.array([qx * L / 2, qy * L / 2, qy * L ** 2 / 12, qx * L / 2, qy * L / 2, -qy * L ** 2 / 12])


def baue_modell(lasten):
    """lasten: dict mit g1, qF, qK, g2P2 (Gesamtlast Pos.2), Q, w (Bemessungs- oder char. Werte)."""
    m = Modell()
    L1, a, L2, h, xQ = B.L1, B.a, B.L2, B.h, B.xQ
    # Stuetze Pos. 3
    ny = 20
    m.knoten("A", 0.0, 0.0)
    prev = "A"
    for k in range(1, ny + 1):
        nm = "E" if k == ny else f"S{k}"
        m.knoten(nm, 0.0, h * k / ny)
        m.stab(prev, nm, "HEM600", None, qx_glob=lasten["w"], pos="P3")
        prev = nm
    # Pos. 1 (Feld + Kragarm), Netz 0,05 m mit Knoten in xQ, L1, L1+a
    xs = sorted(set([round(v, 6) for v in list(np.arange(0, L1 + a + 1e-9, 0.05)) + [xQ, L1, L1 + a]]))
    names = {}
    for k, x in enumerate(xs):
        if k == 0:
            names[x] = "E"
            continue
        nm = "B" if abs(x - L1) < 1e-9 else ("G1" if abs(x - (L1 + a)) < 1e-9 else ("XQ" if abs(x - xQ) < 1e-9 else f"P{k}"))
        m.knoten(nm, x, h)
        names[x] = nm
    for k in range(1, len(xs)):
        x0_, x1_ = xs[k - 1], xs[k]
        xm = 0.5 * (x0_ + x1_)
        q = lasten["g1"] + (lasten["qF"] if xm < L1 else lasten["qK"])
        m.stab(names[x0_], names[x1_], "HEB450", None, qy_glob=-q, pos="P1")
    # Pos. 2 (eingehaengt), Gelenk in G
    m.knoten("G2", L1 + a, h, teile_mit="G1")
    n2 = 20
    prev = "G2"
    for k in range(1, n2 + 1):
        nm = "C" if k == n2 else f"T{k}"
        m.knoten(nm, L1 + a + L2 * k / n2, h)
        m.stab(prev, nm, "IPE300", None, qy_glob=-lasten["g2P2"], pos="P2")
        prev = nm
    # Pendelstuetzen
    m.knoten("D4", L1, 0.0, rot=False)
    m.stab("D4", "B", "PEND", None, art="truss", pos="P4")
    m.knoten("D5", L1 + a + L2, 0.0, rot=False)
    m.stab("D5", "C", "PEND", None, art="truss", pos="PR")
    # Lager
    m.lager("A", (0, 1))
    m.lager("D4", (0, 1))
    m.lager("D5", (0, 1))
    # Einzellast Q2
    F = np.zeros(m.n)
    F[m.dof[("XQ", 1)]] -= lasten["Q"]
    return m, F


def loese(lasten):
    m, F = baue_modell(lasten)
    K = np.zeros((m.n, m.n))
    for e in m.el:
        L, c, s = geo(m, e)
        T = T_mat(e, c, s)
        kg = T.T @ k_lokal(e, L) @ T
        ii = idx(m, e)
        K[np.ix_(ii, ii)] += kg
        F[ii] += T.T @ f_aeq(e, L, c, s)
    frei = [i for i in range(m.n) if i not in m.fix]
    u = np.zeros(m.n)
    u[frei] = np.linalg.solve(K[np.ix_(frei, frei)], F[frei])
    reak = K @ u - F
    # Stabendkraefte
    for e in m.el:
        L, c, s = geo(m, e)
        T = T_mat(e, c, s)
        ul = T @ u[idx(m, e)]
        e["f"] = k_lokal(e, L) @ ul - f_aeq(e, L, c, s)
        e["L"] = L
    return m, u, reak, K


def ergebnisse(lasten):
    m, u, reak, K = loese(lasten)
    out = {}
    out["Av"] = reak[m.dof[("A", 1)]]
    out["HA"] = reak[m.dof[("A", 0)]]
    out["Bv"] = reak[m.dof[("D4", 1)]]
    out["Cv"] = reak[m.dof[("D5", 1)]]
    # Momentenverlauf Pos. 1 (fein)
    xs, Ms, Vs, x0s = [], [], [], []
    for e in m.el:
        if e["pos"] != "P1":
            continue
        x0 = m.xy[e["i"]][0]
        L = e["L"]
        Ni, Vi, Mi = e["f"][0], e["f"][1], e["f"][2]
        qy = e["qy"]
        for t in np.linspace(0, 1, 11):
            s_ = t * L
            xs.append(x0 + s_)
            x0s.append(x0)
            Ms.append(-Mi + Vi * s_ + qy * s_ ** 2 / 2)
            Vs.append(Vi + qy * s_)
    xs, Ms, Vs, x0s = map(np.array, (xs, Ms, Vs, x0s))
    feld = xs <= B.L1 + 1e-9
    k = np.argmax(Ms[feld])
    out["Mmax"] = Ms[feld][k]
    out["x0"] = xs[feld][k]
    out["ME"] = Ms[0]
    kb = np.argmin(np.abs(xs - B.L1))
    out["MB"] = Ms[kb]
    # Querkraft unmittelbar links/rechts von B (Stabendwerte)
    am_B = np.abs(xs - B.L1) < 1e-9
    out["VBl"] = Vs[am_B & (x0s < B.L1 - 1e-9)][0]
    out["VBr"] = Vs[am_B & (x0s >= B.L1 - 1e-9)][0]
    out["N_P1"] = max(abs(e["f"][0]) for e in m.el if e["pos"] == "P1")
    out["N_P3"] = -m.el[0]["f"][0]
    out["M_P2"] = max(-e["f"][2] for e in m.el if e["pos"] == "P2")
    out["m"], out["u"], out["K"] = m, u, K
    return out


def alpha_cr(lasten):
    """Verzweigungslastfaktor des Systems (Pendelstuetzen als Pendelstaebe)."""
    m, u, reak, K = loese(lasten)
    KG = np.zeros((m.n, m.n))
    for e in m.el:
        L, c, s = geo(m, e)
        T = T_mat(e, c, s)
        N = e["f"][3] if e["art"] == "frame" else e["f"][2]   # Zug positiv (Kraft am Stabende j)
        ii = idx(m, e)
        KG[np.ix_(ii, ii)] += T.T @ kg_lokal(e, L, N) @ T
    frei = [i for i in range(m.n) if i not in m.fix]
    Kf, Gf = K[np.ix_(frei, frei)], KG[np.ix_(frei, frei)]
    mu = sla.eigvals(np.linalg.solve(Kf, -Gf))
    mu = mu.real[np.abs(mu.imag) < 1e-9]
    lam = 1 / mu[mu > 1e-12]
    return lam.min()


def lasten_aus(d):
    return dict(g1=d["g1"], qF=d["qF"], qK=d["qK"], g2P2=d["g2"] + d["qP2"], Q=d["Q"], w=d["w"])


def lasten_char(lf):
    z = dict(g1=0.0, qF=0.0, qK=0.0, g2P2=0.0, Q=0.0, w=0.0)
    if lf == "LF1": z["g1"] = B.g1k
    if lf == "LF2": z["g2P2"] = B.g2k
    if lf == "LF3": z.update(qF=B.q1k, qK=B.q1k, g2P2=B.q1k)
    if lf == "LF4": z["Q"] = B.Q2k
    if lf == "LF5": z["w"] = B.wk
    return z


def kontrolle():
    R = B.R
    res = {}
    for lf in ("LF1", "LF2", "LF3", "LF4", "LF5"):
        o = ergebnisse(lasten_char(lf))
        res[lf] = o
    o_b = ergebnisse(lasten_aus(R["KF"][R["b_k"]]))
    o_c = ergebnisse(lasten_aus(R["KS"]))
    o_e = ergebnisse(lasten_aus(R["KN"][R["e_k"]]))
    res["b"], res["c"], res["e"] = o_b, o_c, o_e
    res["alpha"] = {}
    for k, d in R["KP"].items():
        al = alpha_cr(lasten_aus(d))
        Ncr = al * d["N"]
        Lcr = math.pi * math.sqrt(E * B.HEM600["Iy"] / Ncr) / 100
        res["alpha"][k] = dict(alpha=al, Lcr=Lcr, beta=Lcr / B.h)
    return res


if __name__ == "__main__":
    res = kontrolle()
    R = B.R
    print("Lastfall   Av(FE)    Av(Hand)   Bv(FE)    Cv(FE)   HA(FE)")
    for lf in ("LF1", "LF2", "LF3", "LF4", "LF5"):
        o = res[lf]
        print(f"{lf:6s} {o['Av']:9.3f} {R['LF'][lf]['Av']:9.3f} {o['Bv']:9.3f} {o['Cv']:9.3f} {o['HA']:9.3f}  ME={o['ME']:.2f}  MB={o['MB']:.2f}")
    o = res["b"]
    print(f"\nb) FE: Mmax={o['Mmax']:.2f} bei x0={o['x0']:.3f}  Av={o['Av']:.3f}  ME={o['ME']:.2f}  N_P1={o['N_P1']:.4f}")
    print(f"   Hand: Mmax={R['b_M']:.2f} bei x0={R['b_x0']:.3f}")
    o = res["c"]
    print(f"c) FE: MB={o['MB']:.2f}  VBl={o['VBl']:.2f}  VBr={o['VBr']:.2f}   Hand: {R['c_MB']:.2f} {R['c_VBl']:.2f} {R['c_VBr']:.2f}")
    o = res["e"]
    print(f"e) FE: N_Pos4={o['Bv']:.2f}   Hand: {R['e_N']:.2f}")
    for k, v in res["alpha"].items():
        print(f"f) {k}: alpha_cr={v['alpha']:.4f}  Lcr,y={v['Lcr']:.3f} m  beta={v['beta']:.4f}   Hand beta={R['KP'][k]['beta']:.4f} exakt={R['KP'][k]['beta_ex']:.4f}")
