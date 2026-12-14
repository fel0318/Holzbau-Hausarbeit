#!/usr/bin/env python3
"""Zeichnung Semesteraufgabe B3 Holzbau – ein Blatt A3 quer (420 x 297 mm), Vorlage fuer die Handzeichnung.

Inhalt: Laengsschnitt a-a M 1:50, Querschnitt b-b und Draufsicht M 1:100 (Deckenbalken von Wand zu Wand) (Anordnung nach Projektionsmethode 1)
mit Achsen, Bemassung (DIN 1356), Hoehenkoten, Positionen, Bauteilliste und
Plankopf. Alle Masse werden aus der Geometrie unten erzeugt (Werte wie Statik).

Aufruf:  python3 zeichnung_a3.py   ->  zeichnung_a3(.svg/.html) und zeichnung_a3_papiermasse(.svg/.html)
         node pdf_a3.js            ->  ../Zeichnung_Holzbau_B3_A3.pdf und ../Zeichnung_Holzbau_B3_A3_Papiermasse.pdf
                                       (Papiermasse: zusaetzlich Laenge auf dem Papier in cm, blau; mit Beschriftungspruefung)
"""
import math
import re
from pathlib import Path

HIER = Path(__file__).resolve().parent
BW, BH = 420.0, 297.0                 # Blatt A3 quer [mm]
S = 20.0                              # M 1:50 -> 1 m = 20 mm auf dem Papier
BLAU = "#1d3f73"                      # Papiermasse (Hilfsversion)
FONT = "DejaVu Sans, Liberation Sans, Arial, sans-serif"

# Linienbreiten [mm] (Liniengruppe 0,5 nach DIN 1356 / ISO 128)
LW_RAHMEN, LW_BT, LW_VD, LW_D, LW_TICK, LW_ST = 0.7, 0.5, 0.35, 0.18, 0.35, 0.6
STRICH, STRICHPUNKT = "0.9 0.6", "9 1.1 0.6 1.1"

# ------------------------------------------------------------------ Geometrie [m] (wie Statik)
L = 6.50                        # Stuetzweite Unterzug = Achsmass der Stuetzen 2
B2, B1, BU = 0.20, 0.12, 0.20   # Stuetze 2, Stuetze 1, Unterzugbreite
HU = 0.68                       # Unterzughoehe
H2, H1 = 2.60, 4.00             # Stuetzenhoehen
UE = 0.05                       # Ueberstand Unterzug ueber Aussenkante Stuetze 2 (erf. >= 3 cm)
XA, XE = -(B2 / 2 + UE), L + B2 / 2 + UE           # Unterzugenden
LU = XE - XA                                         # Unterzuglaenge 6,80 m
Z_UK, Z_OK, Z_TOP = H2, H2 + HU, H2 + HU + H1       # +2,60 / +3,28 / +7,28
E_DB, B_DB, H_DB = 0.625, 0.10, 0.20                # Deckenbalken (nur angedeutet)
X_DB = sorted([L / 2 - (E_DB / 2 + k * E_DB) for k in range(5)] + [L / 2 + (E_DB / 2 + k * E_DB) for k in range(5)])
assert abs(LU - 6.80) < 1e-9
assert all(XA < x - B_DB / 2 and x + B_DB / 2 < XE for x in X_DB)
assert X_DB[4] + B_DB / 2 < L / 2 - B1 / 2 and L / 2 + B1 / 2 < X_DB[5] - B_DB / 2   # Stuetze 1 zwischen 2 Balken

# ------------------------------------------------------------------ Lage der Ansichten auf dem Blatt [mm]
XV0, YG = 62.0, 172.0           # Vorderansicht: Achse 1 / +-0,00
YA = 233.0                      # Draufsicht: Achse A
PK = (210.0, 245.0, 410.0, 287.0)   # Plankopf 200 x 42 mm (von Falzmarke bis Rahmen)
X_FALZ = 210.0                  # Falzmarke A3 -> A4 (Plankopf bleibt vorne)


def X(x):
    return XV0 + S * x


def Z(z):
    return YG - S * z


def Y(y):                       # Draufsicht: Vorderseite (Blickrichtung V) unten
    return YA - S * y


SUP = {1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹"}


def bmass(m):
    """Masszahl nach DIN 1356: ab 1 m in m (3,25), darunter in cm (68); mm hochgestellt (62⁵)."""
    mm = int(round(m * 1000))
    s = f"{mm // 1000},{(mm % 1000) // 10:02d}" if mm >= 1000 else str(mm // 10)
    return s + SUP.get(mm % 10, "")


assert [bmass(v) for v in (6.8, 3.25, 0.68, 0.625, 0.15, 7.28)] == ["6,80", "3,25", "68", "62⁵", "15", "7,28"]


def pmass(m, s):
    """Laenge auf dem Papier in cm (s = mm je m: 20 fuer M 1:50, 10 fuer M 1:100)."""
    t = f"{m * s / 10:.3f}".rstrip("0").rstrip(".")
    return t.replace(".", ",")


assert [pmass(6.8, 20), pmass(3.25, 20), pmass(0.68, 20), pmass(0.625, 10), pmass(4.0, 20)] == ["13,6", "6,5", "1,36", "0,625", "8"]


def komma(v, n):
    return f"{v:.{n}f}".replace(".", ",")


def markup(t):
    """Text escapen; _{..} tiefgestellt, ^{..} hochgestellt."""
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"_\{([^}]*)\}", r'<tspan baseline-shift="sub" font-size="72%">\1</tspan>', t)
    return re.sub(r"\^\{([^}]*)\}", r'<tspan baseline-shift="super" font-size="72%">\1</tspan>', t)


class Blatt:
    def __init__(self, papier=False):
        self.el = []
        self.papier = papier            # True: Papiermasse in cm (blau) zusaetzlich an jeder Masskette

    # ---------------------------------------------------------- Grundelemente
    def line(self, x1, y1, x2, y2, w=LW_D, dash=None, c="#000", offset=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        d += f' stroke-dashoffset="{offset}"' if offset is not None else ""
        self.el.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" '
                       f'stroke-width="{w}"{d}/>')

    def poly(self, pts, w=LW_D, fill="none", close=False, dash=None):
        p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.el.append(f'<{tag} points="{p}" fill="{fill}" stroke="#000" stroke-width="{w}" '
                       f'stroke-linejoin="miter"{d}/>')

    def rect(self, x1, y1, x2, y2, w=LW_BT, fill="none", dash=None):
        xa, xb, ya, yb = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
        self.poly([(xa, ya), (xb, ya), (xb, yb), (xa, yb)], w, fill, True, dash)

    def circle(self, x, y, r, w=LW_D, fill="none"):
        self.el.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{fill}" stroke="#000" stroke-width="{w}"/>')

    def text(self, x, y, t, size=2.5, anchor="start", weight="normal", rot=None, c=None):
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot is not None else ""
        st = f' style="fill:{c}"' if c else ""
        self.el.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}" '
                       f'font-weight="{weight}"{tr}{st}>{markup(t)}</text>')

    def holz(self, x1, y1, x2, y2, w=LW_D):
        """Holzquerschnitt (Hirnholz-/Bruchflaeche) mit Diagonalkreuz."""
        self.rect(x1, y1, x2, y2, w)
        self.line(x1, y1, x2, y2, LW_D)
        self.line(x1, y2, x2, y1, LW_D)

    # ---------------------------------------------------------- Bemassung (Bauzeichnung: Schraegstrich)
    def tick(self, x, y):
        self.line(x - 0.9, y + 0.9, x + 0.9, y - 0.9, LW_TICK)

    def dim_h(self, xs, y, labels, hilf=None, size=2.5, aussen=None, versatz=None, papier=None, psize=None):
        """Waagerechte Masskette; hilf: [(x, y_von)] Masshilfslinien; aussen: {i: 'l'/'r'}; versatz: {i: dx}."""
        self.line(xs[0] - 1.6, y, xs[-1] + 1.6, y, LW_D)
        for x in xs:
            self.tick(x, y)
        for x, yo in (hilf or []):
            unten = yo > y
            self.line(x, yo + (-1.0 if unten else 1.0), x, y + (-1.6 if unten else 1.6), LW_D)
        aussen, versatz = aussen or {}, versatz or {}
        for i, lab in enumerate(labels):
            if aussen.get(i) == "l":
                self.text(xs[i] - 1.8, y - 0.8, lab, size, "end")
            elif aussen.get(i) == "r":
                self.text(xs[i + 1] + 1.8, y - 0.8, lab, size, "start")
            else:
                self.text(0.5 * (xs[i] + xs[i + 1]) + versatz.get(i, 0.0), y - 0.8, lab, size, "middle")
        if self.papier and papier:                     # Papiermass blau unter der Masslinie
            ps = psize or size
            yp = y + 0.85 * ps + 0.5
            for i, lab in enumerate(papier):
                if aussen.get(i) == "l":
                    self.text(xs[i] - 1.8, yp, lab, ps, "end", c=BLAU)
                elif aussen.get(i) == "r":
                    self.text(xs[i + 1] + 1.8, yp, lab, ps, "start", c=BLAU)
                else:
                    self.text(0.5 * (xs[i] + xs[i + 1]) + versatz.get(i, 0.0), yp, lab, ps, "middle", c=BLAU)

    def dim_v(self, ys, x, labels, hilf=None, size=2.5, papier=None, oben=()):
        """Senkrechte Masskette (von rechts lesbar, Masszahl links der Masslinie); hilf: [(x_von, y)]."""
        self.line(x, ys[0] + 1.6, x, ys[-1] - 1.6, LW_D)
        for y in ys:
            self.tick(x, y)
        for xo, y in (hilf or []):
            self.line(xo + 1.0, y, x + 1.6, y, LW_D)
        # oben: Segmente, deren Masszahl ueber den letzten Masspunkt gesetzt wird (zu kurz)
        pos = [(ys[i + 1] - 1.8, "start") if i in oben else (0.5 * (ys[i] + ys[i + 1]), "middle")
               for i in range(len(labels))]
        for (yy, anc), lab in zip(pos, labels):
            self.text(x - 0.8, yy, lab, size, anc, rot=-90)
        if self.papier and papier:                     # Papiermass blau rechts der Masslinie
            for (yy, anc), lab in zip(pos, papier):
                self.text(x + 0.85 * size + 0.5, yy, lab, size, anc, rot=-90, c=BLAU)

    def quermass(self, x1, x2, y, lab, size=2.5, papier=None):
        """Mass quer durch ein schmales Bauteil, Masszahl rechts daneben."""
        self.line(x1 - 1.6, y, x2 + 4.0, y, LW_D)
        self.tick(x1, y)
        self.tick(x2, y)
        self.text(x2 + 4.6, y + 0.9, lab, size, "start")
        if self.papier and papier:
            self.text(x2 + 4.6, y + 0.9 + size + 0.6, papier, size, "start", c=BLAU)

    # ---------------------------------------------------------- Symbole
    def kote(self, xs, y, txt, art="OK", von=None, bis=None):
        """Hoehenkote Rohbau (Dreieck gefuellt). OK: Dreieck ueber der Linie, UK: darunter."""
        self.line(von if von is not None else xs - 4.0, y, bis if bis is not None else xs + 26, y, LW_D)
        h, b = 2.0, 1.25
        if art == "OK":
            self.poly([(xs, y), (xs - b, y - h), (xs + b, y - h)], 0.1, "#000", True)
            self.text(xs + 2.2, y - 0.8, txt, 2.5)
        else:
            self.poly([(xs, y), (xs - b, y + h), (xs + b, y + h)], 0.1, "#000", True)
            self.text(xs + 2.2, y + 3.1, txt, 2.5)

    def achse(self, x1, y1, x2, y2, luecken=()):
        """Achslinie (Strich-Punkt); luecken: Abschnitte (von, bis) laengs der Linie, die fuer Text frei bleiben."""
        senkrecht = abs(x2 - x1) < 1e-9
        a, e = (y1, y2) if senkrecht else (x1, x2)
        stuecke, p = [], a
        for l1, l2 in sorted(luecken):
            stuecke.append((p, l1))
            p = l2
        stuecke.append((p, e))
        for s1, s2 in stuecke:
            if s2 - s1 > 0.3:
                if senkrecht:
                    self.line(x1, s1, x1, s2, LW_D, STRICHPUNKT)
                else:
                    self.line(s1, y1, s2, y1, LW_D, STRICHPUNKT)

    def schnittsymbol(self, x, y, lab, seite, lg=7.0, size=3.5):
        """Schnittkennzeichnung (DIN 1356): Blickrichtungspfeil senkrecht zur Schnittlinie, Kennbuchstabe daneben."""
        self.pfeil(x, y, x, y - lg, LW_RAHMEN, 3.2)
        if seite == "l":
            self.text(x - 1.6, y - 2.4, lab, size, "end", "bold")
        else:
            self.text(x + 1.6, y - 2.4, lab, size, "start", "bold")

    def achskreis(self, x, y, lab, r=3.2, size=3.5):
        self.circle(x, y, r, LW_D, "#fff")
        self.text(x, y + 0.36 * size, lab, size, "middle")

    def pfeil(self, x1, y1, x2, y2, w=0.35, kopf=2.6):
        lg = math.hypot(x2 - x1, y2 - y1)
        ux, uy = (x2 - x1) / lg, (y2 - y1) / lg
        bx, by = x2 - ux * kopf, y2 - uy * kopf
        self.line(x1, y1, bx, by, w)
        px, py = -uy * kopf * 0.35, ux * kopf * 0.35
        self.poly([(x2, y2), (bx + px, by + py), (bx - px, by - py)], 0.1, "#000", True)

    def hinweis(self, pts, zeilen, size=2.3, anchor="start", fett_erste=False, dz=3.1):
        """Hinweislinie mit Punkt am Bauteil; pts: [(x,y) am Bauteil, ..., (x,y) Textanschluss]."""
        x0, y0 = pts[0]
        self.circle(x0, y0, 0.45, 0.1, "#000")
        self.poly(pts, LW_D)
        xt, yt = pts[-1]
        dx = 0.8 if anchor == "start" else -0.8
        for i, z in enumerate(zeilen):
            fett = fett_erste and i == 0
            self.text(xt + dx, yt + 0.9 + i * dz, z, size + (0.2 if fett else 0.0), anchor, "bold" if fett else "normal")

    def boden(self, x1, x2, y):
        self.line(x1, y, x2, y, LW_VD)
        x = x1 + 1.0
        while x < x2:
            self.line(x, y + 0.2, x - 2.0, y + 2.4, LW_D)
            x += 2.0

    def winkel_l(self, x, y, sx, sy, a=2.0):
        """Stahlwinkel (L): Ecke (x,y), Schenkel in Richtung sx (waagerecht) und sy (senkrecht)."""
        self.poly([(x, y + sy * a), (x, y), (x + sx * a, y)], LW_ST)

    def titel(self, x, y, haupt, unter, breite):
        self.text(x, y, haupt, 4.6, "start", "bold")
        self.line(x, y + 1.3, x + breite, y + 1.3, 0.35)
        self.text(x, y + 5.0, unter, 3.0)

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{BW}mm" height="{BH}mm" viewBox="0 0 {BW} {BH}" '
                f'font-family="{FONT}">' + "".join(self.el) + "</svg>")


def vorderansicht(b):
    b.titel(24, 20, "Schnitt a–a (Längsschnitt)", "M 1:50", 80)
    b.boden(40, X(XE) + 3, YG)
    for xa in (0.0, L):                                               # Pos. 3 Stuetzen 2
        b.rect(X(xa - B2 / 2), Z(0), X(xa + B2 / 2), Z(Z_UK))
    b.rect(X(XA), Z(Z_UK), X(XE), Z(Z_OK))                            # Pos. 2 Unterzug
    b.rect(X(L / 2 - B1 / 2), Z(Z_OK), X(L / 2 + B1 / 2), Z(Z_TOP))   # Pos. 1 Stuetze 1
    for x in X_DB:                                                    # Deckenbalken (Bruchflaeche)
        b.holz(X(x - B_DB / 2), Z(Z_OK), X(x + B_DB / 2), Z(Z_OK + H_DB))
    # Stahlteile
    for xa in (0.0, L):
        b.winkel_l(X(xa - B2 / 2) - 0.3, YG - 0.3, -1, -1)            # Stuetzenfuss, beidseitig
        b.winkel_l(X(xa + B2 / 2) + 0.3, YG - 0.3, +1, -1)
        b.rect(X(xa) - 1.6, Z(Z_UK) - 3.0, X(xa) + 1.6, Z(Z_UK) + 3.0, LW_VD, "#d9d9d9")   # Lochblech
    b.winkel_l(X(L / 2 - B1 / 2) - 0.3, Z(Z_OK) - 0.3, -1, -1)         # Fusspunkt Stuetze 1
    b.winkel_l(X(L / 2 + B1 / 2) + 0.3, Z(Z_OK) - 0.3, +1, -1)

    # Beschriftung Pos. 2 im Unterzug (links von Achse 2)
    xt = X(0.45)
    b.text(xt, Z(Z_UK + HU) + 5.2, "Pos. 2  Unterzug", 3.0, "start", "bold")
    b.text(xt, Z(Z_UK + HU) + 9.4, "BSH GL24h, 20/68 cm", 2.7)

    # Achsen (Strich-Punkt), Achskreise, Achsmasse
    for xa, lab in ((0.0, "1"), (L / 2, "2"), (L, "3")):
        oben = Z(Z_TOP) - 3.5 if xa == L / 2 else Z(Z_OK + H_DB) - 4.0
        b.achse(X(xa), oben, X(xa), YG + 14.8)
        b.achskreis(X(xa), YG + 18.0, lab)
    b.dim_h([X(0), X(L / 2), X(L)], YG + 9.0, [bmass(L / 2), bmass(L / 2)], papier=[pmass(L / 2, S)] * 2)

    # Hoehenmasse rechts
    xr = X(XE) + 9.0
    b.dim_v([Z(0), Z(Z_UK), Z(Z_OK), Z(Z_TOP)], xr, [bmass(H2), bmass(HU), bmass(H1)],
            hilf=[(X(XE) + 2.0, Z(0)), (X(XE), Z(Z_UK)), (X(XE), Z(Z_OK)), (X(L / 2 + B1 / 2), Z(Z_TOP))],
            papier=[pmass(H2, S), pmass(HU, S), pmass(H1, S)])
    b.dim_v([Z(0), Z(Z_TOP)], xr + 7.0, [bmass(Z_TOP)], papier=[pmass(Z_TOP, S)])
    for y in (Z(0), Z(Z_TOP)):
        b.line(xr + 1.6, y, xr + 7.0 + 1.6, y, LW_D)

    # Hoehenkoten
    b.kote(26.0, Z(Z_OK), f"+{bmass(Z_OK)} OK Unterzug", "OK", 22.0, X(XA) - 1.0)
    b.kote(26.0, Z(Z_UK), f"+{bmass(Z_UK)} UK Unterzug", "UK", 22.0, X(XA) - 1.0)
    b.kote(26.0, YG, "±0,00 OK Fußboden", "OK", 22.0, 40.0)
    b.kote(X(L / 2) + 13.0, Z(Z_TOP), f"+{bmass(Z_TOP)} OK Stütze 1", "OK", X(L / 2 + B1 / 2) + 1.0, X(L / 2) + 42.0)

    # Hinweise
    b.hinweis([(X(L / 2 + B1 / 2), Z(5.6)), (X(L / 2) + 8.0, Z(5.6) - 3.0), (X(L / 2) + 14.0, Z(5.6) - 3.0)],
              ["Pos. 1  Stütze 1", "KVH C24, 12/12 cm"], 2.7, fett_erste=True, dz=3.8)
    xb = X(X_DB[0])
    b.hinweis([(xb, Z(Z_OK + H_DB / 2)), (xb + 4.0, Z(Z_OK + H_DB) - 6.0), (xb + 8.0, Z(Z_OK + H_DB) - 6.0)],
              ["Deckenbalken, e = 62,5 cm"], 2.7)
    b.hinweis([(X(B2 / 2), Z(1.9)), (X(0.55), Z(1.9)), (X(0.75), Z(1.9))],
              ["Pos. 3  Stütze 2", "KVH C24, 20/20 cm"], 2.7, fett_erste=True, dz=3.8)


S2 = 10.0                       # Draufsicht M 1:100 -> 1 m = 10 mm
XD1, YD = 325.0, 86.2           # Draufsicht: Achse 1 / Achse A
LD, T_WAND = 4.00, 0.24         # Stuetzweite Deckenbalken, Wanddicke (Endauflager, angenommen)
WX0, WX1 = XA - 0.35, XE + 0.35 # dargestellte Wandlaenge


def XD(x):
    return XD1 + S2 * x


def YDp(y):                     # Vorderseite (Blickrichtung V) unten
    return YD - S2 * y


def draufsicht(b):
    """Draufsicht M 1:100: Deckenbalken in voller Laenge von Wand zu Wand (Zweifeldtraeger 2 x 4,00 m)."""
    b.titel(304, 20, "Draufsicht", "M 1:100", 31)
    # Waende (Endauflager der Deckenbalken)
    for yw in (LD, -LD):
        b.rect(XD(WX0), YDp(yw + T_WAND / 2), XD(WX1), YDp(yw - T_WAND / 2), LW_VD, "#e2e2e2")
    # Unterzug: Laengskanten nur zwischen den aufliegenden Deckenbalken sichtbar
    xs_frei = [XD(XA)] + [v for x in X_DB for v in (XD(x - B_DB / 2), XD(x + B_DB / 2))] + [XD(XE)]
    for yk in (YDp(BU / 2), YDp(-BU / 2)):
        for k in range(0, len(xs_frei), 2):
            b.line(xs_frei[k], yk, xs_frei[k + 1], yk, LW_BT)
    b.line(XD(XA), YDp(BU / 2), XD(XA), YDp(-BU / 2), LW_BT)
    b.line(XD(XE), YDp(BU / 2), XD(XE), YDp(-BU / 2), LW_BT)
    # Deckenbalken von Wand zu Wand (liegen auf Wand und Unterzug)
    yb = LD + 0.08
    for x in X_DB:
        b.rect(XD(x - B_DB / 2), YDp(yb), XD(x + B_DB / 2), YDp(-yb), LW_D, "#fff")
    # Stuetze 1 (auf dem Unterzug, sichtbar) und Stuetzen 2 (unter dem Unterzug, verdeckt)
    b.holz(XD(L / 2 - B1 / 2), YDp(B1 / 2), XD(L / 2 + B1 / 2), YDp(-B1 / 2), LW_BT)
    for xa in (0.0, L):
        for xk in (XD(xa - B2 / 2), XD(xa + B2 / 2)):
            b.line(xk, YDp(BU / 2), xk, YDp(-BU / 2), LW_D, "0.5 0.4")
    # Positionen
    x_p1 = XD(L / 2) + 0.65
    y_p1 = YDp(0) - 7.0
    b.text(x_p1 + 0.3, y_p1 - 6.0, "Pos. 1  Stütze 1", 2.3, "middle", "bold", rot=-90)
    x_p2 = XD(0.5 * (X_DB[1] + X_DB[2])) + 0.65
    b.text(x_p2 + 0.3, YDp(0) + 12.0, "Pos. 2  Unterzug", 2.3, "middle", "bold", rot=-90)
    xl = XD(WX0) - 2.0
    b.hinweis([(XD(-B2 / 2) + 0.2, YDp(-BU / 2) + 0.1), (xl + 1.5, YDp(0) + 8.0), (xl, YDp(0) + 8.0)],
              ["Pos. 3  Stütze 2", "(verdeckt)"], 2.3, "end", fett_erste=True, dz=3.1)
    b.hinweis([(XD(X_DB[0] - B_DB / 2), YDp(2.4)), (xl, YDp(2.4))],
              ["Deckenbalken", "e = 62,5 cm"], 2.3, "end", dz=3.1)
    b.hinweis([(XD(WX0) + 1.0, YDp(LD)), (xl, YDp(LD))], ["Wand"], 2.3, "end")
    b.hinweis([(XD(WX0) + 1.0, YDp(-LD)), (xl, YDp(-LD))], ["Wand"], 2.3, "end")
    # Masse oben: 15 | 6,50 | 15 und 6,80
    y_a, y_b = YDp(LD + T_WAND / 2) - 5.0, YDp(LD + T_WAND / 2) - 11.0
    b.dim_h([XD(XA), XD(0), XD(L), XD(XE)], y_a, [bmass(-XA), bmass(L), bmass(XE - L)],
            hilf=[(XD(XA), YDp(BU / 2)), (XD(XE), YDp(BU / 2))], size=2.2, aussen={0: "l", 2: "r"},
            papier=[pmass(-XA, S2), pmass(L, S2), pmass(XE - L, S2)])
    b.dim_h([XD(XA), XD(XE)], y_b, [bmass(LU)], size=2.2, papier=[pmass(LU, S2)])
    b.line(XD(XA), y_a - 1.6, XD(XA), y_b - 1.6, LW_D)
    b.line(XD(XE), y_a - 1.6, XD(XE), y_b - 1.6, LW_D)
    # Masse rechts: Stuetzweiten der Deckenbalken 4,00 | 4,00 (Wandachse - Unterzug - Wandachse)
    xv = XD(WX1) + 5.0
    b.dim_v([YDp(LD), YDp(0), YDp(-LD)], xv, [bmass(LD), bmass(LD)], size=2.2, papier=[pmass(LD, S2)] * 2,
            hilf=[(XD(WX1), YDp(LD)), (XD(XE), YDp(0)), (XD(WX1), YDp(-LD))])
    # Masse unten: Balkenabstand
    y_e = YDp(-yb) + 5.5
    b.dim_h([XD(x) for x in X_DB], y_e, [bmass(E_DB)] * (len(X_DB) - 1), size=1.9,
            papier=[pmass(E_DB, S2)] * (len(X_DB) - 1), psize=1.45,
            hilf=[(XD(x), YDp(-yb) + 0.6) for x in X_DB])
    # Achsen
    y_k = y_e + 9.0
    for xa, lab in ((0.0, "1"), (L, "3")):
        b.achse(XD(xa), y_a - 1.6, XD(xa), y_k - 3.2)
        b.achskreis(XD(xa), y_k, lab)
    b.achse(XD(L / 2), YDp(LD + T_WAND / 2) - 1.0, XD(L / 2), y_k - 3.2,
            luecken=[(y_p1 - 16.0, y_p1 + 4.0), (y_e - 3.0, y_e - 0.2)] + ([(y_e + 0.2, y_e + 2.9)] if b.papier else []))
    b.achskreis(XD(L / 2), y_k, "2")
    xa_l, xa_r = XD(WX0) - 4.5, XD(WX1) + 10.0          # Schnittsymbole a-a links / rechts
    b.achse(XD(WX0) - 10.0, YD, XD(WX1) + 1.0, YD)
    b.achskreis(XD(WX0) - 13.2, YD, "A")
    # Schnittfuehrung a-a (Laengsschnitt in Unterzugachse, Blick nach hinten = nach oben im Plan)
    b.line(xa_l, YD, XD(XA) - 0.3, YD, LW_RAHMEN)
    b.line(XD(XE) + 0.3, YD, XD(XE) + 4.0, YD, LW_RAHMEN)
    b.line(xv + 1.5, YD, xa_r, YD, LW_RAHMEN)
    b.schnittsymbol(xa_l, YD, "a", "l")
    b.schnittsymbol(xa_r, YD, "a", "r")
    # Schnittfuehrung b-b (quer, zwischen den Deckenbalken 3 und 4, Blick zu Achse 3)
    xb = XD(0.5 * (X_DB[2] + X_DB[3]))
    for y1, y2, yl in ((28.0, 32.0, 26.4), (y_k + 6.0, y_k + 10.0, y_k + 14.4)):
        b.line(xb, y1, xb, y2, LW_RAHMEN)
        ye = y1 if y1 < 40 else y2
        b.pfeil(xb, ye, xb + 7.0, ye, LW_RAHMEN, 3.2)
        b.text(xb + 3.5, yl, "b", 3.5, "middle", "bold")


XQ = 262.0                      # Querschnitt b-b: Achse A


def Q(y):                       # Querschnitt b-b, Blick nach +x (zu Achse 3): Vorderseite (-y) erscheint rechts
    return XQ - S2 * y


def ZQ(z):
    return YG - S2 * z


def querschnitt(b):
    """Schnitt b-b M 1:100 quer zum Unterzug zwischen Achse 1 und 2 (zwischen zwei Deckenbalken), Blick zu Achse 3."""
    b.titel(224, 20, "Schnitt b–b (Querschnitt)", "M 1:100", 76)
    yw, yi, yb = LD + T_WAND / 2, LD - T_WAND / 2, LD + 0.08
    b.boden(Q(yw) - 3.0, Q(-yw) + 3.0, YG)
    for sg in (1, -1):                                                    # Waende (geschnitten)
        b.rect(Q(sg * yi), ZQ(0), Q(sg * yw), ZQ(Z_OK), LW_BT, "#e2e2e2")
    b.rect(Q(B2 / 2), ZQ(0), Q(-B2 / 2), ZQ(Z_UK), LW_VD)                 # Pos. 3 Stuetze 2 Achse 3 (Ansicht)
    b.holz(Q(BU / 2), ZQ(Z_UK), Q(-BU / 2), ZQ(Z_OK), LW_BT)              # Pos. 2 Unterzug (geschnitten)
    b.rect(Q(yb), ZQ(Z_OK), Q(-yb), ZQ(Z_OK + H_DB), LW_VD, "#fff")       # Deckenbalken (Ansicht), Wand - Wand
    b.rect(Q(B1 / 2), ZQ(Z_OK + H_DB), Q(-B1 / 2), ZQ(Z_TOP), LW_VD)      # Pos. 1 Stuetze 1 (unten vom Balken verdeckt)
    # Achse A
    b.achse(XQ, ZQ(Z_TOP) - 3.5, XQ, YG + 14.8)
    b.achskreis(XQ, YG + 18.0, "A")
    # Masse: Stuetzweiten der Deckenbalken, Wandhoehe / Balkenhoehe
    b.dim_h([Q(LD), Q(0), Q(-LD)], YG + 9.0, [bmass(LD)] * 2,
            hilf=[(Q(LD), YG + 2.4), (Q(-LD), YG + 2.4)], size=2.4, papier=[pmass(LD, S2)] * 2)
    xv = Q(-yw) + 6.0
    b.dim_v([ZQ(0), ZQ(Z_OK), ZQ(Z_OK + H_DB)], xv, [bmass(Z_OK), bmass(H_DB)], size=2.2,
            hilf=[(Q(-yw) + 3.0, ZQ(0)), (Q(-yw), ZQ(Z_OK)), (Q(-yb), ZQ(Z_OK + H_DB))],
            papier=[pmass(Z_OK, S2), pmass(H_DB, S2)], oben=(1,))
    # Positionen
    b.hinweis([(Q(-B1 / 2), ZQ(5.6)), (Q(-0.8), ZQ(5.6) - 3.0), (Q(-1.4), ZQ(5.6) - 3.0)],
              ["Pos. 1  Stütze 1", "KVH C24, 12/12 cm"], 2.7, fett_erste=True, dz=3.8)
    b.hinweis([(Q(1.2), ZQ(Z_OK + H_DB / 2)), (Q(1.6), ZQ(Z_OK + H_DB) - 8.0), (Q(2.0), ZQ(Z_OK + H_DB) - 8.0)],
              ["Deckenbalken", "10/20 cm"], 2.7, "end", dz=3.6)
    b.hinweis([(Q(-BU / 2), ZQ(2.95)), (Q(-0.3), ZQ(2.95) + 6.0), (Q(-0.4), ZQ(2.95) + 6.0)],
              ["Pos. 2  Unterzug", "BSH GL24h, 20/68 cm"], 2.7, fett_erste=True, dz=3.8)
    b.hinweis([(Q(B2 / 2), ZQ(1.3)), (Q(0.7), ZQ(1.3))],
              ["Pos. 3  Stütze 2", "KVH C24, 20/20 cm"], 2.7, "end", fett_erste=True, dz=3.8)
    b.hinweis([(Q(yi), ZQ(0.35)), (Q(yi) + 4.0, ZQ(0.35))], ["Wand"], 2.7)


def bauteilliste(b):
    """Bauteilliste (Holzliste) links unten."""
    x0, fs, rh = 24.0, 3.6, 7.6
    spalten = [(x0, "Pos."), (x0 + 15, "Bauteil"), (x0 + 50, "Stück"), (x0 + 67, "Material"),
               (x0 + 106, "b/h [cm]"), (x0 + 133, "Länge [m]"), (x0 + 160, "V [m³]")]
    x1 = x0 + 181
    zeilen = [("1", "Stütze 1", 1, "KVH C24", "12/12", H1, B1 * B1),
              ("2", "Unterzug", 1, "BSH GL24h", "20/68", LU, BU * HU),
              ("3", "Stütze 2", 2, "KVH C24", "20/20", H2, B2 * B2)]
    yt = 222.0
    b.text(x0, yt - 3.5, "Bauteilliste (Holzliste)", 4.6, "start", "bold")
    b.rect(x0, yt, x1, yt + rh * 5, LW_D)
    b.rect(x0, yt, x1, yt + rh, LW_D, "#ececec")
    for i in range(1, 5):
        b.line(x0, yt + i * rh, x1, yt + i * rh, LW_VD if i == 4 else LW_D)
    for xc, _ in spalten[1:]:
        b.line(xc - 1.2, yt, xc - 1.2, yt + rh * 4, LW_D)
    for xc, kopf in spalten:
        b.text(xc + 0.8, yt + 5.0, kopf, fs, "start", "bold")
    vsum = 0.0
    for j, (pos, bt, n, mat, qs, lg, a) in enumerate(zeilen):
        v = n * a * lg
        vsum += v
        for k, ((xc, _), wert) in enumerate(zip(spalten, (pos, bt, str(n), mat, qs, bmass(lg), komma(v, 4)))):
            b.text(xc + 0.8, yt + (j + 1) * rh + 5.0, wert, fs, "start", "bold" if k == 1 else "normal")
    b.text(x0 + 0.8, yt + 4 * rh + 5.0, "Summe Holz", fs, "start", "bold")
    b.text(spalten[-1][0] + 0.8, yt + 4 * rh + 5.0, komma(vsum, 4), fs, "start", "bold")


def plankopf(b):
    """Plankopf 200 x 42 mm: Hochschule, Planinhalt/Verfasser, Massstab/Plan-Nr./Blatt/Datum."""
    x0, y0, x1, y1 = PK
    b.rect(x0, y0, x1, y1, LW_BT, "#fff")
    ya, yb = y0 + 11.0, y0 + 28.0
    b.line(x0, ya, x1, ya, LW_D)
    b.line(x0, yb, x1, yb, LW_D)
    # Hochschule / Vorlesung
    b.text(x0 + 2.0, y0 + 4.8, "Technische Hochschule Nürnberg Georg Simon Ohm", 3.4, "start", "bold")
    b.text(x0 + 2.0, y0 + 9.0, "Vorlesung Holzbau · Prof. Dr.-Ing. Jonas Schmidt", 2.8)
    # Planinhalt | Verfasser
    xv = x0 + 128
    b.line(xv, ya, xv, yb, LW_D)
    b.text(x0 + 2.0, ya + 3.6, "Semesteraufgabe B3 – Holzhaus", 2.4)
    b.text(x0 + 2.0, ya + 9.2, "Unterzug mit Stützen, Pos. 1–3", 4.2, "start", "bold")
    b.text(x0 + 2.0, ya + 14.2, "Draufsicht, Längsschnitt a–a, Querschnitt b–b", 3.0)
    b.text(xv + 1.8, ya + 3.6, "Verfasser", 2.4)
    b.text(xv + 1.8, ya + 9.2, "Felix ______________", 3.4)
    b.text(xv + 1.8, ya + 14.2, "Matr.-Nr. 3909852", 3.4)
    # Massstab / Plan-Nr. / Blatt / Datum
    for k, (cap, wert) in enumerate((("Maßstab", "1:50 / 1:100"), ("Plan-Nr.", "B3-01"),
                                     ("Blatt", "1 von 1"), ("Datum", "__.12.2026"))):
        xk = x0 + k * 50
        if k:
            b.line(xk, yb, xk, y1, LW_D)
        b.text(xk + 1.8, yb + 3.6, cap, 2.4)
        b.text(xk + 1.8, y1 - 3.2, wert, 4.0, "start", "bold")


def zeichne(papier=False):
    b = Blatt(papier)
    b.rect(20, 10, 410, 287, LW_RAHMEN)              # Rahmen, Heftrand 20 mm links
    for y1, y2 in ((4.0, 10.0), (287.0, 293.0)):     # Falzmarken (A3 -> A4, Plankopf vorne)
        b.line(X_FALZ, y1, X_FALZ, y2, 0.25)
    vorderansicht(b)
    querschnitt(b)
    draufsicht(b)
    bauteilliste(b)
    plankopf(b)
    if papier:
        b.text(214.0, 236.0, "Blaue Zahlen = Länge auf dem Papier in cm (Hilfe zum Übertragen)", 3.0, "start", "bold", c=BLAU)
        b.text(214.0, 240.2, "M 1:50: 1 m = 2 cm   ·   M 1:100: 1 m = 1 cm", 3.0, "start", c=BLAU)
    return b


def main():
    for papier, name in ((False, "zeichnung_a3"), (True, "zeichnung_a3_papiermasse")):
        svg = zeichne(papier).svg()
        (HIER / f"{name}.svg").write_text(svg, encoding="utf-8")
        html = ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Zeichnung Holzbau B3 – A3</title>'
                '<style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0;background:#fff}'
                'svg{display:block}text{fill:#000}</style></head><body>' + svg + "</body></html>")
        (HIER / f"{name}.html").write_text(html, encoding="utf-8")
    print(f"Unterzug {bmass(LU)} m; Deckenbalken bei x = " + ", ".join(komma(x, 4) for x in X_DB))


if __name__ == "__main__":
    main()
