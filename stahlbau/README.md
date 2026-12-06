# Hausübung bi3 – Grundlagen Stahlbau 2026/27

Vollständige Ausarbeitung der Stahlkonstruktion (Prof. Dr.-Ing. T. Wanzek, TH Nürnberg) als
**Vorlage zum handschriftlichen Abschreiben** – je Matrikelnummer eine PDF im Hauptordner
(Seiten 5–22, Fortsetzung der vierseitigen Aufgabenstellung, rechter Prüfrand frei):

- `../Hausuebung_Stahlbau_3893733.pdf`
- `../Hausuebung_Stahlbau_3909852.pdf`

## Ergebnisse

| Teil | Größe | 3893733 | 3909852 |
|---|---|---|---|
| Lastfälle | A_v LF 1–5 [kN] (Frage 4) | 47,26 / −17,55 / 48,09 / 27,48 / −36,31 | 58,36 / −17,16 / 53,61 / 34,02 / −30,95 |
| b) | max. Feldmoment (KF3, Wind leitend) | 1156,01 kNm bei x₀ = 5,356 m, η = 0,818 | 1346,46 kNm bei x₀ = 7,270 m, η = 0,952 |
| c) | Stütze B: M / V | −1262,67 kNm / 358,79 kN | −1293,13 kNm / 354,39 kN |
| c) | σ_Rand / σ_v / η_V / η_M | ±35,56 (η = 1,002 ✗) / 28,93 kN/cm² / 0,220 / 0,893 | ±36,42 (η = 1,026 ✗) / 29,51 kN/cm² / 0,217 / 0,915 |
| d) | Pos. 2 (Einfeldträger, mit Skizzen d1–d5) | S420, M = 201,86 kNm, V = 109,11 kN → **IPE 270** plastisch, η_M = 0,993, η_V = 0,203 | S460, M = 229,55 kNm, V = 113,36 kN → **IPE 300** plastisch, η_M = 0,794, η_V = 0,166 |
| e) | Pos. 4 (HEB 200) | N = 626,59 kN, N_b,y,Rd = 714,79, N_b,z,Rd = 814,73, η = 0,877 | N = 621,37 kN, N_b,y,Rd = 694,93, N_b,z,Rd = 796,21, η = 0,894 |
| f) | Bonus Pos. 3 (HEM 600) | N = 192,73 kN, L_cr,y = 103,06 m, M_cr = 3346,69 kNm, η = 0,823 / 0,505 | N = 217,74 kN, L_cr,y = 99,53 m, M_cr = 3283,07 kNm, η = 0,888 / 0,507 |

**Kontrolle gegen die offizielle Ergebnistabelle** (eLearning, Stand 08.11.2026, Zeile 70 = 3893733):
alle 13 Tabellenwerte werden mit Abweichungen ≤ 1 % getroffen (die meisten < 0,1 %). Daraus folgt
der Berechnungsansatz für beide Matrikelnummern:

- jeder ständige Lastfall für sich: g₂ mit γ_G,inf = 1,00, wo er günstig wirkt (Feldmoment b), Druckkraft Pos. 3 in f));
- Nutzlast feldweise, Wind als Leit- und Begleiteinwirkung;
- f): ζ = 1,77, z_p = −h/2, C_my = C_mLT = 1,0, χ_LT nach 6.3.2.3 (Linie c), β = β₀·√(1+n) für den ungünstigsten Fall.

## Dateien

- `daten.py` – Aufgabenwerte je Matrikelnummer (und Referenzwerte der Ergebnistabelle, soweit bekannt)
- `berechnung.py` – exakte Berechnung aller Werte (Lastfälle, Kombinationen, Nachweise)
- `handrechnung.py` – Taschenrechner-Kette: jeder notierte Wert wird kaufmännisch gerundet und genau so
  weiterverwendet, damit jede Zeile der PDF aus den davor notierten Zahlen nachrechenbar ist
- `fe_kontrolle.py` – unabhängige Stabwerkskontrolle (2D-FE inkl. Knick-Eigenwert α_cr)
- `svg_figs.py` – alle Abbildungen, maßstäblich als SVG
- `vorlage.html`, `stil.css` – Text der Ausarbeitung mit Platzhaltern
- `build.py` + `pdf.js` – erzeugen die PDF; prüfen Hand- gegen exakte Werte, Gegenproben,
  Formelfehler sowie Seiten- und Breitenüberlauf

Neu erzeugen: `npm install && pip install numpy scipy && python3 build.py <Matrikelnummer>`
(neue Matrikelnummer: Werte in `daten.py` ergänzen).
