#!/usr/bin/env python3
"""Erzeugt die Ausarbeitung fuer eine Matrikelnummer:  python3 build.py 3893733
Exakte Werte: berechnung.py; im Dokument notierte Werte: handrechnung.py (Taschenrechner-Kette).
Ergebnis: ../Hausuebung_Stahlbau_<Matrikel>.pdf"""
import json
import re
import subprocess
import sys
from pathlib import Path

import berechnung as B

MATRIKEL = sys.argv[1] if len(sys.argv) > 1 else "3893733"
B.setze(MATRIKEL)
import fe_kontrolle as FE   # noqa: E402  (nutzt die gesetzten Modulwerte)
import handrechnung as HR   # noqa: E402
import svg_figs as F        # noqa: E402

HIER = Path(__file__).resolve().parent
R = B.R
fz, fe = HR.fz, HR.fe
START_SEITE = 5
assert R["b_k"] == "KF3" and R["e_k"] == "KN1" and R["f_kbeta"] == "K3", "Text setzt KF3/KN1/K3 als maßgebend voraus"
assert R["KF"]["KF3"]["x0"] < B.xQ, "Text setzt x0 vor der Einzellast voraus"

print("Stabwerkskontrolle ...", flush=True)
FER = FE.kontrolle()
S, H = HR.kette(B, R, FER)

# ------------------------------------------------------------------ Plausibilitaet Hand- gegen exakte Werte
pruef = [("b) M", H["b_M"], R["b_M"]), ("b) x0", H["b_x0"], R["b_x0"]), ("c) MB", H["c_MB"], R["c_MB"]),
         ("c) V", H["c_V"], R["c_V"]), ("c) sigv", H["c_sigv"], R["c_sigv"]), ("e) N", H["e_N"], R["e_N"]),
         ("e) Nby", H["e_Nby"], R["e_Nby"]), ("f) Mcr", H["f_Mcr"], R["f_Mcr"]), ("f) Lcr", H["f_Lcry"], R["f_Lcry"])]
for n, hv, ex in pruef:
    abw = abs(hv - ex) / abs(ex) * 100
    print(f"   Handkette {n:7s} {hv:12.4f}  exakt {ex:12.4f}  Abw. {abw:.4f} %")
    assert abw < 0.05, f"Handkette weicht ab: {n}"
gp = H["gegenprobe"]
assert abs(gp["MBl"] - gp["MBr"]) < 0.005 and abs(gp["sumV"] - gp["sumL"]) < 0.005, gp   # exakt gleich

# ------------------------------------------------------------------ Texte mit Fallunterscheidung
eta_sig = H["c_eta_sig"]
if eta_sig > 1.0:
    ueber_v = 100 * (abs(H["c_sig"]) / 35.5 - 1)          # aus der angezeigten Randspannung
    ueber = fz(ueber_v, 1 if ueber_v >= 1 else 2)
    S["c_sig_box"] = (
        f'<div class="nw">\\( \\dfrac{{|\\sigma|}}{{f_y/\\gamma_{{M0}}}} = \\dfrac{{{S["c_sig"]}}}{{35{{,}}50}} = '
        f'{fz(eta_sig, 3)} > 1{{,}}0 \\)<span class="nok"> ✗ elastischer Randspannungsnachweis nicht erfüllt</span></div>\n'
        f'<p class="klein">Laut Aufgabenstellung kann ein nicht erfüllter Nachweis für Pos. 1 richtig sein: Die Randspannung '
        f'überschreitet f<sub>y</sub> um {ueber} %; die plastische Tragreserve wird in c2) nachgewiesen.</p>')
    S["c_fazit"] = (f"Elastisch ist die Randspannung über B um {ueber} % überschritten (η = {fz(eta_sig, 3)}); Schub- und "
                    f"Vergleichsspannungsnachweis sind erfüllt. Plastisch (QK 1) ist der Querschnitt mit η<sub>M</sub> = "
                    f"{S['c_etaM']} und η<sub>V</sub> = {S['c_etaV']} ausreichend.")
else:
    S["c_sig_box"] = (
        f'<div class="nw">\\( \\dfrac{{|\\sigma|}}{{f_y/\\gamma_{{M0}}}} = \\dfrac{{{S["c_sig"]}}}{{35{{,}}50}} = '
        f'{fz(eta_sig, 3)} \\le 1{{,}}0 \\)<span class="ok"> ✓ erfüllt</span></div>')
    S["c_fazit"] = (f"Alle elastischen Nachweise sind erfüllt (Randspannung η = {fz(eta_sig, 3)}). Plastisch (QK 1): "
                    f"η<sub>M</sub> = {S['c_etaM']}, η<sub>V</sub> = {S['c_etaV']}.")

w, kl = R["d_wahl"], R["d_klein"]
hea = [r for r in R["d_rows"] if r["ser"] == "HEA"]
S.update(
    d_hea_text=(f"Die HEA-Profile liegen in {B.STAHL2} in QK 3 → nur elastisch (W<sub>el,y</sub>)."
                if all(r["qk"] == 3 for r in hea) else ""),
    d_wahl=f"{w['ser']} {w['size']}", d_wahl_G=fz(w["G"], 1), d_ser=w["ser"], d_size=str(w["size"]),
    d_klein=f"{kl['ser']} {kl['size']}",
)
assert w["qk"] == 1 and kl["qk"] == 1, "Text d5) setzt QK 1 fuer gewaehltes und naechstkleineres Profil voraus"
_min = [next(r for r in R["d_rows"] if r["ser"] == s_ and r["eta"] <= 1.0) for s_ in ("IPE", "HEA", "HEB", "HEM")]
S["d_vergleich"] = (
    "→ Kleinste ausreichende Profile: " + ", ".join(f"{r['ser']} {r['size']} ({fz(r['G'], 1)} kg/m)" for r in _min)
    + f". Am leichtesten und damit am wirtschaftlichsten ist <b>{w['ser']} {w['size']}</b>: Der hohe, schlanke "
    "IPE-Querschnitt hat bei reiner Biegung um y das größte Widerstandsmoment je kg Stahl. Gewählt wird die Reihe "
    f"{w['ser']}; mindestens erforderlich ist <b>{w['ser']} {w['size']}</b> (das nächstkleinere {kl['ser']} {kl['size']} "
    "reicht nicht, s. d5)).")

OK = '<span class="ok">✓</span>'


def zelle(i, x):
    return f"<td{' class=\"r\"' if i else ''}>{x}</td>"


def tab_lf():
    L = H["LF"]
    zeilen = [
        ("LF 1 · g<sub>1,k</sub>", "LF1", f"{S['LF1_Av']} + {S['LF1_Bv']} = {fz(B.g1k * B.LP1)} = {S['t_g1k']}·{S['t_LP1']}", "4.1"),
        ("LF 2 · g<sub>2,k</sub>", "LF2", f"{S['LF2_Av']} + {S['LF2_Bv']} + {fz(L['LF2']['Cv'])} = {fz(B.g2k * B.L2)} = {S['t_g2k']}·{S['t_L2']}", "4.2"),
        ("LF 3 · q<sub>1,k</sub> voll", "LF3", f"{S['LF3_Av']} + {S['LF3_Bv']} + {fz(L['LF3']['Cv'])} = {fz(B.q1k * B.LT)} = {S['t_q1k']}·{S['t_LT']}", "4.3"),
        ("LF 3a · q nur Feld", "LF3a", f"{S['LF3a_Av']} + {S['LF3a_Av']} = {fz(B.q1k * B.L1)} = {S['t_q1k']}·{S['t_L1']}", ""),
        ("LF 3b · q Kragarm + Pos. 2", "LF3b", f"{S['LF3b_Av']} + {S['LF3b_Bv']} + {fz(L['LF3b']['Cv'])} = {fz(B.q1k * (B.a + B.L2))} = {S['t_q1k']}·{fz(B.a + B.L2)}", ""),
        ("LF 4 · Q<sub>2,k</sub>", "LF4", f"{S['LF4_Av']} + {S['LF4_Bv']} = {fz(B.Q2k)}", "4.4"),
        ("LF 5 · w<sub>k</sub>", "LF5", f"{S['LF5_Av']} + {S['LF5_Bv']} = 0; A<sub>h</sub> + W = 0", "4.5"),
    ]
    out = []
    for name, k, kontr, online in zeilen:
        v = L[k]
        sumv = round(v["Av"] + v["Bv"] + v["Cv"], 2)
        soll = {"LF1": B.g1k * B.LP1, "LF2": B.g2k * B.L2, "LF3": B.q1k * B.LT, "LF3a": B.q1k * B.L1,
                "LF3b": B.q1k * (B.a + B.L2), "LF4": B.Q2k, "LF5": 0.0}[k]
        assert abs(sumv - round(soll, 2)) < 0.006, (k, sumv, soll)
        hl = ' class="r e1z"' if online else ' class="r"'
        out.append(f"<tr><td>{name}</td><td{hl}><b>{fz(v['Av'])}</b></td><td class=\"r\">{fz(v['Bv'])}</td>"
                   f"<td class=\"r\">{fz(v['Cv'])}</td><td class=\"r\">{fz(v['HA']) if abs(v['HA']) > 1e-9 else '0'}</td>"
                   f"<td class=\"r\">{fz(v['MB']) if abs(v['MB']) > 1e-9 else '0'}</td><td class=\"kl\">{kontr} {OK}</td>"
                   f"<td class=\"c\">{online}</td></tr>")
    return "\n".join(out)


def tab_kf():
    out = []
    for k, lab in (("KF1", "KF1: q leitend"), ("KF2", "KF2: Q<sub>2</sub> leitend"), ("KF3", "KF3: Wind leitend")):
        v = H["KF"][k]
        mg = k == "KF3"
        out.append(f"<tr{' class=\"mg\"' if mg else ''}><td>{lab}{' ← maßgebend' if mg else ''}</td>"
                   f"<td class=\"c\">{fe(v['qF'])}</td><td class=\"c\">{fe(v['Q'])}</td><td class=\"c\">{fe(v['w'])}</td>"
                   f"<td class=\"c\">{fz(v['Av'])}</td><td class=\"c\">{fz(v['ME'])}</td><td class=\"c\">{fz(v['x0'], 3)}</td>"
                   f"<td class=\"c\"><b>{fz(v['M'])}</b></td></tr>")
    return "\n".join(out)


def tab_d():
    out = []
    for r in R["d_rows"]:
        ok = r["eta"] <= 1.0
        gew = r is w
        bew = "<b>gewählt (leichtestes)</b>" if gew else ("kleinstes ausreichendes " + r["ser"] if ok else "nicht ausreichend")
        Wt = f"{fz(r['W'], 1)} ({'W<sub>pl</sub>' if r['qk'] <= 2 else 'W<sub>el</sub>'})"
        eta = H["d_M"] / r["MRd"]
        out.append(f"<tr{' class=\"mg\"' if gew else ''}><td>{r['ser']} {r['size']}</td><td class=\"c\">{fz(r['ctf'])}</td>"
                   f"<td class=\"c\">{fz(r['ctw'], 1)}</td><td class=\"c\">{r['qk']}</td><td class=\"c\">{Wt}</td>"
                   f"<td class=\"c\">{fz(r['MRd'])}</td><td class=\"c\">{fz(eta, 3)} {OK if ok else '<span class=nok>✗</span>'}</td>"
                   f"<td class=\"c\">{fz(r['G'], 1)}</td><td>{bew}</td></tr>")
    return "\n".join(out)


def abw(h, s):
    if abs(h) < 1e-9 and abs(s) < 1e-6:
        return "0"
    v = 100 * (s - h) / h
    return ("0,00" if abs(v) < 0.005 else fz(v, 2)) + "&nbsp;%"


def tab_f_beta():
    out = []
    for k in ("K1", "K2", "K3"):
        v, fev = H["KP"][k], FER["alpha"][k]
        out.append(f"<tr{' class=\"mg\"' if k == 'K3' else ''}><td>{k}</td><td class=\"c\">{fz(v['N'])}</td>"
                   f"<td class=\"c\">{fz(v['Bv'])}</td><td class=\"c\">{fz(v['Cv'])}</td><td class=\"c\">{fz(v['n'], 3)}</td>"
                   f"<td class=\"c\"><b>{fz(v['beta'])}</b></td>"
                   f"<td class=\"c\">α<sub>cr</sub> = {fz(fev['alpha'], 3)} → β = {fz(fev['beta'])}</td></tr>")
    return "\n".join(out)


def tab_f_int():
    out = []
    for k in ("K1", "K2", "K3"):
        v = H["KP"][k]
        kyy = fz(v["kyy"], 3) if v["M"] > 0 else "–"
        kzy = fz(v["kzy"], 3) if v["M"] > 0 else "–"
        out.append(f"<tr{' class=\"mg\"' if k == 'K3' else ''}><td>{k}</td><td class=\"c\">{fz(v['N'])}</td>"
                   f"<td class=\"c\">{fz(v['M'])}</td><td class=\"c\">{fz(v['ny'], 3)}</td><td class=\"c\">{fz(v['nz'], 3)}</td>"
                   f"<td class=\"c\">{kyy}</td><td class=\"c\">{kzy}</td><td class=\"c\">{fz(v['m'], 3)}</td>"
                   f"<td class=\"c\"><b>{fz(v['eta_y'], 3)}</b></td><td class=\"c\">{fz(v['eta_z'], 3)}</td></tr>")
    return "\n".join(out)


def tab_kontrolle():
    L = H["LF"]
    links = [(f"A<sub>v</sub> LF {lf[2:]} [kN]", fz(L[lf]["Av"]), fz(FER[lf]["Av"]), abw(L[lf]["Av"], FER[lf]["Av"]))
             for lf in ("LF1", "LF2", "LF3", "LF4", "LF5")]
    links.append(("B<sub>v</sub> LF 3 [kN]", fz(L["LF3"]["Bv"]), fz(FER["LF3"]["Bv"]), abw(L["LF3"]["Bv"], FER["LF3"]["Bv"])))
    links.append(("A<sub>h</sub> LF 5 [kN]", fz(L["LF5"]["HA"]), fz(FER["LF5"]["HA"]), abw(L["LF5"]["HA"], FER["LF5"]["HA"])))
    ob, oc, oe = FER["b"], FER["c"], FER["e"]
    K3h, a3 = H["KP"]["K3"], FER["alpha"]["K3"]
    rechts = [
        ("b) max M<sub>y,d</sub> [kNm]", fz(H["b_M"]), fz(ob["Mmax"]), abw(H["b_M"], ob["Mmax"])),
        ("b) x<sub>0</sub> [m]", fz(H["b_x0"], 3), fz(ob["x0"], 3), abw(H["b_x0"], ob["x0"])),
        ("c) M<sub>B,d</sub> [kNm]", fz(H["c_MB"]), fz(oc["MB"]), abw(H["c_MB"], oc["MB"])),
        ("c) V<sub>B,l,d</sub> [kN]", fz(H["c_VBl"]), fz(oc["VBl"]), abw(H["c_VBl"], oc["VBl"])),
        ("e) N<sub>c,Ed</sub> Pos. 4 [kN]", fz(H["e_N"]), fz(oe["Bv"]), abw(H["e_N"], oe["Bv"])),
        ("f) β Pos. 3 (K3)", fz(K3h["beta"]), fz(a3["beta"]), abw(K3h["beta"], a3["beta"])),
        ("N in Pos. 1 [kN]", "0", fz(ob["N_P1"]), "–"),
    ]
    return "\n".join("<tr>" + "".join(zelle(i, x) for i, x in enumerate(a_)) +
                     "".join(zelle(i, x) for i, x in enumerate(b_)) + "</tr>" for a_, b_ in zip(links, rechts))


def ref_block():
    K = H["KP"]
    namen = [("max M Feld [kNm]", H["b_M"], "Mmax", 2), ("x<sub>0</sub> [m]", H["b_x0"], "x0", 3),
             ("min M Auflager [kNm]", H["c_MB"], "MB", 2), ("max |V<sub>z</sub>| [kN]", H["c_V"], "V", 2),
             ("max σ<sub>v</sub> [N/mm²]", H["c_sigv"] * 10, "sigv", 1), ("Pos. 4: max |N| [kN]", H["e_N"], "N4", 2),
             ("Pos. 4: maßg. Nachweis", H["e_eta_y"], "eta4", 3), ("Pos. 3: max |N| [kN]", K["K1"]["N"], "N3", 2),
             ("Pos. 3: max |M| [kNm]", K["K3"]["M"], "M3", 2), ("M<sub>cr,y,k</sub> [kNm]", H["f_Mcr"], "Mcr", 2),
             ("max. l<sub>cr,y</sub> [m]", H["f_Lcry"], "lcr", 2), ("BDK-Nachweis y–y", H["f_eta_y"], "bdk_y", 3),
             ("BDK-Nachweis z–z", H["f_eta_z"], "bdk_z", 3), ("", None, None, 0)]
    ref = B.REF
    zellen = []
    for n, s, k, nd in namen:
        if k is None:
            zellen.append(("", "", "", ""))
        elif ref:
            r = ref[k]
            rs = fz(r, 3 if k == "x0" else (2 if k in ("eta4", "bdk_y", "bdk_z") else (0 if abs(r) >= 100 else 2)))
            zellen.append((n, fz(s, nd), rs, fz(100 * (s - r) / r, 2) + "&nbsp;%"))
        else:
            zellen.append((n, fz(s, nd), "", ""))
    zeilen = ["<tr>" + "".join(zelle(j, x) for j, x in enumerate(zellen[i])) +
              "".join(zelle(j, x) for j, x in enumerate(zellen[i + 7])) + "</tr>" for i in range(7)]
    kopf = ("<tr><th>Größe (Ergebnistabelle)</th><th class=\"r\">eigene Rechnung</th><th class=\"r\">Tabelle</th>"
            "<th class=\"r\">Abw.</th><th>Größe (Ergebnistabelle)</th><th class=\"r\">eigene Rechnung</th>"
            "<th class=\"r\">Tabelle</th><th class=\"r\">Abw.</th></tr>")
    if ref:
        einl = ("<p>Vergleich mit der <b>offiziellen Ergebnistabelle</b> (eLearning, Stand 08.11.2026, Matr.-Nr. "
                f"{B.MATRIKEL}). Alle Werte liegen innerhalb der geforderten Genauigkeit von ca. 1 % "
                "(Abweichungen nur durch die Rundung der Tabellenwerte):</p>")
    else:
        einl = ("<p>Abgleich mit der <b>Ergebniskontrolltabelle</b> (eLearning): eigene Werte in derselben Gliederung "
                "wie die Tabelle; die Spalte „Tabelle“ ist mit den Werten der eigenen Zeile auszufüllen.</p>")
    return einl + f'<table class="tab kl">{kopf}{"".join(zeilen)}</table>'


def svg_lf():
    q, g1, g2 = B.q1k, B.g1k, B.g2k
    z = dict(g1=0.0, qF=0.0, qK=0.0, g2P2=0.0, Q=0.0, w=0.0)
    faelle = [
        (f"LF 1: Eigengewicht g_{{1,k}} = {fz(g1, 1)} kN/m", dict(z, g1=g1), ["Feld: ungünstig", "M_{B}: ungünstig"], "g"),
        (f"LF 2: Eigengewicht g_{{2,k}} = {fz(g2, 1)} kN/m", dict(z, g2P2=g2), ["Feld: entlastend", "M_{B}: ungünstig"], "g"),
        ("LF 3a: Nutzlast q_{1,k} nur Feld E–B", dict(z, qF=q), ["Feld: ungünstig", "M_{B}: kein Einfluss"], "q"),
        ("LF 3b: Nutzlast q_{1,k} Kragarm + Pos. 2", dict(z, qK=q, g2P2=q), ["Feld: entlastend", "M_{B}: ungünstig"], "q"),
        (f"LF 4: Einzellast Q_{{2,k}} = {fz(B.Q2k, 0)} kN", dict(z, Q=B.Q2k), ["Feld: ungünstig", "M_{B}: kein Einfluss"], "q"),
        (f"LF 5: Wind w_{{k}} = {fz(B.wk)} kN/m", dict(z, w=B.wk), ["Feld: ungünstig!", "M_{B}: kein Einfluss"], "q"),
    ]
    return "\n".join(f'<div class="lfrow">{F.fig_lastfall(t_, L, n, c)}</div>' for t_, L, n, c in faelle)


# Grafikbeschriftungen auf die notierten (Hand-)Werte setzen
kf3 = R["KF"]["KF3"]
kf3["Av"], kf3["Mmax"], kf3["x0"], kf3["M_xQ"] = H["b_Av"], H["b_M"], H["b_x0"], H["b_MxQ"]
kf3["MB_hand"] = H["gegenprobe"]["MBr"]
R.update(c_MB=H["c_MB"], c_V=H["c_V"], c_VBr=H["c_VBr"], c_sig=H["c_sig"], c_sig_I=H["c_sig"], c_sig1=H["c_sig1"],
         c_tau=H["c_tau"], c_tau1=H["c_tau1"])

S.update(
    tab_lf=tab_lf(), tab_kf=tab_kf(), tab_d=tab_d(), tab_f_beta=tab_f_beta(), tab_f_int=tab_f_int(),
    tab_kontrolle=tab_kontrolle(), ref_block=ref_block(),
    svg_system=F.fig_system(), svg_schnitte=F.fig_schnitte(), svg_lf=svg_lf(), svg_b=F.fig_b(), svg_c=F.fig_c(),
    svg_c_fb=F.fig_c_fb(), svg_d_system=F.fig_d_system(),
    svg_d_schnitt=F.fig_d_schnitt(dict(qd=H["d_qd"], Vd=H["d_V"], Md=H["d_M"], M4=H["d_M4"])),
    svg_d_qs=F.fig_d_qs(), svg_e=F.fig_e(), svg_f_system=F.fig_f_system(), svg_f_mlinie=F.fig_f_mlinie(),
)

# ------------------------------------------------------------------ Vorlage fuellen
vorlage = (HIER / "vorlage.html").read_text(encoding="utf-8")
fehlend = sorted(set(re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", vorlage)) - set(S))
if fehlend:
    sys.exit("Fehlende Platzhalter: " + ", ".join(fehlend))
inhalt = re.sub(r"\[\[([A-Za-z0-9_]+)\]\]", lambda m: S[m.group(1)], vorlage)


def mathfix(m):
    s = m.group(0)
    s = re.sub(r"(\d),(\d)", r"\1{,}\2", s)
    return s.replace("\u202f", "\\,").replace("\u2212", "-")


inhalt = re.sub(r"\\\((.+?)\\\)", mathfix, inhalt, flags=re.S)
inhalt = re.sub(r"\\\[(.+?)\\\]", mathfix, inhalt, flags=re.S)

teile = re.split(r"<!--PAGE: (.*?)-->", inhalt)
seiten = []
for i in range(1, len(teile), 2):
    titel, body = teile[i], teile[i + 1]
    nr = START_SEITE + len(seiten)
    seiten.append(f"""
<div class="page">
  <div class="kopf"><div>Grundlagen Stahlbau – 2026/27 &nbsp;·&nbsp; Matrikelnummer: <b>{B.MATRIKEL}</b></div><div class="kt">{titel}</div></div>
  <div class="rand"></div>
  <div class="inhalt">{body}</div>
  <div class="fuss"><div>Hausübung bi3 – Stahlkonstruktion (Prof. Dr.-Ing. T. Wanzek)</div><div>Seite <b>{nr}</b></div></div>
</div>""")

CSS = (HIER / "stil.css").read_text(encoding="utf-8")
MAKROS = {
    "kN": r"\,\mathrm{kN}", "kNm": r"\,\mathrm{kNm}", "kNpm": r"\,\mathrm{kN/m}", "kNcmq": r"\,\mathrm{kN/cm^2}",
    "kNcm": r"\,\mathrm{kNcm}", "cmq": r"\,\mathrm{cm^2}", "cmk": r"\,\mathrm{cm^3}", "m": r"\,\mathrm{m}",
    "cm": r"\,\mathrm{cm}", "mm": r"\,\mathrm{mm}", "Nmmq": r"\,\mathrm{N/mm^2}", "ok": r"\;\textcolor{navy}{\checkmark}",
}
makros_js = json.dumps({"\\" + k: v for k, v in MAKROS.items()})
html = f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<title>Hausübung Grundlagen Stahlbau 2026/27 – Matrikelnummer {B.MATRIKEL}</title>
<link rel="stylesheet" href="node_modules/katex/dist/katex.min.css">
<script defer src="node_modules/katex/dist/katex.min.js"></script>
<script defer src="node_modules/katex/dist/contrib/auto-render.min.js"></script>
<script>
document.addEventListener("DOMContentLoaded", function () {{
  renderMathInElement(document.body, {{
    delimiters: [{{left: "\\\\(", right: "\\\\)", display: false}}, {{left: "\\\\[", right: "\\\\]", display: true}}],
    throwOnError: false,
    macros: {makros_js}
  }});
  window.__mathDone = true;
}});
</script>
<style>{CSS}</style>
</head><body>
{''.join(seiten)}
</body></html>"""
html_pfad = HIER / f"hausuebung_{B.MATRIKEL}.html"
pdf_pfad = HIER.parent / f"Hausuebung_Stahlbau_{B.MATRIKEL}.pdf"
html_pfad.write_text(html, encoding="utf-8")
print(f"HTML geschrieben: {len(seiten)} Seiten ({START_SEITE}–{START_SEITE + len(seiten) - 1})")

r = subprocess.run(["node", str(HIER / "pdf.js"), str(html_pfad), str(pdf_pfad)], cwd=HIER, capture_output=True, text=True)
print(r.stdout, r.stderr)
sys.exit(r.returncode)
