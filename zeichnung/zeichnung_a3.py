#!/usr/bin/env python3
"""Zeichnung Semesteraufgabe B3 Holzbau – ein Blatt A3 quer (420 x 297 mm), Vorlage fuer die Handzeichnung.

Inhalt: Vorderansicht, Seitenansicht und Draufsicht im Massstab 1:50 (Anordnung nach Projektionsmethode 1)
mit Achsen, Bemassung (DIN 1356), Hoehenkoten, Positionen, Bauteilliste, Hinweisen fuer den Architekten,
Legende, Massstabsleiste und Plankopf. Alle Masse werden aus der Geometrie unten erzeugt (Werte wie Statik).

Aufruf:  python3 zeichnung_a3.py   ->  zeichnung_a3.svg / zeichnung_a3.html
         node pdf_a3.js            ->  ../Zeichnung_Holzbau_B3_A3.pdf (mit Beschriftungspruefung)
"""
import math
import re
from pathlib import Path

HIER = Path(__file__).resolve().parent
BW, BH = 420.0, 297.0                 # Blatt A3 quer [mm]
S = 20.0                              # M 1:50 -> 1 m = 20 mm auf dem Papier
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
STUB = 1.10                     # dargestellte Laenge der Deckenbalken je Seite (Bruchkante)
assert abs(LU - 6.80) < 1e-9
assert all(XA < x - B_DB / 2 and x + B_DB / 2 < XE for x in X_DB)
assert X_DB[4] + B_DB / 2 < L / 2 - B1 / 2 and L / 2 + B1 / 2 < X_DB[5] - B_DB / 2   # Stuetze 1 zwischen 2 Balken

# ------------------------------------------------------------------ Lage der Ansichten auf dem Blatt [mm]
XV0, YG = 62.0, 172.0           # Vorderansicht: Achse 1 / +-0,00
YA = 233.0                      # Draufsicht: Achse A
XS = 248.0                      # Seitenansicht: Achse A
NX0, NX1 = 302.0, 406.0         # Spalte Bauteilliste / Hinweise / Legende
PK = (230.0, 222.0, 410.0, 287.0)   # Plankopf
X_FALZ = 210.0                  # Falzmarke A3 -> A4 (Plankopf bleibt vorne)


def X(x):
    return XV0 + S * x


def Z(z):
    return YG - S * z


def Y(y):                       # Draufsicht: Vorderseite (Blickrichtung V) unten
    return YA - S * y


def U(y):                       # Seitenansicht von links: Vorderseite (-y) erscheint rechts
    return XS - S * y


SUP = {1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹"}


def bmass(m):
    """Masszahl nach DIN 1356: ab 1 m in m (3,25), darunter in cm (68); mm hochgestellt (62⁵)."""
    mm = int(round(m * 1000))
    s = f"{mm // 1000},{(mm % 1000) // 10:02d}" if mm >= 1000 else str(mm // 10)
    return s + SUP.get(mm % 10, "")


assert [bmass(v) for v in (6.8, 3.25, 0.68, 0.625, 0.15, 7.28)] == ["6,80", "3,25", "68", "62⁵", "15", "7,28"]


def komma(v, n):
    return f"{v:.{n}f}".replace(".", ",")


def markup(t):
    """Text escapen; _{..} tiefgestellt, ^{..} hochgestellt."""
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"_\{([^}]*)\}", r'<tspan baseline-shift="sub" font-size="72%">\1</tspan>', t)
    return re.sub(r"\^\{([^}]*)\}", r'<tspan baseline-shift="super" font-size="72%">\1</tspan>', t)


class Blatt:
    def __init__(self):
        self.el = []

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

    def text(self, x, y, t, size=2.5, anchor="start", weight="normal", rot=None):
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot is not None else ""
        self.el.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" text-anchor="{anchor}" '
                       f'font-weight="{weight}"{tr}>{markup(t)}</text>')

    def holz(self, x1, y1, x2, y2, w=LW_D):
        """Holzquerschnitt (Hirnholz-/Bruchflaeche) mit Diagonalkreuz."""
        self.rect(x1, y1, x2, y2, w)
        self.line(x1, y1, x2, y2, LW_D)
        self.line(x1, y2, x2, y1, LW_D)

    # ---------------------------------------------------------- Bemassung (Bauzeichnung: Schraegstrich)
    def tick(self, x, y):
        self.line(x - 0.9, y + 0.9, x + 0.9, y - 0.9, LW_TICK)

    def dim_h(self, xs, y, labels, hilf=None, size=2.5, aussen=None, versatz=None):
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

    def dim_v(self, ys, x, labels, hilf=None, size=2.5):
        """Senkrechte Masskette (von rechts lesbar, Masszahl links der Masslinie); hilf: [(x_von, y)]."""
        self.line(x, ys[0] + 1.6, x, ys[-1] - 1.6, LW_D)
        for y in ys:
            self.tick(x, y)
        for xo, y in (hilf or []):
            self.line(xo + 1.0, y, x + 1.6, y, LW_D)
        for i, lab in enumerate(labels):
            self.text(x - 0.8, 0.5 * (ys[i] + ys[i + 1]), lab, size, "middle", rot=-90)

    def quermass(self, x1, x2, y, lab, size=2.5):
        """Mass quer durch ein schmales Bauteil, Masszahl rechts daneben."""
        self.line(x1 - 1.6, y, x2 + 4.0, y, LW_D)
        self.tick(x1, y)
        self.tick(x2, y)
        self.text(x2 + 4.6, y + 0.9, lab, size, "start")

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

    def achskreis(self, x, y, lab, r=3.2, size=3.5):
        self.circle(x, y, r, LW_D, "#fff")
        self.text(x, y + 0.36 * size, lab, size, "middle")

    def bruch_h(self, x1, x2, y, amp=1.1, n=None):
        """Waagerechte Bruchlinie (Zickzack) von x1 bis x2."""
        n = n or max(3, int((x2 - x1) / 5.0))
        self.poly([(x1 + (x2 - x1) * k / n, y + (0 if k in (0, n) else (amp if k % 2 else -amp))) for k in range(n + 1)], LW_D)

    def bruch_v(self, x, y1, y2, amp=0.9):
        ym = 0.5 * (y1 + y2)
        self.poly([(x, y1 - 1.0), (x, ym - 1.2), (x + amp, ym - 0.4), (x - amp, ym + 0.4), (x, ym + 1.2), (x, y2 + 1.0)], LW_D)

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
    b.titel(24, 20, "Vorderansicht (Ansicht V)", "M 1:50", 77)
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
    b.text(xt, Z(Z_UK + HU) + 4.4, "Pos. 2  Unterzug", 2.6, "start", "bold")
    b.text(xt, Z(Z_UK + HU) + 7.7, "BSH GL24h, b/h = 20/68 cm", 2.4)
    b.text(xt, Z(Z_UK + HU) + 11.0, f"ℓ = {bmass(LU)} m, Stützweite {bmass(L)} m", 2.4)

    # Achsen (Strich-Punkt), Achskreise, Achsmasse
    for xa, lab in ((0.0, "1"), (L / 2, "2"), (L, "3")):
        oben = Z(Z_TOP) - 3.5 if xa == L / 2 else Z(Z_OK + H_DB) - 4.0
        b.achse(X(xa), oben, X(xa), YG + 14.8)
        b.achskreis(X(xa), YG + 18.0, lab)
    b.dim_h([X(0), X(L / 2), X(L)], YG + 9.0, [bmass(L / 2), bmass(L / 2)])

    # Hoehenmasse rechts
    xr = X(XE) + 9.0
    b.dim_v([Z(0), Z(Z_UK), Z(Z_OK), Z(Z_TOP)], xr, [bmass(H2), bmass(HU), bmass(H1)],
            hilf=[(X(XE) + 2.0, Z(0)), (X(XE), Z(Z_UK)), (X(XE), Z(Z_OK)), (X(L / 2 + B1 / 2), Z(Z_TOP))])
    b.dim_v([Z(0), Z(Z_TOP)], xr + 7.0, [bmass(Z_TOP)])
    for y in (Z(0), Z(Z_TOP)):
        b.line(xr + 1.6, y, xr + 7.0 + 1.6, y, LW_D)

    # Hoehenkoten
    b.kote(26.0, Z(Z_OK), f"+{bmass(Z_OK)} OK Unterzug", "OK", 22.0, X(XA) - 1.0)
    b.kote(26.0, Z(Z_UK), f"+{bmass(Z_UK)} UK Unterzug", "UK", 22.0, X(XA) - 1.0)
    b.kote(26.0, YG, "±0,00 OK Fußboden", "OK", 22.0, 40.0)
    b.kote(X(L / 2) + 13.0, Z(Z_TOP), f"+{bmass(Z_TOP)} OK Stütze 1", "OK", X(L / 2 + B1 / 2) + 1.0, X(L / 2) + 42.0)

    # Hinweise
    b.hinweis([(X(L / 2 + B1 / 2), Z(5.6)), (X(L / 2) + 8.0, Z(5.6) - 3.0), (X(L / 2) + 14.0, Z(5.6) - 3.0)],
              ["Pos. 1  Stütze 1", "KVH C24, b/h = 12/12 cm", f"h = {bmass(H1)} m, Pendelstütze"], fett_erste=True)
    b.hinweis([(X(L / 2 - B1 / 2), Z(Z_TOP) + 1.2), (X(L / 2) - 8.0, Z(Z_TOP) + 1.2)],
              ["Kopfpunkt: gelenkiger Anschluss", "an das Dachtragwerk (lt. Dachstatik)"], anchor="end")
    b.hinweis([(X(L / 2 + B1 / 2) + 0.3, Z(Z_OK) - 2.3), (X(L / 2) + 4.0, Z(Z_OK + H_DB) - 6.0),
               (X(L / 2) + 9.0, Z(Z_OK + H_DB) - 6.0)],
              ["Stahlwinkel bds., verzinkt", "(Lagesicherung Fußpunkt Stütze 1)"])
    xb = X(X_DB[0])
    b.hinweis([(xb, Z(Z_OK + H_DB / 2)), (xb + 4.0, Z(Z_OK + H_DB) - 6.0), (xb + 8.0, Z(Z_OK + H_DB) - 6.0)],
              ["Deckenbalken, e = 62,5 cm", "(nur angedeutet, lt. Deckenstatik)"])
    b.hinweis([(X(B2 / 2), Z(1.9)), (X(0.55), Z(1.9)), (X(0.75), Z(1.9))],
              ["Pos. 3  Stütze 2 (2 Stück)", "KVH C24, b/h = 20/20 cm", f"h = {bmass(H2)} m, Pendelstütze"], fett_erste=True)
    xl = X(L) - 4.0
    b.hinweis([(X(L) - 1.6, Z(Z_UK) + 1.5), (xl, Z(Z_UK) + 7.5)],
              ["Auflager Achse 1 und 3:", "Lochblech bds., verzinkt, genagelt", "(Lagesicherung, Gabellagerung);",
               "Aufstandsfläche 20 × 20 cm,", "Überstand 5 cm (≥ 3 cm)"], anchor="end")
    b.hinweis([(X(L - B2 / 2) - 1.3, YG - 1.2), (xl, YG - 13.0)],
              ["Stützenfuß Achse 1 und 3:", "Stahlwinkel bds., verzinkt, gedübelt;", "Sperrbahn unter Stützenfuß"], anchor="end")


def seitenansicht(b):
    b.titel(224, 20, "Seitenansicht (Ansicht S)", "M 1:50", 76)
    b.boden(U(1.45), U(-1.45), YG)
    b.rect(U(B2 / 2), Z(0), U(-B2 / 2), Z(Z_UK))                         # Stuetze 2 (vorn, Achse 1)
    b.rect(U(BU / 2), Z(Z_UK), U(-BU / 2), Z(Z_OK))                      # Unterzug, Stirnseite
    b.rect(U(B1 / 2), Z(Z_OK + H_DB), U(-B1 / 2), Z(Z_TOP))              # Stuetze 1 (unten vom Balken verdeckt)
    yb1, yb2 = Z(Z_OK), Z(Z_OK + H_DB)
    b.line(U(STUB), yb1, U(-STUB), yb1, LW_D)                            # vorderster Deckenbalken (angedeutet)
    b.line(U(STUB), yb2, U(-STUB), yb2, LW_D)
    b.bruch_v(U(STUB), yb2, yb1)
    b.bruch_v(U(-STUB), yb2, yb1)
    for s_ in (-1, 1):                                                    # Lochbleche (Kante) beidseitig
        xk = U(s_ * BU / 2) - s_ * 0.45
        b.line(xk, Z(Z_UK) - 3.0, xk, Z(Z_UK) + 3.0, LW_ST)
    b.rect(U(0.045), Z(0.10), U(-0.045), Z(0) - 0.3, LW_ST)              # Stahlwinkel am Fuss (Ansicht)
    b.achse(U(0), Z(Z_TOP) - 3.5, U(0), YG + 14.8)
    b.achskreis(U(0), YG + 18.0, "A")
    b.quermass(U(B1 / 2), U(-B1 / 2), Z(6.2), bmass(B1))
    b.quermass(U(BU / 2), U(-BU / 2), Z(Z_UK + 0.32), bmass(BU))
    b.quermass(U(B2 / 2), U(-B2 / 2), Z(1.3), bmass(B2))
    xl = U(-STUB) + 3.0
    b.hinweis([(U(-B1 / 2), Z(4.9)), (xl, Z(4.9))], ["Pos. 1"], fett_erste=True)
    b.hinweis([(U(-0.6), Z(Z_OK + H_DB / 2)), (U(-0.8), Z(Z_OK + H_DB) - 3.5), (xl, Z(Z_OK + H_DB) - 3.5)],
              ["Deckenbalken", "(angedeutet)"])
    b.hinweis([(U(-BU / 2), Z(Z_UK + 0.56)), (xl, Z(Z_UK + 0.56))], ["Pos. 2", "Stirnseite"], fett_erste=True)
    b.hinweis([(U(-B2 / 2), Z(0.6)), (xl, Z(0.6))], ["Pos. 3"], fett_erste=True)


def draufsicht(b):
    b.titel(24, 199, "Draufsicht", "M 1:50", 31)
    b.text(24, 209.0, "Deckenbelag nicht", 2.3)
    b.text(24, 212.1, "dargestellt", 2.3)
    # Unterzug: Laengskanten nur zwischen den aufliegenden Deckenbalken sichtbar
    xs_frei = [X(XA)] + [v for x in X_DB for v in (X(x - B_DB / 2), X(x + B_DB / 2))] + [X(XE)]
    for yk in (Y(BU / 2), Y(-BU / 2)):
        for i in range(0, len(xs_frei), 2):
            b.line(xs_frei[i], yk, xs_frei[i + 1], yk, LW_BT)
    b.line(X(XA), Y(BU / 2), X(XA), Y(-BU / 2), LW_BT)
    b.line(X(XE), Y(BU / 2), X(XE), Y(-BU / 2), LW_BT)
    # Deckenbalken (angedeutet) mit Bruchkanten
    for x in X_DB:
        for xk in (X(x - B_DB / 2), X(x + B_DB / 2)):
            b.line(xk, Y(STUB), xk, Y(-STUB), LW_D)
    for yb in (Y(STUB), Y(-STUB)):
        b.bruch_h(X(X_DB[0]) - 3.0, X(X_DB[-1]) + 3.0, yb, n=36)
    # Stuetze 1 (Kopf, sichtbar) und Stuetzen 2 (verdeckt unter dem Unterzug)
    b.holz(X(L / 2 - B1 / 2), Y(B1 / 2), X(L / 2 + B1 / 2), Y(-B1 / 2), LW_BT)
    for xa in (0.0, L):
        for xk in (X(xa - B2 / 2), X(xa + B2 / 2)):
            b.line(xk, Y(BU / 2), xk, Y(-BU / 2), LW_VD, STRICH)
    # Beschriftung in der Draufsicht
    y_p1 = Y(BU / 2) - 1.3
    b.text(X(L / 2), y_p1, "Pos. 1", 2.3, "middle", "bold")
    x_p2 = 0.5 * (X(X_DB[0] + B_DB / 2) + X(X_DB[1] - B_DB / 2))
    b.text(x_p2, YA + 0.85, "Pos. 2", 2.3, "middle", "bold")
    b.hinweis([(X(-B2 / 2) + 0.4, Y(-BU / 2) + 0.2), (X(-0.55), YA + 7.0), (X(-0.75), YA + 7.0)],
              ["Pos. 3 (verdeckt)"], anchor="end")
    b.hinweis([(X(X_DB[0] - B_DB / 2), Y(-0.75)), (X(-0.75), Y(-0.75))],
              ["Deckenbalken", "e = 62,5 cm,", "Zweifeldträger", "2 × 4,00 m", "(angedeutet)"], anchor="end")
    # Masse
    y_a, y_b, y_e = 205.0, 199.0, Y(-STUB) + 7.0
    b.dim_h([X(XA), X(0), X(L), X(XE)], y_a, [bmass(-XA), bmass(L), bmass(XE - L)],
            hilf=[(X(XA), Y(BU / 2)), (X(XE), Y(BU / 2))], aussen={0: "l", 2: "r"})
    b.dim_h([X(XA), X(XE)], y_b, [bmass(LU)])
    b.line(X(XA), y_a - 1.6, X(XA), y_b - 1.6, LW_D)
    b.line(X(XE), y_a - 1.6, X(XE), y_b - 1.6, LW_D)
    b.dim_h([X(x) for x in X_DB], y_e, [bmass(E_DB)] * (len(X_DB) - 1), hilf=[(X(x), Y(-STUB) + 0.6) for x in X_DB])
    # Achsen: 1 und 3 dienen als Masshilfslinien der Kette 15 | 6,50 | 15; Achse 2 mit Luecken fuer Text
    for xa, lab in ((0.0, "1"), (L, "3")):
        b.achse(X(xa), y_a - 1.6, X(xa), YA + 34.8)
        b.achskreis(X(xa), YA + 38.0, lab)
    b.achse(X(L / 2), y_a + 3.0, X(L / 2), YA + 34.8, luecken=[(y_p1 - 2.4, y_p1 + 0.9), (y_e - 3.4, y_e - 0.2)])
    b.achskreis(X(L / 2), YA + 38.0, "2")
    b.achse(X(-0.6), YA, X(XE) + 9.0, YA, luecken=[(x_p2 - 4.9, x_p2 + 4.9)])
    b.achskreis(X(XE) + 12.2, YA, "A")
    # Blickrichtungen
    b.pfeil(205.0, 282.0, 205.0, 269.0)
    b.text(207.0, 278.0, "V", 3.5, "start", "bold")
    b.pfeil(36.0, YA - 9.0, 52.0, YA - 9.0)
    b.text(36.0, YA - 11.0, "S", 3.5, "start", "bold")


def spalte_rechts(b):
    # ---------------------------------------------------------- Bauteilliste
    y = 19.5
    b.text(NX0, y, "Bauteilliste (Holzliste)", 3.5, "start", "bold")
    spalten = [(NX0, "Pos."), (NX0 + 9, "Bauteil"), (NX0 + 31, "Stk."), (NX0 + 39, "Material"),
               (NX0 + 61, "b/h [cm]"), (NX0 + 77, "ℓ [m]"), (NX0 + 90, "V [m³]")]
    zeilen = [("1", "Stütze 1", 1, "KVH C24", "12/12", H1, B1 * B1),
              ("2", "Unterzug", 1, "BSH GL24h", "20/68", LU, BU * HU),
              ("3", "Stütze 2", 2, "KVH C24", "20/20", H2, B2 * B2)]
    yt, rh = y + 2.5, 4.6
    b.rect(NX0, yt, NX1, yt + rh * 5, LW_D)
    b.rect(NX0, yt, NX1, yt + rh, LW_D, "#ececec")
    for i in range(1, 5):
        b.line(NX0, yt + i * rh, NX1, yt + i * rh, LW_D)
    for xc, _ in spalten[1:]:
        b.line(xc - 1.0, yt, xc - 1.0, yt + rh * 4, LW_D)
    for xc, kopf in spalten:
        b.text(xc + 0.6, yt + 3.3, kopf, 2.3, "start", "bold")
    vsum = 0.0
    for j, (pos, bt, n, mat, qs, lg, a) in enumerate(zeilen):
        v = n * a * lg
        vsum += v
        for (xc, _), wert in zip(spalten, (pos, bt, str(n), mat, qs, bmass(lg), komma(v, 3))):
            b.text(xc + 0.6, yt + (j + 1) * rh + 3.3, wert, 2.3)
    b.text(NX0 + 0.6, yt + 4 * rh + 3.3, "Summe Holz", 2.3, "start", "bold")
    b.text(NX0 + 90.6, yt + 4 * rh + 3.3, komma(vsum, 3), 2.3, "start", "bold")
    b.text(NX0, yt + 5 * rh + 3.4, "Längen = Systemlängen; Unterzug 6,50 + 2 × 0,10 + 2 × 0,05 = 6,80 m", 2.1)

    # ---------------------------------------------------------- Allgemeine Hinweise
    y = yt + 5 * rh + 11.5
    b.text(NX0, y, "Allgemeine Hinweise", 3.5, "start", "bold")
    hinweise = [
        ["Maße in m, Maße unter 1 m in cm (DIN 1356). Höhen bezogen auf",
         "±0,00 = OK Fußboden = Fußpunkt der Stützen 2."],
        ["System: Unterzug Einfeldträger, Stützweite ℓ = 6,50 m (Achsmaß);",
         "Stützen 1 und 2 gelenkig gelagerte Pendelstützen (Eulerfall 2)."],
        ["Baustoffe: Stützen KVH C24 (DIN EN 338), Unterzug BSH GL24h",
         "(DIN EN 14080); Nutzungsklasse 1; Holzfeuchte beim Einbau 15 ± 3 %."],
        ["Auflager Unterzug: volle Aufstandsfläche 20 × 20 cm auf Stütze 2;",
         "Überstand ≥ 3 cm (gewählt 5 cm) über die Außenkante der Stütze."],
        ["Deckenbalken (e = 62,5 cm, Zweifeldträger 2 × 4,00 m) liegen auf dem",
         "Unterzug und sind an jedem Kreuzungspunkt zug- und druckfest",
         "anzuschließen (z. B. Winkelverbinder) → Kippsicherung des Unterzugs."],
        ["Alle Anschlüsse gelenkig, konstruktiv mit verzinkten Stahlteilen;",
         "Lagesicherung gegen Verschieben und Abheben (s. Vorderansicht)."],
        ["Holzschutz: Gebrauchsklasse GK 0 nach DIN 68800, kein chemischer",
         "Holzschutz; Sperrbahn zwischen Stützenfuß und Fundament."],
        ["Keine Durchbrüche, Bohrungen oder Ausklinkungen im Unterzug ohne",
         "Rücksprache mit dem Tragwerksplaner."],
        ["Lasten je Stütze 2 in das Fundament (charakteristisch): G = 48,1 kN;",
         "Q = 32,5 kN; S = 6,5 kN; W = 1,0 kN (Bemessungswert N_{d} ≈ 114 kN).",
         "Stütze 1 aus dem Dach: G = 10,0 kN; S = 13,0 kN; W = 2,0 kN."],
        ["Lichte Höhe unter dem Unterzug: 2,60 m."],
        ["Grundlage: Statische Berechnung zur Semesteraufgabe B3 (EC 5)."],
    ]
    yy = y + 4.6
    for i, h in enumerate(hinweise):
        b.text(NX0, yy, f"{i + 1}.", 2.3)
        for k, z in enumerate(h):
            b.text(NX0 + 4.4, yy + k * 3.3, z, 2.3)
        yy += len(h) * 3.3 + 0.9

    # ---------------------------------------------------------- Legende
    y = yy + 4.4
    b.text(NX0, y, "Legende", 3.5, "start", "bold")
    leg = [("bt", "Bauteil Pos. 1–3, sichtbare Kante"), ("vd", "verdeckte Kante"), ("ax", "Achse mit Achsbezeichnung"),
           ("an", "angrenzendes Bauteil (nur angedeutet)"), ("hz", "Holzquerschnitt (Hirnholz- bzw. Bruchfläche)"),
           ("br", "Bruchkante"), ("st", "Stahlteil, verzinkt (Winkel / Lochblech)"),
           ("ko", "Höhenkote OK / UK (Rohbau)"), ("hl", "Hinweislinie")]
    yy = y + 5.0
    x0, x1 = NX0 + 1.0, NX0 + 15.0
    for art, txt in leg:
        ym = yy - 0.9
        if art == "bt":
            b.line(x0, ym, x1, ym, LW_BT)
        elif art == "vd":
            b.line(x0, ym, x1, ym, LW_VD, STRICH)
        elif art == "ax":
            b.line(x0, ym, x1 - 3.8, ym, LW_D, STRICHPUNKT, offset=5.0)
            b.achskreis(x1 - 1.9, ym, "1", 1.8, 2.2)
        elif art == "an":
            b.line(x0, ym, x1, ym, LW_D)
        elif art == "hz":
            b.holz(x0 + 5.5, ym - 1.6, x0 + 8.5, ym + 1.6)
        elif art == "br":
            b.bruch_h(x0, x1, ym, 0.8, n=8)
        elif art == "st":
            b.winkel_l(x0 + 4.5, ym + 0.9, -1, -1, 2.2)
            b.winkel_l(x0 + 6.5, ym + 0.9, +1, -1, 2.2)
            b.rect(x0 + 10.0, ym - 1.4, x0 + 13.0, ym + 1.4, LW_VD, "#d9d9d9")
        elif art == "ko":
            b.poly([(x0 + 4.0, ym + 0.9), (x0 + 2.75, ym - 1.1), (x0 + 5.25, ym - 1.1)], 0.1, "#000", True)
            b.line(x0, ym + 0.9, x0 + 6.5, ym + 0.9, LW_D)
            b.poly([(x0 + 10.5, ym - 1.1), (x0 + 9.25, ym + 0.9), (x0 + 11.75, ym + 0.9)], 0.1, "#000", True)
            b.line(x0 + 8.0, ym - 1.1, x1, ym - 1.1, LW_D)
        elif art == "hl":
            b.circle(x0 + 0.6, ym + 0.8, 0.45, 0.1, "#000")
            b.poly([(x0 + 0.6, ym + 0.8), (x0 + 5.0, ym - 1.0), (x1, ym - 1.0)], LW_D)
        b.text(NX0 + 18.0, yy, txt, 2.3)
        yy += 4.4

    # ---------------------------------------------------------- Massstabsleiste 1:50
    y = yy + 3.0
    b.text(NX0, y, "Maßstabsleiste M 1:50", 2.5, "start", "bold")
    yl = y + 3.5
    for k in range(4):
        b.rect(NX0 + k * S, yl, NX0 + (k + 1) * S, yl + 1.6, 0.25, "#000" if k % 2 == 0 else "#fff")
    for k in range(5):
        b.text(NX0 + k * S, yl + 5.0, f"{k}" + (" m" if k == 4 else ""), 2.3, "middle" if k < 4 else "start")
    return yl + 5.0


def plankopf(b):
    """Plankopf nach dem Beispiel der Aufgabenstellung (Holzbau Atlas), 180 x 65 mm."""
    x0, y0, x1, y1 = PK
    b.rect(x0, y0, x1, y1, LW_BT, "#fff")
    # Zeile 1: Auftrags-Nr. + Aenderungstabelle
    ya = y0 + 15.0
    b.line(x0, ya, x1, ya, LW_BT)
    b.line(x0 + 50, y0, x0 + 50, ya, LW_VD)
    b.text(x0 + 1.5, y0 + 3.6, "Auftrags-Nr.", 2.0)
    b.text(x0 + 1.5, y0 + 10.5, "B3 · WS 2026/27", 3.2, "start", "bold")
    cols = [x0 + 50, x0 + 62, x0 + 82, x0 + 102, x1]
    for xc in cols[1:-1]:
        b.line(xc, y0, xc, ya, LW_D)
    for k in (1, 2):
        b.line(x0 + 50, y0 + k * 4.8, x1, y0 + k * 4.8, LW_D)
    for xc, t in zip(cols, ("Index", "Datum", "Name", "Änderung")):
        b.text(xc + 1.2, ya - 1.6, t, 2.0)
    # Zeile 2: Hochschule/Verfasser | Bauherr/Bauwerk/Gegenstand | Bearbeitung, Massstab, Blatt
    yb = y1 - 6.0
    xv, xm = x0 + 58, x0 + 124
    b.line(xv, ya, xv, yb, LW_VD)
    b.line(xm, ya, xm, yb, LW_VD)
    b.text(x0 + 1.5, ya + 5.0, "Technische Hochschule Nürnberg", 2.9, "start", "bold")
    for k, t in enumerate(("Georg Simon Ohm", "Fakultät Bauingenieurwesen", "Vorlesung Holzbau",
                           "Prof. Dr.-Ing. Jonas Schmidt")):
        b.text(x0 + 1.5, ya + 8.6 + 3.4 * k, t, 2.3)
    b.line(x0, ya + 21.5, xv, ya + 21.5, LW_D)
    b.text(x0 + 1.5, ya + 25.0, "Verfasser", 2.0)
    b.text(x0 + 1.5, ya + 29.6, "Felix ____________________", 2.8)
    b.text(x0 + 1.5, ya + 34.6, "Matr.-Nr. 3909852", 2.8)
    hm = (yb - ya) / 3
    for k in (1, 2):
        b.line(xv, ya + k * hm, xm, ya + k * hm, LW_D)
    felder = [("Bauherr", ["Privat (Semesteraufgabe B3)"]),
              ("Bauwerk", ["Holzhaus – Decke über Erdgeschoss"]),
              ("Gegenstand", ["Unterzug mit Stützen, Pos. 1–3:", "Draufsicht, Vorder- und Seitenansicht"])]
    for k, (cap, werte) in enumerate(felder):
        yk = ya + k * hm
        b.text(xv + 1.2, yk + 3.0, cap, 2.0)
        for j, w in enumerate(werte):
            b.text(xv + 1.2, yk + 7.0 + j * 3.4, w, 2.6, "start", "bold" if k == 2 and j == 0 else "normal")
    xr1, xr2 = xm + 16, xm + 36
    rz = (yb - ya) / 7
    for k in range(1, 7):
        b.line(xm, ya + k * rz, x1, ya + k * rz, LW_D)
    for xc in (xr1, xr2):
        b.line(xc, ya, xc, ya + 4 * rz, LW_D)
    b.text(xr1 + 1.0, ya + rz - 1.5, "Datum", 2.0)
    b.text(xr2 + 1.0, ya + rz - 1.5, "Name", 2.0)
    for k, t in enumerate(("Bearbeitet", "Gezeichnet", "Geprüft")):
        yk = ya + (k + 2) * rz - 1.5
        b.text(xm + 1.0, yk, t, 2.0)
        if k < 2:
            b.text(xr1 + 1.0, yk, "__.12.2026", 2.3)
            b.text(xr2 + 1.0, yk, "Felix ____", 2.3)
    xmid = xm + 27
    b.line(xmid, ya + 4 * rz, xmid, ya + 6 * rz, LW_D)
    for (xx, yy), cap, wert in (((xm, 4), "Maßstab", "1:50"), ((xmid, 4), "Blatt", "1 von 1"),
                                ((xm, 5), "Plan-Nr.", "B3-01"), ((xmid, 5), "Index", "–")):
        b.text(xx + 1.0, ya + yy * rz + 2.6, cap, 2.0)
        b.text(xx + 1.0, ya + (yy + 1) * rz - 0.6, wert, 3.0, "start", "bold")
    b.text(xm + 1.0, ya + 7 * rz - 1.3, "Ansichten nach Pfeilen V und S", 1.9)
    # Zeile 3: Format
    b.line(x0, yb, x1, yb, LW_BT)
    b.text(x0 + 1.5, y1 - 1.8, "H/B = 297/420 (0,125 m²)", 2.2)
    b.text(x1 - 1.5, y1 - 1.8, "maßstäblich nur bei Ausdruck in A3 (100 %)", 2.2, "end")


def zeichne():
    b = Blatt()
    b.rect(20, 10, 410, 287, LW_RAHMEN)              # Rahmen, Heftrand 20 mm links
    for y1, y2 in ((4.0, 10.0), (287.0, 293.0)):     # Falzmarken (A3 -> A4, Plankopf vorne)
        b.line(X_FALZ, y1, X_FALZ, y2, 0.25)
    vorderansicht(b)
    seitenansicht(b)
    draufsicht(b)
    y_ende = spalte_rechts(b)
    assert y_ende < PK[1] - 3, y_ende
    plankopf(b)
    return b


def main():
    svg = zeichne().svg()
    (HIER / "zeichnung_a3.svg").write_text(svg, encoding="utf-8")
    html = ('<!DOCTYPE html><html lang="de"><head><meta charset="utf-8"><title>Zeichnung Holzbau B3 – A3</title>'
            '<style>@page{size:420mm 297mm;margin:0}html,body{margin:0;padding:0;background:#fff}'
            'svg{display:block}text{fill:#000}</style></head><body>' + svg + "</body></html>")
    (HIER / "zeichnung_a3.html").write_text(html, encoding="utf-8")
    print(f"Unterzug {bmass(LU)} m; Deckenbalken bei x = " + ", ".join(komma(x, 4) for x in X_DB))


if __name__ == "__main__":
    main()
