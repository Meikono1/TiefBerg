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
2. Meeresspiegel **0,3** (ab Version 10: **0,5**, Abschnitt 4, Skala ab Version 10), Gipfelhöhe **8,85 km über dem Meeresspiegel**
3. Keine eigene Maske mehr: Land ist, was über dem Meeresspiegel liegt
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

Entscheidung 2026-12-03: Der neue Simulator wird vorerst nicht verwendet. Die alten Klimadaten (Abschnitte 5 und 6) bleiben Quelle; die Werkzeuge rechnen auf `Version 8 HM.png` (T-111). Die Klimazonen bleiben ohne Höhenkorrektur: Sie sind gestaltetes Klima, und eine Neuberechnung mit den Höhen von V8 brachte zu viel Wüste und Hitze. Einzige Ausnahme ist Regel 8 in Abschnitt 5 (Regenwald Ost). Entscheidung 2026-12-07 (T-110): Seit dem großen Update (0.2.5) bricht der Simulator auch bei Erdwerten nach wenigen Minuten ab, im schnellen wie im detaillierten Modell. Das alte Klima ist damit endgültig; an das neue Relief wird es mit eigenen Regeln angepasst (T-141). Ein späterer stabiler Simulator kann es ersetzen, das wäre eine neue Aufgabe. Umgesetzt 2026-12-15: Abschnitt 6, Klima ans neue Relief.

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
- Becken: Gesteinsraum RIFT; Gesteinsraum BASIN mindestens 150 km von der Küste und 50 m unter dem weiten Umland (Glättung rund 3°); sonst geschlossene Senken ohne Abfluss ab 20 m Tiefe (auf einem Viertel der Auflösung gesucht).
- Tafelland: ab 600 m und ruhig (Standardabweichung der Umgebung, rund 0,35°, unter 120 m).
- Altgebirge: Gesteinsraum OLD_OROGEN ab 700 m, anderswo ab 1000 m bei unruhigem Gelände.
- Hochgebirge: junge Gesteinsräume (COLLISION, OPHIOLITE, CONTINENTAL_ARC, ISLAND_ARC, HOTSPOT) ab 1800 m, überall ab 3000 m.
- Eisschild: Gesteinsraum ICE_SHEET. Danach Mehrheitsfilter über 5 Pixel gegen Sprenkel.
- Ergebnis (Anteil der Landfläche): Tiefland 37 %, Hügelland 35 %, Becken 8 %, Tafelland 4 %, Altgebirge 9 %, Hochgebirge 6 %, Eisschild 1 %.

**Nachmalen:** Der Entwickler malt auf der Vorlage nach und speichert als `lore/relief_absicht.png` (PNG, nie JPG). Das Werkzeug schreibt diese Datei nie. Abweichende Farben ordnet das Reliefwerkzeug der nächsten Klasse zu und meldet sie. An Küsten muss nicht genau gemalt werden. Ein Pass ist eine Lücke in einer anderen Klasse quer durch eine Kette.

**Sonderfarben** (Standardfarben des Malprogramms):

| Merkmal | Farbe | Wirkung |
|---|---|---|
| Wahrzeichen-Berg | Lila 163, 73, 164 | Fleck in Größe des Bergfußes; dort entsteht der höchste Berg der Welt (8849 m), einzeln und steil. Es zählt nur der größte Fleck |
| Durchgang | Schwarz 0, 0, 0 | Strich quer durch eine Kette; dort entsteht ein schmales, tiefes Tal (rund 50 km breit). Klippen und Engstellen darin sind Orte im Ortsgraph (T-096), kleiner als ein Pixel der Weltkarte |

**Stand 2026-12-01:** Wahrzeichen-Berg in der Lücke der Zentralkette nahe dem Spielgebiet am Anfang, wo drei Platten zusammenschieben; ein natürliches Weltwunder. Grund in der Lore offen (O; Ideen des Entwicklers 2026-12-16: religiöse Bedeutung, Ort der Kobolde, Ausgangspunkt der Drachen). Durchgänge sind nur als Lücken gemalt, und dabei bleibt es (Entscheidung 2026-12-07, T-113): Die Welt ist, wie sie ist; die Völker richten sich nach den vorhandenen Sätteln und Lücken, Handelswege werden nicht ins Gelände gezeichnet. Im Nordwestland („England“) wurde Hochgebirge auf Altgebirge gesetzt: Hügelland mit rauen Höhenzügen statt einer Hochgebirgskette.

### Relief aus der Absichtskarte (Export Version 8, T-113)

**Umsetzung:** `tools/relief.py` (Bausteine in `tools/relief_werkzeuge.py`) liest `relief_absicht.png`, `Version 6 HM.png`, das gestaltete Zonenbild `02-climate_zones-raw.png` (Abschnitt 5) und `lore/flussvorgaben.yaml` (Abschnitt 7) und schreibt `lore/Version 8 HM.png` (16 Bit, 8192 × 4096, Skala wie Version 6) sowie die Vorschau `lore/relief.png` (Schummerung). Meer, Meeresboden und Küste kommen unverändert aus Version 6; nur das Land wird neu gebaut. Ausnahme: Quellseen vorgegebener Flüsse werden Land (Senke, siehe Punkt 11). Version 7 ist derselbe Stand ohne Punkt 11 und wird nicht mehr erzeugt. Gerechnet wird auf 4096 × 2048 (9,8 km je Zelle), danach bikubisch auf volle Auflösung mit Feinstruktur: 30 % der örtlichen Unruhe (Standardabweichung der Höhe über rund 20 km), mindestens 6 m, auf dem Eisschild ein Zehntel davon. Ebenen und Hochflächen bleiben so glatt, Gebirge werden kleinteilig. Laufzeit rund 3,5 min.

**Ortsfest (T-157, 2026-12-16):** Eine Änderung der Absichtskarte wirkt nur in ihrer Gegend und den Einzugsgebieten, die dorthin entwässern. Dafür liest das Werkzeug nichts, was erst aus der Heightmap entsteht: EF kommt aus dem Zonenbild, nicht aus `koeppen.bin` (die über `klima.py` und `klimazonen.py` aus dieser Heightmap folgt; das Relief hinge sonst vom Lauf davor ab). Bei der Senkenfüllung entscheidet bei gleicher Höhe die Zellnummer (sonst hing die Reihenfolge in Ebenen vom ganzen Raster ab, und ein neues Gebirge im Süden verschob Abfluss und Erosion im Flachland der ganzen Welt). Die Grate von Hoch- und Altgebirge werden über das ganze Land gestreckt statt nur über die Gebirge (Punkt 4 und 5). Probe: mit der Absichtskarte vor T-157 außerhalb von 1000 km um die Änderung 0,37 % des Landes über 1 m anders, fast alles in einem Einzugsgebiet nördlich davon; vorher 3,8 %, verteilt über die Welt. Die Umstellung selbst hat das Land einmalig verschoben (8,8 % über 1 m, 0,38 % über 50 m, höchstens 497 m).
- O - Die Neigung der Tafelländer kommt aus dem gemeinsamen Zufallsstrom, eine Zahl je Tafelland. Entsteht oder entfällt eines, verschiebt sich das Rauschen der ganzen Welt. Eine eigene Quelle je Tafelland würfelt das Relief einmal ganz neu (Probe 2026-12-16: 90 % des Landes anders) und ist darum nicht umgesetzt; nötig erst, wenn ein Tafelland neu gemalt wird.

Annahmen (O - Vorschlag), Startwerte für die Abstimmung in Runden:

1. **Eis:** Landzellen mit EF im Zonenbild werden zusätzlich Eisschild, außer in Hoch- und Altgebirge (dort stammt EF von den alten Gipfelhöhen und bedeutet Gletscher, keine Eiskuppel). Ein Küstensaum von 120 km ± 50 km (Rauschen) bleibt eisfrei und wird Altgebirge (Küstengebirge); die Kuppel beginnt dahinter.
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

### Seen im Relief (Export Version 9, T-119)

Die Seen aus Version 8 waren flach: Becken bekamen nur eine Mulde von 250 m, und gezeichnetes Wasser behielt den Boden aus Version 6 (10 m + 2,5 m je km Uferabstand, höchstens 250 m), der im Grabensee als glatte Ovale sichtbar war. Ein eigener Schritt vertieft deshalb die Seen und baut zwei Sonderformen.

**Umsetzung:** `tools/relief_seen.py` liest `lore/Version 8 HM.png` und `lore/reliefformen.yaml` und schreibt `lore/Version 9 HM.png` (Skala wie Version 8) sowie `lore/relief_seen.png` (Seetiefen). Die Seen rechnet das Werkzeug selbst aus Version 8, mit derselben Wasserbilanz wie `tools/fluesse.py`; es braucht keine früheren Ergebnisse und liefert bei jedem Lauf dasselbe. Laufzeit rund 15 s. Annahmen (O - Vorschlag) im Werkzeug:

1. **Vertiefen:** Nur Pixel unter dem Seespiegel werden tiefer, Ufer und Spiegel bleiben. Jede zusammenhängende Wasserfläche ab 20 Pixeln bekommt als größte Tiefe 3,5 m je km ihres größten Uferabstands, höchstens 600 m, Profil `(Uferabstand / größter Uferabstand)^0,7`, Schwankung ± 25 % in Strukturen um 60 km (nie über die größte Tiefe). Schmale Flächen wie die Seenplatte im Regenwald bleiben so flach, große Seen werden einige hundert Meter tief.
2. **Grabensee** (`kind: graben`): größte Tiefe 1500 m; die Tiefe folgt dem Uferabstand und bildet so eine lange Rinne. Im Uferband von 60 km schwankt das Gelände um bis zu 45 m (Strukturen um 80 und 30 km); danach ist See, was unter dem Spiegel liegt und mit ihm zusammenhängt. Das ergibt Buchten und Landzungen.
3. **Einschlagskrater** (`kind: krater`, Entscheidung 2026-12-03: uralt und abgetragen, Einschlag lange vor den heutigen Völkern und Tieren, ohne Zentralberg): Radius 420 km, Unrundheit ± 8 % großräumig und ± 4 % kleinräumig. Ebener Boden 800 m unter dem bisherigen Seespiegel (± 40 m); breiter Innenhang von 60 % bis 95 % des Radius (abgerutschte Terrassen) zum Ringwall, der 320 m über dem Umland liegt, stark schwankend (± 60 %), aber mindestens 30 m über dem bisherigen Spiegel. Außen fällt er bis 120 % des Radius auf das alte Gelände ab. Ein zerbrochener Hügelring bei 45 % des Radius ragt bis 350 m über den Spiegel und bildet einen Inselbogen. Die Abflusswege von Version 8 mit mindestens 1000 km² Einzugsgebiet bleiben als Täler durch den Wall offen (halbe Breite rund 15 km), damit Zu- und Abfluss wie vorher laufen. Ohne diese Täler schnitt der Wall den See vom Zufluss ab, und davor staute sich ein neuer Endsee von über 180.000 km².
4. **Seeboden unter 0 m** zählt in allen Werkzeugen als gezeichnetes Wasser (Abschnitt 7, Seen): Diese Seen bleiben immer See. Bei Seen mit Spiegel über dem Meer zählt ihr Raster der Weltdaten dadurch mehr Zellen als See, an der Uferlinie in voller Auflösung ändert sich nichts.

**Ergebnis 2026-12-03:** Grabensee 1500 m tief, Endsee von 1,11 Mio. km² (vorher 1,10 Mio.), jetzt ein Binnenmeer mit Spiegel auf Meereshöhe: Sein vertiefter Boden liegt fast ganz unter 0 m und zählt als gezeichnetes Wasser, und der Zufluss reicht nicht, um ihn darüber zu heben (vorher Spiegel 54 m); Krater Durchflusssee, Spiegel 262 m wie vorher, Zufluss rund 13.800 m³/s (vorher 14.000); die übrigen großen Seen 380–600 m tief. Die Mittelpunkte im Wasser sind dieselben wie vorher (T-071).

- O - Der Klimalauf (T-110) kennt Version 9 noch nicht; Seetiefe und Meeresboden sollen das Klima nicht spürbar ändern (Entscheidung 2026-12-03), Strömung und Flussrichtung werden mit dem nächsten Lauf neu betrachtet.

### Platten (T-121)

Der Meeresboden von Version 6 rechnete die Tiefe nur aus dem Küstenabstand, der Schelf lief deshalb wie eine versetzte Kopie um jede Küste. Rücken, Gräben und Bruchzonen sollen stattdessen aus tektonischen Platten folgen, damit Meeresboden und Gebirge dieselbe Geschichte erzählen: Wo zwei Platten auseinanderdriften, wächst ein Ozeanrücken (an Land reißt ein Grabenbruch auf); wo Ozean unter eine andere Platte taucht, liegt ein Tiefseegraben vor einer Gebirgsküste oder einem Inselbogen; wo zwei Kontinente zusammenstoßen, türmt sich ein Faltengebirge wie die Zentralkette.

**Plattengrenzen:** vom Entwickler skizziert (2026-12-03) und in `lore/platten.yaml` als Linien übernommen. Ergänzt als Vorschlag: An den Polen trafen je vier Linien in einem Punkt zusammen; jetzt enden sie paarweise in Dreierkreuzungen um 80° Breite, und je eine Grenze läuft über den Pol. Am Kartenrand im Südosten lagen die Enden einer Linie rund 24° Breite auseinander und sind nun verbunden. Östlich der Zentralkette trafen sich vier Linien, die Abzweigung nach Südosten liegt jetzt ein Stück weiter östlich. An der Westkordillere und an den Südanden lief die Skizze über das Gebirge; die Grenze ist dort der Graben und liegt deshalb vor der Küste, wo das Meer 150 km von Land entfernt ist (das Gebirge steht auf der oberen Platte). Abgleich mit den Gesteinsräumen (T-123, 2026-12-06): Südlich von 20° S lief die Grenze an der Westkordillere auf der Innenseite der Südhalbinsel, die Halbinsel lag dadurch auf der Platte des Südwestmeers, und auf mehreren Stücken tauchte der Westkontinent ab. Die Grenze liegt jetzt vor ihrer Westküste. Die Grenze durch den Ostkontinent lag 300–530 km westlich des Grabenbruchs und folgt jetzt seiner Achse.

**Bewegung und Art der Grenzen:** Jede Platte hat eine Richtung und Geschwindigkeit am Mittelpunkt und dreht sich starr um die passende Achse. Die Art jeder Grenze rechnet `tools/platten.py` alle 50 km aus der Bewegung beider Seiten (Annahmen, O - Vorschlag): Relativbewegung unter 1 cm/Jahr ruhig; Öffnen oder Schließen kleiner als das Aneinander-Vorbeigleiten Verschiebung; sonst Rücken (auseinander), Kollision (zusammen, beide Seiten bis 600 km mindestens zur Hälfte Land) oder Graben (zusammen; die Seite mit weniger Land taucht ab, entschieden je zusammenhängendem Grabenlauf über die Summe der Landanteile, damit sie nicht an jeder Insel wechselt). Die Bewegungen sind so gewählt, dass die vorhandenen Gebirge passen: Der Ostkontinent östlich des Grabens schiebt nach Norden in die Zentralkette, westlich des Grabens driftet er nach Westen (Grabenbruch), der Große Ozean taucht im Osten unter die Westkordillere, das südliche Westmeer unter die Südanden.

**Ergebnis 2026-12-06 (T-123):** 11 Platten, Grenzen rund 52.200 km Rücken, 34.200 km Graben, 8.900 km Kollision, 48.600 km Verschiebung, 3.150 km ruhig (2026-12-03 vor dem Abgleich: 51.600 / 32.500 / 10.700 / 48.600 / 3.100 km). Bild `lore/platten.png` (Karte mit Bewegungspfeilen, Gräben mit Zähnen zur abtauchenden Seite) und `lore/platten_globus.png` (Nordpol, Südpol, vier Seitenansichten).

**Aktive und erloschene Bögen (T-123, Entscheidung 2026-12-06):** Ein Küsten- oder Inselbogen ist aktiv, wenn er auf der oberen Platte bis 600 km hinter einem Graben liegt, unter den die Nachbarplatte abtaucht (`platten.ARC_REACH_KM`, O - Vorschlag); ein zusammenhängender Bogen ist ganz aktiv oder ganz erloschen (`platten.active_arcs`). Aktiv sind Westkordillere und Südanden. Alle Inselbögen sind erloschen: Karibik-Bogen, Tropen-Archipel mit `borneo` und `neuguinea`, Doppelinsel, und auch der Bogen östlich der Zentralkette und die Reihe im Nordozean. Für diese beiden wurde geprüft, die Grenze an sie heranzulegen; weil der Große Ozean nach Nordosten zieht, wird die Grenze am Nord-Süd-Bogen zum Rücken und im Nordozean zur Verschiebung (Scherung 5,9 cm/Jahr gegen 5,2 cm/Jahr Schließen), auch bei schnellerem Nordostmeer. Die Bewegungen der Skizze bleiben. Erloschene Bögen behalten ihren Gesteinsraum (Andesit, Tuff, Porphyrkupfer bleiben), haben aber keinen Graben, keinen jungen Vulkanboden (Abschnitt 11) und zählen nicht als aktiver Rand für Schelf und Küstenebenen.

- O - Die Gesteinsräume (Abschnitt 9) kommen weiter aus eigenen Ketten, nicht aus den Platten; ob ein Bogen aktiv ist, folgt aus den Platten.

**Skala ab Version 10 (Entscheidung 2026-12-03):** Unter dem Meer reichte die Heightmap nur bis 3792 m. Ab Version 10 liegt der Meeresspiegel bei Grauwert 0,5 statt 0,3, linear wie bisher: Gipfel 8849 m bei 1,0, tiefster Punkt 8849 m unter dem Meer bei 0, 0,27 m je Stufe. `tools/ebenen.py` führt die Skala je Fassung (`Scale`; Version 6 bis 9 `SCALE_TO_V9`). In der Klimasimulation ist dann Meeresspiegel 0,5 einzustellen (T-110).

### Meeresboden aus Platten (Export Version 10, T-121; Version 11, T-123; Version 12, T-157)

`tools/meeresboden.py` liest `lore/Version 9 HM.png` (Skala bis Version 9) und schreibt `lore/Version 12 HM.png` (Skala ab Version 10; Version 10 aus T-121 bleibt als Stand ohne Tiefseeberge liegen, Version 11 als Stand vor dem Südkamm) sowie `lore/meeresboden.png` (Meerestiefe mit Legende). Nur Ozeanpixel bekommen einen neuen Boden; Land und Seen bleiben auf den Meter gleich, das Werkzeug bricht sonst ab. Der Boden wird auf halber Auflösung (rund 10 km je Pixel) gerechnet und hochskaliert; Abstände zu Küste und Linien sind Großkreisabstände. Laufzeit rund 50 s. Annahmen (O - Vorschlag):

1. **Schelf:** Breite aus dem Hinterland wie in der Vorlage (`tools/meeresboden_vorlage.py`, Bild `lore/meeresboden_vorlage.png`): rund 220 km vor Tiefland (mittlere Landhöhe im Umkreis von 250 km bis 150 m), 30 km vor Bergland (ab 900 m), 20 km vor aktiven Rändern (Kollision, Ophiolith und aktive Bögen bis 300 km; erloschene Bögen zählen nicht, T-123), 15 km um Vulkaninseln; Inseln höchstens 0,3 · Wurzel ihrer Fläche; großräumig schwankend (Faktor exp(± 0,6) in Strukturen um 500 km). Jedes Meerpixel übernimmt die Breite der nächsten Küste, weich gezeichnet über 80 km, damit benachbarte Küsten ineinander übergehen. Tiefe 10 m an der Küste bis 140 m an der Schelfkante.
2. **Hang:** 50 km plus 0,6 · Schelfbreite (höchstens 200 km) bis zur Tiefsee.
3. **Tiefsee:** 2700 m auf den Rücken, mit dem Abstand zum nächsten Rücken tiefer bis 5500 m (älterer, abgekühlter Boden; 63 % nach 1200 km). Meere ohne Rücken in 4000 km Umkreis liegen nicht tiefer als 4800 m. Auf jedem Rücken ein Längstal von 350 m. Schwankung ± 250 m in Strukturen um 400 km und ± 90 m um 25 km (Tiefseehügel); die Strukturen sind in km überall gleich groß, auch an den Polen (Ost-West-Glättung mit 1/cos(Breite)).
4. **Gräben:** entlang der Grenzstücke `GRABEN` aus `tools/platten.py`. Stücke einer Grenze mit derselben abtauchenden Platte werden über Unterbrechungen bis 400 km verbunden. Die Skizzenlinie wird zum Bogen geglättet (250 km) und, wo sie näher als 120 km an einer Küste liegt, zur abtauchenden Platte hin verschoben (höchstens 250 km, ebenfalls geglättet); `lore/platten.yaml` bleibt die grobe Skizze, der Graben ist die genaue Lage der Grenze. Sohle 7300 m ± 500 m; Querschnitt asymmetrisch, zur oberen Platte steil (Gauß 25 km), zur abtauchenden flacher (45 km); dort 160 km vor der Achse eine Vorschwelle von 300 m (70 km breit). An den Enden läuft der Graben über 300 km aus. In Meerengen (näher als 120 km an Land) flacher, ab 20 km keiner mehr.
5. **Bruchzonen:** entlang der Grenzstücke `VERSCHIEBUNG` im offenen Meer (jenseits von Schelf und Hang) eine Rinne von 600 m, 15 km breit.
6. **Tiefseeberge (T-123, `tools/meeresboden_berge.py`):** Hotspots sind die Inseln vom Gesteinsraum `HOTSPOT` abseits des Festlands und die `HOTSPOT`-Punkte aus `lore/gesteinsraeume.yaml` (auch die Vulkaninsel unter dem Eisschild), Punkte bis 600 km beieinander sind ein Hotspot. Der Hotspot steht fest, die Platte zieht über ihn: Die Spur läuft vom Hotspot in Bewegungsrichtung der Platte, so weit, wie sie in 50 Mio. Jahren wandert (1 cm/Jahr = 500 km), und endet an der Plattengrenze. Alle 60–140 km ein Berg (seitlich ± 25 km versetzt, Gauß 22–32 km), am Hotspot 3500 m über dem Boden, am Ende der Spur 1500 m (abgekühlt und abgesunken). Dazu vereinzelte Vulkanberge auf altem Tiefseeboden (mehr als 300 km vom Rücken, nicht im Graben, jenseits von Schelf und Hang): 4 je Million km², 800–2500 m hoch, Gauß 8–16 km. Überlappende Berge nehmen den höheren. Kein Gipfel reicht höher als 200 m unter den Meeresspiegel, Land und Küste bleiben gleich. Hotspots auf dem Festland (Hochplateau) ziehen keine Spur.
7. **Rinnen:** vor den Mündungen der Riesenströme (ab 5000 m³/s, Mündungsarme bis 150 km zusammengefasst) quer über Schelf und Hang bis 150 km jenseits der Schelfkante, 500 m tief, 7 km breit.
8. Tiefster Punkt 8600 m (Skala bis 8849 m).

**Ergebnis 2026-12-03 (mit Grabenbögen):** mittlere Tiefe 3798 m, Median 4434 m, tiefster Punkt 8274 m, Schelf (bis 140 m) 10,0 % des Ozeans. Die erste Fassung legte die Gräben als 40 km breite Linie genau auf die Skizze; sie lagen mit Knicken an der Schelfkante und brachen an jeder kurzen Unterbrechung ab. Die Weltdaten wurden mit Version 10 neu erzeugt. Land und Küste sind gleich; durch die neue Skala weicht die Höhe an Land um bis zu 0,12 m ab (Stufe 0,27 statt 0,19 m). In flachen Gebieten kippen dadurch einzelne Fließrichtungen (368 von 2,3 Mio. Zellen, 115 Flusszellen, eine Seezelle), alle Folgeraster ändern sich entsprechend geringfügig.

- O - Die Klimasimulation kennt den neuen Meeresboden nicht; er soll das Klima nicht spürbar ändern (Entscheidung 2026-12-03).

**Ergebnis 2026-12-06 (Version 11, T-123):** 17 Hotspots mit Spuren von 210 bis 3500 km (lang im schnellen Großen Ozean, kurz in den langsamen Platten des Westmeers), 923 vereinzelte Berge auf 231 Mio. km² altem Boden, zusammen 1230 Berge auf 0,8 % der Ozeanpixel. Mittlere Tiefe 3749 m, Median 4403 m, tiefster Punkt 8274 m, Schelf 10,7 % des Ozeans (schmalere Schelfe vor erloschenen Bögen fallen weg). Die Weltdaten wurden mit Version 11 neu erzeugt.

**Version 12 (T-157, 2026-12-16):** Der Südkamm ist in der Absichtskarte in vier Massiven als Hochgebirge gemalt statt Altgebirge um 950 m (Lebensraum der Brutahk, Ziel der Riesen kältester Monat um −12 °C). Kette `relief.py` → `relief_seen.py` → `meeresboden.py`. Im Süden (25–55° S, 28–105° O) liegen jetzt 765.000 km² über 1500 m (Version 11: 71.000 km²); das mittlere Massiv (69° O / 45° S) hat über 200 km im Mittel 3000 m (vorher 1820 m). Hochgebirge weltweit Median 2212 m, 90 % unter 3479 m. Außerhalb des Südens weicht das Land von Version 11 ab durch die einmalige Verschiebung (Relief aus der Absichtskarte, Ortsfest). Der Meeresboden weicht auf 3,3 % des Ozeans ab (höchstens 2257 m), weil `meeresboden.py` Flüsse, Fließrichtung und Gesteinsräume liest, die seit T-141 neu sind.
- E - Kreislauf aufgelöst (T-140, 2026-12-16): `meeresboden.py` liest `rivers.bin`, `flow_direction.bin`, `rock_provinces.bin` und `inland_waters.bin`, die aus dem Land entstehen. Diese Stufen lesen nur den Landstand (`Version 9 HM.png`), der Meeresboden läuft nach ihnen (Abschnitt 8, Weltkette).

### Vulkane (T-125)

Bis T-125 gab es Vulkane nur als Fläche: Der Gesteinsraum sagte „hier ist Vulkanland“, aber nicht, wo ein Berg Feuer spuckt. Jetzt setzt `tools/vulkane.py` einzelne Vulkane als Punkte, damit spätere Regeln am einzelnen Berg hängen können: Asche und junger Boden um den Krater, Obsidian, Bims und Schwefel an aktiven Vulkanen (T-124), Vulkane als Orte und Ausbrüche als Ereignisse. Die Heightmap ändert sich nicht; ein Vulkan sitzt auf dem höchsten Pixel der Heightmap in seiner Zelle.

Die Regeln folgen der Geschichte der Platten (Abschnitt 4, Platten). Wo Meeresboden heute abtaucht, steigt hinter dem Graben eine Reihe junger Schichtvulkane auf, an der Westkordillere und an den Südanden. Über den Hotspots im Meer wächst eine Insel, solange die Platte sie über die heiße Stelle trägt; die Insel am Anfang der Spur ist darum aktiv, die nächste ruht, die älteren sind erloschen. Auf dem Festland wölbt der Hotspot unter dem Hochplateau flache Schildvulkane auf, und an den Schultern des Grabenbruchs stehen wenige, große Vulkane. Die erloschenen Inselbögen tragen alte, abgetragene Kegel, auf großem Land eingebrochene Calderen.

**Regeln** (vom Entwickler bestätigt 2026-12-06 nach der Kandidatenkarte; Zahlen O - Vorschlag), in dieser Reihenfolge; jeder Vulkan hält zu allen vorher gesetzten den Mindestabstand seiner Regel, die höchsten Gipfel (Mittel der Zelle) kommen zuerst:

| Herkunft | Wo | Gipfel | Abstand | Art |
|---|---|---|---|---|
| `CONTINENTAL_ARC` | aktive Bögen, bis 450 km hinter einem Graben auf der oberen Platte | ab 1200 m | 150 km | Schichtvulkan |
| `HOTSPOT` | je Insel einer Hotspot-Gruppe (wie die Tiefseeberge, Punkt 6) der höchste Punkt | – | – | Schildvulkan |
| `CONTINENTAL_HOTSPOT` | Gesteinsraum `HOTSPOT` auf dem Festland, höchstens 8 | ab 1000 m | 200 km | Schildvulkan |
| `RIFT` | Gesteinsraum `RIFT`, höchstens 6 | ab 600 m | 250 km | Schildvulkan |
| `EXTINCT_ARC` | erloschene Bögen | ab 50 m | 280 km | Caldera auf Land ab 50.000 km², sonst Schichtvulkan |

**Zustand:** Hotspots im Meer nach dem Alter in der Spur (Insel am weitesten gegen die Plattenbewegung aktiv, die nächste ruhend, ältere erloschen). An Bögen, Festland-Hotspot und Graben sind je zusammenhängendem Gebiet die höchsten 45 % aktiv (junge Kegel stehen höher), die übrigen ruhen. Erloschene Bögen sind erloschen. Der Zustand steht zum Spielstart fest (Design-Referenz Abschnitt 4).

**Vorgaben:** `lore/vulkanvorgaben.yaml` ergänzt Vulkane (`add`), ändert berechnete (`change`: Zustand, Art, Namensschlüssel, `move_to`) oder streicht sie (`remove`); `at` trifft den berechneten Vulkan bis 100 km Abstand, sonst bricht das Werkzeug ab. Eine ID ergibt sich aus Herkunft und Gipfellage (`kuestenbogen_-139.86_+33.73`), vorgegebene Vulkane tragen ihre eigene.

**Ausgabe:** `data/world/volcanoes.yaml` (je Vulkan `id`, `origin`, `kind`, `state`, `lon`, `lat`, `height_m`, bei Namen `name_key`) und Bild `lore/vulkane.png` (Atlas mit Vulkanen, Farbe nach Zustand, Form nach Art). Laufzeit rund 5 s; braucht Gesteinsräume, Platten und Atlas.

**Nähe zu Vulkanen (T-124):** Was nur um einen tätigen Berg entsteht, hängt an den einzelnen Vulkanen statt am ganzen Gesteinsraum. Vulkanglas wird in Jahrmillionen trüb und zerfällt, Bims wird abgetragen, Schwefel sitzt an Fumarolen und heißen Quellen, und junger Vulkanboden braucht frische Asche. Ein erloschener Bogen behält sein Gestein, aber nichts davon. Die Bedingung `near_volcanoes: { km, states, origins }` (in `materials.yaml` für Vorkommen und Lagerstätten, in `soils.yaml` für die Gesteinsregeln) liest `data/world/volcanoes.yaml` und gibt je Zelle einen Faktor: 1 bis zur Hälfte des Radius vom nächsten passenden Gipfel, dann linear bis 0 am Radius (`vulkane.NEAR_FULL_SHARE`, O - Vorschlag). Gemessen wird auf der Kugel von der Zellmitte zum Gipfel. Darum läuft `tools/vulkane.py` vor `tools/gestein.py` (Pipeline, Abschnitt 8).

Entschieden 2026-12-06 (Radien O - Vorschlag):

| Eintrag | Zustand | Herkunft | Radius | Anteil der Vulkane |
|---|---|---|---|---|
| `obsidian` | aktiv, ruhend | Küstenbogen, Festland-Hotspot, Graben | 40 km | 0,8 |
| `pumice` | aktiv, ruhend | wie Obsidian | 80 km (Fallablagerung) | 0,6 |
| `sulfur` | aktiv, ruhend | alle | 20 km | 0,7 |
| `volcanic` | aktiv, ruhend | alle | 60 km | alle |

Obsidian und Bims entstehen aus kieselreicher Schmelze; die basaltischen Schildvulkane der Hotspot-Inseln im Meer liefern davon kaum etwas. Ruhende Vulkane zählen mit, weil Glas, Bims und Andosol tausende bis zehntausende Jahre halten und Fumarolen auch an ruhenden Bergen dampfen.

**Fundorte (Entscheidung 2026-12-06):** Bei Materialien (nur Verteilung LOCALIZED) sind die Vulkane selbst die Fundorte: je Vulkan ein Fundort am Gipfel statt zufällig verstreuter Punkte, aber nicht an jedem. `share` sagt, an welchem Anteil der passenden Vulkane ein Eintrag vorkommt; ob ein Vulkan ihn hat und wie ergiebig der Fundort ist (0,4–1, `vulkane.NEAR_SITE_MIN`), hängt fest an Eintrag und Vulkan-ID und bleibt, wenn Vulkane dazukommen oder wegfallen. Nicht jeder Vulkan hat Glas, weil nicht jede Schmelze kieselreich genug ist. Die Anteile sind O - Vorschlag. Vulkanboden kennt keinen Anteil: Asche fällt um jeden aktiven und ruhenden Vulkan. Ein Vulkan kann einen Fundort auch sicher tragen: `sites` in `lore/vulkanvorgaben.yaml` (`change` oder `add`) steht danach in `volcanoes.yaml` und gilt unabhängig vom Anteil, sofern der Vulkan zu Zustand und Herkunft der Regel passt (sonst Abbruch). Vorgegeben ist derzeit nichts: Die Welt geht vor (Design-Referenz Abschnitt 4), Vorgaben kommen erst nach Fertigstellung der Welt und sparsam in Frage. Die zunächst gesetzte Vorgabe Obsidian für die Draconicnaga ist am 2026-12-06 entfallen; ihr Vulkan trägt Obsidian auch ohne sie (97 % ihres Gebiets in Monatsreise).

**Erreichbarkeit (Prüfung 2026-12-06):** Gemessen, welcher Anteil eines Heimatgebiets (genähert als Land im Radius um den Mittelpunkt) in Tages-, Wochen- und Monatsreise (30, 150, 600 km) an einem Vorkommen liegt. Bei Obsidian ändert der Anteil wenig: Selbst mit allen Vulkanen, auch den erloschenen, hätten 37 von 52 Völkern ihn weiter als eine Monatsreise. Die Vulkane liegen nicht dort, wo die meisten Völker leben; Obsidian bleibt ein regionaler Schatz der Vulkangegenden, Feuerstein ist für 35 Völker höchstens eine Wochenreise entfernt. Erloschene Vulkane bleiben ohne Obsidian.

**Ergebnis 2026-12-06** (Stand nach T-130; die Zufallsfolgen hängen an den IDs und haben sich mit den englischen IDs verschoben): Obsidian an 22 von 33 Vulkanen (0,07 % des Landes), Bims an 27 von 33 (0,30 %, Fundorte benachbarter Vulkane fließen zusammen), Schwefel an 43 von 55 (0,03 %). Vulkanboden vorherrschend auf 0,10 % des Landes (an den übrigen ist es zu trocken oder das Gestein kein Vulkangestein); Vertisol vorherrschend auf 1,27 %, jetzt auch auf dem Plateau des Festland-Hotspots.

- E - Obsidian bleibt RARE, obwohl er mit 0,08 % unter der Zielabdeckung (0,3 %) liegt; die Zahl der Vulkane setzt seine Seltenheit, die Werkzeuge melden die Abweichung als Warnung (Entscheidung 2026-12-06: nicht so selten, dass Handel unmöglich wird). Vulkanischer Schwefel ist VERY_RARE (0,03 %); dazu kommt `sedimentary_sulfur` (RARE) in Gips der Becken, wie er auf der Erde einen großen Teil des Schwefels lieferte.

**Ergebnis 2026-12-06:** 97 Vulkane, 32 aktiv, 23 ruhend, 42 erloschen: Küstenbögen 19 (1536–3707 m; die aktiven Bögen sind in der Heightmap höchstens 3754 m hoch, nicht 6400 m wie in der Kettentabelle), Hotspots im Meer 23 an 17 Hotspots, Festland-Hotspot 8 (bis 3743 m), Graben 6, erloschene Bögen 41.

- O - Wie Ausbrüche als Ereignisse ablaufen und ob ein Vulkan in der Vorsimulation seinen Zustand wechselt.
- O - Ob nur große Vulkane Orte im Ortsgraph werden.

### Heightmap als Quelle der Weltdaten (T-111)

`lore/Version 12 HM.png` (seit T-157; vorher Version 11, 10, 9) ist die einzige Quelle für die Meerestiefe, ihr Landstand `lore/Version 9 HM.png` die einzige für Höhe an Land und Küste (`ebenen.read_surface`, Abschnitt 8, Weltkette), für alle Werkzeuge in `tools/` (außer den Erzeugern der Heightmap selbst: `hoehenmodell_meer.py`, `relief_vorlage.py`, `relief.py`, `relief_seen.py`, `meeresboden.py`). Gelesen wird sie nur über `tools/ebenen.py` (`read_heightmap`): Höhe in m = (Grauwert − 0,5) · 17 698 (Skala ab Version 10; bis Version 9 (Grauwert − 0,3) · 12 641), Meer und Binnengewässer auf Meereshöhe sind negativ (Tiefe), Land positiv. Wasser ist, was auf oder unter 0 m liegt; Ozean ist die größte zusammenhängende Wasserfläche, der Rest sind Binnengewässer auf Meereshöhe. Die Meermaske (`Version5 Meermaske.png`) braucht nur noch `hoehenmodell_meer.py` für Version 6.

Für Landregeln (Höhe je Zelle, Hangneigung, Senken für Böden und Gesteinsräume) gilt die Oberfläche: Wasser zählt als Spiegel auf 0 m, der Meeresboden geht nicht ein (`surface_m`). Die Seen über dem Meer stehen nicht in der Heightmap; sie entstehen aus der Wasserbilanz (Abschnitt 7, Seen). Die Klimadaten sind die alten (Lauf 2026-10-10 und 2026-10-23 auf Version 5, Abschnitt 1, Entscheidung 2026-12-03), angepasst an das heutige Relief (Abschnitt 6, Klima ans neue Relief, T-141).

- O - Meerestiefe als Wert des Spielfelds für Wasservölker (`FieldSampler`, Design-Referenz Abschnitt 4): braucht ein Raster mit mehr als einem Byte je Zelle (T-115).

- O - Die Rauschfelder rechnen in Pixeln; zu den Polen hin werden Formen auf der Kugel in Ost-West-Richtung gestaucht (ab 60° Breite auf die Hälfte).

---

## 5. Vereinfachte Klimazonen

**Quelle:** `02-climate_zones-raw.png`, auf 2160 × 1080 verkleinert (nächster Nachbar). Das Bild enthält nur Legendenfarben (aus `02-climate_zones-framed.png`), jede Farbe ist genau eine Köppen-Klasse; eine unbekannte Farbe bricht ab. Land, Ozean und Binnengewässer kommen aus `data/world/inland_waters.bin` (Abschnitt 7, Seen; Küste aus der Heightmap, Abschnitt 4); Pixel, deren Farbe nicht dazu passt, bekommen die nächste passende Zone. Höhe aus `Version 10 HM.png` (Abschnitt 4, Heightmap als Quelle), Oberfläche, Mittelwert je Zielpixel. `tools/fluesse.py` läuft deshalb vor `tools/klimazonen.py`.

**Umsetzung:** `tools/klimazonen.py` erzeugt `data/world/climate_zones.bin` (Kennung `TBCZ`, uint32 Version, Breite, Höhe, dann ein Byte Zonen-ID je Pixel, Norden zuerst, ab 180° W) und `data/world/climate_zones.yaml` (Zonentabelle mit Namensschlüssel). Flächen werden in 4er-Nachbarschaft und über die Datumsgrenze hinweg verbunden.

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
2. **Südkette** (T-156, 2026-12-15; ersetzt „Südkette grüner“): Auf der Insel bei 4° O / 22° N kommen Köppen-Klasse und Zone aus den angepassten Monatswerten statt aus dem Zonenbild, wie bei Regel 8 und vor Regel 1, damit der Modusfilter die Ränder glättet. Den Regen dafür bringt Regel 5 in Abschnitt 6 (Passat, Sommermonsun, Winterregen). Vorher färbte die Regel nur die Zonen nach Breite um (über 24,5° Mittelmeer, bis 17,5° Steppe, darunter Savanne): Das ergab gerade Streifen quer über die Insel, und Böden und Pflanzen sahen weiter die Wüste der Zahlen.
3. **Hochgebirge:** Höhe ≥ 2500 m → 13, außer Eisschild (Länge −52° bis −15°, Breite 58° bis 86°). Seit 2026-12-03 auf Version 8 (T-111): Die Gebirge dort sind schmale, gegliederte Grate und im Zellmittel viel niedriger als in Version 5 (Kern der Nordkette 2290 statt 6341 m). Hochgebirge schrumpft von 7,1 auf 1,8 Mio. km²; frei werden vor allem Kontinental, Tundra und gemäßigter Wald. Auch der Anteil der Pixel über 2500 m je Zelle ergibt dasselbe. Entschieden: 2500 m bleibt.
4. **Kleinflächen < 40 px** auflösen (nicht 13; Zone 12 nur außerhalb des Eisschilds)
5. **Meer:** Ordinalwerte (tropisch → gemäßigt → kalt → Packeis) geglättet (Gauß 3 × 5 px; umgesetzt als Sigma 3 px in der Breite, 5 px in der Länge, nur über Meer gewichtet)
6. **Riff:** tropisches Meer oder gemäßigtes Meer mit |Breite| < 28°, höchstens 10 px (≈ 1,7°) vor der Küste
7. **Binnengewässer:** alle Binnengewässer aus `inland_waters.bin` → 25 (auf Meereshöhe und Seen aus der Wasserbilanz)
8. **Regenwald Ost** (T-114, entschieden 2026-12-03; angewendet vor Regel 1, damit der Modusfilter die Ränder glättet): Im Ostkontinent zwischen 20° und 95° O und 18° S bis 12° N kommen Köppen-Klasse und Zone aus den Monatswerten von Lauf 2026-10-23 (Abschnitt 6) statt aus dem Zonenbild. Der Regenwald reicht dort weiter nach Osten, der Wüstenblock östlich davon schrumpft zugunsten von Savanne und Steppe. Einteilung nach Köppen-Geiger aus Monatstemperatur und -niederschlag; bei Sommer- und Wintertrockenheit zugleich gilt Wintertrockenheit (w vor s), so trifft sie die Klassen des Laufs zu 96 %.
   - O - Vorschlag: Die vier Grenzen sind wie bei Regel 2 um geglättetes Rauschen verschoben, höchstens ± 1,5°, damit keine gerade Kante entsteht.
   - Seit T-141 kommen die Monatswerte aus `lore/world/climate-adjusted/` (Abschnitt 6, Klima ans neue Relief).
9. **Relief** (T-141, 2026-12-15; angewendet nach dem Küstenabgleich und vor Regel 8 und 2): Die Köppen-Klasse wird zweimal aus Monatswerten bestimmt (wie Regel 8), einmal aus den Zahlen von Lauf 2026-10-23, einmal aus den angepassten. Nur wo beide verschieden sind, hat das neue Relief das Klima geändert; dort übernimmt das Zonenbild die neue Klasse, die Zone folgt ihr. Überall sonst bleibt das gestaltete Klima aus dem Bild. Eine komplette Neueinteilung aus den Zahlen ist verworfen (Entscheidung 2026-12-03).
10. **Eisschild** (T-159, 2026-12-16; angewendet nach dem Modusfilter, vor Regel 3 und 4): Land im Eisschild (Länge −52° bis −15°, Breite 58° bis 86°) wird Zone 12 (Eis), Köppen EF, wie Gesteinsraum `ICE_SHEET` (Abschnitt 9) und Boden (Abschnitt 11) dort. Das Zonenbild zeigte auf der Insel 67 % Taiga, 19 % Tundra und 14 % Kontinental; auch die angepassten Monatswerte sind zu warm (wärmster Monat auf der Kuppel um 3000 m noch +1,8 °C), weil der Klimalauf die Eiskuppel nicht kannte und das Temperaturgefälle des Laufs schwach ist (Abschnitt 6). Über einem Eisschild bleibt der Sommer unter 0 °C, weil das Eis selbst kühlt. Der eisfreie Küstensaum aus dem Relief (Abschnitt 4) zählt hier wie in Gestein und Boden noch zum Eis; ihn in allen Ebenen eisfrei zu machen ist T-160 (Erweiterung).

Ergebnis (2026-12-16, Anteil am Land, 155 Mio. km²): Feuchte Subtropen 23,5 %, Steppe 20,9 %, heiße Wüste 13,7 %, Savanne 12,6 %, Kontinental 9,6 %, Regenwald 9,5 %, Mediterran 4,1 %, gemäßigter Wald 3,1 %, Hochgebirge 1,3 %, Eis 1,0 % (nur der Eisschild), Taiga 0,5 %, kalte Wüste 0,1 %, Tundra unter 0,1 %. Taiga und Tundra lagen vor Regel 10 zu 61 % bzw. 97 % auf der Eisinsel.

- E - Warme, extreme Welt (Entwickler 2026-12-16): Viel Wüste und Steppe und zugleich viel mehr Regenwald als auf der Erde sind gewollt, ein Planet mit Extremen in beide Richtungen; kaltes Land ist knapp, weil fast alles Land zwischen 50° N und 50° S liegt. Nicht am Klima ausgleichen, sondern über die Verteilung der Völker und ihrer Heimat.

---

## 6. Läufe und Quellen

Das World Climate Lab erzeugt eine Welt nicht exakt gleich neu: Mit denselben Einstellungen weicht jeder Lauf ab. Die Rohdaten stammen deshalb aus zwei Läufen. Sie liegen zusammengeführt unter `lore/world/` (mit `.gdignore`, Godot importiert sie nicht); welcher Ordner aus welchem Lauf kommt, steht unten. Nicht benötigte Exporte sind gelöscht, die Originale liegen beim Entwickler unter Dokumente/World Climate Lab.

**Lauf 2026-10-10** ist der gültige Stand des Klimas. Von ihm gibt es nur die 13 Ebenen als Bilder: `lore/world/all-layers` (raw und framed); Zahlen und Aufnahmen über das Jahr gibt es von ihm nicht.

**Lauf 2026-10-23** ist ein späterer Lauf mit denselben Einstellungen. Aus ihm stammen in `lore/world/`: `climate-data` (Zahlen: Temperatur, Niederschlag, Luftfeuchte und Taupunkt je Monat, Schnee und Eis, Bodenfeuchte, Meeresströmung oben und in der Tiefe als u/v im Jahresmittel), `wind_circulation` und `surface_currents` (je 96 Aufnahmen über das Jahr) sowie die Einzelbilder `vegetation`, `ice_cover`, `soil_moisture`, `current_paths` und `energy_flow`. Wind als Zahlen lässt sich nicht exportieren. Von seinen 20 Ebenen ist nur die Gezeitenebene übernommen (`tides`, raw und framed mit Legende), weil es die Gezeiten nicht als Zahlen gibt; ihr Farbverlauf ist auslesbar (Abschnitt 11). Nicht übernommen: die übrigen 19 Ebenen (andere Zeichnung, nicht nach Farben auslesbar), Tiefenströmung, Temperatur- und Taupunkt-Aufnahmen (dieselben Werte stehen als Zahlen in `climate-data`).

Ähnlichkeit der Bilder zum Lauf 2026-10-10 (Korrelation): Temperatur 0,996, Niederschlag 0,993, Wind 0,82, Meeresströmung 0,69. Die Klimazonen stimmen an Land nur zu 61 % überein, weil die Köppen-Einteilung an ihren Schwellen empfindlich ist.

| Ebene | Quelle |
|---|---|
| Klimazonen | Lauf 2026-10-10 (Abschnitt 5); im Gebiet von Regel 8 (Regenwald Ost) Lauf 2026-10-23 |
| Temperatur, Niederschlag, Luftfeuchte als Zahlen | Lauf 2026-10-23. Annahme: Die Abweichung zum gültigen Lauf ist vernachlässigbar. Temperatur, Niederschlag, Regen, Schnee und Bodenwasser angepasst ans heutige Relief (`lore/world/climate-adjusted/`, unten) |
| Wind | Lauf 2026-10-23, Aufnahmen über das Jahr (Stärke); Richtung aus Windgürteln nach Breitengrad (T-039) |
| Meeresströmung | Lauf 2026-10-23, Zahlen (Jahresmittel) und Aufnahmen über das Jahr |
| Gezeiten | Lauf 2026-10-23, Bild `lore/world/tides/tides-raw.png`, über die Legende in Tidenhub zurückgerechnet (Abschnitt 11) |

Die Aufnahmen aus einem Lauf vom 2026-10-20 (Wind, Meeresströmung) sind durch Lauf 2026-10-23 ersetzt, weil dieser näher am gültigen Lauf liegt.

### Klima ans neue Relief (T-141)

Beide Läufe kennen nur das Relief von Version 5. Das heutige Relief (Version 12, Abschnitt 4) hat schmale Grate statt breiter Blöcke, neue Seen und Becken. Einen neuen Lauf gibt es nicht (Abschnitt 1, Entscheidung 2026-12-07); stattdessen passt `tools/klima.py` die Zahlen von Lauf 2026-10-23 mit eigenen Regeln an. Grundsatz: Korrigiert wird nur der Unterschied zwischen dem Relief des Laufs (`elevation` aus `climate-data`, Meer 0 m) und dem heutigen (Oberfläche aus der Heightmap, Mittel je Zelle, Wasser 0 m). Was der Lauf an Regenschatten oder Höhenkälte schon enthält, bleibt; nur die Änderung kommt hinzu. Alle Regeln sind O - Vorschlag, ihre Stärken stehen als Konstanten im Werkzeug.

1. **Temperatur:** Höhenunterschied mal dem Temperaturgefälle des Laufs selbst, gleich für alle Monate, gedeckelt auf ± 15 K (Entscheidung 2026-12-15). Das Gefälle ist gemessen (Jahrestemperatur gegen Höhe nach Abzug des großräumigen Verlaufs): 4,3 K je km bis 60° Breite, 3,4 K je km darüber. Mit den üblichen 6,5 K je km wurde der Boden der Kuhle (unten) wärmer als das Tiefland ringsum, weil der Lauf selbst schwächer abkühlt.
2. **Regenschatten und Luv:** Windrichtung je Breite aus den Windgürteln (Design-Referenz Abschnitt 4): bis 30° aus Osten, 30–60° aus Westen, darüber aus Osten, Übergänge je ± 5°. Gerechnet wird nur die Ost-West-Richtung. Faktor auf den Niederschlag = (1 + 0,6 je km Anstieg gegenüber dem Mittel der 150 km gegen den Wind) × e^(−0,5 je km Barriere), Barriere = höchster Anstieg gegen den Wind bis 600 km, gewichtet mit e^(−Abstand / 300 km). Die Höhe ist vorher geglättet (Sigma 2 Zellen), weil Regenschatten an großen Formen entsteht, nicht an einzelnen Graten. Angewendet wird das Verhältnis Faktor(heute) / Faktor(Lauf), gewichtet mit der Querlage, danach geglättet und auf 0,33 bis 3 begrenzt. Querlage (T-158, 2026-12-16): Weil nur Ost-West-Wind gerechnet wird, gäbe eine Kette, die selbst von Ost nach West läuft, an jedem Gipfel und Sattel abwechselnd Luv und Lee. Das Verhältnis wirkt darum nur so weit, wie das heutige Gelände quer zum Wind steht: Gewicht = cos² des Winkels zwischen Gefälle und Windrichtung auf der Höhe, geglättet mit 150 km, unter 0,5 m Gefälle je km anteilig gegen 0 (Verhältnis hoch Gewicht). Längs einer Ost-West-Kette bleiben die Zahlen des Laufs; Quertäler im Lee hoher Massive behalten ihren Regenschatten.
3. **Große Binnengewässer:** Binnengewässer aus der Heightmap ab 2000 km², soweit der Lauf dort Land hatte. Sie mildern die Jahresschwankung (am Ufer um 30 %, fällt mit e^(−Abstand / 60 km)) und bringen unter dem Wind bis 200 km mehr Niederschlag (am Ufer + 20 %, fällt mit e^(−Abstand / 80 km)). Seen über dem Meer aus der Wasserbilanz (Abschnitt 7) gehen nicht ein, weil sie erst in `fluesse.py` entstehen; die großen Seen liegen mit ihrem Boden unter 0 m und stehen deshalb in der Heightmap (Abschnitt 4, Seen im Relief).
4. **Kessellagen** (Wunsch des Entwicklers 2026-12-15 für die Kuhle): In 16 Richtungen wird geprüft, ob der Horizont bis 400 km mindestens 400 m über der Zelle liegt. Ab 6 von 16 verschlossenen Richtungen beginnt die Wirkung, voll ab 12: bis 60 % weniger Niederschlag, Jahresschwankung bis 25 % größer. Wie Regel 2 als Verhältnis heute / Lauf, im Logarithmus geglättet (Sigma 4 × 6 Zellen). Die Höhe ist für die Prüfung mit Sigma 4 Zellen (rund 80 km) geglättet: Schmale Längstäler zwischen den Graten einer Kette sind keine Kessel, große Mulden wie die Kuhle bleiben es (T-158, 2026-12-16; vorher Sigma 2 und ungeglättetes Verhältnis, das harte Ringe gab). Kessel (Stärke über 0,5) liegen heute auf 0,32 % der Landfläche, im Lauf auf 0,35 % (vorher 1,0 und 0,55 %).

5. **Südkette** (T-156, 2026-12-15, `tools/klima_suedkette.py`): Die Insel bei 16–27° N liegt unter dem subtropischen Hoch; die Zahlen des Laufs machen sie fast ganz zur Wüste, das Zonenbild zeigt sie als Wüste. Drei Quellen bringen Regen, je als Zuschlag in mm je Monat, der mit dem Abstand von seiner Küste abnimmt (gemessen gegen die Herkunft der Luft, entlang der Zeile bzw. Spalte), vor Regel 2, damit die Hügel im Osten ihn verstärken:
   - Passat: Ostküste, 200 mm im Jahr am Ufer, Reichweite 300 km, 40 % gleichmäßig, 60 % im Sommer.
   - Sommermonsun: Südküste, 400 mm am Ufer, Reichweite 300 km, Mai bis Oktober mit Schwerpunkt Juli/August.
   - Winterregen: Nordküste, 700 mm am Ufer, Reichweite 250 km, Oktober bis April.
   Auf dem Raster hängt die Insel über eine schmale Landbrücke (rund 20° O, 28–29° N) am Ostkontinent; die Brücke ist ausgenommen. Die Stärken sind mit dem Entwickler am Bild abgestimmt (erst 600/700/450 mm, dann 350/550/700, „zu grün“). Ergebnis auf der Insel: Steppe 59 %, Heiße Wüste 18 %, Mittelmeer 15 % an der Nordküste, Savanne 5 % an der Südküste, Subtropisch feucht 3 % an der Ostspitze; vorher (gemalt) Steppe 66 %, Mittelmeer 33 %.
   - Zielwert (O - Vorschlag): Steppe überwiegt, Wüste in der nördlichen Mitte und im Westen, grün nur in schmalen Säumen an Süd- und Ostküste.

Abgeleitete Ebenen: Jahresmittel, kältester und wärmster Monat und Jahressumme aus den angepassten Monaten. Regen, Schnee und Bodenwasser (bis 1) ändern sich im selben Verhältnis wie der Niederschlag (Annahme).

**Umsetzung:** `tools/klima.py` liest `lore/world/climate-data/` und die Heightmap und schreibt dieselben Ebenen im selben Format (16-Bit-PNG + JSON) nach `lore/world/climate-adjusted/`, dazu `lore/klima_temperatur.png` und `lore/klima_niederschlag.png` (Änderung gegenüber dem Lauf). Alle Werkzeuge lesen die Klimazahlen nur noch dort (`ebenen.CLIMATE_DIR`); die Zahlen des Laufs braucht nur noch Regel 9 in Abschnitt 5 als Vergleich. Laufzeit rund 35 s.

**Die Kuhle** (rund 51° O / 12° N, südlich der großen Ost-West-Kette): Hochmulde auf rund 1000 m, umgeben von Massiven auf 2500–3300 m, nach Osten offen (700–1100 m). Im Lauf stand dort ein Block von 2500–2900 m mit Cfa, Cfb und Cwa. Nach Regel 1 allein wurde sie Savanne wie ihr Umland; mit Regel 4 liegt im Boden eine Hochsteppe (BSh) inmitten der Savanne, rund 27–28 °C und 500–700 mm im Jahr (vorher 800–1000 mm). Seit T-158 gleichmäßiger, im Kern rund 580–660 mm statt 360–660 mm.

Ergebnis 2026-12-15 (mit Regel 5): Zone geändert auf 11 % der Landfläche. Kontinental 12,7 → 9,8 %, Tundra 0,8 → 0,2 %, Taiga 1,3 → 1,0 %, Savanne 11,1 → 12,5 %, Regenwald 8,4 → 9,4 %, Heiße Wüste 12,6 → 14,0 %, Steppe 20,1 → 20,9 %, Mittelmeer 4,7 → 4,0 %; die übrigen Zonen ändern sich um weniger als einen Prozentpunkt.

- O - Die Aufteilung in Regen und Schnee folgt nicht der geänderten Temperatur.
- O - Gerechnet wird nur Wind aus Osten oder Westen; die Nord-Süd-Anteile der Passate fehlen.

---

## 7. Hauptflüsse

Die Karte zeigt nur Hauptflüsse (Design-Referenz Abschnitt 4). Ein Fluss ist schmaler als eine Zelle; die Ebene speichert, durch welche Zellen er fließt und wie groß er ist, nicht wie breit er gezeichnet wäre.

Das Flussbild der Klimasimulation (`06-rivers-raw.png`, Lauf 2026-10-10) taugt nicht als Quelle: Es ist auf 1024 × 512 Zellen mit weichem Saum gezeichnet, ausgewertet ergibt es Ringe, Lücken und Sterne in Seen. Die Flüsse werden deshalb aus Höhe und Niederschlag berechnet; das Bild dient nur zum Vergleich.

**Quellen:** Höhe, Küste und Binnengewässer auf Meereshöhe aus `Version 10 HM.png` (Abschnitt 4, Heightmap als Quelle; Oberfläche, Wasser = 0 m), von Hand vorgegebene Verläufe aus `lore/flussvorgaben.yaml`, Niederschlag und Jahresmitteltemperatur als Zahlen aus Lauf 2026-10-23 (Abschnitt 6). Raster wie die Klimazonen, 2160 × 1080.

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

**Format:** `data/world/rivers.bin` (Kennung `TBRV`, uint32 Version, Breite, Höhe, dann ein Byte Größenklasse je Zelle, 0 = kein Fluss) und `data/world/rivers.yaml` (Klassen mit Namensschlüssel und Mindestabfluss).

**Fließrichtung:** `data/world/flow_direction.bin` (Kennung `TBFD`, gleicher Kopf) hält für jede Landzelle, in welche Nachbarzelle sie im Fließnetz aus Schritt 4 abfließt: 0 = Meer, 1 = Nordwest, 2 = Nord, 3 = Nordost, 4 = West, 5 = Ost, 6 = Südwest, 7 = Süd, 8 = Südost, 9 = Küstenzelle, mündet direkt ins Meer. Binnengewässer haben ebenfalls eine Richtung, weil sie überlaufen. Ost-West läuft über die Datumsgrenze. Jede Landzelle erreicht so eine Mündung. 10 = Endsee: Das Wasser endet hier (Seezellen und trockene Endsenken). Gebraucht für die Seifenlagerstätten (Abschnitt 10); der Transport endet an Meer, Binnengewässer und Endsee.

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

**Format:** `data/world/inland_waters.bin` (Kennung `TBIW`, Kopf wie `climate_zones.bin`, ein Byte je Zelle: 0 = Land, 1 = Ozean, ab 2 = Binnengewässer) und `data/world/inland_waters.yaml` (je Binnengewässer: Art `outflow` / `endorheic`, Seespiegel, Fläche, davon gezeichnetes Wasser `drawn_km2`, Zu- und Abfluss, Lage). Die Nummern der Seen ändern sich mit jedem Lauf. Bild `lore/gewaesser.png`. Die Klimazonen übernehmen daraus Land, Ozean und Zone 25, die Landmaske die Seen in voller Auflösung (Abschnitt 8).

**Inseln in Seen (T-122, Entscheidung 2026-12-03):** Eine Seezelle, die in voller Auflösung (`landmask.bin`) zu mindestens 50 % Land ist (O - Vorschlag), zählt in den Klimazonen und allen Rastern danach als Land, mit eigener Zone, eigenem Boden und eigenen Pflanzen (`landmaske.mostly_land`). Seen werden so zu einem Mosaik aus Inseln und Wasser; Wasserfelder des Spielfelds finden immer eine Seezelle in der Nähe. Für Flüsse und Wasserbilanz bleibt die Zelle Teil ihres Sees (`inland_waters.bin` unverändert, Spiegel und Abfluss gleich). Die Bodenfeuchte zählt diese Inselzellen als ganz nah am Wasser (Wassernähe 1); ob daraus Feuchtgebiet wird, entscheiden Feuchte und Gefälle wie überall (Entscheidung 2026-12-03: keine Sonderregel ohne Gefälle; die hätte auf den Inseln der Seenplatte 41 % statt 11 % Feuchtgebiet ergeben). Ergebnis: 1525 von 18.209 Seezellen (481.000 km²) werden Land, 445 davon in der Seenplatte im Regenwald (Regenwald 330, Savanne 115 Zellen). Die Inseln der Seenplatte sind mit einem Gefälle um 0,35 % nicht flach genug für viel Feuchtgebiet (Mittel 28 von 255). Die Meeresküste bleibt bei der Küste aus der Heightmap.

Ergebnis (2026-12-03, Version 8, T-111): 16 Binnengewässer auf Meereshöhe (562.000 km²), 158 Durchflussseen (2,69 Mio. km²), 23 Endseen (205.000 km²), 55 trockene Endsenken. Die großen Seen liegen in Senken, die schon Version 5 hatte; bisher wurden sie still bis zum Überlauf gefüllt. Sieben Seen über 180.000 km², davon vier im Westkontinent. Entschieden 2026-12-03: Alle Seen bleiben, sie sind ein Nebenprodukt des Reliefs und damit das Natürlichste, was dort liegt.

Ergebnis nach T-117 (2026-12-03, gezeichnetes Wasser steigt): 161 Durchflussseen (3,74 Mio. km²), 26 Endseen (1,54 Mio. km²), 55 trockene Endsenken. Von den 16 gezeichneten Gewässern bleiben drei auf 0 m, die übrigen steigen. Der Graben mit den drei gezeichneten Seen bei 70° O, 12° S füllt sich zu einem Endsee mit Spiegel 54 m und 1,1 Mio. km² (Zufluss 42.700 m³/s, Überlauf erst bei 142 m). Bei 86° O, 14° S steigt der gezeichnete See bis zum Überlauf auf 262 m (555.000 km²), bei 98° O, 38° N auf 100 m (281.000 km²), bei 110° W, 31° S wird aus 6.100 km² ein Endsee mit 158.000 km² auf 87 m. Zehn Seen über 180.000 km². Der Mittelpunkt der Axolotl liegt jetzt im Endsee bei 110° W, 31° S (T-071).

- E - Grün um Seen in Trockenklimaten (2026-12-03, T-116): Die Klimasimulation kannte die Seen nicht. Statt Köppen zu ändern (ein See ändert den Regen kaum), werden Seezellen, die an Land in BW/BS grenzen, in der Bodenfeuchte zur Quelle der Kategorie `OASIS`, mit derselben Weite wie an Flüssen (20 km, Abschnitt 11). Endseen bekommen keinen breiteren Streifen: Sie versalzen (T-117), das Grün dort kommt von den Zuflüssen. 20 km sind schon großzügig, ein großer Fluss in der Wüste bewässert real nur gut 14 km Land neben sich. Bei 18,5 km Zellgröße ist das die Uferzelle; an den Seen bei (46,6° O, 11,2° S) und (78,7° O, 1,7° N) ist das Ufer überwiegend tropisch, dort entsteht `OASIS` nur am trockenen Abschnitt.

Ergebnis Flüsse (2026-12-03, Version 8, nach T-117): 9.300 / 5.243 / 2.053 Zellen Fluss / großer Fluss / Strom, 11.725 Zellen Trockenfluss, größter Abfluss rund 31.000 m³/s (vor T-117: 9.502 / 5.579 / 2.414 und 11.714, 36.800 m³/s; die 35.400 m³/s, die der nördliche gezeichnete See im Graben vorher weitergab, enden jetzt im Endsee). Nur ein Drittel der Flusszellen liegt dort, wo es auf Version 5 lag; das Relief ist ein anderes.

Ergebnis Version 5 (2026-10-23, nicht mehr gültig): 9.717 / 5.538 / 2.743 Zellen Fluss / großer Fluss / Strom, 11.261 Zellen Trockenfluss, größter Abfluss rund 57.000 m³/s.

- O - Vorschlag: Ein einmaliger, riesiger Wasserfall als Naturwunder, von Hand gesetzt (Ort, Höhe, Breite), nicht berechnet: Bei 18 km je Zelle und glatter Heightmap entsteht keine Steilkante. Kandidat: großer Fluss (~1.200 m³/s), der bei Länge 71°, Breite 29° steil aus dem Gebirge der Draconik stürzt.
- E - Endseen (2026-12-03, T-111): Seen entstehen aus der Wasserbilanz, ein Fluss kann in einem Endsee enden (siehe Seen).

---

## 8. Raster, Spielfeld und gemeinsame Regeln der Natur-Ebenen

**Maßstab** (Design-Referenz Abschnitt 4): Planetenradius 6371 km. Das Spielfeldraster ist die Heightmap mit 8192 × 4096, ein Pixel ≈ 4,9 km am Äquator. Alle Weltdaten liegen auf dem Raster der Klimazonen mit 2160 × 1080, eine Zelle ≈ 18,5 km am Äquator. Die echte Zellbreite skaliert mit `cos(Breite)`; Flächenanteile, Abdeckungen und Kalibrierung werden deshalb immer nach Fläche gewichtet, sonst wären polnahe Gebiete überrepräsentiert. Abstände in den Regeln stehen in Kilometern, nicht in Zellen, damit sie nicht an der Auflösung hängen.

**Spielfeld:** Die Werte eines gewählten Pixels werden aus den umliegenden Zellen der Weltdaten berechnet (Design-Referenz Abschnitt 4, im Kern `FieldSampler`): bilinear zwischen den vier Zellen um die Feldmitte, aber nur über Zellen derselben Art wie das Feld (Land bzw. Wasser), Gewichte neu verteilt; Kategorien (Klimazone, Köppen-Klasse, Gesteinsraum, Fluss, Hauptboden) nach dem größten Gewicht; passt keine der vier Zellen, die nächste passende bis 10 Zellen Abstand. Ob das Feld Land ist, sagt `landmask.bin` (8192 × 4096): Wasser ist, was in der Heightmap auf oder unter dem Meeresspiegel liegt, dazu die Seen über dem Meer: in einer Seezelle oder bis 4 Pixel (rund 19 km, gemessen in voller Auflösung, nicht an den Zellkanten) daneben unter dem Spiegel des nächsten Sees aus `inland_waters.yaml` und mit dem See zusammenhängend. An flachen Ufern, deren Gelände um den Spiegel schwankt, ergab die Grenze an den Zellkanten ein Schachbrett aus Wasser und Land (T-119). Ob Wasser Meer oder Binnengewässer ist, sagt die Klimazone. Mengen stehen in der Einheit der Quelle (Anteile 0–255, Tidenhub in cm). Die Ebenen-Dateien bleiben gepackt im Speicher und werden je Feld nur bis zur nötigen Zeile entpackt. Was in dem Feld konkret liegt, setzt die Spielwelt beim Betreten.

**Pipeline:** Jede Stufe liest nur die Eingaben und die Ergebnisse früherer Stufen und schreibt eigene Dateien, damit sie einzeln neu erzeugt werden kann.

**Weltkette** (T-140, 2026-12-16): `tools/welt.py` ruft alle Stufen in dieser Reihenfolge auf, jede als eigenen Prozess, bricht beim ersten Fehler ab und schreibt ins Log die Dauer je Stufe und die Dateien, die sich geändert haben (verglichen über den Inhalt). `--ab <Stufe>` beginnt später, etwa `--ab klima`, wenn die Absichtskarte unverändert ist. Nicht in der Kette sind `hoehenmodell_meer.py` (Version 5 → 6, feste Grundlage) und die Vorlagen für Gespräche (`relief_vorlage.py`, `meeresboden_vorlage.py`, `platten.py`), die nur Bilder schreiben.

**Landstand und Endstand:** `meeresboden.py` braucht Flüsse, Binnengewässer und Gesteinsräume, und die entstehen erst aus dem Land. Die Kette trennt darum zwei Stände der Heightmap: Der Landstand (`Version 9 HM.png`, Ergebnis von `relief_seen.py`) legt Land, Küste und Binnengewässer endgültig fest; der Endstand (`Version 12 HM.png`, `ebenen.HEIGHTMAP`) fügt nur den Meeresboden hinzu und hat dieselbe Oberfläche (`meeresboden.py` bricht sonst ab). Wer nur die Oberfläche braucht (Land in m, Wasser 0 m), liest `ebenen.read_surface()` aus dem Landstand; nur wer Meerestiefe braucht (`vulkane.py`, `atlas.py`), liest `ebenen.read_heightmap()` und läuft nach dem Meeresboden. Probe 2026-12-16: Ein zweiter Lauf direkt danach (`--ab klima`) ändert keine Datei der Weltdaten; der Lauf ist damit in sich geschlossen. Einzige Ausnahme war `lore/vulkane.png`, das auf den Atlas des vorigen Laufs zeichnete; seitdem läuft der Atlas vor den Vulkanen. Ganzer Lauf rund 10 min, davon `relief.py` 3,5 min.

| Teil | Stufe | Werkzeug | Ergebnis | Abschnitt |
|---|---|---|---|---|
| Relief | Relief aus der Absichtskarte | `tools/relief.py` | `Version 8 HM.png` | 4 |
| Relief | Seen im Relief (Landstand) | `tools/relief_seen.py` | `Version 9 HM.png` | 4 |
| Land | Klima ans neue Relief und Südkette | `tools/klima.py` (+ `klima_suedkette.py`) | `lore/world/climate-adjusted/` | 6 |
| Land | Flüsse, Fließrichtung und Seen | `tools/fluesse.py` (+ `seen.py`) | `rivers.bin`, `flow_direction.bin`, `inland_waters.bin` | 7, 10 |
| Land | Landmaske des Spielfelds | `tools/landmaske.py` | `landmask.bin` (8192 × 4096) | 8 |
| Land | Klimazonen und Köppen-Klassen | `tools/klimazonen.py` | `climate_zones.bin`, `koeppen.bin` | 5, 8 |
| Land | Gesteinsräume | `tools/gesteinsraeume.py` | `rock_provinces.bin` | 9 |
| Meeresboden | Meeresboden (Endstand) | `tools/meeresboden.py` | `Version 12 HM.png` | 4 |
| Natur | Atlas (vor den Vulkanen, deren Bild auf den Atlas zeichnet) | `tools/atlas.py` | `lore/atlas.png` | 8 |
| Natur | Vulkane | `tools/vulkane.py` | `volcanoes.yaml` | 4 |
| Natur | Gezeiten | `tools/gezeiten.py` | `tides.bin` | 11 |
| Natur | Grundgestein und Gesteine | `tools/gestein.py` | `rocks.bin` | 10 |
| Natur | Bodenfeuchte und Böden | `tools/boeden.py` (+ `bodenfeuchte.py`) | `soil_moisture.bin`, `soils.bin` | 11 |
| Natur | Lagerstätten | `tools/lagerstaetten.py` (+ `seifen.py`) | `deposits.bin` | 10 |
| Natur | Pflanzen | `tools/pflanzen.py` | `plants.bin` | 12 |
| Natur | Erreichbarkeit der Völker | `tools/erreichbarkeit.py` | nur Log | – |

Die Lagerstätten laufen nach den Böden, weil einige von ihnen vom Boden oder vom Feuchtgebietsanteil abhängen (Laterit-Eisen, Bauxit, Ocker, Raseneisenerz, Torf); die Böden brauchen dagegen nur das Gestein. Gesteine sind die Einträge aus `materialien_und_boeden.md` Abschnitt 5.1, Lagerstätten die aus 5.2 bis 5.6.

**Inhalte und Ergebnisse:**

- Die Regeln je Material, Boden und Pflanze sind Inhalte und stehen als YAML unter `data/nature/` (`materials.yaml`, `soils.yaml`, `plants.yaml`). Sie sind Eingabe der Werkzeuge und zugleich die Metadaten fürs Spiel (Name, Kategorie, Fruchtbarkeit, Nutzung). Neue Einträge brauchen keine Codeänderung. Arbeitsstand der Listen: `lore/materialien_und_boeden.md`, `lore/pflanzen.md`.
- Ergebnisse liegen unter `data/world/`. Ebenen-Dateien mit vielen Layern (`rocks.bin`, `deposits.bin`, `soils.bin`, `plants.bin`, `soil_moisture.bin`; ebenso `landmask.bin` mit einem Layer `land`): Kennung, uint32 Version, Breite, Höhe, Anzahl Layer, dann je Layer die ID (uint16 Länge + UTF-8) und die Länge der gepackten Daten, danach die Layer, je ein Byte pro Zelle (Norden zuerst, ab 180° W), einzeln mit zlib gepackt. Seltene Materialien sind fast überall 0 und werden dadurch sehr klein. Ebenen mit einem Wert je Zelle (`koeppen.bin`, `rock_provinces.bin`, `flow_direction.bin`, `tides.bin`) folgen dem Format von `climate_zones.bin`.
- Ein Layer reicht von 0 bis 255: 0 = kein Vorkommen, 255 = ergiebigste Stelle dieses Eintrags auf dem Planeten (Normalisierung je Eintrag). Meer ist immer 0. Wie selten ein Eintrag insgesamt ist, sagt seine Seltenheitsklasse.
- **Bilder:** Jeder Lauf schreibt Übersichtskarten nach `lore/` (Land und Meer als Hintergrund) und je Layer ein Graustufenbild nach `lore/ebenen/<kategorie>/<id>.png`. `lore/ebenen/` hat ein `.gdignore`, damit Godot die vielen Bilder nicht importiert. Die Bilder sind nur Arbeitsansicht und werden nicht ausgeliefert; das Spiel zeichnet seine Kartenebenen zur Laufzeit aus den Layern der `.bin`-Dateien (Design-Referenz Abschnitt 12, T-131).

**Regeln für alle Werkzeuge:**

- Fester Startwert der Welt im Werkzeug. Startwert je Eintrag = Hash aus Weltstartwert und ID (bei Linien zusätzlich die Landmasse). Gleiche Eingaben ergeben gleiche Karten.
- Logging je Stufe: Start, Ende, Laufzeit. Je Layer: ID, Zielabdeckung, erreichte Abdeckung, Maximum und Mittelwert vor der Normalisierung, Schwellwert, Anzahl Flecken. Warnung bei leerer Karte, fehlender Abhängigkeit und Abweichung über Faktor 2 vom Ziel.
- Abhängigkeiten zwischen Einträgen werden als Graph aufgelöst (topologische Sortierung), Zyklen brechen mit Fehler ab.
- Unbekannte IDs in den YAML-Daten (Köppen-Klasse, Boden, Gesteinsraum) brechen ab, statt geraten zu werden.

### Köppen-Raster

`tools/klimazonen.py` schreibt zusätzlich `data/world/koeppen.bin` (Kennung `TBKP`, Kopf wie `climate_zones.bin`): ein Byte Köppen-Klasse je Zelle, Nummern wie in `lore/world/climate-data/climate_classes.json` (1 = Af bis 31 = EF, Meer 32–39), dazu `data/world/koeppen.yaml` (Nummer, Code, Zone, Farbe) und das Bild `lore/koeppen.png` in den Legendenfarben. Die Klimazonen bleiben dabei unverändert.

Verfahren, aus derselben Quelle wie die Zonen:

1. Verkleinern und Abgleich mit der Meeresmaske wie die Zonen; die Klasse kommt vom selben Pixel wie die Zone.
2. 5 × 5-Modusfilter auf Land über die Köppen-Klassen.
3. Südkette, Regenwald Ost und Relief (Regeln 2, 8, 9) setzen Klasse und Zone gemeinsam aus den Monatswerten.
4. **Angleichen:** Wo Modusfilter, Kleinflächen oder Meeresglättung die Zone geändert haben, passt die Klasse nicht mehr zur Zone; sie wird durch die Klasse des nächsten Pixels ersetzt, die zur Zone gehört. Danach gehört jede Klasse zu ihrer Zone.
5. Hochgebirge, Riff und Binnengewässer haben keine eigenen Klassen; dort bleibt die Klasse aus dem Bild (im Hochgebirge meist ET, EF oder die Klasse des Umlands).

Kleinflächen werden nur für die Zonen aufgelöst, nicht für die Klassen: Innerhalb einer Zone dürfen kleine Flecken einer anderen Klasse derselben Zone bleiben.

Ergebnis (2026-10-24): 27 Landklassen kommen vor (Dsd, Dwd und Dfd nicht), am häufigsten BSh, Cfa, BWh und Dfb; EF liegt nur auf 544 Gipfelzellen.

Seit T-075 schreibt `tools/klimazonen.py` außerdem bei jedem Lauf `lore/klimazonen.png`.

**Eisschild:** Der Eisschild wird über die Maske aus Abschnitt 5 bestimmt (Länge −52° bis −15°, Breite 58° bis 86°, Land), nicht über EF; EF liegt nur auf Gipfeln.

---

## 9. Gesteinsräume

Ein Gesteinsraum beschreibt die geologische Herkunft einer Landzelle und bestimmt, welche Gesteine und Lagerstätten dort zusammen auftreten. Er ist ein Zwischenschritt und kein Gebiet im Spiel (Design-Referenz Abschnitt 4). Die Typen und ihre Gesteine stehen in `lore/materialien_und_boeden.md`.

Die Gesteinsräume entstehen nicht aus der Plattenkarte (Abschnitt 4, Platten) und nicht aus der Topografie. Die Gebirge und Inselgruppen der Welt sind in den Abschnitten 3 und 4 festgelegt; jeder Kette und Gruppe wird von Hand ein Typ zugewiesen (Zuordnung: `lore/materialien_und_boeden.md` Abschnitt 2.1, bestätigt 2026-10-24).

**Eingabe:** `lore/gesteinsraeume.yaml`: je Kette Name, Polylinie und Breite (wie Abschnitt 4) und der Typ; je Inselgruppe die Blob-Mittelpunkte (wie Abschnitt 3) und der Typ; dazu der Grabenbruch als `RIFT` und die Eisschild-Maske als `ICE_SHEET`.

**Verfahren** (`tools/gesteinsraeume.py`):

**Festland** sind die Landmassen ab 2,5 Mio. km² (Ostkontinent, Westkontinent, Nordwestland, Südland), alles andere ist Insel.

1. **Ketten:** Die Polylinien in Abschnitt 4 sind die Linien vor dem automatischen Verschieben ins Inland und liegen teils im Meer. Eine Kette umfasst deshalb das erhöhte Gelände nahe ihrer Linie, nicht einen festen Streifen: Abstand zur Linie bis `2 · Breite`, und die Zelle liegt mindestens 200 m über dem Umland (Höhe geglättet über 3°) oder absolut über 1500 m. Der Grabenbruch ist eine Senke und nimmt seine Zellen ohne Höhenbedingung. Bei Überlappung gilt die nähere Kette.
2. **Inselgruppen:** Alle Inseln mit Land im Umkreis von 2° um einen Blob-Mittelpunkt einer Gruppe bekommen deren Typ (ein Blob kann in mehrere Inseln zerfallen sein). Inseln, auf denen eine Kette vom Typ `ISLAND_ARC` oder `HOTSPOT` liegt, werden ganz zu diesem Typ. Kettenzellen behalten ihren Typ.
3. **Erhebungen ohne Kette:** Zusammenhängendes Land ab 1000 m (mindestens 30 Zellen), das zu keiner Kette gehört. Grenzt es an eine Kette, ist es deren Flanke und bekommt den Typ der nächsten Kettenzelle, sonst wird es `OLD_OROGEN`.
4. **Übrige Inseln:** Eine Insel ohne Gruppe und ohne Kette wird `HOTSPOT`, wenn sie über 500 km vom nächsten Festland liegt und nicht größer als 100.000 km² ist. Größere Inseln weit draußen sind abgetrennte Kontinentstücke und bleiben beim Standard.
5. **OPHIOLITE:** In einem Saum von 2 Zellen am Rand von `COLLISION` werden 35 % zu Ophiolith, ausgewählt über geglättetes Rauschen (fester Startwert).
6. **BASIN:** Tiefland unter 400 m, das entweder bis 400 km vor `COLLISION` oder `CONTINENTAL_ARC` auf deren Landseite liegt (näher am Gebirge als am Meer), bis 150 km an einem Binnengewässer, oder in einer Senke mindestens 50 m unter ihrem Überlauf (Prioritätsflutung ohne Geländerauschen). Dazu Küstenebenen an ruhigen Küsten (2026-10-24): Land unter 150 m, im Mittel bis 150 km von der Küste, mehr als 500 km von `COLLISION`, `OPHIOLITE` und aktiven Bögen (`CONTINENTAL_ARC`, `ISLAND_ARC` an einem Graben, Abschnitt 4 Platten, T-123) entfernt. Die Breite schwankt über geglättetes Rauschen (Strukturgröße 15 Zellen) zwischen 0 und 300 km, damit kein gleichmäßiger Ring um die Küsten entsteht (O - Vorschlag; ein erster Versuch mit fester Breite 300 km und 200 m machte 22 % des Landes zu Becken).
7. **ICE_SHEET:** Eisschild-Maske.
8. **CRATON:** alle übrigen Landzellen.
9. Gespeichert wird der Typ je Zelle. Weiche Übergänge entstehen erst beim Gestein, indem die Typmasken über einige Zellen geglättet werden.

**Ausgabe:** `data/world/rock_provinces.bin` (Kennung `TBRP`, Kopf wie `climate_zones.bin`, ein Byte Typ je Zelle, 0 = Meer oder Binnengewässer), `data/world/rock_provinces.yaml` (Typen mit ID, Schlüssel und Farbe; ohne Namensschlüssel, weil Gesteinsräume im Spiel nicht angezeigt werden), Bild `lore/gesteinsraeume.png`. IDs: 1 Kraton, 2 Becken, 3 Altgebirge, 4 Kollision, 5 Ophiolith, 6 Küstenbogen, 7 Inselbogen, 8 Graben, 9 Hotspot, 10 Eisschild.

Ergebnis (2026-12-06, T-123, Version 11; Südkette NWL als Altgebirge, Küstenebenen auch an erloschenen Bögen): Kraton 65,3 %, Becken 22,5 %, Inselbogen 2,5 %, Altgebirge 2,3 %, Kollision 1,8 %, Küstenbogen 1,8 %, Hotspot 1,3 %, Graben 1,1 %, Eisschild 1,0 %, Ophiolith 0,4 %. Vulkanboden auf 2,1 % des Landes mit mindestens 10 % Anteil (Regel Bögen nur noch auf 1,09 % der Landfläche), Vertisol 9,8 %.

Früheres Ergebnis (2026-10-24, mit Küstenebenen), Anteil am Land flächengewichtet: Kraton 66,9 %, Becken 13,6 % (vorher 6,3 %), Kollision 4,8 %, Altgebirge 3,8 %, Küstenbogen 3,1 %, Inselbogen 2,4 %, Graben 2,2 %, Hotspot 1,9 %, Eisschild 1,0 %, Ophiolith 0,3 %.

- Alle Zahlen oben sind Annahmen, eingestellt am ersten Bild.
- O - Zwei Punkte des Karibik-Inselbogens, (−66, 27) und (−60, 23), liegen auf dem Festland des Westkontinents (die Blobs sind angewachsen) und werden dort nicht zum Inselbogen.
- O - Zwischen Ketten und Becken bleibt ein schmaler Saum Kraton (Vorgebirge zwischen 400 und 1000 m). Er verschwimmt beim Gestein durch die weichen Übergänge; sonst könnte man ihn der Kette zuschlagen.
- O - Ostküstenkette und flache Küstenebenen: siehe `lore/materialien_und_boeden.md` Abschnitt 7.

---

## 10. Gestein und Lagerstätten

**Grundgestein** (`tools/gestein.py`, Daten `data/nature/materials.yaml`): Jeder Gesteinsraum liefert Gesteinsanteile in Prozent (`rock_shares`). Je Gestein entsteht ein Anteilslayer, die Summe aller Gesteinsanteile je Landzelle ist 255. Verfahren (Annahmen, eingestellt am ersten Bild):

1. **Weiche Übergänge:** Gewicht je Gesteinsraum = Gauß-geglättete Raummaske (Sigma 1,5 Zellen), normiert auf Summe 1; die Anteile mischen sich nach diesen Gewichten.
2. **Schwankung:** Jeder Anteil × `exp(0,35 · Rauschen)` (Strukturen um 12 Zellen, rund 220 km, fester Startwert je Gestein), danach wieder auf Summe 1. Bis T-136 waren es 8 Zellen und 0,5; die Flecken zerfielen dabei so stark, dass Lagerstätten an einer Anteilsschwelle (Zinn: Granit ab 20 %) vor allem vom Zufall abhingen. Granit liegt auf der Erde in großen Körpern entlang der Gebirgsgürtel, das passt zu den größeren Flecken (Entscheidung 2026-12-06).
3. **Bedingungen** (`materialien_und_boeden.md` Abschnitt 3): Gips bleibt nur in BW/BS oder bis 50 km an Binnengewässern, sonst wird er Kalkstein. Kreide hat keine Klimabedingung (2026-10-24): Sie ist älter als das heutige Klima und liegt in jedem Becken; vorher wurde sie in reinen Wüstenbecken zu Kalkstein (12 von 260 Becken). Kreide deckt jetzt 4,6 % des Landes mit mindestens 10 % Anteil (Zielklasse MODERATE 2,2 %; Anteile werden nicht kalibriert). Im Altgebirge wird dort, wo Granit mindestens 30 % und Kalkstein mindestens 10 % ausmacht, die Hälfte des Kalksteins zu Marmor (Kontaktsaum).
4. **Bytes:** Anteile × 255, abgerundet; die fehlenden Bytes bekommen die größten Reste. Summe je Landzelle genau 255.

Anteile werden nicht kalibriert: Ihre Seltenheitsklasse ist nur Vergleichswert. Als Abdeckung zählt die Fläche, auf der ein Gestein mindestens 10 % ausmacht.

**Vorkommen** (`rule.kind: occurrence`): Eignung = Gewicht der genannten Gesteinsräume (`rooms`) × Wert der Quelle (`source`, ab `min_source`; mit `source_rooms` gilt die Quelle nur in diesen Räumen) × Rauschen der Verteilung. Rauschen: `WIDESPREAD` geglättet über 10 Zellen, `CLUSTERED` und `DERIVED` über 3 Zellen (je `exp` des Rauschens), `LOCALIZED` zufällige Zentren (0,2 % der Zellen) mit Radius 1,5 Zellen. Im Eisschild sind Vorkommen 0. Layer: über dem Schwellwert 1–255 (255 = höchster Wert), darunter 0.

**Verteilungsarten:**

| Verteilung | Erzeugung |
|---|---|
| `WIDESPREAD` | Gesteinsanteil bzw. Bedingung × niederfrequentes Rauschen |
| `CLUSTERED` | Raummaske × Bedingung × Rauschen mit hohem Schwellwert |
| `LOCALIZED` | N zufällige Zentren in geeigneten Zellen, radialer Abfall |
| `PLACER` | flussabwärts einer Quelle angereichert, siehe unten |
| `DERIVED` | Quell-Layer × Bedingung × Rauschen |

Allgemein: `wert = raumGewicht(gesteinsraum) × bedingung(köppen, gestein, wasser, höhe) × rauschen(startwert, frequenz, schwelle)`, danach Kalibrierung und Normalisierung.

**Kalibrierung:** Die Seltenheitsklasse gibt eine Zielabdeckung vor (Zielwerte, Design-Referenz Abschnitt 4; Zahlen je Klasse in `materials.yaml`, `rarity_classes`: 30 / 10 / 2,2 / 0,3 / 0,03 / 0,005 %, die geometrische Mitte jeder Klasse). Der Schwellwert je Material wird so gesetzt, dass die flächengewichtete Abdeckung der Landzellen mit Wert > 0 dem Ziel entspricht. Weicht sie danach um mehr als Faktor 2 ab (z. B. weil der passende Gesteinsraum fehlt), wird gewarnt und der Layer trotzdem geschrieben.

**Gemeinsame Hilfen:** `tools/ebenen.py` (Raster lesen, Ebenen-Dateien schreiben und lesen, Flächen, Rauschen, Einzelbilder), genutzt von allen Natur-Werkzeugen ab den Gesteinsräumen.

Ergebnis Gestein (2026-10-24): `rocks.bin` mit 21 Layern (15 Anteile inkl. Gips, 6 Vorkommen), 2,0 MB. Der Kraton hat 10 % Kalkstein als dünne Decke auf dem alten Kern (Entscheidung 2026-10-24); vorher war Kalkstein mit 4 % im Mittel viel seltener als seine Klasse. Mittlere Anteile am Land: Granit 25 %, Gneis 21 %, Sandstein 14 %, Kalkstein 11 %, Quarzit 8 %, Basalt 7 %, Tonschiefer 6 %, Rest unter 3 %. Alle Vorkommen treffen ihr Ziel (Obsidian 92 Fundorte, Bimsstein 91, Travertin 79, Speckstein 63, Alabaster 37, weißer Marmor 19). `lore/hauptgestein.png` hat rechts eine Legende mit dem Flächenanteil, auf dem jedes Gestein vorherrscht (Hilfe `with_legend` in `tools/ebenen.py`).

**Seifenlagerstätten:** Schwere Minerale (Gold, Zinn, Platin, Edelsteine) werden aus ihrer Quelle ausgewaschen und flussabwärts angereichert. Die Fließrichtung kommt aus dem Fließnetz von `tools/fluesse.py` (Abschnitt 7), das dafür zusätzlich `data/world/flow_direction.bin` schreibt (Richtung zur Nachbarzelle je Landzelle).

1. Quellwert = Wert des Primär-Layers (z. B. `gold`).
2. Von jeder Quellzelle flussabwärts laufen und `wert += quellwert × abfall^(strecke / 100 km)` addieren (O - Vorschlag: Abfall 0,5 je 100 km).
3. Abbruch an Meer und Binnengewässer: Die Last bleibt in der letzten Landzelle. Einen eigenen Mindestwert gibt es nicht; die Kalibrierung auf die Zielabdeckung schneidet die schwachen Ausläufer ab.
4. Trockenflüsse mit halbem Faktor, weil sie weniger transportieren.
5. Bonus 1,5 in Flachstrecken nach einem steilen Abschnitt (Gefälle ab 1 % in eine Zelle unter 0,2 %; O - Vorschlag).

Umgesetzt in `tools/seifen.py`: Das Fließnetz wird einmal in Stufen von der Quelle zur Mündung geordnet (353 Stufen) und für jede Seife in einem Durchlauf abgearbeitet. Der Seifenwert enthält die Quelle selbst. Seifen laufen über alle Abflusswege, nicht nur über die Hauptflüsse; auch Bäche führen Waschgold.

**Lagerstätten** (`tools/lagerstaetten.py`, 2026-10-24): Die Einträge aus `materialien_und_boeden.md` 5.2–5.6 stehen in `materials.yaml` mit `rule.kind: deposit`. Ihre Eignung ist das Produkt von Bedingungen (`tools/bedingungen.py`, Liste im Kopf von `materials.yaml`): Gesteinsräume, Quellen aus Gestein oder anderen Lagerstätten (eine davon oder alle zusammen), Köppen-Klassen, Böden, Feuchtgebiet, flaches Gelände, Nähe zu Meer, Binnengewässer, Fluss, Gesteinsraum, einer benannten Kette oder zu Vulkanen (Abschnitt 4, Vulkane), Höhe, fester Faktor und „eine von mehreren“ (`any_of`). Danach Rauschen und Kalibrierung wie bei den Vorkommen (`tools/vorkommen.py`, gemeinsam mit `tools/gestein.py`). Reihenfolge nach Abhängigkeiten. Zwei Sonderformen:

- `sites_per_region: { min_km2 }` (LOCALIZED): statt einer Abdeckung je zusammenhängendem geeignetem Gebiet ab `min_km2` ein Fundort an der besten Stelle (Eignung × Rauschen). Die Ergiebigkeit wächst logarithmisch mit der Fläche des Gebiets, von 0,3 im kleinsten bis 1 im größten (O - Vorschlag, `SITE_MIN_STRENGTH`); schwache Fundorte sind auch in der Fläche kleiner. Zinn hat so einen Fundort je Granitgebiet in Kollision und Altgebirge ab 300 000 km² (Entscheidung 2026-12-06, T-128): 17 Reviere, wie auf der Erde eine Handvoll Zinnprovinzen. Es bleibt das knappe Metall, um das über weite Strecken gehandelt wird; die großen Reviere sind die Zinnländer. Vorher hatte Zinn genau 4 Fundorte, einen je Festland (2026-10-25); damit lag es für 45 von 52 Völkern weiter als eine Monatsreise.
- `placer: true` (LOCALIZED + PLACER): Die primären Fundorte bekommen die halbe Zielabdeckung, dann werden sie flussabwärts getragen und das Ganze auf das Ziel kalibriert (Rubin, Saphir, Diamant).

Entscheidungen 2026-10-24: Salzseen und Salzpfannen (Steinsalz, Natron, Borax) kommen über den Boden `saline`. Seit T-117 (2026-12-03) liegt der in Senken, deren Wasser in einem Endsee oder einer Endsenke endet, und am Ufer der Endseen (Abschnitt 11). Natron kommt nicht mehr von jedem See in BW/BS (Durchflussseen sind Süßwasser), nur noch über `saline` und an Grabenseen (bis 100 km). Stand danach: Stein- oder Meersalz bis 400 km auf 71,7 % des Landes (bis 150 km 33,2 %), Natron 19,3 %, Borax 2,1 %; alle Salze treffen ihr Ziel. Diamanten nur in alten, hoch gelegenen Kratonkernen: bis 600 km um die Kette `north_shield` oder im Kraton ab 800 m (halbes Gewicht). Bernstein in küstennahen Becken (bis 200 km) in Cf- und Df-Klimaten. Braunkohle in Becken unter 200 m, Steinkohle in Becken ab 200 m oder bis 300 km vor dem Altgebirge. Jade im Serpentinit: Gedacht war „bis 300 km an Küsten- oder Inselbögen“, dort liegt in dieser Welt aber kein Serpentinit; er liegt nur an Kollisionszonen, wo Jade ebenso entsteht.

**Erreichbarkeit** (Prüfung 2026-10-25): Anteil des Landes bis 150 bzw. 400 km zum nächsten Vorkommen und Abstand vom Mittelpunkt jedes Volks. Nach dem ersten Lauf waren Salz (42 % des Landes bis 400 km, 39 Völker über 500 km), Kupfer (34 %, 25 Völker), Silber (11 %, 42 Völker) und Zinn (ein ganzer Kontinent ohne) zu knapp. Korrekturen (2026-10-25): Steinsalz in allen Becken statt nur in Trockenklimaten (Salzlager sind älter als das Klima, Solequellen); Meersalz an allen flachen Küsten außer in kalten Klimaten; sedimentäres Kupfer MODERATE statt RARE und neues Gangkupfer (`vein_copper`) in Kollision und Altgebirge; Blei auch in Kalkstein-Becken und Kraton, Silber überall, wo Blei liegt (`presence: true`: zählt nur, ob die Quelle da ist); Zinn je Festland. Danach bis 400 km: Eisen 98 %, Kalk 98 %, Edelsteine 98 %, Ton 94 %, Klingenstein 80 %, Salz 67 %, Kupfer 66 %, Kohle und Torf 64 %, Gold 56 %, Arsen und Bismut 45 %, Silber 13 %, Zinn 2 %. Völker über 500 km: Salz 14, Kupfer 12, Kohle und Torf 16 (Holz fehlt noch), Gold 17, Silber 43. Silber danach MODERATE statt RARE (T-089, 2026-10-25): bis 400 km 30 % des Landes (Blei 37 %), 33 Völker über 500 km; weiter begrenzt durch die Lage des Bleis.

Ergebnis Lagerstätten (2026-10-25): `deposits.bin` mit 68 Layern, Lauf rund 20 s. Bild `lore/lagerstaetten.png` zeigt Eisen (alle Arten), Kohle, Salz, Kupfer, Silber, Gold und Zinn; Silber, Gold und Zinn um eine Zelle verbreitert, damit sie sichtbar sind. Fast alle Einträge treffen ihr Ziel. Raseneisenerz und Torf erreichten mit COMMON (10 %) nur 3,7 %, weil Feuchtgebiete in kühlen Klimaten in dieser warmen Welt knapp sind; beide sind jetzt MODERATE und treffen ihr Ziel (2026-10-25); Meersalz 1,2 % statt 2,2 %.

**Zinn (2026-12-06, T-128, T-136):** Stand nach T-136 (größere Flecken der Gesteinsanteile, Abschnitt 10 Grundgestein): 19 Reviere in 81 geeigneten Granitgebieten, 0,088 % des Landes (Klasse VERY_RARE); Völker weiter als 600 / 2000 / 3000 km: 26 / 15 / 9 von 53. Am weitesten entfernt bleiben die Urodak (newt 5245 km, salamander, axolotl, anuran), dazu husky, serathi, pantherine, viper und lamia: In ihrer Nähe gibt es keinen granitreichen Gesteinsraum `COLLISION` oder `OLD_OROGEN`. Nach T-130 waren es mit den alten Flecken 14 Reviere und 31 / 19 / 10, vor T-130 17 Reviere und 28 / 14 / 5. Die größten: (137° O, 23° N, Ergiebigkeit 1), (78° W, 37° N, 0,97), (84° W, 6° N, 0,97), (6° O, 46° N, 0,77), (37° O, 43° S, 0,67), (71° O, 31° N, 0,64); die vollständige Liste schreibt `tools/lagerstaetten.py` ins Log. Zinnseife, Wolfram und Bismut treffen ihr Ziel; Wolfram hängt bis T-133 an den Zinn-Fundorten. Geprüft und verworfen: Granit im Kraton als Zinnquelle (54 % des Landes geeignet), mehr Fundorte an den besten Stellen (sie ballen sich in den großen Gebirgen), ein Fundort je Gebiet ab 50 000 km² (40 Fundorte, 0,17 %, zu viel für eine erdähnliche Verteilung). Gemessen je Mindestgröße vor T-130 (Völker weiter als 600 / 2000 / 3000 km): 50 000 km² 16 / 6 / 2, 150 000 km² 25 / 12 / 6, 300 000 km² 28 / 14 / 5, 450 000 km² (9 Reviere) 38 / 28 / 19.

**Erreichbarkeit als Werkzeug** (`tools/erreichbarkeit.py`, T-128): je Rohstoffgruppe und Volk der Anteil des Heimatgebiets in Tages-, Wochen- und Monatsreise (30, 150, 600 km) und der kleinste Abstand, dazu eine Zusammenfassung; Gruppen als Argument (`Zinn`, `Kupfer` … oder `Name=Layer,Layer`). Das Heimatgebiet ist genähert als Land im Radius um den Mittelpunkt, Abstände sind Luftlinie. Stand 2026-12-06:

| Gruppe | Völker mit Vorkommen in Tages- / Wochen- / Monatsreise | weiter als 600 / 1200 / 2000 km | weitester Abstand |
|---|---|---|---|
| Zinn (mit Seifen) | 13 / 17 / 24 | 28 / 23 / 14 | 6086 km |
| Zinnseife | 10 / 16 / 23 | 29 / 24 / 16 | 6113 km |
| Kupfer | 50 / 50 / 50 | 2 / 0 / 0 | 1187 km |
| Eisen | 52 / 52 / 52 | 0 / 0 / 0 | 0 km |
| Salz | 50 / 50 / 52 | 0 / 0 / 0 | 371 km |
| Obsidian | 7 / 7 / 12 | 40 / 30 / 23 | 8202 km |
| Feuerstein | 46 / 47 / 49 | 3 / 1 / 0 | 1301 km |

Am weitesten vom Zinn liegen die Lurchvölker im Süden des Westkontinents (Newt 6100 km, Salamander 5400 km, Axolotl 5000 km, Anuran 4400 km) und Husky (3800 km); Zwerge 1700 km, Draconicnaga 1100 km. Sie kommen nur über Handel an Bronze.

**Zugänglichkeit:** Im `ICE_SHEET` sind alle Lagerstätten 0. Der Layer zeigt das oberflächennah zugängliche Vorkommen.

**Ausgabe:** `data/world/rocks.bin` (Kennung `TBRK`, `tools/gestein.py`) mit Bild `lore/hauptgestein.png` (vorherrschendes Gestein je Zelle) und `data/world/deposits.bin` (Kennung `TBDP`, `tools/lagerstaetten.py`, nach den Böden) mit Bild `lore/lagerstaetten.png` (ausgewählte Lagerstätten farbig über dem Land); Einzelbilder unter `lore/ebenen/gestein/` und `lore/ebenen/lagerstaetten/`.

**Meteoreisen** hängt an keinem Gesteinsraum: wenige Einschläge, gleichmäßig über das Land gestreut (flächengewichtet).

- O - Weitere Faktoren der Zugänglichkeit (Tiefe, Bedeckung durch Sedimente) und ob tiefe Lagerstätten später gesondert betrachtet werden.
- O - Zielabdeckungen nach den ersten Läufen kalibrieren.

---

## 11. Bodenfeuchte und Böden

Werkzeug `tools/boeden.py` (Bodenfeuchte in `tools/bodenfeuchte.py`), Inhalte in `data/nature/soils.yaml`, Lauf rund 17 s. Vorher läuft `tools/gezeiten.py` (rund 5 s). Alle Zahlenwerte unten sind O - Vorschlag (im Werkzeug als Annahmen markiert) und werden an den Bildern abgestimmt.

### Gezeiten

Die Klimasimulation rechnet die Gezeiten aus drei Himmelskörpern (Mond, Stern, Mond eins; vorherrschende Tide 10,3 h). Weil die Weltdaten keine Meerestiefen enthalten, nimmt sie einen geschätzten Meeresboden mit Kontinentalschelfen; daher steigt der Tidenhub an fast allen flachen Schelfen. Zahlen gibt sie nicht aus, nur das Bild.

**Quelle:** `lore/world/tides/tides-raw.png` (Lauf 2026-10-23, 8192 × 4096). Legende in `tides-framed.png`: sieben Farbstufen, beschriftet 0 m, 46 cm (vierte Stufe) und 1,7 m+, Höhenlinien alle 5 cm.

**Zurückrechnen** (`tools/gezeiten.py`):

- Jedes Pixel wird auf den Farbverlauf der Legende abgebildet. Annahme: Die Stufen liegen je Hälfte gleichmäßig (0, 15, 31, 46, 87, 129, 170 cm). Für die untere Hälfte bestätigen das die 5-cm-Höhenlinien; für die ganze Skala passt der Abgleich mit dem Log der Simulation: Zellmittel des Meeres 53 cm (Simulation 52 cm), Median 45 cm (Legendenmitte 46 cm).
- Pixel, die nicht auf dem Verlauf liegen (Land, Höhenlinien) und ein Pixel Rand darum werden aus dem nächsten gültigen Pixel aufgefüllt. Die geglätteten Ränder der Linien liegen farblich auf der Skala (Blau mit Weiß gemischt) und nimmt ein Median über 7 Pixel heraus.
- Über 1,7 m zeigt das Bild keinen Unterschied; der größte Tidenhub der Simulation ist 7 m. Für Pflanzen reicht das, für spätere Nutzungen (Häfen, Gezeitenmühlen) nicht.

**Ausgabe:** `data/world/tides.bin` (Kennung `TBTD`, Einzelraster): Tidenhub in cm je Meereszelle, 0–170 (170 = 1,7 m und mehr), Land und Binnengewässer 0. Bild `lore/gezeiten.png`.

**Stand 2026-10-25:** Tidenhub im Flächenmittel des Meeres 62 cm, 1,7 m und mehr auf 0,5 % des Meeres. Küstennahes Meer: ab 50 cm auf 78 %, ab 1 m auf 51 %, ab 1,7 m auf 5 %.

### Bodenfeuchte

**Quellen** (Lauf 2026-10-23, Zahlen, 2048 × 1024, auf das Raster umgerechnet): `soil_water_index` (Bodenwasser, 0–1), `rainfall_annual` (Regen). Dazu die Hangneigung aus der Heightmap, Flüsse und Binnengewässer.

**Ergebnis je Zelle:**

- **Bodenfeuchte** 0–255 = 0,7 × Bodenwasser + 0,3 × Regenindex, Regenindex = 1 − exp(−Regen / 1000 mm). Der Index allein unterschätzt die wechselfeuchten Tropen (Aw im Mittel 0,23 bei 1160 mm Regen).
- **Angleich an die Köppen-Klasse:** Wo die Regeln aus Abschnitt 5 die Klasse geändert haben, passen Bodenwasser und Regen der Klimasimulation nicht mehr. Ausgenommen sind Zellen, deren Klasse zu den angepassten Monatswerten passt (Regeln 2, 8 und 9, T-156): Dort tragen Bodenwasser und Regen die Änderung schon (2026-12-15: noch 11.017 Zellen mit Angleich). Dort wird die Bodenfeuchte um Median(neue Klasse) − Median(alte Klasse) verschoben, die Mediane über alle unveränderten Zellen, die Verschiebung mit 3 Zellen geglättet. Alte Klasse = Farbe in `02-climate_zones-raw.png`. Betrifft 16.550 Zellen, im Mittel +0,065.
- **Feuchtgebietsanteil** 0–255 = Feuchte × Flachheit × Wassernähe. Feuchte steigt von Bodenfeuchte 0,55 bis 0,85 auf 1, Flachheit fällt bis zu einem Gefälle von 0,4 % auf 0, Wassernähe klingt mit 40 km um ganzjährige Flüsse und 30 km um Binnengewässer ab; Inselzellen in Seen haben Wassernähe 1 (T-122, Abschnitt 7).
- **Wasserkategorien** der Pflanzen (Bedeutung in `lore/pflanzen.md`) als Anteile:
  - `DRY` unter Bodenfeuchte 0,15, `MOIST` über 0,55, `FRESH` dazwischen, jeweils mit weichem Übergang ± 0,05. `WET` = Feuchtgebietsanteil; die vier ergeben zusammen 255.
  - `RIVERBANK` an ganzjährigen Flüssen: Anteil der Flusszelle 25 / 40 / 55 % je Klasse 1–3, Streifen 10 / 25 / 50 km. An Binnengewässern 40 % in der Nachbarzelle, klingt über 30 km ab.
  - `OASIS` an Trockenflüssen, an ganzjährigen Flüssen in BW/BS und an Binnengewässern, die an Land in BW/BS grenzen (T-116): 40 %, klingt über 20 km ab. Am See zählt der Abstand ab der Uferzelle wie bei `RIVERBANK`. Stand 2026-12-03: 686 Seezellen als Quelle, `OASIS` auf 43.511 statt 42.150 Landzellen.
  - `COAST` 40 % in Zellen direkt am Meer, eine Zelle weiter 0.
  - `STANDING_WATER` = die Binnengewässer selbst (255). Das ist der einzige Layer mit Werten außerhalb des Landes.
  - `TIDAL` in Zellen direkt am Meer (wie `COAST`): 40 % × Tidenhub-Faktor × Flachheit. Der Faktor steigt von 50 cm bis 1,5 m Tidenhub auf 1 (größter Wert der angrenzenden Meereszellen), die Flachheit fällt bis 0,2 % Gefälle auf 0 (wie die flache Küste der Böden). Bis 30 km um ganzjährige Flüsse gilt die Küste als flach: An den Mündungen liegt das Brackwasser.

Eine Zelle kann mehrere Kategorien haben (z. B. `FRESH` und `RIVERBANK`).

**Ausgabe:** `data/world/soil_moisture.bin` (Kennung `TBSM`, Layer `soil_moisture`, `wetland`, `DRY`, `FRESH`, `MOIST`, `WET`, `RIVERBANK`, `OASIS`, `COAST`, `TIDAL`, `STANDING_WATER`), Bild `lore/bodenfeuchte.png` (vorherrschende Feuchtekategorie), Einzelbilder unter `lore/ebenen/bodenfeuchte/`.

**Stand 2026-10-24:** vorherrschend Trocken 23,6 %, Frisch 49,4 %, Feucht 26,2 %, Nass 0,8 % des Landes; Feuchtgebietsanteil auf 16 % des Landes über 0. `TIDAL` (Stand 2026-10-25) auf 1,7 % des Landes, an 41 % der Küstenzellen über 0.

### Böden

**Verfahren** (Regeln je Boden in `lore/materialien_und_boeden.md` Abschnitt 6, als Daten in `soils.yaml`):

1. **Zonaler Grundwert** aus der Köppen-Klasse: Hauptboden 70 %, der Rest zu gleichen Teilen auf die Nebenböden. Ein Nebenboden mit Bedingung („in Senken“, „auf Kalk“, „auf Sand“, „feucht“) bekommt seinen Anteil nur dort, sonst geht er an den Hauptboden. Ebenso kann ein anderer Boden unter einer Bedingung an die Stelle des Hauptbodens treten (Cfa: Rotgelberde, wo es dauerhaft feucht ist; Dfa: Braunerde statt Schwarzerde, wo es dauerhaft feucht ist). Kalk bzw. Sand: Anteil von Kalkstein + Marmor bzw. Sandstein ab 25 %. Feucht: Bodenfeuchte `MOIST` vorherrschend. Senke: Zelle liegt mindestens 10 m unter dem Überlauf ihrer Senke (Höhe von der Küste her aufgefüllt; 6,7 % des Landes).
2. **Übergang Schwarzerde** (Waldsteppe): BSk-Zellen bis 250 km vor Dfa/Dfb/Dwa/Dwb/Cfa/Cfb und umgekehrt bekommen Schwarzerde als Hauptboden (Streifen 500 km). Cfa/Cfb gehören dazu, weil auch der Übergang von kühler Steppe zu feuchtem Grasland tiefe Humusböden bildet.
3. **Überschreibungen** in fester Reihenfolge. Jede Regel setzt ihren Boden auf einen Anteil der Zelle, die übrigen schrumpfen im selben Verhältnis:
   - Gestein: Ist das vorherrschende Gestein Kalkstein oder Marmor, wird der Kalkanteil zu Terra rossa (Cs) bzw. Rendzina. Basalt verwittert zu Vertisol. Darüber liegt Vulkanboden, wo Basalt, Andesit oder Tuff vorherrschen und ein aktiver oder ruhender Vulkan bis 60 km nah ist: Anteil der drei Gesteine × Faktor der Nähe (Abschnitt 4, Vulkane; `near_volcanoes` in `soils.yaml`, T-124). Bis T-124 lag Vulkanboden auf dem ganzen Gesteinsraum `HOTSPOT` und mit 40 % in aktiven Bögen. Sandstein bei Bodenfeuchte `MOIST` → halber Sandsteinanteil Podsol. Rendzina, Vulkanboden und Vertisol nicht in BW und E (brauchen Feuchte zur Bildung).
   - Windablagerungen: Sandmeere auf 25 % der BWh-Fläche (geglättetes Rauschen, Strukturgröße 6 Zellen), dort 70 % Sandboden. Löss siehe unten.
   - Gewässer: Flussauen breiter als der `RIVERBANK`-Streifen, damit große Flüsse fruchtbare Täler bekommen: Anteil der Flusszelle 40 / 60 / 80 % je Klasse 1–3, Streifen 30 / 60 / 100 km; Feuchtgebietsanteil → Gley, in kühlen Klassen (Cfc, Dfb, Dfc, Dfd, Dsc, Dsd, Dwb, Dwc, Dwd, ET) Moor; in BW/BS Senken, deren Wasser entlang der Fließrichtung in einem Endsee oder einer Endsenke endet, und die Uferzellen der Endseen → 50 % Salzboden (T-117; Stand 2026-12-03: 1,34 % und 0,05 % des Landes); Trockenflüsse → 30 % Sandboden.
   - Küste: Zellen am Meer mit Gefälle unter 0,2 %: in BW/BS 30 % Salzboden, sonst über Sandstein oder im Becken 30 % Sandboden.
   - Hangneigung: mittleres Gefälle der Heightmap-Pixel einer Zelle (8192 × 4096). Fels-Anteil steigt von 0 bei 1 % bis 80 % bei 3 % Gefälle. Die Pixel sind 4,9 km breit, das Gefälle bleibt daher klein: 90 % des Landes liegen unter 0,9 %, 99 % unter 2,6 %.
   - Hochgebirge (Zone 13, ab 2500 m): zusätzlich 50 % Fels, weil die Hangregel steile Hänge auf dieser Auflösung nicht sieht.
   - Eis: Gesteinsraum `ICE_SHEET` und EF → ganz Eis.

**Ausgabe:** `data/world/soils.bin` (Kennung `TBSL`, je Boden ein Anteilslayer, Summe je Landzelle 255, dazu ein Layer `main_soil` mit der Position des Bodens in `soils.yaml` ab 1, 0 = Wasser), Bild `lore/hauptboden.png`, Einzelbilder unter `lore/ebenen/boeden/`.

**Stand 2026-10-24** (vorherrschend, Anteil am Land): Braunerde 21,9 %, Kastanienerde 16,0 %, Rotgelberde 13,1 %, Wüstenrohboden 9,5 %, Roterde 7,8 %, Laterit 6,6 %, Auenboden 4,8 %, Fels 4,7 %, Sandboden 3,3 %, Schwarzerde 2,9 %, Salzboden 2,8 %, Vulkanboden 1,6 %, Rest unter 1,5 %. Fruchtbarkeit im Mittel 2,46 (Fläche gewichtet), 16 % des Landes ab 3,5.

Verlauf der Abstimmung: Die erste Tabelle folgte der Erde, wo warme Böden arm sind (Fruchtbarkeit 2,28). Danach wurde die Welt fruchtbarer gemacht (Cfa Braunerde, BSh Kastanienerde statt Kalkkruste, Vertisol in Aw/As überall, breitere Auen; 2,61, Braunerde 28,8 %). Im Vergleich mit groben Erdwerten waren dann Vulkanboden (6,5 %) zu häufig, Fels (2,0 %), Sandboden (0,1 %) und Schwarzerde (0,3 %) zu selten und Braunerde zu häufig; daraus die Regeln für junge Vulkangebiete, alten Basalt, Sandmeere, Hochgebirge, feuchtes Cfa und den breiteren Schwarzerde-Gürtel. Braunerde und Kastanienerde bleiben bewusst über den Erdwerten (etwa 12 % und 4 %), Gley, Moor, Podsol und Permafrost darunter, weil die Welt wärmer ist (D-Klimate 14 %, E-Klimate 1 %).

- TODO: Löss braucht die Windrichtung (T-039). Bis dahin entfällt die Löss-Regel, der Layer `loess` ist leer; einen Ersatzweg gibt es nicht.
- E - Salzböden an Enden von Flüssen (2026-12-03, T-117): Salz sammelt sich, wo das Wasser nicht abfließt. Salzboden in Senken nur, wenn ihr Wasser in einem Endsee oder einer Endsenke endet (Fließrichtung 10, `tools/fluesse.py` `drains_to_sink`), dazu in der Uferzelle der Endseen, beides in BW/BS. Senken, deren Wasser weiterläuft, bekommen kein Salz mehr. Gezeichnetes Wasser der Heightmap steigt seitdem in seiner Senke (Abschnitt 7, Seen).
- O - Kiesanteil entlang von Trockenflüssen (`materialien_und_boeden.md` 6.3) ist kein Boden; gehört zu den Lagerstätten (T-082).
- E - Die großen Salzbodenflächen um die Binnengewässer in der Mitte des Ostkontinents (Senken in BW/BS) bleiben (2026-10-24). Die Vulkanboden-Fläche im Westen des Ostkontinents nördlich des Äquators war Gesteinsraum `HOTSPOT` auf dem Festland; seit T-124 (Entscheidung 2026-12-06) liegt Vulkanboden dort nur um die Vulkane des Festland-Hotspots, der übrige Plateaubasalt ist Vertisol.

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

**Ausgabe:** `data/world/plants.bin` (Kennung `TBPL`), Bild `lore/pflanzen_vielfalt.png` (Anzahl Pflanzen je Zelle), Einzelbilder unter `lore/ebenen/pflanzen/`.

**Umsetzung** (T-079, `tools/pflanzen.py`, Daten prüfen und Bodengewichte in `tools/pflanzen_daten.py`, Inhalte `data/nature/plants.yaml`, Lauf rund 60 s). Alle Zahlenwerte sind O - Vorschlag und im Werkzeug als Annahmen markiert:

- **K:** Kernklassen mit Gewicht 1, Angaben wie „(Rand)“ oder „(warm)“ 0,5. Bedingungen nur in einer Klasse stehen in der YAML an der Klasse (Wasser, Höhe, Küstenabstand), etwa Baumwolle in BSh nur an Oase und Ufer. Randzone: Zellen anderer Klassen bis **150 km** von den unbedingten Kernklassen bekommen 0,5.
- **B:** Gewicht je Boden aus seiner Fruchtbarkeit (0–5): ohne Angabe 0,1 / 0,6 / 0,8 / 1 / 1 / 1, bei `POOR` ab 1 überall 1, bei `FERTILE` 0,05 / 0,3 / 0,5 / 0,75 / 1 / 1. Bevorzugte Böden 1, die übrigen dann × 0,6; tolerierte mindestens 0,8; ausgeschlossene, Eis und (ohne Salztoleranz) Salzboden 0; pH-Spannen ohne Überschneidung × 0,3. B ist die Summe der Bodenanteile der Zelle × Gewicht. Auf Binnengewässern und für Wasserpflanzen und Algen zählt der Boden nicht.
- **W:** Summe der Anteile der passenden Wasserkategorien, höchstens 1. Die Nachbarstufe einer passenden Feuchtestufe (DRY – FRESH – MOIST – WET) zählt halb. Ohne diese Abschwächung fehlten Faser und Nahrung in der feuchteren Steppe, weil viele Trockenpflanzen nur `DRY` haben.
- **H:** Höhenbereich hart. „Gebirge“, „Hochland“ und „Hang“ an einer Klasse bedeuten ab 1000 m (wie `OLD_OROGEN`), „Hochgebirge“ ab 2500 m (Zone 13).
- **Hang:** volles Gewicht ab 0,8 % Gefälle, in der Ebene 0,25. **Frostfrei:** kältester Monat über 0 °C (`temperature_coldest_month`). **Inseln:** × 1,5 auf Landflächen unter 2,5 Mio. km².
- **Rauschen:** geglättet (Strukturgröße 8 Zellen), Faktor 1 + 0,3 · Rauschen, begrenzt auf 0,4–1,6. Unter einer Eignung von 0,05 gibt es kein Vorkommen. Danach wird je Layer normalisiert (beste Stelle = 255).
- **Regionen:** Grenzen als Linien in `lore/regionen_grenzen.png` (2160 × 1080, transparent, deckender Pixel = Grenze; übertragen aus der Skizze des Entwicklers vom 2026-10-25, das linke Ende im Meer bis an den Kartenrand verlängert), Namen und je ein Punkt in `lore/regionen.yaml`. Die Flächen zwischen den Linien sind die Regionen; der Kartenrand begrenzt, Ost und West laufen nicht um. Linienzellen und Splitter ohne Punkt gehen an die nächstgelegene Region. Hängen zwei Punkte zusammen, bricht das Werkzeug ab (Linie nicht geschlossen). Bild `lore/regionen.png`. Layer einer Linie ohne Vorkommen in einer Region entfallen.
- Fiktive Pflanzen mit `active: false` werden übersprungen. Schatten, Brandflächen und Nebel stehen in den Daten, wirken aber noch nicht (TODO, siehe Konkurrenz unten).

**Stand 2026-10-25** (nach der Bindung an Regionen, T-091, und den Ergänzungen T-093): 226 aktive Pflanzen, davon 31 weltweit und 4 Linien (Säulenkaktus, Akazie, Eiche, Kiefer), 250 Layer, 7,5 MB, Lauf rund 70 s. Im Mittel 14 Pflanzen je Landzelle (Median 13, höchstens 45), vor der Bindung 35. Ohne Pflanze sind 0,6 % des Landes. Grundbedürfnisse fehlen auf: Nahrung 0,9 %, Faser 9,8 %, Holz oder Brennmaterial 12,4 % des Landes (Stand nach T-117, 2026-12-03; nach Regel 8 der Klimazonen 9,6 und 12,2 %, davor 10,4 und 13,2 %), fast nur in den Kernwüsten (BWh) von Ost-Mitte und Ost-Süd (je rund 21 %). Laut Design-Referenz Abschnitt 4 gibt es dafür Ersatz oder Handel. Die Werte je Region schreibt das Werkzeug ins Log. Jedes Volk hat im Umkreis seines Mittelpunkts mindestens ein Gewürz und zwei Grundnahrungsmittel (Prüfung 2026-10-25). Seit `TIDAL` vorliegt (T-085): Mangrove auf 0,25 % des Landes an den tropischen Küsten beider Festländer, Nipapalme auf 0,07 % an den Inseln des Südostens, Queller auf 3,0 %.

- E - Fehlendes Holz in den Kernwüsten bleibt: Ersatz oder Handel (Design-Referenz Abschnitt 4, 2026-10-25).

- O - Konkurrenz innerhalb einer Wuchsform (Bäume einer Zelle teilen sich den Platz). Ohne sie lässt sich „Schatten“ nicht abbilden.

---

## 13. Atlas-Karte (T-118)

Die Atlas-Karte ist die Grundlage, um Länder und Fraktionen zu zeichnen, und der Blick darauf, ob sich die Welt natürlich anfühlt. Sie erzeugt keine Weltdaten, sondern setzt die vorhandenen zu einem Bild zusammen: `tools/atlas.py`, Lauf rund 11 s, ganz am Ende der Kette (nach `tools/landmaske.py`). Alle Farben und Zahlen sind O - Vorschlag und im Werkzeug als Annahmen markiert.

- **Ausgabe:** `lore/atlas.png` in voller Auflösung 8192 × 4096, ohne Gitter und Text, als Zeichengrundlage. `lore/atlas_gitter.png` ist dasselbe Bild mit Gradnetz alle 10° (Äquator kräftiger) und Gradzahlen am oberen und linken Rand. Namen gibt es noch keine, also auch keine Beschriftung.
- **Land:** gedämpfte Vegetationsfarbe je Köppen-Klasse (Regenwald dunkelgrün, gemäßigter Wald, Nadelwald, Savanne oliv, Steppe gelbbraun, Wüste sand, Tundra grau), EF und Gesteinsraum `ICE_SHEET` weiß. Wasserzellen des Rasters bekommen die Farbe des nächsten Landes, die Farben werden um eine Rasterzelle geglättet (gegen Treppen an den Klimagrenzen) und bilinear hochskaliert. Von 1200 bis 3200 m geht die Farbe in Höhenfarben über (braun 1500–3500 m, grau ab 4500 m, weiß ab 6000 m).
- **Wasser:** Land und Wasser aus `landmask.bin`, Ozean und Seen aus `inland_waters.bin` (jedes Wasserpixel übernimmt die Nummer der nächsten Wasserzelle des Rasters). Meer nach Tiefe mit weichem Übergang am Schelf, Seen nach Tiefe unter ihrem Spiegel, Endseen heller und grünlicher (Salz). Endsenken ohne See werden nicht eigens gezeigt.
- **Reliefschattierung:** Licht aus Nordwest, 45° hoch, Höhe nach Glättung (σ 1 Pixel) 40-fach überhöht. Eine ebene Fläche behält ihre Farbe; Faktor 1 + Stärke · (Licht − 1) mit Stärke 0,45 an Land, bis 0,70 auf hellen Flächen (Wüste, Steppe), damit dort das Relief sichtbar bleibt, und 0,25 auf dem Meeresboden. Seen bleiben ungeschattet.
- **Flüsse:** Linien von Zellmitte zu Zellmitte entlang `flow_direction.bin`, Mündungen bis zur nächsten Meereszelle. Ganzjährige Flüsse blau, je Klasse breiter (2, 3, 4 Pixel), Trockenflüsse 1 Pixel blass graublau.

**Befund 2026-12-03:** Der helle Saum vor den Küsten wirkt künstlich, obwohl seine Breite schwankt: Die Schelfkante (140 m) liegt 59–184 km vor der Küste (5. bis 95. Perzentil, Median 121 km), die 1000-m-Linie 96–267 km. Der Saum folgt aber überall der Küstenlinie wie eine versetzte Kopie, weil der Meeresboden von Version 6 (Abschnitt 4, Meeresboden) nur aus dem Küstenabstand gerechnet wird (T-121). Zwölf Seen sind größer als 130.000 km², darunter der Endsee im Graben bei 70° O, 12° S (1,1 Mio. km²), bei 86° O, 14° S (555.000 km², fast kreisrund) und die zerfranste Seenplatte bei 42° O, 0° (533.000 km², ein flaches Becken knapp unter dem Seespiegel). Entschieden und umgesetzt in Version 9 (T-119, Abschnitt 4, Seen im Relief): Seenplatte bleibt, Grabensee mit Rinne statt Ovalen, der runde See wird ein uralter Einschlagskrater, alle Seen tiefer. Seen tiefer als 300 m bekommen im Atlas zwei weitere Farbstufen (800 und 1500 m). Den Meeresboden ersetzt Version 10 (T-121, Abschnitt 4, Meeresboden aus Platten): Schelf nach Hinterland, Rücken, Gräben und Bruchzonen aus den Platten; das Meer hat im Atlas Farbstufen bis 8849 m.
