# Materialien und Böden

## 1. Worum es geht

Was eine Siedlung bauen, schmieden und anbauen kann, hängt an dem, was unter ihr liegt. Wer auf altem Vulkanland siedelt, findet Basalt für Mühlsteine, Obsidian für Klingen und einen lockeren, fruchtbaren Boden, aber kaum Zinn. Wer am Rand eines Beckens lebt, hat Ton, Kalk und Salz und vielleicht Kohle, muss Erz aber eintauschen. So entsteht der Unterschied zwischen den Gegenden nicht aus einer Liste von Zufallsfunden, sondern aus der Geschichte des Bodens: Gestein, Lagerstätten und Böden hängen zusammen, und die Pflanzen (`pflanzen.md`) wachsen auf dem, was die Böden hergeben.

Diese Datei ist die Inhaltsliste: welche Gesteinsräume es gibt, welche Gesteine sie liefern, welche Materialien wo entstehen und welche Böden sich daraus und aus dem Klima bilden. Wie daraus die Karten berechnet werden, steht in `welt_konfiguration.md` Abschnitte 8–11. Jede Landzelle des Weltrasters (2160 × 1080) bekommt für jedes Material und jeden Boden einen Wert; das gewählte Spielfeld übernimmt seine Werte aus den umliegenden Zellen (Design-Referenz Abschnitt 4). Einzelne Erzadern oder Bodenflecken liegen nicht auf der Weltkarte, sie setzt die Spielwelt beim Betreten.

Die Listen werden später zu YAML unter `data/nature/`; bis dahin ist diese Datei die Arbeitsgrundlage.

## 2. Gesteinsräume

Ein Gesteinsraum sagt, woher der Untergrund einer Gegend stammt. Er ist kein Gebiet im Spiel, sondern bestimmt nur, welche Gesteine und Lagerstätten dort zusammen auftreten.

| ID | Bedeutung | Typische Landschaft |
|---|---|---|
| `CONTINENTAL_ARC` | Meeresboden taucht unter einen Kontinent | lange, hohe Kette parallel zur Küste mit jungen Vulkanen, Meer auf einer Seite |
| `ISLAND_ARC` | Meeresboden taucht unter Meeresboden | langgestreckte Inseln oder Inselketten mit vulkanischen Rücken |
| `COLLISION` | zwei Kontinente stoßen zusammen | lange, sehr hohe Kette mit Land auf beiden Seiten |
| `OPHIOLITE` | aufgeschobener Meeresboden in einer Kollisionszone | schmale Streifen dunklen, grünlichen Gesteins an den Flanken von `COLLISION` |
| `OLD_OROGEN` | abgetragenes altes Gebirge | lange, aber niedrige und breite Rücken |
| `CRATON` | alter, stabiler Kontinentkern | weites, flaches Land fern aller Gebirge |
| `BASIN` | Sedimentbecken vor Gebirgen und junge Küstenebenen | Tiefland neben Gebirgen, um Binnenmeere, in Senken, flache Küstenebenen an ruhigen Küsten |
| `RIFT` | ein Kontinent reißt auf | langgestreckte Senke oder Seenkette zwischen zwei Rücken |
| `HOTSPOT` | Vulkanland über einer Aufschmelzung im Erdmantel | rundliche, einzeln stehende Erhebung oder Vulkaninsel |
| `ICE_SHEET` | dauerhaft vergletschert | die Eisinsel im hohen Norden |

### 2.1 Zuordnung der Ketten und Inseln

Die Ketten und Inselgruppen stammen aus `welt_konfiguration.md` Abschnitte 3 und 4 (bestätigt 2026-10-24, T-080). Die Welt bekommt so ein zusammenhängendes Bild: Im Westen taucht Meeresboden unter den Kontinent und türmt die Westkordillere mit ihren Vulkanen auf, im Osten stoßen zwei Landmassen zusammen und heben die Zentralkette, die höchste der Welt. Mitten im Ostkontinent wölbt heißer Mantel das Hochplateau auf und reißt südlich davon den Graben auf. Um die Nordbucht des Westkontinents liegt ein uralter, flacher Kontinentkern, abgeschliffen und voller Seen.

| Kette | Lage, Höhe | Gesteinsraum |
|---|---|---|
| Westkordillere | Westküste des Westkontinents, 6400 m | `CONTINENTAL_ARC` |
| Ostbergland | Osten des Westkontinents, 2100 m | `OLD_OROGEN` |
| Nordschild | um die Nordbucht des Westkontinents, 1100 m | `CRATON` (alter Kontinentkern: Bandeisen, Gold, Diamantschlote) |
| Zentralkette | Ost-West durch den Ostkontinent, 8849 m | `COLLISION`, mit `OPHIOLITE` an den Flanken |
| Nordostkamm | nördlich der Zentralkette, 3200 m | `COLLISION` (im Hinterland der Zentralkette mitgehoben, T-123) |
| Südkette NWL | am Mittelmeer des Nordwestlands, 2600 m | `OLD_OROGEN` (alte Naht mitten in der Platte, T-123) |
| Westhügel Nord | Westrand des Nordwestlands, 1300 m | `OLD_OROGEN` |
| Hochplateau | Mitte des Ostkontinents, 2600 m, sehr breit | `HOTSPOT` |
| Grabenschultern und Grabenbruch | Nord-Süd mit Grabenseen | `RIFT` |
| Südanden | Westküste des Ostkontinents im Süden, 4300 m | `CONTINENTAL_ARC` |
| Südkamm | Südküste des Ostkontinents, 3000 m | `OLD_OROGEN` |
| Ostküstenkette | Ostküste des Ostkontinents, 2300 m | `OLD_OROGEN` |
| Inselbogen, Borneo, Neuguinea, Doppelinsel | Inselketten im Osten und Süden | `ISLAND_ARC` |
| Großinsel, Südland-Osten, Arktis-West | Rücken auf Großinsel, Südland und arktischen Inseln | `OLD_OROGEN` |
| Vulkaninsel, Hotspot-Inseln, Mittelozean-Inseln | einzelne Inseln im Meer | `HOTSPOT` |
| Eisschild | Eisinsel im hohen Norden | `ICE_SHEET` über `CRATON` |

**Inselgruppen ohne eigene Kette** (Blobs aus `welt_konfiguration.md` Abschnitt 3):

| Gruppe | Gesteinsraum |
|---|---|
| Karibik-Inselbogen | `ISLAND_ARC` |
| Tropen-Archipel ohne Borneo und Neuguinea: (153, 11), (156, −2), (150, −9), (160, −10), (170, 14), (173, 9) | `ISLAND_ARC` |
| Inselreihe im Nordozean: (158, 46), (162, 49,5), (167, 52), (174, 53), (−171, 54), (−166, 55) | `ISLAND_ARC` |
| Inseln im offenen Meer: (−17, 28), (−13,5, 29,5), (−30, 16), (−27,5, 14), (−48, 32), (−40, 2), (−155, −2) | `HOTSPOT` |
| Westinseln, Polar-Archipel, arktische Inseln Ost, subpolare Inseln, (−88, −51) | `CRATON` (Stücke des Kontinents auf dem Schelf) |

**Aktive und erloschene Bögen (T-123).** Seit die Platten stehen (`lore/platten.yaml`), lässt sich sagen, wo unter einem Bogen heute noch Meeresboden abtaucht. Das ist nur an der Westküste des Westkontinents und an der Südwestküste des Ostkontinents der Fall: Westkordillere und Südanden sind aktive Küstenbögen, über denen Vulkane rauchen und frische Asche fällt. Alle Inselbögen liegen dagegen fern jeder abtauchenden Grenze, auch die Reihe im Nordozean und der Bogen östlich der Zentralkette, an denen der Große Ozean heute schräg vorbeizieht oder sich entfernt. Sie sind erloschen: Gestein und Erze der alten Vulkane sind noch da, Andesit, Tuff und das Kupfer der Porphyre, aber neue Asche kommt nicht mehr hinzu. Der Boden ist darum kein junger Vulkanboden mehr; der alte Basalt ist wie überall sonst zu schwerem Vertisol verwittert. Als aktiv gilt ein Bogen, der bis 600 km hinter einem Graben auf der oberen Platte liegt (`tools/platten.py`, `ARC_REACH_KM`, O - Vorschlag).

**Um die einzelnen Vulkane (T-124).** Auch in einem aktiven Gebiet raucht nicht die ganze Fläche, sondern einzelne Berge. Was frisch aus dem Krater kommt, liegt darum nur um sie herum: Obsidian an den Flanken, Bims weiter verweht, Schwefel an den Dampfspalten und junger Vulkanboden, so weit die Asche fällt. Gezählt werden aktive und ruhende Vulkane (`welt_konfiguration.md` Abschnitt 4, Vulkane). An erloschenen Bergen ist das Glas längst trüb und zerfallen und der Bims abgetragen. Obsidian und Bims brauchen zähe, kieselreiche Schmelze, wie sie an Küstenbögen, am Grabenbruch und am Hotspot unter dem Festland aufsteigt; die flachen Basaltvulkane der Hotspot-Inseln im Meer bilden sie kaum. Und auch dort hat nicht jeder Berg Glas oder Dampfspalten: Die Fundorte sitzen an den Gipfeln, aber nur an einem Teil der Vulkane, und jeder ist unterschiedlich ergiebig. Wo kein Vulkan in der Nähe ist, verwittert auch Hotspot-Basalt zu Vertisol.

**Regeln für den Rest:**

- Erhebungen, die zu keiner Kette gehören (alte Massive aus dem Höhenmodell, etwa der diagonale Rücken im Inneren des Westkontinents), werden ab etwa 1000 m `OLD_OROGEN`: Es sind abgetragene alte Gebirge.
- Eine Insel, die keiner Gruppe zugeordnet ist, wird `HOTSPOT`, wenn sie weit vom Festland liegt (über 500 km), sonst `CRATON`.
- Alles übrige Land, das nicht Becken wird, ist `CRATON`.

## 3. Grundgestein

Jeder Gesteinsraum liefert Gesteinsanteile in Prozent.

| Gesteinsraum | Gesteinsanteile |
|---|---|
| `CRATON` | Granit 30, Gneis 25, Sandstein 15, Kalkstein 10, Quarzit 10, Basalt 5, Tonschiefer 5 (Kalk und Sandstein als dünne Decke auf dem alten Kern) |
| `OLD_OROGEN` | Granit 30, Tonschiefer 20, Gneis 15, Sandstein 15, Quarzit 10, Kalkstein 10 |
| `COLLISION` | Gneis 25, Granit 20, Kalkstein 20, Tonschiefer 15, Marmor 10, Quarzit 10 |
| `OPHIOLITE` | Serpentinit 50, Basalt 35, Kalkstein 15 |
| `CONTINENTAL_ARC` | Andesit 35, Granit 20, Basalt 15, Tuff 15, Sandstein 10, Porphyr 5 |
| `ISLAND_ARC` | Andesit 35, Basalt 30, Tuff 20, Kalkstein 15 |
| `HOTSPOT` | Basalt 70, Tuff 25, Andesit 5 |
| `RIFT` | Basalt 40, Sandstein 20, Tonstein 25, Tuff 15 (Travertin als Vorkommen, Abschnitt 5.1) |
| `BASIN` | Sandstein 30, Kalkstein 25, Tonstein 25, Kreide 10, Gips 10 |
| `ICE_SHEET` | Gneis 50, Granit 50 (Zugänglichkeit 0) |

Klimabedingungen für Gesteine:

- Gips in `BASIN` nur in Köppen-Klassen BW/BS oder angrenzend an Binnenmeere. Sonst wird der Anteil Kalkstein zugeschlagen.
- Kreide in allen `BASIN` (ehemaliges Flachmeer), unabhängig vom heutigen Klima: Das Gestein ist viel älter als das Klima darüber. Kreide ist Voraussetzung für Feuerstein.
- Marmor entsteht zusätzlich in `OLD_OROGEN` dort, wo Kalkstein an Granit grenzt (Kontaktmetamorphose), als schmaler Saum.

## 4. Lesart der Materialtabelle

Spalten: **Entstehung** nennt Gesteinsraum und Bedingung (Köppen-Klassen, Gestein, Wasser). **Verteilung** sagt, ob ein Material flächig, in Flecken, an einzelnen Fundorten, als Seife flussabwärts oder abgeleitet aus einem anderen auftritt (Verfahren in `welt_konfiguration.md` Abschnitt 10). **Seltenheit** ist die Zielklasse (Zielwerte, Design-Referenz Abschnitt 4). **Abhängig von** nennt die Layer, aus denen ein Material abgeleitet wird.

Kategorien: `ROCK`, `ORE`, `FUEL`, `SALT`, `INDUSTRIAL`, `GEMSTONE` (je Unterabschnitt eine).

## 5. Materialtabelle

### 5.1 Gesteine

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `granite` | Granit | CRATON, OLD_OROGEN, COLLISION, CONTINENTAL_ARC | WIDESPREAD | VERY_COMMON | Gestein | Baustein, Mühlsteine |
| `gneiss` | Gneis | CRATON, COLLISION, OLD_OROGEN | WIDESPREAD | COMMON | Gestein | Baustein, Platten |
| `quartzite` | Quarzit | CRATON, OLD_OROGEN | WIDESPREAD | COMMON | Gestein | Baustein, Steinwerkzeuge |
| `basalt` | Basalt | HOTSPOT, RIFT, ISLAND_ARC, OPHIOLITE | WIDESPREAD | COMMON | Gestein | Pflaster, Mühlsteine |
| `andesite` | Andesit | CONTINENTAL_ARC, ISLAND_ARC | WIDESPREAD | MODERATE | Gestein | Baustein |
| `tuff` | Tuff | CONTINENTAL_ARC, ISLAND_ARC, HOTSPOT, RIFT | WIDESPREAD | MODERATE | Gestein | leicht bearbeitbarer Baustein, Zuschlag für wasserfesten Mörtel |
| `porphyry` | Porphyr | CONTINENTAL_ARC, alte Vulkangebiete | CLUSTERED | RARE | Gestein | Prestigestein |
| `obsidian` | Obsidian | an etwa 80 % der aktiven und ruhenden Vulkane an Küstenbogen, Festland-Hotspot und Graben, bis 40 km | LOCALIZED | RARE | – | Klingen (vor dem Metall), Spiegel, Schmuck, Handelsgut |
| `pumice` | Bimsstein | wie Obsidian, an etwa 60 % der Vulkane, bis 80 km | LOCALIZED | RARE | – | Schleifmittel, Leichtbaustoff |
| `limestone` | Kalkstein | BASIN, COLLISION, ISLAND_ARC | WIDESPREAD | VERY_COMMON | Gestein | Baustein, Branntkalk, Mörtel, Zuschlag bei Eisenverhüttung |
| `chalk` | Kreide | BASIN (ehemaliges Flachmeer) | WIDESPREAD | MODERATE | Gestein | weicher Baustein, Kalk |
| `marble` | Marmor | COLLISION, Kontaktsaum Kalk/Granit in OLD_OROGEN | CLUSTERED | MODERATE | `limestone`, `granite` | Prestigebauten, Skulpturen |
| `white_marble` | Reiner weißer Marmor | wie Marmor, beste Stellen | LOCALIZED | VERY_RARE | `marble` | Skulpturen höchster Qualität |
| `sandstone` | Sandstein | BASIN, CRATON-Deckschicht, Wüstenränder | WIDESPREAD | VERY_COMMON | Gestein | Baustein, Schleifsteine |
| `mudstone` | Tonstein | BASIN, RIFT | WIDESPREAD | COMMON | Gestein | Ausgangsmaterial für Ton |
| `slate` | Tonschiefer | OLD_OROGEN, COLLISION | WIDESPREAD | MODERATE | Gestein | Dachschiefer, Schreibtafeln |
| `travertine` | Travertin | RIFT (heiße Quellen), Karst in BASIN | LOCALIZED | RARE | – | Baustein |
| `serpentinite` | Serpentinit | OPHIOLITE | CLUSTERED | RARE | Gestein | Schmuckstein, Quelle für Chrom, Nickel, Platin, Jade, Speckstein |
| `soapstone` | Speckstein (Talk) | innerhalb Serpentinit | DERIVED | RARE | `serpentinite` | Schnitzerei, feuerfeste Gefäße, Gussformen |
| `alabaster` | Alabaster | dichte Gipsvorkommen | DERIVED | RARE | `gypsum` | Schnitzerei, Gefäße |

### 5.2 Erze

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `banded_iron` | Gebändertes Eisenerz | CRATON | CLUSTERED | MODERATE | – | Eisen in großen Mengen, aber anspruchsvoll in der Verhüttung |
| `bog_iron` | Raseneisenerz | Feuchtgebiete und Moore in Cfb, Cfc, Dfb, Dfc, Dwb, Dwc | CLUSTERED | MODERATE | Feuchtgebietsanteil | frühe, einfach zugängliche Eisenquelle |
| `laterite_iron` | Laterit-Eisen | Af, Am, Aw auf flachem Gelände | WIDESPREAD | MODERATE | Boden `laterite` | Eisen, Pigment |
| `magnetite` | Magneteisenerz | Kontaktsaum, wo Granit an Kalkstein grenzt: COLLISION, OLD_OROGEN, CONTINENTAL_ARC | CLUSTERED | MODERATE | `granite`, `limestone` | reiches Eisenerz, magnetisch (Kompassnadel) |
| `hematite` | Roteisenerz (Hämatit) | Gänge und Lager in Kalkstein und Sandstein: BASIN, OLD_OROGEN | CLUSTERED | MODERATE | `limestone`, `sandstone` | reiches Eisenerz, Rötel als rotes Pigment |
| `iron_sand` | Eisensand (Magnetit und Ilmenit) | Seifen an Küsten und in Flüssen unterhalb von Basalt, Andesit und Granit | PLACER | MODERATE | `basalt`, `andesite`, `granite` | Eisen ohne Bergbau, sehr guter Stahl in kleinen Öfen; der Ilmenit-Anteil ist Titanerz für späte Technik |
| `meteoric_iron` | Meteoreisen | einzelne Einschläge, unabhängig vom Gesteinsraum | LOCALIZED | EXTREMELY_RARE | – | gediegenes Eisen lange vor der Verhüttung, kalt gehämmert; Prestige, Sagenstoff |
| `native_copper` | Gediegenes Kupfer | Hohlräume in Basaltdecken: HOTSPOT, RIFT, seltener CRATON | CLUSTERED | RARE | `basalt` | erstes Metall, kalt gehämmert zu Werkzeug und Schmuck, vor jeder Verhüttung |
| `porphyry_copper` | Kupfer (magmatisch) | CONTINENTAL_ARC, ISLAND_ARC | CLUSTERED | MODERATE | – | Kupfer, Bronze |
| `sedimentary_copper` | Kupfer (sedimentär) | RIFT, BASIN | CLUSTERED | MODERATE | – | Kupfer, Bronze |
| `vein_copper` | Kupfer (in Gängen) | COLLISION, OLD_OROGEN | CLUSTERED | RARE | – | Kupfer, Bronze |
| `tin` | Zinn (primär) | COLLISION, OLD_OROGEN, an Granit | LOCALIZED | VERY_RARE | `granite` | Bronze; ein Fundort je Granitgebiet ab 300 000 km² (19 Reviere), Ergiebigkeit nach Größe des Gebiets (Entscheidung 2026-12-06, T-128) |
| `placer_tin` | Zinnseife | flussabwärts von Zinn | PLACER | VERY_RARE | `tin` | Bronze, leichter abbaubar als primäres Zinn |
| `tungsten` | Wolfram | gemeinsam mit Zinn | DERIVED | VERY_RARE | `tin` | späte Metallurgie |
| `bismuth` | Bismut (Wismut) | gemeinsam mit Zinn, Wolfram und Silber, teils gediegen | DERIVED | RARE | `tin`, `silver` | Bismutbronze, wo Zinn knapp ist; leicht schmelzende Legierungen, weißes Pigment, Kosmetik, Heilmittel |
| `gold` | Gold (gediegen, in Gängen) | CONTINENTAL_ARC, CRATON, OLD_OROGEN | LOCALIZED | RARE | – | Schmuck, Währung |
| `placer_gold` | Waschgold | flussabwärts von Gold | PLACER | RARE | `gold` | historisch fast immer die erste Goldquelle |
| `silver` | Silber | CONTINENTAL_ARC, Flanken von COLLISION, überall mit Blei (silberhaltiges Bleierz) | CLUSTERED | MODERATE | `lead` | Schmuck, Währung |
| `native_silver` | Gediegenes Silber | reichste Stellen der Silbergänge, oft mit Kobalt, Nickel und Arsen | DERIVED | VERY_RARE | `silver` | Silber ohne Verhüttung, Schmuck, Währung |
| `lead` | Blei | CONTINENTAL_ARC, COLLISION-Flanken, in Kalkstein (auch Kalkstein-Becken und Kraton) | CLUSTERED | MODERATE | `limestone` | Rohre, Gewichte, Glasur |
| `zinc` | Zink | wie Blei | DERIVED | MODERATE | `lead` | Messing |
| `mercury` | Quecksilber (Zinnober) | Vulkan- und Thermalgebiete: CONTINENTAL_ARC, RIFT, HOTSPOT | LOCALIZED | VERY_RARE | – | Goldgewinnung, rotes Pigment, giftig |
| `chromium` | Chrom | in Serpentinit | DERIVED | RARE | `serpentinite` | späte Metallurgie |
| `nickel` | Nickel | Serpentinit, Laterit über Serpentinit | DERIVED | RARE | `serpentinite` | Legierungen |
| `platinum` | Platin (gediegen) | Seifen flussabwärts von Serpentinit | PLACER | EXTREMELY_RARE | `serpentinite` | Prestigemetall |
| `manganese` | Mangan | BASIN, Laterit | CLUSTERED | MODERATE | – | Stahlveredelung, schwarzes Pigment |
| `cobalt` | Kobalt | Kupfergebiete, RIFT | DERIVED | RARE | `sedimentary_copper`, `porphyry_copper` | blaues Glas und Keramik |
| `antimony` | Antimon | COLLISION, CONTINENTAL_ARC | LOCALIZED | RARE | – | Legierungen, Kosmetik |
| `arsenic` | Arsen | mit Kupfer, Gold, Silber | DERIVED | RARE | `porphyry_copper`, `gold` | Arsenbronze, Gift |
| `bauxite` | Bauxit | CRATON und OLD_OROGEN in Af, Am, Aw, flach | WIDESPREAD | MODERATE | Boden `laterite` | Aluminium (sehr späte Technologie), Alaun |

### 5.3 Brennstoffe

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `coal` | Steinkohle | BASIN, Vorland von OLD_OROGEN | CLUSTERED | MODERATE | – | Brennstoff, Verhüttung |
| `lignite` | Braunkohle | BASIN, jünger und flacher | CLUSTERED | MODERATE | – | Brennstoff |
| `peat` | Torf | Moore in Cfb, Cfc, Dfb, Dfc, Dwc, ET | WIDESPREAD | MODERATE | Feuchtgebietsanteil | Brennstoff, wo Holz fehlt |
| `bitumen` | Bitumen / Erdöl (Austritte) | BASIN, besonders Vorlandbecken | LOCALIZED | RARE | – | Abdichtung, Kleber, Lampenöl |
| `oil_shale` | Ölschiefer | BASIN | CLUSTERED | RARE | – | Brennstoff (später) |

### 5.4 Salze und Evaporite

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `rock_salt` | Steinsalz | alle BASIN (Salzlager älter als das Klima, Solequellen), Salzpfannen (Boden `saline`) | CLUSTERED | MODERATE | – | Konservierung, Handel |
| `sea_salt` | Meersalz | flache Küsten außer in kalten Klimaten (D·c, D·d, E) | WIDESPREAD (Küstensaum) | MODERATE | – | Konservierung |
| `gypsum` | Gips | BASIN in BW/BS, Salzseen | CLUSTERED | MODERATE | Gestein | Putz, Mörtel |
| `natron` | Natron (Soda) | Salzseen und Salzpfannen (Boden `saline`) in Wüsten und in RIFT | LOCALIZED | RARE | – | Glas, Seife, Konservierung |
| `saltpeter` | Salpeter | sehr trockene Wüsten (BWh, BWk), Höhlen in Kalkstein | LOCALIZED | RARE | – | Dünger, später Schießpulver |
| `potash` | Kalisalz | tiefere Salzlager in BASIN | DERIVED | RARE | `rock_salt` | Dünger |
| `borax` | Borax | Salzseen in BWh, BWk, RIFT | LOCALIZED | VERY_RARE | `natron` | Flussmittel beim Löten, Glasur |

### 5.5 Industrieminerale

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `clay` | Ton und Lehm | Tiefland, Flussauen, Tonstein | WIDESPREAD | VERY_COMMON | `mudstone`, Flüsse | Keramik, Ziegel, Lehmbau |
| `kaolin` | Kaolin | Granit in Af, Am, Aw, Cfa, Cwa | CLUSTERED | RARE | `granite` | Porzellan |
| `quartz_sand` | Quarzsand | Küsten, Wüsten (BW), Flussbetten | WIDESPREAD | COMMON | – | Glas, Formsand |
| `flint` | Feuerstein | in Kreide | DERIVED | MODERATE | `chalk` | Steinwerkzeuge, Feuerschlagen |
| `chert` | Hornstein | in Kalkstein | DERIVED | MODERATE | `limestone` | Steinwerkzeuge |
| `graphite` | Graphit | OLD_OROGEN, COLLISION (metamorph) | LOCALIZED | RARE | – | Schreibstifte, Schmelztiegel |
| `mica` | Glimmer | Granit (Pegmatitgänge) | CLUSTERED | MODERATE | `granite` | Fensterscheiben, Isolierung |
| `sulfur` | Schwefel | an etwa 70 % der aktiven und ruhenden Vulkane (Fumarolen, heiße Quellen), bis 20 km | LOCALIZED | VERY_RARE | – | Medizin, Ausräuchern, Bleichen, Fässer schwefeln, Färberei, später Schießpulver |
| `sedimentary_sulfur` | Schwefel aus Gips | Gips in den Becken (Trockenklima, Endseen), wo er im Untergrund zu Schwefel umgesetzt wird | LOCALIZED | RARE | `gypsum` | wie Schwefel; die größeren Vorräte |
| `ochre` | Ocker und Erdfarben | Laterit, eisenreiche Böden | WIDESPREAD | COMMON | Boden `laterite`, `tropical_red_earth` | Pigmente |
| `emery` | Schmirgel (Korund) | Marmor in COLLISION | LOCALIZED | RARE | `marble` | Schleifmittel |
| `whetstone` | Wetzschiefer | Tonschiefer, Quarzit | DERIVED | MODERATE | `slate`, `quartzite` | Schleifen von Klingen |

### 5.6 Edel- und Schmucksteine

| ID | Name | Entstehung | Verteilung | Seltenheit | Abhängig von | Nutzung |
|---|---|---|---|---|---|---|
| `garnet` | Granat | metamorphe Gesteine: Gneis, Tonschiefer | CLUSTERED | MODERATE | `gneiss` | Schmuck, Schleifmittel |
| `agate` | Achat, Jaspis, Chalcedon | Hohlräume in Basalt | CLUSTERED | MODERATE | `basalt` | Schmuck, Siegel |
| `rock_crystal` | Bergkristall | Granitgebirge, Gänge | LOCALIZED | MODERATE | `granite` | Schmuck, Linsen |
| `topaz` | Topas | Pegmatit in Granit | LOCALIZED | RARE | `granite` | Schmuck |
| `tourmaline` | Turmalin | Pegmatit in Granit | LOCALIZED | RARE | `granite` | Schmuck |
| `malachite` | Malachit | Oxidationszone über Kupfer | DERIVED | RARE | `porphyry_copper`, `sedimentary_copper` | grünes Pigment, Schmuck, Kupfererz |
| `azurite` | Azurit | Oxidationszone über Kupfer | DERIVED | RARE | `porphyry_copper`, `sedimentary_copper` | blaues Pigment |
| `turquoise` | Türkis | über Kupfer in BWh, BWk, BSh, BSk | DERIVED | RARE | `porphyry_copper` | Schmuck |
| `opal` | Opal | Sedimentbecken in BW/BS | LOCALIZED | VERY_RARE | – | Schmuck |
| `jade` | Jade (Nephrit, Jadeit) | Serpentinit (in dieser Welt nur an Kollisionszonen) | DERIVED | VERY_RARE | `serpentinite` | Werkzeuge, Schmuck, Ritualobjekte |
| `emerald` | Smaragd | Granitgänge in Tonschiefer | LOCALIZED | VERY_RARE | `granite`, `slate` | Schmuck |
| `ruby` | Rubin | Marmor in COLLISION, Seifen | LOCALIZED + PLACER | VERY_RARE | `marble` | Schmuck |
| `sapphire` | Saphir | Marmor in COLLISION, Basalt-Seifen | LOCALIZED + PLACER | VERY_RARE | `marble`, `basalt` | Schmuck |
| `lapis_lazuli` | Lapislazuli | Marmor mit Granitkontakt | LOCALIZED | EXTREMELY_RARE | `marble`, `granite` | Schmuck, Ultramarin-Pigment |
| `diamond` | Diamant | alte, hoch gelegene Kratonkerne wie der Nordschild (Kimberlitschlote), Seifen | LOCALIZED + PLACER | EXTREMELY_RARE | – | Schmuck, Schneidwerkzeuge |
| `amber` | Bernstein | küstennahe BASIN in Cf- und Df-Klimaten (anstelle ehemaliger Nadelwälder) | LOCALIZED | RARE | – | Schmuck, Handel |

## 6. Böden

### 6.1 Bodentypen

Fruchtbarkeit von 1 (sehr arm) bis 5 (sehr fruchtbar). pH ist für die Pflanzenkarten wichtig.

| ID | Name | Fruchtbarkeit | pH | Eigenschaften |
|---|---|---|---|---|
| `laterite` | Laterit / Ferralsol | 1 | sauer | rot, eisen- und aluminiumreich, ausgewaschen |
| `tropical_red_earth` | Tropische Roterde | 2 | sauer bis neutral | rot, mäßig |
| `vertisol` | Vertisol | 3 | neutral bis basisch | tonreich, quillt und reißt |
| `desert` | Wüstenrohboden | 1 | basisch | kaum Humus, steinig |
| `sand` | Sandboden / Dünen | 1 | variabel | durchlässig, trocken |
| `calcrete` | Kalkkrustenboden | 2 | basisch | harte Kalkschicht im Boden |
| `saline` | Salzboden | 1 | basisch | Salzkrusten, nur salztolerante Pflanzen |
| `chestnut` | Kastanienerde | 3 | neutral bis basisch | trockene Steppe |
| `black_earth` | Schwarzerde | 5 | neutral | tief, humusreich |
| `terra_rossa` | Terra rossa | 3 | neutral bis basisch | rot, flachgründig, auf Kalk |
| `rendzina` | Rendzina | 2 | basisch | flachgründig, auf Kalk |
| `brown_earth` | Braunerde | 4 | schwach sauer | gemäßigte Wälder, gut ackerbaufähig |
| `red_yellow` | Rotgelber Subtropenboden | 2 | sauer | feuchte Subtropen |
| `podzol` | Podsol | 1 | stark sauer | sandig, ausgewaschen, Nadelwald |
| `gley` | Gley | 2 | variabel | durch Grundwasser vernässt |
| `bog` | Moor | 1 | stark sauer | Torf, nass |
| `permafrost` | Permafrostboden | 1 | sauer | dauerhaft gefroren |
| `alluvial` | Auenboden | 5 | neutral | Flussablagerungen |
| `volcanic` | Vulkanboden / Andosol | 5 | schwach sauer | sehr fruchtbar, locker |
| `loess` | Lössboden | 5 | neutral bis basisch | windabgelagert, tief |
| `bare_rock` | Rohboden / Fels | 0 | variabel | steile Hänge, Hochgebirge |
| `ice` | Eis | 0 | – | kein Boden |

### 6.2 Zonale Zuordnung (Grundwert)

| Köppen | Hauptboden | Nebenboden |
|---|---|---|
| Af, Am | `laterite` | `tropical_red_earth` |
| Aw, As | `tropical_red_earth` | `vertisol`, `laterite` |
| BWh | `desert` | `sand`, `calcrete` |
| BWk | `desert` | `sand`, `saline` |
| BSh | `chestnut` | `calcrete`, `tropical_red_earth`, `sand` |
| BSk | `chestnut` | `black_earth` am feuchteren Rand |
| Csa, Csb, Csc | `brown_earth` | `terra_rossa` auf Kalk |
| Cwa | `red_yellow` | `tropical_red_earth` |
| Cwb, Cwc | `brown_earth` | `red_yellow` |
| Cfa | `brown_earth`, wo dauerhaft feucht `red_yellow` | `red_yellow` |
| Cfb | `brown_earth` | `podzol` auf Sand, `gley` |
| Cfc | `podzol` | `gley`, `bog` |
| Dfa | `black_earth`, wo dauerhaft feucht `brown_earth` | `brown_earth` |
| Dsa, Dsb, Dwa, Dwb | `brown_earth` | `black_earth` im Übergang zu BSk |
| Dfb | `brown_earth` | `podzol` |
| Dsc, Dwc, Dfc | `podzol` | `bog`, `gley` |
| Dsd, Dwd, Dfd | `podzol` | `permafrost` |
| ET | `permafrost` | `bare_rock`, `bog` |
| EF | `ice` | – |

Schwarzerde (Waldsteppe): Pixel der Zonen BSk, Dfa, Dfb, Dwa, Dwb, Cfa, Cfb innerhalb eines Übergangsstreifens zwischen BSk und den feuchteren D- und Cf-Zonen erhalten `black_earth` als Hauptboden.

### 6.3 Überschreibungen in fester Reihenfolge

Spätere Regeln überschreiben frühere. Jede Regel setzt Anteile, nicht zwingend den ganzen Pixel.

1. **Gestein:** Kalkstein oder Marmor dominant → in Cs `terra_rossa`, sonst `rendzina`. Basalt dominant → `vertisol`; Basalt, Andesit oder Tuff dominant bis 60 km um aktive und ruhende Vulkane → `volcanic` darüber, zum Krater hin stärker. Sandstein dominant in feuchten Zonen → Anteil `podzol` erhöhen.
2. **Windablagerungen:** Sandmeere in BWh → `sand`. Löss windabwärts großer Wüsten (BW) und am Rand ehemals vergletscherter Gebiete (Übergang ET/Dfc zu Dfb/BSk) → `loess`; braucht die Windrichtung (T-039), bis dahin entfällt die Löss-Regel.
3. **Gewässer:** Flussauen entlang ganzjähriger Flüsse (Breite abhängig vom Abfluss, bei großen Flüssen bis 100 km) → `alluvial`. Feuchtgebietsanteil → `gley` bzw. in kühlen Zonen `bog`. Enden von Trockenflüssen im Landesinneren und abflusslose Senken in BW/BS → `saline`. Entlang von Trockenflüssen → `sand` bzw. Kiesanteil.
4. **Küste:** flache Küsten in BW/BS → Anteil `saline`; Sandküsten → `sand`.
5. **Hangneigung:** über einem Schwellwert → `bare_rock`, unabhängig vom Klima; im Hochgebirge zusätzlich ein fester Anteil.
6. **Eis:** Eisschild-Maske und EF → `ice`.

## 7. Offen

- E - Ostküstenkette bleibt `OLD_OROGEN` (2026-10-24). Die Mengen der Erze hängen nicht daran (Kalibrierung auf die Seltenheitsklasse), nur ihre Lage.
- O - Zielklassen der einzelnen Materialien sind ein erster Stand und werden nach den ersten Läufen abgestimmt.
- TODO: Löss braucht die Windrichtung (T-039).
