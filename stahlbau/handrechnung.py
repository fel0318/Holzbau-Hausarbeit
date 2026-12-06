"""
Handrechnungskette: jeder im Dokument notierte Wert wird wie mit dem Taschenrechner gerundet (half-up)
und genau so weiterverwendet. Damit ist jede Zeile aus den davor notierten Zahlen exakt nachrechenbar.
kette(B, R, FER) -> (S, H): S = Platzhalter-Strings, H = gerundete Zahlenwerte.
"""
import math
from decimal import Decimal, ROUND_HALF_UP


def rnd(x, nd):
    # zuerst auf 12 signifikante Stellen (entfernt Gleitkomma-Rauschen wie 113.35949999999998),
    # dann kaufmaennisch runden wie der Taschenrechner: 27,99 * 4,05 = 113,3595 -> 113,360
    d = Decimal(f"{float(x):.12g}")
    return float(d.quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))


def fz(x, nd=2):
    """Deutsches Zahlenformat (half-up), Tausender-Schmalraum ab 10 000."""
    v = rnd(x, nd)
    s = f"{abs(v):,.{nd}f}".replace(",", " ").replace(".", ",")
    if abs(v) < 10000:
        s = s.replace(" ", "")
    return ("−" if v < 0 else "") + s


def fe(x, nd=4):
    """Exakte Kurzform: bis nd Nachkommastellen, Endnullen weg, mindestens 2."""
    v = rnd(x, nd)
    s = f"{abs(v):.{nd}f}".rstrip("0")
    if len(s.split(".")[1]) < 2:
        s = f"{abs(v):.2f}"
    return ("−" if v < 0 else "") + s.replace(".", ",")


def kette(B, R, FER):
    S, H = {}, {}
    L1, a, L2, xQ, h, LP1, LT = B.L1, B.a, B.L2, B.xQ, B.h, B.LP1, B.LT
    g1k, g2k, q, Q, wk = B.g1k, B.g2k, B.q1k, B.Q2k, B.wk
    sL1, sa, sd, sh = rnd(L1 ** 2 / 2, 4), rnd(a ** 2 / 2, 4), rnd(L1 ** 2 / 2 - a ** 2 / 2, 4), rnd(h ** 2 / 2, 4)
    g1d, g2d, g2i = rnd(1.35 * g1k, 4), rnd(1.35 * g2k, 4), g2k
    qd, qa, Qd, Qa = rnd(1.5 * q, 4), rnd(1.05 * q, 4), rnd(1.5 * Q, 4), rnd(1.2 * Q, 4)
    wd, wa = rnd(1.5 * wk, 4), rnd(0.9 * wk, 4)
    p3, p1, q2 = rnd(g1d + qa, 4), rnd(g1d + qd, 4), rnd(g2d + qd, 4)
    fy2, e2 = R["fy2"], R["eps2"]
    e4 = rnd(e2, 4)                      # epsilon wie notiert (4 Stellen); c/t-Grenzen daraus

    S.update(
        t_L1=fz(L1), t_a=fz(a), t_L2=fz(L2), t_h=fz(h), t_eB=fz(B.eB), t_LP1=fz(LP1), t_LT=fz(LT),
        t_xQ=fz(xQ), t_L1xQ=fz(L1 - xQ), t_h2=fz(h / 2), t_L2h=fe(L2 / 2),
        t_h_cm=fz(h * 100, 0), t_h2_cm=fz(h * 50, 0),
        t_stahl2=B.STAHL2, t_fy2=fz(fy2, 1), t_fy2_N=fz(fy2 * 10, 0), t_eps2=fz(e4, 4),
        t_e9=fz(9 * e4), t_e10=fz(10 * e4), t_e14=fz(14 * e4), t_e72=fz(72 * e4), t_e83=fz(83 * e4), t_e124=fz(124 * e4),
        t_qA=fz(B.qA, 1), t_q1k=fz(q), t_wA=fz(B.wA), t_wk=fz(wk),
        t_g1k=fz(g1k, 1), t_g1k2=fz(g1k), t_g2k=fz(g2k, 1), t_g2k2=fz(g2k),
        t_Q2k=fz(Q, 0), t_Q2k1=fz(Q, 1),
        t_g1d=fe(g1d), t_g2d=fe(g2d), t_qd=fe(qd), t_qd_acc=fe(qa), t_Qd=fe(Qd), t_Qd_acc=fe(Qa),
        t_wd=fe(wd), t_wd_acc=fe(wa), t_p_KF3=fe(p3), t_p_KF1=fe(p1), t_g2d_qd=fe(q2),
        t_sL1=fe(sL1), t_sa=fe(sa), t_sd=fe(sd),
    )

    # ------------------------------------------------------------ Lastfaelle (charakteristisch)
    A1 = rnd(g1k * sd / L1, 2); B1 = rnd(g1k * LP1 - A1, 2); M1 = rnd(-g1k * sa, 2)
    RG2 = rnd(g2k * L2 / 2, 3); A2 = rnd(-RG2 * a / L1, 2); B2 = rnd(RG2 + abs(A2), 2); M2 = rnd(-RG2 * a, 2)
    RG3 = rnd(q * L2 / 2, 3); z1 = rnd(q * sd, 2); z2 = rnd(RG3 * a, 2)
    A3 = rnd((z1 - z2) / L1, 2); B3 = rnd(q * LP1 + RG3 - A3, 2); M3 = rnd(-q * sa - RG3 * a, 2)
    A3a = rnd(q * L1 / 2, 2); A3b = rnd(A3 - A3a, 2); B3b = rnd(B3 - A3a, 2)
    A4 = rnd(Q * (L1 - xQ) / L1, 2); B4 = rnd(Q - A4, 2)
    W = rnd(wk * h, 3); B5 = rnd(W * (h / 2) / L1, 2); A5 = -B5; ME5 = rnd(wk * sh, 2)
    H["LF"] = {
        "LF1": dict(Av=A1, Bv=B1, Cv=0.0, HA=0.0, MB=M1), "LF2": dict(Av=A2, Bv=B2, Cv=RG2, HA=0.0, MB=M2),
        "LF3": dict(Av=A3, Bv=B3, Cv=RG3, HA=0.0, MB=M3), "LF3a": dict(Av=A3a, Bv=A3a, Cv=0.0, HA=0.0, MB=0.0),
        "LF3b": dict(Av=A3b, Bv=B3b, Cv=RG3, HA=0.0, MB=M3), "LF4": dict(Av=A4, Bv=B4, Cv=0.0, HA=0.0, MB=0.0),
        "LF5": dict(Av=A5, Bv=B5, Cv=0.0, HA=-rnd(W, 2), MB=0.0),
    }
    S.update(
        LF1_Av=fz(A1), LF1_Bv=fz(B1), LF1_MB=fz(M1),
        LF2_RG=fe(RG2, 3), LF2_Av=fz(A2), LF2_Avabs=fz(abs(A2)), LF2_Bv=fz(B2), LF2_MB=fz(M2),
        LF3_RG=fe(RG3, 3), LF3_z1=fz(z1), LF3_z2=fz(z2), LF3_Av=fz(A3), LF3_Bv=fz(B3), LF3_MB=fz(M3),
        LF3a_Av=fz(A3a), LF3b_Av=fz(A3b), LF3b_Bv=fz(B3b), LF4_Av=fz(A4), LF4_Bv=fz(B4),
        LF5_W=fz(W), LF5_W3=fe(W, 3), LF5_HA=fz(-W), LF5_Bv=fz(B5), LF5_Av=fz(A5), LF5_Avabs=fz(B5), LF5_ME=fz(ME5),
    )

    # ------------------------------------------------------------ b) Feldmoment (g2 mit 1,00)
    RGF = rnd(g2i * L2 / 2, 3)
    KF = {}
    for k, (qF, Qf, wf) in {"KF1": (qd, Qa, wa), "KF2": (qa, Qd, wa), "KF3": (qa, Qa, wd)}.items():
        ME = wf * sh
        t = [rnd(g1d * sd, 3), rnd(qF * sL1, 3), rnd(Qf * (L1 - xQ), 3), rnd(RGF * a, 3), rnd(ME, 3)]
        summe = rnd(t[0] + t[1] + t[2] - t[3] - t[4], 2)
        Av = rnd(summe / L1, 2)
        p = rnd(g1d + qF, 4)
        x0 = rnd(Av / p, 3)
        ME2 = rnd(ME, 2)
        t5, t6 = rnd(Av * x0, 2), rnd(p * x0 ** 2 / 2, 2)
        Mexp = rnd(ME2 + t5 - t6, 2)
        th = rnd(Av * x0 / 2, 2)
        Mhalb = rnd(ME2 + th, 2)
        KF[k] = dict(t=t, summe=summe, Av=Av, Av3=rnd(summe / L1, 3), p=p, x0=x0, ME=ME2, t5=t5, t6=t6,
                     M=Mexp if k == "KF3" else Mhalb, th=th, qF=qF, Q=Qf, w=wf)
    k3 = KF["KF3"]
    pxQ = rnd(p3 * xQ, 2)
    MxQ = rnd(k3["ME"] + rnd(k3["Av"] * xQ, 2) - rnd(p3 * xQ ** 2 / 2, 2), 2)   # Kontrolle M(x_Q) aus notierten Werten
    H["b_MxQ"] = MxQ
    H["KF"] = KF
    H["b_M"], H["b_x0"], H["b_Av"] = k3["M"], k3["x0"], k3["Av"]
    H["b_eta"] = rnd(k3["M"] / 1413.61, 3)
    S.update(
        RGd_F=fe(RGF, 3), KF3_ME=fz(k3["ME"]), KF3_MEs=fz(k3["t"][4], 3),
        KF3_t1=fz(k3["t"][0], 3), KF3_t2=fz(k3["t"][1], 3), KF3_t3=fz(k3["t"][2], 3), KF3_t4=fz(k3["t"][3], 3),
        KF3_sum=fz(k3["summe"]), KF3_Av=fz(k3["Av"]), KF3_pxQ=fz(pxQ), KF3_VxQ=fz(k3["Av"] - pxQ),
        KF3_x0=fz(k3["x0"], 3), KF3_t5=fz(k3["t5"]), KF3_t6=fz(k3["t6"]), KF3_M=fz(k3["M"]),
        KF3_MxQ=fz(MxQ),
        KF1_ME=fz(KF["KF1"]["ME"]), KF1_MEs=fz(KF["KF1"]["t"][4], 3), KF1_Av=fz(KF["KF1"]["Av"]), KF1_x0=fz(KF["KF1"]["x0"], 3), KF1_M=fz(KF["KF1"]["M"]),
        KF2_t4=fz(KF["KF2"]["t"][3], 3), KF2_MEs=fz(KF["KF2"]["t"][4], 3), KF2_ME=fz(KF["KF2"]["ME"]), KF2_Av=fz(KF["KF2"]["Av"]),
        KF2_x0=fz(KF["KF2"]["x0"], 3), KF2_M=fz(KF["KF2"]["M"]),
        kf_order=" &gt; ".join(f"{kk}: {fz(v['M'])}" for kk, v in sorted(KF.items(), key=lambda kv: -kv[1]["M"])),
        Mpl450="1413,61", b_eta=fz(H["b_eta"], 3),
    )

    # ------------------------------------------------------------ c) Stuetze B
    RGs = rnd(q2 * L2 / 2, 3)
    m1, m2 = rnd(p1 * sa, 3), rnd(RGs * a, 3)
    MB = rnd(-(m1 + m2), 2)
    VBr = rnd(p1 * a + RGs, 2)
    kk = [rnd(p1 * sd, 3), rnd(Qa * (L1 - xQ), 3), m2, rnd(wa * sh, 3)]
    ksum = rnd(kk[0] + kk[1] - kk[2] - kk[3], 2)
    AvS = rnd(ksum / L1, 3)       # Zwischenwert mit 3 Nachkommastellen (V_B,l ohne Rundungsfortpflanzung)
    pL1 = rnd(p1 * L1, 3)
    VBl = rnd(AvS - pL1 - Qa, 2)
    V = max(abs(VBl), abs(VBr))
    MB2 = rnd(-(p3 * sa + (g2d + qa) * (L2 / 2) * a), 2)
    Mk = rnd(abs(MB) * 100, 0)
    sig = rnd(Mk / 3551, 2)
    sigI = rnd(Mk / 79890 * 22.5, 2)
    assert sig == sigI, (sig, sigI)
    tau = rnd(V * 1991 / (79890 * 1.4), 2)
    sig1 = rnd(Mk / 79890 * 17.2, 2)
    tau1 = rnd(V * 1783.91 / (79890 * 1.4), 2)
    sigv = rnd(math.sqrt(sig1 ** 2 + 3 * tau1 ** 2), 2)
    H.update(c_MB=MB, c_V=V, c_VBl=VBl, c_VBr=VBr, c_sig=sig, c_tau=tau, c_sig1=sig1, c_tau1=tau1, c_sigv=sigv,
             c_eta_sig=rnd(sig / 35.5, 3), c_etaV=rnd(V / 1632.71, 3), c_etaM=rnd(abs(MB) / 1413.61, 3), KS_Av=AvS)
    S.update(
        KS_RG=fe(RGs, 3), KS_t1=fz(m1, 3), KS_t2=fz(m2, 3), c_MB=fz(MB), KS2_MB=fz(MB2), c_VBr=fz(VBr),
        KS_t3=fz(kk[0], 3), KS_tQ=fz(kk[1], 3), KS_t2b=fz(kk[2], 3), KS_t4=fz(kk[3], 3), KS_sum=fz(ksum),
        KS_Av=fz(AvS, 3), KS_pL1=fz(pL1, 3), c_VBl=fz(VBl), c_V=fz(V),
        KS2_Vabs=fz(abs(R["KS2"]["VBl"])), KS3_Vabs=fz(abs(R["KS3"]["VBl"])),
        c_Mkncm=fz(Mk, 0), c_sig=fz(sig), c_tau=fz(tau), c_eta_tau=fz(tau / 20.50, 3), c_sig1=fz(sig1),
        c_S1="1783,91", c_tau1=fz(tau1), c_sigv=fz(sigv), c_sigv_Nmm=fz(sigv * 10, 1),
        c_eta_sigv=fz(sigv / 35.5, 3), c_sigv_sa=fz(math.sqrt(3) * tau), Vpl450="1632,71",
        c_etaV=fz(H["c_etaV"], 3), c_MBabs=fz(abs(MB)), c_etaM=fz(H["c_etaM"], 3),
    )

    # ------------------------------------------------------------ d) Pos. 2
    w, kl = R["d_wahl"], R["d_klein"]
    L2q = rnd(L2 ** 2, 4)
    Md = rnd(q2 * L2q / 8, 2)                     # q_d L^2 / 8
    Vd = rnd(q2 * L2 / 2, 2)                      # q_d L / 2 = G_v = C_v
    qL, V2 = rnd(q2 * L2, 2), rnd(2 * Vd, 2)      # Kontrolle Sigma V
    assert abs(qL - V2) < 0.015, (qL, V2)
    x4, x34 = L2 / 4, 3 * L2 / 4
    M4 = rnd(q2 * x4 * x34 / 2, 2)                # M(L/4) = M(3L/4)
    Mdk = rnd(Md * 100, 0)
    Werf = rnd(Mdk / fy2, 1)

    # c/t-Werte mit den notierten Grenzwerten (epsilon 4-stellig) -> dieselbe Klasse wie exakt
    for r in R["d_rows"]:
        kf = 1 if r["ctf"] <= rnd(9 * e4, 2) else (2 if r["ctf"] <= rnd(10 * e4, 2) else (3 if r["ctf"] <= rnd(14 * e4, 2) else 4))
        kw = 1 if r["ctw"] <= rnd(72 * e4, 2) else (2 if r["ctw"] <= rnd(83 * e4, 2) else 3)
        assert max(kf, kw) == r["qk"], (r["ser"], r["size"])

    def prof(pr):
        """Zahlenkette fuer ein Profil: Klassifizierung, M_pl, Querkraft (Masse in mm bzw. cm)."""
        P = {}
        P["cf"] = rnd((pr["b"] - pr["tw"] - 2 * pr["r"]) / 2, 2)
        P["ctf"] = rnd(P["cf"] / pr["tf"], 2)
        P["cw"] = rnd(pr["h"] - 2 * pr["tf"] - 2 * pr["r"], 2)
        P["ctw"] = rnd(P["cw"] / pr["tw"], 1)
        P["Mkncm"] = rnd(pr["Wpl"] * fy2, 0)
        P["Mpl"] = rnd(P["Mkncm"] / 100, 2)
        P["eta"] = rnd(Md / P["Mpl"], 3)
        b_, tw_, tf_, r_, h_ = pr["b"] / 10, pr["tw"] / 10, pr["tf"] / 10, pr["r"] / 10, pr["h"] / 10
        P["btf"] = rnd(2 * b_ * tf_, 2)
        P["twr"] = rnd((tw_ + 2 * r_) * tf_, 2)
        P["Avz"] = rnd(pr["A"] - P["btf"] + P["twr"], 2)
        assert abs(P["Avz"] - pr["Avz"]) < 0.015, (P["Avz"], pr["Avz"])
        P["hw"] = rnd(h_ - 2 * tf_, 2)
        P["hwtw"] = rnd(P["hw"] * tw_, 2)
        P["hw_mm"] = rnd(pr["h"] - 2 * pr["tf"], 1)
        P["hw_tw"] = rnd(P["hw_mm"] / pr["tw"], 1)
        P["Vpl"] = rnd(P["Avz"] * fy2 / math.sqrt(3), 1)
        P["etaV"] = rnd(Vd / P["Vpl"], 3)
        return P

    PW, PK = prof(w), prof(kl)
    beul = rnd(72 * e4 / 1.2, 1)
    assert PW["hw_tw"] <= beul and PW["Avz"] >= PW["hwtw"] and PW["etaV"] <= 0.5 and PW["eta"] <= 1.0 < PK["eta"]
    Mpl, Vpl, Mplk = PW["Mpl"], PW["Vpl"], PK["Mpl"]
    H.update(d_M=Md, d_eta=PW["eta"], d_V=Vd, d_M4=M4, d_qd=q2)
    def cm(v):                                    # 15,0 / 1,5 / 0,71 / 1,07
        s_ = fz(v, 2)
        return s_[:-1] if s_.endswith("0") else s_

    def mm(v):                                    # Profilmasse wie in der Tabelle: 150 / 7,1 / 10,7
        if abs(v - round(v)) < 1e-9:
            return fz(v, 0)
        return fz(v, 1) if abs(v * 10 - round(v * 10)) < 1e-9 else fz(v, 2)
    S.update(
        d_M=fz(Md), d_V=fz(Vd), d_M_kNcm=fz(Mdk, 0), d_Werf=fz(Werf, 1), d_L2q=fe(L2q),
        d_qL=fz(qL), d_V2=fz(V2), d_x4=fe(x4, 3), d_x34=fe(x34, 3), d_xm=fe(L2 / 2, 3), d_M4=fz(M4),
        d_Wpl=fz(w["Wpl"], 1), d_Wel=fz(w["Wel"], 1), d_A=fz(w["A"]), d_G=fz(w["G"], 1),
        d_Mpl_kNcm=fz(PW["Mkncm"], 0), d_Mpl=fz(Mpl), d_eta=fz(PW["eta"], 3),
        d_btf=fz(PW["btf"]), d_twr=fz(PW["twr"]), d_Avz=fz(PW["Avz"]), d_hw=fz(PW["hw"]), d_hwtw=fz(PW["hwtw"]),
        d_hw_mm=fz(PW["hw_mm"], 1), d_hw_tw=fz(PW["hw_tw"], 1), d_beul=fz(beul, 1),
        d_b_cm=cm(w["b"] / 10), d_tw_cm=cm(w["tw"] / 10), d_tf_cm=cm(w["tf"] / 10), d_r_cm=cm(w["r"] / 10),
        d_h_cm=fz(w["h"] / 10, 1),
        d_Vpl=fz(Vpl, 1), d_etaV=fz(PW["etaV"], 3),
        d_h=mm(w["h"]), d_b=mm(w["b"]), d_tw=mm(w["tw"]), d_tf=mm(w["tf"]), d_r=mm(w["r"]),
        d_cf=fz(PW["cf"]), d_ctf=fz(PW["ctf"]), d_cw=fz(PW["cw"], 1), d_ctw=fz(PW["ctw"], 1),
        d_klein_h=mm(kl["h"]), d_klein_b=mm(kl["b"]), d_klein_tw=mm(kl["tw"]), d_klein_tf=mm(kl["tf"]),
        d_klein_r=mm(kl["r"]), d_klein_cf=fz(PK["cf"]), d_klein_ctf=fz(PK["ctf"]), d_klein_cw=fz(PK["cw"], 1),
        d_klein_ctw=fz(PK["ctw"], 1),
        d_klein_Wpl=fz(kl["Wpl"], 1), d_klein_kNcm=fz(PK["Mkncm"], 0), d_klein_M=fz(Mplk),
        d_klein_eta=fz(PK["eta"], 3),
    )

    # ------------------------------------------------------------ e) Pos. 4
    n1, n2, n3, n4 = rnd(1.35 * (B1 + B2), 3), rnd(1.5 * B3, 3), rnd(1.2 * B4, 3), rnd(0.9 * B5, 3)
    n5, n6, n7 = rnd(1.05 * B3, 3), rnd(1.5 * B4, 3), rnd(1.5 * B5, 3)
    N1 = rnd(n1 + n2 + n3 + n4, 2)
    N2 = rnd(n1 + n5 + n6 + n4, 2)
    N3 = rnd(n1 + n5 + n3 + n7, 2)
    assert N1 >= max(N2, N3)
    ly = rnd(h * 100 / (8.54 * 93.9), 4)
    py = rnd(0.5 * (1 + 0.34 * (ly - 0.2) + ly ** 2), 4)
    cy = rnd(1 / (py + math.sqrt(py ** 2 - ly ** 2)), 4)
    Nby = rnd(cy * 1835.35 / 1.1, 2)
    lz = rnd(h * 50 / (5.07 * 93.9), 4)
    pz = rnd(0.5 * (1 + 0.49 * (lz - 0.2) + lz ** 2), 4)
    cz = rnd(1 / (pz + math.sqrt(pz ** 2 - lz ** 2)), 4)
    Nbz = rnd(cz * 1835.35 / 1.1, 2)
    H["e_N3"] = rnd(n1 + n2 + n3 + n4, 3)   # dieselbe Summe mit 3 Nachkommastellen (Gegenprobe Sigma V)
    H.update(e_N=N1, e_Nby=Nby, e_Nbz=Nbz, e_eta_y=rnd(N1 / Nby, 3), e_eta_z=rnd(N1 / Nbz, 3))
    S.update(
        KN_t1=fz(n1, 3), KN_t2=fz(n2, 3), KN_t3=fz(n3, 3), KN_t4=fz(n4, 3), KN_t5=fz(n5, 3), e_N=fz(N1),
        KN2_N=fz(N2), KN3_N=fz(N3),
        e_lamb_y=fz(ly, 4), e_phi_y=fz(py, 4), e_chi_y=fz(cy, 4), e_Nby=fz(Nby), e_eta_y=fz(N1 / Nby, 3),
        e_lamb_z=fz(lz, 4), e_phi_z=fz(pz, 4), e_chi_z=fz(cz, 4), e_Nbz=fz(Nbz), e_eta_z=fz(N1 / Nbz, 3),
    )

    # ------------------------------------------------------------ f) Pos. 3
    f1, f2, f3, f4 = rnd(1.35 * A1, 3), abs(A2), rnd(1.5 * A3a, 3), rnd(1.2 * A4, 3)
    f5, f6, f7 = rnd(1.05 * A3a, 3), rnd(1.5 * B5, 3), rnd(0.9 * B5, 3)
    NK = {"K1": rnd(f1 - f2 + f3 + f4, 2), "K2": rnd(f1 - f2 + f3 + f4 - f7, 2), "K3": rnd(f1 - f2 + f5 + f4 - f6, 2)}
    MK = {"K1": 0.0, "K2": rnd(wa * sh, 2), "K3": rnd(wd * sh, 2)}
    cst = rnd(3 * 79890 * h / (237400 * L1), 3)
    k0 = rnd(B.kappa_aus_ktank(cst), 4)
    b0 = rnd(math.pi / k0, 3)
    klo = math.floor(k0 * 100) / 100
    KPH = {}
    for k in ("K1", "K2", "K3"):
        Bv, Cv = rnd(R["KP"][k]["Bv"], 2), rnd(R["KP"][k]["Cv"], 2)
        n = rnd((Bv + Cv) / NK[k], 3)
        KPH[k] = dict(N=NK[k], M=MK[k], Bv=Bv, Cv=Cv, n=n, beta=rnd(b0 * math.sqrt(1 + n), 2))
    kw = max(KPH, key=lambda kk_: KPH[kk_]["beta"])
    assert kw == "K3"
    beta = KPH[kw]["beta"]
    Lcr = rnd(beta * h, 2)
    Lcm = rnd(Lcr * 100, 0)
    lyf = rnd(Lcm / (25.55 * 76.40), 3)
    pyf = rnd(0.5 * (1 + 0.21 * (lyf - 0.2) + lyf ** 2), 3)
    cyf = rnd(1 / (pyf + math.sqrt(pyf ** 2 - lyf ** 2)), 6)
    Nbyf = rnd(cyf * 12911.35 / 1.1, 2)
    lzf = rnd(h * 100 / (7.22 * 76.40), 3)
    pzf = rnd(0.5 * (1 + 0.34 * (lzf - 0.2) + lzf ** 2), 3)
    czf = rnd(1 / (pzf + math.sqrt(pzf ** 2 - lzf ** 2)), 5)
    Nbzf = rnd(czf * 12911.35 / 1.1, 2)
    hc = h * 100
    Ncr = rnd(math.pi ** 2 * 21000 * 18980 / hc ** 2, 2)
    c2 = rnd((15910000 + 0.039 * hc ** 2 * 1564) / 18980, 2)
    wz = rnd(math.sqrt(c2 + 0.25 * 31.0 ** 2), 3)
    Mcr_kNcm = rnd(1.77 * Ncr * (wz - 15.5), 0)          # kNcm, dann /100 -> kNm (gleiches Rundungsraster)
    Mcr = rnd(Mcr_kNcm / 100, 2)
    assert Mcr == rnd(1.77 * Ncr * (wz - 15.5) / 100, 2)
    lLT = rnd(math.sqrt(3114.06 / Mcr), 3)
    pLT = rnd(0.5 * (1 + 0.49 * (lLT - 0.4) + 0.75 * lLT ** 2), 3)
    cLT = rnd(min(1.0, 1 / lLT ** 2, 1 / (pLT + math.sqrt(pLT ** 2 - 0.75 * lLT ** 2))), 4)
    Mb = rnd(cLT * 3114.06 / 1.1, 2)
    for k, v in KPH.items():
        ny, nz = rnd(v["N"] / Nbyf, 3), rnd(v["N"] / Nbzf, 3)
        kyy = rnd(1 + min(lyf - 0.2, 0.8) * ny, 3)
        kzy = rnd(max(1 - 0.1 * lzf / 0.75 * nz, 1 - 0.1 / 0.75 * nz), 3)
        m = rnd(v["M"] / Mb, 3)
        ty, tz = rnd(kyy * m, 3), rnd(kzy * m, 3)
        v.update(ny=ny, nz=nz, kyy=kyy, kzy=kzy, m=m, ty=ty, tz=tz, eta_y=rnd(ny + ty, 3), eta_z=rnd(nz + tz, 3))
    a3 = FER["alpha"]["K3"]
    K3h = KPH["K3"]
    H.update(KP=KPH, f_beta=beta, f_Lcry=Lcr, f_Mcr=Mcr, f_eta_y=max(v["eta_y"] for v in KPH.values()),
             f_eta_z=max(v["eta_z"] for v in KPH.values()))
    S.update(
        K1_N=fz(NK["K1"]), K2_N=fz(NK["K2"]), K2_M=fz(MK["K2"]), K3_N=fz(NK["K3"]), K3_M=fz(MK["K3"]),
        K1_t1=fz(f1, 3), K1_t3=fz(f3, 3), K1_t4=fz(f4, 3),
        f_cstar=fz(cst, 3), f_k0=fz(k0, 4), f_beta0=fz(b0, 3),
        f_iter=f"κ = {fz(klo)} → {fz(klo * math.tan(klo), 3)}; κ = {fz(klo + 0.01)} → {fz((klo + 0.01) * math.tan(klo + 0.01), 3)}",
        f_beta=fz(beta), f_Lcry=fz(Lcr), f_Lcry_cm=fz(Lcm, 0),
        f_lamb_y=fz(lyf, 3), f_phi_y=fz(pyf, 3), f_chi_y=fz(cyf, 6), f_Nby=fz(Nbyf),
        f_lamb_z=fz(lzf, 3), f_phi_z=fz(pzf, 3), f_chi_z=fz(czf, 5), f_Nbz=fz(Nbzf),
        f_Ncrz=fz(Ncr), f_c2=fz(c2), f_wurzel=fz(wz, 3), f_Mcr=fz(Mcr), f_Mcr_kNcm=fz(Mcr_kNcm, 0),
        f_lamb_LT=fz(lLT, 3), f_phi_LT=fz(pLT, 3), f_chi_LT=fz(cLT, 4), f_Mb=fz(Mb),
        K3_kyy=fz(K3h["kyy"], 3), K3_ny=fz(K3h["ny"], 3), K3_kyym=fz(K3h["ty"], 3), K3_eta_y=fz(K3h["eta_y"], 3),
        K3_kzy=fz(K3h["kzy"], 3), K3_nz=fz(K3h["nz"], 3), K3_kzym=fz(K3h["tz"], 3), K3_eta_z=fz(K3h["eta_z"], 3),
        f_abw=fz(abs(K3h["beta"] - a3["beta"]) / a3["beta"] * 100, 1), f_alpha=fz(a3["alpha"]),
    )
    H.update(f_Nby=Nbyf, f_Nbz=Nbzf, f_Mb=Mb)

    # ------------------------------------------------------------ Gegenproben
    # Stuetzmoment KF3 von beiden Seiten, Summanden mit 3 Nachkommastellen (wie in b))
    MEg = k3["t"][4]              # M_E,d
    AvL1 = k3["summe"]            # = A_v,d * L1 (Momentensumme aus b))
    pL1b = rnd(p3 * sL1, 3)
    QL = k3["t"][2]               # Q_2,d * (L1 - xQ)
    MBl = rnd(MEg + AvL1 - pL1b - QL, 2)
    g1a = rnd(g1d * sa, 3)
    RGa = k3["t"][3]              # R_G,d * a
    MBr = rnd(-g1a - RGa, 2)
    # KS (c) und KN1 (e) sind dieselbe Lastkombination -> B_v,d aus e) mit 3 Nachkommastellen
    assert R["e_k"] == "KN1" and abs(R["KS"]["Bv"] - R["KN"]["KN1"]["Bv"]) < 1e-6, (R["KS"]["Bv"], R["KN"]["KN1"]["Bv"])
    BvS = H["e_N3"]
    sumV = rnd(AvS + BvS + RGs, 2)
    sumL = rnd(p1 * LP1 + q2 * L2 + Qa, 2)
    S.update(
        KF3_Av3=fz(k3["Av3"], 3), KF3_ME_g=fz(MEg, 3), KF3_AvL1=fz(AvL1), KF3_pL1=fz(pL1b, 3), KF3_Qg=fz(QL, 3),
        KF3_MBl=fz(MBl), KF3_g1a=fz(g1a, 3), KF3_RGa_g=fz(RGa, 3), KF3_MBr=fz(MBr),
        KS_Bv=fz(BvS, 3), KS_RG2=fz(RGs, 3), KS_sumV=fz(sumV), KS_sumL=fz(sumL), LF5_Mg=fz(rnd(W * h / 2, 2)),
    )
    H["gegenprobe"] = dict(MBl=MBl, MBr=MBr, sumV=sumV, sumL=sumL)
    return S, H
