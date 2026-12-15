# Pflanzen

## 1. Worum es geht

Was eine Gegend hergibt, entscheidet, was ihre Bewohner erfinden. Wo am Fluss Papyrus wächst, schreibt man auf Papyrus; wo es keinen gibt, auf Birkenrinde, Palmblättern oder Ton. Wo Flachs gedeiht, entsteht Leinen, in der Steppe dagegen Kleidung aus Wolle und Leder. Die Pflanzen sind deshalb keine Kulisse, sondern die Grundlage der Rezepte (Design-Referenz Abschnitt 9): Jede Landzelle außer Eis soll Pflanzen tragen, und Völker und Kulturen bauen auf dem auf, was dort wächst.

Eine Pflanze wächst, wo Klima, Boden und Wasser zu ihr passen. Klima kommt aus den Köppen-Klassen, Boden aus `materialien_und_boeden.md` (mit Fruchtbarkeit und pH), Wasser aus Bodenfeuchte, Flüssen und Küste. Wie daraus je Zelle eine Eignung berechnet wird, steht in `welt_konfiguration.md` Abschnitte 11 und 12. Die Liste steht als YAML in `data/nature/plants.yaml` (T-079); diese Datei bleibt die Arbeitsgrundlage, Änderungen werden in beide übernommen.

## 2. Angaben je Pflanze

| Feld | Bedeutung |
|---|---|
| `id` | eindeutige ID |
| `name` | Anzeigename |
| `wuchsform` | `TREE`, `SHRUB`, `DWARF_SHRUB`, `PERENNIAL`, `GRASS`, `CEREAL`, `TUBER`, `LEGUME`, `CLIMBER`, `PALM`, `SUCCULENT`, `MOSS`, `LICHEN`, `AQUATIC`, `ALGA` |
| `klima` | Map Köppen-Code → Gewicht (Kernzone 1,0, Randzone 0,5) |
| `boden` | bevorzugt, toleriert, ausgeschlossen (Boden-IDs) |
| `ph` | Min und Max (`STRONGLY_ACIDIC`, `ACIDIC`, `NEUTRAL`, `ALKALINE`) |
| `wasser` | Liste aus Abschnitt 3 |
| `hoehe` | optional Min und Max in Metern |
| `salztolerant` | true oder false |
| `nutzung` | Liste aus Abschnitt 4 |
| `linie` | optional, siehe Abschnitt 5 |
| `fiktiv` | true für erfundene Pflanzen (Abschnitt 7) |

Die Tabellen in Abschnitt 6 enthalten die Kernangaben; Detailfelder wie pH oder Höhenbereich werden daraus abgeleitet. Wo eine Angabe unsicher ist, wird sie mit TODO markiert statt geraten.

Freitext in der Spalte **Standort** wird beim Überführen in YAML auf messbare Größen abgebildet (O - Vorschlag):

| Angabe | wird zu |
|---|---|
| fruchtbar, nährstoffreich | Boden mit Fruchtbarkeit ab 4 bevorzugt |
| arm | Boden mit Fruchtbarkeit 1–2 toleriert |
| sandig, Kalk, Fels, Moor | bevorzugter Boden (`sand`, `rendzina`/`terra_rossa`, `bare_rock`, `bog`) |
| sauer, basisch | pH-Bereich |
| Hang, gut drainiert | Mindest-Hangneigung bzw. kein `gley`/`bog` |
| Gebirge, Hochland | Höhenbereich |
| frostfrei | kältester Monat über 0 °C (`temperature_coldest_month`) |
| bevorzugt Inseln | Bonus auf kleinen Landflächen |
| Schatten, Unterholz | TODO: braucht das Konkurrenzmodell (`welt_konfiguration.md` Abschnitt 12) |
| Pionier auf Brandflächen | TODO: Brände gibt es in den Weltdaten nicht |
| Küstenwüste mit Nebel | TODO: Nebel gibt es in den Weltdaten nicht; bis dahin `COAST` in BWh |
| Brackwasser | `TIDAL` an Flussmündungen |

## 3. Wasserkategorien

Wie die Kategorien je Zelle bestimmt werden, steht in `welt_konfiguration.md` Abschnitt 11.

| Kategorie | Bedeutung |
|---|---|
| `DRY` | kein Grundwasser, nur Niederschlag |
| `FRESH` | normale Bodenfeuchte |
| `MOIST` | dauerhaft feucht, hohe Niederschläge |
| `WET` | Sumpf, Moor, Feuchtgebietsanteil hoch |
| `RIVERBANK` | entlang ganzjähriger Flüsse und Seen |
| `OASIS` | Grundwasser in Trockengebieten, entlang von Trockenflüssen |
| `COAST` | Küstensaum |
| `TIDAL` | Gezeitenzone an flachen Küsten |
| `STANDING_WATER` | in Seen und Teichen |

## 4. Nutzungscodes

| Code | Bedeutung |
|---|---|
| `FOOD` | Nahrung (inkl. Zucker, Getränke) |
| `FODDER` | Futter für Tiere |
| `FIBER` | Faser (Seile, Stoffe, Matten, Füllung) |
| `PAPER` | Papier oder Schreibmaterial |
| `WOOD` | Holz, Bau- und Werkholz |
| `FUEL` | Brennmaterial |
| `OIL` | Öl oder Fett |
| `RESIN` | Harz, Latex, Wachs, Lack, Gummi, Gerbstoff |
| `SPICE` | Gewürz oder Aroma |
| `DYE` | Farbstoff |
| `STIMULANT` | Stimulans oder Rauschmittel |
| `MEDICINE` | Heilmittel |
| `POISON` | Gift |
| `INDUSTRIAL` | Industriell (z. B. Soda aus Pflanzenasche) |

## 5. Heimat und Linien

Damit der Handel zwischen den Teilen der Welt lohnt, wächst eine Pflanze nicht überall, wo das Klima passt, sondern nur in ihrer Heimat. Die Welt ist dafür in sieben Regionen geteilt: Westkontinent Nord und Süd, das Nordwestland, Ostkontinent Nord, Mitte und Süd sowie Südland mit den Ostinseln (`lore/regionen.yaml`, Karte `lore/regionen.png`). Wer im Westen Tee trinken will, muss ihn aus dem Norden des Ostens holen, und wer im Osten Mais anbauen möchte, braucht erst jemanden, der die Körner über das Meer bringt. Einmal eingeführt, lässt sich eine Kulturpflanze auch in der Fremde anbauen; die Karte zeigt nur, wo sie von Natur aus wächst. Wie die Regionen zu ihren Pflanzen kommen, folgt dem Klima und den Völkern: Der Süden des Westens mit seinen Feuchtgebieten trägt den Auenreis der Urodak, der Osten in der Mitte die Gift- und Rauschpflanzen, mit denen Nagalith und Hyrax umgehen, und die unbewohnten Ostinseln die Gewürze, die nur über das Meer zu erreichen sind. Die Zuordnung je Pflanze steht in `data/nature/plants.yaml` (`homeland`).

Eine kleine Grundflora wächst überall (`worldwide: true`): Schilf, Binsen, Rohrkolben, Weide, Birke, Brennnessel, Moose, Flechten, Tang und andere, die niemand handelt, weil jeder sie hat.

Auf getrennten Landmassen bringen gleiche Klimate ähnliche Pflanzenformen hervor, die aus ganz verschiedenen Familien stammen. Ein Säulenkaktus auf dem einen Kontinent und eine Kandelaber-Wolfsmilch auf dem anderen sehen fast gleich aus, sind aber nicht verwandt, und die Wolfsmilch führt giftigen Milchsaft. Wer von einer Region in die andere reist, findet also Vertrautes, das sich anders verhält. Pflanzen mit `linie: true` bekommen deshalb je Region eine eigene Variante, z. B. `eiche_west_nord` und `eiche_ost_sued`. Die Varianten unterscheiden sich leicht (essbar oder giftig, Holzqualität, Farbe) und können eigene Namen bekommen. Linien sind heute Säulenkaktus, Akazie (der Dornbaum von Savanne und Steppe), Eiche und Kiefer: Holz gibt es so in jeder Region, nur nicht überall vom selben Baum.

## 6. Pflanzenliste

### 6.1 Tropischer Regenwald (Af, Am)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `banana` | Banane / Kochbanane | PERENNIAL | Af, Am | FRESH bis MOIST, fruchtbar | FOOD, FIBER |
| `taro` | Taro | TUBER | Af, Am, Cfa | WET, RIVERBANK | FOOD |
| `yam` | Yams | TUBER | Af, Am, Aw | FRESH | FOOD, MEDICINE |
| `cassava` | Maniok | TUBER | Am, Aw | FRESH, auch arme Böden (Laterit) | FOOD, POISON (roh giftig) |
| `breadfruit` | Brotfruchtbaum | TREE | Af, Am | MOIST | FOOD, WOOD, FIBER (Bast) |
| `coconut_palm` | Kokospalme | PALM | Af, Am, Aw | COAST, sandig, salztolerant | FOOD, OIL, FIBER, WOOD |
| `sago_palm` | Sagopalme | PALM | Af | WET | FOOD |
| `oil_palm` | Ölpalme | PALM | Af, Am | MOIST | OIL |
| `cacao` | Kakao | TREE | Af | MOIST, Schatten | FOOD, STIMULANT |
| `pepper` | Pfeffer | CLIMBER | Af, Am | MOIST | SPICE |
| `clove` | Gewürznelke | TREE | Af | MOIST, Vulkanboden bevorzugt | SPICE, MEDICINE |
| `nutmeg` | Muskatnuss | TREE | Af | MOIST, Vulkanboden, bevorzugt Inseln | SPICE |
| `cinnamon` | Zimt | TREE | Af, Am | MOIST | SPICE |
| `cardamom` | Kardamom | PERENNIAL | Af, Am | MOIST, Schatten, Hang | SPICE |
| `ginger` | Ingwer | PERENNIAL | Af, Am, Aw | FRESH | SPICE, MEDICINE |
| `turmeric` | Kurkuma | PERENNIAL | Am, Aw | FRESH | SPICE, DYE, MEDICINE |
| `vanilla` | Vanille | CLIMBER | Af | MOIST, Schatten | SPICE |
| `sugarcane` | Zuckerrohr | GRASS | Af, Am, Aw, Cwa | MOIST oder RIVERBANK | FOOD |
| `rubber_tree` | Kautschukbaum | TREE | Af | MOIST | RESIN |
| `kapok` | Kapokbaum | TREE | Af, Am, Aw | FRESH | FIBER (Füllung), OIL |
| `abaca` | Abaka (Faserbanane) | PERENNIAL | Af | MOIST, Vulkanboden | FIBER |
| `rattan` | Rattan | PALM | Af | MOIST, Unterholz | FIBER, WOOD (Möbel) |
| `bamboo` | Bambus | GRASS | Af, Am, Cfa, Cwa | MOIST | WOOD, FIBER, PAPER, FOOD (Sprossen) |
| `teak` | Teak | TREE | Am, Aw | FRESH, gut drainiert | WOOD |
| `mahogany` | Mahagoni | TREE | Af, Am | MOIST | WOOD |
| `ebony` | Ebenholz | TREE | Af, Am | MOIST | WOOD |
| `durian` | Durian | TREE | Af | MOIST | FOOD |
| `mangosteen` | Mangostan | TREE | Af | MOIST | FOOD |
| `jackfruit` | Jackfrucht | TREE | Af, Am | MOIST | FOOD, WOOD |
| `pineapple` | Ananas | PERENNIAL | Am, Aw | sandig, sauer toleriert | FOOD, FIBER |
| `papaya` | Papaya | TREE | Af, Am, Aw | FRESH | FOOD, MEDICINE |
| `kola_nut` | Kolanuss | TREE | Af | MOIST | STIMULANT |
| `guarana` | Guaraná | CLIMBER | Af | MOIST | STIMULANT |
| `betel` | Betelnusspalme und Betelpfeffer | PALM | Af, Am | MOIST | STIMULANT |
| `kava` | Kava | SHRUB | Af | MOIST, bevorzugt Inseln | STIMULANT, MEDICINE |
| `raffia_palm` | Raffiapalme | PALM | Af, Am | WET, RIVERBANK | FIBER |
| `annatto` | Annatto (Orleansstrauch) | SHRUB | Am, Aw | FRESH | DYE, SPICE |
| `arrow_poison_vine` | Pfeilgiftliane (Strychnos-Typ) | CLIMBER | Af, Am | MOIST | POISON, MEDICINE |

### 6.2 Savanne (Aw, As)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `sorghum` | Sorghum | CEREAL | Aw, As, BSh | DRY toleriert | FOOD, FODDER |
| `pearl_millet` | Perlhirse | CEREAL | Aw, BSh | sandig, DRY | FOOD |
| `finger_millet` | Fingerhirse | CEREAL | Aw, Cwb | FRESH | FOOD |
| `floodplain_rice` | Auenreis | CEREAL | Aw | RIVERBANK, Überschwemmungsflächen | FOOD |
| `cotton` | Baumwolle | SHRUB | Aw, Cfa, BSh (nur OASIS/RIVERBANK) | gut drainiert | FIBER, OIL |
| `kenaf` | Kenaf | PERENNIAL | Aw | FRESH | FIBER, PAPER |
| `baobab` | Baobab | TREE | Aw, BSh | DRY, speichert Wasser im Stamm | FOOD, FIBER (Bast), MEDICINE |
| `gum_acacia` | Gummi-Akazie (`linie: true`) | TREE | Aw, BSh, BWh (OASIS) | DRY | RESIN (Gummi), FODDER, WOOD |
| `shea` | Sheabutterbaum | TREE | Aw | FRESH | OIL |
| `peanut` | Erdnuss | LEGUME | Aw, Cfa | sandig | FOOD, OIL |
| `cowpea` | Augenbohne | LEGUME | Aw, BSh | DRY | FOOD, FODDER |
| `sesame` | Sesam | PERENNIAL | Aw, Cwa, BSh | FRESH, warm | OIL, FOOD |
| `castor` | Rizinus | SHRUB | Aw, BSh | DRY toleriert | OIL, POISON, MEDICINE |
| `tamarind` | Tamarinde | TREE | Aw | FRESH | FOOD, SPICE |
| `palmyra_palm` | Palmyrapalme | PALM | Aw, As | DRY toleriert | FOOD, PAPER (Palmblattmanuskripte), FIBER |
| `cashew` | Cashew | TREE | Aw | sandig, arm | FOOD, OIL |
| `mango` | Mango | TREE | Aw, Am | FRESH | FOOD, WOOD |
| `indigo` | Indigostrauch | SHRUB | Aw, Cwa | FRESH | DYE (blau) |
| `sisal` | Sisal | SUCCULENT | As, BSh | DRY | FIBER |
| `maize` | Mais | CEREAL | Aw, Cfa, Cwa, Dfa, BSh (nur RIVERBANK) | fruchtbar | FOOD, FODDER |
| `elephant_grass` | Elefantengras | GRASS | Aw, Am | FRESH | FODDER, WOOD (Dach) |

### 6.3 Heiße Trockengebiete (BWh, BSh)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `date_palm` | Dattelpalme | PALM | BWh, BSh | nur OASIS, salztolerant | FOOD, FIBER, WOOD |
| `agave` | Agave | SUCCULENT | BSh, BWh, Csa | DRY | FIBER, FOOD (Saft), STIMULANT (vergoren) |
| `prickly_pear` | Opuntie (Feigenkaktus) | SUCCULENT | BSh, BWh, Csa | DRY | FOOD, FODDER; Wirt der Cochenille-Laus → DYE (rot) |
| `columnar_cactus` | Säulenkaktus / Kandelaber-Euphorbie (`linie: true`) | SUCCULENT | BWh, BSh | DRY | FOOD oder POISON je nach Linie |
| `jojoba` | Jojoba | SHRUB | BWh, BSh | DRY | RESIN (Wachs), OIL |
| `creosote_bush` | Kreosotbusch | SHRUB | BWh | DRY | MEDICINE |
| `frankincense` | Weihrauchbaum | TREE | BWh, BSh | DRY, Fels, Kalk | RESIN, MEDICINE |
| `myrrh` | Myrrhe | SHRUB | BWh, BSh | DRY | RESIN, MEDICINE |
| `esparto` | Halfagras / Esparto | GRASS | BSh, BSk, Csa | DRY, Kalk | FIBER, PAPER |
| `henna` | Hennastrauch | SHRUB | BWh, BSh, Aw | DRY bis OASIS | DYE |
| `mesquite` | Mesquite | TREE | BSh, BWh | tiefe Wurzeln, OASIS | FOOD (Hülsen), WOOD, FODDER |
| `aloe` | Aloe | SUCCULENT | BSh, BWh, Aw | DRY | MEDICINE |
| `tamarisk` | Tamariske | SHRUB | BWh, BSh, BWk | OASIS, salztolerant | WOOD, FUEL, FODDER |
| `barley` | Gerste | CEREAL | BSh, BSk, Cs, Dfb, Cwb | DRY toleriert, salztolerant | FOOD, FODDER, STIMULANT (Bier) |
| `chickpea` | Kichererbse | LEGUME | Csa, BSh | DRY toleriert | FOOD |
| `oleander` | Oleander | SHRUB | Cs, BSh | OASIS, Trockenflüsse | POISON |
| `welwitschia` | Welwitschia | SUCCULENT | BWh (Küstenwüste mit Nebel) | COAST, DRY | – (Kuriosität) |

### 6.4 Kalte Trockengebiete (BWk, BSk)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `hemp` | Hanf | PERENNIAL | BSk, Dfa, Dfb, Cfa, Cs | fruchtbar | FIBER, PAPER, OIL, STIMULANT, MEDICINE |
| `kendyr` | Kendyr (Apocynum) | PERENNIAL | BSk, BWk | RIVERBANK, salztolerant | FIBER, MEDICINE |
| `feather_grass` | Federgras | GRASS | BSk | Schwarzerde, Kastanienerde | FODDER |
| `wormwood` | Wermut / Beifuß | DWARF_SHRUB | BSk, BWk | DRY | MEDICINE, SPICE, STIMULANT |
| `saxaul` | Saxaul | SHRUB | BWk | sandig, salztolerant | FUEL, WOOD |
| `ephedra` | Meerträubel (Ephedra) | SHRUB | BWk, BSk, ET (Gebirge) | DRY | MEDICINE, STIMULANT |
| `sea_buckthorn` | Sanddorn | SHRUB | BSk, Dfb, Gebirge | sandig | FOOD, MEDICINE |
| `wild_apple` | Wildapfel | TREE | BSk (Gebirgsränder), Dfa | FRESH | FOOD |
| `pistachio` | Pistazie | TREE | BSk, Csa | DRY | FOOD, RESIN (Harz) |
| `almond` | Mandel | TREE | BSk, Cs | DRY toleriert | FOOD, OIL |
| `alfalfa` | Luzerne | LEGUME | BSk, Cs, Dfa | FRESH | FODDER |
| `rhubarb` | Medizinalrhabarber | PERENNIAL | BSk (Gebirge), Dwb | FRESH | MEDICINE |
| `wheat` | Weizen | CEREAL | BSk, Cs, Cfb, Dfa | Schwarzerde, Löss bevorzugt | FOOD |
| `saffron` | Safran | TUBER | BSk, Csa | DRY, gut drainiert | SPICE, DYE, MEDICINE |
| `melon` | Zuckermelone | CLIMBER | BSk, BSh | RIVERBANK oder OASIS | FOOD |

### 6.5 Mediterran (Csa, Csb, Csc)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `olive` | Ölbaum | TREE | Csa, Csb | DRY, Kalk | OIL, FOOD, WOOD |
| `grapevine` | Weinrebe | CLIMBER | Csa, Csb, Cfa, Cfb (warm) | Terra rossa, Hang | FOOD, STIMULANT |
| `fig` | Feige | TREE | Csa, BSh | DRY toleriert | FOOD |
| `pomegranate` | Granatapfel | SHRUB | Csa, BSk | DRY toleriert | FOOD, DYE |
| `carob` | Johannisbrotbaum | TREE | Csa | Kalk | FOOD, FODDER |
| `cork_oak` | Korkeiche | TREE | Csa, Csb | sauer, sandig | WOOD, Kork |
| `bay_laurel` | Lorbeer | TREE | Csa, Cfa | FRESH | SPICE |
| `rosemary_thyme` | Rosmarin / Thymian | DWARF_SHRUB | Csa, Csb | Kalk, Fels | SPICE, MEDICINE |
| `lavender` | Lavendel | DWARF_SHRUB | Csa, Csb | Kalk | MEDICINE, OIL (ätherisch) |
| `flax` | Flachs (Lein) | PERENNIAL | Cs, Cfb, Dfb | FRESH, fruchtbar | FIBER, PAPER, OIL |
| `dwarf_fan_palm` | Zwergpalme | PALM | Csa | DRY | FIBER |
| `lentil` | Linse | LEGUME | Cs, BSk | DRY toleriert | FOOD |
| `cypress` | Zypresse | TREE | Csa, Csb | DRY toleriert | WOOD |
| `stone_pine` | Pinie | TREE | Csa | sandig | FOOD, WOOD, RESIN |
| `caper` | Kaper | SHRUB | Csa, BSh | Fels | SPICE |
| `mastic` | Mastixstrauch | SHRUB | Csa | DRY | RESIN |
| `madder` | Krapp | PERENNIAL | Cs, Cfb, BSk | FRESH | DYE (rot) |
| `kermes_oak` | Kermeseiche | SHRUB | Csa | DRY | DYE (rot, über Schildlaus) |

### 6.6 Feuchte und wintertrockene Subtropen (Cfa, Cwa, Cwb)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `rice` | Reis | CEREAL | Cwa, Cfa, Am, Aw | WET oder RIVERBANK, Auenboden | FOOD, PAPER (Stroh), STIMULANT (Reiswein) |
| `tea` | Teestrauch | SHRUB | Cfa, Cwa, Cwb | sauer, Hang | STIMULANT, MEDICINE |
| `white_mulberry` | Weißer Maulbeerbaum | TREE | Cfa, Cwa, Csa, Dfa | FRESH | FODDER (Seidenraupe → F), FOOD |
| `paper_mulberry` | Papiermaulbeere (Kozo) | SHRUB | Cfa, Cwa, Af, Am | FRESH | PAPER, FIBER (Rindenbaststoff) |
| `mitsumata` | Mitsumata | SHRUB | Cfa, Cwb | Schatten | PAPER |
| `ramie` | Ramie | PERENNIAL | Cfa, Cwa | MOIST | FIBER |
| `jute` | Jute | PERENNIAL | Cwa, Am | RIVERBANK, Überschwemmungsflächen | FIBER |
| `citrus` | Zitrusfrüchte | TREE | Cfa, Cwa, Csa | frostfrei | FOOD, MEDICINE |
| `peach_apricot` | Pfirsich / Aprikose | TREE | Cfa, Cwa, Dfa, BSk | FRESH | FOOD |
| `lychee` | Litschi | TREE | Cwa | FRESH | FOOD |
| `soybean` | Sojabohne | LEGUME | Cfa, Cwa, Dfa, Dwa | FRESH | FOOD, OIL |
| `camphor_tree` | Kampferbaum | TREE | Cfa | MOIST | MEDICINE, RESIN, WOOD |
| `lacquer_tree` | Lackbaum | TREE | Cfa, Cwa, Dwa | FRESH | RESIN (Lack), POISON |
| `tung_tree` | Tungbaum | TREE | Cfa, Cwa | FRESH | OIL (Firnis, Holzschutz) |
| `ginkgo` | Ginkgo | TREE | Cfa, Dfa | FRESH | FOOD, MEDICINE |
| `kudzu` | Kudzu | CLIMBER | Cfa | FRESH | FIBER, FOOD, MEDICINE |
| `sweet_potato` | Süßkartoffel | TUBER | Cfa, Cwa, Aw, Am | sandig | FOOD |
| `tobacco` | Tabak | PERENNIAL | Cfa, Cwa, Aw | fruchtbar | STIMULANT, POISON |
| `bald_cypress` | Sumpfzypresse | TREE | Cfa | WET | WOOD |
| `pecan` | Pekannuss | TREE | Cfa, Dfa | RIVERBANK, Auenboden | FOOD, WOOD |
| `paperbark` | Papierrindenbaum (Melaleuca) | TREE | Cfa, Aw, Am | WET, RIVERBANK | PAPER (Rindenbögen), MEDICINE, OIL |
| `eucalyptus` | Eukalyptus | TREE | Cfa, Cfb, Aw, BSh | arm, DRY toleriert | WOOD, MEDICINE, OIL |

### 6.7 Ozeanisch gemäßigt (Cfb, Cfc)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `oak` | Eiche (`linie: true`) | TREE | Cfb, Cfa, Dfa, Dfb, Cs | Braunerde | WOOD, FODDER (Eicheln), RESIN (Gerbstoff) |
| `beech` | Buche | TREE | Cfb, Dfb | Kalk, Braunerde | WOOD, FODDER |
| `ash` | Esche | TREE | Cfb, Dfb | FRESH | WOOD (Werkzeugstiele, Speere) |
| `elm` | Ulme | TREE | Cfb, Dfa | FRESH | WOOD, FIBER (Bast) |
| `yew` | Eibe | TREE | Cfb, Csb | Kalk | WOOD (Bögen), POISON, MEDICINE |
| `hazel` | Hasel | SHRUB | Cfb, Dfb | FRESH | FOOD, WOOD (Flechtwerk) |
| `nettle` | Brennnessel | PERENNIAL | Cfb, Dfb, Cfa | Auenboden, nährstoffreich | FIBER, FOOD, DYE, MEDICINE |
| `woad` | Färberwaid | PERENNIAL | Cfb, Dfb | FRESH | DYE (blau) |
| `weld` | Färberwau | PERENNIAL | Cfb, Cs | Kalk | DYE (gelb) |
| `oats` | Hafer | CEREAL | Cfb, Dfb | sauer toleriert | FOOD, FODDER |
| `rye` | Roggen | CEREAL | Cfb, Dfb, Dfc (Rand) | sandig, sauer | FOOD |
| `cabbage_turnip` | Kohl / Rübe | PERENNIAL | Cfb, Dfb | FRESH | FOOD, FODDER |
| `pea_field_bean` | Erbse / Ackerbohne | LEGUME | Cfb, Dfb, Cs | FRESH | FOOD, FODDER |
| `apple_pear` | Apfel / Birne | TREE | Cfb, Dfb, Dfa | FRESH | FOOD |
| `hops` | Hopfen | CLIMBER | Cfb, Dfb | RIVERBANK | MEDICINE, STIMULANT (Bier) |
| `heather` | Heidekraut | DWARF_SHRUB | Cfb, Cfc | Podsol, sauer | FODDER, DYE, FUEL |
| `gorse` | Ginster / Stechginster | SHRUB | Cfb, Csb | sauer, sandig | DYE (gelb), FODDER, FUEL |
| `foxglove` | Fingerhut | PERENNIAL | Cfb | sauer | MEDICINE, POISON |
| `giant_arborvitae` | Riesenlebensbaum | TREE | Cfb, Dfb (küstennah) | MOIST | WOOD, FIBER (Rinde) |
| `fiber_lily` | Faserlilie (Phormium-Typ) | PERENNIAL | Cfb, Cfc | MOIST bis WET | FIBER |

### 6.8 Kontinental gemäßigt (Dfa, Dfb, Dwa, Dwb, Dsa, Dsb)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `pine` | Kiefer (`linie: true`) | TREE | Dfb, Dfc, Cfb, Csa | sandig, Podsol | WOOD, RESIN (Harz, Teer, Pech) |
| `spruce` | Fichte | TREE | Dfb, Dfc, Dwb | sauer | WOOD, RESIN |
| `birch` | Birke | TREE | Dfb, Dfc, Cfb, Dwb | sauer, Pionierpflanze | PAPER (Rinde), WOOD, FOOD (Saft), RESIN (Birkenteer) |
| `linden` | Linde | TREE | Dfb, Cfb, Dfa | Braunerde | FIBER (Bast), WOOD (Schnitzholz), MEDICINE |
| `sugar_maple` | Zuckerahorn | TREE | Dfa, Dfb | FRESH | FOOD (Sirup), WOOD |
| `walnut` | Walnuss | TREE | Dfa, Cfb, Csa, BSk (Gebirge) | fruchtbar | FOOD, OIL, DYE, WOOD |
| `buckwheat` | Buchweizen | PERENNIAL | Dfb, Dwb | arm, sauer | FOOD |
| `proso_millet` | Rispenhirse | CEREAL | Dfa, Dwa, BSk | DRY toleriert | FOOD |
| `sunflower` | Sonnenblume | PERENNIAL | Dfa, BSk, Cfa | Schwarzerde | OIL, FOOD |
| `blueberry_lingonberry` | Heidel- und Preiselbeere | DWARF_SHRUB | Dfb, Dfc | Podsol | FOOD, DYE |
| `wild_rice` | Wildreis | GRASS | Dfb, Dfa | STANDING_WATER, RIVERBANK | FOOD |
| `ginseng` | Ginseng | PERENNIAL | Dwa, Dwb | Schatten | MEDICINE |
| `black_alder` | Schwarzerle | TREE | Dfb, Cfb | WET, RIVERBANK | WOOD (wasserfest) |

### 6.9 Subarktisch (Dfc, Dfd, Dwc, Dwd, Dsc, Dsd)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `larch` | Lärche | TREE | Dfc, Dfd, Dwc, Dwd | Permafrost toleriert | WOOD |
| `fir` | Tanne | TREE | Dfc, Dfb | sauer | WOOD, RESIN |
| `dwarf_birch` | Zwergbirke | SHRUB | Dfc, ET | sauer | FUEL |
| `willow` | Weide | SHRUB | Dfc, Dfb, Cfb, ET (Zwergweide) | RIVERBANK | FIBER (Flechtruten), MEDICINE (Rinde) |
| `cloudberry` | Moltebeere | PERENNIAL | Dfc, ET | Moor | FOOD |
| `crowberry` | Krähenbeere | DWARF_SHRUB | Dfc, ET | sauer | FOOD |
| `fireweed` | Schmalblättriges Weidenröschen | PERENNIAL | Dfc, Dfb | Pionier auf Brandflächen | FOOD, MEDICINE, FIBER (Samenwolle) |
| `peat_moss` | Torfmoos | MOSS | Dfc, Dfb, Cfb, Cfc | WET, Moor | MEDICINE (Wundverband), Isolierung, Torfbildung |
| `reindeer_lichen` | Rentierflechte | LICHEN | Dfc, ET | DRY bis FRESH | FODDER, FOOD (Notnahrung) |

### 6.10 Tundra und Hochgebirge (ET)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `cottongrass` | Wollgras | GRASS | ET, Dfc | WET, Moor | FIBER (Füllung, Dochte) |
| `cushion_plants` | Polsterpflanzen | PERENNIAL | ET | Fels | Isolierung |
| `saxifrage` | Steinbrech | PERENNIAL | ET | Fels | MEDICINE |
| `mountain_avens` | Silberwurz | DWARF_SHRUB | ET | Kalk | FODDER |
| `roseroot` | Rosenwurz (Rhodiola) | PERENNIAL | ET, Dfc | Fels | MEDICINE |
| `moss_lichen` | Moosflechte | LICHEN | ET, Dfc | sauer | FOOD, MEDICINE |
| `edelweiss` | Edelweiß | PERENNIAL | ET (Hochgebirge) | Kalk | MEDICINE |

### 6.11 Tropisches und subtropisches Hochland (Cwb, Cwc, Hanglagen in Af/Am)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `potato` | Kartoffel | TUBER | Cwb, Cwc, Cfb, Dfb | kühl, sauer toleriert | FOOD, POISON (grüne Teile) |
| `oca` | Oca | TUBER | Cwb, Cwc | FRESH | FOOD |
| `ulluco` | Ulluco | TUBER | Cwb, Cwc | FRESH | FOOD |
| `mashua` | Mashua | TUBER | Cwb, Cwc | FRESH | FOOD, MEDICINE |
| `quinoa` | Quinoa | CEREAL | Cwb, Cwc, BSk (Hochland) | salztolerant | FOOD |
| `amaranth` | Amarant | CEREAL | Cwb, Cwa, BSh | FRESH | FOOD, DYE |
| `coca` | Koka | SHRUB | Cwb, Am (Hang) | Hang | STIMULANT, MEDICINE |
| `cinchona` | Chinarindenbaum | TREE | Cwb, Am (Hang) | MOIST | MEDICINE (Fiebermittel) |
| `coffee` | Kaffee | SHRUB | Cwb, Am (Hang) | Vulkanboden, Schatten | STIMULANT |
| `teff` | Teff | CEREAL | Cwb | Vertisol toleriert | FOOD |
| `ensete` | Ensete (Falsche Banane) | PERENNIAL | Cwb | FRESH | FOOD, FIBER |
| `khat` | Kath | SHRUB | Cwb | FRESH | STIMULANT |
| `daphne` | Seidelbast (Lokta) | SHRUB | Cwb, Dsb, Dwb (Gebirge) | Hang, Schatten | PAPER |
| `giant_nettle` | Riesennessel | PERENNIAL | Cwb, Dwb | MOIST | FIBER |
| `rhododendron` | Rhododendron | SHRUB | Cwb, Cfb, Dwb | sauer | POISON (giftiger Honig) |

### 6.12 Feuchtgebiete und Ufer (azonal)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `papyrus` | Papyrus | GRASS | Aw, Af, BWh, BSh | WET, RIVERBANK, warm | PAPER, FIBER, WOOD (Boote) |
| `reed` | Schilfrohr | GRASS | alle außer EF und ET | RIVERBANK, WET | WOOD (Dach), FIBER, PAPER |
| `cattail` | Rohrkolben | PERENNIAL | A, C, D | WET | FOOD (Wurzel), FIBER (Matten, Füllung) |
| `rush` | Binse / Totora | PERENNIAL | A, C, D, Hochland | RIVERBANK | FIBER (Matten, Boote) |
| `lotus` | Lotus | AQUATIC | Af, Am, Aw, Cfa, Cwa | STANDING_WATER | FOOD, MEDICINE |
| `water_chestnut` | Wassernuss | AQUATIC | Cfa, Cfb, Dfa | STANDING_WATER | FOOD |
| `mangrove` | Mangrove | TREE | Af, Am, Aw | TIDAL, salztolerant | WOOD, RESIN (Gerbstoff), FODDER |
| `nipa_palm` | Nipapalme | PALM | Af, Am | Brackwasser, TIDAL | FIBER (Dach), FOOD (Zucker) |
| `poplar` | Pappel / Wüstenpappel | TREE | BSk, BWk, Dfa, Cs | RIVERBANK, OASIS | WOOD |

### 6.13 Salzböden und Küste (azonal)

| ID | Name | Wuchsform | Klima | Standort | Nutzung |
|---|---|---|---|---|---|
| `glasswort` | Queller | PERENNIAL | Küsten in B, C, D | Salzboden, TIDAL | FOOD, INDUSTRIAL (Asche liefert Soda für Glas und Seife) |
| `saltwort` | Salzkraut (Salsola) | PERENNIAL | BWk, BSk, BWh | Salzboden | FODDER, INDUSTRIAL (Soda) |
| `marram_grass` | Strandhafer | GRASS | Cfb, Dfb (Küste) | COAST, Dünen | FIBER, Dünenbefestigung |
| `kelp` | Seetang | ALGA | kühle Küsten (C, D) | COAST | FOOD, Dünger, INDUSTRIAL (Soda, Jod) |

### 6.14 Trockenflüsse und Oasen

Keine eigenen Pflanzen, sondern eine Standortkombination. Entlang episodischer Flüsse und an Oasen in BW/BS erhalten folgende Pflanzen einen Bonus: `date_palm`, `tamarisk`, `gum_acacia`, `mesquite`, `poplar`, `oleander`, `henna`, `melon`, `cotton`, `barley`.

### 6.15 Ergänzungen: Gewürze und Grundnahrung

Die Auswertung je Volk zeigte zwei Lücken. In den gemäßigten Zonen gab es kaum Gewürze, weil die Liste ihre Würze fast nur aus den Tropen und dem Mittelmeerraum holte; Humanic, Ruminan, Urodak und die Völker des kalten Nordens kochten ohne. Und im Süden des Westens fehlte Grundnahrung für die Urodak, die dort in feuchten, gemäßigten Wäldern leben, ebenso für die Brutahk mit ihrem großen Hunger. Jede Region bekommt deshalb ein eigenes Würzprofil, sodass Chili, Senf, Knoblauch und Koriander zu Handelsgütern werden, während Minze und Wacholder als wilde Würze überall wachsen. Die Hyrax brauchen kein neues Getreide: Sie leben zur Hälfte aus ihren Fruchthainen und aus Insekten, ihnen fehlten Obstbäume für die Oasen. Für die Brutahk reicht es, Hirse, Buchweizen, Hasel und Sorghum auch in Ost-Süd wachsen zu lassen.

| ID | Name | Wuchsform | Klima | Standort | Nutzung | Heimat |
|---|---|---|---|---|---|---|
| `chili` | Chili / Paprika | PERENNIAL | Cfa, Cwa, Aw, BSh | FRESH | SPICE, MEDICINE, FOOD | West-Nord |
| `sage` | Salbei | DWARF_SHRUB | Csa, Csb, Cfa | Kalk, DRY toleriert | SPICE, MEDICINE | West-Nord |
| `watercress` | Brunnenkresse | PERENNIAL | Cfa, Cfb, Cwa, Dfb | RIVERBANK, STANDING_WATER | SPICE, FOOD, MEDICINE | West-Süd |
| `pepper_tree` | Pfefferbaum | TREE | BSh, Csa, Cwa | DRY toleriert | SPICE, WOOD, RESIN | West-Süd |
| `mustard` | Senf | PERENNIAL | Cfb, Dfb, Csa, BSk | FRESH | SPICE, OIL, MEDICINE | Nordwest |
| `caraway` | Kümmel | PERENNIAL | Dfb, Dfc, Cfb | FRESH | SPICE, MEDICINE | Nordwest |
| `mountain_pepper` | Bergpfeffer | SHRUB | Cfa, Cwa, Dfa | FRESH, Hang | SPICE, MEDICINE | Ost-Nord |
| `garlic` | Knoblauch | TUBER | BSk, Dfa, Csa, Cfa | DRY toleriert | SPICE, FOOD, MEDICINE | Ost-Nord |
| `onion_leek` | Zwiebel / Lauch | TUBER | BSk, Dfa, Dfb, Cfa, Csa | FRESH | FOOD, SPICE | Ost-Süd |
| `coriander` | Koriander | PERENNIAL | Csa, BSk, Cfa, Cwa | FRESH | SPICE, MEDICINE | Ost-Süd |
| `mint` | Minze | PERENNIAL | alle C und D | RIVERBANK, MOIST | SPICE, MEDICINE | weltweit |
| `juniper` | Wacholder | SHRUB | Dfb, Dfc, BSk, Cfb, ET | DRY bis FRESH | SPICE, MEDICINE, WOOD | weltweit |
| `arrowhead` | Pfeilkraut (Sumpfknolle) | TUBER | Cfa, Cfb, Cwa, Dfb | WET, RIVERBANK | FOOD, FODDER | West-Süd |
| `jerusalem_artichoke` | Topinambur | TUBER | Cfa, Cfb, Dfa, Dfb | FRESH, arm toleriert | FOOD, FODDER | West-Süd |
| `sweet_chestnut` | Esskastanie | TREE | Cfa, Cfb, Csa | sauer, FRESH | FOOD, WOOD, RESIN | West-Süd |
| `pumpkin` | Kürbis | CLIMBER | Cfa, Cwa, Dfa, Aw | FRESH, fruchtbar | FOOD, OIL | West-Nord |
| `jujube` | Brustbeere (Jujube) | TREE | BSh, BWh (OASIS), Cwa, Csa | DRY, OASIS | FOOD, MEDICINE, WOOD | Ost-Mitte, Ost-Süd |
| `sycamore_fig` | Maulbeerfeige | TREE | BWh, BSh, Aw | OASIS, RIVERBANK | FOOD, WOOD | Ost-Mitte |

## 7. Fiktive, plausible Ergänzungen (optional)

Diese Pflanzen existieren auf der Erde nicht, treiben aber reale Eigenschaften weiter. Sie sind mit `fiktiv: true` markiert und können einzeln aktiviert werden.

| ID | Name | Wuchsform | Klima | Standort | Nutzung | Reale Grundlage |
|---|---|---|---|---|---|---|
| `silica_grass` | Kieselgras | GRASS | BSh, BWh | DRY | FIBER (extrem haltbare Seile) | Schachtelhalme lagern Kieselsäure ein |
| `felt_cushion` | Filzpolster | PERENNIAL | ET | Fels | FIBER (filzartige Matten), Isolierung | Polsterpflanzen, Wollgras |
| `sheetbark_tree` | Bogenrindenbaum | TREE | Cfb, Dfb | FRESH | PAPER (großformatige Rindenbögen) | Birke, Papierrindenbaum |
| `frostsugar_shrub` | Frostzuckerstrauch | SHRUB | Dfc, ET | DRY bis FRESH | FOOD (süßer Saft mit Frostschutz) | Frostschutzzucker in Pflanzen, Ahornsaft |
| `plate_latex_tree` | Plattenlatexbaum | TREE | Af | MOIST | RESIN, PAPER (Latex härtet zu Platten aus) | Kautschukbaum |

## 8. Offen

- O - Abweichende Eigenschaften und Namen der Linien-Varianten (Abschnitt 5).
- O - Welche fiktiven Pflanzen aktiv sind (Abschnitt 7).
- O - Englische Anzeigenamen in `data/lang/en.yaml` sind Platzhalter.
- O - Abbildung der Standort-Angaben (Abschnitt 2) bestätigen; die Umsetzung mit Ergänzungen (Wasser ohne Angabe = FRESH und MOIST, Kalk, Gebirge ab 1000 m) steht im Kopf von `data/nature/plants.yaml`.
- O - Die Liste ist noch nicht bestätigt (T-050); Tiere folgen in `Fauna.md`.
