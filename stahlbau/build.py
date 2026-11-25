#!/usr/bin/env python3
"""Erzeugt hausuebung.html aus vorlage.html (alle Zahlen aus berechnung.py) und daraus die PDF."""
import math
import re
import subprocess
import sys
from pathlib import Path

import berechnung as B
import fe_kontrolle as FE
import svg_figs as F

HIER = Path(__file__).resolve().parent
R = B.R
de = F.de
START_SEITE = 5


def d(x, nd=2):
    return de(x, nd)


# ------------------------------------------------------------------ Werte
S = {}
LF = R["LF"]
S.update(
    LF1_Av=d(LF["LF1"]["Av"]), LF1_Bv=d(LF["LF1"]["Bv"]), LF1_MB=d(LF["LF1"]["MB"]),
    LF2_RG=d(R["RGg2"]), LF2_Av=d(LF["LF2"]["Av"]), LF2_Avabs=d(abs(LF["LF2"]["Av"])), LF2_Bv=d(LF["LF2"]["Bv"]),
    LF2_MB=d(LF["LF2"]["MB"]),
    LF3_RG=d(R["RGq"]), LF3_z1=d(B.q1k * 144.325), LF3_z2=d(R["RGq"] * B.a), LF3_Av=d(LF["LF3"]["Av"]),
    LF3_Bv=d(LF["LF3"]["Bv"]), LF3_MB=d(LF["LF3"]["MB"]),
    LF3a_Av=d(LF["LF3a"]["Av"]), LF3b_Av=d(LF["LF3b"]["Av"]), LF3b_Bv=d(LF["LF3b"]["Bv"]),
    LF4_Av=d(LF["LF4"]["Av"]), LF4_Bv=d(LF["LF4"]["Bv"]),
    LF5_W=d(B.wk * B.h), LF5_HA=d(LF["LF5"]["HA"]), LF5_Bv=d(LF["LF5"]["Bv"]), LF5_Av=d(LF["LF5"]["Av"]),
    LF5_ME=d(LF["LF5"]["ME"]),
)
KF = R["KF"]
k3, k1, k2 = KF["KF3"], KF["KF1"], KF["KF2"]
S.update(
    RGd_F=d(k3["RG"]), KF3_ME=d(k3["ME"]), KF3_t1=d(k3["g1"] * 144.325), KF3_t2=d(k3["qF"] * 167.445),
    KF3_t4=d(k3["RG"] * B.a), KF3_sum=d(k3["sum_MB"]), KF3_Av=d(k3["Av"]),
    KF3_VxQ=d(k3["Av"] - (k3["g1"] + k3["qF"]) * B.xQ), KF3_x0=d(k3["x0"], 3),
    KF3_t5=d(k3["Av"] * k3["x0"]), KF3_t6=d((k3["g1"] + k3["qF"]) * k3["x0"] ** 2 / 2), KF3_M=d(k3["Mmax"]),
    KF3_MxQ=d(k3["M_xQ"]),
    KF1_ME=d(k1["ME"]), KF1_Av=d(k1["Av"]), KF1_x0=d(k1["x0"], 3), KF1_M=d(k1["Mmax"]),
    KF2_ME=d(k2["ME"]), KF2_Av=d(k2["Av"]), KF2_x0=d(k2["x0"], 3), KF2_M=d(k2["Mmax"]), KF2_t4=d(k2["RG"] * B.a),
    Mpl450=d(R["Mpl450"]), b_eta=d(R["b_eta"], 3),
)
KS = R["KS"]
S.update(
    KS_RG=d(KS["RG"]), KS_t1=d((KS["g1"] + KS["qK"]) * B.a ** 2 / 2, 3), KS_t2=d(KS["RG"] * B.a, 3),
    KS_t3=d((KS["g1"] + KS["qF"]) * 144.325, 3), KS_t4=d(KS["w"] * B.h ** 2 / 2, 3), KS_sum=d(KS["sum_MB"]),
    KS_Av=d(KS["Av"]), c_MB=d(R["c_MB"]), c_MBabs=d(abs(R["c_MB"])), c_VBr=d(R["c_VBr"]), c_VBl=d(R["c_VBl"]),
    c_V=d(R["c_V"]), KS2_MB=d(R["KS2"]["MB"]), KS2_Vabs=d(abs(R["KS2"]["VBl"])), KS3_Vabs=d(abs(R["KS3"]["VBl"])),
    c_sig=d(R["c_sig"]), c_eta_sig=d(R["c_eta_sig"], 3), c_tau=d(R["c_tau"]), c_eta_tau=d(R["c_eta_tau"], 3),
    c_sig1=d(R["c_sig1"]), c_S1=d(R["c_S1"]), c_tau1=d(R["c_tau1"]), c_sigv=d(R["c_sigv"]),
    c_sigv_Nmm=d(R["c_sigv"] * 10, 1), c_eta_sigv=d(R["c_eta_sigv"], 3),
    Vpl450=d(R["Vpl450"]), c_etaV=d(R["c_etaV"], 3), c_etaM=d(R["c_etaM"], 3),
)
k3x = R["KF"]["KF3"]
MBl = k3x["ME"] + k3x["Av"] * B.L1 - (k3x["g1"] + k3x["qF"]) * B.L1 ** 2 / 2 - k3x["Q"] * (B.L1 - B.xQ)
MBr = B.M_krag(B.L1, k3x)
KSx = R["KS"]
S.update(
    KF3_AvL1=d(k3x["Av"] * B.L1), KF3_pL1=d((k3x["g1"] + k3x["qF"]) * B.L1 ** 2 / 2), KF3_MBl=d(MBl), KF3_MBr=d(MBr),
    KS_Bv=d(KSx["Bv"]), KS_sumV=d(KSx["Av"] + KSx["Bv"] + KSx["Cv"]),
    KS_sumL=d((KSx["g1"] + KSx["qF"]) * B.LP1 + (KSx["g2"] + KSx["qP2"]) * B.L2 + KSx["Q"]),
)
S.update(
    d_M=d(R["d_M"]), d_V=d(R["d_V"]), d_Werf=d(R["d_Werf"], 1), d_Mpl300=d(R["d_ipe300"]["MRd"]),
    d_eta300=d(R["d_ipe300"]["eta"], 3), d_Vpl=d(R["d_Vpl"], 1), d_etaV=d(R["d_etaV"], 3),
)
KN = R["KN"]
S.update(
    e_N=d(R["e_N"]), KN2_N=d(KN["KN2"]["Bv"]), KN3_N=d(KN["KN3"]["Bv"]),
    e_lamb_y=d(R["e_lamb_y"], 4), e_phi_y=d(R["e_phi_y"], 4), e_chi_y=d(R["e_chi_y"], 4), e_Nby=d(R["e_Nby"]),
    e_eta_y=d(R["e_eta_y"], 3), e_lamb_z=d(R["e_lamb_z"], 4), e_phi_z=d(R["e_phi_z"], 4),
    e_chi_z=d(R["e_chi_z"], 4), e_Nbz=d(R["e_Nbz"]), e_eta_z=d(R["e_eta_z"], 3),
)
KP = R["KP"]
S.update(
    K1_N=d(KP["K1"]["N"]), K2_N=d(KP["K2"]["N"]), K2_M=d(KP["K2"]["M"]), K3_N=d(KP["K3"]["N"]),
    K3_M=d(KP["K3"]["M"]), f_cstar=d(R["f_cstar"], 3), f_k0=d(R["f_k0"], 4), f_beta0=d(R["f_beta0"], 3),
    f_cZ=d(R["f_cZ"], 2), f_beta0_zgr=d(R["f_beta0_zgr"], 3), f_beta=d(R["f_beta"], 2),
    f_Lcry=d(round(R["f_beta"], 2) * B.h), f_Lcry_cm=de(round(R["f_beta"], 2) * B.h * 100, 0),
    f_lamb_y=d(R["f_lamb_y"], 3), f_phi_y=d(R["f_phi_y"], 3), f_chi_y=d(R["f_chi_y"], 5), f_Nby=d(R["f_Nby"]),
    f_lamb_z=d(R["f_lamb_z"], 3), f_phi_z=d(R["f_phi_z"], 3), f_chi_z=d(R["f_chi_z"], 4), f_Nbz=d(R["f_Nbz"]),
    f_Ncrz=d(R["f_Ncrz"]), f_c2=d(R["f_c2"]), f_Mcr=d(R["f_Mcr"]), f_lamb_LT=d(R["f_lamb_LT"], 3),
    f_phi_LT=d(R["f_phi_LT"], 3), f_chi_LT=d(R["f_chi_LT"], 4), f_Mb=d(R["f_Mb"]),
    K3_kyy=d(KP["K3"]["kyy"], 3), K3_ny=d(KP["K3"]["ny"], 3), K3_kyym=d(KP["K3"]["kyy"] * KP["K3"]["m"], 3),
    K3_eta_y=d(KP["K3"]["eta_y"], 3), K3_eta_z=d(KP["K3"]["eta_z"], 3),
)

# ------------------------------------------------------------------ Tabellen
OK = '<span class="ok">✓</span>'


def tab_lf():
    zeilen = [
        ("LF 1 · g<sub>1,k</sub>", "LF1", f"{S['LF1_Av']} + {S['LF1_Bv']} = {d(7.4 * 25.10)} = 7,4·25,10", "4.1"),
        ("LF 2 · g<sub>2,k</sub>", "LF2", f"{S['LF2_Av']} + {S['LF2_Bv']} + {S['LF2_RG']} = {d(11.4 * 8.10)} = 11,4·8,10", "4.2"),
        ("LF 3 · q<sub>1,k</sub> voll", "LF3", f"{S['LF3_Av']} + {S['LF3_Bv']} + {S['LF3_RG']} = {d(8.4 * 33.20)} = 8,40·33,20", "4.3"),
        ("LF 3a · q nur Feld", "LF3a", f"{S['LF3a_Av']} + {S['LF3a_Av']} = {d(8.4 * 18.30)} = 8,40·18,30", ""),
        ("LF 3b · q Kragarm + Pos. 2", "LF3b", f"{S['LF3b_Av']} + {S['LF3b_Bv']} + {S['LF3_RG']} = {d(8.4 * 14.90)} = 8,40·14,90", ""),
        ("LF 4 · Q<sub>2,k</sub>", "LF4", f"{S['LF4_Av']} + {S['LF4_Bv']} = 75,00", "4.4"),
        ("LF 5 · w<sub>k</sub>", "LF5", f"{S['LF5_Av']} + {S['LF5_Bv']} = 0; A<sub>h</sub> + W = 0", "4.5"),
    ]
    out = []
    for name, k, kontr, online in zeilen:
        v = LF[k]
        hl = ' class="r e1z"' if online else ' class="r"'
        out.append(f"<tr><td>{name}</td><td{hl}><b>{d(v['Av'])}</b></td><td class=\"r\">{d(v['Bv'])}</td>"
                   f"<td class=\"r\">{d(v['Cv'])}</td><td class=\"r\">{d(v['HA']) if abs(v['HA']) > 1e-9 else '0'}</td>"
                   f"<td class=\"r\">{d(v['MB']) if abs(v['MB']) > 1e-9 else '0'}</td><td class=\"kl\">{kontr} {OK}</td>"
                   f"<td class=\"c\">{online}</td></tr>")
    return "\n".join(out)


def tab_kf():
    out = []
    for k, lab in (("KF1", "KF1: q leitend"), ("KF2", "KF2: Q<sub>2</sub> leitend"), ("KF3", "KF3: Wind leitend")):
        v = KF[k]
        mg = k == "KF3"
        cls = ' class="mg"' if mg else ""
        out.append(f"<tr{cls}><td>{lab}{' ← maßgebend' if mg else ''}</td><td class=\"c\">{d(v['qF'])}</td>"
                   f"<td class=\"c\">{d(v['Q'])}</td><td class=\"c\">{d(v['w'], 3)}</td><td class=\"c\">{d(v['Av'])}</td>"
                   f"<td class=\"c\">{d(v['ME'])}</td><td class=\"c\">{d(v['x0'], 3)}</td>"
                   f"<td class=\"c\"><b>{d(v['Mmax'])}</b></td></tr>")
    return "\n".join(out)


def tab_d():
    out = []
    for r in R["d_rows"]:
        ok = r["eta"] <= 1.0
        nxt = [q for q in R["d_rows"] if q["ser"] == r["ser"]]
        if ok:
            bew = "kleinstes ausreichendes " + r["ser"]
        else:
            bew = "nicht ausreichend"
        if r["ser"] == "IPE" and r["size"] == 300:
            bew = "<b>gewählt (leichtestes)</b>"
        cls = ' class="mg"' if (r["ser"] == "IPE" and r["size"] == 300) else ""
        W = f"{d(r['W'], 1)} ({'W<sub>pl</sub>' if r['qk'] <= 2 else 'W<sub>el</sub>'})"
        out.append(f"<tr{cls}><td>{r['ser']} {r['size']}</td><td class=\"c\">{d(r['ctf'])}</td><td class=\"c\">{d(r['ctw'], 1)}</td>"
                   f"<td class=\"c\">{r['qk']}</td><td class=\"c\">{W}</td><td class=\"c\">{d(r['MRd'])}</td>"
                   f"<td class=\"c\">{d(r['eta'], 3)} {OK if ok else '<span class=nok>✗</span>'}</td>"
                   f"<td class=\"c\">{d(r['G'], 1)}</td><td>{bew}</td></tr>")
    return "\n".join(out)


# ------------------------------------------------------------------ FE-Kontrolle
print("Stabwerkskontrolle ...", flush=True)
FER = FE.kontrolle()


def abw(h, s):
    if abs(h) < 1e-9 and abs(s) < 1e-6:
        return "0"
    v = 100 * (s - h) / h
    return ("0,00" if abs(v) < 0.005 else d(v, 2)) + " %"


def tab_f_beta():
    out = []
    for k in ("K1", "K2", "K3"):
        v = KP[k]
        fe = FER["alpha"][k]
        cls = ' class="mg"' if k == "K3" else ""
        out.append(f"<tr{cls}><td>{k}</td><td class=\"c\">{d(v['N'])}</td><td class=\"c\">{d(v['Bv'])}</td>"
                   f"<td class=\"c\">{d(v['Cv'])}</td><td class=\"c\">{d(v['n'], 3)}</td>"
                   f"<td class=\"c\"><b>{d(v['beta'], 2)}</b></td>"
                   f"<td class=\"c\">α<sub>cr</sub> = {d(fe['alpha'], 3)} → β = {d(fe['beta'], 2)}</td></tr>")
    return "\n".join(out)


def tab_f_int():
    out = []
    for k in ("K1", "K2", "K3"):
        v = KP[k]
        cls = ' class="mg"' if k == "K3" else ""
        kyy = d(v["kyy"], 3) if v["M"] > 0 else "–"
        kzy = d(v["kzy"], 3) if v["M"] > 0 else "–"
        out.append(f"<tr{cls}><td>{k}</td><td class=\"c\">{d(v['N'])}</td><td class=\"c\">{d(v['M'])}</td>"
                   f"<td class=\"c\">{d(v['ny'], 3)}</td><td class=\"c\">{d(v['nz'], 3)}</td><td class=\"c\">{kyy}</td>"
                   f"<td class=\"c\">{kzy}</td><td class=\"c\">{d(v['m'], 3)}</td>"
                   f"<td class=\"c\"><b>{d(v['eta_y'], 3)}</b></td><td class=\"c\">{d(v['eta_z'], 3)}</td></tr>")
    return "\n".join(out)


def tab_kontrolle():
    links = []
    for lf, lab in (("LF1", "A<sub>v</sub> LF 1 [kN]"), ("LF2", "A<sub>v</sub> LF 2 [kN]"), ("LF3", "A<sub>v</sub> LF 3 [kN]"),
                    ("LF4", "A<sub>v</sub> LF 4 [kN]"), ("LF5", "A<sub>v</sub> LF 5 [kN]"), ):
        h, s = R["LF"][lf]["Av"], FER[lf]["Av"]
        links.append((lab, d(h), d(s), abw(h, s)))
    links.append(("B<sub>v</sub> LF 3 [kN]", d(R["LF"]["LF3"]["Bv"]), d(FER["LF3"]["Bv"]), abw(R["LF"]["LF3"]["Bv"], FER["LF3"]["Bv"])))
    links.append(("A<sub>h</sub> LF 5 [kN]", d(R["LF"]["LF5"]["HA"]), d(FER["LF5"]["HA"]), abw(R["LF"]["LF5"]["HA"], FER["LF5"]["HA"])))
    rechts = []
    ob, oc, oe = FER["b"], FER["c"], FER["e"]
    rechts.append(("b) max M<sub>y,d</sub> [kNm]", d(R["b_M"]), d(ob["Mmax"]), abw(R["b_M"], ob["Mmax"])))
    rechts.append(("b) x<sub>0</sub> [m]", d(R["b_x0"], 3), d(ob["x0"], 3), abw(R["b_x0"], ob["x0"])))
    rechts.append(("c) M<sub>B,d</sub> [kNm]", d(R["c_MB"]), d(oc["MB"]), abw(R["c_MB"], oc["MB"])))
    rechts.append(("c) V<sub>B,l,d</sub> [kN]", d(R["c_VBl"]), d(oc["VBl"]), abw(R["c_VBl"], oc["VBl"])))
    rechts.append(("e) N<sub>c,Ed</sub> Pos. 4 [kN]", d(R["e_N"]), d(oe["Bv"]), abw(R["e_N"], oe["Bv"])))
    rechts.append(("f) β Pos. 3 (K3)", d(KP["K3"]["beta"], 3), d(FER["alpha"]["K3"]["beta"], 3),
                   abw(KP["K3"]["beta"], FER["alpha"]["K3"]["beta"])))
    rechts.append(("N in Pos. 1 [kN]", "0", d(ob["N_P1"], 2), "–"))
    out = []
    for a, b in zip(links, rechts):
        out.append("<tr>" + "".join(f"<td{' class=\"r\"' if i else ''}>{x}</td>" for i, x in enumerate(a)) +
                   "".join(f"<td{' class=\"r\"' if i else ''}>{x}</td>" for i, x in enumerate(b)) + "</tr>")
    return "\n".join(out)


# ------------------------------------------------------------------ Abbildungen
def svg_lf():
    q, g1, g2 = B.q1k, B.g1k, B.g2k
    z = dict(g1=0.0, qF=0.0, qK=0.0, g2P2=0.0, Q=0.0, w=0.0)
    faelle = [
        ("LF 1: Eigengewicht g_{1,k} = 7,4 kN/m", dict(z, g1=g1), ["Feld E–B: ungünstig", "Stütze B: ungünstig"], "g"),
        ("LF 2: Eigengewicht g_{2,k} = 11,4 kN/m", dict(z, g2P2=g2), ["Feld E–B: entlastend", "Stütze B: ungünstig"], "g"),
        ("LF 3a: Nutzlast q_{1,k} nur Feld E–B", dict(z, qF=q), ["Feld E–B: ungünstig", "Stütze B: ohne Einfluss"], "q"),
        ("LF 3b: Nutzlast q_{1,k} Kragarm + Pos. 2", dict(z, qK=q, g2P2=q), ["Feld E–B: entlastend", "Stütze B: ungünstig"], "q"),
        ("LF 4: Einzellast Q_{2,k} = 75 kN", dict(z, Q=B.Q2k), ["Feld E–B: ungünstig", "Stütze B: ohne Einfluss"], "q"),
        ("LF 5: Wind w_{k} = 10,08 kN/m", dict(z, w=B.wk), ["Feld E–B: ungünstig!", "Stütze B: ohne Einfluss"], "q"),
    ]
    return "\n".join(f'<div class="lfrow">{F.fig_lastfall(t, L, n, c)}</div>' for t, L, n, c in faelle)


S.update(
    tab_lf=tab_lf(), tab_kf=tab_kf(), tab_d=tab_d(), tab_f_beta=tab_f_beta(), tab_f_int=tab_f_int(),
    tab_kontrolle=tab_kontrolle(),
    svg_system=F.fig_system(), svg_schnitte=F.fig_schnitte(), svg_lf=svg_lf(), svg_b=F.fig_b(), svg_c=F.fig_c(),
    svg_c_fb=F.fig_c_fb(), svg_e=F.fig_e(), svg_f_system=F.fig_f_system(), svg_f_mlinie=F.fig_f_mlinie(),
)

# ------------------------------------------------------------------ Vorlage fuellen
vorlage = (HIER / "vorlage.html").read_text(encoding="utf-8")
fehlend = sorted(set(re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", vorlage)) - set(S))
if fehlend:
    sys.exit("Fehlende Platzhalter: " + ", ".join(fehlend))
inhalt = re.sub(r"\[\[([A-Za-z0-9_]+)\]\]", lambda m: S[m.group(1)], vorlage)


def mathfix(m):
    t = m.group(0)
    t = re.sub(r"(\d),(\d)", r"\1{,}\2", t)
    t = t.replace("\u202f", "\\,").replace("\u2212", "-")
    return t


inhalt = re.sub(r"\\\((.+?)\\\)", mathfix, inhalt, flags=re.S)
inhalt = re.sub(r"\\\[(.+?)\\\]", mathfix, inhalt, flags=re.S)

teile = re.split(r"<!--PAGE: (.*?)-->", inhalt)
seiten = []
for i in range(1, len(teile), 2):
    titel, body = teile[i], teile[i + 1]
    nr = START_SEITE + len(seiten)
    seiten.append(f"""
<div class="page">
  <div class="kopf"><div>Grundlagen Stahlbau – 2026/27 &nbsp;·&nbsp; Matrikelnummer: <b>3909852</b></div><div class="kt">{titel}</div></div>
  <div class="rand"></div>
  <div class="inhalt">{body}</div>
  <div class="fuss"><div>Hausübung bi3 – Stahlkonstruktion (Prof. Dr.-Ing. T. Wanzek)</div><div>Seite <b>{nr}</b></div></div>
</div>""")

KOPF = (HIER / "stil.css").read_text(encoding="utf-8")
html = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<title>Hausübung Grundlagen Stahlbau 2026/27 – Matrikelnummer 3909852</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<script defer src="node_modules/katex/dist/katex.min.js"></script>
<script defer src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
<script>
document.addEventListener("DOMContentLoaded", function () {{
  renderMathInElement(document.body, {{
    delimiters: [{{left: "\\\\(", right: "\\\\)", display: false}}, {{left: "\\\\[", right: "\\\\]", display: true}}],
    throwOnError: false,
    macros: {{
      "\\\\kN": "\\\\,\\\\mathrm{{kN}}", "\\\\kNm": "\\\\,\\\\mathrm{{kNm}}", "\\\\kNpm": "\\\\,\\\\mathrm{{kN/m}}",
      "\\\\kNcmq": "\\\\,\\\\mathrm{{kN/cm^2}}", "\\\\kNcm": "\\\\,\\\\mathrm{{kNcm}}", "\\\\cmq": "\\\\,\\\\mathrm{{cm^2}}",
      "\\\\cmk": "\\\\,\\\\mathrm{{cm^3}}", "\\\\m": "\\\\,\\\\mathrm{{m}}", "\\\\cm": "\\\\,\\\\mathrm{{cm}}",
      "\\\\mm": "\\\\,\\\\mathrm{{mm}}", "\\\\Nmmq": "\\\\,\\\\mathrm{{N/mm^2}}",
      "\\\\ok": "\\\\;\\\\textcolor{{navy}}{{\\\\checkmark}}"
    }}
  }});
  window.__mathDone = true;
}});
</script>
<style>{KOPF}</style>
</head><body>
{''.join(seiten)}
</body></html>"""
(HIER / "hausuebung.html").write_text(html, encoding="utf-8")
print(f"HTML geschrieben: {len(seiten)} Seiten ({START_SEITE}–{START_SEITE + len(seiten) - 1})")

r = subprocess.run(["node", str(HIER / "pdf.js")], cwd=HIER, capture_output=True, text=True)
print(r.stdout, r.stderr)
if r.returncode:
    sys.exit(r.returncode)
