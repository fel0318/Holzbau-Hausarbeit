#!/usr/bin/env python3
"""Erzeugt die statische Berechnung (Abgabedokument):   python3 statik/build.py

  rechnung.py   Rechenkette: jede im Dokument notierte Zahl (Handrechnung mit Rundung, Kontrolle gegen exakt)
  skizzen.py    Skizzen als SVG (Beschriftungen aus der Rechenkette)
  vorlage.html  Text und Formeln (KaTeX), Platzhalter [[...]], Seitenwechsel <!--PAGE: Kapitel|Position-->
  stil.css      Seitenlayout A4
Ergebnis: statik/statische_berechnung.html und ../Hausarbeit_Holzbau_B3.pdf (Prüfungen in pdf.js).
KaTeX liegt in ../stahlbau/node_modules (einmalig: cd stahlbau && npm install)."""
import json
import re
import subprocess
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

import rechnung as RC  # noqa: E402
import skizzen  # noqa: E402

R, fz = RC.R, RC.fz
S = dict(RC.S)
KATEX = "../stahlbau/node_modules/katex/dist"
assert (HIER / KATEX / "katex.min.js").exists(), "KaTeX fehlt: cd stahlbau && npm install"

VERFASSER = "Felix ____________________"
MATRIKEL = "3909852"
PROJEKT = "B3 · WS 2026/27"

NAME = {"G": "Eigenlast G", "Q": "Nutzlast Q (Kat. A)", "S": "Schnee S", "W": "Wind W"}
SYM = {"G": "G", "Q": "Q", "S": "S", "W": "W"}


def kl(k):
    return RC.KLED[k]


def zelle(x, cls="c", tag="td", extra=""):
    return f'<{tag} class="{cls}"{extra}>{x}</{tag}>'


# =====================================================================================
# Tabellen
# =====================================================================================
def tab_lastzus():
    k = ('<tr><th class="l">Position / Bauteil</th><th class="l">Lastart</th><th>G<sub>k</sub></th>'
         '<th>Q<sub>k</sub></th><th>S<sub>k</sub></th><th>W<sub>k</sub></th><th>Einheit</th></tr>')
    z = [
        ('<td class="l"><b>Pos. 1</b> – Stütze 1</td>', "Normalkraft am Fuß (aus Dach + Eigenlast)",
         S["G1"], "–", S["S1"], S["W1"], "kN"),
        ('<td class="l" rowspan="2"><b>Pos. 2</b> – Unterzug</td>', "Streckenlast (Decke + Eigenlast)",
         S["g"], S["q"], "–", "–", "kN/m"),
        ("", "Einzellast in Feldmitte (aus Pos. 1)", S["G1"], "–", S["S1"], S["W1"], "kN"),
        ('<td class="l"><b>Pos. 3</b> – Stütze 2 (je Stütze)</td>', "Normalkraft am Fuß",
         S["G3"], S["VQk"], S["VSk"], S["VWk"], "kN"),
    ]
    zeilen = [f"<tr>{a}<td>{b}</td>" + "".join(zelle(x) for x in w) + "</tr>" for a, b, *w in z]
    zeilen.append('<tr class="zw"><td class="l" colspan="2">Klasse der Lasteinwirkungsdauer (KLED)</td>'
                  + "".join(zelle(kl(x)) for x in "GQSW") + "<td></td></tr>")
    return f'<table class="tab">{k}{"".join(zeilen)}</table>'


def tab_anteile(Ek, T, einh, sym="E"):
    """Bemessungsanteile: γ·E_k (Leiteinwirkung) und ψ0·γ·E_k (Begleiteinwirkung)."""
    k = (f'<tr><th class="l">Einwirkung</th><th>KLED</th><th>{sym}<sub>k</sub> [{einh}]</th><th>γ</th>'
         f'<th>γ · {sym}<sub>k</sub> [{einh}]<br><span class="grau">als Leiteinwirkung</span></th><th>ψ<sub>0</sub></th>'
         f'<th>ψ<sub>0</sub> · γ · {sym}<sub>k</sub> [{einh}]<br><span class="grau">als Begleiteinwirkung</span></th></tr>')
    z = []
    for e in Ek:
        g = RC.gG if e == "G" else RC.gQ
        z.append("<tr>" + zelle(NAME[e], "l") + zelle(kl(e)) + zelle(fz(Ek[e], 2)) + zelle(fz(g, 2)) +
                 zelle(f"<b>{fz(T[e], 2)}</b>") + zelle("–" if e == "G" else fz(RC.PSI0[e], 1)) +
                 zelle("–" if e == "G" else fz(T[e + "0"], 2)) + "</tr>")
    return f'<table class="tab">{k}{"".join(z)}</table>'


def tab_anteile_mv(EM, EV, TM, TV):
    k = ('<tr><th class="l" rowspan="2">Einwirkung</th><th rowspan="2">KLED</th><th rowspan="2">ψ<sub>0</sub></th>'
         '<th colspan="3">Biegemoment in Feldmitte [kNm]</th><th colspan="3">Querkraft am Auflager [kN]</th></tr>'
         '<tr><th>M<sub>k</sub></th><th>γ · M<sub>k</sub></th><th>ψ<sub>0</sub> · γ · M<sub>k</sub></th>'
         '<th>V<sub>k</sub></th><th>γ · V<sub>k</sub></th><th>ψ<sub>0</sub> · γ · V<sub>k</sub></th></tr>')
    z = []
    for e in EM:
        z.append("<tr>" + zelle(NAME[e], "l") + zelle(kl(e)) + zelle("–" if e == "G" else fz(RC.PSI0[e], 1)) +
                 zelle(fz(EM[e], 2)) + zelle(f"<b>{fz(TM[e], 2)}</b>") + zelle("–" if e == "G" else fz(TM[e + "0"], 2)) +
                 zelle(fz(EV[e], 2)) + zelle(f"<b>{fz(TV[e], 2)}</b>") + zelle("–" if e == "G" else fz(TV[e + "0"], 2)) +
                 "</tr>")
    return f'<table class="tab">{k}{"".join(z)}</table>'


def faktor(f):
    t = fz(f, 2)
    return t[:-1] if t.endswith("0") and not t.endswith(",00") else t


def tab_lk(zeilen, mg, sym, einh, Ek, titel=None):
    k = ""
    if titel:
        k += f'<tr><th class="l titel" colspan="6">{titel}</th></tr>'
    k += (f'<tr><th>LF</th><th class="l">Kombination</th><th>KLED<br><span class="grau">(kürzeste)</span></th>'
          f'<th>k<sub>mod</sub></th><th>{sym}<sub>d</sub> [{einh}]</th><th>{sym}<sub>d</sub> / k<sub>mod</sub></th></tr>')
    z = []
    for r in zeilen:
        ist = r["lf"] == mg["lf"]
        weg = " + ".join(f"{faktor(f)}·{fz(Ek[e], 2)}" for f, e in r["faktoren"])
        q = f"<b>{fz(r['quot'], 1)}</b> ← max" if ist else fz(r["quot"], 1)
        z.append(f'<tr{" class=mg" if ist else ""}>' + zelle(str(r["lf"])) + zelle(r["name"], "l") +
                 zelle(r["kled"]) + zelle(fz(r["kmod"], 1)) + zelle(f"{weg} = <b>{fz(r['Ed'], 2)}</b>", "r") +
                 zelle(q) + "</tr>")
    return f'<table class="tab lk">{k}{"".join(z)}</table>'


def tab_p2_mk():
    k = ('<tr><th class="l">Einwirkung</th><th>Moment in Feldmitte</th><th>M<sub>k</sub> [kNm]</th>'
         '<th>Querkraft am Auflager</th><th>V<sub>k</sub> [kN]</th></tr>')
    z = [
        ("Eigenlast G", f"{S['g']} · {S['l2_8']} + {S['G1']} · {S['l_4']}<br>= {S['Mg']} + {S['MG']}", S["MGk"],
         f"({S['g']} · 6,50 + {S['G1']}) / 2<br>= ({S['gL']} + {S['G1']}) / 2", S["VGk"]),
        ("Nutzlast Q", f"{S['q']} · {S['l2_8']}", S["MQk"], f"{S['q']} · {S['l_2']}", S["VQk"]),
        ("Schnee S", f"{S['S1']} · {S['l_4']}", S["MSk"], f"{S['S1']} / 2", S["VSk"]),
        ("Wind W", f"{S['W1']} · {S['l_4']}", S["MWk"], f"{S['W1']} / 2", S["VWk"]),
    ]
    zeilen = ["<tr>" + zelle(a, "l") + zelle(b) + zelle(f"<b>{c}</b>") + zelle(d) + zelle(f"<b>{e}</b>") + "</tr>"
              for a, b, c, d, e in z]
    return f'<table class="tab">{k}{"".join(zeilen)}</table>'


def tab_winst():
    W = RC.WINST
    k = ('<tr><th class="l" rowspan="2">Belastung</th><th rowspan="2">k<sub>w</sub></th><th rowspan="2">Last</th>'
         '<th rowspan="2">w = k<sub>w</sub> · Last<br>[mm]</th><th rowspan="2">ψ<sub>0</sub></th>'
         '<th colspan="3">w<sub>inst</sub> [mm] – Leiteinwirkung</th></tr>'
         '<tr><th class="mgk">Q (Nutzlast)</th><th>S (Schnee)</th><th>W (Wind)</th></tr>')
    z = [("Streckenlast ständig g<sub>k</sub>", S["kw_q"], S["g"] + " kN/m", S["w_g"], "–", [S["w_g"]] * 3),
         ("Einzellast ständig G<sub>k</sub>", S["kw_P"], S["G1"] + " kN", S["w_G"], "–", [S["w_G"]] * 3),
         ("Nutzlast q<sub>k</sub>", S["kw_q"], S["q"] + " kN/m", S["w_q"], "0,7", [fz(W[x]["Q"], 2) for x in "QSW"]),
         ("Schnee S<sub>k</sub>", S["kw_P"], S["S1"] + " kN", S["w_S"], "0,5", [fz(W[x]["S"], 2) for x in "QSW"]),
         ("Wind W<sub>k</sub>", S["kw_P"], S["W1"] + " kN", S["w_W"], "0,6", [fz(W[x]["W"], 2) for x in "QSW"])]
    zeilen = []
    for a, b, c, d, e, f in z:
        zeilen.append("<tr>" + zelle(a, "l") + zelle(b) + zelle(c) + zelle(d) + zelle(e) +
                      "".join(zelle(x, "c mgk" if i == 0 else "c") for i, x in enumerate(f)) + "</tr>")
    zeilen.append('<tr class="zw"><td class="l" colspan="5"><b>Σ w<sub>inst</sub></b></td>' +
                  "".join(zelle(f"<b>{fz(W[x]['sum'], 2)}</b>" + (" = max" if x == "Q" else ""),
                                "c mgk" if x == "Q" else "c") for x in "QSW") + "</tr>")
    return f'<table class="tab">{k}{"".join(zeilen)}</table>'


def tab_wqs():
    k = ('<tr><th class="l">Belastung</th><th>w [mm]</th><th>ψ<sub>2</sub></th><th>ψ<sub>2</sub> · w [mm]</th></tr>')
    z = [("Streckenlast ständig g<sub>k</sub>", S["w_g"], "–", S["w_g"]),
         ("Einzellast ständig G<sub>k</sub>", S["w_G"], "–", S["w_G"]),
         ("Nutzlast q<sub>k</sub>", S["w_q"], "0,3", S["w_qsQ"]),
         ("Schnee S<sub>k</sub>", S["w_S"], "0", "0"),
         ("Wind W<sub>k</sub>", S["w_W"], "0", "0")]
    zeilen = ["<tr>" + zelle(a, "l") + zelle(b) + zelle(c) + zelle(d) + "</tr>" for a, b, c, d in z]
    zeilen.append(f'<tr class="zw"><td class="l" colspan="3"><b>Σ w<sub>qs</sub></b></td><td class="c"><b>{S["w_qs"]}</b></td></tr>')
    return f'<table class="tab schmal">{k}{"".join(zeilen)}</table>'


def tab_fund():
    lf = next(z for z in RC.LK3 if z["lf"] == R["p3_NmaxF_lf"])
    k = ('<tr><th>G<sub>k</sub> [kN]</th><th>Q<sub>k</sub> [kN]</th><th>S<sub>k</sub> [kN]</th><th>W<sub>k</sub> [kN]</th>'
         f'<th>max N<sub>d</sub> [kN] (LF {lf["lf"]}: {lf["name"]})</th></tr>')
    z = (zelle(S["G3"]) + zelle(S["VQk"]) + zelle(S["VSk"]) + zelle(S["VWk"]) +
         zelle(" + ".join(fz(s, 2) for s in lf["summanden"]) + f" = <b>{S['p3_NmaxF']}</b>"))
    return f'<table class="tab">{k}<tr>{z}</tr></table>'


def tab_ergebnis():
    """Alle Nachweise je Position (schlichte Tabelle) und Satz zur größten Ausnutzung."""
    k = ('<tr><th>Pos.</th><th class="l">Bauteil</th><th class="l">Querschnitt</th>'
         '<th class="l">Nachweis</th><th>η</th></tr>')
    gruppen = [
        ("1", "Stütze 1", "KVH C24, 12/12 cm", [("Druck mit Knicken", "p1_eta")]),
        ("2", "Unterzug", "BSH GL24h, 20/68 cm", [
            ("Biegung", "p2_eta_m"), ("Schub", "p2_eta_v"), ("Kippen", "p2_eta_k"),
            ("Querdruck unter Stütze 1", "qd_a_eta"), ("Auflagerpressung auf Stütze 2", "qd_b_eta"),
            ("Durchbiegung w<sub>inst</sub> ≤ ℓ/300", "eta_w1"), ("Durchbiegung w<sub>fin</sub> ≤ ℓ/200", "eta_w2"),
            ("Durchbiegung w<sub>net,fin</sub> ≤ ℓ/300", "eta_w3")]),
        ("3", "Stütze 2 (2 Stück)", "KVH C24, 20/20 cm", [("Druck mit Knicken", "p3_eta")]),
    ]
    zeilen = []
    for pos, bt, qs, liste in gruppen:
        for i, (nw, key) in enumerate(liste):
            assert R[key] <= 1
            rs = f' rowspan="{len(liste)}"' if len(liste) > 1 else ""
            vorne = (zelle(pos, "c", extra=rs) + zelle(f"<b>{bt}</b>", "l", extra=rs) + zelle(qs, "l", extra=rs)
                     if i == 0 else "")
            zeilen.append("<tr>" + vorne + zelle(nw, "l") + zelle(S[key] + " ✓", "c nwr") + "</tr>")
    nw, key = max(((nw, key) for *_, liste in gruppen for nw, key in liste), key=lambda t: R[t[1]])
    return (f'<table class="tab zus">{k}{"".join(zeilen)}</table>'
            f'<p>Größte Ausnutzung: η = {S[key]} ({nw}) → alle Nachweise sind erfüllt.</p>')


lf7 = next(z for z in RC.LK2M if z["lf"] == 7)
S["p2_Md7"] = fz(lf7["Ed"], 2)
# Kontrolle der Bemessungsschnittgrößen über q_d und P_d (Abweichung nur aus Rundung)
S["p2_Md_k"] = fz(R["p2_qd"] * R["l2_8"] + R["p2_Pd"] * R["l_4"], 2)
S["p2_Vd_k"] = fz((R["p2_qd"] * RC.L + R["p2_Pd"]) / 2, 2)
assert abs(RC.rd(R["p2_qd"] * R["l2_8"] + R["p2_Pd"] * R["l_4"], 2) - R["p2_Md"]) <= RC.D("0.05")
assert abs(RC.rd((R["p2_qd"] * RC.L + R["p2_Pd"]) / 2, 2) - R["p2_Vd"]) <= RC.D("0.05")
S.update(
    tab_lastzus=tab_lastzus(),
    tab_p1_ant=tab_anteile({"G": R["G1"], "S": R["S1"], "W": R["W1"]}, RC.T1, "kN", "N"),
    tab_p1_lk=tab_lk(RC.LK1, RC.MG1, "N", "kN", RC.E1),
    tab_p2_mk=tab_p2_mk(),
    tab_p2_ant=tab_anteile_mv({"G": R["MGk"], "Q": R["MQk"], "S": R["MSk"], "W": R["MWk"]},
                              {"G": R["VGk"], "Q": R["VQk"], "S": R["VSk"], "W": R["VWk"]}, RC.TM, RC.TV),
    tab_p2_lk=(tab_lk(RC.LK2M, RC.MG2, "M", "kNm", RC.EM, "Biegemoment in Feldmitte (M<sub>k</sub> aus Tabelle oben)") +
               tab_lk(RC.LK2V, RC.MG2V, "V", "kN", RC.EV, "Querkraft am Auflager (V<sub>k</sub> aus Tabelle oben)")),
    tab_winst=tab_winst(), tab_wqs=tab_wqs(),
    tab_p3_ant=tab_anteile({"G": R["G3"], "Q": R["VQk"], "S": R["VSk"], "W": R["VWk"]}, RC.T3, "kN", "N"),
    tab_p3_lk=tab_lk(RC.LK3, RC.MG3, "N", "kN", RC.E3),
    tab_fund=tab_fund(), tab_ergebnis=tab_ergebnis(),
)
S.update(skizzen.alle())

# =====================================================================================
# Vorlage füllen
# =====================================================================================
vorlage = (HIER / "vorlage.html").read_text(encoding="utf-8")
fehlend = sorted(set(re.findall(r"\[\[([A-Za-z0-9_]+)\]\]", vorlage)) - set(S))
if fehlend:
    sys.exit("Fehlende Platzhalter: " + ", ".join(fehlend))
inhalt = re.sub(r"\[\[([A-Za-z0-9_]+)\]\]", lambda m: S[m.group(1)], vorlage)


def rechenzeile(m):
    """<z>Beschriftung :: Formel</z> → Zeile mit Beschriftung links und Formel rechts."""
    lbl, formel = (x.strip() for x in m.group(1).split("::", 1))
    rl = f'<div class="rl">{lbl}</div>' if lbl else ""
    return (f'<div class="rz">{rl}'
            f'<div class="rf">\\(\\displaystyle {formel}\\)</div></div>')


inhalt = re.sub(r"<z>(.+?)</z>", rechenzeile, inhalt, flags=re.S)


def mathfix(m):
    s = re.sub(r"(\d),(\d)", r"\1{,}\2", m.group(0))
    return s.replace("\u202f", "\\,").replace("\u2212", "-")


# geschützte Leerzeichen zwischen Zahl und Einheit bzw. Bezeichnung und Nummer (nicht in Formeln und Skizzen)
EINHEIT = r"(kN/m²|kN/m|kNm|kN|N/mm²|mm|cm²|cm|m³|m²|m|%|kg/m³)(?![\w/])"


def nbsp(teil):
    teil = re.sub(r"(\d) " + EINHEIT, lambda m: m.group(1) + "&nbsp;" + m.group(2), teil)
    teil = re.sub(r"(η|k<sub>crit</sub>) (=|≤) (\d)", r"\1&nbsp;\2&nbsp;\3", teil)
    return re.sub(r"\b(Pos\.|Kap\.|Stütze|Stützen|LF|Bild|Tabelle|Folie|NKL|GK|Kat\.) (\d)", r"\1&nbsp;\2", teil)


stuecke = re.split(r"(\\\(.+?\\\)|\\\[.+?\\\]|<svg.+?</svg>)", inhalt, flags=re.S)
inhalt = "".join(s if i % 2 else nbsp(s) for i, s in enumerate(stuecke))
inhalt = re.sub(r"\\\((.+?)\\\)", mathfix, inhalt, flags=re.S)
inhalt = re.sub(r"\\\[(.+?)\\\]", mathfix, inhalt, flags=re.S)

nr_bild = iter(range(1, 100))
inhalt = re.sub(r"<b>Bild #:</b>", lambda m: f"<b>Bild {next(nr_bild)}:</b>", inhalt)

teile = re.split(r"<!--PAGE: (.*?)-->", inhalt)
assert teile[0].strip() == ""
seiten = [(teile[i], teile[i + 1]) for i in range(1, len(teile), 2)]
ERSTE = 2                                   # Seite 1 = Inhaltsverzeichnis, Deckblatt ohne Nummer
N_GES = ERSTE + len(seiten) - 1

POS = {"Pos. 1": "Pos. 1 – Stütze 1 (KVH C24, 12/12)", "Pos. 2": "Pos. 2 – Unterzug (BSH GL24h, 20/68)",
       "Pos. 3": "Pos. 3 – Stütze 2 (KVH C24, 20/20)"}


def kopf(kapitel, position, nr):
    return (f'<div class="kopf"><div class="k1"><b>Statische Berechnung</b><br>Semesteraufgabe B3 – Holzhaus<br>'
            f'Unterzug mit Stützen (Pos. 1–3)</div>'
            f'<div class="k2"><span class="lbl">Kapitel:</span>{kapitel}<br><span class="lbl">Position:</span>'
            f'{POS.get(position, position)}<br><span class="lbl">Verfasser:</span>Felix ________ ({MATRIKEL})</div>'
            f'<div class="k3">Projekt-Nr.<br>{PROJEKT}<br>Seite <b>{nr}</b></div></div>')


FUSS = ('<div class="fuss"><div>TH Nürnberg Georg Simon Ohm · Studiengang Bauingenieurwesen · Vorlesung Holzbau '
        '(Prof. Dr.-Ing. J. Schmidt)</div><div>Wintersemester 2026/27</div></div>')


def seite(kapitel, position, nr, body, cls=""):
    return (f'<div class="page{cls}">{kopf(kapitel, position, nr)}<div class="inhalt">{body}</div>{FUSS}</div>')


# Inhaltsverzeichnis aus den Überschriften
ivz = []
for i, (_, body) in enumerate(seiten):
    nr = ERSTE + i
    for tag, txt in re.findall(r"<(h2|h3)[^>]*>(.*?)</\1>", body, flags=re.S):
        m = re.match(r"(\d+(?:\.\d+)?)&nbsp;&nbsp;(.*)", txt.strip(), flags=re.S)
        assert m, txt
        num, titel = m.groups()
        titel = re.sub(r"<[^>]+>", "", titel)
        ivz.append((tag, num, titel, nr))
zeilen = []
for tag, num, titel, nr in ivz:
    cls = "e1" if tag == "h2" else "e2"
    zeilen.append(f'<tr class="{cls}"><td class="t"><div class="zl"><span class="n">{num}</span><span>{titel}</span>'
                  f'<span class="pt"></span></div></td><td class="s">{nr}</td></tr>')
zeilen.append('<tr class="e1"><td class="t"><div class="zl"><span class="n">Anl.</span><span>Zeichnung Blatt 1 (A3, M 1:50 / 1:100): '
              'Längsschnitt a–a, Seitenansicht, Draufsicht</span><span class="pt"></span></div></td><td class="s">A3</td></tr>')
ivz_body = f'<h2>Inhaltsverzeichnis</h2><table class="ivz">{"".join(zeilen)}</table>'

DECKBLATT = f"""
<div class="page deck"><div class="db">
  <div class="db-kopf">
    <div><span class="lbl">Tragwerksplaner:</span><br><b>{VERFASSER}</b><br>Matrikel-Nr. {MATRIKEL}<br>
      Studiengang Bauingenieurwesen<br>Technische Hochschule Nürnberg Georg Simon Ohm</div>
    <div style="text-align:right"><span class="lbl">Lehrveranstaltung:</span><br><b>Vorlesung Holzbau</b><br>
      Prof. Dr.-Ing. Jonas Schmidt<br>Wintersemester 2026/27</div>
  </div>
  <div class="db-titel">
    <div class="t1">STATISCHE BERECHNUNG</div>
    <div class="t2">Projekt-Nr. {PROJEKT}</div>
    <div class="t3">Semesteraufgabe B3 – Konstruktion im Holzbau: Aufgabe 1 – Holzhaus</div>
  </div>
  <div class="db-info"><table>
    <tr><td>Bauvorhaben:</td><td>Holzhaus – Unterzug mit Stützen (Decke über Erdgeschoss)<br>
      <span class="grau">Pos. 1 Stütze 1 · Pos. 2 Unterzug · Pos. 3 Stützen 2</span></td></tr>
    <tr><td>Auftraggeber:</td><td>TH Nürnberg, Vorlesung Holzbau – Prof. Dr.-Ing. Jonas Schmidt</td></tr>
    <tr><td>Bauherr:</td><td>Privat (Semesteraufgabe B3)</td></tr>
    <tr><td>Architekt / Planverfasser:</td><td>Vorgaben des Architekten laut Aufgabenstellung B3</td></tr>
  </table></div>
  <div class="db-umfang">
    Die statische Berechnung umfasst folgende Seiten:<br>
    Statische Berechnung: <b>{N_GES} Seiten</b> zzgl. Deckblatt (Seite 1 Inhaltsverzeichnis, Seiten {ERSTE}–{N_GES} Berechnung)<br>
    Anlage: Zeichnung Blatt 1 (Format A3, M 1:50 / 1:100) – Längsschnitt a–a, Seitenansicht und Draufsicht
  </div>
  <div class="db-ort">aufgestellt Nürnberg, den ____________________</div>
  <div class="db-unterschrift">
    <div><div class="linie">{VERFASSER}<br><span class="grau">Unterschrift Verfasser (Tragwerksplaner)</span></div></div>
    <div><div class="linie">&nbsp;<br><span class="grau">Gesehen</span></div></div>
  </div>
</div></div>"""

html_seiten = [DECKBLATT, seite("Inhaltsverzeichnis", "–", 1, ivz_body)]
for i, (titel, body) in enumerate(seiten):
    kapitel, _, position = titel.replace("&nbsp;", " ").partition("|")
    html_seiten.append(seite(kapitel.strip(), position.strip() or "–", ERSTE + i, body))

MAKROS = {
    # Einheiten
    "kN": r"\,\mathrm{kN}", "kNm": r"\,\mathrm{kNm}", "kNpm": r"\,\mathrm{kN/m}", "kNqm": r"\,\mathrm{kN/m^2}",
    "Nmmq": r"\,\mathrm{N/mm^2}", "m": r"\,\mathrm{m}", "cm": r"\,\mathrm{cm}", "mm": r"\,\mathrm{mm}",
    "cmq": r"\,\mathrm{cm^2}", "cmk": r"\,\mathrm{cm^3}", "cmv": r"\,\mathrm{cm^4}",
    # Beiwerte
    "gG": r"\gamma_{\mathrm{G}}", "gQ": r"\gamma_{\mathrm{Q}}", "gM": r"\gamma_{\mathrm{M}}",
    "kmod": r"k_{\mathrm{mod}}", "kdef": r"k_{\mathrm{def}}", "kc": r"k_{\mathrm{c}}", "kcrit": r"k_{\mathrm{crit}}",
    "kh": r"k_{\mathrm{h}}", "kcr": r"k_{\mathrm{cr}}", "kcn": r"k_{\mathrm{c,90}}",
    # Festigkeiten, Spannungen
    "fcd": r"f_{\mathrm{c,0,d}}", "fck": r"f_{\mathrm{c,0,k}}", "fmd": r"f_{\mathrm{m,d}}", "fmk": r"f_{\mathrm{m,k}}",
    "fvd": r"f_{\mathrm{v,d}}", "fvk": r"f_{\mathrm{v,k}}", "fcnd": r"f_{\mathrm{c,90,d}}",
    "sigcd": r"\sigma_{\mathrm{c,0,d}}", "sigmd": r"\sigma_{\mathrm{m,d}}", "sigcnd": r"\sigma_{\mathrm{c,90,d}}",
    "taud": r"\tau_{\mathrm{d}}",
    # Schnittgrößen, Geometrie, Verformungen
    "Nd": r"N_{\mathrm{d}}", "Md": r"M_{\mathrm{d}}", "Vd": r"V_{\mathrm{d}}", "Fd": r"F_{\mathrm{c,90,d}}",
    "Aef": r"A_{\mathrm{ef}}", "lef": r"\ell_{\mathrm{ef}}",
    "winst": r"w_{\mathrm{inst}}", "wqs": r"w_{\mathrm{qs}}", "wcreep": r"w_{\mathrm{creep}}",
}
makros_js = json.dumps({"\\" + k: v for k, v in MAKROS.items()})
CSS = (HIER / "stil.css").read_text(encoding="utf-8")
def dokument(titel, seiten_html):
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8">
<title>{titel}</title>
<link rel="stylesheet" href="{KATEX}/katex.min.css">
<script defer src="{KATEX}/katex.min.js"></script>
<script defer src="{KATEX}/contrib/auto-render.min.js"></script>
<script>
document.addEventListener("DOMContentLoaded", function () {{
  renderMathInElement(document.body, {{
    delimiters: [{{left: "\\\\(", right: "\\\\)", display: false}}, {{left: "\\\\[", right: "\\\\]", display: true}}],
    throwOnError: false, strict: "ignore",
    macros: {makros_js}
  }});
  window.__mathDone = true;
}});
</script>
<style>{CSS}</style>
</head><body>
{''.join(seiten_html)}
</body></html>"""


html = dokument(f"Statische Berechnung – Semesteraufgabe B3 Holzbau (Matr.-Nr. {MATRIKEL})", html_seiten)
# =====================================================================================
# Abgabemappe zur Handrechnung (Seite 1 Grundlagen, Seiten 2–9 von Hand, Seite 10 Zusammenfassung):
# Deckblatt + Inhaltsverzeichnis ohne Seitenzahl und die beiden gedruckten Seiten mit passender Nummer
# =====================================================================================
HAND_IVZ = [   # (Nr., Titel, Seiten, Ebene) – Seiten wie in der Handrechnung
    ("1", "Grundlagen", "1", 1),
    ("1.1", "Aufgabe und statisches System", "1", 2),
    ("1.2", "Annahmen", "1", 2),
    ("1.3", "Baustoffe und Beiwerte", "1", 2),
    ("2", "Lastannahmen", "2", 1),
    ("3", "Pos. 1 – Stütze 1 (KVH C24, 12/12 cm)", "2–3", 1),
    ("4", "Pos. 2 – Unterzug (BSH GL24h, 20/68 cm)", "3–7", 1),
    ("4.1", "Schnittgrößen und Lastfallkombinationen", "3–4", 2),
    ("4.2", "Querschnitt", "5", 2),
    ("4.3", "Biegung, Schub und Kippen", "5", 2),
    ("4.4", "Querdruck", "6", 2),
    ("4.5", "Durchbiegung", "7", 2),
    ("5", "Pos. 3 – Stütze 2 (KVH C24, 20/20 cm, 2 Stück)", "8–9", 1),
    ("6", "Zusammenfassung und Hinweise für den Architekten", "10", 1),
    ("Anl.", "Zeichnung B3-01 (A3): Längsschnitt a–a, Seitenansicht, Draufsicht", "A3", 1),
]
HAND_DRUCK = {"Grundlagen": 1, "Zusammenfassung": 10}        # gedruckte Seiten -> Seitennummer der Mappe
assert [t for n, t, _, _ in HAND_IVZ if n.startswith("1.")] == [t for tag, n, t, _ in ivz if n.startswith("1.")]
assert [t for n, t, _, _ in HAND_IVZ if n.startswith("4.")][1:] == [t for tag, n, t, _ in ivz if n.startswith("4.")][1:]

hz = ['<tr class="kz"><td></td><td class="s">Seite</td></tr>']
for num, titel, nr, ebene in HAND_IVZ:
    hz.append(f'<tr class="e{ebene}"><td class="t"><div class="zl"><span class="n">{num}</span><span>{titel}</span>'
              f'<span class="pt"></span></div></td><td class="s">{nr}</td></tr>')
IVZ_HAND = (f'<div class="page"><div class="inhalt ohnekopf"><h2>Inhaltsverzeichnis</h2>'
            f'<table class="ivz hand">{"".join(hz)}</table></div></div>')

DECKBLATT_HAND = f"""
<div class="page"><div class="db dbh">
  <div class="dbh-kopf">
    <div><b>Technische Hochschule Nürnberg Georg Simon Ohm</b><br>Studiengang Bauingenieurwesen</div>
    <div style="text-align:right"><b>Vorlesung Holzbau</b><br>Prof. Dr.-Ing. Jonas Schmidt<br>Wintersemester 2026/27</div>
  </div>
  <div class="dbh-titel">
    <div class="o">Hausarbeit Holzbau · Semesteraufgabe B3</div>
    <div class="t1">Statische Berechnung</div>
    <div class="t2">Holzhaus – Unterzug mit Stützen</div>
    <div class="strich"></div>
  </div>
  <div class="dbh-bild">{S["sk_deckblatt"]}</div>
  <table class="dbh-info">
    <tr><td>Verfasser:</td><td>{VERFASSER}</td></tr>
    <tr><td>Matrikel-Nr.:</td><td>{MATRIKEL}</td></tr>
    <tr><td>Lehrveranstaltung:</td><td>Holzbau – Prof. Dr.-Ing. Jonas Schmidt</td></tr>
    <tr><td>Semester:</td><td>Wintersemester 2026/27</td></tr>
    <tr><td>Abgabedatum:</td><td>____________________</td></tr>
  </table>
  <div class="dbh-fuss">Inhalt: Statische Berechnung (Pos. 1 bis 3) · Anlage: Zeichnung B3-01 (A3)</div>
</div></div>"""

druck_seiten = []
for wort, nr in HAND_DRUCK.items():
    (titel, body), = [(t, b) for t, b in seiten if wort in t]
    kapitel, _, position = titel.replace("&nbsp;", " ").partition("|")
    druck_seiten.append(seite(kapitel.strip(), position.strip() or "–", nr, body))

ABGABE = [  # (HTML-Datei, PDF, Titel, Seiten)
    ("abgabe_deckblatt.html", "Holzbau_B3_Deckblatt_Inhaltsverzeichnis.pdf",
     "Deckblatt und Inhaltsverzeichnis – Semesteraufgabe B3 Holzbau", [DECKBLATT_HAND, IVZ_HAND]),
    ("abgabe_seiten_1_und_10.html", "Holzbau_B3_Seiten_1_und_10.pdf",
     "Grundlagen (Seite 1) und Zusammenfassung (Seite 10) – Semesteraufgabe B3 Holzbau", druck_seiten),
]
for datei, _, titel, teile_html in ABGABE:
    (HIER / datei).write_text(dokument(titel, teile_html), encoding="utf-8")

html_pfad = HIER / "statische_berechnung.html"
pdf_pfad = HIER.parent / "Hausarbeit_Holzbau_B3.pdf"
html_pfad.write_text(html, encoding="utf-8")
print(f"HTML geschrieben: Deckblatt + {N_GES} Seiten, {next(nr_bild) - 1} Bilder")

if "--nur-html" not in sys.argv:
    fehler = 0
    for h, p in [(html_pfad, pdf_pfad)] + [(HIER / d, HIER.parent / pdf) for d, pdf, _, _ in ABGABE]:
        r = subprocess.run(["node", str(HIER / "pdf.js"), str(h), str(p)], cwd=HIER, capture_output=True, text=True)
        print(r.stdout, r.stderr)
        fehler |= r.returncode
    sys.exit(fehler)
