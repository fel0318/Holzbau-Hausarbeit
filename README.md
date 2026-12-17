# Holzbau-Hausarbeit – Semesteraufgabe B3 (TH Nürnberg)

Komplette statische Berechnung für die Semesteraufgabe B3 „Konstruktion im Holzbau:
Aufgabe 1 – Holzhaus" (Vorlesung Holzbau, Prof. Dr.-Ing. Jonas Schmidt).

## Abgabedokument

**`Hausarbeit_Holzbau_B3.pdf`** – statische Berechnung: Deckblatt + 8 Seiten A4 mit 3 Skizzen; wichtige Rechenschritte
beschriftet (Bemessungswerte, Knicken, Vorbemessung, Kippen, Durchbiegung), jeder Nachweis mit Titel und EC-5-Abschnitt
(Deckblatt und Inhaltsverzeichnis nach dem Beispiel der Aufgabenstellung, Seitenkopf mit Kapitel/Position):

| Seite | Inhalt |
|---|---|
| – | Deckblatt (Nachname, Datum und Unterschrift von Hand eintragen) |
| 1 | Inhaltsverzeichnis |
| 2 | Kap. 1: Aufgabe und statisches System, Annahmen, Baustoffe C24/GL24h, γ/ψ/KLED/k_mod |
| 3 | Kap. 2: Lastannahmen (Einzugsbreite 5,00 m) · Kap. 3, Pos. 1 Stütze 1: **KVH C24 12/12 cm**, Knicken η = 0,68 |
| 4–7 | Kap. 4, Pos. 2 Unterzug: **BSH GL24h 20/68 cm** – Lastkombinationen M/V mit Rechenweg, Biegung 0,86, Schub 0,81, Kippen 0,86, Querdruck 0,89 / 0,81, Durchbiegung ≤ 0,53 |
| 7 | Kap. 5, Pos. 3 Stütze 2: **KVH C24 20/20 cm**, Knicken η = 0,26, Lasten je Fundament (max N_d = 119,51 kN) |
| 8 | Kap. 6: Zusammenfassung (alle Nachweise mit η, Lasten auf die Fundamente), Hinweise für den Architekten, Unterschrift |

## Abgabemappe zur Handrechnung

Für die von Hand geschriebene Berechnung (Seite 1 Grundlagen, Seiten 2–9 von Hand, Seite 10 Zusammenfassung):

- **`Holzbau_B3_Deckblatt_Inhaltsverzeichnis.pdf`** – Deckblatt (Tragwerk isometrisch, Verfasser/Matrikel-Nr./Abgabedatum)
  und Inhaltsverzeichnis ohne eigene Seitenzahl: 1 Grundlagen (1), 2 Lastannahmen (2), 3 Pos. 1 Stütze 1 (2–3),
  4 Pos. 2 Unterzug (3–7: 4.1 Schnittgrößen 3–4, 4.2 Querschnitt 5, 4.3 Biegung/Schub/Kippen 5, 4.4 Querdruck 6,
  4.5 Durchbiegung 7), 5 Pos. 3 Stütze 2 (8–9), 6 Zusammenfassung (10), Anlage Zeichnung B3-01 (A3).
- **`Holzbau_B3_Seiten_1_und_10.pdf`** – die beiden gedruckten Seiten mit der Seitenzahl der Mappe:
  Grundlagen als Seite 1, Zusammenfassung mit Hinweisen für den Architekten und Unterschrift als Seite 10.

Seitenzuordnung in `statik/build.py` (`HAND_IVZ`, `HAND_DRUCK`); entsteht mit `python3 statik/build.py`.

**`Zeichnung_Holzbau_B3_A3.pdf`** – Zeichnung Blatt 1, **ein Blatt A3 quer**: Längsschnitt a–a M 1:50
(in der Unterzugachse, Deckenbalken geschnitten), Querschnitt b–b M 1:100 (quer zum Unterzug zwischen
Achse 1 und 2, Deckenbalken in voller Länge von Wand zu Wand, Unterzug geschnitten), Draufsicht M 1:100 mit den
Deckenbalken in voller Länge von Wand zu Wand (Zweifeldträger 2 × 4,00 m, Unterzug in der Mitte) und den
Schnittführungen a–a und b–b (DIN 1356: breite Linienenden, Blickrichtungspfeile mit Kennbuchstabe); Achsen 1–3 / A, Bemaßung nach
DIN 1356 (Unterzug 6,80 m = 6,50 + 2 × 0,10 + 2 × 0,05), Höhenkoten (±0,00 / +2,60 / +3,28 / +7,28),
Positionen und Querschnitte, Bauteilliste (1,1904 m³ Holz); Beschriftung auf „Pos. X Bauteil“ + Querschnitt reduziert, keine Maßstabsleiste
und Plankopf 200 × 42 mm (von der Falzmarke bis zum Rahmen).

**`Zeichnung_Holzbau_B3_A3_Papiermasse.pdf`** – dasselbe Blatt als Hilfe zum Übertragen: an jeder Maßkette
steht zusätzlich in Blau die Länge auf dem Papier in cm (M 1:50: 1 m = 2 cm, M 1:100: 1 m = 1 cm).
Nicht abgeben – in der Handzeichnung nur die schwarzen (echten) Maße eintragen.

**Wichtig:** Laut Aufgabenstellung ist die Zeichnung als **Handzeichnung mit Plankopf** abzugeben –
das A3-Blatt dient als maßstäbliche Vorlage (Druck in A3 mit 100 %, nicht „an Seite anpassen“).
Abgabe im Klarsichthefter A4: A3-Blatt an der Falzmarke (x = 210 mm) so falten, dass der Plankopf
vorne liegt.

## Dateien

Die Statik wird aus Quelldateien erzeugt: `python3 statik/build.py` (benötigt Playwright/Chromium und
KaTeX, einmalig `cd stahlbau && npm install`).

- `statik/rechnung.py` – Rechenkette: jede im Dokument notierte Zahl; Zwischenergebnisse werden wie bei
  einer Handrechnung gerundet und mit dem notierten Wert weitergerechnet; Kontrolle gegen die exakte Rechnung
- `statik/skizzen.py` – die Skizzen (SVG; davon 3 im Dokument verwendet), Beschriftungen aus der Rechenkette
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
