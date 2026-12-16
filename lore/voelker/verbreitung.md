# Verbreitung der Völker – Heimatgebiete

Jedes Volk hat einen Mittelpunkt, einen Radius und ein Lebensraum-Profil. Daraus wird berechnet, wo seine Heimat liegt: Nahe am Mittelpunkt und in passenden Klimazonen ist sein Einfluss stark, mit wachsender Entfernung und in ungeeignetem Land verblasst er. Wo der Einfluss hoch ist, im Kerngebiet, liegt das Heimatgebiet. Dort wählt die Vorsimulation zufällig die Punkte für die ersten Städte, und von dort wächst das Volk in tausend Jahren über seine Heimat hinaus. Einfluss- und Mischgebiet der Berechnung zeigen, wie weit es dabei ungefähr kommen soll (Design-Referenz Abschnitt 4).

Das Profil beschreibt das natürliche Habitat, nicht die Grenze dessen, was ein Volk kann. Ein Gebirgsvolk gründet auch im Flachland Städte, wenn es dorthin zieht. Die Völker einer Kulturgruppe liegen bewusst nahe beieinander. Wo sich ihre Heimatgebiete überlappen, leben sie nebeneinander; ob daraus gemeinsame oder eigene Städte werden, entscheidet die Vorsimulation, nicht die Karte.

Die Werte stehen als Daten in `data/peoples/habitats.yaml` (Profile) und `data/peoples/cultures.yaml` (Kulturgruppen und Völker mit Mittelpunkt, Radius, Profilen und Bonus). Diese Datei beschreibt das Verfahren. Das gemalte Bild aus T-043 legt sich später über die berechneten Gebiete und hat dort Vorrang, wo es bemalt ist.

## Berechnung

Gerechnet wird beim Weltstart (`HomelandCalculator` im Simulationskern) auf einem Raster von 1440 × 720 Zellen über den Klimazonen und Flüssen (`lore/welt_konfiguration.md` Abschnitt 5 und 7). Die Völker werden parallel gerechnet; das Ergebnis ist immer gleich. Dauer rund 1,2 s.

- **Einfluss je Volk:** `I = clip(Eignung · exp(−(d / R)²) · 1,25; 0; 1)`. d ist der kürzeste Weg über Land vom Mittelpunkt (kein Weg übers Meer oder über Binnengewässer). Annahme: Ost-West-Schritte zählen mit dem Kosinus der Breite, ein Grad Länge ist im Norden also kürzer als am Äquator. Jenseits von 2,2 R wird nicht mehr gerechnet, dort bleibt der Einfluss unter 1 %.
- **Eignung:** je Zone der höchste Wert der Profile des Volks, Meer und Binnengewässer 0, geglättet (Gauß, Sigma 2 Zellen), mit optionalem Bonus:
  - Fluss: `× (0,55 + 0,6 · Flussnähe)`. Annahme: Flussnähe fällt von 1 am Fluss linear auf 0 in 1° Abstand; nur ganzjährige Flüsse zählen, Trockenflüsse nicht.
  - Küste: `× (0,55 + 0,6 · Küstennähe)`, Küstennähe fällt linear auf 0 in 3° Abstand zum Meer.
- **Kultur:** `1 − Π(1 − I)` über ihre Völker.
- **Kerngebiet:** stärkste Kultur über **0,50**.
- **Mischgebiet:** sonst, wenn die zweitstärkste Kultur über 0,22 und über 45 % der stärksten liegt.
- **Einflussgebiet:** sonst, wenn die stärkste Kultur über **0,22** liegt.
- Alles darunter ist Wildnis.
- **Heimatgebiet eines Volks:** Kerngebiet seiner Kultur, in dem sein eigener Einfluss über 0,22 liegt (Annahme). Benachbarte Völker einer Kultur überlappen dort.

Ergebnis (2026-12-16, Version 12 der Heightmap, ohne CORALOR), Anteil am Land: Kern 31,1 %, Einfluss 18,9 %, Misch 1,0 %, Wildnis 48,9 %. Alle 52 Völker haben ein Heimatgebiet.

## Meeresvölker

Sie haben noch kein berechnetes Gebiet und stehen nicht in den Daten, nur als Beschriftung im Schaubild (Länge, Breite):

- **MERMAN** (Farbe 120, 160, 255): Mermaid (−35, 21), Siren (−58, 17; Delphinoid bei −28, −12 ist in Siren aufgegangen), Undine und Cecaelia noch ohne Mittelpunkt; Leviathan (−160, −28) als mystische Wesen (`lore/voelker/merman.md`)

**Freies Land** (bewusst unbesiedelt): Südland, Doppelinsel, Eisschild, Vulkaninsel, Hotspot- und Karibik-Inseln. Es ist nicht als Fläche festgelegt; die Berechnung lässt es leer, weil kein Weg über Land dorthin führt.

## Offen

- O - Meeresvölker: wie sie zu einem Gebiet kommen.
- E - Mittelpunkte in Seen (2026-12-16, T-071): Ein Mittelpunkt im Wasser bleibt ein Fehler; Seevölker rechnen nicht vom See aus, ihr Mittelpunkt liegt am Ufer. Neu gesetzt: Saola (−100 / 12) am Westufer im Regenwald, Axolotl (−111,5 / −31) am Westufer ihres Sees, Viper (48,5 / −8) und Pantherine (55,5 / −3) jeweils am Ufer im Regenwald. Die Serval sind von 66 / −9 nach 62,5 / −13 gezogen, wo mehr feuchtes Grasland liegt; ihr Gebiet bleibt das kleinste. Vergleich alt/neu mit Flächen: `mittelpunkte_vergleich.png`. CORALOR ist vorerst gestrichen; das Schaubild `voelkerkarte.png` zeigt sie noch und stammt aus einem älteren Stand der Küsten im Nordwesten.
- O - Gebirgsvölker (T-162): Das Profil `mountains` wertet nur Klimazonen, Hochgebirge ist aber erst ab 2500 m eine eigene Zone. Die Harpyie (140 / 26) kommt deshalb auf kaum ein Heimatgebiet, Zwerge und Greifen auf wenig. Vorschlag: Eignung zusätzlich aus Höhe oder Relief.
- E - Neue Mittelpunkte statt Meer (2026-12-07, T-071): Gnome (−101,4 / 40,4) bei den Menschen, wo sie nach `humanic.md` ohnehin leben; Husky (−107,2 / 71,8) in der Mitte der Nordinsel, allein und rundum an der Küste; Girtablilu (−117,4 / 27,6) in der Wüste am großen Fluss, nahe Waldrand und See. Jackal liegt seit T-111 wieder an Land.
- E - Brutahk im Südkamm (2026-12-16, T-155): Der Südkamm war im Relief nur Altgebirge um 950 m, die Brutahk lebten dort mild (kältester Monat +1 bis −4 °C). Der Entwickler hat ihn in `lore/relief_absicht.png` als Hochgebirge in vier Massiven gemalt; gewünscht ist für die Riesen ein kältester Monat um −12 °C. Neue Mittelpunkte: Riesen (72 / −46) an der Flanke des mittleren Massivs, des kältesten (2300 m, kältester Monat −12,4 °C; der Gipfel bei 69 / −45 wäre mit −15,9 °C zu kalt), Goliath (44 / −43) auf den westlichen Massiven (Berge, nicht kalt), Ursin bleiben im Wald südlich davon (62 / −49). Ein Tausch mit den Caniden ist verworfen: Wolfkin und Husky leben schon passend kalt (−13 und −14 °C).
- O - Die Fennari leben weit getrennt voneinander (Husky auf den Nordinseln im Westen, Wolfkin, Shepherd und Fennec auf dem Ostkontinent, Kitsune im fernen Osten), halten aber als Caniden zusammen. Wie dieser Zusammenhalt über die Entfernung funktioniert (Kontakt, Handel, Wanderung), ist offen.
