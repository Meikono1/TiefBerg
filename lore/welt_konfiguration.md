# Welt-Konfiguration – Generierungsdaten

Koordinaten: äquirektangulär, x = 0 → 180° W, y = 0 → 90° N. Angaben als (Länge, Breite) in Grad.

---

## 1. World Climate Lab – Einstellungen

Ausgangspunkt: **Voreinstellung „Erde“**, dann folgende Änderungen.

### Körperparameter

| Parameter | Wert | Erde |
|---|---|---|
| Achsneigung | **26°** | 23,4° |
| Rotationsperiode | **20,00 h** | 23,93 h |
| Gebundene Rotation | aus | aus |
| Radius | 6371 km | 6371 km |
| Masse | 1,0 M⊕ | 1,0 M⊕ |
| Schwerkraft | 9,81 m/s² | 9,81 m/s² |
| Umlaufzeit | 365,26 Tage | 365,26 Tage |
| Einstrahlung | 0,98 S⊕ | 1,0 S⊕ |

### Atmosphärenparameter

| Parameter | Wert | Erde |
|---|---|---|
| Oberflächendruck | **1,2 bar** | 1,0 bar |
| Hauptgas | Stickstoff (N₂) | N₂ |
| O₂ | **24 %** | 21 % |
| CO₂ | 0,0400 % | 0,0400 % |
| CH₄ | 0,0002 % | 0,0002 % |
| N₂O | Erdwert | |
| NH₃, SO₂, SF₆, CFC-11, PFCs | 0 | 0 |

Hinweis: Falls CO₂ wegen des höheren Drucks leicht gesenkt wurde, hier nachtragen.

Abgeleitet: O₂-Partialdruck 0,29 bar (Erde 0,21), Siedepunkt Wasser ≈ 107 °C.

### Topografie

Bis Lauf 2026-10-23 (alle heutigen Daten in `lore/world/`):

1. „Topografie laden“ → `heightmap_16bit.png`
2. Importierte Gipfelhöhe: **leer lassen (AUTO, 8,85 km)**
3. „Maske hochladen“ → `meeresmaske.png` (Eigene Maske: AN, nicht invertieren)
4. Simulation zurücksetzen und bis „Klima eingefroren“ laufen lassen (ca. 30 Sim-Jahre)

Ab T-109 (Form-Editor, Meeresboden in der Heightmap):

1. Heightmap laden (Abschnitt 4: Meeresboden aus Version 6, Relief aus der Absichtskarte): `lore/Version 8 HM.png` (Quellsee des Wüstenstroms als Hochbecken, Lauf eingeschnitten). `Version 7 HM.png` ist der Stand davor (Runde 4, See auf Meereshöhe) und dient nur dem Vergleich
2. Meeresspiegel **0,3**, Gipfelhöhe **8,85 km über dem Meeresspiegel**
3. Keine eigene Maske mehr: Land ist, was über 0,3 liegt
4. Karte im Editor nacharbeiten; die bearbeitete Fassung ist danach die Quelle aller Werkzeuge (T-110)

### Simulatorläufe Dezember 2026

Nach Updates rechnet der Simulator mit einem Sonnensystem und berücksichtigt die Achsneigung deutlich stärker. Testläufe:

| # | Heightmap | Achse | Rotation | Umlauf | Druck | O₂ | Stand | Ergebnis |
|---|---|---|---|---|---|---|---|---|
| 1 | V8 | 26° | 20 h | 365,26 d | 1,2 bar | 24 % | 43 % | Süden auffällig warm |
| 2 | V5 (Meer auf Höhe 0) | 26° | 20 h | 365,26 d | 1,2 bar | 24 % | abgebrochen | schwingt nicht ein, Meer praktisch ohne Tiefe |
| 3 | V6 | 26° | 20 h | 365,26 d | 1,0 bar | 24 % | 25 % | große Wüsten, trockene Westküsten, kaum Regenwald |
| 4 | V6 | 23,4° | 24 h | 365,26 d | 1,0 bar | Erde | fertig | Erdwerte; Regenwald nur fleckig, Wüsten bleiben |
| 5 | V8 | 23,4° | 24 h | 365,26 d | 1,0 bar | Erde | 40 % | ähnlich wie 4, Gebirge im Norden des Ostkontinents kälter |
| 6 | V7 | 23,4° | 24 h | 365,26 d | 1,0 bar | Erde | abgebrochen bei 95 % | nach einem Hotfix; Welt stark abgekühlt, nicht verwertbar |
| 7 | V7 | wie 6, CO₂ 0,042 % | | | | | abgebrochen bei 20 % | nicht verwertbar |

Befunde:
- 1,2 bar schwingt im neuen Simulator nicht ein.
- Unter den neuen Rechenregeln entsteht der große Regenwald im Ostkontinent nicht mehr; der Quellsee auf Meereshöhe erzeugt nur Regenwald in seiner Nähe.
- Das Simulatorjahr (365,26 Erdtage) weicht vom Spielkalender ab (276 Tage à 20 h = 230 Erdtage, Abschnitt Zeit der Design-Referenz). Entschieden: Der Kalender bleibt; Monatswerte des Simulators gelten je Spielmonat.

Entscheidung 2026-12-03: Der neue Simulator wird vorerst nicht verwendet. Die alten Klimadaten (Abschnitte 5 und 6) bleiben Quelle; die Werkzeuge rechnen auf `Version 8 HM.png` (T-111). Die Klimazonen bleiben ohne Höhenkorrektur: Sie sind gestaltetes Klima, und eine Neuberechnung mit den Höhen von V8 brachte zu viel Wüste und Hitze. Einzige Ausnahme ist Regel 8 in Abschnitt 5 (Regenwald Ost). Ein neuer Lauf erst, wenn der Simulator wieder zuverlässig einschwingt (T-110).

---

## 2. Weltgeometrie – Grundlage

### Ableitung aus der Ursprungskarte

| Schritt | Parameter |
|---|---|
| Verkleinern | 20000 × 7960 → 5000 × 1990 (nearest) |
| Wasser erkennen | `(B − R > 40) und (B > G)` |
| Maßstabsleiste entfernen | Bereich y > 93 %, x > 85 % = Wasser |
| Landmaske glätten | Öffnung, 2 Iterationen |
| Breitenlage | Nordspitze 65° N, Südspitze 55° S → 14,725 px/Grad |
| Weltkanvas | 5301 × 2650 (2:1) |
| Kontinentabstand verdoppeln | Schnitt bei x = 1940, rechter Teil +320 px nach Osten |
| Arbeitsraster | auf 4096 × 2048 skaliert (11,38 px/Grad) |

### Nordwestland verschoben

Landkomponenten an (10° O, 40° N), (40° O, 45° N), (28° O, 30° N), (5° W, 20° N) samt Biomwerten **um 8° nach Norden** verschoben.

### Küstenlinie

- Signierte Distanz zur alten Küste (px): `score = clip(sd / 12, −4, 4)`
- Küstenrauschen: `score += fbm(64,32,16,8; seed 11) · (1,3 + 2,0 · hl) · exp(−|sd| / 45)` mit `hl = clip((|Breite| − 35) / 25, 0, 1)` (Fjorde in hohen Breiten)
- Blob-Rauschen: `fbm(64,32,16,8; seed 12) · 1,4`
- Domain-Warp der Blobs: `fbm(256,128,64,32,16; seeds 101/102) · 2,2°`, Stärke `k = min(1; 0,25 + 0,12 · min(a, b))`
- Blob-Funktion: Ellipse `1 − (u/a)² − (v/b)² + namp · Rauschen`, eingebracht mit Faktor 6 (ADD = max, CUT = min)
- Inseln < 4 px entfernt

---

## 3. Weltgeometrie – Änderungen

Format der Blobs: **(Länge, Breite, Halbachse O-W °, Halbachse N-S °, Drehung °, Rauschamplitude)**. Die Rauschamplitude ist 0,35, wenn keine angegeben ist.

### Land hinzugefügt

| Region | Blobs |
|---|---|
| Südspitze Westkontinent | (−110, −36, 7, 5, 0), (−105, −43, 5, 6, 20), (−100, −50, 3,5, 5, 25) |
| Karibik-Inselbogen | (−66, 27, 4, 1, −15, 0,6), (−60, 23, 1,5, 0,9, 0, 0,6), (−56, 19, 1, 0,8, 0, 0,6), (−55, 14, 0,9, 0,7, 0, 0,6), (−57, 10, 0,8, 0,7, 0, 0,6) |
| Polar-Archipel | (−135, 66, 5, 2,5, 10, 0,7), (−120, 68, 4, 2,5, −10, 0,7), (−105, 70, 5, 3, 0, 0,7), (−92, 67, 4, 2,2, 15, 0,7), (−110, 75, 6, 2,5, 0, 0,7), (−88, 74, 4, 2, 0, 0,7) |
| Eisinsel (Grönland-Analog) | (−34, 73, 13, 9, 0, 0,4) |
| Vulkaninsel | (−20, 64, 2,5, 1,4, 0, 0,4) |
| Westinseln | (−11, 59, 3, 3,5, 15, 0,4), (−16, 58, 1,6, 1,8, 0, 0,5) |
| Mittelozean-Inseln | (−36, 38, 0,9, 0,6, 0, 0,5), (−33, 36, 0,6, 0,5, 0, 0,5), (−31, −9, 0,7, 0,6, 0, 0,5), (−38, −40, 1,2, 0,7, 0, 0,5), (−30, −54, 2, 0,8, 0, 0,6) |
| Arktische Inseln Ost | (40, 73, 6, 2,5, 0, 0,6), (62, 76, 7, 2, 0, 0,6), (68, 68, 1,2, 4,5, 30, 0,5) |
| Großinsel (Madagaskar-Analog) | (140, −22, 3,2, 8, 15, 0,4) |
| Inselbogen (Japan-Analog) | (153, 37, 1,8, 6, −30, 0,5), (157, 29, 1,5, 3,5, −10, 0,5), (156, 23, 1, 2, 0, 0,6) |
| Tropen-Archipel | Borneo (162, 3, 6, 5, 0, 0,4), Neuguinea (166, −6, 8, 2,6, 5, 0,4), (153, 11, 1,4, 3,5, 20, 0,6), (156, −2, 1,5, 4, −30, 0,6), (150, −9, 6, 1,2, 0, 0,6), (160, −10, 2,5, 0,9, 0, 0,6), (170, 14, 1, 0,8, 0, 0,6), (173, 9, 0,8, 0,7, 0, 0,6) |
| Südland | (163, −34, 11, 8,5, 10, 0,35) |
| Doppelinsel (Neuseeland-Analog) | (−168, −46, 2,5, 4, 30, 0,5) |
| Hotspot-Inseln | (−163, 20, 1, 0,7, 0, 0,6), (−160, 18,5, 0,7, 0,6, 0, 0,6), (−158, 17, 0,5, 0,5, 0, 0,6), (−167, −14, 0,9, 0,6, 0, 0,6), (−165, −17, 0,6, 0,5, 0, 0,6) |
| Subpolare Inseln | (150, −52, 2, 1, 0, 0,6), (100, −58, 1,5, 0,8, 0, 0,6) |
| Weitere Inselgruppen (je Rauschen 0,5) | (−17, 28, 1,2, 0,8), (−13,5, 29,5, 0,8, 0,6), (−30, 16, 0,8, 0,6), (−27,5, 14, 0,6, 0,5), (−88, −51, 2,2, 1), (−48, 32, 0,6, 0,5), (−40, 2, 0,8, 0,6), (135, −5, 0,8, 0,6), (150, −24, 0,8, 0,7), (158, 46, 1, 0,6, 30), (162, 49,5, 1, 0,6, 30), (167, 52, 1,6, 0,6), (174, 53, 1,4, 0,6), (−171, 54, 1,4, 0,6), (−166, 55, 1,6, 0,7), (−155, −2, 1,2, 0,8) |

### Wasser hinzugefügt (CUT)

| Region | Blobs |
|---|---|
| Nordbucht | (−104, 52, 8, 5,5, 0) |
| Große Seen | (−104, 47, 2,2, 1,2, 10, 0,5), (−97, 45, 2,5, 1, −20, 0,5), (−93, 49, 1,8, 1,4, 0, 0,5) |
| Golf | (−75, 24, 7, 4, −10), (−62, 21, 6, 2, −5) |
| Mittelmeer Nordwestland | (8, 29, 12, 2,6, −4), (−6, 30, 5, 2, 10) |
| Binnenmeer Ostkontinent | (84, 21, 17, 5,5, −5) |
| Meerenge zur Ostbucht | (101, 16, 6, 2,8, −20) |
| Salzsee | (42, −18, 4, 2,5, 20, 0,4) |
| Grabenseen | (67, −4, 0,8, 3, 5, 0,3), (69, −12, 0,7, 2,8, 8, 0,3), (71, −19, 1,6, 1,4, 0, 0,4) |
| Südbucht | (55, −32, 6, 3,5, 0), (57, −44, 2,5, 7,5, 10) |

Ergebnis: Landanteil ≈ 31 % (flächengewichtet), kein Land näher als 4° an der Datumsgrenze.

---

## 4. Höhenmodell

### Grundrelief

- Küstenabstand `dc` in Grad
- `Höhe = 40 + 560 · (1 − exp(−dc / 6)) + 320 · fbm(128,64,32,16,8; seed 21) · (1 − exp(−dc / 1,5))`
- Alte Massive aus der Ursprungskarte: `clip((Biom_geglättet − 0,6) / 0,4)^1,6 · 2600 · (0,5 + 0,5 · ridged(seed 99)) · taper(3°)`

### Gebirgsketten

Format: **Name: Polylinie (Länge, Breite) – Gipfelhöhe – Breite**

| Kette | Polylinie | Höhe | Breite |
|---|---|---|---|
| Westkordillere | (−143,55) (−145,46) (−142,36) (−137,24) (−134,12) (−133,2) (−130,−10) (−123,−22) (−113,−32) (−106,−41) (−101,−50) | 6400 m | 2,4° |
| Ostbergland | (−86,50) (−81,41) (−78,33) (−80,18) (−84,8) | 2100 m | 2,6° |
| Nordschild | (−130,54) (−118,57) (−96,58) (−84,55) | 1100 m | 3,0° |
| Zentralkette | (32,29) (44,31) (56,33) (66,31) (78,29,5) (88,30) (95,35) (102,36) (110,31) (120,31) (130,31) (140,27) (146,25) | 8849 m | 2,6° |
| Hochplateau | (44,10) (52,14) (58,10) | 2600 m | 4,0° |
| Westhügel Nord | (12,70) (10,62) (8,53) (4,44) (1,37) | 1300 m | 2,5° |
| Südkette NWL | (−6,24) (4,25) (14,23) | 2600 m | 1,6° |
| Südanden | (−6,−8) (−7,−20) (−4,−32) (2,−42) | 4300 m | 2,0° |
| Grabenschultern | (64,4) (66,−8) (68,−18) (72,−26) | 2600 m | 3,2° |
| Ostküstenkette | (121,−2) (125,−12) (122,−23) | 2300 m | 2,2° |
| Südkamm | (35,−42) (60,−48) (90,−46) (103,−40) | 3000 m | 2,0° |
| Nordostkamm | (84,47) (92,45) (99,43) | 3200 m | 2,0° |
| Vulkaninsel | (−21,64) (−19,65) | 1900 m | 1,0° |
| Inselbogen | (152,41) (155,33) (157,27) | 3700 m | 1,2° |
| Borneo | (158,6) (163,2) (166,0) | 4100 m | 1,6° |
| Neuguinea | (160,−5) (166,−7) (172,−6) | 4800 m | 1,3° |
| Großinsel | (141,−15) (140,−23) (138,−29) | 2800 m | 1,4° |
| Südland-Osten | (172,−26) (174,−34) (171,−41) | 2200 m | 2,0° |
| Doppelinsel | (−170,−42) (−166,−49) | 3700 m | 1,1° |
| Arktis-West | (−112,72) (−104,76) | 2000 m | 1,8° |

### Regeln für Gebirge

- **Automatisch ins Inland:** Jeder Punkt wandert entlang des Küstenabstand-Gradienten, bis `Abstand ≥ 1,3 · Breite + 1,2°`.
- **Schmale Landstücke:** `Breite_eff = min(Breite, max(0,6; Reichweite / 1,6))`.
- **Profil:** `exp(−(d / Breite_eff)²) · (0,35 + 0,65 · ridged^1,3)`, ridged mit seed `200 + Index`.
- **Abflachung zur Küste:** Smoothstep über `max(1,2°; 0,9 · Reichweite)`.
- **Kombination:** Maximum aus allen Ketten und den alten Massiven, dann zum Grundrelief addiert.

### Sonderformen

- **Eisschild:** Bereich `blob(−34, 73, 13, 9) > −0,2`, Kuppel `3300 · (1 − exp(−(dc / 3,5)^1,6)) + 450 · ridged(seed 300) · exp(−dc / 1,2)`
- **Grabenbruch:** −900 m entlang (66,1) (68,−10) (71,−20), Breite 1°

### Export

- Maximum auf 8849 m normiert, Grauwert = Höhe / 8849, Meer = 0, Land mindestens 0,004
- 16 Bit, 8192 × 4096 (bikubisch hochskaliert), Maske aus Score > 0, Inseln < 12 px entfernt
- **Statistik:** Median ≈ 370 m, Mittel ≈ 640 m, 90 % unter ≈ 1500 m, 99 % unter ≈ 4700 m

### Meeresboden (Export Version 6, T-109)

Version 5 kennt kein Meer unter 0: Jedes Meer ist ein flacher Boden auf Höhe 0. Version 6 legt den Meeresspiegel auf Grauwert 0,3 und erzeugt darunter einen Boden. Sie ist eine Ausgangskarte für den Form-Editor der Klimasimulation; Gräben, Rücken und Feinheiten entstehen dort von Hand. Die Formeln oben beschreiben danach nur noch die Herkunft der Karte, nicht die bearbeitete Fassung.

**Umsetzung:** `tools/hoehenmodell_meer.py` liest `Version 5 HM.png` und `Version5 Meermaske.png` und schreibt `lore/Version 6 HM.png` (16 Bit, 8192 × 4096) sowie die Vorschau `lore/hoehenmodell_meer.png`.

- **Skala:** Grauwert 0,3 = Meeresspiegel, 1,0 = 8849 m über dem Meer. Eine Einheit sind 12 641 m, darüber und darunter gleich; eine 16-Bit-Stufe 0,19 m. Größte mögliche Tiefe 3792 m (Grauwert 0).
- **Land:** `0,3 + 0,7 · alt`. Die Höhen über dem Meer bleiben unverändert, niedrigstes Land 35 m. Die Küste ist exakt die der Meermaske.
- **Ozean** (der mit dem größten Wasserkörper verbundene Teil, über die Datumsgrenze hinweg): Tiefe aus dem Küstenabstand in km (Pixelhöhe als Maß, in hohen Breiten wirkt der Schelf in Ost-West-Richtung daher etwas schmaler).
  - Schelf: von 10 m an der Küste bis 140 m an der Kante, `Tiefe = 10 + 130 · (d / Schelf)^0,8`.
  - Kontinentalhang: Smoothstep von der Schelfkante bis zur Tiefseeebene.
  - Tiefseeebene: 3150 m ± 300 m (Rauschen, Strukturen um 600 km), dazu ± 90 m kleinräumig. Tiefster erzeugter Punkt 3650 m; der Rest bis 3792 m bleibt für Gräben im Editor.
  - Gebirgsküsten: Die mittlere Landhöhe der Umgebung (Glättung rund 200 km) verengt Schelf und Hang, Smoothstep zwischen 200 m und 1200 m: Schelf 120 → 25 km, Hang 140 → 60 km. Die Schelfbreite schwankt zusätzlich um ± 35 % (Rauschen).
- **Binnengewässer** (nicht mit dem Ozean verbunden): Tiefe 10 m + 2,5 m je km Uferabstand, höchstens 250 m. Sie liegen damit alle auf Meereshöhe.
- **Ergebnis:** Ozean Median 3094 m, Schelf (bis 140 m) 6,6 % der Ozeanpixel; Binnengewässer Median 130 m.
- O - Vorschlag: Alle Zahlen dieses Abschnitts sind Startwerte für die Bearbeitung im Editor, nicht entschieden.

### Relief-Absichtskarte (T-112)

Das heutige Relief wirkt gezeichnet: Ketten als gleichmäßige Bänder, Flachland ohne Gliederung. Statt es von Hand fein zu malen, legt eine grobe Absichtskarte fest, welche Landform wohin gehört; das Reliefwerkzeug (T-113) baut daraus Grundform und Erosion. Lage und Umriss der Welt bleiben dabei, wie sie sind.

**Klassen** (Farben exakt so malen, RGB):

| Klasse | Farbe | Landform |
|---|---|---|
| Tiefland | 140, 200, 100 | weit und fast eben, Schwemmebenen |
| Hügelland | 200, 210, 90 | sanft gewellt |
| Becken | 90, 190, 180 | tiefer als das Umland, Flüsse laufen hinein, Salzseen möglich |
| Tafelland | 230, 150, 60 | hoch und flach, steile Ränder |
| Altgebirge | 150, 100, 60 | abgetragen und rund |
| Hochgebirge | 200, 50, 50 | junge, verzweigte Kämme mit Tälern und Pässen |
| Eisschild | 255, 255, 255 | Eiskuppel |
| Meer | 30, 40, 60 | nur zur Orientierung; Land und Meer kommen aus der Heightmap |

**Vorlage:** `tools/relief_vorlage.py` schreibt `lore/relief_absicht_vorlage.png` (4096 × 2048), vorausgefüllt aus `Version 5 HM.png` und den Gesteinsräumen (Abschnitt 9). Annahmen (O - Vorschlag), in dieser Reihenfolge, spätere überschreiben frühere:

- Tiefland unter 300 m, sonst Hügelland.
- Becken: Gesteinsraum GRABEN; Gesteinsraum BECKEN mindestens 150 km von der Küste und 50 m unter dem weiten Umland (Glättung rund 3°); sonst geschlossene Senken ohne Abfluss ab 20 m Tiefe (auf einem Viertel der Auflösung gesucht).
- Tafelland: ab 600 m und ruhig (Standardabweichung der Umgebung, rund 0,35°, unter 120 m).
- Altgebirge: Gesteinsraum ALTGEBIRGE ab 700 m, anderswo ab 1000 m bei unruhigem Gelände.
- Hochgebirge: junge Gesteinsräume (KOLLISION, OPHIOLITH, KUESTENBOGEN, INSELBOGEN, HOTSPOT) ab 1800 m, überall ab 3000 m.
- Eisschild: Gesteinsraum EISSCHILD. Danach Mehrheitsfilter über 5 Pixel gegen Sprenkel.
- Ergebnis (Anteil der Landfläche): Tiefland 37 %, Hügelland 35 %, Becken 8 %, Tafelland 4 %, Altgebirge 9 %, Hochgebirge 6 %, Eisschild 1 %.

**Nachmalen:** Der Entwickler malt auf der Vorlage nach und speichert als `lore/relief_absicht.png` (PNG, nie JPG). Das Werkzeug schreibt diese Datei nie. Abweichende Farben ordnet das Reliefwerkzeug der nächsten Klasse zu und meldet sie. An Küsten muss nicht genau gemalt werden. Ein Pass ist eine Lücke in einer anderen Klasse quer durch eine Kette.

**Sonderfarben** (Standardfarben des Malprogramms):

| Merkmal | Farbe | Wirkung |
|---|---|---|
| Wahrzeichen-Berg | Lila 163, 73, 164 | Fleck in Größe des Bergfußes; dort entsteht der höchste Berg der Welt (8849 m), einzeln und steil. Es zählt nur der größte Fleck |
| Durchgang | Schwarz 0, 0, 0 | Strich quer durch eine Kette; dort entsteht ein schmales, tiefes Tal (rund 50 km breit). Klippen und Engstellen darin sind Orte im Ortsgraph (T-096), kleiner als ein Pixel der Weltkarte |

**Stand 2026-12-01:** Wahrzeichen-Berg in der Lücke der Zentralkette nahe dem Spielgebiet am Anfang; Grund in der Lore offen (O). Durchgänge sind bisher nur als Lücken gemalt. Im Nordwestland („England“) wurde Hochgebirge auf Altgebirge gesetzt: Hügelland mit rauen Höhenzügen statt einer Hochgebirgskette.

### Relief aus der Absichtskarte (Export Version 8, T-113)

**Umsetzung:** `tools/relief.py` (Bausteine in `tools/relief_werkzeuge.py`) liest `relief_absicht.png`, `Version 6 HM.png`, `data/world/koeppen.bin` und `lore/flussvorgaben.yaml` (Abschnitt 7) und schreibt `lore/Version 8 HM.png` (16 Bit, 8192 × 4096, Skala wie Version 6) sowie die Vorschau `lore/relief.png` (Schummerung). Meer, Meeresboden und Küste kommen unverändert aus Version 6; nur das Land wird neu gebaut. Ausnahme: Quellseen vorgegebener Flüsse werden Land (Senke, siehe Punkt 11). Version 7 ist derselbe Stand ohne Punkt 11 und wird nicht mehr erzeugt. Gerechnet wird auf 4096 × 2048 (9,8 km je Zelle), danach bikubisch auf volle Auflösung mit Feinstruktur: 30 % der örtlichen Unruhe (Standardabweichung der Höhe über rund 20 km), mindestens 6 m, auf dem Eisschild ein Zehntel davon. Ebenen und Hochflächen bleiben so glatt, Gebirge werden kleinteilig. Laufzeit rund 1,5 min.

Annahmen (O - Vorschlag), Startwerte für die Abstimmung in Runden:

1. **Eis:** Landzellen mit Köppen EF werden zusätzlich Eisschild, außer in Hoch- und Altgebirge (dort stammt EF von den alten Gipfelhöhen und bedeutet Gletscher, keine Eiskuppel). Ein Küstensaum von 120 km ± 50 km (Rauschen) bleibt eisfrei und wird Altgebirge (Küstengebirge); die Kuppel beginnt dahinter.
2. **Grundhöhe je Klasse**, über rund 50 km weich ineinander übergehend: Tiefland 90 m, Hügelland 380 m, Becken 300 m, Altgebirge 650 m, Hochgebirge 900 m (niedrig, damit Täler zwischen Ketten tief liegen), Eisschild 400 m. Zur Küste hin fällt sie auf ein Viertel (± 0,15, Rauschen), über 250 km mal e^(± 0,7) (je Küste verschieden: steile und flache Küsten). Dazu Unruhe je Klasse (Tiefland ± 25 m, Hügelland ± 130 m, Gebirge ± 120–150 m, Eis ± 5 m).
3. **Tafelland:** Hochfläche 1000 m ± 350 m (großräumig), Abbruchkante auf rund 20 km, ihr Verlauf um bis zu 60 km verzerrt. Jedes Plateau ist in eine zufällige Richtung gekippt: auf der hohen Seite die volle Stufe als Steilkante, auf der niedrigen nur 30 % davon (sanftes Auslaufen). Plateaus ab 400 Zellen bekommen ab 45 % des größten Randabstands eine zweite Stufe von 250 m. Vor der Steilkante (15–60 km) stehen vereinzelt Zeugenberge auf Höhe der Hochfläche.
4. **Hochgebirge:** Kammhöhe aus den alten Gipfelhöhen der Umgebung (Version 6), begrenzt auf 4000–7000 m; entlang der Kette um bis zu 35 % abgesenkt (Sättel). Kämme aus verzerrtem Kammrauschen (verzweigte Grate), Profil `0,55 + 0,45 · Grat^0,6`, weicher Rand über rund 25 km (Vorgebirge).
5. **Altgebirge:** Kammhöhe 950 m ± 350 m, rundere Grate (geglättet), Profil `0,25 + 0,75 · Grat`.
6. **Eisschild:** Kuppel bis 3000 m über der Grundhöhe, erreicht nach rund 300 km vom Rand.
7. **Erosion:** 40 Durchläufe Flusserosion (Stromleistung, `F = K · A^0,5 / Abstand`, Einzugsgebiet A in km²) mit Senkenfüllung vom Meer her und Hangabtrag (Diffusion 0,05). K je Klasse: Tiefland und Becken 0,02, Tafelland 0,025 (Flüsse zerschneiden die Ränder), Hügelland und Hochgebirge 0,03, Altgebirge 0,04, Eis 0. Geschlossene Senken füllen sich dabei bis zum Überlauf (Schwemmebenen, flache Talböden).
8. **Becken:** nach der Erosion eine Mulde bis 250 m Tiefe, erreicht 150 km vom Rand.
9. **Durchgänge:** Talboden 150 m über der Grundhöhe, halbe Breite rund 25 km.
10. **Wahrzeichen-Berg:** nach der Erosion, als Massiv: Fußradius 2,0 × Fleckradius (heute rund 360 km); steiler Hauptgipfel `(1 − d/(0,55 · Fuß))^1,2`, dazu 6 gewundene, strahlenförmige Grate bis 80 % der Gipfelhöhe, die zum Fuß auslaufen, mit 20 % Gratrauschen (Nebengipfel). Spitze genau 8849 m, auf voller Auflösung neu gerechnet. Alle anderen Gipfel bleiben unter 7000 m (vor der Feinstruktur).

11. **Flussvorgaben** (`tools/relief_fluesse.py`): Beginnt ein vorgegebener Lauf an einem Binnengewässer, läge dieses auf Meereshöhe und könnte nicht abfließen. Es wird deshalb zu einer Senke im Land: Seespiegel 350 m, Seeboden = Seespiegel minus Wassertiefe aus Version 6. Ein Rand steigt in 60 km auf 80 m über den Seespiegel, danach fällt das Hochland über 300 km auf das alte Gelände ab. Der Lauf wird als Tal eingeschnitten: Talboden am Abfluss 5 m unter dem Seespiegel, fällt gleichmäßig bis zur ersten Meereszelle und nie über eine schon tiefere Stelle davor; Boden rund 40 km breit, Hänge über weitere 40 km; keine Feinstruktur im Talboden. Ein Lauf beginnt am See, wenn sein erster Landpunkt höchstens 4 Zellen vom Ufer liegt.
    - Wüstenstrom (2026-12-01): 1870 km bis zur Südbucht, vorher höchste Stelle 605 m (Hügelrücken nach rund 800 km), jetzt Durchbruchstal bis 451 m tief; Talboden 345 → 0 m, auf voller Auflösung keine Gegenanstiege über 2,5 m.
    - O - Ob die Klimasimulation die Senke selbst zum See füllt, ist ungeprüft (T-110). In den Werkzeugen bleibt sie trocken (Prüfung 2026-12-03, berichtigt die Angabe aus T-111): Die Ringsenke (Boden rund 100 m, Rand rund 400 m) liegt in der Wüste und bekommt nur ihren eigenen Abfluss, den die Verdunstung aufzehrt. Der See auf 359 m, der für den Quellsee gehalten wurde, ist die Seenplatte im Regenwald (rund 5° S bis 5° N); er läuft nach Nordwesten ins Meer über (rund 13.300 m³/s), ein Rücken von rund 400 m trennt ihn vom Ring. Der Wüstenstrom führt deshalb nur Trockenfluss. Korrektur wäre möglich (Vorgabe nach Norden bis zur Seenplatte verlängern, Tal unter 359 m durch den Rücken einschneiden, Heightmap und Kette neu), vom Entwickler am 2026-12-03 nicht beauftragt.

Ergebnis Runde 4 (2026-12-01, Arbeitsraster): 169 Plateaus, 22 mit zweiter Stufe. Tiefland Median 54 m, Hügelland 343 m, Becken 146 m, Tafelland 762 m, Altgebirge 723 m, Hochgebirge 2208 m (90 % unter 3612 m), Eisschild 1999 m; Land gesamt Median 210 m. Die Vorschau zeigt den Eisschild weiß.

### Heightmap als Quelle der Weltdaten (T-111)

`lore/Version 8 HM.png` ist die einzige Quelle für Höhe, Küste und Meerestiefe aller Werkzeuge in `tools/` (außer den Erzeugern der Heightmap selbst: `hoehenmodell_meer.py`, `relief_vorlage.py`, `relief.py`). Gelesen wird sie nur über `tools/ebenen.py` (`read_heightmap`): Höhe in m = (Grauwert − 0,3) · 12 641, Meer und Binnengewässer auf Meereshöhe sind negativ (Tiefe), Land positiv. Wasser ist, was auf oder unter 0 m liegt; Ozean ist die größte zusammenhängende Wasserfläche, der Rest sind Binnengewässer auf Meereshöhe. Die Meermaske (`Version5 Meermaske.png`) braucht nur noch `hoehenmodell_meer.py` für Version 6.

Für Landregeln (Höhe je Zelle, Hangneigung, Senken für Böden und Gesteinsräume) gilt die Oberfläche: Wasser zählt als Spiegel auf 0 m, der Meeresboden geht nicht ein (`surface_m`). Die Seen über dem Meer stehen nicht in der Heightmap; sie entstehen aus der Wasserbilanz (Abschnitt 7, Seen). Die Klimadaten bleiben die alten (Lauf 2026-10-10 und 2026-10-23 auf Version 5, Abschnitt 1, Entscheidung 2026-12-03).

- O - Meerestiefe als Wert des Spielfelds für Wasservölker (`FieldSampler`, Design-Referenz Abschnitt 4): braucht ein Raster mit mehr als einem Byte je Zelle (T-115).

- O - Die Rauschfelder rechnen in Pixeln; zu den Polen hin werden Formen auf der Kugel in Ost-West-Richtung gestaucht (ab 60° Breite auf die Hälfte).

---

## 5. Vereinfachte Klimazonen

**Quelle:** `02-climate_zones-raw.png`, auf 2160 × 1080 verkleinert (nächster Nachbar). Das Bild enthält nur Legendenfarben (aus `02-climate_zones-framed.png`), jede Farbe ist genau eine Köppen-Klasse; eine unbekannte Farbe bricht ab. Land, Ozean und Binnengewässer kommen aus `data/world/gewaesser.bin` (Abschnitt 7, Seen; Küste aus der Heightmap, Abschnitt 4); Pixel, deren Farbe nicht dazu passt, bekommen die nächste passende Zone. Höhe aus `Version 8 HM.png` (Abschnitt 4, Heightmap als Quelle), Oberfläche, Mittelwert je Zielpixel. `tools/fluesse.py` läuft deshalb vor `tools/klimazonen.py`.

**Umsetzung:** `tools/klimazonen.py` erzeugt `data/world/klimazonen.bin` (Kennung `TBKZ`, uint32 Version, Breite, Höhe, dann ein Byte Zonen-ID je Pixel, Norden zuerst, ab 180° W) und `data/world/klimazonen.yaml` (Zonentabelle mit Namensschlüssel). Flächen werden in 4er-Nachbarschaft und über die Datumsgrenze hinweg verbunden.

Welche Ebene aus welchem Lauf stammt, steht in Abschnitt 6.

### Zuordnung und IDs

| ID | Zone | Köppen | Farbe (RGB) |
|---|---|---|---|
| 1 | Tropischer Regenwald | Af, Am | 15, 100, 35 |
| 2 | Savanne | Aw, As | 160, 195, 60 |
| 3 | Heiße Wüste | BWh | 240, 175, 90 |
| 4 | Kalte Wüste | BWk | 200, 170, 150 |
| 5 | Steppe | BSh, BSk | 235, 230, 150 |
| 6 | Mittelmeerklima | Csa, Csb, Csc | 215, 115, 70 |
| 7 | Subtropisch feucht | Cfa, Cwa | 40, 155, 110 |
| 8 | Gemäßigter Wald | Cfb, Cfc, Cwb, Cwc | 110, 195, 85 |
| 9 | Kontinental | Dfa, Dfb, Dwa, Dwb, Dsa, Dsb | 150, 125, 195 |
| 10 | Taiga | Dfc, Dfd, Dwc, Dwd, Dsc, Dsd | 30, 90, 80 |
| 11 | Tundra | ET | 165, 175, 155 |
| 12 | Eis | EF | 245, 248, 252 |
| 13 | Hochgebirge | Höhe ≥ 2500 m | 120, 95, 85 |
| 20 | Tropisches Meer | WW, WH, WE, WB | 35, 85, 165 |
| 21 | Riff / Flachmeer | siehe Regeln | 60, 175, 205 |
| 22 | Gemäßigtes Meer | WT | 35, 65, 115 |
| 23 | Kaltes Meer | WC | 70, 90, 110 |
| 24 | Packeis | WI, WS | 200, 215, 230 |
| 25 | Binnengewässer | Seen ohne Ozeanverbindung | 85, 140, 210 |

### Regeln

1. 5 × 5-Modusfilter auf Land
2. **Südkette grüner** (Landkomponente bei 4° O / 22° N, Breite < 29°), nur B-Klimate (Zonen 3 und 4):
   - Breite > 24,5° → Mittelmeerklima (6)
   - 17,5° bis 24,5° → Steppe (5)
   - < 17,5° → Savanne (2)
   - Die drei Grenzen (29°, 24,5°, 17,5°) laufen nicht als gerade Breitenlinie, sondern sind je um geglättetes Rauschen verschoben, höchstens ± 1,5° (O - Vorschlag, 2026-10-24; vorher harte Kante quer über die Halbinsel)
3. **Hochgebirge:** Höhe ≥ 2500 m → 13, außer Eisschild (Länge −52° bis −15°, Breite 58° bis 86°). Seit 2026-12-03 auf Version 8 (T-111): Die Gebirge dort sind schmale, gegliederte Grate und im Zellmittel viel niedriger als in Version 5 (Kern der Nordkette 2290 statt 6341 m). Hochgebirge schrumpft von 7,1 auf 1,8 Mio. km²; frei werden vor allem Kontinental, Tundra und gemäßigter Wald. Auch der Anteil der Pixel über 2500 m je Zelle ergibt dasselbe. Entschieden: 2500 m bleibt.
4. **Kleinflächen < 40 px** auflösen (nicht 13; Zone 12 nur außerhalb des Eisschilds)
5. **Meer:** Ordinalwerte (tropisch → gemäßigt → kalt → Packeis) geglättet (Gauß 3 × 5 px; umgesetzt als Sigma 3 px in der Breite, 5 px in der Länge, nur über Meer gewichtet)
6. **Riff:** tropisches Meer oder gemäßigtes Meer mit |Breite| < 28°, höchstens 10 px (≈ 1,7°) vor der Küste
7. **Binnengewässer:** alle Binnengewässer aus `gewaesser.bin` → 25 (auf Meereshöhe und Seen aus der Wasserbilanz)
8. **Regenwald Ost** (T-114, entschieden 2026-12-03; angewendet vor Regel 1, damit der Modusfilter die Ränder glättet): Im Ostkontinent zwischen 20° und 95° O und 18° S bis 12° N kommen Köppen-Klasse und Zone aus den Monatswerten von Lauf 2026-10-23 (Abschnitt 6) statt aus dem Zonenbild. Der Regenwald reicht dort weiter nach Osten, der Wüstenblock östlich davon schrumpft zugunsten von Savanne und Steppe. Einteilung nach Köppen-Geiger aus Monatstemperatur und -niederschlag; bei Sommer- und Wintertrockenheit zugleich gilt Wintertrockenheit (w vor s), so trifft sie die Klassen des Laufs zu 96 %.
   - O - Vorschlag: Die vier Grenzen sind wie bei Regel 2 um geglättetes Rauschen verschoben, höchstens ± 1,5°, damit keine gerade Kante entsteht.

Ergebnis (2026-10-23): Zone 12 (Eis) kommt nicht vor. Das EF im Bild liegt nur auf Gipfeln über 2500 m und wird Hochgebirge, der Eisschild ist Tundra.

---

## 6. Läufe und Quellen

Das World Climate Lab erzeugt eine Welt nicht exakt gleich neu: Mit denselben Einstellungen weicht jeder Lauf ab. Die Rohdaten stammen deshalb aus zwei Läufen. Sie liegen zusammengeführt unter `lore/world/` (mit `.gdignore`, Godot importiert sie nicht); welcher Ordner aus welchem Lauf kommt, steht unten. Nicht benötigte Exporte sind gelöscht, die Originale liegen beim Entwickler unter Dokumente/World Climate Lab.

**Lauf 2026-10-10** ist der gültige Stand des Klimas. Von ihm gibt es nur die 13 Ebenen als Bilder: `lore/world/all-layers` (raw und framed); Zahlen und Aufnahmen über das Jahr gibt es von ihm nicht.

**Lauf 2026-10-23** ist ein späterer Lauf mit denselben Einstellungen. Aus ihm stammen in `lore/world/`: `climate-data` (Zahlen: Temperatur, Niederschlag, Luftfeuchte und Taupunkt je Monat, Schnee und Eis, Bodenfeuchte, Meeresströmung oben und in der Tiefe als u/v im Jahresmittel), `wind_circulation` und `surface_currents` (je 96 Aufnahmen über das Jahr) sowie die Einzelbilder `vegetation`, `ice_cover`, `soil_moisture`, `current_paths` und `energy_flow`. Wind als Zahlen lässt sich nicht exportieren. Von seinen 20 Ebenen ist nur die Gezeitenebene übernommen (`tides`, raw und framed mit Legende), weil es die Gezeiten nicht als Zahlen gibt; ihr Farbverlauf ist auslesbar (Abschnitt 11). Nicht übernommen: die übrigen 19 Ebenen (andere Zeichnung, nicht nach Farben auslesbar), Tiefenströmung, Temperatur- und Taupunkt-Aufnahmen (dieselben Werte stehen als Zahlen in `climate-data`).

Ähnlichkeit der Bilder zum Lauf 2026-10-10 (Korrelation): Temperatur 0,996, Niederschlag 0,993, Wind 0,82, Meeresströmung 0,69. Die Klimazonen stimmen an Land nur zu 61 % überein, weil die Köppen-Einteilung an ihren Schwellen empfindlich ist.

| Ebene | Quelle |
|---|---|
| Klimazonen | Lauf 2026-10-10 (Abschnitt 5); im Gebiet von Regel 8 (Regenwald Ost) Lauf 2026-10-23 |
| Temperatur, Niederschlag, Luftfeuchte als Zahlen | Lauf 2026-10-23. Annahme: Die Abweichung zum gültigen Lauf ist vernachlässigbar |
| Wind | Lauf 2026-10-23, Aufnahmen über das Jahr (Stärke); Richtung aus Windgürteln nach Breitengrad (T-039) |
| Meeresströmung | Lauf 2026-10-23, Zahlen (Jahresmittel) und Aufnahmen über das Jahr |
| Gezeiten | Lauf 2026-10-23, Bild `lore/world/tides/tides-raw.png`, über die Legende in Tidenhub zurückgerechnet (Abschnitt 11) |

Die Aufnahmen aus einem Lauf vom 2026-10-20 (Wind, Meeresströmung) sind durch Lauf 2026-10-23 ersetzt, weil dieser näher am gültigen Lauf liegt.

---

## 7. Hauptflüsse

Die Karte zeigt nur Hauptflüsse (Design-Referenz Abschnitt 4). Ein Fluss ist schmaler als eine Zelle; die Ebene speichert, durch welche Zellen er fließt und wie groß er ist, nicht wie breit er gezeichnet wäre.

Das Flussbild der Klimasimulation (`06-rivers-raw.png`, Lauf 2026-10-10) taugt nicht als Quelle: Es ist auf 1024 × 512 Zellen mit weichem Saum gezeichnet, ausgewertet ergibt es Ringe, Lücken und Sterne in Seen. Die Flüsse werden deshalb aus Höhe und Niederschlag berechnet; das Bild dient nur zum Vergleich.

**Quellen:** Höhe, Küste und Binnengewässer auf Meereshöhe aus `Version 8 HM.png` (Abschnitt 4, Heightmap als Quelle; Oberfläche, Wasser = 0 m), von Hand vorgegebene Verläufe aus `lore/flussvorgaben.yaml`, Niederschlag und Jahresmitteltemperatur als Zahlen aus Lauf 2026-10-23 (Abschnitt 6). Raster wie die Klimazonen, 2160 × 1080.

**Verfahren** (`tools/fluesse.py`):

1. **Abfluss je Zelle:** Niederschlag minus Verdunstung nach Turc, `ET = P / √(0,9 + P²/L²)`, `L = 300 + 25 T + 0,05 T³` (P in mm/Jahr, T in °C; L mindestens 50). Mal Zellfläche (Planetenradius 6371 km) ergibt m³/s.
2. **Unruhe im Gelände:** Die Heightmap ist auf rund 60 % des Landes nahezu flach, dazu kommen gleichmäßige Hänge; dort liefen Flüsse als gerade, parallele Linien. Annahme: Rauschen mit Standardabweichung 100 m (Strukturen von 1–8 Zellen) und zufällige Reihenfolge auf gleicher Höhe, fester Startwert. 40 m ließ an steilen Küsten parallele Linien, 200 m überdeckt das Relief.
3. **Vorgegebene Verläufe:** Jeder Verlauf aus `lore/flussvorgaben.yaml` wird als Korridor (Radius 2 Zellen) 1000 m tief eingeschnitten, mit 2 m Gefälle je Zelle zur Mündung und dem Rauschen aus Schritt 2, damit er darin mäandert. Das Wasser folgt ihm; wie viel er führt, ergibt sich aus dem Einzugsgebiet. Der letzte Punkt muss im Meer oder in einem Binnengewässer liegen.
4. **Fließnetz:** Senken werden von der Küste aus aufgefüllt (Prioritätsflutung); jede Landzelle fließt in genau eine Nachbarzelle, die näher an der Mündung liegt. Kreise sind damit ausgeschlossen, jeder Fluss erreicht das Meer. Senken unter 20 m Tiefe werden bis zum Überlauf gefüllt und fließen weiter ab; tiefere Senken werden Seen (siehe Seen).
5. **Sammeln:** Jede Zelle gibt ihren Abfluss flussabwärts weiter, einmal mit und einmal ohne Verdunstung. Ein See zählt als ein Gewässer: Sein ganzer Zufluss kommt an der Stelle an, an der er überläuft; dort verliert er die Verdunstung seiner Fläche. Endseen geben nichts weiter.
6. **Hauptfluss:** Zelle mit mittlerem Abfluss ab 150 m³/s und einem Einzugsgebiet ab 20.000 km² (etwa 60 Zellen), nicht auf Meer oder Binnengewässer. Ohne Mindesteinzugsgebiet werden an sehr nassen Küsten schon kurze Küstenbäche zum Fluss, weil eine Zelle dort über 20 m³/s liefert (Annahme).
7. **Trockenfluss:** Ein Lauf, der ohne Verdunstung ein Hauptfluss wäre, mit Verdunstung aber unter 150 m³/s bleibt, ist ein Flussbett, das nur in der Regenzeit Wasser führt (Annahme). So bekommen Steppe und Wüste ihre Flussbetten.

**Größenklassen** (Annahme, eingestellt nach der Dichte im Vergleichsbild):

| ID | Klasse | Abfluss ab |
|---|---|---|
| 1 | Fluss | 150 m³/s |
| 2 | Großer Fluss | 1000 m³/s |
| 3 | Strom | 5000 m³/s |
| 4 | Trockenfluss | nur in der Regenzeit, siehe Schritt 7 |

**Format:** `data/world/fluesse.bin` (Kennung `TBFL`, uint32 Version, Breite, Höhe, dann ein Byte Größenklasse je Zelle, 0 = kein Fluss) und `data/world/fluesse.yaml` (Klassen mit Namensschlüssel und Mindestabfluss).

**Fließrichtung:** `data/world/fliessrichtung.bin` (Kennung `TBFR`, gleicher Kopf) hält für jede Landzelle, in welche Nachbarzelle sie im Fließnetz aus Schritt 4 abfließt: 0 = Meer, 1 = Nordwest, 2 = Nord, 3 = Nordost, 4 = West, 5 = Ost, 6 = Südwest, 7 = Süd, 8 = Südost, 9 = Küstenzelle, mündet direkt ins Meer. Binnengewässer haben ebenfalls eine Richtung, weil sie überlaufen. Ost-West läuft über die Datumsgrenze. Jede Landzelle erreicht so eine Mündung. 10 = Endsee: Das Wasser endet hier (Seezellen und trockene Endsenken). Gebraucht für die Seifenlagerstätten (Abschnitt 10); der Transport endet an Meer, Binnengewässer und Endsee.

**Bilder** (bei jedem Lauf): `lore/fluesse.png` (Ergebnis), `lore/fluesse_vergleich.png` (Ergebnis neben `06-rivers-raw.png`), `lore/fliessrichtung.png` (Richtung als Farbton, Mündungen weiß).

**Vorgaben** (`lore/flussvorgaben.yaml`): `wuestenstrom`, der Abfluss des Sees am Regenwald nach Südosten durch die Wüste in die Bucht im Süden des Ostkontinents.

### Seen (T-111)

Seen entstehen aus den Flüssen (`tools/seen.py`, aufgerufen von `tools/fluesse.py`), nicht aus einer Maske:

1. **Gezeichnetes Wasser:** Wasserflächen der Heightmap ohne Verbindung zum Ozean (Spiegel 0 m). Sie bleiben immer See und sind der Boden ihrer Senke; reicht der Zufluss, steigt der See darüber hinaus wie jeder andere (E - 2026-12-03, T-117). Vorher stand ihre Fläche fest, und ihr Abfluss lief im Fließnetz über den Rand ihrer Senke, ohne dass sie sich füllte.
2. **Senken:** Senken der Oberfläche (gefüllt vom Ozean her), die irgendwo mindestens 20 m unter ihrem Überlauf liegen (O - Vorschlag), und jede Senke mit gezeichnetem Wasser, auch flacher oder direkt an der Küste (Überlauf 0 m). Flachere Senken ohne gezeichnetes Wasser laufen einfach durch.
3. **Zufluss:** gemessen im Fließnetz aus Schritt 4, alles, was in die Senke fließt, plus ihr eigener Abfluss. Gerechnet wird von oben nach unten, ein Endsee flussaufwärts gibt den Senken darunter nichts weiter.
4. **Füllen:** Der See wächst vom tiefsten Punkt der Senke aus, Zelle um Zelle nach Höhe, solange der Zufluss die zusätzliche Verdunstung der Seefläche deckt. Offene Wasserfläche verdunstet L aus der Formel von Turc (Schritt 1), Land nur P − Abfluss; der Unterschied ist der Verlust je Seezelle (O - Vorschlag). Deckt der Zufluss die ganze Senke, läuft der See über (**Durchflusssee**, Seespiegel = Überlauf), sonst endet der Fluss in ihm (**Endsee**, Seespiegel = Höhe der letzten gefüllten Zelle). Versickern zählt nicht als Verlust: Das Grundwasser tritt weiter unten wieder aus.
5. **Kleine Endseen** unter 500 km² liegen unter der Auflösung (O - Vorschlag). Sie werden nicht als See gezeichnet, ihr Wasser endet aber trotzdem dort (trockene Endsenke). Gezeichnetes Wasser bleibt auch kleiner See.
6. **Innerhalb einer Endsenke** fließt danach alles zum See (Flutung vom See aus über die Senke, Höhe ohne Rauschen), damit die Flüsse bis ans Ufer reichen. Seezellen und trockene Endsenken haben die Fließrichtung 10.

**Format:** `data/world/gewaesser.bin` (Kennung `TBGW`, Kopf wie `klimazonen.bin`, ein Byte je Zelle: 0 = Land, 1 = Ozean, ab 2 = Binnengewässer) und `data/world/gewaesser.yaml` (je Binnengewässer: Art `outflow` / `endorheic`, Seespiegel, Fläche, davon gezeichnetes Wasser `drawn_km2`, Zu- und Abfluss, Lage). Die Nummern der Seen ändern sich mit jedem Lauf. Bild `lore/gewaesser.png`. Die Klimazonen übernehmen daraus Land, Ozean und Zone 25, die Landmaske die Seen in voller Auflösung (Abschnitt 8).

Ergebnis (2026-12-03, Version 8, T-111): 16 Binnengewässer auf Meereshöhe (562.000 km²), 158 Durchflussseen (2,69 Mio. km²), 23 Endseen (205.000 km²), 55 trockene Endsenken. Die großen Seen liegen in Senken, die schon Version 5 hatte; bisher wurden sie still bis zum Überlauf gefüllt. Sieben Seen über 180.000 km², davon vier im Westkontinent. Entschieden 2026-12-03: Alle Seen bleiben, sie sind ein Nebenprodukt des Reliefs und damit das Natürlichste, was dort liegt.

Ergebnis nach T-117 (2026-12-03, gezeichnetes Wasser steigt): 161 Durchflussseen (3,74 Mio. km²), 26 Endseen (1,54 Mio. km²), 55 trockene Endsenken. Von den 16 gezeichneten Gewässern bleiben drei auf 0 m, die übrigen steigen. Der Graben mit den drei gezeichneten Seen bei 70° O, 12° S füllt sich zu einem Endsee mit Spiegel 54 m und 1,1 Mio. km² (Zufluss 42.700 m³/s, Überlauf erst bei 142 m). Bei 86° O, 14° S steigt der gezeichnete See bis zum Überlauf auf 262 m (555.000 km²), bei 98° O, 38° N auf 100 m (281.000 km²), bei 110° W, 31° S wird aus 6.100 km² ein Endsee mit 158.000 km² auf 87 m. Zehn Seen über 180.000 km². Der Mittelpunkt der Axolotl liegt jetzt im Endsee bei 110° W, 31° S (T-071).

- E - Grün um Seen in Trockenklimaten (2026-12-03, T-116): Die Klimasimulation kannte die Seen nicht. Statt Köppen zu ändern (ein See ändert den Regen kaum), werden Seezellen, die an Land in BW/BS grenzen, in der Bodenfeuchte zur Quelle der Kategorie `OASE`, mit derselben Weite wie an Flüssen (20 km, Abschnitt 11). Endseen bekommen keinen breiteren Streifen: Sie versalzen (T-117), das Grün dort kommt von den Zuflüssen. 20 km sind schon großzügig, ein großer Fluss in der Wüste bewässert real nur gut 14 km Land neben sich. Bei 18,5 km Zellgröße ist das die Uferzelle; an den Seen bei (46,6° O, 11,2° S) und (78,7° O, 1,7° N) ist das Ufer überwiegend tropisch, dort entsteht `OASE` nur am trockenen Abschnitt.

Ergebnis Flüsse (2026-12-03, Version 8, nach T-117): 9.300 / 5.243 / 2.053 Zellen Fluss / großer Fluss / Strom, 11.725 Zellen Trockenfluss, größter Abfluss rund 31.000 m³/s (vor T-117: 9.502 / 5.579 / 2.414 und 11.714, 36.800 m³/s; die 35.400 m³/s, die der nördliche gezeichnete See im Graben vorher weitergab, enden jetzt im Endsee). Nur ein Drittel der Flusszellen liegt dort, wo es auf Version 5 lag; das Relief ist ein anderes.

Ergebnis Version 5 (2026-10-23, nicht mehr gültig): 9.717 / 5.538 / 2.743 Zellen Fluss / großer Fluss / Strom, 11.261 Zellen Trockenfluss, größter Abfluss rund 57.000 m³/s.

- O - Vorschlag: Ein einmaliger, riesiger Wasserfall als Naturwunder, von Hand gesetzt (Ort, Höhe, Breite), nicht berechnet: Bei 18 km je Zelle und glatter Heightmap entsteht keine Steilkante. Kandidat: großer Fluss (~1.200 m³/s), der bei Länge 71°, Breite 29° steil aus dem Gebirge der Draconik stürzt.
- E - Endseen (2026-12-03, T-111): Seen entstehen aus der Wasserbilanz, ein Fluss kann in einem Endsee enden (siehe Seen).

---

## 8. Raster, Spielfeld und gemeinsame Regeln der Natur-Ebenen

**Maßstab** (Design-Referenz Abschnitt 4): Planetenradius 6371 km. Das Spielfeldraster ist die Heightmap mit 8192 × 4096, ein Pixel ≈ 4,9 km am Äquator. Alle Weltdaten liegen auf dem Raster der Klimazonen mit 2160 × 1080, eine Zelle ≈ 18,5 km am Äquator. Die echte Zellbreite skaliert mit `cos(Breite)`; Flächenanteile, Abdeckungen und Kalibrierung werden deshalb immer nach Fläche gewichtet, sonst wären polnahe Gebiete überrepräsentiert. Abstände in den Regeln stehen in Kilometern, nicht in Zellen, damit sie nicht an der Auflösung hängen.

**Spielfeld:** Die Werte eines gewählten Pixels werden aus den umliegenden Zellen der Weltdaten berechnet (Design-Referenz Abschnitt 4, im Kern `FieldSampler`): bilinear zwischen den vier Zellen um die Feldmitte, aber nur über Zellen derselben Art wie das Feld (Land bzw. Wasser), Gewichte neu verteilt; Kategorien (Klimazone, Köppen-Klasse, Gesteinsraum, Fluss, Hauptboden) nach dem größten Gewicht; passt keine der vier Zellen, die nächste passende bis 10 Zellen Abstand. Ob das Feld Land ist, sagt `landmaske.bin` (8192 × 4096): Wasser ist, was in der Heightmap auf oder unter dem Meeresspiegel liegt, dazu die Seen über dem Meer: in einer Seezelle oder bis eine Zelle daneben unter dem Seespiegel aus `gewaesser.yaml` und mit dem See zusammenhängend. Ob Wasser Meer oder Binnengewässer ist, sagt die Klimazone. Mengen stehen in der Einheit der Quelle (Anteile 0–255, Tidenhub in cm). Die Ebenen-Dateien bleiben gepackt im Speicher und werden je Feld nur bis zur nötigen Zeile entpackt. Was in dem Feld konkret liegt, setzt die Spielwelt beim Betreten.

**Pipeline:** Jede Stufe liest nur die Eingaben und die Ergebnisse früherer Stufen und schreibt eigene Dateien, damit sie einzeln neu erzeugt werden kann.

| Stufe | Werkzeug | Ergebnis | Abschnitt |
|---|---|---|---|
| Flüsse, Fließrichtung und Seen | `tools/fluesse.py` | `fluesse.bin`, `fliessrichtung.bin`, `gewaesser.bin` | 7, 10 |
| Klimazonen und Köppen-Klassen | `tools/klimazonen.py` | `klimazonen.bin`, `koeppen.bin` | 5, 8 |
| Landmaske des Spielfelds | `tools/landmaske.py` | `landmaske.bin` (8192 × 4096) | 8 |
| Gesteinsräume | `tools/gesteinsraeume.py` | `gesteinsraeume.bin` | 9 |
| Grundgestein und Gesteine | `tools/gestein.py` | `gestein.bin` | 10 |
| Gezeiten | `tools/gezeiten.py` | `gezeiten.bin` | 11 |
| Bodenfeuchte und Böden | `tools/boeden.py` | `bodenfeuchte.bin`, `boeden.bin` | 11 |
| Lagerstätten | `tools/lagerstaetten.py` | `lagerstaetten.bin` | 10 |
| Pflanzen | `tools/pflanzen.py` | `pflanzen.bin` | 12 |

Die Lagerstätten laufen nach den Böden, weil einige von ihnen vom Boden oder vom Feuchtgebietsanteil abhängen (Laterit-Eisen, Bauxit, Ocker, Raseneisenerz, Torf); die Böden brauchen dagegen nur das Gestein. Gesteine sind die Einträge aus `materialien_und_boeden.md` Abschnitt 5.1, Lagerstätten die aus 5.2 bis 5.6.

**Inhalte und Ergebnisse:**

- Die Regeln je Material, Boden und Pflanze sind Inhalte und stehen als YAML unter `data/nature/` (`materialien.yaml`, `boeden.yaml`, `pflanzen.yaml`). Sie sind Eingabe der Werkzeuge und zugleich die Metadaten fürs Spiel (Name, Kategorie, Fruchtbarkeit, Nutzung). Neue Einträge brauchen keine Codeänderung. Arbeitsstand der Listen: `lore/materialien_und_boeden.md`, `lore/pflanzen.md`.
- Ergebnisse liegen unter `data/world/`. Ebenen-Dateien mit vielen Layern (`gestein.bin`, `lagerstaetten.bin`, `boeden.bin`, `pflanzen.bin`, `bodenfeuchte.bin`; ebenso `landmaske.bin` mit einem Layer `land`): Kennung, uint32 Version, Breite, Höhe, Anzahl Layer, dann je Layer die ID (uint16 Länge + UTF-8) und die Länge der gepackten Daten, danach die Layer, je ein Byte pro Zelle (Norden zuerst, ab 180° W), einzeln mit zlib gepackt. Seltene Materialien sind fast überall 0 und werden dadurch sehr klein. Ebenen mit einem Wert je Zelle (`koeppen.bin`, `gesteinsraeume.bin`, `fliessrichtung.bin`, `gezeiten.bin`) folgen dem Format von `klimazonen.bin`.
- Ein Layer reicht von 0 bis 255: 0 = kein Vorkommen, 255 = ergiebigste Stelle dieses Eintrags auf dem Planeten (Normalisierung je Eintrag). Meer ist immer 0. Wie selten ein Eintrag insgesamt ist, sagt seine Seltenheitsklasse.
- **Bilder:** Jeder Lauf schreibt Übersichtskarten nach `lore/` (Land und Meer als Hintergrund) und je Layer ein Graustufenbild nach `lore/ebenen/<kategorie>/<id>.png`. `lore/ebenen/` hat ein `.gdignore`, damit Godot die vielen Bilder nicht importiert.

**Regeln für alle Werkzeuge:**

- Fester Startwert der Welt im Werkzeug. Startwert je Eintrag = Hash aus Weltstartwert und ID (bei Linien zusätzlich die Landmasse). Gleiche Eingaben ergeben gleiche Karten.
- Logging je Stufe: Start, Ende, Laufzeit. Je Layer: ID, Zielabdeckung, erreichte Abdeckung, Maximum und Mittelwert vor der Normalisierung, Schwellwert, Anzahl Flecken. Warnung bei leerer Karte, fehlender Abhängigkeit und Abweichung über Faktor 2 vom Ziel.
- Abhängigkeiten zwischen Einträgen werden als Graph aufgelöst (topologische Sortierung), Zyklen brechen mit Fehler ab.
- Unbekannte IDs in den YAML-Daten (Köppen-Klasse, Boden, Gesteinsraum) brechen ab, statt geraten zu werden.

### Köppen-Raster

`tools/klimazonen.py` schreibt zusätzlich `data/world/koeppen.bin` (Kennung `TBKP`, Kopf wie `klimazonen.bin`): ein Byte Köppen-Klasse je Zelle, Nummern wie in `lore/world/climate-data/climate_classes.json` (1 = Af bis 31 = EF, Meer 32–39), dazu `data/world/koeppen.yaml` (Nummer, Code, Zone, Farbe) und das Bild `lore/koeppen.png` in den Legendenfarben. Die Klimazonen bleiben dabei unverändert.

Verfahren, aus derselben Quelle wie die Zonen:

1. Verkleinern und Abgleich mit der Meeresmaske wie die Zonen; die Klasse kommt vom selben Pixel wie die Zone.
2. 5 × 5-Modusfilter auf Land über die Köppen-Klassen.
3. „Südkette grüner“ setzt die Klassen passend zur neuen Zone: Mittelmeer → Csa, Steppe → BSh, Savanne → Aw (O - Vorschlag).
4. **Angleichen:** Wo Modusfilter, Kleinflächen oder Meeresglättung die Zone geändert haben, passt die Klasse nicht mehr zur Zone; sie wird durch die Klasse des nächsten Pixels ersetzt, die zur Zone gehört. Danach gehört jede Klasse zu ihrer Zone.
5. Hochgebirge, Riff und Binnengewässer haben keine eigenen Klassen; dort bleibt die Klasse aus dem Bild (im Hochgebirge meist ET, EF oder die Klasse des Umlands).

Kleinflächen werden nur für die Zonen aufgelöst, nicht für die Klassen: Innerhalb einer Zone dürfen kleine Flecken einer anderen Klasse derselben Zone bleiben.

Ergebnis (2026-10-24): 27 Landklassen kommen vor (Dsd, Dwd und Dfd nicht), am häufigsten BSh, Cfa, BWh und Dfb; EF liegt nur auf 544 Gipfelzellen.

Seit T-075 schreibt `tools/klimazonen.py` außerdem bei jedem Lauf `lore/klimazonen.png`.

**Eisschild:** Der Eisschild wird über die Maske aus Abschnitt 5 bestimmt (Länge −52° bis −15°, Breite 58° bis 86°, Land), nicht über EF; EF liegt nur auf Gipfeln.

---

## 9. Gesteinsräume

Ein Gesteinsraum beschreibt die geologische Herkunft einer Landzelle und bestimmt, welche Gesteine und Lagerstätten dort zusammen auftreten. Er ist ein Zwischenschritt und kein Gebiet im Spiel (Design-Referenz Abschnitt 4). Die Typen und ihre Gesteine stehen in `lore/materialien_und_boeden.md`.

Es gibt keine Plattenkarte und keine automatische Erkennung aus der Topografie. Die Gebirge und Inselgruppen der Welt sind in den Abschnitten 3 und 4 festgelegt; jeder Kette und Gruppe wird von Hand ein Typ zugewiesen (Zuordnung: `lore/materialien_und_boeden.md` Abschnitt 2.1, bestätigt 2026-10-24).

**Eingabe:** `lore/gesteinsraeume.yaml`: je Kette Name, Polylinie und Breite (wie Abschnitt 4) und der Typ; je Inselgruppe die Blob-Mittelpunkte (wie Abschnitt 3) und der Typ; dazu der Grabenbruch als `GRABEN` und die Eisschild-Maske als `EISSCHILD`.

**Verfahren** (`tools/gesteinsraeume.py`):

**Festland** sind die Landmassen ab 2,5 Mio. km² (Ostkontinent, Westkontinent, Nordwestland, Südland), alles andere ist Insel.

1. **Ketten:** Die Polylinien in Abschnitt 4 sind die Linien vor dem automatischen Verschieben ins Inland und liegen teils im Meer. Eine Kette umfasst deshalb das erhöhte Gelände nahe ihrer Linie, nicht einen festen Streifen: Abstand zur Linie bis `2 · Breite`, und die Zelle liegt mindestens 200 m über dem Umland (Höhe geglättet über 3°) oder absolut über 1500 m. Der Grabenbruch ist eine Senke und nimmt seine Zellen ohne Höhenbedingung. Bei Überlappung gilt die nähere Kette.
2. **Inselgruppen:** Alle Inseln mit Land im Umkreis von 2° um einen Blob-Mittelpunkt einer Gruppe bekommen deren Typ (ein Blob kann in mehrere Inseln zerfallen sein). Inseln, auf denen eine Kette vom Typ `INSELBOGEN` oder `HOTSPOT` liegt, werden ganz zu diesem Typ. Kettenzellen behalten ihren Typ.
3. **Erhebungen ohne Kette:** Zusammenhängendes Land ab 1000 m (mindestens 30 Zellen), das zu keiner Kette gehört. Grenzt es an eine Kette, ist es deren Flanke und bekommt den Typ der nächsten Kettenzelle, sonst wird es `ALTGEBIRGE`.
4. **Übrige Inseln:** Eine Insel ohne Gruppe und ohne Kette wird `HOTSPOT`, wenn sie über 500 km vom nächsten Festland liegt und nicht größer als 100.000 km² ist. Größere Inseln weit draußen sind abgetrennte Kontinentstücke und bleiben beim Standard.
5. **OPHIOLITH:** In einem Saum von 2 Zellen am Rand von `KOLLISION` werden 35 % zu Ophiolith, ausgewählt über geglättetes Rauschen (fester Startwert).
6. **BECKEN:** Tiefland unter 400 m, das entweder bis 400 km vor `KOLLISION` oder `KUESTENBOGEN` auf deren Landseite liegt (näher am Gebirge als am Meer), bis 150 km an einem Binnengewässer, oder in einer Senke mindestens 50 m unter ihrem Überlauf (Prioritätsflutung ohne Geländerauschen). Dazu Küstenebenen an ruhigen Küsten (2026-10-24): Land unter 150 m, im Mittel bis 150 km von der Küste, mehr als 500 km von `KOLLISION`, `KUESTENBOGEN`, `INSELBOGEN` und `OPHIOLITH` entfernt. Die Breite schwankt über geglättetes Rauschen (Strukturgröße 15 Zellen) zwischen 0 und 300 km, damit kein gleichmäßiger Ring um die Küsten entsteht (O - Vorschlag; ein erster Versuch mit fester Breite 300 km und 200 m machte 22 % des Landes zu Becken).
7. **EISSCHILD:** Eisschild-Maske.
8. **KRATON:** alle übrigen Landzellen.
9. Gespeichert wird der Typ je Zelle. Weiche Übergänge entstehen erst beim Gestein, indem die Typmasken über einige Zellen geglättet werden.

**Ausgabe:** `data/world/gesteinsraeume.bin` (Kennung `TBGR`, Kopf wie `klimazonen.bin`, ein Byte Typ je Zelle, 0 = Meer oder Binnengewässer), `data/world/gesteinsraeume.yaml` (Typen mit ID, Schlüssel und Farbe; ohne Namensschlüssel, weil Gesteinsräume im Spiel nicht angezeigt werden), Bild `lore/gesteinsraeume.png`. IDs: 1 Kraton, 2 Becken, 3 Altgebirge, 4 Kollision, 5 Ophiolith, 6 Küstenbogen, 7 Inselbogen, 8 Graben, 9 Hotspot, 10 Eisschild.

Ergebnis (2026-10-24, mit Küstenebenen), Anteil am Land flächengewichtet: Kraton 66,9 %, Becken 13,6 % (vorher 6,3 %), Kollision 4,8 %, Altgebirge 3,8 %, Küstenbogen 3,1 %, Inselbogen 2,4 %, Graben 2,2 %, Hotspot 1,9 %, Eisschild 1,0 %, Ophiolith 0,3 %.

- Alle Zahlen oben sind Annahmen, eingestellt am ersten Bild.
- O - Zwei Punkte des Karibik-Inselbogens, (−66, 27) und (−60, 23), liegen auf dem Festland des Westkontinents (die Blobs sind angewachsen) und werden dort nicht zum Inselbogen.
- O - Zwischen Ketten und Becken bleibt ein schmaler Saum Kraton (Vorgebirge zwischen 400 und 1000 m). Er verschwimmt beim Gestein durch die weichen Übergänge; sonst könnte man ihn der Kette zuschlagen.
- O - Ostküstenkette und flache Küstenebenen: siehe `lore/materialien_und_boeden.md` Abschnitt 7.

---

## 10. Gestein und Lagerstätten

**Grundgestein** (`tools/gestein.py`, Daten `data/nature/materialien.yaml`): Jeder Gesteinsraum liefert Gesteinsanteile in Prozent (`rock_shares`). Je Gestein entsteht ein Anteilslayer, die Summe aller Gesteinsanteile je Landzelle ist 255. Verfahren (Annahmen, eingestellt am ersten Bild):

1. **Weiche Übergänge:** Gewicht je Gesteinsraum = Gauß-geglättete Raummaske (Sigma 1,5 Zellen), normiert auf Summe 1; die Anteile mischen sich nach diesen Gewichten.
2. **Schwankung:** Jeder Anteil × `exp(0,5 · Rauschen)` (Strukturen um 8 Zellen, fester Startwert je Gestein), danach wieder auf Summe 1.
3. **Bedingungen** (`materialien_und_boeden.md` Abschnitt 3): Gips bleibt nur in BW/BS oder bis 50 km an Binnengewässern, sonst wird er Kalkstein. Kreide hat keine Klimabedingung (2026-10-24): Sie ist älter als das heutige Klima und liegt in jedem Becken; vorher wurde sie in reinen Wüstenbecken zu Kalkstein (12 von 260 Becken). Kreide deckt jetzt 4,6 % des Landes mit mindestens 10 % Anteil (Zielklasse MITTEL 2,2 %; Anteile werden nicht kalibriert). Im Altgebirge wird dort, wo Granit mindestens 30 % und Kalkstein mindestens 10 % ausmacht, die Hälfte des Kalksteins zu Marmor (Kontaktsaum).
4. **Bytes:** Anteile × 255, abgerundet; die fehlenden Bytes bekommen die größten Reste. Summe je Landzelle genau 255.

Anteile werden nicht kalibriert: Ihre Seltenheitsklasse ist nur Vergleichswert. Als Abdeckung zählt die Fläche, auf der ein Gestein mindestens 10 % ausmacht.

**Vorkommen** (`rule.kind: occurrence`): Eignung = Gewicht der genannten Gesteinsräume (`rooms`) × Wert der Quelle (`source`, ab `min_source`; mit `source_rooms` gilt die Quelle nur in diesen Räumen) × Rauschen der Verteilung. Rauschen: `FLAECHIG` geglättet über 10 Zellen, `KLUMPIG` und `ABGELEITET` über 3 Zellen (je `exp` des Rauschens), `PUNKTUELL` zufällige Zentren (0,2 % der Zellen) mit Radius 1,5 Zellen. Im Eisschild sind Vorkommen 0. Layer: über dem Schwellwert 1–255 (255 = höchster Wert), darunter 0.

**Verteilungsarten:**

| Verteilung | Erzeugung |
|---|---|
| `FLAECHIG` | Gesteinsanteil bzw. Bedingung × niederfrequentes Rauschen |
| `KLUMPIG` | Raummaske × Bedingung × Rauschen mit hohem Schwellwert |
| `PUNKTUELL` | N zufällige Zentren in geeigneten Zellen, radialer Abfall |
| `SEIFE` | flussabwärts einer Quelle angereichert, siehe unten |
| `ABGELEITET` | Quell-Layer × Bedingung × Rauschen |

Allgemein: `wert = raumGewicht(gesteinsraum) × bedingung(köppen, gestein, wasser, höhe) × rauschen(startwert, frequenz, schwelle)`, danach Kalibrierung und Normalisierung.

**Kalibrierung:** Die Seltenheitsklasse gibt eine Zielabdeckung vor (Zielwerte, Design-Referenz Abschnitt 4; Zahlen je Klasse in `materialien.yaml`, `rarity_classes`: 30 / 10 / 2,2 / 0,3 / 0,03 / 0,005 %, die geometrische Mitte jeder Klasse). Der Schwellwert je Material wird so gesetzt, dass die flächengewichtete Abdeckung der Landzellen mit Wert > 0 dem Ziel entspricht. Weicht sie danach um mehr als Faktor 2 ab (z. B. weil der passende Gesteinsraum fehlt), wird gewarnt und der Layer trotzdem geschrieben.

**Gemeinsame Hilfen:** `tools/ebenen.py` (Raster lesen, Ebenen-Dateien schreiben und lesen, Flächen, Rauschen, Einzelbilder), genutzt von allen Natur-Werkzeugen ab den Gesteinsräumen.

Ergebnis Gestein (2026-10-24): `gestein.bin` mit 21 Layern (15 Anteile inkl. Gips, 6 Vorkommen), 2,0 MB. Der Kraton hat 10 % Kalkstein als dünne Decke auf dem alten Kern (Entscheidung 2026-10-24); vorher war Kalkstein mit 4 % im Mittel viel seltener als seine Klasse. Mittlere Anteile am Land: Granit 25 %, Gneis 21 %, Sandstein 14 %, Kalkstein 11 %, Quarzit 8 %, Basalt 7 %, Tonschiefer 6 %, Rest unter 3 %. Alle Vorkommen treffen ihr Ziel (Obsidian 92 Fundorte, Bimsstein 91, Travertin 79, Speckstein 63, Alabaster 37, weißer Marmor 19). `lore/hauptgestein.png` hat rechts eine Legende mit dem Flächenanteil, auf dem jedes Gestein vorherrscht (Hilfe `with_legend` in `tools/ebenen.py`).

**Seifenlagerstätten:** Schwere Minerale (Gold, Zinn, Platin, Edelsteine) werden aus ihrer Quelle ausgewaschen und flussabwärts angereichert. Die Fließrichtung kommt aus dem Fließnetz von `tools/fluesse.py` (Abschnitt 7), das dafür zusätzlich `data/world/fliessrichtung.bin` schreibt (Richtung zur Nachbarzelle je Landzelle).

1. Quellwert = Wert des Primär-Layers (z. B. `gold_primaer`).
2. Von jeder Quellzelle flussabwärts laufen und `wert += quellwert × abfall^(strecke / 100 km)` addieren (O - Vorschlag: Abfall 0,5 je 100 km).
3. Abbruch an Meer und Binnengewässer: Die Last bleibt in der letzten Landzelle. Einen eigenen Mindestwert gibt es nicht; die Kalibrierung auf die Zielabdeckung schneidet die schwachen Ausläufer ab.
4. Trockenflüsse mit halbem Faktor, weil sie weniger transportieren.
5. Bonus 1,5 in Flachstrecken nach einem steilen Abschnitt (Gefälle ab 1 % in eine Zelle unter 0,2 %; O - Vorschlag).

Umgesetzt in `tools/seifen.py`: Das Fließnetz wird einmal in Stufen von der Quelle zur Mündung geordnet (353 Stufen) und für jede Seife in einem Durchlauf abgearbeitet. Der Seifenwert enthält die Quelle selbst. Seifen laufen über alle Abflusswege, nicht nur über die Hauptflüsse; auch Bäche führen Waschgold.

**Lagerstätten** (`tools/lagerstaetten.py`, 2026-10-24): Die Einträge aus `materialien_und_boeden.md` 5.2–5.6 stehen in `materialien.yaml` mit `rule.kind: deposit`. Ihre Eignung ist das Produkt von Bedingungen (`tools/bedingungen.py`, Liste im Kopf von `materialien.yaml`): Gesteinsräume, Quellen aus Gestein oder anderen Lagerstätten (eine davon oder alle zusammen), Köppen-Klassen, Böden, Feuchtgebiet, flaches Gelände, Nähe zu Meer, Binnengewässer, Fluss, Gesteinsraum oder einer benannten Kette, Höhe, fester Faktor und „eine von mehreren“ (`any_of`). Danach Rauschen und Kalibrierung wie bei den Vorkommen (`tools/vorkommen.py`, gemeinsam mit `tools/gestein.py`). Reihenfolge nach Abhängigkeiten. Zwei Sonderformen:

- `sites: N` (PUNKTUELL): genau N Fundorte an den besten Stellen (Eignung × Rauschen), mindestens 1500 km voneinander, statt einer Abdeckung; mit `sites_per_landmass: K` zuerst K Fundorte auf jedem Festland (Landmassen ab 2,5 Mio. km² wie in Abschnitt 9). Zinn hat 4 Fundorte, einen je Festland (Entscheidung 2026-10-25; vorher 3, alle im Osten, der Westkontinent kam nur über See an Bronze). Es bleibt das knappe Metall, um das gehandelt wird.
- `placer: true` (PUNKTUELL + SEIFE): Die primären Fundorte bekommen die halbe Zielabdeckung, dann werden sie flussabwärts getragen und das Ganze auf das Ziel kalibriert (Rubin, Saphir, Diamant).

Entscheidungen 2026-10-24: Salzseen und Salzpfannen (Steinsalz, Natron, Borax) kommen über den Boden `salzboden`. Seit T-117 (2026-12-03) liegt der in Senken, deren Wasser in einem Endsee oder einer Endsenke endet, und am Ufer der Endseen (Abschnitt 11). Natron kommt nicht mehr von jedem See in BW/BS (Durchflussseen sind Süßwasser), nur noch über `salzboden` und an Grabenseen (bis 100 km). Stand danach: Stein- oder Meersalz bis 400 km auf 71,7 % des Landes (bis 150 km 33,2 %), Natron 19,3 %, Borax 2,1 %; alle Salze treffen ihr Ziel. Diamanten nur in alten, hoch gelegenen Kratonkernen: bis 600 km um die Kette `nordschild` oder im Kraton ab 800 m (halbes Gewicht). Bernstein in küstennahen Becken (bis 200 km) in Cf- und Df-Klimaten. Braunkohle in Becken unter 200 m, Steinkohle in Becken ab 200 m oder bis 300 km vor dem Altgebirge. Jade im Serpentinit: Gedacht war „bis 300 km an Küsten- oder Inselbögen“, dort liegt in dieser Welt aber kein Serpentinit; er liegt nur an Kollisionszonen, wo Jade ebenso entsteht.

**Erreichbarkeit** (Prüfung 2026-10-25): Anteil des Landes bis 150 bzw. 400 km zum nächsten Vorkommen und Abstand vom Mittelpunkt jedes Volks. Nach dem ersten Lauf waren Salz (42 % des Landes bis 400 km, 39 Völker über 500 km), Kupfer (34 %, 25 Völker), Silber (11 %, 42 Völker) und Zinn (ein ganzer Kontinent ohne) zu knapp. Korrekturen (2026-10-25): Steinsalz in allen Becken statt nur in Trockenklimaten (Salzlager sind älter als das Klima, Solequellen); Meersalz an allen flachen Küsten außer in kalten Klimaten; sedimentäres Kupfer MITTEL statt SELTEN und neues Gangkupfer (`kupfer_gang`) in Kollision und Altgebirge; Blei auch in Kalkstein-Becken und Kraton, Silber überall, wo Blei liegt (`presence: true`: zählt nur, ob die Quelle da ist); Zinn je Festland. Danach bis 400 km: Eisen 98 %, Kalk 98 %, Edelsteine 98 %, Ton 94 %, Klingenstein 80 %, Salz 67 %, Kupfer 66 %, Kohle und Torf 64 %, Gold 56 %, Arsen und Bismut 45 %, Silber 13 %, Zinn 2 %. Völker über 500 km: Salz 14, Kupfer 12, Kohle und Torf 16 (Holz fehlt noch), Gold 17, Silber 43. Silber danach MITTEL statt SELTEN (T-089, 2026-10-25): bis 400 km 30 % des Landes (Blei 37 %), 33 Völker über 500 km; weiter begrenzt durch die Lage des Bleis.

Ergebnis Lagerstätten (2026-10-25): `lagerstaetten.bin` mit 68 Layern, Lauf rund 20 s. Bild `lore/lagerstaetten.png` zeigt Eisen (alle Arten), Kohle, Salz, Kupfer, Silber, Gold und Zinn; Silber, Gold und Zinn um eine Zelle verbreitert, damit sie sichtbar sind. Fundorte des Zinns: (8° O, 47° N) im Nordwestland, (81° W, 10° N) im Ostbergland des Westkontinents, (95° O, 32° N) in der Zentralkette, (167° O, 37° S) im Südland. Fast alle Einträge treffen ihr Ziel. Raseneisenerz und Torf erreichten mit HAEUFIG (10 %) nur 3,7 %, weil Feuchtgebiete in kühlen Klimaten in dieser warmen Welt knapp sind; beide sind jetzt MITTEL und treffen ihr Ziel (2026-10-25); Meersalz 1,2 % statt 2,2 %, Wolfram 0,02 % statt 0,03 % (an 3 Zinn-Fundorte gebunden).

**Zugänglichkeit:** Im `EISSCHILD` sind alle Lagerstätten 0. Der Layer zeigt das oberflächennah zugängliche Vorkommen.

**Ausgabe:** `data/world/gestein.bin` (Kennung `TBGS`, `tools/gestein.py`) mit Bild `lore/hauptgestein.png` (vorherrschendes Gestein je Zelle) und `data/world/lagerstaetten.bin` (Kennung `TBLA`, `tools/lagerstaetten.py`, nach den Böden) mit Bild `lore/lagerstaetten.png` (ausgewählte Lagerstätten farbig über dem Land); Einzelbilder unter `lore/ebenen/gestein/` und `lore/ebenen/lagerstaetten/`.

**Meteoreisen** hängt an keinem Gesteinsraum: wenige Einschläge, gleichmäßig über das Land gestreut (flächengewichtet).

- O - Weitere Faktoren der Zugänglichkeit (Tiefe, Bedeckung durch Sedimente) und ob tiefe Lagerstätten später gesondert betrachtet werden.
- O - Zielabdeckungen nach den ersten Läufen kalibrieren.

---

## 11. Bodenfeuchte und Böden

Werkzeug `tools/boeden.py` (Bodenfeuchte in `tools/bodenfeuchte.py`), Inhalte in `data/nature/boeden.yaml`, Lauf rund 17 s. Vorher läuft `tools/gezeiten.py` (rund 5 s). Alle Zahlenwerte unten sind O - Vorschlag (im Werkzeug als Annahmen markiert) und werden an den Bildern abgestimmt.

### Gezeiten

Die Klimasimulation rechnet die Gezeiten aus drei Himmelskörpern (Mond, Stern, Mond eins; vorherrschende Tide 10,3 h). Weil die Weltdaten keine Meerestiefen enthalten, nimmt sie einen geschätzten Meeresboden mit Kontinentalschelfen; daher steigt der Tidenhub an fast allen flachen Schelfen. Zahlen gibt sie nicht aus, nur das Bild.

**Quelle:** `lore/world/tides/tides-raw.png` (Lauf 2026-10-23, 8192 × 4096). Legende in `tides-framed.png`: sieben Farbstufen, beschriftet 0 m, 46 cm (vierte Stufe) und 1,7 m+, Höhenlinien alle 5 cm.

**Zurückrechnen** (`tools/gezeiten.py`):

- Jedes Pixel wird auf den Farbverlauf der Legende abgebildet. Annahme: Die Stufen liegen je Hälfte gleichmäßig (0, 15, 31, 46, 87, 129, 170 cm). Für die untere Hälfte bestätigen das die 5-cm-Höhenlinien; für die ganze Skala passt der Abgleich mit dem Log der Simulation: Zellmittel des Meeres 53 cm (Simulation 52 cm), Median 45 cm (Legendenmitte 46 cm).
- Pixel, die nicht auf dem Verlauf liegen (Land, Höhenlinien) und ein Pixel Rand darum werden aus dem nächsten gültigen Pixel aufgefüllt. Die geglätteten Ränder der Linien liegen farblich auf der Skala (Blau mit Weiß gemischt) und nimmt ein Median über 7 Pixel heraus.
- Über 1,7 m zeigt das Bild keinen Unterschied; der größte Tidenhub der Simulation ist 7 m. Für Pflanzen reicht das, für spätere Nutzungen (Häfen, Gezeitenmühlen) nicht.

**Ausgabe:** `data/world/gezeiten.bin` (Kennung `TBGZ`, Einzelraster): Tidenhub in cm je Meereszelle, 0–170 (170 = 1,7 m und mehr), Land und Binnengewässer 0. Bild `lore/gezeiten.png`.

**Stand 2026-10-25:** Tidenhub im Flächenmittel des Meeres 62 cm, 1,7 m und mehr auf 0,5 % des Meeres. Küstennahes Meer: ab 50 cm auf 78 %, ab 1 m auf 51 %, ab 1,7 m auf 5 %.

### Bodenfeuchte

**Quellen** (Lauf 2026-10-23, Zahlen, 2048 × 1024, auf das Raster umgerechnet): `soil_water_index` (Bodenwasser, 0–1), `rainfall_annual` (Regen). Dazu die Hangneigung aus der Heightmap, Flüsse und Binnengewässer.

**Ergebnis je Zelle:**

- **Bodenfeuchte** 0–255 = 0,7 × Bodenwasser + 0,3 × Regenindex, Regenindex = 1 − exp(−Regen / 1000 mm). Der Index allein unterschätzt die wechselfeuchten Tropen (Aw im Mittel 0,23 bei 1160 mm Regen).
- **Angleich an die Köppen-Klasse:** Wo die Regeln aus Abschnitt 5 die Klasse geändert haben (vor allem „Südkette grüner“), passen Bodenwasser und Regen der Klimasimulation nicht mehr. Dort wird die Bodenfeuchte um Median(neue Klasse) − Median(alte Klasse) verschoben, die Mediane über alle unveränderten Zellen, die Verschiebung mit 3 Zellen geglättet. Alte Klasse = Farbe in `02-climate_zones-raw.png`. Betrifft 16.550 Zellen, im Mittel +0,065.
- **Feuchtgebietsanteil** 0–255 = Feuchte × Flachheit × Wassernähe. Feuchte steigt von Bodenfeuchte 0,55 bis 0,85 auf 1, Flachheit fällt bis zu einem Gefälle von 0,4 % auf 0, Wassernähe klingt mit 40 km um ganzjährige Flüsse und 30 km um Binnengewässer ab.
- **Wasserkategorien** der Pflanzen (Bedeutung in `lore/pflanzen.md`) als Anteile:
  - `TROCKEN` unter Bodenfeuchte 0,15, `FEUCHT` über 0,55, `FRISCH` dazwischen, jeweils mit weichem Übergang ± 0,05. `NASS` = Feuchtgebietsanteil; die vier ergeben zusammen 255.
  - `UFER` an ganzjährigen Flüssen: Anteil der Flusszelle 25 / 40 / 55 % je Klasse 1–3, Streifen 10 / 25 / 50 km. An Binnengewässern 40 % in der Nachbarzelle, klingt über 30 km ab.
  - `OASE` an Trockenflüssen, an ganzjährigen Flüssen in BW/BS und an Binnengewässern, die an Land in BW/BS grenzen (T-116): 40 %, klingt über 20 km ab. Am See zählt der Abstand ab der Uferzelle wie bei `UFER`. Stand 2026-12-03: 686 Seezellen als Quelle, `OASE` auf 43.511 statt 42.150 Landzellen.
  - `KUESTE` 40 % in Zellen direkt am Meer, eine Zelle weiter 0.
  - `STEHEND` = die Binnengewässer selbst (255). Das ist der einzige Layer mit Werten außerhalb des Landes.
  - `GEZEITEN` in Zellen direkt am Meer (wie `KUESTE`): 40 % × Tidenhub-Faktor × Flachheit. Der Faktor steigt von 50 cm bis 1,5 m Tidenhub auf 1 (größter Wert der angrenzenden Meereszellen), die Flachheit fällt bis 0,2 % Gefälle auf 0 (wie die flache Küste der Böden). Bis 30 km um ganzjährige Flüsse gilt die Küste als flach: An den Mündungen liegt das Brackwasser.

Eine Zelle kann mehrere Kategorien haben (z. B. `FRISCH` und `UFER`).

**Ausgabe:** `data/world/bodenfeuchte.bin` (Kennung `TBBF`, Layer `bodenfeuchte`, `feuchtgebiet`, `TROCKEN`, `FRISCH`, `FEUCHT`, `NASS`, `UFER`, `OASE`, `KUESTE`, `GEZEITEN`, `STEHEND`), Bild `lore/bodenfeuchte.png` (vorherrschende Feuchtekategorie), Einzelbilder unter `lore/ebenen/bodenfeuchte/`.

**Stand 2026-10-24:** vorherrschend Trocken 23,6 %, Frisch 49,4 %, Feucht 26,2 %, Nass 0,8 % des Landes; Feuchtgebietsanteil auf 16 % des Landes über 0. `GEZEITEN` (Stand 2026-10-25) auf 1,7 % des Landes, an 41 % der Küstenzellen über 0.

### Böden

**Verfahren** (Regeln je Boden in `lore/materialien_und_boeden.md` Abschnitt 6, als Daten in `boeden.yaml`):

1. **Zonaler Grundwert** aus der Köppen-Klasse: Hauptboden 70 %, der Rest zu gleichen Teilen auf die Nebenböden. Ein Nebenboden mit Bedingung („in Senken“, „auf Kalk“, „auf Sand“, „feucht“) bekommt seinen Anteil nur dort, sonst geht er an den Hauptboden. Ebenso kann ein anderer Boden unter einer Bedingung an die Stelle des Hauptbodens treten (Cfa: Rotgelberde, wo es dauerhaft feucht ist; Dfa: Braunerde statt Schwarzerde, wo es dauerhaft feucht ist). Kalk bzw. Sand: Anteil von Kalkstein + Marmor bzw. Sandstein ab 25 %. Feucht: Bodenfeuchte `FEUCHT` vorherrschend. Senke: Zelle liegt mindestens 10 m unter dem Überlauf ihrer Senke (Höhe von der Küste her aufgefüllt; 6,7 % des Landes).
2. **Übergang Schwarzerde** (Waldsteppe): BSk-Zellen bis 250 km vor Dfa/Dfb/Dwa/Dwb/Cfa/Cfb und umgekehrt bekommen Schwarzerde als Hauptboden (Streifen 500 km). Cfa/Cfb gehören dazu, weil auch der Übergang von kühler Steppe zu feuchtem Grasland tiefe Humusböden bildet.
3. **Überschreibungen** in fester Reihenfolge. Jede Regel setzt ihren Boden auf einen Anteil der Zelle, die übrigen schrumpfen im selben Verhältnis:
   - Gestein: Ist das vorherrschende Gestein Kalkstein oder Marmor, wird der Kalkanteil zu Terra rossa (Cs) bzw. Rendzina. Basalt, Andesit oder Tuff → Vulkanboden nur in jungen Vulkangebieten: im Gesteinsraum `HOTSPOT` voll, in `INSELBOGEN` und `KUESTENBOGEN` mit 40 % der Stärke (Asche fällt um die einzelnen Vulkane, nicht über den ganzen Bogen). Alter Basalt in allen anderen Gesteinsräumen verwittert zu Vertisol. Sandstein bei Bodenfeuchte `FEUCHT` → halber Sandsteinanteil Podsol. Rendzina, Vulkanboden und Vertisol nicht in BW und E (brauchen Feuchte zur Bildung).
   - Windablagerungen: Sandmeere auf 25 % der BWh-Fläche (geglättetes Rauschen, Strukturgröße 6 Zellen), dort 70 % Sandboden. Löss siehe unten.
   - Gewässer: Flussauen breiter als der `UFER`-Streifen, damit große Flüsse fruchtbare Täler bekommen: Anteil der Flusszelle 40 / 60 / 80 % je Klasse 1–3, Streifen 30 / 60 / 100 km; Feuchtgebietsanteil → Gley, in kühlen Klassen (Cfc, Dfb, Dfc, Dfd, Dsc, Dsd, Dwb, Dwc, Dwd, ET) Moor; in BW/BS Senken, deren Wasser entlang der Fließrichtung in einem Endsee oder einer Endsenke endet, und die Uferzellen der Endseen → 50 % Salzboden (T-117; Stand 2026-12-03: 1,34 % und 0,05 % des Landes); Trockenflüsse → 30 % Sandboden.
   - Küste: Zellen am Meer mit Gefälle unter 0,2 %: in BW/BS 30 % Salzboden, sonst über Sandstein oder im Becken 30 % Sandboden.
   - Hangneigung: mittleres Gefälle der Heightmap-Pixel einer Zelle (8192 × 4096). Fels-Anteil steigt von 0 bei 1 % bis 80 % bei 3 % Gefälle. Die Pixel sind 4,9 km breit, das Gefälle bleibt daher klein: 90 % des Landes liegen unter 0,9 %, 99 % unter 2,6 %.
   - Hochgebirge (Zone 13, ab 2500 m): zusätzlich 50 % Fels, weil die Hangregel steile Hänge auf dieser Auflösung nicht sieht.
   - Eis: Gesteinsraum `EISSCHILD` und EF → ganz Eis.

**Ausgabe:** `data/world/boeden.bin` (Kennung `TBBO`, je Boden ein Anteilslayer, Summe je Landzelle 255, dazu ein Layer `hauptboden` mit der Position des Bodens in `boeden.yaml` ab 1, 0 = Wasser), Bild `lore/hauptboden.png`, Einzelbilder unter `lore/ebenen/boeden/`.

**Stand 2026-10-24** (vorherrschend, Anteil am Land): Braunerde 21,9 %, Kastanienerde 16,0 %, Rotgelberde 13,1 %, Wüstenrohboden 9,5 %, Roterde 7,8 %, Laterit 6,6 %, Auenboden 4,8 %, Fels 4,7 %, Sandboden 3,3 %, Schwarzerde 2,9 %, Salzboden 2,8 %, Vulkanboden 1,6 %, Rest unter 1,5 %. Fruchtbarkeit im Mittel 2,46 (Fläche gewichtet), 16 % des Landes ab 3,5.

Verlauf der Abstimmung: Die erste Tabelle folgte der Erde, wo warme Böden arm sind (Fruchtbarkeit 2,28). Danach wurde die Welt fruchtbarer gemacht (Cfa Braunerde, BSh Kastanienerde statt Kalkkruste, Vertisol in Aw/As überall, breitere Auen; 2,61, Braunerde 28,8 %). Im Vergleich mit groben Erdwerten waren dann Vulkanboden (6,5 %) zu häufig, Fels (2,0 %), Sandboden (0,1 %) und Schwarzerde (0,3 %) zu selten und Braunerde zu häufig; daraus die Regeln für junge Vulkangebiete, alten Basalt, Sandmeere, Hochgebirge, feuchtes Cfa und den breiteren Schwarzerde-Gürtel. Braunerde und Kastanienerde bleiben bewusst über den Erdwerten (etwa 12 % und 4 %), Gley, Moor, Podsol und Permafrost darunter, weil die Welt wärmer ist (D-Klimate 14 %, E-Klimate 1 %).

- TODO: Löss braucht die Windrichtung (T-039). Bis dahin entfällt die Löss-Regel, der Layer `loessboden` ist leer; einen Ersatzweg gibt es nicht.
- E - Salzböden an Enden von Flüssen (2026-12-03, T-117): Salz sammelt sich, wo das Wasser nicht abfließt. Salzboden in Senken nur, wenn ihr Wasser in einem Endsee oder einer Endsenke endet (Fließrichtung 10, `tools/fluesse.py` `drains_to_sink`), dazu in der Uferzelle der Endseen, beides in BW/BS. Senken, deren Wasser weiterläuft, bekommen kein Salz mehr. Gezeichnetes Wasser der Heightmap steigt seitdem in seiner Senke (Abschnitt 7, Seen).
- O - Kiesanteil entlang von Trockenflüssen (`materialien_und_boeden.md` 6.3) ist kein Boden; gehört zu den Lagerstätten (T-082).
- E - Die großen Salzbodenflächen um die Binnengewässer in der Mitte des Ostkontinents (Senken in BW/BS) bleiben (2026-10-24). Die Vulkanboden-Fläche im Westen des Ostkontinents nördlich des Äquators ist Gesteinsraum `HOTSPOT` auf dem Festland.

---

## 12. Pflanzen

Liste und Angaben je Pflanze: `lore/pflanzen.md`.

**Eignung je Zelle:**

```
eignung = K(köppen) × B(boden) × W(wasser) × H(höhe) × S(salz) × rauschen(startwert)
```

- **K:** Gewicht der Köppen-Klasse (Kernzone 1,0, Randzone 0,5). Randzone = angrenzende Klasse innerhalb eines Streifens (O - Vorschlag: 150 km, siehe Umsetzung).
- **B:** bevorzugter Boden 1,0, tolerierter 0,5, ausgeschlossener 0, gewichtet nach den Bodenanteilen der Zelle; dazu der pH-Abgleich.
- **W:** passende Wasserkategorie 1,0, sonst 0 oder abgeschwächt.
- **H:** nur bei angegebenem Höhenbereich; die meisten Höhenwirkungen stecken schon in der Köppen-Klasse.
- **S:** Salzboden ohne Salztoleranz → 0.
- **Rauschen:** niederfrequent, damit Pflanzen fleckig wachsen.

**Regionen und Linien:** Jede Pflanze wächst nur in ihrer Heimat, einer oder mehreren der 7 Regionen (Design-Referenz Abschnitt 5); eine kleine Grundflora ist weltweit. Pflanzen mit Linie bekommen je Region ihrer Verbreitung einen eigenen Layer (`<id>_<region>`).

**Prüfungen:** Warnung für jede Pflanze ohne Vorkommen und für jede Landzelle außer Eis ohne Pflanze. Abdeckung der Grundbedürfnisse (Nahrung, Holz oder Brennmaterial, Faser) je Zelle; fehlende Kombinationen werden geloggt, nicht aufgefüllt (Zielwert, Design-Referenz Abschnitt 4).

**Ausgabe:** `data/world/pflanzen.bin` (Kennung `TBPF`), Bild `lore/pflanzen_vielfalt.png` (Anzahl Pflanzen je Zelle), Einzelbilder unter `lore/ebenen/pflanzen/`.

**Umsetzung** (T-079, `tools/pflanzen.py`, Daten prüfen und Bodengewichte in `tools/pflanzen_daten.py`, Inhalte `data/nature/pflanzen.yaml`, Lauf rund 60 s). Alle Zahlenwerte sind O - Vorschlag und im Werkzeug als Annahmen markiert:

- **K:** Kernklassen mit Gewicht 1, Angaben wie „(Rand)“ oder „(warm)“ 0,5. Bedingungen nur in einer Klasse stehen in der YAML an der Klasse (Wasser, Höhe, Küstenabstand), etwa Baumwolle in BSh nur an Oase und Ufer. Randzone: Zellen anderer Klassen bis **150 km** von den unbedingten Kernklassen bekommen 0,5.
- **B:** Gewicht je Boden aus seiner Fruchtbarkeit (0–5): ohne Angabe 0,1 / 0,6 / 0,8 / 1 / 1 / 1, bei `ARM` ab 1 überall 1, bei `FRUCHTBAR` 0,05 / 0,3 / 0,5 / 0,75 / 1 / 1. Bevorzugte Böden 1, die übrigen dann × 0,6; tolerierte mindestens 0,8; ausgeschlossene, Eis und (ohne Salztoleranz) Salzboden 0; pH-Spannen ohne Überschneidung × 0,3. B ist die Summe der Bodenanteile der Zelle × Gewicht. Auf Binnengewässern und für Wasserpflanzen und Algen zählt der Boden nicht.
- **W:** Summe der Anteile der passenden Wasserkategorien, höchstens 1. Die Nachbarstufe einer passenden Feuchtestufe (TROCKEN – FRISCH – FEUCHT – NASS) zählt halb. Ohne diese Abschwächung fehlten Faser und Nahrung in der feuchteren Steppe, weil viele Trockenpflanzen nur `TROCKEN` haben.
- **H:** Höhenbereich hart. „Gebirge“, „Hochland“ und „Hang“ an einer Klasse bedeuten ab 1000 m (wie `ALTGEBIRGE`), „Hochgebirge“ ab 2500 m (Zone 13).
- **Hang:** volles Gewicht ab 0,8 % Gefälle, in der Ebene 0,25. **Frostfrei:** kältester Monat über 0 °C (`temperature_coldest_month`). **Inseln:** × 1,5 auf Landflächen unter 2,5 Mio. km².
- **Rauschen:** geglättet (Strukturgröße 8 Zellen), Faktor 1 + 0,3 · Rauschen, begrenzt auf 0,4–1,6. Unter einer Eignung von 0,05 gibt es kein Vorkommen. Danach wird je Layer normalisiert (beste Stelle = 255).
- **Regionen:** Grenzen als Linien in `lore/regionen_grenzen.png` (2160 × 1080, transparent, deckender Pixel = Grenze; übertragen aus der Skizze des Entwicklers vom 2026-10-25, das linke Ende im Meer bis an den Kartenrand verlängert), Namen und je ein Punkt in `lore/regionen.yaml`. Die Flächen zwischen den Linien sind die Regionen; der Kartenrand begrenzt, Ost und West laufen nicht um. Linienzellen und Splitter ohne Punkt gehen an die nächstgelegene Region. Hängen zwei Punkte zusammen, bricht das Werkzeug ab (Linie nicht geschlossen). Bild `lore/regionen.png`. Layer einer Linie ohne Vorkommen in einer Region entfallen.
- Fiktive Pflanzen mit `active: false` werden übersprungen. Schatten, Brandflächen und Nebel stehen in den Daten, wirken aber noch nicht (TODO, siehe Konkurrenz unten).

**Stand 2026-10-25** (nach der Bindung an Regionen, T-091, und den Ergänzungen T-093): 226 aktive Pflanzen, davon 31 weltweit und 4 Linien (Säulenkaktus, Akazie, Eiche, Kiefer), 250 Layer, 7,5 MB, Lauf rund 70 s. Im Mittel 14 Pflanzen je Landzelle (Median 13, höchstens 45), vor der Bindung 35. Ohne Pflanze sind 0,6 % des Landes. Grundbedürfnisse fehlen auf: Nahrung 0,9 %, Faser 9,8 %, Holz oder Brennmaterial 12,4 % des Landes (Stand nach T-117, 2026-12-03; nach Regel 8 der Klimazonen 9,6 und 12,2 %, davor 10,4 und 13,2 %), fast nur in den Kernwüsten (BWh) von Ost-Mitte und Ost-Süd (je rund 21 %). Laut Design-Referenz Abschnitt 4 gibt es dafür Ersatz oder Handel. Die Werte je Region schreibt das Werkzeug ins Log. Jedes Volk hat im Umkreis seines Mittelpunkts mindestens ein Gewürz und zwei Grundnahrungsmittel (Prüfung 2026-10-25). Seit `GEZEITEN` vorliegt (T-085): Mangrove auf 0,25 % des Landes an den tropischen Küsten beider Festländer, Nipapalme auf 0,07 % an den Inseln des Südostens, Queller auf 3,0 %.

- E - Fehlendes Holz in den Kernwüsten bleibt: Ersatz oder Handel (Design-Referenz Abschnitt 4, 2026-10-25).

- O - Konkurrenz innerhalb einer Wuchsform (Bäume einer Zelle teilen sich den Platz). Ohne sie lässt sich „Schatten“ nicht abbilden.

---

## 13. Atlas-Karte (T-118)

Die Atlas-Karte ist die Grundlage, um Länder und Fraktionen zu zeichnen, und der Blick darauf, ob sich die Welt natürlich anfühlt. Sie erzeugt keine Weltdaten, sondern setzt die vorhandenen zu einem Bild zusammen: `tools/atlas.py`, Lauf rund 11 s, ganz am Ende der Kette (nach `tools/landmaske.py`). Alle Farben und Zahlen sind O - Vorschlag und im Werkzeug als Annahmen markiert.

- **Ausgabe:** `lore/atlas.png` in voller Auflösung 8192 × 4096, ohne Gitter und Text, als Zeichengrundlage. `lore/atlas_gitter.png` ist dasselbe Bild mit Gradnetz alle 10° (Äquator kräftiger) und Gradzahlen am oberen und linken Rand. Namen gibt es noch keine, also auch keine Beschriftung.
- **Land:** gedämpfte Vegetationsfarbe je Köppen-Klasse (Regenwald dunkelgrün, gemäßigter Wald, Nadelwald, Savanne oliv, Steppe gelbbraun, Wüste sand, Tundra grau), EF und Gesteinsraum `EISSCHILD` weiß. Wasserzellen des Rasters bekommen die Farbe des nächsten Landes, die Farben werden um eine Rasterzelle geglättet (gegen Treppen an den Klimagrenzen) und bilinear hochskaliert. Von 1200 bis 3200 m geht die Farbe in Höhenfarben über (braun 1500–3500 m, grau ab 4500 m, weiß ab 6000 m).
- **Wasser:** Land und Wasser aus `landmaske.bin`, Ozean und Seen aus `gewaesser.bin` (jedes Wasserpixel übernimmt die Nummer der nächsten Wasserzelle des Rasters). Meer nach Tiefe mit weichem Übergang am Schelf, Seen nach Tiefe unter ihrem Spiegel, Endseen heller und grünlicher (Salz). Endsenken ohne See werden nicht eigens gezeigt.
- **Reliefschattierung:** Licht aus Nordwest, 45° hoch, Höhe nach Glättung (σ 1 Pixel) 40-fach überhöht. Eine ebene Fläche behält ihre Farbe; Faktor 1 + Stärke · (Licht − 1) mit Stärke 0,45 an Land, bis 0,70 auf hellen Flächen (Wüste, Steppe), damit dort das Relief sichtbar bleibt, und 0,25 auf dem Meeresboden. Seen bleiben ungeschattet.
- **Flüsse:** Linien von Zellmitte zu Zellmitte entlang `fliessrichtung.bin`, Mündungen bis zur nächsten Meereszelle. Ganzjährige Flüsse blau, je Klasse breiter (2, 3, 4 Pixel), Trockenflüsse 1 Pixel blass graublau.

**Befund 2026-12-03:** Der gleich breite helle Saum vor allen Küsten liegt in den Daten, nicht an der Farbgebung: Der Meeresboden von Version 6 (Abschnitt 4, Meeresboden) gibt überall dasselbe Küstenprofil vor. Zwölf Seen sind größer als 130.000 km², darunter der Endsee im Graben bei 70° O, 12° S (1,1 Mio. km²), bei 86° O, 14° S (555.000 km², fast kreisrund) und die zerfranste Seenplatte bei 42° O, 0° (533.000 km², ein flaches Becken knapp unter dem Seespiegel). Ob die Heightmap dort nachgearbeitet wird, ist offen (T-119).
