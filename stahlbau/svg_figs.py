#!/usr/bin/env python3
"""SVG-Abbildungen fuer die Hausuebung (alle Masse in mm, 1 SVG-Einheit = 1 mm)."""
import math
import re

import berechnung as B
from handrechnung import fe

# Farben (kein Gruen = Korrekturfarbe!)
C_G, C_GF = "#d46a00", "#fde2c4"      # Eigengewicht
C_Q, C_QF = "#7b3fb5", "#ebdcf8"      # Nutzlast
C_P = "#b3261e"                        # Einzellast Q2
C_W, C_WF = "#1f5fbf", "#d9e6fb"      # Wind
C_R = "#123c7a"                        # Auflagerkraefte
C_M, C_MF = "#c0392b", "#f8d9d5"      # Momente
C_V, C_VF = "#1f5fbf", "#dbe7fb"      # Querkraefte
C_S = "#111111"                        # System
FONT = "Helvetica, Arial, sans-serif"


def de(x, nd=2):
    s = f"{x:,.{nd}f}"
    s = s.replace(",", " ").replace(".", ",")
    if abs(x) < 10000:
        s = s.replace(" ", "")
    return s.replace("-", "−")


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class SVG:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.it = []

    def line(self, x1, y1, x2, y2, c=C_S, w=0.3, dash=None, cap="butt", op=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        o = f' stroke-opacity="{op}"' if op else ""
        self.it.append(f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{c}" '
                       f'stroke-width="{w}" stroke-linecap="{cap}"{d}{o}/>')

    def rect(self, x, y, w, h, fill="none", stroke=C_S, sw=0.3, rx=0):
        self.it.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx}" '
                       f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r, fill="#fff", stroke=C_S, sw=0.3):
        self.it.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def poly(self, pts, fill="none", stroke=C_S, sw=0.3, close=True, op=None):
        p = " ".join(f"{x:.3f},{y:.3f}" for x, y in pts)
        tag = "polygon" if close else "polyline"
        o = f' fill-opacity="{op}"' if op else ""
        self.it.append(f'<{tag} points="{p}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                       f'stroke-linejoin="round"{o}/>')

    def text(self, x, y, t, size=2.8, anchor="start", c=C_S, weight="normal", rot=None, italic=False, bg=None):
        """Mini-Markup: _{...} tiefgestellt, ^{...} hochgestellt."""
        parts = re.split(r"([_^])\{([^}]*)\}", t)
        out = []
        i = 0
        shift = 0.0
        while i < len(parts):
            base = parts[i]
            if base:
                dy = -shift
                out.append(f'<tspan dy="{dy:.3f}">{esc(base)}</tspan>' if shift else f"<tspan>{esc(base)}</tspan>")
                shift = 0.0
            if i + 2 < len(parts):
                kind, s = parts[i + 1], parts[i + 2]
                d = 0.32 * size if kind == "_" else -0.38 * size
                out.append(f'<tspan dy="{d - shift:.3f}" font-size="{0.72 * size:.3f}">{esc(s)}</tspan>')
                shift = d
            i += 3
        if shift:
            out.append(f'<tspan dy="{-shift:.3f}"></tspan>')
        tr = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot is not None else ""
        st = ' font-style="italic"' if italic else ""
        body = "".join(out)
        if bg:
            self.it.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" font-family="{FONT}" '
                           f'text-anchor="{anchor}" font-weight="{weight}" stroke="{bg}" stroke-width="1.1" '
                           f'stroke-linejoin="round" fill="{bg}"{tr}{st}>{body}</text>')
        self.it.append(f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" font-family="{FONT}" fill="{c}" '
                       f'text-anchor="{anchor}" font-weight="{weight}"{tr}{st}>{body}</text>')

    def arrow(self, x1, y1, x2, y2, c=C_S, w=0.35, head=1.5, hw=0.55):
        L = math.hypot(x2 - x1, y2 - y1)
        if L < 1e-9:
            return
        ux, uy = (x2 - x1) / L, (y2 - y1) / L
        bx, by = x2 - ux * head, y2 - uy * head
        self.line(x1, y1, bx, by, c, w)
        px, py = -uy * head * hw, ux * head * hw
        self.poly([(x2, y2), (bx + px, by + py), (bx - px, by - py)], fill=c, stroke=c, sw=0.1)

    def dim_h(self, xs, y, labels, size=2.6, ext=2.2, c=C_S):
        self.line(xs[0], y, xs[-1], y, c, 0.22)
        for x in xs:
            self.line(x, y - ext, x, y + ext * 0.6, c, 0.22)
            self.line(x - 0.9, y + 0.9, x + 0.9, y - 0.9, c, 0.4)
        for i, lab in enumerate(labels):
            self.text(0.5 * (xs[i] + xs[i + 1]), y - 0.9, lab, size, "middle", c)

    def dim_v(self, ys, x, labels, size=2.6, ext=2.2, c=C_S, side=1):
        self.line(x, ys[0], x, ys[-1], c, 0.22)
        for y in ys:
            self.line(x - ext * 0.6, y, x + ext, y, c, 0.22)
            self.line(x - 0.9, y + 0.9, x + 0.9, y - 0.9, c, 0.4)
        for i, lab in enumerate(labels):
            ym = 0.5 * (ys[i] + ys[i + 1])
            self.text(x + side * 1.3, ym, lab, size, "middle", c, rot=-90 if side < 0 else 90)

    def gelenklager(self, x, y, s=1.0, r=0.9):
        self.circle(x, y, r * s)
        self.poly([(x, y + r * s), (x - 2.6 * s, y + 4.2 * s), (x + 2.6 * s, y + 4.2 * s)], fill="#fff", sw=0.3)
        yg = y + 4.2 * s
        self.line(x - 3.8 * s, yg, x + 3.8 * s, yg, C_S, 0.35)
        for k in range(6):
            xx = x - 3.6 * s + k * 1.4 * s
            self.line(xx + 1.0 * s, yg, xx, yg + 1.3 * s, C_S, 0.22)

    def ecke(self, x, y, s=2.6):
        self.poly([(x, y), (x + s, y), (x, y + s)], fill=C_S, stroke=C_S, sw=0.1)

    def svg(self, extra_style=""):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" '
                f'viewBox="0 0 {self.w} {self.h}" style="display:block;{extra_style}">' + "".join(self.it) + "</svg>")


def streckenlast(s, x1, x2, y_top, hgt, c, fill, n=None, y_tip=None, label=None, lsize=2.5, avoid=None):
    s.rect(x1, y_top, x2 - x1, hgt, fill=fill, stroke=c, sw=0.25)
    if y_tip is None:
        y_tip = y_top + hgt + 2.0
    if n is None:
        n = max(2, int((x2 - x1) / 6.5) + 1)
    for k in range(n):
        xx = x1 + (x2 - x1) * k / (n - 1)
        s.arrow(xx, y_top + hgt, xx, y_tip, c, 0.25, 1.1, 0.5)
    if label:
        xc = 0.5 * (x1 + x2)
        if avoid is not None:
            # Beschriftung nicht vom Einzellastpfeil durchkreuzen lassen: in den breiteren freien Abschnitt schieben
            w = 0.44 * lsize * len(re.sub(r"[_^]\{([^}]*)\}", r"\1", label))
            if xc - w / 2 - 2.0 < avoid < xc + w / 2 + 2.0:
                for a_, b_ in sorted([(avoid, x2), (x1, avoid)], key=lambda ab: ab[0] - ab[1]):
                    if b_ - a_ >= w + 4.0:
                        xc = 0.5 * (a_ + b_)
                        break
        s.text(xc, y_top + hgt - 1.0, label, lsize, "middle", c)


# =================================================================== Systemskizze (a)
def fig_system():
    W, H = 156, 113
    s = SVG(W, H)
    sc = 4.0                        # 1:250  ->  1 m = 4 mm
    X0, Y0 = 13.0, 91.5
    X = lambda x: X0 + sc * x
    Y = lambda y: Y0 - sc * y
    yb = Y(B.h)
    # --- Lasten
    # Nutzlast
    streckenlast(s, X(0), X(B.LT), 24.5, 4.2, C_Q, C_QF, n=18, y_tip=34.1,
                 label=f"q_{{1,k}} = {de(B.qA, 1)} kN/m² · {de(B.eB)} m = {de(B.q1k)} kN/m  (Nutzlast Kat. D1, feldweise)",
                 lsize=2.5, avoid=X(B.xQ))
    # Eigengewicht
    streckenlast(s, X(0), X(B.LP1), 36.1, 4.2, C_G, C_GF, n=14, y_tip=yb - 0.5,
                 label=f"g_{{1,k}} = {de(B.g1k, 1)} kN/m", lsize=2.55, avoid=X(B.xQ))
    streckenlast(s, X(B.LP1), X(B.LT), 36.1, 4.2, C_G, C_GF, n=5, y_tip=yb - 0.5,
                 label=f"g_{{2,k}} = {de(B.g2k, 1)} kN/m", lsize=2.55)
    # Einzellast Q2
    s.arrow(X(B.xQ), 13.0, X(B.xQ), yb - 0.4, C_P, 0.6, 2.2, 0.5)
    s.text(X(B.xQ) + 1.6, 16.2, f"Q_{{2,k}} = {de(B.Q2k, 0)} kN", 2.7, "start", C_P, "bold", bg="#fff")
    # Wind
    xw1, xw2 = 3.0, 7.6
    s.rect(xw1, yb, xw2 - xw1, Y0 - yb, fill=C_WF, stroke=C_W, sw=0.25)
    for k in range(9):
        yy = yb + 2.0 + (Y0 - yb - 4.0) * k / 8
        s.arrow(xw2, yy, X(0) - 0.5, yy, C_W, 0.25, 1.1, 0.5)
    s.text(2.1, 0.5 * (yb + Y0), f"w_{{k}} = {de(B.wA)} · {de(B.eB)} = {de(B.wk)} kN/m", 2.45, "middle", C_W, rot=-90)
    # --- System
    s.line(X(0), Y(0), X(0), yb, C_S, 0.95)                         # Pos. 3
    s.line(X(0), yb, X(B.LT), yb, C_S, 0.95)                        # Pos. 1 + Pos. 2
    s.line(X(B.L1), Y(0) - 0.9, X(B.L1), yb + 2.1, C_S, 0.75)       # Pos. 4
    s.line(X(B.LT), Y(0) - 0.9, X(B.LT), yb + 2.1, C_S, 0.75)       # rechte Pendelstuetze
    s.circle(X(B.L1), yb + 1.2, 1.05)
    s.circle(X(B.LT), yb + 1.2, 1.05)
    s.circle(X(B.LP1), yb, 1.15)                                    # Gerbergelenk G
    s.ecke(X(0) + 0.45, yb + 0.45, 3.0)
    for xx in (0.0, B.L1, B.LT):
        s.gelenklager(X(xx), Y(0), 1.0)
    # Profilsymbole
    def I_sym(x, y, w=2.2, hh=2.8, rot=False):
        if not rot:
            s.line(x - w / 2, y - hh / 2, x + w / 2, y - hh / 2, C_S, 0.35)
            s.line(x - w / 2, y + hh / 2, x + w / 2, y + hh / 2, C_S, 0.35)
            s.line(x, y - hh / 2, x, y + hh / 2, C_S, 0.35)
        else:
            s.line(x - hh / 2, y - w / 2, x - hh / 2, y + w / 2, C_S, 0.35)
            s.line(x + hh / 2, y - w / 2, x + hh / 2, y + w / 2, C_S, 0.35)
            s.line(x - hh / 2, y, x + hh / 2, y, C_S, 0.35)
    I_sym(X(4.0), yb + 4.2)
    s.text(X(4.0) + 2.4, yb + 5.1, "Pos. 1:  HEB 450, S355", 2.75, "start", C_S, "bold")
    I_sym(X(B.L1 + B.a / 2) - 6.5, yb + 4.2)
    s.text(X(B.L1 + B.a / 2) - 4.3, yb + 5.1, "Pos. 1", 2.75, "start", C_S, "bold")
    I_sym(X(B.LP1 + 1.3), yb + 4.2)
    s.text(X(B.LP1 + 1.3) + 2.4, yb + 5.1, f"Pos. 2:  {B.STAHL2}", 2.75, "start", C_S, "bold")
    s.text(X(B.LP1 + 1.3) + 2.4, yb + 8.6, "(zu bemessen)", 2.3, "start", "#444")
    I_sym(X(0) + 4.0, Y(5.6), rot=True)
    s.text(X(0) + 6.2, Y(5.6) + 1.0, "Pos. 3", 2.75, "start", C_S, "bold")
    s.text(X(0) + 2.0, Y(5.6) + 4.6, "HEM 600, S355", 2.5, "start")
    I_sym(X(B.L1) + 4.0, Y(5.6), rot=True)
    s.text(X(B.L1) + 6.2, Y(5.6) + 1.0, "Pos. 4", 2.75, "start", C_S, "bold")
    s.text(X(B.L1) + 2.0, Y(5.6) + 4.6, "HEB 200, S235", 2.5, "start")
    s.text(X(B.LT) - 2.0, Y(5.6) + 1.0, "Pendelstütze", 2.5, "end", "#333")
    s.text(X(B.LT) - 2.0, Y(5.6) + 4.4, "(nicht zu bemessen)", 2.2, "end", "#555")
    # Punktbezeichnungen
    s.text(X(0) + 2.4, Y(0) - 1.6, "A", 3.0, "start", C_R, "bold")
    s.text(X(0) + 3.4, yb + 5.6, "E", 3.0, "start", C_R, "bold")
    s.text(X(B.L1) + 1.8, yb + 9.0, "B", 3.0, "start", C_R, "bold")
    s.text(X(B.LP1) - 1.2, yb + 4.1, "G", 3.0, "end", C_R, "bold")
    s.text(X(B.LT) - 1.6, yb + 9.0, "C", 3.0, "end", C_R, "bold")
    # x-Achse
    s.arrow(X(0) + 1.5, yb + 12.5, X(0) + 13.0, yb + 12.5, "#333", 0.3, 1.2)
    s.text(X(0) + 13.6, yb + 13.4, "x", 2.8, "start", "#333", italic=True)
    # Bemassung
    s.dim_h([X(0), X(B.xQ), X(B.L1), X(B.LP1), X(B.LT)], 7.5,
            [de(B.xQ), de(B.L1 - B.xQ), de(B.a), de(B.L2)], 2.7)
    s.dim_h([X(0), X(B.L1), X(B.LT)], Y0 + 11.5, [de(B.L1), de(B.a + B.L2)], 2.7)
    s.dim_h([X(0), X(B.LT)], Y0 + 18.5, [de(B.LT)], 2.7)
    s.dim_v([yb, Y(0)], X(B.LT) + 5.0, [de(B.h)], 2.7, side=1)
    return s.svg()


def fig_schnitte():
    W, H = 156, 38
    s = SVG(W, H)
    # Schnitt A-A
    def stuetze(x, halte, titel, lcr):
        s.line(x, 6, x, 31, C_S, 0.8)
        s.gelenklager(x, 31, 0.8)
        for yy in halte:
            s.line(x - 0.2, yy, x - 4.5, yy, C_S, 0.3)
            s.poly([(x - 0.5, yy), (x - 3.0, yy - 1.5), (x - 3.0, yy + 1.5)], fill="#fff", sw=0.3)
            s.line(x - 3.6, yy - 2.0, x - 3.6, yy + 2.0, C_S, 0.35)
        s.text(x - 14, 3.2, titel, 2.7, "start", C_S, "bold")
        s.text(x + 3.0, 20.5, lcr, 2.5, "start", "#333")
    stuetze(16, [6.4], "Schnitt A–A: Pos. 3", f"L_{{cr,z}} = {de(B.h)} m")
    stuetze(66, [6.4, 18.7], "Schnitt B–B: Pos. 4", f"L_{{cr,z}} = {de(B.h)}/2 = {de(B.h / 2)} m")
    s.text(69, 15.0, "Querfesthaltung mittig", 2.3, "start", "#555")
    # Querschnittsorientierung (Draufsicht)
    x0, y0 = 124, 18
    s.text(103, 3.2, "Stützenquerschnitt (Draufsicht)", 2.7, "start", C_S, "bold")
    s.line(x0 - 7, y0 - 6, x0 - 7, y0 + 6, C_S, 1.0)
    s.line(x0 + 7, y0 - 6, x0 + 7, y0 + 6, C_S, 1.0)
    s.line(x0 - 7, y0, x0 + 7, y0, C_S, 0.6)
    s.arrow(x0 - 16, y0, x0 + 18, y0, "#555", 0.25, 1.2)
    s.text(x0 + 18.5, y0 + 0.9, "z", 2.6, "start", "#333", italic=True)
    s.arrow(x0, y0 + 12, x0, y0 - 12.5, "#555", 0.25, 1.2)
    s.text(x0 + 1.0, y0 - 11.0, "y", 2.6, "start", "#333", italic=True)
    s.text(103, 33.2, "Steg in Rahmenebene →", 2.3, "start", "#333")
    s.text(103, 36.5, "Knicken in Rahmenebene um y–y", 2.3, "start", "#333")
    return s.svg()


# =================================================================== Lastfall-Skizzen
def _system_klein(s, X, Y, yb, grau=False):
    c = "#9a9a9a" if grau else C_S
    w = 0.35 if grau else 0.6
    s.line(X(0), Y(0), X(0), yb, c, w)
    s.line(X(0), yb, X(B.LT), yb, c, w)
    s.line(X(B.L1), Y(0), X(B.L1), yb + 1.2, c, w * 0.8)
    s.line(X(B.LT), Y(0), X(B.LT), yb + 1.2, c, w * 0.8)
    s.circle(X(B.L1), yb + 0.65, 0.6, stroke=c)
    s.circle(X(B.LT), yb + 0.65, 0.6, stroke=c)
    s.circle(X(B.LP1), yb, 0.65, stroke=c)
    for xx in (0.0, B.L1, B.LT):
        s.poly([(X(xx), Y(0)), (X(xx) - 1.5, Y(0) + 2.2), (X(xx) + 1.5, Y(0) + 2.2)], fill="#fff", stroke=c, sw=0.25)
    if not grau:
        s.ecke(X(0) + 0.3, yb + 0.3, 1.6)


def m_verlauf(L):
    """Momentenfunktionen fuer Lastset L (g1,qF,qK,g2P2,Q,w) -> dict mit Funktionen und Kennwerten."""
    RG = L["g2P2"] * B.L2 / 2
    r = B.rahmen(L["g1"], L["qF"], L["qK"], RG, L["Q"], L["w"])
    d = dict(L)
    d.update(r)
    d["RG"] = RG
    d["Cv"] = RG
    p = L["g1"] + L["qF"]

    def Mb(x):
        if x <= B.L1:
            return r["ME"] + r["Av"] * x - p * x * x / 2 - L["Q"] * max(0.0, x - B.xQ)
        u = B.LP1 - x
        return -(L["g1"] + L["qK"]) * u * u / 2 - RG * u

    def Mp2(sx):
        return L["g2P2"] * sx * (B.L2 - sx) / 2

    def Mc(y):
        return L["w"] * (B.h * y - y * y / 2)

    d["Mb"], d["Mp2"], d["Mc"] = Mb, Mp2, Mc
    return d


def m_auf_system(s, X, Y, yb, d, smax, beschr=True, fs=2.2, keys=None):
    """Zeichnet M-Linie auf das System (positiv = Zug unten bzw. innen)."""
    xs = [B.LP1 * k / 400 for k in range(401)]
    if B.xQ not in xs:
        xs.append(B.xQ)
    xs = sorted(xs)
    vals = [d["Mb"](x) for x in xs]
    mx = max(1e-9, max(abs(v) for v in vals),
             max(abs(d["Mp2"](B.L2 * k / 40)) for k in range(41)),
             max(abs(d["Mc"](B.h * k / 40)) for k in range(41)))
    f = smax / mx
    pts = [(X(0), yb)] + [(X(x), yb + f * v) for x, v in zip(xs, vals)] + [(X(B.LP1), yb)]
    s.poly(pts, fill=C_MF, stroke=C_M, sw=0.35)
    xs2 = [B.L2 * k / 80 for k in range(81)]
    if max(abs(d["Mp2"](x)) for x in xs2) > 1e-9:
        pts = [(X(B.LP1), yb)] + [(X(B.LP1 + x), yb + f * d["Mp2"](x)) for x in xs2] + [(X(B.LT), yb)]
        s.poly(pts, fill=C_MF, stroke=C_M, sw=0.35)
    ys = [B.h * k / 80 for k in range(81)]
    if max(abs(d["Mc"](y)) for y in ys) > 1e-9:
        pts = [(X(0), Y(0))] + [(X(0) + f * d["Mc"](y), Y(y)) for y in ys] + [(X(0), yb)]
        s.poly(pts, fill=C_MF, stroke=C_M, sw=0.35)
    return f


def fig_lastfall(titel, L, notiz, c_last):
    W, H = 156, 35.0
    s = SVG(W, H)
    sc = 1.72
    X0a, X0b = 8.0, 88.0
    yb = 13.0
    Y0 = yb + sc * B.h
    d = m_verlauf(L)
    # ---------- links: Belastung, Lagerkraefte, Wirkung
    X = lambda x: X0a + sc * x
    Y = lambda y: Y0 - sc * y
    _system_klein(s, X, Y, yb)
    yl = yb - 4.3
    if L["g1"]:
        streckenlast(s, X(0), X(B.LP1), yl, 2.0, C_G, C_GF, n=8, y_tip=yb - 0.3)
    if L["qF"] and L["qK"]:
        streckenlast(s, X(0), X(B.LP1), yl, 2.0, C_Q, C_QF, n=8, y_tip=yb - 0.3)
    elif L["qF"]:
        streckenlast(s, X(0), X(B.L1), yl, 2.0, C_Q, C_QF, n=6, y_tip=yb - 0.3)
    elif L["qK"]:
        streckenlast(s, X(B.L1), X(B.LP1), yl, 2.0, C_Q, C_QF, n=3, y_tip=yb - 0.3)
    if L["g2P2"]:
        cc, ff = (C_Q, C_QF) if c_last == "q" else (C_G, C_GF)
        streckenlast(s, X(B.LP1), X(B.LT), yl, 2.0, cc, ff, n=3, y_tip=yb - 0.3)
    if L["Q"]:
        s.arrow(X(B.xQ), yb - 7.8, X(B.xQ), yb - 0.3, C_P, 0.5, 1.4)
    if L["w"]:
        for k in range(5):
            yy = Y(0) - 1.0 - (Y0 - yb - 2.0) * k / 4
            s.arrow(X(0) - 4.8, yy, X(0) - 0.4, yy, C_W, 0.3, 1.0)
    s.text(0.3, 3.4, titel, 2.65, "start", C_S, "bold")
    t = [f"A_{{v}} = {de(d['Av'])} kN", f"B_{{v}} = {de(d['Bv'])} kN"]
    if abs(d["Cv"]) > 1e-6:
        t.append(f"C_{{v}} = {de(d['Cv'])} kN")
    if abs(d["HA"]) > 1e-6:
        t.append(f"A_{{h}} = {de(d['HA'])} kN")
    for k, tt in enumerate(t):
        s.text(X(1.0), yb + 4.6 + 3.1 * k, tt, 2.2, "start", C_R)
    for k, tt in enumerate(notiz):
        s.text(X(B.L1) + 1.4, yb + 5.0 + 3.1 * k, tt, 2.1, "start", "#333")
    # ---------- rechts: M-Linie
    X = lambda x: X0b + sc * x
    Y = lambda y: Y0 - sc * y
    _system_klein(s, X, Y, yb, grau=True)
    f = m_auf_system(s, X, Y, yb, d, 5.0)
    s.text(X0b - 1.0, 3.4, "M_{k}-Linie [kNm]", 2.5, "start", C_M, "bold")
    anno = []
    if abs(d["ME"]) > 1e-6:
        anno.append((X(0) + 1.0, yb + f * d["ME"] + 2.6, de(d["ME"]), "start"))
    xs = [B.L1 * k / 2000 for k in range(2001)]
    Mfeld = [d["Mb"](x) for x in xs]
    kmax = max(range(len(xs)), key=lambda k: Mfeld[k])
    if Mfeld[kmax] > 1e-6 and (abs(d["ME"]) < 1e-6 or Mfeld[kmax] > d["ME"] + 1e-6):
        anno.append((X(xs[kmax]), yb + f * Mfeld[kmax] + 2.6, de(Mfeld[kmax]), "middle"))
    MB = d["Mb"](B.L1)
    if abs(MB) > 1e-6:
        anno.append((X(B.L1) - 0.8, yb + f * MB - 0.7, de(MB), "end"))
    Mp2 = d["Mp2"](B.L2 / 2)
    if abs(Mp2) > 1e-6:
        anno.append((X(B.LP1 + B.L2 / 2), yb + f * Mp2 + 2.6, de(Mp2), "middle"))
    for (x, y, tt, an) in anno:
        s.text(x, y, tt, 2.15, an, C_M, bg="#fff")
    return s.svg()


# =================================================================== b) V- und M-Linie KF3
def fig_b():
    d = B.R["KF"][B.R["b_k"]]
    W, H = 156, 118
    s = SVG(W, H)
    sc = 5.2
    X0 = 16.0
    X = lambda x: X0 + sc * x
    # --- Belastungsskizze
    yb = 26.0
    s.line(X(0), yb, X(B.LP1), yb, C_S, 0.9)
    s.line(X(0), yb, X(0), yb + 12, C_S, 0.9)
    s.line(X(0), yb + 12, X(0), yb + 14.5, C_S, 0.5, dash="1,0.8")
    s.ecke(X(0) + 0.4, yb + 0.4, 2.2)
    s.poly([(X(B.L1), yb + 0.4), (X(B.L1) - 2.2, yb + 3.8), (X(B.L1) + 2.2, yb + 3.8)], fill="#fff", sw=0.3)
    s.circle(X(B.LP1), yb, 0.9)
    streckenlast(s, X(0), X(B.LP1), 13.0, 3.0, C_G, C_GF, n=12, y_tip=yb - 0.4,
                 label=f"g_{{1,d}} = 1,35·{de(B.g1k, 1)} = {fe(d['g1'])} kN/m", lsize=2.45, avoid=X(B.xQ))
    streckenlast(s, X(0), X(B.L1), 6.0, 3.0, C_Q, C_QF, n=9, y_tip=12.6,
                 label=f"q_{{d}} = 1,5·0,7·{de(B.q1k)} = {fe(d['qF'])} kN/m (nur Feld)", lsize=2.45, avoid=X(B.xQ))
    s.arrow(X(B.xQ), 1.5, X(B.xQ), yb - 0.4, C_P, 0.55, 1.8)
    s.text(X(B.xQ) + 1.4, 4.2, f"Q_{{2,d}} = 1,5·0,8·{de(B.Q2k, 0)} = {de(d['Q'], 1)} kN", 2.45, "start", C_P, "bold", bg="#fff")
    s.arrow(X(B.LP1), 10.5, X(B.LP1), yb - 1.0, C_R, 0.5, 1.6)
    s.text(X(B.LP1) - 1.2, 9.2, f"R_{{G,d}} = {de(d['RG'])} kN (aus Pos. 2)", 2.4, "end", C_R, bg="#fff")
    for k in range(3):
        yy = yb + 3 + 4 * k
        s.arrow(X(0) - 6, yy, X(0) - 0.4, yy, C_W, 0.3, 1.1)
    s.text(1.0, yb + 15.5, "w_{d} =", 2.4, "start", C_W)
    s.text(1.0, yb + 18.6, f"{fe(d['w'])} kN/m", 2.4, "start", C_W)
    s.text(X(0) + 1.5, yb + 7.5, f"M_{{E,d}} = {de(d['ME'])} kNm", 2.4, "start", C_M)
    s.text(X(0) + 1.5, yb + 10.8, f"A_{{v,d}} = {de(d['Av'])} kN", 2.4, "start", C_R)
    s.text(X(B.L1) + 2.0, yb + 4.0, "B", 2.6, "start", C_R, "bold")
    s.text(X(B.LP1) - 1.0, yb + 3.8, "G", 2.6, "end", C_R, "bold")
    s.text(X(0) - 1.0, yb - 1.0, "E", 2.6, "end", C_R, "bold")
    # --- Querkraftlinie
    y0v = 56.0
    fv = 8.0 / max(abs(d["Av"]), abs(d["Av"] - (d["g1"] + d["qF"]) * B.L1 - d["Q"]))
    pts = []
    xs = [B.L1 * k / 200 for k in range(201)]
    p = d["g1"] + d["qF"]
    for x in xs:
        if x < B.xQ:
            pts.append((X(x), y0v - fv * (d["Av"] - p * x)))
    pts.append((X(B.xQ), y0v - fv * (d["Av"] - p * B.xQ)))
    pts.append((X(B.xQ), y0v - fv * (d["Av"] - p * B.xQ - d["Q"])))
    pts.append((X(B.L1), y0v - fv * (d["Av"] - p * B.L1 - d["Q"])))
    VBr = d["g1"] * B.a + d["RG"]
    pts.append((X(B.L1), y0v - fv * VBr))
    pts.append((X(B.LP1), y0v - fv * d["RG"]))
    s.poly([(X(0), y0v)] + pts + [(X(B.LP1), y0v)], fill=C_VF, stroke=C_V, sw=0.4)
    s.line(X(0) - 2, y0v, X(B.LP1) + 2, y0v, C_S, 0.3)
    s.text(1.0, y0v - 3.5, "V_{z,d} [kN]", 2.6, "start", C_V, "bold")
    vlab = [(X(0) + 0.8, y0v - fv * d["Av"] - 0.8, de(d["Av"]), "start"),
            (X(B.xQ) - 0.8, y0v - fv * (d["Av"] - p * B.xQ) + 3.3, de(d["Av"] - p * B.xQ), "end"),
            (X(B.xQ) + 0.8, y0v - fv * (d["Av"] - p * B.xQ - d["Q"]) + 3.3, de(d["Av"] - p * B.xQ - d["Q"]), "start"),
            (X(B.L1) - 0.8, y0v - fv * (d["Av"] - p * B.L1 - d["Q"]) + 3.3, de(d["Av"] - p * B.L1 - d["Q"]), "end"),
            (X(B.L1) + 0.8, y0v - fv * VBr - 0.8, de(VBr), "start"),
            (X(B.LP1) + 0.8, y0v - fv * d["RG"] - 0.8, de(d["RG"]), "start")]
    for (x, y, t, an) in vlab:
        s.text(x, y, t, 2.3, an, C_V, bg="#fff")
    x0 = d["x0"]
    s.line(X(x0), y0v - 8, X(x0), 110, "#666", 0.25, dash="1.2,0.8")
    s.text(X(x0) + 0.8, y0v - 6.0, "V = 0", 2.3, "start", "#333")
    # --- Momentenlinie
    y0m = 81.0
    fm = 22.0 / max(d["Mmax"], abs(B.M_krag(B.L1, d)))
    xs = sorted(set([B.LP1 * k / 500 for k in range(501)] + [B.xQ, B.L1]))
    Mf = lambda x: B.M_field(x, d) if x <= B.L1 else B.M_krag(x, d)
    pts = [(X(x), y0m + fm * Mf(x)) for x in xs]
    s.poly([(X(0), y0m)] + pts + [(X(B.LP1), y0m)], fill=C_MF, stroke=C_M, sw=0.4)
    s.line(X(0) - 2, y0m, X(B.LP1) + 2, y0m, C_S, 0.3)
    s.text(1.0, y0m - 3.0, "M_{y,d} [kNm]", 2.6, "start", C_M, "bold")
    MB = B.M_krag(B.L1, d)
    mlab = [(X(0) + 0.8, y0m + fm * d["ME"] + 3.4, de(d["ME"]), "start"),
            (X(x0), y0m + fm * d["Mmax"] + 3.6, "max M = " + de(d["Mmax"]), "middle"),
            (X(B.xQ) + 1.0, y0m + fm * d["M_xQ"] + 3.4, de(d["M_xQ"]), "start"),
            (X(B.L1) + 0.8, y0m + fm * MB - 1.0, de(d.get("MB_hand", MB)), "start")]
    for (x, y, t, an) in mlab:
        s.text(x, y, t, 2.35, an, C_M, "bold" if "max" in t else "normal", bg="#fff")
    s.dim_h([X(0), X(x0)], 114.0, ["x_{0} = " + de(x0, 3) + " m"], 2.6)
    s.dim_h([X(x0), X(B.xQ), X(B.L1), X(B.LP1)], 114.0,
            [de(B.xQ - x0, 2), de(B.L1 - B.xQ), de(B.a)], 2.4)
    return s.svg()


# =================================================================== c) Freikoerperbild Kragarm + Pos. 2
def arc_arrow(s, cx, cy, r, a0, a1, c=C_M, w=0.45, head=1.4):
    n = 30
    pts = []
    for k in range(n + 1):
        t = math.radians(a0 + (a1 - a0) * k / n)
        pts.append((cx + r * math.cos(t), cy - r * math.sin(t)))
    s.poly(pts[:-2], close=False, stroke=c, sw=w)
    t = math.radians(a1)
    sgn = 1 if a1 > a0 else -1
    tx, ty = -math.sin(t) * sgn, -math.cos(t) * sgn
    xe, ye = pts[-1]
    s.arrow(xe - tx * head * 1.2, ye - ty * head * 1.2, xe, ye, c, w, head)


def fig_c_fb():
    KS = B.R["KS"]
    W, H = 156, 44
    s = SVG(W, H)
    sc = 6.0
    xB = 33.0
    X = lambda u: xB + sc * u
    yb = 25.0
    # Kragarm B-G
    s.line(X(0), yb, X(B.a), yb, C_S, 0.9)
    s.line(X(0), yb - 7, X(0), yb + 7, "#777", 0.3, dash="1,0.7")
    streckenlast(s, X(0), X(B.a), 13.0, 3.0, C_Q, C_QF, n=6, y_tip=yb - 0.4,
                 label=f"g_{{1,d}}+q_{{d}} = {fe(KS['g1'] + KS['qK'])} kN/m", lsize=2.4)
    s.arrow(X(B.a), 6.0, X(B.a), yb - 0.4, C_R, 0.5, 1.5)
    s.text(X(B.a) - 1.0, 7.0, "R_{G,d} = " + fe(KS["RG"], 3) + " kN", 2.4, "end", C_R, "bold")
    s.circle(X(B.a), yb, 0.9)
    s.arrow(X(0) + 1.6, yb + 10.5, X(0) + 1.6, yb + 0.6, C_V, 0.5, 1.4)
    s.text(X(0) + 2.8, yb + 10.0, "V_{B,r} = " + de(B.R["c_VBr"]) + " kN", 2.4, "start", C_V)
    arc_arrow(s, X(0), yb, 5.0, 115, 245, C_M, 0.45)
    s.text(X(0) - 6.2, yb + 1.0, "M_{B,d}", 2.5, "end", C_M, "bold")
    s.text(X(0) - 6.2, yb + 4.3, "= " + de(B.R["c_MB"]) + " kNm", 2.4, "end", C_M)
    s.text(X(0) - 1.0, yb - 1.3, "B", 2.6, "end", C_R, "bold")
    s.text(X(B.a), yb + 4.5, "G", 2.6, "middle", C_R, "bold")
    s.dim_h([X(0), X(B.a)], 41.0, [f"a = {de(B.a)} m"], 2.4)
    # Pos. 2
    x2 = X(B.a) + 12.0
    X2 = lambda u: x2 + sc * 0.95 * u
    s.line(X2(0), yb, X2(B.L2), yb, C_S, 0.9)
    streckenlast(s, X2(0), X2(B.L2), 13.0, 3.0, C_Q, C_QF, n=7, y_tip=yb - 0.4,
                 label=f"g_{{2,d}}+q_{{d}} = {fe(KS['g2'])} + {fe(KS['qP2'])} = {fe(KS['g2'] + KS['qP2'])} kN/m", lsize=2.4)
    for xx in (X2(0), X2(B.L2)):
        s.arrow(xx, yb + 9.5, xx, yb + 0.6, C_R, 0.5, 1.4)
    s.text(X2(0) + 1.2, yb + 9.0, f"R_{{G,d}} = {fe(KS['g2'] + KS['qP2'])}·{de(B.L2)}/2 = " + fe(KS["RG"], 3) + " kN", 2.3, "start", C_R)
    s.text(X2(B.L2), yb + 13.0, "C_{v,d}", 2.3, "middle", C_R)
    s.dim_h([X2(0), X2(B.L2)], 41.0, [f"L_{{2}} = {de(B.L2)} m (Pos. 2)"], 2.4)
    s.text(0.5, 3.0, "Kragarm B–G (Pos. 1)", 2.6, "start", C_S, "bold")
    s.text(x2, 3.0, "eingehängter Träger Pos. 2", 2.6, "start", C_S, "bold")
    return s.svg()


# =================================================================== c) Querschnitt + Spannungen
def fig_c():
    R = B.R
    P = B.HEB450
    W, H = 156, 84
    s = SVG(W, H)
    sc = 1.35          # mm Zeichnung pro cm  (1:7,4)
    cx, cy = 34.0, 43.0
    hh, bb, tw, tf = P["h"] * sc, P["b"] * sc, P["tw"] * sc, P["tf"] * sc
    top, bot = cy - hh / 2, cy + hh / 2
    s.rect(cx - bb / 2, top, bb, tf, fill="#d9d9d9", stroke=C_S, sw=0.35)
    s.rect(cx - bb / 2, bot - tf, bb, tf, fill="#d9d9d9", stroke=C_S, sw=0.35)
    s.rect(cx - tw / 2, top + tf, tw, hh - 2 * tf, fill="#d9d9d9", stroke=C_S, sw=0.35)
    r = P["r"] * sc
    for sx in (-1, 1):
        for sy in (-1, 1):
            x0 = cx + sx * tw / 2
            y0 = (top + tf) if sy < 0 else (bot - tf)
            s.it.append(f'<path d="M {x0:.3f} {y0 + (-sy) * r:.3f} A {r:.3f} {r:.3f} 0 0 {1 if sx * sy > 0 else 0} '
                        f'{x0 + sx * r:.3f} {y0:.3f} L {x0:.3f} {y0:.3f} Z" fill="#d9d9d9" stroke="none"/>')
    s.line(cx - bb / 2 - 3, cy, cx + bb / 2 + 3, cy, "#555", 0.2, dash="1.5,0.8")
    s.text(cx + bb / 2 + 3.2, cy + 0.9, "y", 2.6, "start", "#333", italic=True)
    s.arrow(cx, top - 3.5, cx, bot + 4.0, "#555", 0.2, 1.1)
    s.text(cx + 0.8, bot + 4.2, "z", 2.6, "start", "#333", italic=True)
    z1 = R["c_z1"] * sc
    for yy, lab in ((cy - z1, "1"), (cy + z1, "1'")):
        s.line(cx - 9, yy, cx + 9, yy, "#b3261e", 0.25, dash="1,0.6")
        s.text(cx - 9.5, yy + 0.9, lab, 2.4, "end", "#b3261e", "bold")
    s.text(cx - bb / 2 - 1, top + 1.5, "o", 2.6, "end", C_S, "bold")
    s.text(cx - bb / 2 - 1, bot - 0.2, "u", 2.6, "end", C_S, "bold")
    s.text(cx, 3.5, "HEB 450, S355", 2.7, "middle", C_S, "bold")
    s.text(cx, 82.0, "Punkt 1/1': d/2 = 17,2 cm (Ausrundungsbeginn)", 2.2, "middle", "#b3261e")
    # Masse
    s.dim_v([top, bot], cx - bb / 2 - 7.5, ["h = 450"], 2.3, side=-1)
    # --- sigma
    sx0 = 88.0
    fs = 13.0 / R["c_sig_I"]
    so = R["c_sig_I"]
    s.line(sx0, top - 2, sx0, bot + 2, C_S, 0.3)
    s.poly([(sx0, top), (sx0 + fs * so, top), (sx0 - fs * so, bot), (sx0, bot)], fill=C_MF, stroke=C_M, sw=0.35)
    s.line(sx0, cy, sx0, cy, C_S, 0.3)
    s.text(sx0 + fs * so, top - 1.4, "σ_{o} = +" + de(R["c_sig"]) + " (Zug)", 2.35, "middle", C_M)
    s.text(sx0 - fs * so, bot + 3.8, "σ_{u} = −" + de(R["c_sig"]) + " (Druck)", 2.35, "middle", C_M)
    s1 = R["c_sig1"]
    s.line(sx0, cy - z1, sx0 + fs * s1, cy - z1, "#b3261e", 0.3, dash="1,0.6")
    s.line(sx0, cy + z1, sx0 - fs * s1, cy + z1, "#b3261e", 0.3, dash="1,0.6")
    s.text(sx0 + fs * s1 + 0.8, cy - z1 + 3.0, "σ_{1} = +" + de(s1), 2.3, "start", "#b3261e")
    s.text(sx0 - fs * s1 - 0.8, cy + z1 - 1.2, "σ_{1'} = −" + de(s1), 2.3, "end", "#b3261e")
    s.text(sx0, 3.5, "σ_{x} [kN/cm²]", 2.6, "middle", C_M, "bold")
    s.text(sx0, 6.9, f"M_{{y,d}} = {de(R['c_MB'])} kNm", 2.25, "middle", "#333")
    # --- tau
    tx0 = 131.0
    ft = 10.0 / R["c_tau"]
    s.line(tx0, top - 2, tx0, bot + 2, C_S, 0.3)
    pts = []
    zw = P["h"] / 2 - P["tf"]
    n = 60
    for k in range(n + 1):
        z = -zw + 2 * zw * k / n
        Sz = P["Sy"] - P["tw"] * z * z / 2
        tau = R["c_V"] * Sz / (P["Iy"] * P["tw"])
        pts.append((tx0 + ft * tau, cy + z * sc))
    s.poly([(tx0, cy - zw * sc)] + pts + [(tx0, cy + zw * sc)], fill=C_VF, stroke=C_V, sw=0.35)
    # Flansch (klein)
    for sy in (-1, 1):
        yy = cy + sy * (P["h"] / 2 - P["tf"] / 2) * sc
        s.line(tx0, yy, tx0 + 1.2, yy, C_V, 0.6)
    s.text(tx0 + ft * R["c_tau"] + 0.8, cy + 0.9, "τ_{max} = " + de(R["c_tau"]), 2.35, "start", C_V)
    s.text(tx0 + ft * R["c_tau1"] + 0.8, cy - z1 + 0.9, "τ_{1} = " + de(R["c_tau1"]), 2.3, "start", "#b3261e")
    s.text(tx0, 3.5, "τ_{xz} [kN/cm²]", 2.6, "middle", C_V, "bold")
    s.text(tx0, 6.9, f"V_{{z,d}} = {de(R['c_V'])} kN", 2.25, "middle", "#333")
    return s.svg()


# =================================================================== d) Pos. 2: System, Schnittgroessen, Querschnitt
def _loslager(s, x, y, sc=1.0, r=0.9):
    """Verschiebliches Gelenklager (Dreieck, Rollenspalt, Schraffur)."""
    s.circle(x, y, r * sc)
    s.poly([(x, y + r * sc), (x - 2.6 * sc, y + 4.2 * sc), (x + 2.6 * sc, y + 4.2 * sc)], fill="#fff", sw=0.3)
    yl = y + 5.1 * sc
    s.line(x - 3.8 * sc, yl, x + 3.8 * sc, yl, C_S, 0.35)
    for k in range(6):
        xx = x - 3.6 * sc + k * 1.4 * sc
        s.line(xx + 1.0 * sc, yl, xx, yl + 1.3 * sc, C_S, 0.22)


def _mm(v):
    if abs(v - round(v)) < 1e-9:
        return de(v, 0)
    return de(v, 1) if abs(v * 10 - round(v * 10)) < 1e-9 else de(v, 2)


def fig_d_system():
    W, H = 156, 49
    s = SVG(W, H)
    # --- links: Lage von Pos. 2 im Gesamtsystem
    sc1 = 58.0 / B.LT
    X = lambda u: 4.0 + sc1 * u
    Y0 = 38.0
    Y = lambda v: Y0 - sc1 * v
    yb = Y(B.h)
    s.text(1.0, 3.5, "Lage im Gesamtsystem", 2.6, "start", C_S, "bold")
    _system_klein(s, X, Y, yb, grau=True)
    s.line(X(B.LP1), yb, X(B.LT), yb, C_R, 1.3)
    s.circle(X(B.LP1), yb, 0.75, stroke=C_R)
    s.text(0.5 * (X(B.LP1) + X(B.LT)), yb - 2.0, "Pos. 2", 2.5, "middle", C_R, "bold")
    s.text(0.5 * (X(0) + X(B.L1)), yb - 2.0, "Pos. 1", 2.3, "middle", "#8a8a8a")
    s.text(X(B.LP1), yb + 4.2, "G", 2.4, "middle", C_R, "bold")
    s.text(X(B.LT) + 1.3, yb + 4.2, "C", 2.4, "start", C_R, "bold")
    # --- rechts: herausgeloester Einfeldtraeger mit charakteristischen Lasten
    X2 = lambda u: 80.0 + 66.0 / B.L2 * u
    yb2 = 26.5
    s.text(70.0, 3.5, "Statisches System Pos. 2 (charakteristische Lasten)", 2.6, "start", C_S, "bold")
    streckenlast(s, X2(0), X2(B.L2), 6.5, 3.4, C_Q, C_QF, n=9, y_tip=15.2,
                 label=f"q_{{1,k}} = {de(B.qA, 1)} · {de(B.eB)} = {de(B.q1k)} kN/m (Nutzlast Kat. D1)", lsize=2.3)
    streckenlast(s, X2(0), X2(B.L2), 15.8, 3.4, C_G, C_GF, n=9, y_tip=yb2 - 0.5,
                 label=f"g_{{2,k}} = {de(B.g2k, 1)} kN/m (Eigengewicht Pos. 2)", lsize=2.3)
    s.line(X2(0), yb2, X2(B.L2), yb2, C_S, 0.9)
    s.gelenklager(X2(0), yb2, 0.8)
    _loslager(s, X2(B.L2), yb2, 0.8)
    s.text(X2(0) - 3.6, yb2 + 2.6, "G", 2.6, "end", C_R, "bold")
    s.text(X2(B.L2) + 3.6, yb2 + 2.6, "C", 2.6, "start", C_R, "bold")
    s.text(X2(0) - 3.5, yb2 + 9.6, "Gerbergelenk (Kragarmende Pos. 1)", 2.1, "start", "#444")
    s.text(X2(B.L2) + 3.5, yb2 + 9.6, "Pendelstütze", 2.1, "end", "#444")
    s.dim_h([X2(0), X2(B.L2)], 46.5, [f"L_{{2}} = {de(B.L2)} m"], 2.4)
    return s.svg()


def fig_d_schnitt(v):
    """Bemessungslast, Auflagerkraefte, V- und M-Verlauf von Pos. 2 (v: notierte Handwerte)."""
    W, H = 156, 81
    s = SVG(W, H)
    L = B.L2
    X = lambda u: 31.0 + 102.0 / L * u
    yb = 17.0
    streckenlast(s, X(0), X(L), 5.0, 3.4, C_Q, C_QF, n=12, y_tip=yb - 0.5,
                 label=f"q_{{d}} = 1,35 · {de(B.g2k, 1)} + 1,5 · {de(B.q1k)} = {fe(v['qd'])} kN/m", lsize=2.4)
    s.line(X(0), yb, X(L), yb, C_S, 0.9)
    s.circle(X(0), yb, 0.8)
    s.circle(X(L), yb, 0.8)
    for xx in (X(0), X(L)):
        s.arrow(xx, yb + 8.0, xx, yb + 1.0, C_R, 0.5, 1.4)
    s.text(X(0) - 1.4, yb + 7.2, f"G_{{v,d}} = {de(v['Vd'])} kN", 2.35, "end", C_R)
    s.text(X(L) + 1.4, yb + 7.2, f"C_{{v,d}} = {de(v['Vd'])} kN", 2.35, "start", C_R)
    s.text(X(0) - 1.4, yb - 0.8, "G", 2.6, "end", C_R, "bold")
    s.text(X(L) + 1.4, yb - 0.8, "C", 2.6, "start", C_R, "bold")
    # Querkraft
    y0v = 38.0
    fv = 8.0 / v["Vd"]
    s.text(1.0, y0v - 4.0, "V_{z,d} [kN]", 2.6, "start", C_V, "bold")
    s.poly([(X(0), y0v), (X(0), y0v - fv * v["Vd"]), (X(L), y0v + fv * v["Vd"]), (X(L), y0v)],
           fill=C_VF, stroke=C_V, sw=0.4)
    s.line(X(0) - 2, y0v, X(L) + 2, y0v, C_S, 0.3)
    s.text(X(0) + 1.0, y0v - fv * v["Vd"] - 0.8, "+" + de(v["Vd"]), 2.35, "start", C_V)
    s.text(X(L) - 1.0, y0v + fv * v["Vd"] + 3.1, "−" + de(v["Vd"]), 2.35, "end", C_V)
    # Moment (positiv nach unten wie in b))
    y0m = 53.0
    fm = 15.0 / v["Md"]
    s.text(1.0, y0m - 3.0, "M_{y,d} [kNm]", 2.6, "start", C_M, "bold")
    pts = []
    for k in range(101):
        x = L * k / 100
        pts.append((X(x), y0m + fm * v["qd"] * x * (L - x) / 2))
    s.poly([(X(0), y0m)] + pts + [(X(L), y0m)], fill=C_MF, stroke=C_M, sw=0.4)
    s.line(X(0) - 2, y0m, X(L) + 2, y0m, C_S, 0.3)
    for xx in (L / 4, 3 * L / 4):
        yy = y0m + fm * v["M4"]
        s.line(X(xx), y0m, X(xx), yy, C_M, 0.22, dash="0.8,0.6")
        s.text(X(xx), yy + 3.4, de(v["M4"]), 2.3, "middle", C_M)
    s.text(X(L / 2), y0m + 15.0 + 3.6, "max M = " + de(v["Md"]), 2.45, "middle", C_M, "bold")
    s.line(X(L / 2), yb + 3.0, X(L / 2), y0m + 15.0, "#666", 0.25, dash="1.2,0.8")
    s.text(X(L / 2) + 0.9, y0v - 1.4, "V = 0", 2.3, "start", "#333")
    s.dim_h([X(0), X(L / 4), X(L / 2), X(3 * L / 4), X(L)], 77.5, [fe(L / 4, 3)] * 4, 2.35)
    return s.svg()


def fig_d_qs():
    """Gewaehltes Profil: Querschnitt mit Massen und c-Werten, plastische Spannungsverteilung."""
    w = B.R["d_wahl"]
    W, H = 156, 73
    s = SVG(W, H)
    k = 54.0 / w["h"]
    cx, cy = 42.0, 38.0
    hh, bb, tw, tf, r = (w[n] * k for n in ("h", "b", "tw", "tf", "r"))
    top, bot = cy - hh / 2, cy + hh / 2
    Lx, Rx = cx - bb / 2, cx + bb / 2

    def bogen(xc, yc, a0, a1, n=8):
        return [(xc + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                 yc + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    pts = [(Lx, top), (Rx, top), (Rx, top + tf)]
    pts += bogen(cx + tw / 2 + r, top + tf + r, -90, -180)
    pts += bogen(cx + tw / 2 + r, bot - tf - r, 180, 90)
    pts += [(Rx, bot - tf), (Rx, bot), (Lx, bot), (Lx, bot - tf)]
    pts += bogen(cx - tw / 2 - r, bot - tf - r, 90, 0)
    pts += bogen(cx - tw / 2 - r, top + tf + r, 0, -90)
    pts += [(Lx, top + tf)]
    s.poly(pts, fill="#d9d9d9", stroke=C_S, sw=0.35)
    s.line(Lx - 3, cy, Rx + 3, cy, "#555", 0.2, dash="1.5,0.8")
    s.text(Rx + 3.3, cy + 0.9, "y", 2.6, "start", "#333", italic=True)
    s.text(1.0, 3.5, f"{w['ser']} {w['size']}, {B.STAHL2}", 2.7, "start", C_S, "bold")
    # Masse
    s.dim_v([top, bot], Lx - 6.5, [f"h = {_mm(w['h'])}"], 2.3, side=-1)
    s.dim_h([Lx, Rx], bot + 5.5, [f"b = {_mm(w['b'])}"], 2.3)
    xl = Rx + 7.0
    s.line(Rx - 3.0, top + tf / 2, xl - 0.6, top + tf / 2, "#444", 0.2)
    s.text(xl, top + tf / 2 + 0.8, f"t_{{f}} = {_mm(w['tf'])}", 2.3, "start", "#222")
    s.line(cx + tw / 2, cy + 9.0, xl - 0.6, cy + 9.0, "#444", 0.2)
    s.text(xl, cy + 9.8, f"t_{{w}} = {_mm(w['tw'])}", 2.3, "start", "#222")
    fx, fy_ = cx + tw / 2 + r - r * math.cos(math.radians(45)), bot - tf - r + r * math.sin(math.radians(45))
    s.line(fx, fy_, xl - 0.6, bot - tf - 3.0, "#444", 0.2)
    s.text(xl, bot - tf - 2.2, f"r = {_mm(w['r'])}", 2.3, "start", "#222")
    # c-Werte fuer die Klassifizierung (rot)
    cr = "#b3261e"
    yc = top - 2.4
    x1, x2 = cx + tw / 2 + r, Rx
    s.line(x1, yc, x2, yc, cr, 0.25)
    for xx in (x1, x2):
        s.line(xx, yc - 1.2, xx, top - 0.3, cr, 0.2)
        s.line(xx - 0.7, yc + 0.7, xx + 0.7, yc - 0.7, cr, 0.35)
    s.text(0.5 * (x1 + x2), yc - 0.9, f"c_{{f}} = {de(w['cf'], 2)}", 2.2, "middle", cr)
    xw = cx - tw / 2 - 2.4
    y1, y2 = top + tf + r, bot - tf - r
    s.line(xw, y1, xw, y2, cr, 0.25)
    for yy in (y1, y2):
        s.line(xw - 1.2, yy, cx - tw / 2 - 0.2, yy, cr, 0.2)
        s.line(xw - 0.7, yy + 0.7, xw + 0.7, yy - 0.7, cr, 0.35)
    s.text(xw - 1.0, cy - 7.0, "c_{w} =", 2.2, "end", cr)
    s.text(xw - 1.0, cy - 4.0, de(w["cw"], 1), 2.2, "end", cr)
    # plastische Spannungsverteilung
    sx, wb = 112.0, 15.0
    fy = B.R["fy2"]
    s.text(sx, 3.5, "σ_{x} bei M_{pl,y} (QK 1)", 2.6, "middle", C_S, "bold")
    s.line(sx, top - 2.5, sx, bot + 2.5, C_S, 0.3)
    s.rect(sx - wb, top, wb, hh / 2, fill=C_VF, stroke=C_V, sw=0.35)
    s.rect(sx, cy, wb, hh / 2, fill=C_MF, stroke=C_M, sw=0.35)
    s.line(sx - wb, top, sx + wb, bot, "#555", 0.3, dash="1.2,0.8")
    s.line(cx + bb / 2 + 22, cy, sx + wb + 1.5, cy, "#555", 0.2, dash="1.5,0.8")
    s.text(sx - 1.0, top - 1.4, f"−f_{{y}} = −{de(fy, 1)} kN/cm² (Druck)", 2.3, "end", C_V)
    s.text(sx + 1.0, bot + 3.6, f"+f_{{y}} = +{de(fy, 1)} kN/cm² (Zug)", 2.3, "start", C_M)
    s.text(sx + 1.5, top + 5.0, "– – elastisch (M_{el})", 2.1, "start", "#555")
    s.text(sx + wb + 2.0, cy - 1.0, "Nulllinie", 2.1, "start", "#555")
    s.text(sx + wb + 2.0, cy + 2.0, "= Schwerachse", 2.1, "start", "#555")
    return s.svg()


# =================================================================== e) Knickfiguren Pos. 4
def fig_e():
    W, H = 156, 64
    s = SVG(W, H)
    def stab(x, y0, y1, wellen, titel, unter, halte_mitte=False):
        L = y1 - y0
        s.line(x, y0, x, y1, "#aaa", 0.3, dash="1.2,0.8")
        pts = []
        for k in range(101):
            t = k / 100
            pts.append((x + 4.2 * math.sin(math.pi * wellen * t), y0 + L * t))
        s.poly(pts, close=False, stroke=C_M, sw=0.6)
        s.circle(x, y0, 0.8)
        s.gelenklager(x, y1, 0.75)
        s.line(x - 3, y0 - 1, x + 3, y0 - 1, C_S, 0.35)
        s.arrow(x, y0 - 8, x, y0 - 1.2, C_P, 0.5, 1.4)
        if halte_mitte:
            ym = y0 + L / 2
            s.line(x - 0.3, ym, x - 5, ym, C_S, 0.3)
            s.poly([(x - 0.6, ym), (x - 3.0, ym - 1.4), (x - 3.0, ym + 1.4)], fill="#fff", sw=0.3)
            s.line(x - 3.6, ym - 1.9, x - 3.6, ym + 1.9, C_S, 0.35)
        s.text(x, 3.0, titel, 2.6, "middle", C_S, "bold")
        for k, u in enumerate(unter):
            s.text(x + 7, 22 + 3.6 * k, u, 2.35, "start", "#333")
    stab(22, 12, 58, 1, "Knicken um y–y (in Rahmenebene)",
         ["Eulerfall 2: β = 1,0", f"L_{{cr,y}} = 1,0 · {de(B.h)} = {de(B.h)} m"])
    stab(98, 12, 58, 2, "Knicken um z–z (quer zur Ebene)",
         ["Querfesthaltung in Stützenmitte", f"L_{{cr,z}} = {de(B.h)}/2 = {de(B.h / 2)} m"], halte_mitte=True)
    s.text(22 + 1.5, 9.8, "N_{c,Ed}", 2.3, "start", C_P)
    s.text(98 + 1.5, 9.8, "N_{c,Ed}", 2.3, "start", C_P)
    return s.svg()


# =================================================================== f) Rahmenknicken + BDK
def fig_f_system():
    W, H = 156, 54
    s = SVG(W, H)
    sc = 2.4
    X0, Y0 = 18.0, 44.0
    X = lambda x: X0 + sc * x
    Y = lambda y: Y0 - sc * y
    yb = Y(B.h)
    _system_klein(s, X, Y, yb, grau=True)
    # Knickfigur (verschieblich)
    dlt = 6.0
    pts = []
    for k in range(41):
        t = k / 40
        u = dlt * (1.5 * t - 0.5 * t ** 3) / 1.0
        pts.append((X(0) + u, Y(B.h * t)))
    s.poly(pts, close=False, stroke=C_M, sw=0.6)
    s.line(X(0) + dlt, yb, X(B.LT) + dlt, yb, C_M, 0.6)
    s.line(X(B.L1), Y(0), X(B.L1) + dlt, yb, C_M, 0.6)
    s.line(X(B.LT), Y(0), X(B.LT) + dlt, yb, C_M, 0.6)
    s.arrow(X(0) + dlt + 1, yb - 3.0, X(0) + dlt + 8, yb - 3.0, C_M, 0.35, 1.1)
    s.text(X(0) + dlt + 9, yb - 2.2, "Δ", 2.8, "start", C_M, "bold")
    for xx, lab in ((0.0, "N_{S}"), (B.L1, "N_{P,4} = B_{v}"), (B.LT, "N_{P,r} = C_{v}")):
        s.arrow(X(xx) + dlt, yb - 9.5, X(xx) + dlt, yb - 1.0, C_P, 0.5, 1.3)
        s.text(X(xx) + dlt + 1.2, yb - 7.0, lab, 2.4, "start", C_P)
    s.text(X(0), Y(0) + 6.2, "Pos. 3", 2.3, "middle", C_S, "bold")
    s.text(X(B.L1), Y(0) + 6.2, "Pos. 4", 2.3, "middle", "#333")
    s.text(X(B.LT), Y(0) + 6.2, "Pendelstütze", 2.3, "middle", "#333")
    xt = 112.0
    zeilen = ["Pos. 3: Rahmenstiel HEM 600,", "unten gelenkig, oben biegesteif",
              "Riegel Pos. 1 (HEB 450), in B gelenkig:", "Drehfeder C_{R} = 3·EI_{R}/L_{R}",
              "Pendelstützen: Abtriebskraft", "(B_{v} + C_{v})·Δ/h wirkt auf den Rahmen"]
    for k, z in enumerate(zeilen):
        s.text(xt, 20.0 + 3.6 * k + (1.2 if k in (2, 4) else 0), z, 2.25, "start", "#333")
    s.text(1.0, 3.0, "Verschiebliche Knickfigur in Rahmenebene (Stockwerksknicken)", 2.7, "start", C_S, "bold")
    return s.svg()


def fig_f_mlinie():
    W, H = 156, 58
    s = SVG(W, H)
    R = B.R
    d3 = R["KP"]["K3"]
    # M-Linie Stuetze
    x0, y0, y1 = 22.0, 52.0, 10.0
    hpx = y0 - y1
    s.line(x0, y0, x0, y1, C_S, 0.7)
    s.gelenklager(x0, y0, 0.7)
    fm = 22.0 / d3["M"]
    pts = [(x0, y0)]
    for k in range(61):
        t = k / 60
        yy = B.h * t
        pts.append((x0 + fm * d3["w"] * (B.h * yy - yy * yy / 2), y0 - hpx * t))
    pts.append((x0, y1))
    s.poly(pts, fill=C_MF, stroke=C_M, sw=0.4)
    s.line(x0, y0 - hpx / 2, x0 + fm * 0.75 * d3["M"], y0 - hpx / 2, C_M, 0.25, dash="1,0.6")
    s.text(x0 + fm * d3["M"] + 1, y1 + 1.0, "M_{E,d} = " + de(d3["M"]) + " kNm (Zug innen)", 2.3, "start", C_M)
    s.text(x0 + fm * 0.75 * d3["M"] + 1, y0 - hpx / 2 + 0.9, "M_{s} = 0,75·M_{E,d}", 2.3, "start", C_M)
    s.text(x0 - 2, y0 - hpx / 2, "Pos. 3", 2.4, "end", C_S, "bold")
    s.text(2, 4.0, "M_{y}-Linie Pos. 3 (K3)", 2.7, "start", C_S, "bold")
    s.text(x0 + 2, y0 - 1.0, "ψ = 0", 2.3, "start", "#333")
    # Querschnitt BDK
    cx, cy = 118.0, 31.0
    hh, bb = 31.0, 15.25
    # Draufsicht: Flansche links/rechts, Steg horizontal (Wind von links)
    s.rect(cx - hh / 2, cy - bb / 2, 2.0, bb, fill="#d9d9d9", stroke=C_S, sw=0.3)
    s.rect(cx + hh / 2 - 2.0, cy - bb / 2, 2.0, bb, fill="#d9d9d9", stroke=C_S, sw=0.3)
    s.rect(cx - hh / 2 + 2.0, cy - 0.55, hh - 4.0, 1.1, fill="#d9d9d9", stroke=C_S, sw=0.3)
    for k in range(4):
        yy = cy - bb / 2 + 1.5 + k * (bb - 3) / 3
        s.arrow(cx - hh / 2 - 9, yy, cx - hh / 2 - 0.4, yy, C_W, 0.3, 1.1)
    s.text(cx - hh / 2 - 10.5, cy + 0.9, "Wind w", 2.4, "end", C_W, "bold")
    s.circle(cx, cy, 0.6, fill=C_S)
    s.text(cx + 1.0, cy - 1.4, "M", 2.3, "start", "#333")
    s.dim_h([cx - hh / 2, cx], cy + bb / 2 + 4.0, [""], 2.3)
    s.text(cx - hh / 4, cy + bb / 2 + 8.0, "z_{p} = −h/2 = −31 cm", 2.3, "middle", "#111")
    s.text(cx - hh / 2 + 1.0, cy - bb / 2 - 2.6, "Druckflansch (außen)", 2.3, "middle", C_M)
    s.text(cx + hh / 2 - 1.0, cy - bb / 2 - 2.6, "Zugflansch (innen)", 2.3, "middle", "#333")
    s.text(cx, 4.0, "Lastangriff am Druckgurt (Draufsicht)", 2.6, "middle", C_S, "bold")
    s.text(cx, 55.0, "→ destabilisierend: z_{p} < 0", 2.4, "middle", C_M)
    return s.svg()


if __name__ == "__main__":
    print(len(fig_system()), len(fig_b()), len(fig_c()))
