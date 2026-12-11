# Holzbau-Hausarbeit – Semesteraufgabe B3 (TH Nürnberg)

Komplette statische Berechnung für die Semesteraufgabe B3 „Konstruktion im Holzbau:
Aufgabe 1 – Holzhaus" (Vorlesung Holzbau, Prof. Dr.-Ing. Jonas Schmidt).

## Abgabedokument

**`Hausarbeit_Holzbau_B3.pdf`** – statische Berechnung: Deckblatt + 21 Seiten A4 mit 13 Skizzen
(Deckblatt und Inhaltsverzeichnis nach dem Beispiel der Aufgabenstellung, Seitenkopf mit Kapitel/Position):

| Seite | Inhalt |
|---|---|
| – | Deckblatt (Nachname, Datum und Unterschrift von Hand eintragen) |
| 1 | Inhaltsverzeichnis |
| 2–5 | Kap. 1: Aufgabe, Übersichtsskizze, statisches System, Lastabtrag, Annahmen, Normen, Baustoffe C24/GL24h, γ/ψ/KLED, k_mod |
| 6–7 | Kap. 2: Lastannahmen – Decke als Zweifeldträger (B = 1,25 · w · ℓ → Einzugsbreite 5,00 m), Eigenlasten, Lastzusammenstellung |
| 8–9 | Kap. 3, Pos. 1 Stütze 1: **KVH C24 12/12 cm** – 5 Lastkombinationen, Kontrolle 10/10 (η = 1,38), Knicken η = 0,68 |
| 10–17 | Kap. 4, Pos. 2 Unterzug: **BSH GL24h 20/68 cm** – 9 Lastkombinationen für M und V, M/V-Verlauf, Biegung η = 0,86, Schub η = 0,81, Kippen (Halterung durch Deckenbalken, ℓ_ef = e + 2h, k_crit = 1,0), Querdruck unter Stütze 1 η = 0,89 (k_c,90 = 1,0), Auflagerpressung η = 0,81, Durchbiegung η ≤ 0,53 |
| 18–19 | Kap. 5, Pos. 3 Stütze 2: **KVH C24 20/20 cm** – 9 Lastkombinationen, Größe aus der Auflagerpressung, Knicken η = 0,26, Gründungslasten (max N_d = 119,52 kN, LF 7) |
| 20–21 | Kap. 6: Bauteilliste (1,1904 m³), Nachweisübersicht, Anlagen, Hinweise für den Architekten |

**`Zeichnung_Holzbau_B3_A3.pdf`** – Zeichnung Blatt 1, **ein Blatt A3 quer, M 1:50**:
Vorderansicht, Seitenansicht und Draufsicht (Projektionsmethode 1, Blickrichtungen V und S) mit
Achsen 1–3 / A, Bemaßung nach DIN 1356 (Unterzug 6,80 m = 6,50 + 2 × 0,10 + 2 × 0,05), Höhenkoten
(±0,00 / +2,60 / +3,28 / +7,28), Positionen und Querschnitten, Stahlteilen (Lagesicherung),
Bauteilliste (1,1904 m³ Holz), Allgemeinen Hinweisen für den Architekten, Legende, Maßstabsleiste und
Plankopf nach dem Beispiel der Aufgabenstellung.

**Wichtig:** Laut Aufgabenstellung ist die Zeichnung als **Handzeichnung mit Plankopf** abzugeben –
das A3-Blatt dient als maßstäbliche Vorlage (Druck in A3 mit 100 %, nicht „an Seite anpassen“).
Abgabe im Klarsichthefter A4: A3-Blatt an der Falzmarke (x = 210 mm) so falten, dass der Plankopf
vorne liegt.

## Dateien

Die Statik wird aus Quelldateien erzeugt: `python3 statik/build.py` (benötigt Playwright/Chromium und
KaTeX, einmalig `cd stahlbau && npm install`).

- `statik/rechnung.py` – Rechenkette: jede im Dokument notierte Zahl; Zwischenergebnisse werden wie bei
  einer Handrechnung gerundet und mit dem notierten Wert weitergerechnet; Kontrolle gegen die exakte Rechnung
- `statik/skizzen.py` – die 13 Skizzen (SVG), Beschriftungen aus der Rechenkette
- `statik/vorlage.html` – Text und Formeln mit Platzhaltern und Seitenumbrüchen; `statik/stil.css` – Layout
- `statik/build.py` – setzt alles zusammen (Tabellen, Deckblatt, Inhaltsverzeichnis, Seitenkopf) und ruft
  `statik/pdf.js` auf (PDF + Prüfung auf Formelfehler, Seiten- und Breitenüberlauf, abgeschnittene Beschriftungen)
- `statik/statische_berechnung.html` – erzeugtes HTML (nicht von Hand bearbeiten; Name in `build.py`)
- `statik/verifikation.py` – unabhängige Nachrechnung (Gleitkomma, eigene Lastkombinationen) aller
  Ergebnisse gegen die Werte im Dokument: `python3 statik/verifikation.py`
- `zeichnung/zeichnung_a3.py` – erzeugt die A3-Zeichnung (alle Maße aus der Geometrie der Statik):
  `python3 zeichnung/zeichnung_a3.py && node zeichnung/pdf_a3.js` – das PDF-Skript prüft zusätzlich,
  dass sich keine Beschriftungen überdecken, keine Linie durch einen Text läuft und alles im Rahmen liegt

## Bemessungsgrundlagen (Kurzfassung)

- DIN EN 1995-1-1 (EC 5) + NA; γ_G = 1,35, γ_Q = 1,5, γ_M = 1,3; NKL 1, k_def = 0,6
- Maßgebende Kombination jeweils über max(E_d/k_mod) aus allen Kombinationen ermittelt → Unterzug und
  Stütze 2 **G + Nutzlast**, Stütze 1 **G + Schnee**
- Decke als Zweifeldträger → Mittelauflagerkraft 1,25 · w · ℓ → g = 12,5 + 0,6 = 13,1 kN/m,
  q = 10,0 kN/m auf den Unterzug; mittige Einzellast aus Stütze 1 (G = 10,25; S = 13; W = 2 kN)
- Größte Ausnutzung: Querdruck des Unterzugs unter Stütze 1 (η = 0,89); die benachbarten Deckenbalken
  liegen näher als 2h → k_c,90 = 1,0

---

# Hausübung Grundlagen Stahlbau 2026/27 (Matrikelnummern 3893733 und 3909852)

- **`Hausuebung_Stahlbau_3893733.pdf`**
- **`Hausuebung_Stahlbau_3909852.pdf`**

Je eine vollständige Ausarbeitung a) bis f) (Seiten 5–22, Fortsetzung der Aufgabenstellung) inkl.
Eigenkontrolle per Stabwerksberechnung, Ergebniszusammenfassung und allen Werten für beide
Online-Abfragen. Für 3893733 sind alle 13 Werte der offiziellen Ergebnistabelle (Stand 08.11.2026)
innerhalb von 1 % bestätigt. Details und Quellcode: [`stahlbau/README.md`](stahlbau/README.md).
