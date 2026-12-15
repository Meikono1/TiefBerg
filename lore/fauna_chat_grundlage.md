# Tiefberg – Grundlage für die Fauna-Ausarbeitung im Chat

Stand 2026-11-09. Zusammengefasst aus: `lore/Fauna.md`, Design-Referenz (`defines/ZivilisationArchitektur Design Referenz.md`), `lore/voelker/*.md`, `data/peoples/cultures.yaml`, `lore/welt_konfiguration.md`, `lore/klima/Klima-und-Handel.md`, `lore/pflanzen.md`, `lore/materialien_und_boeden.md`, `lore/Magiesystem.md`.

Diese Datei ist Kontext für ein Gespräch, kein Teil des Spiels. Ergebnis des Gesprächs soll eine überarbeitete `lore/Fauna.md` sein.

---

## 0. Anweisungen an dich (den Chat-Assistenten)

Du hilfst mir, die Tierwelt meines Spiels auszuarbeiten: welche prähistorischen Tiere es gibt, wo sie leben, was sie liefern und wie sie sich zu den Völkern verhalten. Ich bin Solo-Entwickler (Java-Hintergrund, programmiere in C#/Godot). Grundlagen nicht erklären.

**Arbeitsweise**

- Gespräch statt Diktat. Was ich sage, nicht ungeprüft übernehmen: Widersprüche, Lücken und Folgen ansprechen, Alternativen vorschlagen, auch widersprechen. Bei Punkten mit Gewicht erst austauschen, dann schreiben.
- Real belegte Merkmale eines Vorbilds haben Vorrang vor Erfindungen. Wenn du etwas weiterspinnst, sag, was real ist und was erfunden.
- Antworte auf Deutsch. Tiernamen sind Arbeitsnamen und Spieltexte, daher **Englisch**; Beschreibungen auf Deutsch.
- **Keine Fremdnamen:** keine Namen anderer Spiele, Filme, Firmen oder Produkte als Vorbild oder Vergleich. Beschreiben, was übernommen wird, nicht woher. Reale Tiergattungen als biologisches Vorbild sind erlaubt.
- Nichts erfinden, was ich als offen markiert habe, ohne es als Vorschlag zu kennzeichnen.

**Status-Präfixe** (wie in allen Projektdokumenten):

- `E -` entschieden.
- `O -` offen, nicht erfinden.
- `O - Vorschlag:` Vorschlag, darf übernommen werden, gilt als Annahme.

**Schreibstil für Lore-Texte** (wenn wir Fließtext für die Fauna schreiben):

- Fließtext statt Faktenliste: zusammenhängende Absätze, die zeigen, wie etwas zusammenhängt und warum. Erzählt von außen, als blicke man von oben auf eine Landschaft.
- Tabellen und Listen, wo sie helfen (Steckbriefe, Werte, Kataloge).
- Lore beschreibt, wie ein Tier funktioniert, nicht welche Zahlen herauskommen sollen. „Herden wandern mit dem Regen“ gehört hinein, „etwa 5 % der Fläche“ nicht. Solche **Zielwerte** sind Wunschergebnisse der Simulation und gehören als `O - Vorschlag` in die Design-Referenz, nicht in die Lore.
- Offene Punkte (`O -`) am Ende eines Abschnitts sammeln, nicht den Text zerhacken.

---

## 1. Das Spiel in Kürze

- 2D-Zivilisationssimulator mit RPG-Elementen, Textadventure mit GUI. Der Spieler ist eine gottartige Seele, die in Personen einer lebendigen Welt eintritt, über Generationen Charaktere aufbaut und eine Siedlung bis zum Königreich führt.
- Setting: grob Mittelalter um das Jahr 1000, aber Technologie ist offen (Eisen, Kupfer, Schwarzpulver ab Start möglich, wenn Voraussetzungen da sind).
- Rund 70 intelligente Spezies in 16 Kulturgruppen, fast alle mit tierischem Vorbild (Anthro-Völker). **Die Fauna besteht aus prähistorischen Tieren** als Gegenstück dazu.
- Die Welt wird rund 1000 Jahre vorsimuliert, bevor das Spiel beginnt (Städte, Reiche, Geschichten).
- Szenario 1: Ein Mensch (HUMANIC, Westkontinent) wird von einem Gott in den **Osten** geschickt und gründet dort mit Kobolden eine Siedlung. Die Expedition kennt westliche Tiere und trifft im Osten auf Unbekanntes.
- Späteres Szenario: geboren bei den Naga, gefangen bei den Hyrax.
- Götter spielen mit der Welt; sie wollen spannende Geschichten, ohne den Planeten zu zerstören.

---

## 2. Spielregeln, die Tiere direkt betreffen

**Daten und Technik**

- E - Tiere sind Daten in YAML, keine Klasse pro Tier. Modding soll möglich sein (bis hin zu Tieren mit Entwicklungsstufen, die durch die Welt ziehen).
- E - Kein Inhalt ist im Code fest verdrahtet; Verbreitung wird beim Weltstart aus den Daten berechnet.

**Level und Kampf**

- E - Alles hat ein Level von 0 bis 30 (30 = gottgleich): Personen, Kreaturen, Gegenstände, Zauber, Städte.
- E - Probe: W20 + Level + Modifikatoren ≥ Schwierigkeitsgrad. Voller Level-Bonus: Ein Drache Stufe 15 überrennt Bauern Stufe 1.
- E - Das Level ist die Verbindung zur mystischen Welt. Eine Waffe einer Person Stufe 1 kann einem Wesen Stufe 30 nichts anhaben.
- E - Kampf in Runden zu 6 Sekunden auf einem Quadratraster.
- E - Relevante Kreaturen werden auch außerhalb des Spielerfokus und in der Vorsimulation einzeln simuliert, abhängig vom Level (ab einem Schwellwert). Eine Liste legt fest, welche Kreatur auf welchem Level liegt. O - Schwellwert offen.
- E - Mystische Wesen (Drachen, Leviathan) sind benannte Individuen mit Namen und Geschichte, **keine Fauna**.

**Wirtschaft**

- E - Alles wird aus dem hergestellt, was existiert. Nichts entsteht aus dem Nichts.
- E - Technologie sind Rezepte mit Voraussetzungen, kein fester Baum. Rezepte ergeben sich aus dem, was natürlich vorkommt (wo Papyrus wächst, entsteht Papyrus).
- E - Spinnen braucht Fasern: Wolle, Baumwolle oder Fell. **Tierische Fasern liefert die prähistorische Fauna.**
- E - Eine Liste der Pflanzen und Tiere stattet die ganze Welt aus: Keine Klima- oder Vegetationszone bleibt ohne Leben, und jede Ressource hat eine Quelle, die irgendwo lebt.
- E - Bedürfnisse treiben NPCs: Eigenes Interesse entsteht aus Bedürfnis, Material und Wissen (Kälte + Wolle vorhanden → Spinnerei).
- E - Grundbedürfnisse müssen nicht überall aus heimischen Quellen kommen (Ersatz: Kleidung aus Tierhäuten; oder Handel).
- E - Das Spiel startet nicht im Kapitalismus. Währung ergibt sich aus Umständen, z. B. Zähne oder Schuppen der Nagaji bei den Startkobolden.
- O - Regeln, damit Bestände nicht zusammenbrechen (Nachwachsen, Mindestbestände, Wanderung). Gilt für Pflanzen und Tiere.

**Magie**

- E - Magie kostet KCAL. Große Wesen haben mehr Reserve, aber höheren Grundumsatz. Nahrung ist Magieressource. Grundumsatz Mensch 2.500–3.000 KCAL/Tag, Drachen bis 12.000.
- E - Traditionen: Arkan (Kosmos), Göttlich, Natur (aus der **Flora**, Druidenmagie), Elemente (Titanen, darunter die Leviathan), Traum (Feywelt), Fel (die Drachen; Drachen gehören zu den Fey).
- E - Körpermagie: Eine Rasse kann selbst die Herkunft ihrer Magie sein (angeboren, kostet KCAL).
- E - Zauber verlangen Materialien (Kräuter für Heilung, Kohle für Feuer …). Tierische Zutaten sind damit möglich (z. B. Gift des Venomclaw für Alchemie).
- Ein Cantrip-Beispiel „Klaue“ (Glied wird zur Klaue) ist für Tierspezies gedacht.

**Zeit und Jahreszeiten**

- E - Kalender: 60 s, 60 min, **20 Stunden pro Tag, 23 Tage pro Monat, 12 Monate = 276 Tage pro Jahr**.
- Saisonale Ereignisse (Brutzeit, Mauser, Wanderung, Laichzug) müssen in diesen Kalender passen. O - Brutzeiten sind noch nicht festgelegt.
- Eine Partie kann 500 Jahre und länger dauern. Drachen werden rund 200 Jahre alt.

---

## 3. Die Welt

**Geografie** (Koordinaten: Länge, Breite in Grad; West = negativ)

- **Westkontinent** (etwa −145° bis −55°): von hohem Norden bis Südspitze bei −50°. Westküste mit hoher Kette (Westkordillere, 6400 m, junge Vulkane), im Osten ein niedriges Altgebirge (Ostbergland), im Norden ein alter flacher Kontinentkern um eine große Nordbucht mit Großen Seen. Mitte tropisch mit Regenwald, Westen trocken, Südwesten eine Halbinsel mit Binnensee.
- **Nordwestland** (etwa 0° bis 40° O, 20° bis 70° N): **eigene Landmasse**, nicht mit dem Ostkontinent verbunden; eigenes Mittelmeer, Südkette (2600 m), Westhügel. Heimat von FEYLIN und FENNARI.
- **Ostkontinent** (etwa 30° bis 150° O): größte Landmasse. Die **Zentralkette** läuft Ost-West hindurch (bis 8849 m, Kollisionsgebirge, Draconik-Gebiet). Dazu: ein Binnenmeer, ein breites Hochplateau in der Mitte (2600 m, Vulkanland), ein Grabenbruch mit Grabenseen (Nord-Süd), Südanden an der Westküste im Süden (4300 m), ein Südkamm an der Südküste (3000 m), eine Ostküstenkette. Regenwald im Westen um den Golfkopf (Nagalith), Savanne und Steppe südlich davon (Kataru, Hyrax), ein Salzsee, ein von Hand gelegter Strom vom Regenwald durch die Wüste in die Südbucht.
- **Inseln**: Großinsel vor dem Ostkontinent (Inselriesen/-zwerge möglich), Inselbogen im Nordosten (vulkanisch, Kitsune), Tropen-Archipel im Südosten (zwei große, gebirgige Tropeninseln, viele kleine), **Südland** (eigene Region mit Ostinseln, unbewohnt), Doppelinsel im Südwesten des Pazifik-Analogs, Hotspot-Inseln, Mittelozean-Inseln, Karibik-Inselbogen am Westkontinent, Polar-Archipel im Norden des Westkontinents, arktische Inseln im Osten, subpolare Inseln im Süden, eine große vergletscherte **Eisinsel** im hohen Norden, eine Vulkaninsel.
- **Freies Land** (bewusst unbesiedelt, kein Volk): Südland, Doppelinsel, Eisschild, Vulkaninsel, Hotspot- und Karibik-Inseln. Ideal für Endemiten, Inselzwerge, Inselriesen und ein Reliktgebiet.
- Zwischen den Kontinenten liegt offenes Meer. Eine **Gebirgsbrücke im Nordosten** verbindet Landteile; der Landhandel Ost–West läuft dort über Pässe. Am **Isthmus** liegt Land (Kanal später).
- E - Polareis im Norden (Meereis ab ~70° N, ganzjährig ab ~80° N); im Süden nur Wintereis ab ~70° S.

**Sieben Regionen** (vom Entwickler gezeichnet, gelten bisher für Pflanzen):

| ID | Lage |
| --- | --- |
| `west_north` | Westkontinent Nord |
| `west_south` | Westkontinent Süd |
| `northwest` | Nordwestland |
| `east_north` | Ostkontinent Nord |
| `east_center` | Ostkontinent Mitte |
| `east_south` | Ostkontinent Süd |
| `southeast` | Südland mit den Ostinseln |

Pflanzen wachsen nur in ihrer Heimatregion, damit Handel lohnt. Nur eine kleine Grundflora wächst weltweit. Verwandte Formen gibt es als **Linien** mit eigener Variante je Region (z. B. Eiche West Nord ≠ Eiche Ost Süd: leicht anders, vielleicht giftig). Ähnliche Klimate bringen auf getrennten Landmassen ähnliche Formen aus verschiedenen Familien hervor (Konvergenz). Für Tiere ist das bisher nur als „West- und Ostform“ angedacht (Abschnitt 6).

**Klimazonen** (Spieldaten, aus Köppen-Klassen vereinfacht):

Tropischer Regenwald, Savanne, Heiße Wüste, Kalte Wüste, Steppe, Mittelmeerklima, Subtropisch feucht, Gemäßigter Wald, Kontinental, Taiga, Tundra, Eis, Hochgebirge (ab 2500 m). Meer: Tropisches Meer, Riff/Flachmeer, Gemäßigtes Meer, Kaltes Meer, Packeis, Binnengewässer.

- Landanteil nach Köppen: BSh 23 %, BWh 16 %, Aw 10 %, Cwa 8 %, Cfa 7 %, Dfb 7 %, As 4 %, Csa 4 %, BSk 3 %, Dfc 3 %, Cfb 3 %, ET 3 %.
- **Rund 40 % des Landes sind trocken** (Wüste, Steppe). Ein Drittel hat eine starke Regenzeit (Monsun).
- Regenwald: Mitte des Westkontinents, Westen des Ostkontinents am Golfkopf, Inseln im Südosten.
- Trockenzonen: Süden des Ostkontinents, Westkap-Halbinsel, Westen des Westkontinents. Dort Siedlung nur an Flüssen.
- Flüsse: nur Hauptflüsse auf der Karte (Fluss, großer Fluss, Strom) plus **Trockenflüsse**, die nur in der Regenzeit Wasser führen (Oasen, Sturzfluten).
- Wind: in mittleren Breiten überwiegend nach Osten; Monsun bringt in der Kornkammer Hunger oder Flut.

**Dicht besiedelbare Kernräume**: Kettenküste (Gebirgsbrücke Nordost, Cfa), Tropische Kornkammer (Südosten Ostkontinent, Monsun), Nordseenland (Norden Westkontinent, Dfb), Stromland (Mitte Westkontinent, Cwa), Südostinsel, Nordhalbinsel.

**Untergrund mit Tierbezug**

- Salpeter: selten, in sehr trockenen Wüsten und Kalkhöhlen → Dünger, später Schwarzpulver. Guano wäre eine zweite Quelle (Abschnitt 7).
- Kreide in allen Sedimentbecken (ehemaliges Flachmeer) → Feuerstein.
- Bernstein in küstennahen Becken (anstelle ehemaliger Nadelwälder) → Einschlüsse möglich.
- Höhlen in Kalkstein → Lebensraum für Höhlentiere (Cavewing, Shellcrawler).

---

## 4. Die Völker und warum sie Tierlinien sperren

**Kernregel:** E - Kein Tier ist mit einer spielbaren Spezies verwandt. Die Völker haben tierische Vorbilder; deren Linien sind für die Fauna gesperrt.

| Kulturgruppe | Spezies | Vorbild | Heimat (Lebensraum) |
| --- | --- | --- | --- |
| HUMANIC | Human, Elf, Dwarf, Gnome | Primaten / ohne tierisches Vorbild | West Nord (Ackerland, Wald, Gebirge) |
| FEYLIN | Halfling, Changeling, Pixie | Primaten, Feenvolk | Nordwestland (Ackerland, Wald) |
| FENNARI | Wolfkin, Husky, Shepherd, Kitsune, Fennec | Hunde, Füchse | Nordwestland (kalt, Steppe, Wüste); Husky Polar-Archipel West, Kitsune Inselbogen Ost |
| TARPAN | Equus, Asinus, Hippotigris | Pferde, Esel, Zebras | West, Steppe/Savanne/Wüste |
| RUMINAN | Bovinea, Cervinae, Capreolinae, Saola | Rinder, Hirsche, Rehe | West, Steppe/Wald/Dschungel; **rein pflanzlich** |
| URODAK | Axolotl, Anuran, Salamander, Newt | Lurche | West Süd, Halbinsel um Binnensee |
| VESKRAL | Girtablilu, Araneae, Mantodea, Odonata | Skorpione, Spinnen, Fangschrecken, Libellen | West, Wüste/Dschungel/Savanne; Jäger |
| NAGALITH | Reptilid, Serathi, DraconicNaga, Lamia, Viper | Echsen, Schlangen | Ost Mitte, Regenwald am Golfkopf |
| KATARU | Pantherine, Serval, Acinonyx, Caracal | Katzen | Ost, Savanne/Steppe |
| HYRAX | Gnoll, Jackal, Bat, Cristatus | Hyänen, Schakale, Fledertiere, Stachelschweine | Ost, Steppe/Savanne/Wüste |
| GOBLIN | Goblin, Hobgoblin | (Primaten) | Ost Süd, Wald/Dschungel |
| DRACONIK | Dragonkin, Kobold, Felbold | Drachen | Ost, Zentralkette (Gebirge) |
| TENGU | Gryphon, Owl, Harpy, Falcon | Vögel | Ost Nord, Gebirge/Wald/Steppe |
| BRUTAHK | Giant, Goliath, Ursine | Riesen, Bären | Süden des Ostkontinents (kalt, Gebirge) |
| MERMAN | Mermaid, Siren, Undine, Cecaelia (+ Leviathan als mystische Wesen) | Fische, Delfine, Kopffüßer | Meer, flach bis ~100 m |

Gestrichen: CORALOR (Jägervolk zwischen Land und Wasser, wird später neu gedacht) und RODINI (Nager, ersetzt durch URODAK).

**Gesperrte Linien**

| Linie | wegen |
| --- | --- |
| Unpaarhufer (Pferde, Nashörner, Wollnashorn) | TARPAN |
| Paarhufer und Wale (Rinder, Hirsche, Schweine, Delfine) | RUMINAN, MERMAN (Siren) |
| Raubtiere (Hunde, Katzen, Bären) | FENNARI, KATARU, BRUTAHK |
| Hyänen, Fledertiere | HYRAX |
| Primaten | HUMANIC, FEYLIN, GOBLIN, BRUTAHK |
| Vögel (Kronengruppe) | TENGU |
| Schuppenkriechtiere inkl. Mosasaurier | NAGALITH, DRACONIK |
| Kopffüßer inkl. Ammoniten | MERMAN (Cecaelia) |
| Spinnentiere, Fangschrecken, Libellen | VESKRAL |
| Lurche (Frösche, Kröten, Salamander, Molche, Axolotl) | URODAK |

- E - Vögel sind biologisch Dinosaurier. Die entfernte Verwandtschaft der Dinosaurier zu TENGU ist akzeptiert, solange keine direkten Vorfahren oder Vettern vorkommen.
- O - Seit CORALOR und RODINI gestrichen sind, sind wieder frei: Robben, Krokodillinie (inkl. Aetosaurier, Rauisuchier), Haie (inkl. Megalodon), Seepferdchen, Nagetiere, Hasenartige, Marder. Offen: als Fauna aufnehmen oder für eine spätere Kulturgruppe freihalten?
- O - Mudmaw (Temnospondylen) stammt von frühen Lurchen ab und widerspricht der Sperre für URODAK. Bleibt vorerst.

**Was die Völker mit Tieren zu tun haben** (aus der Lore):

- HUMAN wollen die Fauna unterwerfen: zähmen, jagen, nutzbar machen. Ausdauerläufer und Werfer, jagen über Stunden. Brauchen Feuer und gekochte Nahrung.
- RUMINAN essen nur Pflanzen und bauen Weidestädte mit Wiesen in den Mauern → Konkurrenz zu Pflanzenfresser-Herden.
- TARPAN ziehen von Weide zu Weide (Weideringe, Winterburg, Zelte aus Häuten auf Wagen) → Konkurrenz um Weideland, Bedarf an Häuten.
- VESKRAL sind Jäger und stellen Seide her.
- KATARU (Caracal) decken Wasserbedarf aus Beute, orten Kleintiere unter der Erde.
- HYRAX: Jackale sind Allesfresser (Aas, Kleinbeute, viel Obst), Gnolle haben einen Knochensinn.
- DRACONIK: Kobolde bauen tödliche Fallen auf vorbereitetem Gelände; Dragonkin helfen bei der Jagd. Ein Drache frisst, was ihm zu nahe kommt.
- NAGALITH: Serathi verschlingen Beute im Ganzen; DraconicNaga jagen Großwild aus der Luft.
- MERMAN züchten Fische und Muscheln in Gehegen, halten Tidesteed; Leviathan beschützen sie.
- Nagaji: Ihre Zähne und Schuppen sind Währung der Startkobolde. O - Eigene Spezies, Fauna oder eine NAGALITH-Rasse? (Ticket T-065)

---

## 5. Grundsatz der Fauna

- E - Fauna ist das Gegenstück zu den Anthro-Spezies, liefert Rohstoffe und Gegner.
- E - Größenklasse, Lebensdauer und Ernährung wirken (bei Spezies) auf Nahrungsbedarf und Generationenfolge; für Tiere analog zu klären.
- O - Vorschlag: **Abzweigpunkt vor 66 Mio. Jahren.** Das Massensterben am Ende der Kreidezeit findet nicht statt. Dinosaurier, Flugsaurier und Meeresreptilien entwickeln sich weiter und füllen die Rollen, die sonst Säugetiere einnehmen.
- O - Vorschlag: Relikte aus Perm und Trias überleben in einem abgeschotteten **Reliktgebiet**.
- O - Vorschlag: Weitergesponnene Tiere bauen auf realen Vorbildern auf; real belegte Merkmale haben Vorrang.
- Hinweis: Die Design-Referenz nennt als Beispiel noch „Wollmammut, Wollnashorn“. Das Wollnashorn ist inzwischen gesperrt (TARPAN), das Mammut bricht den Abzweigpunkt. Siehe Offene Punkte.

---

## 6. Verbreitung (alles Vorschlag)

- O - Vorschlag: West und Ost haben eigene Tierlinien, getrennt durch offenes Meer. Viele Tiere gibt es in einer West- und einer Ostform.
- O - Vorschlag: Die Fauna im Osten ist fremder als im Westen (passt zu Szenario 1).
- O - Vorschlag: Die nördliche Inselkette zwischen den Kontinenten war eine Landbrücke. Nur kälteangepasste Tiere haben sie überquert und leben auf beiden Kontinenten.
- O - Vorschlag: Jede größere Inselgruppe hat mindestens einen Endemiten (Inselzwerge, Inselriesen).
- O - Vorschlag: Reliktgebiet z. B. die trockene Halbinsel im Südwesten des Ostkontinents oder eine größere isolierte Insel.
- O - Vorschlag: Vorkommen wird aus Klima-, Niederschlags- und Höhen-Ebene berechnet.

**Regionskürzel im Katalog:** W = Westkontinent, O = Ostkontinent, N = Norden und Landbrücke, I = Inseln, R = Reliktgebiet, M = Meer.

Hinweis: Das Nordwestland ist eine eigene Landmasse und kommt in den Kürzeln bisher nicht vor. Die Kürzel passen auch noch nicht zu den sieben Regionen der Pflanzen.

---

## 7. Aktueller Katalog (Stand `lore/Fauna.md`)

**Spalten:** Nahrung P = Pflanzen, F = Fleisch, A = Allesfresser, Fi = Fisch, Aas, I = Insekten. Zähmung: Haustier = domestiziert, Zähmbar = mit Aufwand, Schwer = nur mit Fähigkeit oder Spezies-Talent, Nein. Größe (Vorschlag): Winzig < 1 kg, Klein < 20 kg, Mittel < 200 kg, Groß < 2 t, Riesig < 20 t, Gigantisch ≥ 20 t.

### 7.1 Reittiere

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Strider | Ornithomimiden (Gallimimus) | Sehr schnell, Kurierdienste, trägt wenig, scheut leicht | Fleisch, Federn, Eier | A | Haustier | W, O / Ebene | Groß | 2 |
| Thornhand | Iguanodon, kleinere Linie | Allround-Reittier, zwei oder vier Beine, Daumendorn | Fleisch, Leder | P | Haustier | W / Wald, Ebene | Groß | 3 |
| Hollowcrest | Parasaurolophus | Ausdauernd; hohler Kamm als Resonanzkörper, Signale über Kilometer | Fleisch, Leder | P | Haustier | W, O / Flussauen | Riesig | 3 |
| Ramskull | Pachycephalosaurier | Kriegsreittier für Sturmangriffe, Rammschädel, stur | Fleisch, Knochen | P | Zähmbar | O / Gebirge | Groß | 4 |
| Scytheclaw | Therizinosaurier | Langsam, sehr wehrhaft, meterlange Krallen | Fleisch, Leder, Krallen | P | Zähmbar | O / Wald | Riesig | 6 |
| Warraptor | Utahraptor | Elite-Reittier, Fleischfresser, gefährlich für Halter | Fleisch, Federn, Krallen | F | Schwer | W / Steppe | Groß | 5 |
| Beakling | Psittacosaurus, auf Ponygröße | Pony für kleine Völker (Halfling, Gnome) | Fleisch, Leder | P | Haustier | W, O / gemäßigt | Mittel | 1 |
| Wingskiff | Kleine Flugsaurier | Flugreittier nur für sehr kleine Völker (Pixie) | Fleisch | Fi, I | Zähmbar | W, O / Küste, Gebirge | Klein | 2 |
| Titan | Große Sauropoden | Nur von Giant und Goliath reitbar | Fleisch in Mengen, Leder, Knochen | P | Schwer | W, O / Ebene, Waldrand | Gigantisch | 10 |

### 7.2 Zug- und Lasttiere

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Trihorn | Triceratops | Pflug und Karren, Herde bildet Hörnerfront, Bullen territorial | Fleisch, Leder, Horn | P | Haustier | W / Ebene | Riesig | 5 |
| Shellback | Ankylosaurier | Langsamer gepanzerter Lastträger, Keulenschwanz, wirft Platten ab | Fleisch, Panzer | P | Zähmbar | O / Trockengebiet | Riesig | 7 |
| Packneck | Europasaurus (Inselzwerg) | Langer Hals erreicht Obstbäume und Dächer, hoher Futterbedarf | Fleisch, Leder | P | Haustier | I, gezüchtet W, O | Groß | 5 |

### 7.3 Nutztiere

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Brooder | Oviraptoren | Huhn-Ersatz, brütet selbst, verteidigt Nest aggressiv | Eier, Federn, Fleisch | A | Haustier | W, O / Wald, Dorf | Klein | 1 |
| Mothercrest | Maiasaura (Brutpflege) | Kropfmilch, quarkartig, nur in der Brutzeit | Kropfmilch, Fleisch, Leder | P | Haustier | W / Ebene, Flussauen | Riesig | 3 |
| Downfleece | Kulindadromeus (Filamentfedern) | Dichtes Daunenvlies, Schur einmal im Jahr zur Mauser | Wolle, Fleisch | P | Haustier | N, W, O / Gebirge, kalt | Klein | 1 |
| Hopper | Hypsilophodon | Fleischkleintier, große Gelege, schnelle Vermehrung | Fleisch, Eier, Leder | P | Haustier | W, O / überall | Klein | 0 |
| Yardwatch | Compsognathiden | Hofwächter und Ungezieferjäger („der Hund dieser Welt“) | Federn | I, F | Haustier | W, O / Dorf | Klein | 1 |
| Frillback | Protoceratops | Schafgroße Herden, Zug- und Fleischtier, häufigste Raptorenbeute | Fleisch, Leder, Kragenknochen | P | Haustier | O / Ebene, Wüstenrand | Mittel | 2 |
| Scutosaur | Scutosaurus (Relikt) | Plumpes, schweres Weide- und Zugtier mit Knochenbuckeln | Fleisch, Leder | P | Zähmbar | R / Trockengebiet | Groß | 3 |
| Snoutling | Rhynchosaurier (Relikt) | Schweine-Ersatz, gräbt mit Hakenschnabel nach Knollen | Fleisch, Leder | P | Haustier | R / Trockengebiet | Mittel | 1 |
| Ironshell | Landschildkröten | Extrem langlebig, lebender Vorrat auf Schiffen | Fleisch, Panzer | P | Haustier | I | Mittel | 2 |

### 7.4 Kleinwild

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Burrowbeak | Oryctodromeus (Gräber) | Lebt in Erdbauten, Fang mit Fallen am Bau | Fleisch, Federn | P | Zähmbar | W, O / Ebene, Waldrand | Klein | 0 |
| Glider | Microraptor | Vierflügeliger Baumgleiter | Federn (Pfeile, Schmuck) | I, F | Nein | W, O / Wald | Winzig | 0 |
| Shieldpup | Minmi, kleine Linie | Hundegroßer Ankylosaurier, duckt sich flach | Fleisch, Panzerleder | P | Zähmbar | O / Trockenwald | Klein | 1 |
| Frillkid | Leptoceratops | Kleiner Ceratopsier ohne Kragen, Einzelgänger, beißt | Fleisch, Leder | P | Zähmbar | W / Gebirgsausläufer | Mittel | 1 |
| Tuskmaw | Lystrosaurus (Relikt) | „Lebendes Fossil“, grabender Pflanzenfresser mit Hauern | Fleisch, Elfenbein | P | Zähmbar | R / Wüste | Mittel | 2 |

### 7.5 Mittelwild

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Hoofbeak | Hadrosaurier, weitergesponnen | Vierbeiner mit echten Hufen, „die Antilope dieser Welt“ | Fleisch, Leder, Hufe | P | Zähmbar | W, O / Steppe | Mittel | 2 |
| Hornshell | Meiolania | Landschildkröte mit Hörnern und Schwanzkeule | Fleisch, Panzer | P | Zähmbar | I | Mittel | 3 |
| Spikeback | Kentrosaurus | Kleiner Stegosaurier, Stachelschwanz | Fleisch, Stacheln (Speerspitzen) | P | Nein | W / Wald | Groß | 4 |
| Longplate | Miragaia | Stegosaurier mit langem Hals, weidet hohe Büsche | Fleisch, Platten | P | Nein | O / Waldrand | Groß | 4 |
| Placerias | Placerias (Relikt) | Flusspferdähnlich, verteidigt Ufer mit Hauern | Fleisch, Elfenbein | P | Nein | R / Flüsse | Groß | 4 |
| Dwarfneck | Magyarosaurus (Inselzwerg) | Wilder Verwandter des Packneck, Herdentier | Fleisch, Leder | P | Zähmbar | I | Groß | 4 |

### 7.6 Großwild

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Polarcrest | Edmontosaurus (Arktisherden) | Wandernde Herden mit Daunenkleid, Wanderung als Jahresereignis | Fleisch, Leder, Daunen | P | Nein | N | Riesig | 3 |
| Lambe | Lambeosaurus | Beilkamm, warnt die Herde lautstark | Fleisch, Leder | P | Nein | O / Flussauen | Riesig | 5 |
| Plateback | Stegosaurus | Rückenplatten zur Wärmeregulation, Schwanzstacheln | Fleisch, Platten | P | Nein | W / Ebene | Riesig | 5 |
| Bossnose | Pachyrhinosaurus (arktisch) | Knochenwulst statt Horn, Herde rammt geschlossen | Fleisch, Leder, Knochen | P | Nein | N | Riesig | 6 |
| Bluntback | Nodosaurier | Ankylosaurier ohne Keule, Schulterstacheln | Fleisch, Panzer | P | Nein | W / Wald | Riesig | 6 |
| Spikehorn | Styracosaurus | Stachelkragen, Stampede-Gefahr | Fleisch, Horn, Kragen (Trophäe) | P | Nein | O / Ebene | Riesig | 7 |
| Highbrow | Brachiosaurus | Frisst Baumkronen; Jungtiere jagbar, Erwachsene kaum | Fleisch in Mengen, Knochen | P | Nein | O / Wald | Gigantisch | 10 |

### 7.7 Raubtiere

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Scrapper | Coelophysis | Aasfresser in Schwärmen, eher Plage als Gefahr | Federn | Aas, F | Nein | W, O / überall | Klein | 1 |
| Pitlurker | Gorgonopsiden, klein (Relikt) | Fuchsgroß, plündert Gehege | fellähnliche Haut, Zähne | F | Nein | R | Klein | 2 |
| Sicklepack | Velociraptor | Rudeljäger, reißen gezielt Herdentiere | Federn, Krallen | F | Nein | W / Steppe | Klein | 3 |
| Nightstalker | Troodontiden | Nachtaktiv, sehr intelligent, stehlen Eier und Vorräte, umgehen Fallen | Federn | A | Nein | W, N / Wald | Mittel | 3 |
| Venomclaw | Sinornithosaurus, weitergesponnen | Kleiner Raptor mit Giftzähnen | Gift, Federn | F | Nein | O / Wald | Klein | 3 |
| Doubleclaw | Balaur (Inselraptor) | Gedrungen, kräftig, Doppelkralle | Federn, Krallen | F | Nein | I | Klein | 4 |
| Shorejaw | Champsosaurier | Langschnauziger Fischjäger, krokodilähnlich, aber keiner | Leder, Fleisch | Fi | Nein | W, O / Flussufer | Mittel | 4 |
| Stilt | Quetzalcoatlus | Giraffenhoher Flugsaurier, jagt zu Fuß, gefährlich für kleine Völker | Knochen, Fleisch | F | Nein | W, O / Ebene | Groß | 5 |
| Greatraptor | Utahraptor | Rudel aus 3 bis 5 Tieren | Federn, Krallen | F | Schwer (als Warraptor) | W / Ebene, Waldrand | Groß | 7 |
| Sabremaw | Inostrancevia (Relikt) | Säbelzahnjäger, lauert an Wasserstellen | Zähne (Säbel), Haut | F | Nein | R | Groß | 7 |

### 7.8 Spitzenräuber

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Stubarm | Abelisauriden | Hinterhaltjäger mit Stummelarmen | Zähne, Leder | F | Nein | W, O / Wald | Riesig | 8 |
| Frostfang | Nanuqsaurus (Arktis-Tyrannosaurier) | Kleiner Tyrannosaurier der Kälte | Zähne, Federkleid | F | Nein | N | Groß | 8 |
| Island Stilt | Hatzegopteryx (Inselraubtier) | Riesiger Flugsaurier, Spitzenräuber einer Insel voller Zwergtiere | Knochen | F | Nein | I | Groß | 9 |
| Rivermaw | Spinosauriden | Fischjäger, greift Flöße und Fischer an | Zähne, Segel-Haut | Fi, F | Nein | O / Flüsse, Sumpf | Riesig | 9 |
| Tyrant | Tyrannosaurus | Spitzenräuber der Ebenen | Zähne, Leder, Trophäe | F | Nein | W / Ebene | Riesig | 13 |
| Gorgemaw | Carcharodontosaurier | Größter Landräuber, Bossgegner | Zähne, Trophäe | F | Nein | O / Süden | Riesig | 15 |

### 7.9 Flugsaurier

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gnatcatcher | Anurognathiden | Insektenjäger, gegen Mücken am Haus gehalten | – | I | Haustier | W, O / Wald, Sumpf | Winzig | 0 |
| Courierwing | Kleine Pterodactyloiden | Botentier mit Heimfindesinn | – | I, Fi | Haustier | gezüchtet | Winzig | 1 |
| Cavewing | weitergesponnen | Höhlenbewohner mit Echoortung | Guano | I | Nein | Höhlen, Dungeons | Winzig | 2 |
| Guanowing | Pteranodon | Kolonien an Steilküsten | Guano (Dünger, Salpeter), Fleisch | Fi | Nein | W, O, I / Steilküste | Mittel | 2 |

### 7.10 Meer und Küste

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Shoalrunner | Ichthyosaurier | Schnelle Schwärme, Lebendgebärer | Tran, Fleisch | Fi | Nein | M | Groß | 3 |
| Archelon | Archelon | Riesen-Meeresschildkröte, Eierstrände als saisonale Ernte | Fleisch, Eier, Panzer, Tran | A | Nein | M, I / Küste | Groß | 3 |
| Tidesteed | Plesiosaurier | Reit- und Zugtier der MERMAN | Fleisch, Tran | Fi | Zähmbar | M / Küste | Groß | 4 |
| Longneck | Elasmosaurier | Fischjäger im offenen Meer | Tran, Fleisch | Fi | Nein | M | Riesig | 4 |
| Armorfish | Dunkleosteus | Gepanzerter Relikt-Fisch, gefährlich und begehrt | Panzerplatten, Fleisch | F | Nein | M / küstennah | Riesig | 6 |
| Deepjaw | Pliosaurier | Spitzenräuber des Meeres, versenkt Boote | Zähne, Tran | F | Nein | M | Gigantisch | 12 |

### 7.11 Süßwasser und Sumpf

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Lungenfisch | Lungenfische | Überdauert Trockenzeit im Schlamm, ganzjährig fangbar | Fleisch | A | Haustier (Teich) | W, O / Flüsse, Sumpf | Klein | 0 |
| Stör | Störe | Wandert zum Laichen flussaufwärts | Fleisch, Kaviar, Hausenblase (Leim) | A | Nein | W, O / große Flüsse | Mittel | 0 |
| Mudmaw | Temnospondylen | Riesenamphibie, lauert im Schlamm | Leder, Fleisch | F | Nein | W, O / Sumpf, See | Groß | 4 |

### 7.12 Untergrund und Dungeons

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Shellcrawler | Riesenasseln | Aasfresser in Höhlen, essbar | Chitin, Fleisch | Aas | Nein | Höhlen | Klein | 1 |
| Coilback | Arthropleura | Zwei Meter langer Riesentausendfüßer | Chitin (Panzersegmente) | P | Nein | Höhlen, feuchter Wald | Mittel | 3 |

### 7.13 Wirbellose als Rohstoffquelle

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Honigbiene | Honigbienen | Imkerei, Bestäubung | Honig, Wachs (Met, Kerzen) | P | Haustier | W, O / Wiese, Wald | Winzig | 0 |
| Purpurschnecke | Murex | Purpur als Luxus- und Adelsfarbe | Purpur | A | Nein | M / warme Küste | Winzig | 0 |
| Perlmuschel | Perlmuscheln | Perlentaucherei | Perlen, Perlmutt | P | Zähmbar (Bänke) | M, I / Lagunen | Winzig | 0 |
| Cochenille | Cochenilleschildlaus | Lebt auf Kakteen, liefert Rot | Karmin | P | Haustier | O / trocken | Winzig | 0 |
| Seidenspinner | Seidenraupe (optional) | Konkurrenz zur Veskral-Seide | Seide | P | Haustier | O / warm | Winzig | 0 |

### 7.14 Optional: Säugetiere ohne Verwandte unter den Völkern

O - Kloakentiere und Multituberculaten gab es schon in der Kreidezeit, sie passen zum Abzweigpunkt. Mammut und Glyptodon brechen ihn, weil große Säugetiere erst nach dem Massensterben entstanden.

| Name | Vorbild | Beschreibung | Rohstoffe | Nahr. | Zähmung | Region | Größe | Lvl |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gnawer | Multituberculaten | Mausähnliches Ungeziefer, aber keine Nager | – | A | Nein | W, O / überall | Winzig | 0 |
| Spineback | Ameisenigel | Legt Eier und gibt Milch | Eier, Milch, Stacheln | I | Zähmbar | W, O / Wald, trocken | Klein | 1 |
| Glyptodon | Glyptodon | Riesiger Gürteltier-Verwandter | Panzer (Dach, Schild), Fleisch | P | Nein | W / trocken | Groß | 6 |
| Mammut | Wollmammut | Lasttier der Kälte | Wolle, Elfenbein, Fleisch | P | Zähmbar | N | Riesig | 8 |

### 7.15 Rollen und Rohstoffe im Überblick

| Rolle / Rohstoff | Tiere |
| --- | --- |
| Reittier, schnell | Strider, Hoofbeak (gezähmt) |
| Reittier, schwer und Krieg | Thornhand, Ramskull, Scytheclaw, Warraptor |
| Reittier, kleine Völker | Beakling, Wingskiff |
| Reittier, Riesen | Titan |
| Reittier, Wasser | Tidesteed |
| Zugtier | Trihorn, Scutosaur, Frillback |
| Lasttier | Packneck, Shellback, Mammut (optional) |
| Eier | Brooder, Hopper, Archelon, Spineback (optional) |
| Milch | Mothercrest (Kropfmilch), Spineback (optional) |
| Wolle | Downfleece, Polarcrest (Daunen), Mammut (optional) |
| Leder | Ceratopsier, Hadrosaurier, Shieldpup, Bluntback |
| Federn | Brooder, Glider, Burrowbeak, Raptoren |
| Panzer, Schildmaterial | Shellback, Bluntback, Shieldpup, Ironshell, Hornshell, Glyptodon (optional) |
| Horn, Knochen | Ceratopsier, Spikeback, Longplate |
| Elfenbein | Tuskmaw, Placerias, Mammut (optional) |
| Tran | Longneck, Shoalrunner, Archelon |
| Guano (Dünger, Salpeter) | Guanowing |
| Gift (Alchemie) | Venomclaw |
| Honig, Wachs | Honigbiene |
| Seide | Seidenspinner (optional) |
| Farbstoffe | Purpurschnecke, Cochenille |
| Perlen | Perlmuschel |
| Kaviar | Stör |
| Chitin | Coilback, Shellcrawler |
| Botendienst | Courierwing |
| Hofwache, Ungezieferjagd | Yardwatch, Gnatcatcher |
| Signale über Distanz | Hollowcrest |

---

## 8. Spielmechanik und Konflikte (alles Vorschlag)

- Saisonalität: Kropfmilch nur in der Brutzeit, Wolle nur zur Mauser, Archelon-Eier nur zur Eiablage, Stör nur zur Laichwanderung, Polarcrest und Bossnose wandern jährlich. Erzeugt Vorratshaltung und Handel.
- Abwehrverhalten bestimmt die Jagdtaktik: Flucht (Strider, Hoofbeak), Herde (Frillback, Trihorn, Bossnose), Panzer (Shieldpup, Bluntback), Bau (Burrowbeak), Klettern/Gleiten (Glider), Waffen (Spikeback, Placerias), Hinterhalt (Stubarm, Sabremaw, Mudmaw), Rudel (Sicklepack, Greatraptor).
- Kropfmilch ist quarkartig; Milchprodukte über eigene Rezepte, nicht Käse und Butter.
- Guano liefert Salpeter und damit Schwarzpulver; Guanowing-Kolonien werden strategische Orte.
- Reiter und Reittier passen nach Größenklasse: Halfling und Gnome reiten Beakling, Pixie Wingskiff, Giant und Goliath Titan.
- Hollowcrest-Signale und Courierwing-Boten als frühe Kommunikation.
- Raptoren lernen: Ein Rudel, das an einer Falle Verluste hatte, meidet den Fallentyp eine Zeit lang.
- Tierlevel wirkt wie bei Personen: Ein Tyrant Stufe 13 ist für ein Dorf eine Katastrophe.

**Konflikte mit Völkern**

- FENNARI sehen Yardwatch als Konkurrenz um ihre Rolle als Wächter.
- VESKRAL-Seide konkurriert mit dem Seidenspinner.
- TENGU-Boten konkurrieren mit Courierwing.
- Shepherd (FENNARI) sind durch Blickfixierung die besten Raptoren-Züchter.
- RUMINAN und TARPAN konkurrieren mit Herdentieren um Weideland.
- Pixie sind durch Stilt und Island Stilt besonders gefährdet.
- MERMAN halten Tidesteed und leiden unter Deepjaw.

---

## 9. Datenmodell (Vorschlag)

YAML-Felder je Tier: `id`, `name` (Spieltext-Schlüssel), `vorbild`, `kategorien`, `groesse`, `level`, `nahrung`, `zaehmung`, `rohstoffe`, `regionen`, `klima` (Temperatur, Niederschlag, Höhe), `abwehr`, `saison`.

```yaml
- id: mothercrest
  name: fauna.mothercrest
  vorbild: Maiasaura
  kategorien: [nutztier]
  groesse: riesig
  level: 3
  nahrung: pflanzen
  zaehmung: haustier
  rohstoffe: [kropfmilch, fleisch, leder]
  regionen: [west]
  klima: { temperatur: TODO, niederschlag: TODO, hoehe: TODO }
  abwehr: [herde]
  saison: { kropfmilch: brutzeit }   # Brutzeit im Kalender noch offen
```

Zum Vergleich, wie Pflanzen beschrieben sind: Klima als Köppen-Code → Gewicht, Boden, Wasser-Kategorie (DRY, FRESH, MOIST, WET, RIVERBANK, OASIS, COAST, TIDAL, STANDING_WATER), Höhe, Nutzung, Heimatregion(en), optional Linie. Tiere könnten dieselben Klima-, Wasser- und Regionsangaben nutzen, damit Verbreitung gleich berechnet wird.

---

## 10. Offene Punkte und erkannte Widersprüche

Aus `Fauna.md`:

- O - Nightstalker: knapp unter der Intelligenzschwelle halten oder als eigenes, nicht spielbares Volk ausbauen?
- O - Lore: Woher stammen die Säugetiervölker, wenn ihre tierischen Verwandten fehlen?
- O - Seidenspinner einführen oder Seide allein den VESKRAL überlassen?
- O - Mammut und Glyptodon trotz Bruch des Abzweigpunkts aufnehmen?
- O - Lage des Reliktgebiets auf der Karte.
- O - Zuordnung West, Ost und Inseln mit Klima- und Niederschlagskarte prüfen.
- O - Größenklassen der Tiere mit denen der Spezies abgleichen.
- O - Nagaji: Fauna oder Spezies?
- O - Freigewordene Linien (Krokodile, Haie, Robben, Nager, Hasen, Marder) aufnehmen oder freihalten?
- O - Mudmaw trotz Lurch-Sperre behalten?

Beim Zusammenfassen aufgefallen (bitte im Gespräch klären):

- Die Design-Referenz nennt Wollnashorn als Fauna-Beispiel, `Fauna.md` sperrt es (TARPAN). Eine Stelle muss angepasst werden.
- Regionskürzel W/O/N/I/R/M passen nicht zu den sieben Regionen der Pflanzen. Wenn Tiere wie Pflanzen an Regionen gebunden werden (Handel), braucht die Fauna dieselben Regionen.
- Das **Nordwestland** (FEYLIN, FENNARI) ist eine eigene Landmasse und hat im Katalog keine Tiere. Halfling und Pixie leben dort, ihre Reittiere Beakling und Wingskiff sind aber nur W, O.
- Viele Klimazonen sind im Katalog kaum abgedeckt: Regenwald (nur indirekt), heiße Wüste (40 % des Landes ist trocken!), Taiga, Tundra außerhalb der Landbrücke, Hochgebirge, Riff. Die Design-Referenz verlangt, dass keine Zone ohne Leben bleibt.
- Die Ostfauna soll „fremder“ sein als die Westfauna, der Katalog hat im Osten aber überwiegend bekannte Dinosaurier-Gruppen.
- Linien wie bei den Pflanzen (eigene Variante je Region, Konvergenz auf getrennten Landmassen) sind für Tiere noch nicht durchdacht.
- Fasern: Wolle kommt bisher nur von Downfleece, Polarcrest und optional Mammut. Für warme Gebiete fehlt eine tierische Faser (falls gewollt).
- Leder für TARPAN-Zelte und Kleidung: Woher in deren Steppen? (Hoofbeak, Warraptor-Gebiet West).
- Bestandsregeln (Nachwachsen, Wanderung, Aussterben durch Überjagung) sind für Tiere noch offen.
- Welche Tiere sind so stark (Level), dass sie einzeln simuliert werden und eine Geschichte bekommen (z. B. ein berühmter Tyrant)?
- Brutzeiten, Mauser und Wanderungen brauchen Monate im Kalender (12 Monate à 23 Tage) und hängen an der Halbkugel.

---

## 11. Ziel des Gesprächs

Am Ende soll eine überarbeitete `lore/Fauna.md` stehen, aufgebaut wie heute:

0. Regeln für KI-Assistenten
1. Grundsatz
2. Gesperrte Linien
3. Verteilung auf der Karte
4. Rollen und Rohstoffe
5. Katalog (Tabellen je Kategorie)
6. Spielmechanik
7. Konflikte mit Völkern
8. Datenmodell
9. Offene Punkte

Möglich ist zusätzlich ein erzählender Teil (Fließtext je Lebensraum oder Region: wie die Tiere dort zusammenleben, wer wen jagt, was die Völker davon nutzen), im Lore-Stil aus Abschnitt 0. Zielwerte (Häufigkeiten, Anteile) gehören nicht in die Lore, sondern als `O - Vorschlag` in die Design-Referenz.

Vorschlag für den Ablauf: erst die offenen Grundsatzfragen (Abzweigpunkt, freigewordene Linien, Regionen), dann Lücken je Klimazone und Region füllen, dann Katalog und Konflikte überarbeiten, zum Schluss die Datei schreiben.
