#!/usr/bin/env python3
"""Skizzen der statischen Berechnung als SVG (Einheiten: mm auf dem Papier).

Alle Beschriftungen kommen aus der Rechenkette (rechnung.py). Farben: Schwarz für Bauteile,
Dunkelblau für Lasten und Spannungen, Grau für Hilfslinien (kein Grün, kein Rot)."""
import math
import re

from rechnung import R, S, fz

K = "#111111"
BL = "#1d3f73"
GR = "#7a7a7a"
HELL = "#dde6f2"
HOLZ = ("#f4ead7", "#e3d0aa", "#cdb487")        # Oberseite, Vorderseite, Seite
BETON = ("#ececec", "#d9d9d9", "#c4c4c4")
QS = "#efe5cf"
FONT = "Liberation Sans, Arial, Helvetica, sans-serif"


def markup(t):
    """Text escapen; *x* kursiv, _{..} tief-, ^{..} hochgestellt."""
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\*([^*]+)\*", r'<tspan font-style="italic">\1</tspan>', t)
    t = re.sub(r"_\{([^}]*)\}", r'<tspan baseline-shift="sub" font-size="72%">\1</tspan>', t)
    return re.sub(r"\^\{([^}]*)\}", r'<tspan baseline-shift="super" font-size="72%">\1</tspan>', t)


class Sk:
    def __init__(self, w, h):
        self.w, self.h, self.el = w, h, []

    def add(self, s):
        self.el.append(s)

    # ------------------------------------------------------------------ Grundelemente
    def l(self, x1, y1, x2, y2, sw=0.3, c=K, dash=None, cap="butt"):
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" stroke="{c}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{dd}/>')

    def pl(self, pts, sw=0.3, c=K, fill="none", close=False, dash=None, join="miter"):
        p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        st = f'stroke="{c}" stroke-width="{sw}"' if sw else 'stroke="none"'
        self.add(f'<{tag} points="{p}" fill="{fill}" {st} stroke-linejoin="{join}"{dd}/>')

    def r(self, x, y, w, h, sw=0.3, c=K, fill="none", dash=None, rx=0):
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        st = f'stroke="{c}" stroke-width="{sw}"' if sw else 'stroke="none"'
        self.add(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}" {st}{dd}/>')

    def kreis(self, cx, cy, rad, sw=0.3, c=K, fill="#fff"):
        self.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{rad}" fill="{fill}" stroke="{c}" stroke-width="{sw}"/>')

    def t(self, x, y, s, fs=2.8, a="start", w="normal", c=K, rot=None):
        tr = f' transform="rotate({rot} {x:.2f} {y:.2f})"' if rot is not None else ""
        self.add(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{fs}" text-anchor="{a}" font-weight="{w}" '
                 f'fill="{c}"{tr}>{markup(s)}</text>')

    def pfeil(self, x1, y1, x2, y2, sw=0.32, c=BL, k=1.9, b=0.72):
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy)
        ux, uy = dx / n, dy / n
        bx, by = x2 - ux * k, y2 - uy * k
        self.l(x1, y1, bx + ux * 0.2, by + uy * 0.2, sw, c)
        self.pl([(x2, y2), (bx - uy * b, by + ux * b), (bx + uy * b, by - ux * b)], 0, c, fill=c, close=True)

    def holz(self, x, y, w, h, sw=0.35, fill=QS):
        """Holzquerschnitt (Schnittfläche) mit Diagonalkreuz."""
        self.r(x, y, w, h, sw, K, fill)
        self.l(x, y, x + w, y + h, 0.15, K)
        self.l(x, y + h, x + w, y, 0.15, K)

    # ------------------------------------------------------------------ Bemaßung (Schrägstrich)
    def mass_h(self, xs, y, texte, fs=2.6, ext=None, ue=1.6):
        self.l(xs[0] - ue, y, xs[-1] + ue, y, 0.2)
        for x in xs:
            self.l(x - 0.8, y + 0.8, x + 0.8, y - 0.8, 0.35)
            if ext is not None:
                if ext < y:
                    self.l(x, ext + 0.8, x, y + 1.3, 0.16)
                else:
                    self.l(x, ext - 0.8, x, y - 1.3, 0.16)
        for a, b, tx in zip(xs, xs[1:], texte):
            if tx:
                self.t((a + b) / 2, y - 0.9, tx, fs, "middle")

    def mass_v(self, ys, x, texte, fs=2.6, ext=None, ue=1.6, seite="links"):
        self.l(x, ys[0] - ue, x, ys[-1] + ue, 0.2)
        for y in ys:
            self.l(x - 0.8, y + 0.8, x + 0.8, y - 0.8, 0.35)
            if ext is not None:
                if ext > x:
                    self.l(ext - 0.8, y, x - 1.3, y, 0.16)
                else:
                    self.l(ext + 0.8, y, x + 1.3, y, 0.16)
        for a, b, tx in zip(ys, ys[1:], texte):
            if tx:
                if seite == "links":
                    self.t(x - 0.9, (a + b) / 2, tx, fs, "middle", rot=-90)
                else:
                    self.t(x + 0.9, (a + b) / 2, tx, fs, "middle", rot=90)

    # ------------------------------------------------------------------ Statik-Symbole
    def gelenk(self, x, y, rad=0.85):
        self.kreis(x, y, rad, 0.3, K, "#fff")

    def _schraffur(self, x1, x2, y, tiefe=1.3, n=None):
        n = n or max(3, int((x2 - x1) / 1.3))
        for i in range(n + 1):
            xi = x1 + (x2 - x1) * i / n
            self.l(xi, y, xi - tiefe, y + tiefe, 0.18)

    def lager(self, x, y, art="fest", s=2.8, rot=0):
        """Auflagersymbol unter dem Punkt (x, y); rot dreht um (x, y) (90 = Halterung von links)."""
        g = Sk(0, 0)
        g.pl([(x, y), (x - 0.62 * s, y + s), (x + 0.62 * s, y + s)], 0.3, K, "#fff", True)
        yb = y + s
        if art == "los":
            yb += 0.75
            g.l(x - 1.05 * s, yb, x + 1.05 * s, yb, 0.3)
        else:
            g.l(x - 1.05 * s, yb, x + 1.05 * s, yb, 0.3)
        g._schraffur(x - 0.95 * s, x + 1.05 * s, yb, 1.1)
        g.gelenk(x, y)
        self.add(f'<g transform="rotate({rot} {x:.2f} {y:.2f})">' + "".join(g.el) + "</g>")

    def strecke(self, x1, x2, yb, hoehe, n, c=BL):
        yt = yb - hoehe
        self.l(x1, yt, x2, yt, 0.3, c)
        for i in range(n + 1):
            xi = x1 + (x2 - x1) * i / n
            self.pfeil(xi, yt, xi, yb - 0.25, 0.22, c, 1.35, 0.48)

    def hinweis(self, pts, text_pos, zeilen, fs=2.6, a="start", dz=3.2):
        """Hinweislinie mit Punkt am Bauteil und mehrzeiligem Text."""
        x0, y0 = pts[0]
        self.kreis(x0, y0, 0.45, 0, K, K)
        self.pl(pts, 0.2, K)
        tx, ty = text_pos
        for i, z in enumerate(zeilen):
            self.t(tx, ty + i * dz, z, fs, a, "bold" if (i == 0 and z.startswith("Pos.")) else "normal")

    def bruch_v(self, x, y1, y2, sw=0.25):
        """senkrechte Bruchlinie (Zickzack in der Mitte)."""
        ym = (y1 + y2) / 2
        self.pl([(x, y1), (x, ym - 1.6), (x - 1.0, ym - 0.6), (x + 1.0, ym + 0.6), (x, ym + 1.6), (x, y2)], sw)

    def bruch_h(self, x1, x2, y, sw=0.25):
        xm = (x1 + x2) / 2
        self.pl([(x1, y), (xm - 1.6, y), (xm - 0.6, y - 1.0), (xm + 0.6, y + 1.0), (xm + 1.6, y), (x2, y)], sw)

    def muster(self, pid, abstand=1.6, winkel=45, farbe=K, sw=0.12):
        self.add(f'<defs><pattern id="{pid}" patternUnits="userSpaceOnUse" width="{abstand}" height="{abstand}" '
                 f'patternTransform="rotate({winkel})"><line x1="0" y1="0" x2="0" y2="{abstand}" stroke="{farbe}" '
                 f'stroke-width="{sw}"/></pattern></defs>')
        return f"url(#{pid})"

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">' + "".join(self.el) + "</svg>")


def kn(v, n=2):
    return fz(v, n)


X_DB = sorted(3.25 + sg * (0.3125 + k * 0.625) for k in range(5) for sg in (-1, 1))


# =====================================================================================
# Bild 1 – Übersicht (Kabinettprojektion)
# =====================================================================================
def fig_iso():
    sk = Sk(174, 84)
    s = 8.2
    ang = math.radians(32)
    cx, sy = 0.62 * math.cos(ang), 0.62 * math.sin(ang)
    X0, Y0 = 44.0, 72.0

    def P(x, y, z):
        return (X0 + s * (x + cx * y), Y0 - s * (z + sy * y))

    def box(x0, x1, y0, y1, z0, z1, f=HOLZ, sw=0.28):
        top = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
        front = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]
        side = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]
        for pts, farbe in ((front, f[1]), (side, f[2]), (top, f[0])):
            sk.pl(pts, sw, K, farbe, True)

    for xa in (0.0, 6.5):                                           # Fundamente (angedeutet)
        box(xa - 0.30, xa + 0.30, -0.30, 0.30, -0.30, 0.0, BETON, 0.22)
    box(-0.10, 0.10, -0.10, 0.10, 0.0, 2.60)                          # Pos. 3 links
    box(6.40, 6.60, -0.10, 0.10, 0.0, 2.60)                           # Pos. 3 rechts
    box(-0.15, 6.65, -0.10, 0.10, 2.60, 3.28)                         # Pos. 2
    yd = 1.70
    for x in [x for x in X_DB if x < 3.25]:
        box(x - 0.05, x + 0.05, -yd, yd, 3.28, 3.48)
    box(3.19, 3.31, -0.06, 0.06, 3.28, 7.28)                          # Pos. 1
    for x in [x for x in X_DB if x > 3.25]:
        box(x - 0.05, x + 0.05, -yd, yd, 3.28, 3.48)

    # Last aus dem Dach
    xa, ya = P(3.25, 0, 8.35)
    xb, yb = P(3.25, 0, 7.32)
    sk.pfeil(xa, ya, xb, yb, 0.4, BL, 2.2, 0.85)
    sk.t(xa + 2.0, ya + 1.6, "aus Dach: *G*_{k} = 10,0 kN; *S*_{k} = 13,0 kN; *W*_{k} = 2,0 kN", 2.6, c=BL)

    # Beschriftungen
    tx = 112.0
    p = P(3.31, 0.0, 5.6)
    sk.hinweis([p, (tx - 2, p[1])], (tx, p[1] + 0.9), ["Pos. 1 – Stütze 1", "KVH C24, 12/12 cm, ℓ = 4,00 m"])
    p = P(5.8125, 1.70, 3.40)
    sk.hinweis([p, (tx - 2, p[1])], (tx, p[1] + 0.9),
               ["Deckenbalken (angedeutet)", "e = 62,5 cm, Zweifeldträger 2 × 4,00 m"])
    p = P(6.65, 0.0, 2.80)
    sk.hinweis([p, (tx - 2, p[1])], (tx, p[1] + 0.9),
               ["Pos. 2 – Unterzug", "BSH GL24h, 20/68 cm, ℓ = 6,50 m (Länge 6,80 m)"])
    p = P(6.60, 0.0, 1.00)
    sk.hinweis([p, (tx - 2, p[1])], (tx, p[1] + 0.9), ["Pos. 3 – Stütze 2 (2 Stück)", "KVH C24, 20/20 cm, ℓ = 2,60 m"])
    # Stützweite
    xl, yl = P(0.0, -0.30, -0.30)
    xr, _ = P(6.5, -0.30, -0.30)
    sk.mass_h([xl, xr], yl + 5.0, ["Stützweite ℓ = 6,50 m"], 2.6, ext=yl + 0.4)
    return sk.svg()


def fig_deckblatt():
    """Deckblatt der Abgabe: Tragwerk isometrisch in Grau-/Blautönen, ohne Lasten, nur Positionen."""
    sk = Sk(150, 96)
    s = 10.5
    ang = math.radians(32)
    cx, sy = 0.62 * math.cos(ang), 0.62 * math.sin(ang)
    X0, Y0 = 14.0, 88.0
    holz = ("#eef2f8", "#c9d4e5", "#a3b4cf")             # Oberseite, Vorderseite, Seite
    beton = ("#f4f4f4", "#dcdcdc", "#c6c6c6")

    def P(x, y, z):
        return (X0 + s * (x + cx * y), Y0 - s * (z + sy * y))

    def box(x0, x1, y0, y1, z0, z1, f=holz, sw=0.28):
        top = [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]
        front = [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]
        side = [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]
        for pts, farbe in ((front, f[1]), (side, f[2]), (top, f[0])):
            sk.pl(pts, sw, K, farbe, True)

    for xa in (0.0, 6.5):                                           # Fundamente (angedeutet)
        box(xa - 0.30, xa + 0.30, -0.30, 0.30, -0.30, 0.0, beton, 0.22)
    box(-0.10, 0.10, -0.10, 0.10, 0.0, 2.60)                          # Pos. 3 links
    box(6.40, 6.60, -0.10, 0.10, 0.0, 2.60)                           # Pos. 3 rechts
    box(-0.15, 6.65, -0.10, 0.10, 2.60, 3.28)                         # Pos. 2
    yd = 1.70
    for x in [x for x in X_DB if x < 3.25]:
        box(x - 0.05, x + 0.05, -yd, yd, 3.28, 3.48)
    box(3.19, 3.31, -0.06, 0.06, 3.28, 7.28)                          # Pos. 1
    for x in [x for x in X_DB if x > 3.25]:
        box(x - 0.05, x + 0.05, -yd, yd, 3.28, 3.48)

    tx = 101.0
    for (x, y, z), zeilen in (((3.31, 0.0, 5.6), ["Pos. 1 – Stütze 1", "KVH C24, 12/12 cm"]),
                              ((5.8125, 1.70, 3.40), ["Deckenbalken", "e = 62,5 cm"]),
                              ((6.65, 0.0, 2.95), ["Pos. 2 – Unterzug", "BSH GL24h, 20/68 cm"]),
                              ((6.60, 0.0, 1.20), ["Pos. 3 – Stütze 2 (2 Stück)", "KVH C24, 20/20 cm"])):
        p = P(x, y, z)
        sk.hinweis([p, (tx - 2.0, p[1])], (tx, p[1] + 1.1), zeilen, 3.2, dz=4.0)
    return sk.svg()


# =====================================================================================
# Bild 2 – Statisches Gesamtsystem
# =====================================================================================
def fig_system():
    sk = Sk(174, 94)
    m = 10.0
    xA, xB = 34.0, 34.0 + 6.5 * m
    xM = (xA + xB) / 2
    yb = 52.0
    yt = yb - 4.0 * m
    yf = yb + 2.6 * m
    # Stäbe
    sk.l(xA, yb, xB, yb, 0.75)
    sk.l(xM, yt, xM, yb, 0.6)
    sk.l(xA, yb, xA, yf, 0.6)
    sk.l(xB, yb, xB, yf, 0.6)
    # Lasten
    sk.strecke(xA, xB, yb - 1.0, 6.0, 13)
    sk.t(xA + 1.0, yb - 12.0, "*g*_{k} = 13,10 kN/m", 2.6, c=BL)
    sk.t(xA + 1.0, yb - 8.6, "*q*_{k} = 10,00 kN/m", 2.6, c=BL)
    sk.pfeil(xM, yt - 9.0, xM, yt - 1.0, 0.4, BL, 2.2, 0.85)
    sk.t(xM + 1.8, yt - 5.4, "aus Dach: *G*_{k} = 10,00 kN; *S*_{k} = 13,00 kN; *W*_{k} = 2,00 kN", 2.6, c=BL)
    # Gelenke / Lager
    for x, y in ((xA, yb), (xB, yb), (xM, yb), (xM, yt)):
        sk.gelenk(x, y)
    sk.lager(xA, yf, "fest")
    sk.lager(xB, yf, "fest")
    sk.lager(xM, yt, "los", rot=90)      # horizontale Halterung am Kopf von Stütze 1
    sk.lager(xA, yb, "los", s=2.6, rot=90)
    # Positionen
    sk.t(xM + 2.0, yt + 18.0, "Pos. 1", 2.8, "start", "bold")
    sk.t(xM + 2.0, yt + 21.4, "Stütze 1", 2.6, "start")
    sk.t(xA + 12.0, yb + 4.5, "Pos. 2  Unterzug (Einfeldträger)", 2.8, "start", "bold")
    sk.t(xA + 2.0, yb + 15.0, "Pos. 3", 2.8, "start", "bold")
    sk.t(xA + 2.0, yb + 18.4, "Stütze 2", 2.6)
    sk.t(xB - 2.0, yb + 15.0, "Pos. 3", 2.8, "end", "bold")
    sk.t(xB - 2.0, yb + 18.4, "Stütze 2", 2.6, "end")
    # Maße
    sk.mass_h([xA, xM, xB], yf + 9.0, ["3,25", "3,25"], 2.6, ext=yf + 4.2)
    sk.t((xA + xB) / 2, yf + 13.4, "ℓ = 6,50 m", 2.6, "middle")
    xd = xB + 9.0
    sk.mass_v([yt, yb, yf], xd, ["ℓ = 4,00 m", "ℓ = 2,60 m"], 2.6, seite="rechts")
    sk.l(xM + 2.5, yt, xd + 1.3, yt, 0.16, GR)
    sk.l(xB + 2.0, yb, xd + 1.3, yb, 0.16, GR)
    sk.l(xB + 4.0, yf, xd + 1.3, yf, 0.16, GR)
    # Erläuterungen rechts
    tx = 118.0
    zeilen = [("Stützen 1 und 2: Pendelstäbe,", False), ("beidseitig gelenkig (Eulerfall 2, β = 1,0)", False),
              ("", False), ("Unterzug: Einfeldträger auf den", False), ("Köpfen der Stützen 2", False),
              ("", False), ("Horizontale Halterung von Stützenkopf", False), ("und Unterzug durch die Dach- bzw.", False),
              ("Deckenscheibe (Aussteifung)", False), ("", False), ("Fußpunkte: gelenkig auf Fundamenten", False)]
    for i, (z, _) in enumerate(zeilen):
        sk.t(tx, 30.0 + i * 3.4, z, 2.6)
    return sk.svg()


# =====================================================================================
# Bild 3 – Lastabtrag
# =====================================================================================
def fig_lastabtrag():
    sk = Sk(174, 33)
    bw, gap, y0, bh = 29.2, 6.4, 18.0, 13.0
    kaesten = [("Dach", "G, S, W"), ("Pos. 1", "Stütze 1"), ("Pos. 2", "Unterzug"),
               ("Pos. 3", "Stützen 2"), ("Fundamente", "(Gründung)")]
    x0 = (sk.w - 5 * bw - 4 * gap) / 2
    xs = [x0 + i * (bw + gap) for i in range(5)]
    for i, (x, (a, b)) in enumerate(zip(xs, kaesten)):
        pos = a.startswith("Pos.")
        sk.r(x, y0, bw, bh, 0.35 if pos else 0.25, K, "#f2f2f2" if pos else "#fff", rx=1.2)
        sk.t(x + bw / 2, y0 + 5.4, a, 2.8, "middle", "bold" if pos else "normal")
        sk.t(x + bw / 2, y0 + 9.6, b, 2.7, "middle")
        if i < 4:
            sk.pfeil(x + bw + 0.6, y0 + bh / 2, x + bw + gap - 0.6, y0 + bh / 2, 0.35, BL, 1.8, 0.7)
    xu = xs[2]
    sk.r(xu - 14.0, 1.0, bw + 28.0, 10.0, 0.25, K, "#fff", rx=1.2)
    sk.t(xu + bw / 2, 5.0, "Decke: Deckenbalken e = 62,5 cm", 2.6, "middle")
    sk.t(xu + bw / 2, 8.8, "Zweifeldträger 2 × 4,00 m (g, q)", 2.6, "middle")
    sk.pfeil(xu + bw / 2, 11.2, xu + bw / 2, y0 - 0.5, 0.35, BL, 1.8, 0.7)
    return sk.svg()


# =====================================================================================
# Bild 4 – Zweifeldträger der Decke
# =====================================================================================
def fig_zweifeld():
    sk = Sk(174, 50)
    m = 15.0
    xA, xB, xC = 27.0, 27.0 + 4 * m, 27.0 + 8 * m
    yb = 20.0
    sk.l(xA, yb, xC, yb, 0.7)
    sk.strecke(xA, xC, yb - 0.8, 7.0, 24)
    sk.t(xA, yb - 9.3, "*w* = *g*_{k} bzw. *q*_{k} (je m Unterzuglänge)", 2.6, c=BL)
    sk.lager(xA, yb, "los")
    sk.lager(xB, yb, "fest")
    sk.lager(xC, yb, "los")
    for x, n, txt in ((xA, "A", "A = 0,375 · *w* · ℓ"), (xB, "B", "B = 1,25 · *w* · ℓ"), (xC, "C", "C = 0,375 · *w* · ℓ")):
        sk.pfeil(x, yb + 12.5, x, yb + 4.6, 0.35, K, 1.7, 0.65)
        sk.t(x, yb + 16.0, txt, 2.6, "middle", "bold" if n == "B" else "normal")
    sk.t(xB + 3.0, yb + 7.2, "= Unterzug", 2.5)
    sk.t(xA - 3.5, yb + 1.0, "A", 2.8, "end", "bold")
    sk.t(xC + 3.5, yb + 1.0, "C", 2.8, "start", "bold")
    sk.t(xB - 3.5, yb + 7.2, "B", 2.8, "end", "bold")
    sk.mass_h([xA, xB, xC], yb + 24.5, ["ℓ = 4,00 m", "ℓ = 4,00 m"], 2.6, ext=yb + 19.0)
    return sk.svg()


# =====================================================================================
# Bild 5 – Grundriss mit Lasteinzugsfläche
# =====================================================================================
def fig_einzug():
    sk = Sk(174, 84)
    m = 7.6
    x0 = 36.0                       # Achse Stütze 2 links (x = 0)
    yU = 42.0                       # Achse Unterzug
    X = lambda x: x0 + x * m
    Y = lambda y: yU - y * m
    # Lasteinzugsfläche
    sk.r(X(0), Y(2.5), 6.5 * m, 5.0 * m, 0, K, HELL)
    sk.r(X(0), Y(2.5), 6.5 * m, 5.0 * m, 0, K, sk.muster("sch_einzug", 2.4, 45, BL, 0.14))
    sk.r(X(0), Y(2.5), 6.5 * m, 5.0 * m, 0.3, BL, "none", dash="1.2 0.8")
    # Auflager A und C (Wände, angedeutet)
    for y in (4.0, -4.0):
        sk.r(X(-0.6), Y(y) - 0.9, 7.7 * m, 1.8, 0.25, K, "#d9d9d9")
    # Deckenbalken
    for x in X_DB:
        sk.r(X(x - 0.05), Y(4.0) + 0.9, 0.10 * m, 8.0 * m - 1.8, 0.18, K, "#fbf6ec")
    # Unterzug, Stützen
    sk.r(X(-0.15), Y(0.10), 6.80 * m, 0.20 * m, 0.35, K, HOLZ[1])
    for x in (0.0, 6.5):
        sk.r(X(x - 0.10), Y(0.10), 0.20 * m, 0.20 * m, 0.3, K, "none", dash="0.8 0.5")
    sk.r(X(3.19), Y(0.06), 0.12 * m, 0.12 * m, 0.3, K, K)
    # Achse Unterzug
    sk.l(X(-0.9), yU, X(7.3), yU, 0.16, GR, dash="5 0.8 0.6 0.8")
    # Maße links
    sk.mass_v([Y(4.0), Y(0.0), Y(-4.0)], X(-1.1) - 9.5, ["ℓ = 4,00", "ℓ = 4,00"], 2.5, ext=X(-0.6))
    sk.mass_v([Y(2.5), Y(0.0), Y(-2.5)], X(-1.1) - 1.5, ["2,50", "2,50"], 2.5, ext=X(0.0))
    sk.mass_h([X(0.0), X(6.5)], Y(-4.0) + 7.0, ["6,50"], 2.5, ext=Y(-4.0) + 1.0)
    # Beschriftung rechts
    tx = X(6.5) + 16.0
    sk.hinweis([(X(5.6), Y(1.5)), (tx - 2.0, Y(1.5))], (tx, Y(1.5) + 0.9),
               ["Lasteinzugsfläche des Unterzugs", "*b*_{E} = 1,25 · 4,00 m = 5,00 m"])
    sk.hinweis([(X(6.62), Y(0.0)), (tx - 2.0, Y(0.0) + 6.0)], (tx, Y(0.0) + 6.9),
               ["Pos. 2 Unterzug mit Stütze 1 (Mitte)", "Stützen 2 (verdeckt) an den Enden"])
    sk.hinweis([(X(5.4375), Y(3.0)), (tx - 2.0, Y(3.0))], (tx, Y(3.0) + 0.9),
               ["Deckenbalken, e = 62,5 cm", "(Zweifeldträger 2 × 4,00 m)"])
    sk.hinweis([(X(6.9), Y(-4.0)), (tx - 2.0, Y(-4.0))], (tx, Y(-4.0) + 0.9),
               ["Auflager A bzw. C der Decke", "(Wände, angedeutet)"])
    return sk.svg()


# =====================================================================================
# Bild 6 – Pos. 1: System, Knickfigur, Querschnitt
# =====================================================================================
def _stuetze_system(sk, x, yt, yf, ltxt, last):
    sk.l(x, yt, x, yf, 0.65)
    sk.gelenk(x, yt)
    sk.lager(x, yf, "fest")
    sk.lager(x, yt, "los", rot=90)
    # Knickfigur
    pts = [(x + 5.0 * math.sin(math.pi * i / 40), yt + (yf - yt) * i / 40) for i in range(41)]
    sk.pl(pts, 0.3, BL, dash="1.4 0.9")
    sk.pfeil(x, yt - 9.5, x, yt - 1.0, 0.45, BL, 2.3, 0.9)
    sk.t(x + 2.0, yt - 6.0, last, 2.6, c=BL)
    sk.mass_v([yt, yf], x - 9.0, [ltxt], 2.6, ext=x - 3.2)


def _quer(sk, x, y, b, h, m, tb, th, titel):
    w, hh = b * m, h * m
    sk.holz(x, y, w, hh)
    xc, yc = x + w / 2, y + hh / 2
    sk.l(x - 4.0, yc, x + w + 5.0, yc, 0.2, K, dash="3 0.7 0.5 0.7")
    sk.l(xc, y - 4.0, xc, y + hh + 4.0, 0.2, K, dash="3 0.7 0.5 0.7")
    sk.t(x + w + 5.6, yc + 1.0, "*y*", 2.8)
    sk.t(xc + 1.2, y + hh + 4.2, "*z*", 2.8)
    sk.mass_h([x, x + w], y + hh + 11.0, [tb], 2.6, ext=y + hh + 1.0)
    sk.mass_v([y, y + hh], x - 6.0, [th], 2.6, ext=x - 1.0)
    sk.t(xc, y - 6.0, titel, 2.8, "middle", "bold")


def fig_pos1():
    sk = Sk(174, 84)
    _stuetze_system(sk, 30.0, 16.0, 72.0, "ℓ = 4,00 m", "*N*_{k} aus Dach")
    sk.t(42.0, 34.0, "Knickfigur", 2.6, c=BL)
    sk.t(42.0, 37.4, "(Eulerfall 2, β = 1,0)", 2.6, c=BL)
    sk.t(42.0, 46.0, "*ℓ*_{ef} = β · ℓ", 2.6)
    sk.t(42.0, 49.4, "= 1,0 · 4,00 = 4,00 m", 2.6)
    sk.t(30.0, 81.0, "Kopf und Fuß gelenkig", 2.6, "middle")
    _quer(sk, 112.0, 26.0, 12, 12, 2.6, "*b* = 12 cm", "*h* = 12 cm", "Querschnitt KVH C24")
    sk.t(127.6, 74.0, "*A* = 144 cm²", 2.6, "middle")
    sk.t(127.6, 77.6, "*i*_{y} = *i*_{z} = 0,289 · 12 = 3,47 cm", 2.6, "middle")
    return sk.svg()


# =====================================================================================
# Bild 7 – Pos. 2: Belastung
# =====================================================================================
def fig_pos2_last():
    sk = Sk(174, 64)
    m = 20.0
    xA, xB = 22.0, 22.0 + 6.5 * m
    xM = (xA + xB) / 2
    yb = 35.0
    sk.l(xA, yb, xB, yb, 0.75)
    sk.strecke(xA, xB, yb - 0.9, 8.0, 26)
    sk.t(xA, yb - 10.4, "*g*_{k} = 13,10 kN/m (ständig)", 2.6, c=BL)
    sk.t(xA, yb - 13.8, "*q*_{k} = 10,00 kN/m (Nutzlast)", 2.6, c=BL)
    sk.pfeil(xM, yb - 27.0, xM, yb - 1.0, 0.5, BL, 2.4, 0.95)
    for i, z in enumerate(["aus Stütze 1:", "*G*_{k} = 10,25 kN", "*S*_{k} = 13,00 kN", "*W*_{k} = 2,00 kN"]):
        sk.t(xM + 2.2, yb - 24.4 + i * 3.4, z, 2.6, c=BL)
    sk.lager(xA, yb, "fest")
    sk.lager(xB, yb, "los")
    sk.t(xA - 4.0, yb + 1.0, "A", 2.8, "end", "bold")
    sk.t(xB + 4.0, yb + 1.0, "B", 2.8, "start", "bold")
    sk.mass_h([xA, xM, xB], yb + 12.0, ["3,25", "3,25"], 2.6, ext=yb + 5.5)
    sk.mass_h([xA, xB], yb + 19.5, ["ℓ = 6,50 m"], 2.6)
    return sk.svg()


# =====================================================================================
# Bild 8 – Pos. 2: Schnittgrößen LF 2
# =====================================================================================
def fig_pos2_mv():
    sk = Sk(174, 96)
    m = 18.0
    xA, xB = 24.0, 24.0 + 6.5 * m
    xM = (xA + xB) / 2
    qd = float(R["p2_qd"])
    Pd = float(R["p2_Pd"])
    Lm = 6.5
    # Träger
    y0 = 7.0
    sk.l(xA, y0, xB, y0, 0.7)
    sk.lager(xA, y0, "fest", 2.2)
    sk.lager(xB, y0, "los", 2.2)
    # Momentenlinie
    yM = 21.0
    sM = 26.0 / float(R["p2_Md"])
    pts = []
    for i in range(0, 61):
        x = Lm * i / 60
        M = qd * x * (Lm - x) / 2 + Pd * min(x, Lm - x) / 2
        pts.append((xA + x * m, yM + M * sM))
    sk.pl([(xA, yM)] + pts + [(xB, yM)], 0, K, HELL, True)
    sk.pl(pts, 0.45, BL)
    sk.l(xA, yM, xB, yM, 0.4)
    sk.l(xM, yM, xM, yM + float(R["p2_Md"]) * sM, 0.25, BL)
    sk.t(xM, yM + 26.0 + 4.4, f"max *M*_{{d}} = {S['p2_Md']} kNm", 2.7, "middle", "bold", BL)
    sk.t(xA - 3.0, yM + 1.0, "*M*_{d}", 2.8, "end")
    sk.t(xA - 3.0, yM + 4.4, "[kNm]", 2.4, "end")
    sk.t(xA + 4.0, yM + 9.0, "+", 3.4, "middle", "bold", BL)
    # Querkraftlinie
    yV = 70.0
    sV = 13.0 / float(R["p2_Vd"])
    V0 = float(R["p2_Vd"])
    Vm = float(R["p2_Vm"])
    lin = [(xA, yV), (xA, yV - V0 * sV), (xM, yV - Vm * sV), (xM, yV + Vm * sV), (xB, yV + V0 * sV), (xB, yV)]
    sk.pl(lin, 0, K, HELL, True)
    sk.pl(lin[1:5], 0.45, BL)
    sk.l(xA, yV, xB, yV, 0.4)
    sk.l(xA, yV - V0 * sV, xA, yV, 0.45, BL)
    sk.l(xB, yV + V0 * sV, xB, yV, 0.45, BL)
    sk.t(xA + 1.5, yV - V0 * sV - 1.2, f"+{S['p2_Vd']} kN", 2.7, "start", "bold", BL)
    sk.t(xB - 1.5, yV + V0 * sV + 3.6, f"−{S['p2_Vd']} kN", 2.7, "end", "bold", BL)
    sk.t(xM - 1.5, yV + 3.6, f"+{S['p2_Vm']}", 2.5, "end", c=BL)
    sk.t(xM + 1.5, yV - 1.8, f"−{S['p2_Vm']}", 2.5, "start", c=BL)
    sk.t(xA - 3.0, yV + 1.0, "*V*_{d}", 2.8, "end")
    sk.t(xA - 3.0, yV + 4.4, "[kN]", 2.4, "end")
    sk.mass_h([xA, xM, xB], 92.0, ["3,25", "3,25"], 2.6, ext=yV + 16.5)
    sk.t(xB + 4.0, yM + 9.0, "Parabel (*q*_{d})", 2.4, "start", c=GR)
    sk.t(xB + 4.0, yM + 12.4, "+ Dreieck (*P*_{d})", 2.4, "start", c=GR)
    sk.t(xB + 4.0, yV - 3.0, "Sprung um", 2.4, "start", c=GR)
    sk.t(xB + 4.0, yV + 0.4, f"*P*_{{d}} = {S['p2_Pd']} kN", 2.4, "start", c=GR)
    return sk.svg()


# =====================================================================================
# Bild 9 – Pos. 2: Querschnitt, Biege- und Schubspannungen
# =====================================================================================
def fig_pos2_qs():
    sk = Sk(174, 76)
    m = 0.8
    x, y = 26.0, 10.0
    w, h = 20 * m, 68 * m
    sk.r(x, y, w, h, 0.4, K, QS)
    for i in range(1, 17):
        sk.l(x, y + i * 4 * m, x + w, y + i * 4 * m, 0.12, K)
    yc = y + h / 2
    sk.l(x - 5.0, yc, x + w + 5.0, yc, 0.2, K, dash="3 0.7 0.5 0.7")
    sk.l(x + w / 2, y - 4.0, x + w / 2, y + h + 4.0, 0.2, K, dash="3 0.7 0.5 0.7")
    sk.t(x + w + 5.5, yc + 1.0, "*y*", 2.8)
    sk.t(x + w / 2 + 1.2, y + h + 4.2, "*z*", 2.8)
    sk.mass_h([x, x + w], y + h + 10.0, ["20"], 2.6, ext=y + h + 1.0)
    sk.mass_v([y, y + h], x - 7.0, ["68"], 2.6, ext=x - 1.0)
    sk.t(x + w / 2, y - 5.6, "BSH GL24h 20/68", 2.7, "middle", "bold")
    sk.t(x + w + 2.0, y + 6.0, "17 Lamellen", 2.4, "start", c=GR)
    sk.t(x + w + 2.0, y + 9.2, "à 40 mm", 2.4, "start", c=GR)
    # Biegespannungen
    xs0 = 96.0
    sm = 15.0 / float(R["p2_sig"])
    sk.pl([(xs0, y), (xs0 - float(R["p2_sig"]) * sm, y), (xs0 + float(R["p2_sig"]) * sm, y + h), (xs0, y + h)],
          0, K, HELL, True)
    sk.l(xs0 - float(R["p2_sig"]) * sm, y, xs0 + float(R["p2_sig"]) * sm, y + h, 0.45, BL)
    sk.l(xs0 - float(R["p2_sig"]) * sm, y, xs0, y, 0.45, BL)
    sk.l(xs0 + float(R["p2_sig"]) * sm, y + h, xs0, y + h, 0.45, BL)
    sk.l(xs0, y - 3.0, xs0, y + h + 1.5, 0.3)
    sk.t(xs0 - 15.0, y - 1.6, f"σ_{{c,d}} = −{S['p2_sig']} (Druck)", 2.5, "middle", c=BL)
    sk.t(xs0 + 15.0, y + h + 4.2, f"σ_{{t,d}} = +{S['p2_sig']} (Zug)", 2.5, "middle", c=BL)
    sk.t(xs0, y + h + 9.0, "Biegespannung [N/mm²]", 2.5, "middle", "bold")
    # Schubspannungen
    xt0 = 140.0
    st = 12.0 / float(R["p2_tau"])
    pts = [(xt0 + float(R["p2_tau"]) * st * (1 - (2 * i / 40 - 1) ** 2), y + h * i / 40) for i in range(41)]
    sk.pl([(xt0, y)] + pts + [(xt0, y + h)], 0, K, HELL, True)
    sk.pl(pts, 0.45, BL)
    sk.l(xt0, y - 3.0, xt0, y + h + 1.5, 0.3)
    sk.l(xt0, yc, xt0 + float(R["p2_tau"]) * st, yc, 0.3, BL)
    sk.t(xt0 + float(R["p2_tau"]) * st + 1.2, yc - 1.2, "max τ_{d}", 2.5, c=BL)
    sk.t(xt0 + float(R["p2_tau"]) * st + 1.2, yc + 2.2, f"= {S['p2_tau']}", 2.5, c=BL)
    sk.t(xt0 + 6.0, y + h + 4.2, "Parabel, Breite *k*_{cr} · *b*", 2.5, "middle", c=BL)
    sk.t(xt0 + 6.0, y + h + 9.0, "Schubspannung [N/mm²]", 2.5, "middle", "bold")
    return sk.svg()


# =====================================================================================
# Bild 10 – Pos. 2: Kippen
# =====================================================================================
def fig_pos2_kipp():
    sk = Sk(174, 60)
    m = 14.0
    x0, yU = 14.0, 30.0
    X = lambda x: x0 + (x + 0.15) * m
    # Draufsicht: Deckenbalken über dem Unterzug
    sk.r(X(-0.15), yU - 0.10 * m, 6.80 * m, 0.20 * m, 0.35, K, HOLZ[1])
    for x in X_DB:
        sk.r(X(x - 0.05), yU - 0.85 * m, 0.10 * m, 1.70 * m, 0.22, K, "#fbf6ec")
    for x in (0.0, 6.5):
        sk.r(X(x - 0.10), yU - 0.10 * m, 0.20 * m, 0.20 * m, 0.3, K, "none", dash="0.8 0.5")
    sk.t(X(-0.15), yU - 0.85 * m - 9.4, "Draufsicht Unterzug mit Deckenbalken (seitliche Halterungen)", 2.6, "start", "bold")
    i5, i6 = 5, 6
    sk.mass_h([X(X_DB[i5]), X(X_DB[i6])], yU - 0.85 * m - 3.6, [""], 2.5, ext=yU - 0.85 * m)
    sk.t(X(X_DB[i6]) + 2.6, yU - 0.85 * m - 2.7, "*e* = 62,5 cm", 2.5)
    sk.t(X(0.0), yU + 0.85 * m + 4.0, "Stütze 2: Gabellager", 2.5, "middle")
    sk.t(X(6.5), yU + 0.85 * m + 4.0, "Stütze 2: Gabellager", 2.5, "middle")
    sk.t(X(3.25), yU + 0.85 * m + 4.0, "Stütze 1", 2.5, "middle")
    sk.r(X(3.19), yU - 0.06 * m, 0.12 * m, 0.12 * m, 0.25, K, K)
    sk.mass_h([X(0.0), X(6.5)], yU + 0.85 * m + 11.0, ["ℓ = 6,50 m"], 2.5)
    # Querschnitt mit Kippverformung
    xq, yq, mq = 132.0, 14.0, 0.48
    w, h = 20 * mq, 68 * mq
    sk.holz(xq, yq, w, h, 0.4)
    # verdrehter Querschnitt (gestrichelt)
    phi = math.radians(9)
    cxq, cyq = xq + w / 2 + 6.0, yq + h / 2
    ecken = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    rot = [(cxq + ex * math.cos(phi) - ey * math.sin(phi), cyq + ex * math.sin(phi) + ey * math.cos(phi))
           for ex, ey in ecken]
    sk.pl(rot, 0.35, BL, "none", True, dash="1.2 0.7")
    sk.pfeil(xq + w / 2, yq - 9.0, xq + w / 2, yq - 0.6, 0.45, BL, 2.2, 0.85)
    sk.t(xq + w / 2 + 2.0, yq - 6.0, "Last oben (Druckrand)", 2.5, c=BL)
    sk.t(xq + w / 2 + 2.0, yq - 2.8, "→ *ℓ*_{ef} + 2 · *h*", 2.5, c=BL)
    sk.t(xq + w + 12.0, yq + h / 2 + 1.0, "Kippen:", 2.5, c=BL)
    sk.t(xq + w + 12.0, yq + h / 2 + 4.4, "Verschieben", 2.5, c=BL)
    sk.t(xq + w + 12.0, yq + h / 2 + 7.8, "+ Verdrehen", 2.5, c=BL)
    sk.t(xq + w / 2, yq + h + 5.0, "20/68", 2.5, "middle")
    return sk.svg()


# =====================================================================================
# Bild 11 – Pos. 2: Querdruck (a) unter Stütze 1, (b) Auflager auf Stütze 2
# =====================================================================================
def fig_querdruck():
    sk = Sk(174, 84)
    # ------------------------------ a) Stütze 1 auf dem Unterzug (M 1:10)
    xm, yo = 44.0, 38.0               # Mitte Stütze 1, OK Unterzug
    xl, xr = xm - 40.0, xm + 40.0
    sk.r(xl, yo, xr - xl, 24.0, 0, K, QS)
    sk.l(xl, yo, xr, yo, 0.45)
    sk.bruch_v(xl, yo, yo + 24.0)
    sk.bruch_v(xr, yo, yo + 24.0)
    sk.bruch_h(xl, xr, yo + 24.0)
    sk.t(xr - 2.0, yo + 21.0, "Unterzug 20/68", 2.5, "end")
    sk.r(xm - 6.0, yo - 22.0, 12.0, 22.0, 0.4, K, HOLZ[0])          # Stütze 1
    sk.bruch_h(xm - 6.0, xm + 6.0, yo - 22.0)
    sk.t(xm + 1.0, yo - 11.0, "Stütze 1", 2.4, "middle", rot=-90)
    sk.pfeil(xm, yo - 35.0, xm, yo - 22.8, 0.45, BL, 2.0, 0.8)
    sk.t(xm - 2.0, yo - 32.0, f"*F*_{{d}} = {S['qd_a_F']} kN", 2.5, "end", c=BL)
    for sg in (-1, 1):                                                  # Deckenbalken (geschnitten)
        sk.holz(xm + sg * 31.25 - 5.0, yo - 20.0, 10.0, 20.0, 0.35)
    sk.t(xm - 31.25, yo - 28.6, "Deckenbalken", 2.4, "middle")
    sk.t(xm + 31.25, yo - 28.6, "Deckenbalken", 2.4, "middle")
    sk.r(xm - 9.0, yo, 18.0, 4.0, 0.25, BL, HELL)                       # wirksame Pressungsfläche
    sk.l(xm - 6.0, yo, xm - 9.0, yo + 4.0, 0.2, BL)
    sk.l(xm + 6.0, yo, xm + 9.0, yo + 4.0, 0.2, BL)
    sk.t(xm, yo + 7.6, "σ_{c,90,d}", 2.5, "middle", c=BL)
    sk.mass_h([xm - 9.0, xm - 6.0, xm + 6.0, xm + 9.0], yo + 12.5, ["", "120", ""], 2.3, ext=yo + 4.2)
    sk.t(xm - 10.2, yo + 11.6, "30", 2.3, "end")
    sk.t(xm + 10.2, yo + 11.6, "30", 2.3, "start")
    sk.t(xm, yo + 16.6, "*ℓ*_{ef} = 180 mm", 2.5, "middle")
    sk.mass_h([xm - 26.25, xm - 6.0], yo - 23.2, ["*ℓ*_{1} = 202,5"], 2.3, ext=yo - 20.5)
    sk.mass_h([xm + 6.0, xm + 26.25], yo - 23.2, ["*ℓ*_{1} = 202,5"], 2.3, ext=yo - 20.5)
    sk.t(xm, 72.0, "a) Stütze 1 auf dem Unterzug (Feldmitte)", 2.7, "middle", "bold")
    sk.t(xm, 75.6, "lichter Abstand *ℓ*_{1} < 2 · *h* → *k*_{c,90} = 1,0", 2.5, "middle")
    # ------------------------------ b) Auflager auf Stütze 2 (M 1:10)
    xe, yu = 104.0, 44.0              # Trägerende, UK Unterzug
    xs1, xs2 = xe + 5.0, xe + 25.0    # Stütze 2 (Außen-/Innenkante)
    yo2 = yu - 32.0
    sk.r(xe, yo2, 64.0, 32.0, 0, K, QS)
    sk.pl([(xe, yo2), (xe, yu), (xe + 64.0, yu)], 0.45)
    sk.bruch_h(xe, xe + 64.0, yo2)
    sk.bruch_v(xe + 64.0, yo2, yu)
    sk.t(xe + 61.0, yu - 3.0, "Unterzug 20/68", 2.5, "end")
    sk.r(xs1, yu, 20.0, 14.0, 0.4, K, HOLZ[0])                         # Stütze 2
    sk.bruch_h(xs1, xs2, yu + 14.0)
    sk.t(xs1 + 10.0, yu + 9.0, "Stütze 2", 2.4, "middle")
    sk.pfeil(xs1 + 10.0, yu + 23.0, xs1 + 10.0, yu + 14.8, 0.45, BL, 2.0, 0.8)
    sk.t(xs1 + 12.0, yu + 21.6, f"*A*_{{d}} = {S['qd_b_F']} kN", 2.5, c=BL)
    sk.r(xs1 - 3.0, yu - 4.0, 26.0, 4.0, 0.25, BL, HELL)
    sk.l(xs1, yu, xs1 - 3.0, yu - 4.0, 0.2, BL)
    sk.l(xs2, yu, xs2 + 3.0, yu - 4.0, 0.2, BL)
    sk.t(xs1 + 10.0, yu - 6.2, "σ_{c,90,d}", 2.5, "middle", c=BL)
    sk.mass_h([xs1 - 3.0, xs1, xs2, xs2 + 3.0], yu - 13.0, ["", "200", ""], 2.3)
    sk.t(xs1 - 1.5, yu - 9.6, "30", 2.3, "middle")
    sk.t(xs2 + 1.5, yu - 9.6, "30", 2.3, "middle")
    sk.t(xs1 + 10.0, yu - 17.4, "*ℓ*_{ef} = 260 mm", 2.5, "middle")
    sk.mass_h([xe, xs1], yu + 4.0, [""], 2.3, ue=1.2)
    sk.l(xe, yu + 0.6, xe, yu + 5.3, 0.16)
    sk.t(xe - 2.2, yu + 4.9, "ü = 50", 2.3, "end")
    sk.t(xe + 32.0, 72.0, "b) Auflager des Unterzugs auf Stütze 2", 2.7, "middle", "bold")
    sk.t(xe + 32.0, 75.6, "Überstand ü = 50 mm ≥ 30 mm → beidseitig + 30 mm", 2.5, "middle")
    return sk.svg()


# =====================================================================================
# Bild 12 – Pos. 2: Verformungsanteile
# =====================================================================================
def fig_pos2_w():
    sk = Sk(174, 48)
    xA, xB, y0 = 12.0, 96.0, 9.0
    sw = 1.5
    sk.l(xA, y0, xB, y0, 0.35)
    sk.lager(xA, y0, "fest", 2.0)
    sk.lager(xB, y0, "los", 2.0)

    def kurve(w, **kw):
        pts = [(xA + (xB - xA) * i / 50, y0 + w * sw * math.sin(math.pi * i / 50)) for i in range(51)]
        sk.pl(pts, **kw)

    wi, wf = float(R["w_inst"]), float(R["w_fin"])
    kurve(wi, sw=0.45, c=BL)
    kurve(wf, sw=0.45, c=K, dash="1.6 0.8")
    xm = (xA + xB) / 2
    yi, yf = y0 + wi * sw, y0 + wf * sw
    sk.t(xm, yi - 3.0, "elastisch (*w*_{inst})", 2.4, "middle", c=BL)
    sk.t(xm, yf + 4.2, "mit Kriechen (*w*_{fin})", 2.4, "middle")
    xb = xB + 9.0                                         # Messbalken rechts
    sk.l(xm, yi, xb + 1.5, yi, 0.16, GR, dash="0.8 0.6")
    sk.l(xm, yf, xb + 1.5, yf, 0.16, GR, dash="0.8 0.6")
    sk.l(xB + 2.5, y0, xb + 1.5, y0, 0.16, GR, dash="0.8 0.6")
    sk.mass_v([y0, yi, yf], xb, ["", ""], 2.4)
    sk.t(xb + 2.2, (y0 + yi) / 2 + 1.0, f"*w*_{{inst}} = {S['w_inst']}", 2.5, c=BL)
    sk.t(xb + 2.2, (yi + yf) / 2 + 1.0, f"*w*_{{creep}} = {S['w_creep']}", 2.5)
    sk.mass_v([y0, yf], xb + 25.0, [""], 2.4)
    sk.t(xb + 27.2, (y0 + yf) / 2 + 1.0, f"*w*_{{fin}} = {S['w_fin']} mm", 2.5, w="bold")
    sk.t(xA, 45.0, f"*w*_{{c}} = 0 (keine Überhöhung)  ·  quasi-ständig: *w*_{{net,fin}} = {S['w_net']} mm  ·  "
         "Verformungen überhöht dargestellt", 2.4, c=GR)
    return sk.svg()


# =====================================================================================
# Bild 13 – Pos. 3: System, Querschnitt, Fußpunkt
# =====================================================================================
def fig_pos3():
    sk = Sk(174, 82)
    _stuetze_system(sk, 24.0, 18.0, 70.0, "ℓ = 2,60 m", "*A*_{k} aus Unterzug")
    sk.t(36.0, 40.0, "Knickfigur", 2.6, c=BL)
    sk.t(36.0, 43.4, "(Eulerfall 2)", 2.6, c=BL)
    sk.t(36.0, 51.0, "*ℓ*_{ef} = 1,0 · 2,60", 2.6)
    sk.t(36.0, 54.4, "= 2,60 m", 2.6)
    _quer(sk, 68.0, 28.0, 20, 20, 1.4, "*b* = 20 cm", "*h* = 20 cm", "Querschnitt KVH C24")
    sk.t(82.0, 76.0, "*A* = 400 cm², *i* = 5,78 cm", 2.6, "middle")
    # Fußpunkt (Prinzip)
    xs, yf = 140.0, 54.0
    sk.r(xs - 10.0, yf - 30.0, 20.0, 30.0, 0.4, K, HOLZ[0])
    sk.bruch_h(xs - 10.0, xs + 10.0, yf - 30.0)
    sk.t(xs, yf - 15.0, "Stütze 2", 2.4, "middle")
    sk.r(xs - 19.0, yf + 0.6, 38.0, 15.0, 0, K, BETON[0])
    sk.r(xs - 19.0, yf + 0.6, 38.0, 15.0, 0.35, K, sk.muster("sch_fund", 1.8, 45, GR, 0.12))
    sk.l(xs - 12.0, yf + 0.3, xs + 12.0, yf + 0.3, 0.6, K)          # Sperrbahn
    for sg in (-1, 1):                                                 # Stahlwinkel
        xa = xs + sg * 10.0
        sk.pl([(xa, yf - 9.0), (xa + sg * 0.9, yf - 9.0), (xa + sg * 0.9, yf - 0.9), (xa + sg * 6.0, yf - 0.9),
               (xa + sg * 6.0, yf), (xa, yf)], 0.3, K, "#9a9a9a", True)
    sk.t(xs, yf - 33.5, "Fußpunkt (Prinzip)", 2.6, "middle", "bold")
    sk.hinweis([(xs + 10.9, yf - 6.0), (xs + 16.0, yf - 14.0), (xs + 17.0, yf - 14.0)], (xs + 17.6, yf - 13.2),
               ["Stahlwinkel", "verzinkt"], 2.3, dz=2.9)
    sk.hinweis([(xs - 6.0, yf + 0.3), (xs - 21.0, yf - 6.0), (xs - 22.0, yf - 6.0)], (xs - 22.6, yf - 5.2),
               ["Sperrbahn"], 2.3, "end")
    sk.t(xs, yf + 9.6, "Fundament", 2.4, "middle")
    return sk.svg()


ALLE = dict(sk_iso=fig_iso, sk_system=fig_system, sk_lastabtrag=fig_lastabtrag, sk_zweifeld=fig_zweifeld,
            sk_einzug=fig_einzug, sk_pos1=fig_pos1, sk_pos2_last=fig_pos2_last, sk_pos2_mv=fig_pos2_mv,
            sk_pos2_qs=fig_pos2_qs, sk_pos2_kipp=fig_pos2_kipp, sk_querdruck=fig_querdruck, sk_pos2_w=fig_pos2_w,
            sk_pos3=fig_pos3, sk_deckblatt=fig_deckblatt)


def alle():
    return {k: f() for k, f in ALLE.items()}


if __name__ == "__main__":
    import sys
    from pathlib import Path
    ziel = Path(sys.argv[1] if len(sys.argv) > 1 else "skizzen_vorschau.html")
    teile = [f'<h4 style="font:12px sans-serif">{k}</h4><div style="zoom:2">{v}</div>' for k, v in alle().items()]
    ziel.write_text('<!DOCTYPE html><html><head><meta charset="utf-8"></head><body style="margin:8px">'
                    + "".join(teile) + "</body></html>", encoding="utf-8")
    print("Vorschau:", ziel)
