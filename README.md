# Holzbau-Hausarbeit – Semesteraufgabe B3 (TH Nürnberg)

Komplette statische Berechnung für die Semesteraufgabe B3 „Konstruktion im Holzbau:
Aufgabe 1 – Holzhaus" (Vorlesung Holzbau, Prof. Dr.-Ing. Jonas Schmidt).

## Abgabedokument

**`Hausarbeit_Holzbau_B3.pdf`** – statische Berechnung (14 Seiten A4):

| Seite | Inhalt |
|---|---|
| 1 | Deckblatt (Name/Matrikel-Nr. eintragen!) |
| 2 | Inhaltsverzeichnis |
| 3–4 | Allgemeines: System, Normen, Material (C24 / GL24h), Beiwerte, NKL 1 |
| 5 | Lastannahmen inkl. Einzugsbreite Zweifeldträger (B = 1,25 · 4,0 = 5,0 m) |
| 6–7 | Pos. 1 Stütze 1: **KVH C24 12/12 cm** – Knicknachweis η = 0,68 |
| 8–12 | Pos. 2 Unterzug: **BSH GL24h 20/68 cm** – Biegung η = 0,86, Schub η = 0,81, Kippen (k_crit = 1,0), Auflagerpressung η = 0,81, Durchbiegung η ≤ 0,53 |
| 13 | Pos. 3 Stütze 2: **KVH C24 20/20 cm** – Knicken η = 0,26 (Größe aus Auflagerpressung) |
| 14 | Zusammenfassung, Bauteilliste, Hinweise für den Architekten |

**`Zeichnung_Holzbau_B3_A3.pdf`** – Zeichnung Blatt 1, **ein Blatt A3 quer, M 1:50**:
Vorderansicht, Seitenansicht und Draufsicht (Projektionsmethode 1, Blickrichtungen V und S) mit
Achsen 1–3 / A, Bemaßung nach DIN 1356 (Unterzug 6,80 m = 6,50 + 2 × 0,10 + 2 × 0,05), Höhenkoten
(±0,00 / +2,60 / +3,28 / +7,28), Positionen und Querschnitten, Stahlteilen (Lagesicherung),
Bauteilliste (1,190 m³ Holz), Allgemeinen Hinweisen für den Architekten, Legende, Maßstabsleiste und
Plankopf nach dem Beispiel der Aufgabenstellung.

**Wichtig:** Laut Aufgabenstellung ist die Zeichnung als **Handzeichnung mit Plankopf** abzugeben –
das A3-Blatt dient als maßstäbliche Vorlage (Druck in A3 mit 100 %, nicht „an Seite anpassen“).
Abgabe im Klarsichthefter A4: A3-Blatt an der Falzmarke (x = 210 mm) so falten, dass der Plankopf
vorne liegt.

## Dateien

- `statik/statische_berechnung.html` – Quelldokument (bearbeitbar, z. B. Name eintragen)
- `statik/build_pdf.js` – erzeugt die PDF: `node statik/build_pdf.js` (benötigt Playwright/Chromium)
- `statik/verifikation.py` – unabhängige Nachrechnung aller Zahlenwerte: `python3 statik/verifikation.py`
- `zeichnung/zeichnung_a3.py` – erzeugt die A3-Zeichnung (alle Maße aus der Geometrie der Statik):
  `python3 zeichnung/zeichnung_a3.py && node zeichnung/pdf_a3.js` – das PDF-Skript prüft zusätzlich,
  dass sich keine Beschriftungen überdecken, keine Linie durch einen Text läuft und alles im Rahmen liegt

## Bemessungsgrundlagen (Kurzfassung)

- DIN EN 1995-1-1 (EC 5) + NA; γ_G = 1,35, γ_Q = 1,5, γ_M = 1,3; NKL 1, k_def = 0,6
- Maßgebende Kombination jeweils über max(E_d/k_mod) ermittelt → überall **G + Nutzlast**
  bzw. bei Stütze 1 **G + Schnee**
- Decke als Zweifeldträger → Mittelauflagerkraft 1,25 · w · ℓ → g = 12,5 + 0,6 = 13,1 kN/m,
  q = 10,0 kN/m auf den Unterzug; mittige Einzellast aus Stütze 1 (G = 10,25; S = 13; W = 2 kN)

---

# Hausübung Grundlagen Stahlbau 2026/27 (Matrikelnummern 3893733 und 3909852)

- **`Hausuebung_Stahlbau_3893733.pdf`**
- **`Hausuebung_Stahlbau_3909852.pdf`**

Je eine vollständige Ausarbeitung a) bis f) (Seiten 5–22, Fortsetzung der Aufgabenstellung) inkl.
Eigenkontrolle per Stabwerksberechnung, Ergebniszusammenfassung und allen Werten für beide
Online-Abfragen. Für 3893733 sind alle 13 Werte der offiziellen Ergebnistabelle (Stand 08.11.2026)
innerhalb von 1 % bestätigt. Details und Quellcode: [`stahlbau/README.md`](stahlbau/README.md).
