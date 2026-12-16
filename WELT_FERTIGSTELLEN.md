# Welt fertigstellen

Vorrangliste ab 2026-12-07. Diese Tickets kommen vor allen anderen in `ABLAUFPLAN.md`. Die Tickets selbst stehen dort (Inhalt, Herkunft, Erledigt); hier stehen nur Ziel, Reihenfolge und warum. Ist ein Ticket erledigt, wird es hier abgehakt und im Ablaufplan wie gewohnt verschoben.

## Ziel

Die Welt ist fertig, wenn sie drei Ansprüche erfüllt:

1. **Für die Simulation:** Jede Klimazone hat Pflanzen und Tiere, jeder Rohstoff hat eine Quelle, eine Abbauart und Eigenschaften, aus denen Rezepte etwas machen können. Handelsgüter entstehen nicht als eigene Weltdaten, sondern aus ungleich verteilten Rohstoffen und den Rezepten (Design-Referenz Abschnitt 9).
2. **Für die Völker:** Jedes Volk hat ein Heimatgebiet an Land oder im passenden Wasser, kommt an seine Grundrohstoffe und hat einen Schwerpunkt, der zu dem passt, was um es herum liegt.
3. **Fürs Auge:** Die Weltkarte im Spiel zeigt den aktuellen Stand der Daten und ist eine Karte, auf die man gern schaut: Landschaft statt Zonenflecken, keine sichtbaren Spuren von Raster oder Werkzeug. Namen, Grenzen und Städte gehören nicht dazu, sie kommen aus der Vorsimulation.

Danach geht es mit den Kartenebenen weiter (T-048, T-138).

## Reihenfolge

### 1. Gelände festziehen

Alles Weitere baut auf Höhe, Küste und Klima auf. Schönheitsarbeit an der Karte vorher wäre doppelte Arbeit.

- [x] **T-113** Relief abgeschlossen 2026-12-07, ohne gemalte Durchgänge.
- [x] **T-110** geschlossen 2026-12-07 ohne Lauf: Der Simulator läuft nicht stabil, das alte Klima ist endgültig.
- [x] **T-141** Klima ans neue Relief angepasst 2026-12-15 (Höhe, Regenschatten, Seen, Kessellagen); Sichtung durch den Entwickler nach T-140 (T-155).
- [x] **T-156** Südkette 2026-12-15: Regen aus Passat, Monsun und Winterregen statt gemalter Streifen, weniger Wüste.
- [x] **T-155** Klima gesichtet 2026-12-16: passt bis auf die Täler der Ost-West-Kette (T-158) und den zu milden Süden der Brutahk (T-157).
- [x] **T-158** Ost-West-Kette beruhigt 2026-12-16: Regel 2 nach Querlage zum Wind gewichtet, Regel 4 geglättet; nur `klima.py` neu, der Rest mit T-140.
- [x] **T-157** Südkamm als Hochgebirge 2026-12-16: Version 12, Weltkette gelaufen, Riesen an die Flanke des mittleren Massivs (72 / −46, −12,4 °C).
- [x] **T-140** Weltkette 2026-12-16: `tools/welt.py` erzeugt alle Ebenen in einem Lauf (rund 10 min), Kreislauf am Meeresboden über den Landstand aufgelöst.
- [x] **T-159** Eisschild 2026-12-16: Die Eisinsel ist in den Klimazonen jetzt Eis wie in Gestein und Boden (vorher Taiga und Tundra aus dem alten Zonenbild).
- [x] **T-161** Aufräumen 2026-12-16: alte Heightmaps und Karten gelöscht, Godot importiert nur noch `resources/`, `scenes/`, `scripts/`, `data/`. Namen der Zwischenstände → T-163.
- [ ] **T-163** Namen der Zwischenstände der Heightmap festlegen (heute überschreibt jeder Lauf Version 8, 9 und 12).
- [x] **T-071** Mittelpunkte 2026-12-16: die vier Völker in Seen ans Ufer, Serval ins Feuchtgrasland; alle 52 Völker haben ein Heimatgebiet. Gebirgsvölker → T-162.

### 2. Ressourcen vollständig

Die größte Lücke sind die Tiere: ohne sie kein Leder, Fell, Wolle, Fisch, Honig, keine Zug- und Reittiere.

- [ ] **T-104** (Entwickler) Fauna-Katalog im Gespräch fertigstellen.
- [ ] **T-105** Fauna als Daten.
- [ ] **T-106** Werkzeug `tools/fauna.py`.
- [ ] **T-107** Übersicht, wo was lebt (zugleich Ressourcen-Matrix).
- [ ] **T-108** (Entwickler) Fauna-Ebene sichten.
- [ ] **T-090** (Entwickler) Pflanzen-Ebene sichten und Heimat bestätigen; **T-050** Liste der Pflanzen und Tiere abschließen.
- [ ] **T-126** Materialeigenschaften: Ohne sie sind Erze nur Flecken auf der Karte.
- [ ] **T-132** Zugänglichkeit der Lagerstätten.
- [ ] **T-133**, **T-134**, **T-135**, **T-127**, **T-120** fehlende Materialien (Wolfram, Bismut, Pyrit/Alaun, Vulkanasche, Einschlagsmetalle).
- [ ] **T-142** Lagerstätten für späte Technik (Öl und Gas in der Tiefe, Phosphorit, Guano, moderne Rohstoffe): Die Welt wird einmal erzeugt; was später fehlt, kostet eine neue Welt.
- [ ] **T-051** Vollständigkeitsprüfung als Test: schließt Teil 2 ab.

### 3. Völker und ihre Umgebung

- [ ] **T-129** Schwerpunkt je Rasse, zusammen mit **T-137** Zielwert Zinn.
- [ ] **T-115** Meerestiefe als Wert des Spielfelds für die Wasservölker.
- [ ] **T-162** Gebirgsvölker nach Höhe statt nur nach Klimazone (Harpyie, Zwerge, Greifen), dazu das Profil der Serval.

### 4. Fürs Auge

- [ ] **T-139** Weltkarte fürs Spiel aus den Weltdaten, Stil vorher an Ausschnitten abstimmen. Ersetzt `resources/maps/weltkarte.png` vom 2026-10-22.

## Offen

- O - Ob die Weltkarte (T-139) ganz aus dem Werkzeug kommt oder der Entwickler sie als Grundlage übermalt. Vorschlag: ganz aus dem Werkzeug, damit sie nach jeder Datenänderung neu entsteht.
