# Hausübung bi3 – Grundlagen Stahlbau 2026/27 (Matrikelnummer 3909852)

Vollständige Ausarbeitung der Stahlkonstruktion (Prof. Dr.-Ing. T. Wanzek, TH Nürnberg) als
**Vorlage zum handschriftlichen Abschreiben** – das Ergebnis ist `../Hausuebung_Stahlbau_3909852.pdf`
(Seiten 5–20, Fortsetzung der vierseitigen Aufgabenstellung, rechter Prüfrand frei).

| Teil | Inhalt | Kernergebnis |
|---|---|---|
| a) | maßstäbliche Systemskizze 1:250 | – |
| Lastfälle | char. Auflagerkräfte A_v (Frage 4) | 58,36 / −17,16 / 53,61 / 34,02 / −30,95 kN |
| b) | max. Feldmoment Pos. 1 (Wind leitend!) | 1303,74 kNm bei x₀ = 6,950 m, η = 0,922 (plastisch, QK 1) |
| c) | Stütze B: M = −1293,13 kNm, V = 354,39 kN | elastisch σ = ±36,42 (η = 1,026 ✗), σ_v = 29,51 kN/cm²; plastisch η_M = 0,915, η_V = 0,217 |
| d) | Pos. 2, S460, M = 229,55 kNm | **IPE 300**, plastisch, η = 0,794 |
| e) | Pos. 4, N = 621,36 kN | N_b,y,Rd = 694,93 kN, N_b,z,Rd = 796,26 kN, η = 0,894 |
| f) | Bonus Pos. 3 | L_cr,y = 104,52 m, M_cr = 2077,44 kNm, η = 0,999 |

## Dateien

- `berechnung.py` – Handrechnung aller Werte (`python3 berechnung.py` druckt einen Bericht)
- `fe_kontrolle.py` – unabhängige Stabwerkskontrolle (2D-FE inkl. Knick-Eigenwert)
- `svg_figs.py` – alle Abbildungen, maßstäblich als SVG
- `vorlage.html`, `stil.css` – Text der Ausarbeitung mit Platzhaltern
- `build.py` + `pdf.js` – erzeugen die PDF; prüfen Formelfehler, Seiten- und Breitenüberlauf

Neu erzeugen: `npm install && pip install numpy scipy && python3 build.py`
