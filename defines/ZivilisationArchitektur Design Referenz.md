# Zivilisations-RPG – Design- & Architekturreferenz (KI-optimiert)

Oct 12, 2026 · @Kono

## 0. Regeln für KI-Assistenten

Verbindliche Referenz für Design und Architektur. Bei Widerspruch zwischen Code und Dokument gilt das Dokument.

**Status:** `E -` entschieden, umsetzen. `O -` offen, `// TODO:` mit Verweis setzen. `O - Vorschlag:` darf umgesetzt werden, im Code als Annahme markieren.

**Code (E):**

- C# in Godot. Entwickler hat Java-Hintergrund.
- Code-Kommentare auf Deutsch, Spieltexte auf Englisch (Abschnitt 12).
- Dateien: Soft-Limit 500, Hard-Limit 1000 Zeilen.
- `// TODO:` statt halb durchdachter Methoden.
- Logging in jeder Klasse (Abschnitt 12).
- `using` statt vollqualifizierter Namen.

**Antworten (E):**

- Nur Änderungen, keine kompletten Dateien. Alte Zeile → neue Zeile, mit Zeilenangabe.
- Alte Zeile exakt kopierbar, damit sie per Strg+C und Suche gefunden wird.
- Neue Dateien vorher ankündigen.

## 1. Vision

2D-Zivilisationssimulator mit RPG-Elementen als Textadventure mit GUI, Solo-Entwicklung. Der Spieler ist eine gottartige Seele, die in Personen einer lebendigen Welt eintritt.

- E - Realismus hat die höchste Priorität (Entscheidung 2026-12-06): eine Welt, die sich wie eine echte verhält, mit Völkern, die darin auf natürliche Weise entstehen, in einem leicht prähistorischen Rahmen. Die Tiere sind prähistorisch (Abschnitt 5), die Pflanzen etwas moderner als die Tiere. Wo eine Regel zwischen glaubwürdig und bequem wählen muss, gewinnt glaubwürdig.
- E - Die Seele tritt in Personen ein. Über Generationen baut der Spieler mehrere Charaktere auf und wechselt zwischen ihnen. Sie müssen nicht verwandt sein.
- E - Charaktere ziehen als Party, eine Gruppe von Abenteurern, in Dungeons (Abschnitt 7).
- E - Eigener Stammbaum als Kernfeature (Abschnitt 6).
- E - Spielercharaktere sind besonders, weil der Spieler ihre Geschichte erlebt: weniger Krankheit, permanente Verletzungen nur nach Einstellung (Abschnitt 7) und von den Bedürfnissen (Abschnitt 9) nur Essen und Ruhe. Sonst gelten dieselben Regeln wie für NPCs.
- E - Spielercharaktere sind sterblich, in jeder Einstellung (Entscheidung 2026-12-15). Die Seele steckt in einer sterblichen Form, die Grenzen überschreiten kann, aber nicht unsterblich wird. Stirbt ein Charakter, wechselt die Seele in eine andere Person; in der Theorie kommt jede Person in Frage (Abschnitt 6). Unsterblichkeit gibt es nur über Magie (Abschnitt 8).
- E - Jede Kulturgruppe und Spezies hat eigene Königreiche und Dörfer, die passiv weiterlaufen und technologisch unterschiedlich weit sein können.
- E - Technologie ist offen. Eisen, Kupfer oder Schwarzpulver sind ab Start möglich, wenn die Voraussetzungen erfüllt sind.
- E - Keine harte Obergrenze der Technologie (Entscheidung 2026-12-11). Design und Balancing zielen auf einen Stand wie zur Zeit des Ersten Weltkriegs; was darüber hinausgeht, bleibt über neue Rezepte möglich (Abschnitt 9), wird aber nicht eigens ausgearbeitet. Weil die Welt einmal erzeugt und danach nur verbraucht wird, enthält sie von Anfang an alle Rohstoffe, die auch eine moderne Welt braucht (Abschnitt 4).
- E - Reiche erreichen 100.000 Einwohner und mehr.
- E - Szenarien sind verschiedene Einstiege in dieselbe Welt (Abschnitt 11).
- E - Die Götter spielen mit der Welt. Für sie ist sie ein Spielplatz, auf dem sie spannende Geschichten erleben wollen, ohne den Planeten zu zerstören. Die Seele des Spielers ist eine solche göttliche Seele, auf die Welt geschleudert, um zu sehen, was geschieht.
- E - Götter nehmen Stellen ein: Jede Gottheit, die die Sterblichen verehren, ist eine Stelle, die jeder Gott einnehmen kann, der vorbeikommt. Derselbe Gott ist daher nicht immer derselbe; er verkörpert nur, wofür die Stelle steht, und setzt Zeichen. Götter können jede Stimme nachahmen und bestimmen, was ein Sterblicher in welcher Stimme hört (Beispiel `lore/voelker/nagalith.md`).
- O - Ob und wie die Seele des Spielers selbst eine solche Stelle einnehmen kann.

**Die Seele als junger Gott** (Entscheidung 2026-12-15)

- E - Die Seele des Spielers ist ein junger Gott, als Spielzeug erschaffen und auf die Welt geworfen. Sie kann mächtig werden, bleibt aber ein Kind neben den anderen Göttern. Sie hat eine eigene Stufe, getrennt von der Stufe des Körpers. Neben dem Kennenlernen der Welt ist es ein Ziel des Spielers, die Macht der Seele zu stärken; wohin er dafür zieht, wählt er selbst.
- E - Göttliche Kräfte der Seele: Gottessicht (eine Person vollständig betrachten: Wunden, Fähigkeiten, Ausrüstung, Geheimnisse; in der Schlacht jedes Crewmitglied und jeden Schaden sehen) und Wunder (z. B. ein Blitz, der einen Drachen trifft). Ein Wunder ist eine normale Probe mit der Stufe der Seele; das Ziel wehrt sich mit Level, Attributen und Fertigkeiten (Rettungswurf, Abschnitt 7). Eine feste Grenze, bis zu welchem Level ein Wunder tötet, gibt es nicht.
- E - Göttliche Kräfte fließen durch den sterblichen Körper und kosten KCAL bzw. innere Kraft (Abschnitt 8): Wunder viel, die Sicht laufend. Je länger die Sicht gehalten wird, desto wahrscheinlicher zerbricht der Körper, nicht die Seele. Ein schwacher Körper zu Spielbeginn trägt keine großen Wunder.
- E - Wunder haben Folgen. Wer sie sieht, trägt sie als Gerücht weiter, und die anderen Götter werden aufmerksam. Was ein Gott in die Welt gesetzt hat (z. B. einen Drachen), ist sein Spielzeug; wer es zerstört, nimmt ihm seine Geschichte und muss mit seiner Reaktion rechnen.
- E - Die anderen Götter sind die Spielleiter. Sie begegnen der Seele mit Respekt und Neugier, nicht mit Angst: Sie ist jung und schwach, aber ein Spielzeug, bei dem man sehen will, was passiert. Sie können der Seele Einsicht verweigern; die Sicht zeigt dann, dass etwas verhüllt ist, und der Spieler merkt daran, dass ein Gott ihn beobachtet und die Geschichte spannender machen will.
- E - Die Seele wird durch Glauben stärker: durch die Zahl derer, deren Glaube in ihre Richtung geht, auch wenn sie sie nicht direkt anbeten. Derselbe Gott kann unter verschiedenen Namen bekannt sein, und jeder dieser Namen trägt zu seiner Macht bei.
- E - Wunder vor Zeugen sind zweischneidig. Geschehen in einem Dorf ständig göttliche Dinge, werden die Leute unruhig, halten das Land für verflucht und die Ursache für etwas Böses. Der schlimmste Fall ist, dass die eigenen Leute die Seele als Teufel sehen und sich gegen sie wenden.
- E - Wunder bleiben im Rahmen des Möglichen. Beispiel: Explodiert ein Schiff, kann die Seele einen Lieblingscharakter retten (Wunden heilen, ihn auf Treibholz oder eine Kajütentür bringen), aber nicht das Schiff.
- O - Startstufe und Obergrenze der Seele.
- E - Glaube hängt an Geschichten und Namen, nicht am Körper. Stirbt ein Held, den die Seele hochgespielt hat, wird der Körper begraben, aber die Legende lebt weiter (etwa als Held, der zu den Göttern aufgestiegen ist), und der Glaube an sie fließt weiter zur Seele, auch wenn sie längst in einem anderen Körper unter anderem Namen steckt. So haben sich auch die anderen Götter ihre Geschichten erarbeitet; in der Simulation wird über sie geredet.
- E - Wunder sind verborgen oder offen. Was wie Glück aussieht (das Treibholz), bringt weniger Glauben; wer so eine Explosion überlebt, beginnt trotzdem, in diese Richtung zu glauben. Ein Sieg ist das nur im Kleinen, und der Gerettete kann danach noch sterben.
- E - Glaube muss getragen werden: Der Gerettete muss überleben und heimkehren, erst dann kommt der Glaube in der Bevölkerung an und fließt in die Religion der Simulation ein (Gerüchte reisen mit Personen).
- E - Glaube wird zugeschrieben, nicht abgebucht: Die Leute deuten ein Wunder nach dem, was sie kennen. Hat sich die Seele als Gott der Stärke gezeigt, schreiben sie eine Seerettung vielleicht dem Gott der Meere zu, und der Glaube geht an ihn.
- O - Vorschlag: Erinnerungsmale (z. B. eine kleine Statue für die Seerettung) geben einen dauerhaften Bonus auf Glauben, weil die Erinnerung immer wieder wachgerufen wird.
- O - Vorschlag: Ob Glaube oder Furcht überwiegt, hängt von Häufigkeit, Schaden und Kultur der Zeugen ab (Haltungen, Abschnitt 9).
- O - Wie Glaube an Namen und Geschichten mit den Stellen zusammenhängt, die Götter einnehmen (oben): Ist die Legende eines Helden eine neue Stelle, die die Seele besetzt?
- O - Vorschlag: Die Belastung gehaltener Sicht steigt mit der Zeit; je Abschnitt eine Probe des Körpers (Konstitution) gegen einen steigenden SG, mit den Erfolgsgraden bis zu Wunden oder dem Zerbrechen des Körpers.
- E - Die Wahl des Körpers bestimmt die Reserve für göttliche Kräfte (Abschnitt 8) und das Potenzial. Der Mensch ist der Durchschnitt und kann sich in alle Richtungen entwickeln; andere Rassen haben Stärken und Schwächen. Die göttliche Seele hebt das Potenzial des Körpers über das hinaus, was er sonst erreichen könnte.
- O - Vorschlag: Aufmerksamkeit je Gott mit sich steigernden Reaktionen (Zeichen, Warnung, Gegenspieler, Fluch, entzogene Kräfte, Seele aus dem Körper geworfen). Maßstab ist die Geschichte, nicht Gut und Böse: Wer das Spielzeug eines anderen zerstört oder die Geschichte langweilig macht, verärgert; was sie spannender macht, kann gefallen.
- O - Vorschlag: Ein Gott, der etwas verhüllt, bemerkt, wer daran rührt.
- E - Die Götter sind Erzähler: Jeder setzt eigene Geschichten in die Welt und verfolgt sie über lange Zeit. Beispiel: Ein Gott erschafft einen nekromantischen Drachen, der wie ein Geist über die Meere zieht und viel zerstört, zum Seegerücht wird und irgendwann gejagt wird; der Gott will das über 200 Jahre verfolgen.
- E - Mächtige Wesen wie Drachen und Leviathane halten sich meist zurück und greifen selten ein. Sie wissen, dass die Götter sie strafen, wenn sie das Spiel kaputt machen, auch wenn sie die Macht hätten, die Welt zu verändern. Götter können sie beeinflussen, korrumpieren oder ihnen Fähigkeiten geben.
- O - Wie die Erzähler arbeiten: Geschichten als Daten statt Skripte, wann ein Gott eingreift, ob der Spieler wählt, welche Götter aktiv sind (Stil, Härte).
- E - Erhebung (Entscheidung 2026-12-15): Die Götter haben die Völker nicht aus dem Nichts erschaffen, sondern vor Weltzeit 0 Tierlinien ihrer Heimat zu denkenden Völkern erhoben und geformt (Vorfahren-Linien der Fauna, Abschnitt 5). Danach folgen die Körper der Biologie der Welt; „auf natürliche Weise“ (oben) heißt: Herkunft aus Linien der Heimat, Leben nach den Regeln der Welt. So viele denkende Völker zugleich und Nachkommen über Familiengrenzen hinweg (Reproduktionstabelle) erklärt ein gemeinsames göttliches Grundmuster.
- E - Wer ein Volk erhoben hat, ist zum Start der Vorsimulation in dessen Religion und Kultur verankert und hat dort einen Vorsprung. Die Vorsimulation kann ihn ausbauen oder verspielen (vergessene Schöpfer, Hinwendung zu anderen Göttern). Die Seele des Spielers ist damit der Neuling zwischen etablierten Göttern.
- O - Vorschlag: Rund 10–15 Götter. Die meisten haben ein Volk oder mehrere erhoben und versuchen über Religion, es zu ihrem eigenen zu machen; ein oder zwei haben keins und wollen nur zusehen, Chaos stiften und spannende Geschichten erleben.
- O - Vorschlag: Der Erheber besetzt meist die Hauptstelle seines Volks; ist er abwesend, kann ein anderer Gott hineinschlüpfen. Ein Hebel für Intrigen unter Göttern, auch für die Seele.
- O - Vorschlag: Jedes Volk erzählt seinen eigenen Schöpfungsmythos; die Mythen dürfen falsch sein oder einander widersprechen. Die Wahrheit kennen nur die Götter.
- O - Vorschlag: Dieselben Götter werden von verfeindeten Religionen unter anderen Namen und Bildern verehrt, und jede hält die andere für Irrglauben. Götter können Religionen gegeneinander ausspielen; dann gehören beide Seiten eines Glaubenskriegs demselben Gott.
- O - Vorschlag: Götter handeln durch Auserwählte: Sterbliche, denen sie Gaben verleihen, durch die sie sprechen oder die sie zeitweise besetzen, so wie die Seele des Spielers Körper besetzt. Auserwählte sind die Hand der Götter in Geschichten (Gegenspieler, Boten, Priester).
- E - Die Erhebung durfte grausam sein: Manche Götter haben ihre Völker durch Leid, Verstümmelung und Zwang geformt. Welcher Gott wie, ist Lore.
- E - Götter können sterben. Sie haben ein Level und HP wie alles andere (Abschnitt 7) und fallen, wenn etwas zu mächtig für sie wird.
- E - Götter sind überheblich und ihres Erfolgs gewiss. Sie sehen keine Gefahr darin, dass zehn Drachen sie theoretisch verletzen oder töten könnten. Erreicht ein Sterblicher Stufe 30 und ist damit gottgleich, sehen sie amüsiert zu, statt ihn zu jagen: Er hält sich für eine Gefahr für die Welt, sie denken darüber seit Jahrtausenden nach, und in 50 Jahren stirbt er ohnehin. Diese Überheblichkeit ist ihre Schwäche und ein Hebel für Geschichten.
- E - Die Götter bespielen vor allem einander: Sie wetteifern darum, wer mehr Glauben auf sich zieht, und spielen sich gegenseitig aus.
- E - Fällt ein Gott, dreht sich die Welt weiter. Die anderen nehmen seinen Platz ein, rätseln, wie das geschehen konnte, und sind auf eine Zeit weit über das Spiel hinaus viel vorsichtiger. Aus Sicht des Spielers ändert sich die Welt stark, weil die Götter anders reagieren; die Sterblichen bekommen davon nichts mit. Es ist ein historisches Ereignis, von dem niemand weiß. Auslöser kann der Spieler sein oder ein Zufallsereignis.
- E - Auch Sterbliche, die über Magie nahezu unsterblich sind und Jahrtausende leben (Lich, Vampir), sehen die Götter gelassen, selbst wenn sie große Macht an sich reißen. Mit dem Lachen hört es erst auf, wenn jemand Götter angreift oder sie vernichten will.
- E - Götter sind eher Seelen als körperliche Wesen.
- O - Ob sich Seelen, auch die von Göttern, einfangen lassen; vielleicht anfangs unmöglich, vielleicht über Forschung oder Technik erreichbar.
- O - Ob die Götter ihrerseits von einem noch größeren Wesen erschaffen wurden.
- O - Vorschlag: Das Level eines Gottes folgt seinem Glauben wie bei der Seele; wer ihm Glauben entzieht, schwächt ihn.
- O - Ob die Seele des Spielers selbst sterben kann (Ende der Partie) oder nur ihre Körper.
- O - Was die Titanen sind (Herkunft der Elementmagie, zu ihnen gehören die Leviathane, `lore/Magiesystem.md`): Götter, ältere Wesen oder Erhobene?

* E - Das Spiel enthält NSFW-Elemente. Texte schreibt der Entwickler; der Code enthält Mechaniken, die darauf aufbauen.
* E - NSFW-Mechaniken gelten nur für erwachsene, intelligente Personen. Jede Spezies definiert ihr Erwachsenenalter in den Speziesdaten. Die Prüfung erfolgt zentral im Code, nicht pro Text.
* O - Vorschlag: NSFW-Inhalte per Einstellung abschaltbar und als eigenes Datenpaket getrennt, damit eine jugendfreie Fassung möglich ist (Plattformregeln, Altersfreigabe).
* E - Die Welt darf grausam sein, weil sie realistisch ist (Entscheidung 2026-12-15). Sklaverei, Folter und Ähnliches sind als Mechaniken möglich, werden aber knapp und ohne Details dargestellt.
* O - Vorschlag: Grausame Mechaniken wie NSFW-Inhalte per Einstellung abschaltbar (Altersfreigabe).

## 2. Technik und Architektur

Der Simulationskern ist reines C# ohne Godot-Abhängigkeit; Godot ist nur Darstellung und Eingabe.

- E - Godot 4.7.1, .NET 10.0.11, C#, 2D.
- E - Simulationskern in eigenem Namespace. C#-Dateien liegen im Script-Ordner.
- E - Simulation ist tick-basiert und unterstützt Multicore. Godot liest nur Snapshots.
- E - Schichten: Daten ← Simulation ← Szenario ← Präsentation. Abhängigkeiten nur nach links. Die UI sendet Befehle (Command-Pattern) statt Methoden direkt aufzurufen.
- E - Inhalte sind Daten in YAML, nicht Klassen pro Eintrag, damit Modding möglich ist. Ein Editor folgt bei Bedarf.
- E - Kein Volk, keine Kultur, kein Profil und keine Zone ist im Code fest verdrahtet; Berechnungen wie die Heimatgebiete (Abschnitt 4) laufen beim Weltstart auf den geladenen Daten.
- O - Vorschlag: Das Spiel soll sehr modfreundlich werden. Ziel ist, dass ein Daten-Mod völlig fremde Inhalte einbringen kann, etwa Tiere mit Entwicklungsstufen, die durch die Welt ziehen, oder eine ganze Zivilisation, deren Entwicklungsstufen als eigene Kulturen auftreten.
- E - Kontinente und grobe Verteilung der Spezies sind fest. Ressourcen liegen teilweise zufällig, werden aber einmal mit festem Startwert erzeugt und liegen dann fest (Abschnitt 4).
- E - Zufall nur über seedbare RNG-Instanzen. Gleicher Seed ergibt gleiche Welt.

## 3. Zeit

Die Weltzeit ist ein `ulong`-Zähler in Sekunden seit Weltstart; Kalender und Anzeigen werden daraus berechnet.

- E - Feinste Auflösung: 1 Sekunde, nur wenn nötig (z. B. Kampf, Abschnitt 7). Sonst läuft die Zeit gröber, um den Spieler nicht zu verwirren.
- E - Kalender: 60 Sekunden, 60 Minuten, 20 Stunden pro Tag, 23 Tage pro Monat, 12 Monate (276 Tage pro Jahr). Ergebnis einer Physiksimulation.
- E - Setting orientiert sich am Mittelalter um das Jahr 1000. Jede Spezies bzw. Kultur hat einen eigenen Kalender für die Anzeige; intern gibt es eine Weltzeit.
- E - Zeitraffer über Monate, Jahre und Jahrzehnte sowie "bis zum nächsten Ereignis".
- E - Ein Simulations-Tick entspricht 1 Sekunde Weltzeit. Eine Kampfrunde dauert 6 Sekunden (Abschnitt 7).
- E - Der Spieler kann Zeit in Abschnitten von Tagen, Monaten und Jahren laufen lassen. Eine Partie kann 500 Jahre und länger dauern (Stammbaum, Abschnitt 6; Drachen werden rund 200 Jahre alt und wachsen entsprechend). Lange Abschnitte springen daher von Fälligkeit zu Fälligkeit, statt jede Sekunde einzeln zu rechnen.
- E - Die Vorsimulation beginnt bei Weltzeit 0. Das Spiel beginnt rund 1000 Jahre später in der fertigen Welt mit Städten, Charakteren und Geschichten (Abschnitt 4, 11); das genaue Startjahr kommt aus dem Szenario. So ist auch Vergangenheit (z. B. Geburt eines Drachen, der zum Start 150 Jahre alt ist) als positive `ulong`-Weltzeit darstellbar, und Szenarien können zu verschiedenen Zeiten in dieselbe Welt einsteigen.
- E - Jede Spezies hat einen eigenen Kalender mit eigener Epoche: der Weltzeit, zu der dessen Jahr 1 beginnt. Aufbau (Tage, Monate, Jahre) ist für alle gleich.
- E - Kalender kennen Daten vor ihrem Jahr 1 (wie "vor Christus"): Jahr 1 davor folgt direkt auf Jahr 1 danach, ein Jahr 0 gibt es nicht.
- E - Geschwindigkeit 1 ist Echtzeit: 1 Weltsekunde pro Echtzeitsekunde. Das Spiel startet pausiert.
- E - In der Ortsansicht steht die Zeit, bis der Spieler eine Aktion wählt (Reisen, Arbeiten, Rasten …). Dann läuft sie bis zum Ende der Aktion oder bis ein Ereignis sie unterbricht und steht danach wieder. Echtzeit läuft nur, wenn der Spieler sie über Play startet.
- E - Zeitraffer vorerst nur als Sprung: einen Abschnitt (fester Dauer ab jetzt: 1 Tag = 20 Stunden, 1 Monat = 23 Tage, 1 Jahr = 276 Tage) oder bis zum nächsten Ereignis, jeweils auf Anfrage. Danach gilt Pause. Gleichmäßige Stufen schneller als Echtzeit gibt es vorerst nicht.
- O - Vorschlag: Bis ein Weltereignislog existiert, ist „nächstes Ereignis“ die nächste Fälligkeit im Scheduler. Was später als Ereignis für den Spieler zählt (und Sprünge unterbricht), ist offen.
- E - Im Kampf läuft die Zeit in Runden (6 Sekunden) und steht, bis der eigene Charakter gehandelt hat (Abschnitt 7). Schlachten laufen ebenfalls in Runden zu 6 Sekunden, aber weiter, solange keine Gefechtszone auf den Spieler wartet (Abschnitt 7).
- E - Personen haben Start, Ziel und Aufbruchszeit statt einer laufend berechneten Position. Wo sie gerade sind, wird nur berechnet, wenn der Spieler sie anspricht oder sucht; die genaue Position ist für das Spiel kaum relevant.
- E - Reisen (z. B. zu Gebäuden der eigenen Stadt): Die Zeit läuft schnell bis zur Ankunft oder bis unterwegs etwas passiert. Wege von Minuten bis zu einer halben Stunde beeinflussen das Spielgefühl nicht, eine Partie dauert Monate.
- E - Systeme laufen in eigenen Takten (z. B. Bedürfnisse stündlich, Wirtschaft täglich, Diplomatie wöchentlich).
- E - Abarbeitung über eine nach Fälligkeit sortierte Liste, statt jedes Mal zu prüfen, was berechnet werden muss.
- E - Freie Kapazität wird genutzt, um Berechnungen vorzuziehen. Beispiel: Pro Tick werden 100 Personen berechnet; an einem Feiertag ist Kapazität frei, also rechnet das System Nachbardörfer vor. Vorgezogenes wird nicht unnötig neu berechnet.
- O - Wann vorgezogene Ergebnisse ungültig werden (z. B. Krieg, Seuche, Spielereingriff).

## 4. Welt und Karte

Die Welt ist fest und wird über mehrere Bitmaps beschrieben, aus denen Grenzen berechnet werden; es gibt keine Provinzen.

- E - Handgestaltete Welt, Karte ist WIP. Jedes Spiel beginnt in einer vorsimulierten Welt: Entweder wird sie beim Start neu vorsimuliert, oder man wählt die mitgelieferte, fertig vorsimulierte Welt. Weiterführen einer bestehenden Welt kommt später.
- E - Vorsimulation: Jedes Volk beginnt in seinem **Heimatgebiet**. Darin werden mehrere Startpunkte zufällig gewählt; dort entsteht je eine erste Stadt, und von dort baut die Simulation die Zivilisation auf. Nach rund 1000 Jahren steht das Heimatgebiet unter der Kontrolle des Volks, und es wirkt nach außen.
- E - Begriffe: **Heimatgebiet** ist das Gebiet eines Volks zu Beginn der Vorsimulation. **Startort** ist der Einstieg eines Szenarios (Punkt plus Sicht, Abschnitt 11).
- E - Heimatgebiete werden aus Mittelpunkt, Radius und Lebensraum-Profil je Volk über den Klimazonen berechnet (`lore/voelker/verbreitung.md`); Heimatgebiet ist das Kerngebiet der Berechnung. Einfluss- und Mischgebiet der Berechnung sind Vergleichswerte für das Ergebnis der Vorsimulation. Eine gemalte Ebene in der Größe der Weltkarte (4320×2160) legt sich darüber und hat Vorrang, wo sie bemalt ist. `voelkerkarte.png` ist ein Schaubild (Weltkarte plus 400 px Legende, mit Beschriftungen) und keine Datenebene.
- E - Das Lebensraum-Profil beschreibt das natürliche Habitat eines Volks, nicht wo es leben kann.
- E - Die Welt geht vor, die Völker passen sich an (Entscheidung 2026-12-06): Welt und Rohstoffe entstehen allein aus ihrer eigenen Logik (Geologie, Klima, Wasser), ohne Rücksicht darauf, wer wo lebt oder was ein Volk braucht. Die Völker müssen mit dem auskommen, was da ist. Wünsche an ein Volk (etwa Obsidian bei den Draconicnaga) sind Wünsche an das Volk, nicht an die Welt: Würde ein Volk an einem fehlenden Rohstoff wirklich scheitern, entsteht es woanders (Mittelpunkt und Heimatgebiet verschieben); Biologie und Lage der Völker geben nach, nicht die Welt. Vorgaben einzelner Fundorte (`sites` in `lore/vulkanvorgaben.yaml`) gibt es während des Aufbaus nicht; erst wenn die Welt fertig ist, kann man sie gezielt und sparsam nachsehen.
- E - Der Planet dreht sich wie die Erde. Die Windrichtung folgt Windgürteln nach Breitengrad (Passate aus Osten, Westwinde in mittleren Breiten, polare Ostwinde), die Windstärke kommt aus den 96 Monatsaufnahmen (12 Monate × 8) der Klimasimulation.
- O - Vorschlag: Die Vorsimulation muss nicht reproduzierbar sein. Ein fester Seed entfällt, wenn sie dadurch auf mehreren Kernen schneller läuft; das Spielgefühl sichern die festen Heimatgebiete und die Startbedingungen der Szenarien (Abschnitt 11).
- O - Dauer der Vorsimulation: Sie soll auf einem aktuellen System in Grenzen bleiben, konkretes Budget offen. Die mitgelieferte Welt trägt eine Version und wird bei Änderungen an Simulation oder Daten neu erzeugt.
- E - Die Weltkarte zeigt nur Hauptflüsse (aus der Klimasimulation). Ein Fluss ist schmaler als eine Zelle: Die Ebene speichert seinen Verlauf als Linie und seine Größe als Klasse, nicht seine gezeichnete Breite. Bäche und Teiche haben keinen Einfluss auf die Welt; sie werden erst beim Betreten einer Gegend zufällig mit platziert.
- O - Vorschlag: Trockenflüsse in Steppe und Wüste: Flussbetten, die nur in der Regenzeit Wasser führen (Oasen, Sturzfluten, Handelswege entlang der Täler).
- E - Einzelne Flussläufe dürfen von Hand vorgegeben werden (`lore/flussvorgaben.yaml`), z. B. der Strom vom Regenwald durch die Wüste in die Bucht im Süden des Ostkontinents.
- O - Vorschlag: Ein einmaliger, riesiger Wasserfall als Naturwunder, von Hand gesetzt. Ort offen (`lore/welt_konfiguration.md` Abschnitt 7).
- E - Zwei Hauptkontinente (West, Ost), Inseln, offenes Meer, Polareis im Norden.
- E - Mehrere Bitmaps sagen, was wo ist. Grenzen werden daraus berechnet.
- E - Kulturen liegen auf einer eigenen Karte und sind fluide.
- E - Gebietsarten: Kerngebiet, Einflussgebiet, Mischgebiet zweier Kulturen, Wildnis.
- E - Ortsgraph statt Raster: Welt → Region → Siedlung → Ort (z. B. Hütte, Koboldhöhle, Marktplatz). Bewegung zwischen Knoten kostet Zeit. Es gibt kein Raster zum Laufen, weder in Städten noch draußen; ein Raster gibt es nur im Kampf und in Dungeons (Abschnitt 7).
- E - Orte haben eine Lage: Koordinaten in Metern innerhalb ihrer Siedlung bzw. Region, Siedlungen liegen auf einem Spielfeld der Weltkarte. Verbindungen sind Kanten im Ortsgraphen (so entstehen Mauern, Flüsse, Brücken ohne Raster); die Länge einer Kante ergibt sich aus den Koordinaten, ein Faktor je Kante bildet Treppen, Sumpfpfade u. Ä. ab.
- E - Reisezeit = Weglänge ÷ Geschwindigkeit der Person (Spezies, Größe, Last).
- E - Wird eine Reise abgebrochen (vom Spieler oder durch ein Ereignis), entsteht an der berechneten Stelle ein vorübergehender Ort („auf dem Weg nach …“). Seine Ortsart kommt vom Gelände (in der Stadt z. B. Gasse, draußen aus den Werten des Spielfelds). Dort spielt das Ereignis; danach geht es weiter, zurück oder zu einem neuen Ziel. Ist niemand mehr dort, verschwindet der Ort.
- E - Jede Ortsart hat generische Hintergrundbilder in einem eigenen Ordner (`resources/locations/<ortsart>/`). Liegen mehrere darin, wählt der Ort eines fest über seine ID (gleicher Ort, gleiches Bild). Fehlen sie, wird das als Error geloggt, ohne Ersatzbild.
- O - Varianten der Hintergrundbilder je Kultur, Tageszeit oder Jahreszeit.
- O - Vorschau einer Stadt aus der Vogelperspektive (Bild mit den Orten an ihren Koordinaten), nur zur Orientierung.
- E - Spielfeld: Der Spieler wählt einen Pixel der Karte 8192 × 4096 (Raster der Heightmap) und beginnt dort. Ein Pixel ist am Äquator rund 4,9 × 4,9 km (≈ 24 km²) und wird polwärts schmaler (bei 60° Breite halb so breit). Siedlungen und Orte liegen im Ortsgraph unterhalb dieser Auflösung.
- E - Weltdaten (Klima, Flüsse, Gestein, Lagerstätten, Bodenfeuchte, Böden, Pflanzen) liegen auf einem gemeinsamen, kleineren Raster 2160 × 1080 (eine Zelle ≈ 18,5 km am Äquator). Jede Ebene hat dieselbe Größe, jede Zelle hat für jedes Material, jeden Boden und jede Pflanze einen Wert. Feiner gibt es die Klimadaten nicht.
- E - Wird ein Spielfeld gewählt, berechnet das Spiel seine Werte aus den umliegenden Zellen der Weltdaten (Mittelwert bzw. Interpolation) und überträgt sie als Eintrag in die Spielwelt. Was im Feld konkret liegt (Erzader, Bach, Wäldchen), wird erst dort gesetzt.
- E - Verfahren für die Werte des Spielfelds: bilinear zwischen den vier umliegenden Zellen, aber nur über Zellen derselben Art wie das Feld (Land bzw. Wasser); die Gewichte der übrigen werden auf sie verteilt, damit das Meer Küstenfelder nicht verarmt. Kategorien (Klimazone, Köppen-Klasse, Gesteinsraum, Hauptboden, Fluss) bekommt das Feld nach dem größten Gewicht. Kein Zufall: gleiches Feld, gleiche Werte. Ob ein Feld Land oder Wasser ist, sagt die Meermaske in voller Auflösung (8192 × 4096). Die Ebenen bleiben gepackt im Speicher und werden für ein Feld nur so weit entpackt wie nötig.
- O - Vorschlag: Liegt keine der vier Zellen auf derselben Art (Insel oder Bucht kleiner als eine Zelle), gilt die nächste Zelle dieser Art bis 10 Zellen (rund 185 km) Abstand; weiter weg hat das Feld keine Werte.
- O - Wie die Spielwelt das Feld aus den Werten aufbaut (was konkret darin liegt) und was davon im Weltzustand gespeichert wird.
- O - Die angezeigte Weltkarte (`resources/maps/weltkarte.png`) hat 4320 × 2160, das Spielfeldraster 8192 × 4096; die Auswahl rechnet zwischen beiden um.
- E - Ressourcen (Gestein, Lagerstätten, Böden, Pflanzen) werden von Werkzeugen in `tools/` einmal mit festem Startwert erzeugt und liegen dann fest; sie werden nicht je Spiel neu verteilt. Verfahren: `lore/welt_konfiguration.md` Abschnitte 8–12, Inhalte: `lore/materialien_und_boeden.md`, `lore/pflanzen.md`.
- E - Lagerstätten sind endlich (Entscheidung 2026-12-11): Was abgebaut wird, fehlt danach im Vorkommen. Neue entstehen im Spielzeitraum nicht; Torf wächst rund 1 mm im Jahr, Kohle und Öl brauchen Millionen Jahre.
- E - Lagerstätten haben eine Tiefe in Metern (Spanne von–bis), die Technik eine erreichbare Tiefe; daraus folgt die Abbaustufe: auflesen und waschen, Tagebau, flacher Schacht, tiefer Schacht mit Wasserhaltung, Bohren. Ein Vorkommen erschöpft sich von oben nach unten, danach muss tiefer gegraben oder weitergezogen werden. Rechenweg (Überdeckung und Art der Lagerstätte): T-132.
- E - Als Zwischenschritt bekommt jede Landzelle einen **Gesteinsraum** (geologische Herkunft, z. B. altes Vulkangebiet oder uralter Kontinentkern). Er bestimmt, welche Gesteine und Lagerstätten zusammen auftreten. Gesteinsräume sind keine Gebiete im Spiel und haben mit Grenzen nichts zu tun. Die Zuordnung erfolgt je Gebirgskette von Hand.
- E - Natur-Ebenen: Klimazonen, Köppen-Klassen, Flüsse, Gesteinsräume, Gestein, Lagerstätten, Bodenfeuchte, Böden, Pflanzen.
- E - Vulkane sind einzelne Punkte mit Lage, Höhe, Art (Schichtvulkan, Schildvulkan, Caldera) und Zustand (aktiv, ruhend, erloschen). Ein Werkzeug setzt sie nach geologischen Regeln (aktive Küstenbögen hinter einem Graben, Hotspots mit ihren Spuren, Hotspot auf dem Festland, Grabenbruch, erloschene Bögen); einzelne dürfen von Hand ergänzt, verschoben, gestrichen und benannt werden (`lore/vulkanvorgaben.yaml`). Verfahren: `lore/welt_konfiguration.md` Abschnitt 4 (Vulkane).
- O - Vorschlag: Der Zustand der Vulkane steht zum Spielstart fest; Ausbrüche kommen später als Ereignisse. Offen, ob sich der Zustand in der Vorsimulation ändert.
- O - Vorschlag: Unterseeische Vulkane (Rücken, Tiefseeberge) sind keine Vulkane im Spiel, solange niemand im Meer lebt (Wasservölker, Meerestiefe).
- O - Weitere Bitmap-Layer (z. B. Spezies, Kultur, Reiche).

**Zielwerte:** Wunschergebnisse der Erzeugung, keine Regeln.

- O - Vorschlag: Seltenheit als flächengewichteter Anteil der Landzellen mit Vorkommen: sehr häufig über 20 %, häufig 5–20 %, mittel 1–5 %, selten 0,1–1 %, sehr selten 0,01–0,1 %, extrem selten unter 0,01 % (einzelne Fundorte weltweit). Einzelne Materialien mit eigener Richtung, z. B. Zinn (siehe nächster Punkt).
- O - Vorschlag: Zinn ist knapp und teuer wie auf der Erde (grob 10–20 Reviere weltweit, Klasse sehr selten), aber über Handelsketten für jedes Volk erreichbar: nur einzelne Völker weiter als 3000 km (Stand 2026-12-06 nach T-136: 19 Reviere, 0,088 % des Landes; 26 von 53 Völkern weiter als eine Monatsreise, 15 weiter als 2000 km, 9 weiter als 3000 km und damit über dem Ziel; die fernen Völker liegen dort, wo es kein granitreiches Gebirge gibt, vor allem die Urodak; T-128, T-136). Die Reviere unterscheiden sich in der Ergiebigkeit.
- E - Böden (vorherrschend, Anteil der Landfläche): Schwarzerde 2–3 %, Braunerde nicht über rund 22 %.
- E - Mittlere Fruchtbarkeit der Böden um 2,5 (flächengewichtet, Skala 0–5), etwas fruchtbarer als die Erde (Stand 2026-10-24: 2,47).
- E - Grundbedürfnisse (Nahrung, Holz oder Brennmaterial, Faser) müssen nicht überall aus heimischen Pflanzen kommen. Es gibt Ersatz (Papier aus dem Holz irgendeines Baums, Kleidung aus Tierhäuten) oder Handel. Fehlstellen loggt das Werkzeug je Region; reicht das nicht, wird die Pflanzenliste ergänzt (2026-10-25).
- O - Was eine Region im Ortsgraph ist und welche Daten sie trägt.
- O - Startort von Szenario 1 auf dem Ostkontinent.

## 5. Völker und Fauna

Rund 70 Spezies in 16 Kulturgruppen, von drachenartigen Riesen bis zu Feenvölkern; die Fauna besteht aus prähistorischen Tieren.

- E - Spezies ist Biologie. Eine Reproduktionstabelle legt fest, welche Spezies gemeinsam Nachkommen haben können. Das gilt nicht automatisch innerhalb einer Kulturgruppe.
- E - Die Völker stammen von Tierlinien ihrer Heimat ab, die Götter zu denkenden Völkern erhoben haben (Erhebung, Abschnitt 1). Die Vorfahren-Linien der Fauna sind dieses Ausgangsmaterial.
- E - Kulturgruppen sind grobe Zusammenschlüsse, die sich aus den Regionen ergeben haben. Kulturen sind fluide (Karte, Abschnitt 4).
- E - Jede Person hat eine Spezies und eine Kultur. Kulturwandel über Generationen ist möglich und eine Konfliktquelle.
- E - Jede Spezies hat eigene Präferenzen, die Siedlungen prägen und Konflikte auslösen (Abschnitt 9).
- E - Die Völker einer Kulturgruppe leben nahe beieinander und ergänzen sich, können aber auch eigene Städte bauen. Siedlungen sind daher von einem Volk, von einer Kulturgruppe oder multikulturell bewohnt; was davon entsteht, ergibt sich in der Vorsimulation.
- E - Wer zuzieht, bringt seine Kultur mit und beeinflusst die Siedlung (Präferenzen, Gebäude, Bräuche), auch die des Spielers (Abschnitt 9).
- E - Größenklasse, Lebensdauer und Ernährung wirken auf Gebäude, Nahrungsbedarf, KCAL und Generationenfolge.
- E - Mystische Wesen (z. B. Drachen) sind benannte Individuen mit Namen und Geschichte aus der Vorsimulation.
- E - Eine Liste der Pflanzen und Tiere stattet die ganze Welt aus: Keine Klima- oder Vegetationszone bleibt ohne Leben, und jede Ressource (z. B. Leinen aus Flachs) hat eine Quelle, die irgendwo wächst bzw. lebt.
- E - Pflanzen sind an Regionen gebunden, damit Handel zwischen den Regionen lohnt: Jede Pflanze hat eine Heimat aus einer oder mehreren der 7 Regionen (Grenzen vom Entwickler gezeichnet, `lore/regionen.yaml`, `lore/regionen_grenzen.png`). Nur eine kleine Grundflora wächst weltweit (Schilf, Weide, Birke, Moose …); verwandte Formen in allen Regionen sind Linien mit eigener Variante je Region (2026-10-25).
- E - Kulturpflanzen lassen sich außerhalb ihrer Heimat anbauen, wenn jemand sie dorthin bringt, so wie Knollenfrüchte über das Meer in neue Länder kamen. Die Natur-Ebene zeigt nur die natürliche Verbreitung.
- O - Wie Anbau außerhalb der Heimat abläuft (Saatgut, Wissen, Dauer, Eignung des Orts) und ob er schon in der Vorsimulation geschieht. Breitet sich in 1000 Jahren Vorsimulation alles aus, verliert der Handel seinen Reiz.
- O - Regeln, damit Bestände in der Simulation nicht zusammenbrechen (Nachwachsen, Mindestbestände, Wanderung).
- E - Fauna: prähistorische Tiere als Gegenstück zu den Anthro-Spezies. Sie liefern Rohstoffe wie Fleisch, Fell, Leder und Wolle (z. B. Wollmammut, Wollnashorn).
- O - Konkrete Werte je Spezies (Größenklasse, Lebensdauer, Ernährung).
- E - Die Lebenserwartung im Steckbrief einer Rasse ist das Alter, das ihre Biologie gut erreicht, kein Durchschnitt. Viele sterben früher; bei den Odonata etwa überleben manche Erwachsene das erste Jahr nicht.
- E - Ausarbeitung je Kulturgruppe in `lore/voelker/<kulturgruppe>.md` (Gemeinsame Grundlage, Rassen, Zivilisation); bisher DRACONIK, KATARU, VESKRAL, HYRAX, TARPAN, NAGALITH, HUMANIC, RUMINAN, MERMAN, URODAK. Der Rest steht noch in `lore/Races V3.odt`.
- E - Draconik wechseln ihr Geschlecht im Lauf des Lebens (`lore/voelker/draconik.md`). Das Geschlecht einer Person ist damit veränderlich, und eine Person kann bei verschiedenen Kindern Mutter und Vater sein (Abschnitt 6).
- O - Aufteilung RUMINAN.
- O - Spezies außerhalb ihres Kulturgebiets auf der Karte (WIP): Kitsune, Husky.
- O - CORALOR vorerst gestrichen (2026-10-23): Ein Jägervolk zwischen Land und Wasser wird später neu gedacht. Die alten Texte stehen nur noch in `lore/Races V3.odt`.
- O - RODINI gestrichen (2026-10-24): Ohne eigenen Kern; an ihre Stelle tritt URODAK, eine spielbare Lurchkultur, die mit lebendem Gewebe baut und weiteren Rassen einen Einstieg gibt (`lore/voelker/urodak.md`). Die alten Texte stehen nur noch in `lore/Races V3.odt`.

O - Nagaji (Abschnitt 9, Währung) fehlen in der Tabelle: eigene Spezies, Fauna oder anderer Name für eine NAGALITH-Spezies?

| Kulturgruppe | Spezies |
| --- | --- |
| HUMANIC | Human, Elf, Dwarf, Gnome |
| FEYLIN | Halfling, Changeling, Pixie |
| FENNARI | Wolfkin, Husky, Shepherd, Kitsune, Fennec |
| TARPAN | Equus, Asinus, Hippotigris |
| RUMINAN | Bovinea, Cervinae, Capreolinae, Saola |
| URODAK | Axolotl, Anuran, Salamander, Newt |
| VESKRAL | Girtablilu, Araneae, Mantodea, Odonata |
| NAGALITH | Reptilid, Serathi, DraconicNaga, Lamia, Viper |
| KATARU | Pantherine, Serval, Acinonyx, Caracal |
| HYRAX | Gnoll, Jackal, Bat, Cristatus |
| GOBLIN | Goblin, Hobgoblin |
| DRACONIK | Dragonkin, Kobold, Felbold |
| TENGU | Gryphon, Owl, Harpy, Falcon |
| BRUTAHK | Giant, Goliath, Ursine |
| MERMAN | Mermaid, Siren, Undine, Cecaelia (dazu Leviathan als mystische Wesen) |

**Zielwerte:** Wunschergebnisse der Simulation, keine Regeln. Sie dienen als Prüfwert beim Abstimmen und stehen nicht in der Lore.

- O - Vorschlag: Etwa 1 % der Draconik können fliegen (grobe Richtung).
- O - Vorschlag: Nach rund 1000 Jahren Vorsimulation steht das Heimatgebiet unter Kontrolle des Volks, es gibt 5–6 Reiche und Einfluss über das Heimatgebiet hinaus, ungefähr wie Einfluss- und Mischgebiet der Berechnung (Abschnitt 4). Offen: 5–6 Reiche je Volk oder je Kulturgruppe. Ergibt sich aus Flug ab Stufe 8 (`lore/voelker/draconik.md`, Abschnitt 7), nicht aus einer festen Quote.

## 6. Personen, Charaktere, Stammbaum

Der Spieler steuert eine Party aus beliebigen Personen und pflegt einen lesbaren Stammbaum.

- E - Party: bis zu 6 Charaktere, unabhängig von Familie. Aufnahme per Entscheidung des Spielers, jede intelligente Spezies möglich.
- E - Nicht gesteuerte Partymitglieder bleiben eigenständig, verfolgen eigene Ziele oder gegebene Aufgaben und können jederzeit übernommen werden.
- E - Stirbt ein Herrscher, hat das Folgen für das Reich (Nachfolge, Dynastie). Mitglieder der eigenen Dynastie, Kinder und ausgesandte Personen sterben wie alle anderen; die Vorteile von Spielercharakteren (Abschnitt 1, 7) haben sie nur, wenn sie in der Party sind. Dieses Risiko trägt der Spieler.
- E - Person-Felder: ID (nie wiederverwendet), Name, Geschlecht, Spezies, Kultur, Geburt und Tod (Weltzeit), Eltern, Kinder, Partner, Level und Attribute, KCAL-Reserve, Merkmale, Ort, Zugehörigkeit, Flag Spielercharakter.
- E - Eltern, Kinder und Partner sind gegenseitig per ID verlinkt.
- E - Der Stammbaum ist lesbar, inklusive Verstorbener.
- E - NPCs haben ebenfalls einen Stammbaum. Er wird erst generiert, wenn der NPC wichtig wird.
- O - Was "Stammbaum verwalten" konkret bedeutet (Ehen arrangieren, Erben bestimmen, Ausbildung, Titel).

## 7. RPG-Regeln, Party, Dungeons

Alles hat ein Level von 0 bis 30 (30 = gottgleich); Proben sind W20 plus Level, wie in klassischen Pen-and-Paper-Rollenspielen.

- E - Level haben: Personen, Kreaturen, Gegenstände, Zauber, Städte.
- E - Probe: W20 + Level + Modifikatoren ≥ SG. Der SG leitet sich ebenfalls aus einem Level ab.
- E - Voller Level-Bonus. Ein Drache Stufe 15 überrennt Bauern Stufe 1. Schlachten können mehrere hundert Beteiligte haben; wer nicht weiß, wogegen er kämpft, riskiert ein Massaker.
- E - Die Stufe ist die Verbindung zur mystischen Welt und gibt übernatürliche Fähigkeiten.
- E - Eine eigene Stufenschranke gibt es nicht; sie folgt aus Abwehr und Erfolgsgraden (Entscheidung 2026-12-15). Die Abwehr enthält das Level des Ziels. Erreicht selbst eine natürliche 20 nur einen kritischen Fehlschlag, bleibt nach der Verbesserung ein Fehlschlag: Ein Schwert einer Person der Stufe 1 kann einer Person der Stufe 30 daher nichts anhaben, auch wenn diese sich treffen lassen will. Bei kleinerem Abstand trifft nur noch die natürliche 20 (Beispiel: Bauer mit +7 gegen Abwehr 30 trifft mit 5 %). Technik erhöht die Wirksamkeit deutlich, garantiert aber nie den Treffer gegen ein weit höheres Level.
- E - Kampf in Runden zu 6 Sekunden, auf einem Quadratraster. Hexagon wäre schöner, passt aber nicht zu rechteckigen Räumen und Gebäuden.
- E - Charaktere ziehen als Party (Abschnitt 6) in Dungeons.
- E - Ein zentraler, seedbarer Würfeldienst. Jeder Wurf wird auf Debug geloggt. Auf Statistik-Ebene (Abschnitt 10) wird mit Wahrscheinlichkeiten statt Würfen gerechnet.
- E - Gruppenregel: Gruppen gleichen Typs ohne Namen würfeln nicht einzeln. Treffer = Anzahl × Trefferwahrscheinlichkeit gegen die Abwehr (mit den Erfolgsgraden); den Bruchrest entscheidet der Würfeldienst (0,5 Treffer ergeben mit 50 % einen). Kritische Treffer gehen anteilig ein. Schaden = Treffer × Durchschnittsschaden, kritische doppelt. Dieselbe Formel gilt in der Gefechtszone, in der Schlacht und auf Statistik-Ebene (Abschnitt 10). Benannte Personen und die Party würfeln immer einzeln. Die Schranke bleibt erhalten: 10 Bauern, die eine 20 brauchen, landen 0,5 Treffer pro Runde. Ob die Formel trägt, zeigt der erste Testkampf.
- E - Vier Erfolgsgrade: Ergebnis ≥ SG + 10 kritischer Erfolg, ≥ SG Erfolg, ≤ SG − 10 kritischer Fehlschlag, sonst Fehlschlag.
- E - Rettungswurf gegen Schaden: kritischer Erfolg kein Schaden, Erfolg halber Schaden, Fehlschlag voller Schaden, kritischer Fehlschlag doppelter Schaden.
- E - Eine natürliche 20 verbessert, eine natürliche 1 verschlechtert den Erfolgsgrad um eine Stufe. Gerundet wird immer abwärts (z. B. halber Schaden).
- O - Attribute, Fertigkeiten.
- O - Herkunft der Dungeons (handgebaut oder generiert), Darstellung des Rasterkampfs im Textadventure.

**Angriff, Abwehr, Schaden** (Entscheidung 2026-12-15)

- E - Angriff: W20 + Level + Fertigkeit + Trefferbonus der Waffe + Modifikatoren gegen die Abwehr des Ziels.
- E - Abwehr = 10 + Level + Ausweichen bzw. Parade und Schild + Rüstungsanteil gegen die Schadensart des Angriffs. Ein Fehlschlag schließt ein, dass der Treffer an der Rüstung abprallt. Rüstung zieht keinen festen Wert vom Schaden ab, denn ein fester Abzug macht sie je nach Zahlen nutzlos oder unverwundbar.
- E - Schadensarten mindestens Schnitt, Stich und Wucht.
- E - Der Durchschlag der Waffe senkt nur den Rüstungsanteil der Abwehr, höchstens bis 0, nie Level oder Ausweichen. Technik besiegt Material, die Stufe bleibt mystisch. Natürlicher Schutz (Schuppen, Chitin) zählt als Rüstungsanteil.
- E - Schaden kommt ohne Abzug durch; ein kritischer Treffer verdoppelt ihn (Erfolgsgrade oben).
- O - Vorschlag: HP aus Größenklasse plus Level × Konstitution. Große Kreaturen haben dadurch eine hohe Grundlage, Masse kratzt sie nur an. Hängt an den Attributen.
- O - Weitere Schadensarten (Geschoss als eigene Art, Feuer, Magie).

**Waffen**

- E - Jede Waffe hat eigene Werte in den Daten: Trefferbonus, Durchschlag, Schaden, Schadensart, Reichweite, Ladezeit in Runden, Übungsbedarf, Gewicht und weitere nach Bedarf. Eine Technologiestufe als Bonusleiter gibt es nicht (passt auch nicht zu Rezepten ohne festen Baum, Abschnitt 9); Fortschritt zeigt sich in den Werten. Eine frühe Steinschlosspistole hat schwächere Werte als ein ausgereiftes Gewehr.
- E - Die Werte bilden die Eigenart ab, keine Rangfolge. Beispiele: Eine Armbrust trifft nicht besser als ein Bogen, durchschlägt aber mehr, braucht weniger Übung und lädt langsamer. Frühe Feuerwaffen treffen schlechter als ein Bogen, durchschlagen fast alles, laden 5–10 Runden und brauchen kaum Ausbildung. Dass schwere Rüstung mit den Feuerwaffen an Wert verliert, folgt daraus von selbst.
- O - Konkrete Werte je Waffe.

**Rüstung**

- E - Rüstung = Bauart × Material × Qualität. Die Bauart legt das Profil je Schadensart fest (gesteppt, weiches Leder, gehärtetes Leder, Schuppen, Lamellen, Kette, Brigantine, Platte; Helm und Schild getrennt). Das Material skaliert das Profil nur. Die Qualität ist das Level des Gegenstands (Schmied, Werkzeug, Abschnitt 9). Stahl macht Kette besser als Eisen, ändert aber nicht, dass Kette gegen Stich schwächer ist als gegen Schnitt.
- E - Rüstungen lassen sich schichten (z. B. Gambeson, Kette, Platte). Die beste Schicht zählt je Schadensart voll, weitere nur zum Teil, mit Obergrenze. Lasten (Gewicht, Abzug aufs Ausweichen, Hitze, KCAL) addieren sich voll.
- E - Rüstung kostet: Gewicht und Hitze belasten Ausdauer und KCAL, abhängig vom Klima am Ort. Der Materialbedarf wächst mit der Körperoberfläche (Größenklasse).
- E - Natürlicher Schutz der Spezies (Schuppen, Chitin, Fell und Fett) ist Grundschutz; darüber passt nur, was der Körper zulässt.
- E - Zinn allein taugt nicht für Rüstung, erst mit Kupfer als Bronze. Reines Kupfer ist weich und schützt schlecht.
- O - Vorschlag: Weitere Schichten zählen zur Hälfte, gerundet abwärts.
- O - Vorschlag: Genietete oder gestoßene Kette als Eigenschaft von Bauart bzw. Qualität: Gestoßene Kette hält Stiche kaum, genietete mit Gambeson darunter meist. Ahle, Panzerstecher und schlanke Pfeilspitzen spreizen Ringe auf (hoher Durchschlag gegen Kette).
- O - Trefferzonen der Rüstung (Kopf, Rumpf, Glieder).

**Wunden und permanente Verletzungen**

- E - Personen haben einen Körperbau mit Gliedmaßen je Spezies und können Gliedmaßen verlieren.
- E - Im Kampf werden keine Körperteile verfolgt, nur HP und eine knappe Trefferliste je Person (Schadensart, Höhe, Erfolgsgrad). Das Wundbild entsteht erst, wenn jemand die Person ansieht, deterministisch aus Seed und Trefferliste; bei Toten erst beim Untersuchen oder Plündern und nur als Beschreibung. Es muss plausibel sein, nicht genau. Einmal erzeugt, bleibt es bestehen; bei Überlebenden hat es Folgen (Heilung, Narben, ohne Hand keine Zweihandwaffe).
- E - Permanente Verletzungen von Spielercharakteren regelt eine Einstellung je Spielstand (Abschnitt 12) in vier Stufen: (1) nie; (2) jede einzeln mit Warnung, annehmen oder ablehnen; (3) leichte immer, bei schweren (Verlust einer Gliedmaße o. Ä.) Nachfrage; (4) alle. Standard ist Stufe 3. Die Zeit steht bis zur Entscheidung.
- E - Ablehnen macht aus der Verletzung eine sehr schwere Wunde, die heilen kann. Ist die permanente Verletzung die Alternative zum Tod (Beispiel: auf 0 HP, Treffer am Arm), heißt Ablehnen Tod. Ein tödlicher Treffer bleibt tödlich, in jeder Stufe.
- E - Die Einstellung gilt für Spielercharaktere und Partymitglieder, nicht für die eigene Dynastie, Kinder oder ausgesandte Personen (Abschnitt 6).
- O - Vorschlag: In Stufe 1 gilt bei „Verlust oder Tod“ ohne Nachfrage der Tod.

**Gefecht und Schlacht**

- E - Gefecht (Party, Dungeon): Quadratraster mit Feldern zu 1,5 m, Initiative, Runden zu 6 s; die Zeit steht bis zum Zug des eigenen Charakters.
- E - Jeder hat drei Aktionen pro Runde. Bonusaktionen oder Ähnliches gibt es nicht, sie verwirren nur. Handlungen kosten eine, zwei oder drei Aktionen.
- E - Jede Person hat eine Reaktion pro Runde außerhalb des eigenen Zugs, solange sie nicht überrascht ist. Beispiele: den bereits gehobenen Schild in die richtige Richtung schieben; einen Nahkampfangriff gegen jemanden, der in Reichweite wegläuft, sich ungeschickt bewegt oder im Nahkampf zaubert oder schießt.
- E - Schlacht: Einzelpersonen mit Position in Metern, ohne Raster, ausgewertet in Runden zu 6 s; die Darstellung interpoliert dazwischen und zeigt einfache Formen. Truppen bewegen sich nach einem Befehl nach und nach dorthin, nicht alle zugleich, und handeln ohne neuen Befehl selbstständig (Moral, Anführer).
- E - Befehle liegen auf einer Zeitachse: Der Spieler plant (z. B. „Schleuderer werfen“, 30 s später „Speerträger rücken vor“), sein Charakter gibt sie aus (Rufen, Horn, Fahne, Bote kostet Runden), die Übermittlung dauert je nach Mittel, und der Verband setzt sie nach Drill und Moral um. Befehle sind Einträge im Scheduler mit Fälligkeit.
- E - Steht die Party in einer Schlacht, wird um sie eine Gefechtszone abgewickelt: rundenbasiert mit Initiative und Raster, die Schlacht läuft außen herum weiter. Solange die Zone auf den Zug eines gesteuerten Charakters wartet, steht auch die Schlacht. Die Zone hat einen festen Radius; in einem Gebäude ist das ganze Gebäude die Zone. Wer zu Beginn einer Runde hineinkommt, bekommt einen Platz in der Initiative, wer sie verlässt, fällt an die Schlacht zurück. Liegen Partymitglieder weit auseinander, gibt es mehrere Zonen.
- E - Wege zu kritischen Personen in der Schlacht laufen wie jede Bewegung dort (Weg, Geschwindigkeit, Gefahr); ob sie möglich sind, ergibt sich daraus.
- E - Schlachten ohne Spielercharakter vor Ort (fremde Reiche, Vorsimulation) laufen statistisch (Abschnitt 10).
- O - Vorschlag: Radius der Gefechtszone 20 Felder (30 m).
- O - Vorschlag: Fernbeteiligte: Wer in dieser Runde auf ein Partymitglied schießt oder von einem beschossen wird, bekommt ohne Raster an seiner Meterposition einen Platz in der Initiative; eine Gruppe gleichen Typs zählt als ein Eintrag (Gruppenregel). So bleibt die Initiative auch bei Reichweiten von hunderten Metern klein.
- O - Vorschlag: Übermittlung von Befehlen: Ruf und Horn sofort in Hörweite, Fahne bei Sicht, Bote nach Weg und Geschwindigkeit, später Signalfeuer, Telegraf, Feldtelefon. Technik verkürzt Befehlswege.
- O - Vorschlag: Auch Meldungen brauchen Zeit. Der Spieler sieht die Schlacht so, wie sein Charakter sie kennt (eigene Sicht, eingehende Berichte, letzte bekannte Positionen). So entsteht der Nebel des Krieges ohne eigene Regel, und der Herrscher wägt Nähe zur Front gegen die Gefahr ab.
- O - Vorschlag: In Schlachten werden Würfe zusammengefasst je Verband und Runde geloggt, Einzelwürfe nur für benannte Personen.

**Befehle und Seekampf** (Entscheidung 2026-12-15)

- E - Befehle gibt es als Einzelbefehl, als Plan (Folge mit Bedingungen, z. B. Abstand halten, folgen, beim Entern des Flaggschiffs längsseits gehen) und als Ermessen (der Anführer handelt selbst nach Level und Merkmalen). Pläne reichen beliebig weit über die Runde hinaus und laufen weiter, während der Spieler in einer Gefechtszone kämpft, etwa gegen Enterer.
- E - Befehle können abweichend ankommen. Der Empfänger legt eine Probe ab, deren SG aus Entfernung und Übermittlungsmittel folgt: kritischer Erfolg früher und sauber, Erfolg wie befohlen, Fehlschlag verspätet oder ungenau, kritischer Fehlschlag missverstanden.
- E - Einen Befehl auszurufen kostet je nach Umfang eine bis drei Aktionen. Drei Aktionen reichen für einen komplizierten Befehl, auch einen ganzen Plan von der Schlachtkarte: in 6 Sekunden formuliert und übergeben, ab der nächsten Runde wird er weitergegeben. Wer abgelenkt ist (z. B. im Nahkampf), bringt einen Befehl nicht so einfach heraus.
- E - Seekampf: Der Spieler zeichnet Kurse für seine Schiffe als Befehle auf der Zeitachse. Pläne der Gegner (z. B. die Bahn eines angreifenden Drachen) sieht er vorher nicht.
- E - Wind, Wendekreis und Trägheit werden schon beim Setzen eines Kurses berücksichtigt, ebenso beim Entsenden von Truppen. Was physikalisch nicht geht, lässt sich nicht setzen; der Kurs endet an der Grenze. Wie der Kurs am Ende tatsächlich verläuft, sieht der Spieler vorher nicht (keine Vorschau des erwarteten Kurses, sonst ändert er den Wunsch, bis die Vorschau passt).
- E - Feuer breitet sich nach dem Aufbau des Schiffs aus (Vorlage je Schiffsart). Ein Feueratem über den Bug setzt die Front in Flammen; erreicht das Feuer bestimmte Punkte wie die Pulverkammer, explodiert das Schiff, auch unerwartet. Danach ist das Schiff verloren; retten lassen sich nur einzelne Personen (Wunder, Abschnitt 1).
- E - Personen an Bord befinden sich in Bereichen (Oberdeck, Takelage, Geschützdeck, Laderaum). Flächenangriffe wie ein Feueratem treffen die Bereiche, die sie erreichen, mit Rettungswurf; wer unter Deck ist, hat Deckung.
- E - Nach einer Runde lässt sich ein Schiff anklicken: grober Zustand und was der eigene Charakter sehen kann, mit Gottessicht (Abschnitt 1) jedes Crewmitglied, wer gefallen ist, der Zustand der Geschütze und das zerstörte Material.
- E - Entern ist eine Gefechtszone auf dem Deck (Raster 1,5 m); man zoomt hinein und kämpft dort.
- O - Vorschlag: Ablenkung als Probe: Wer im Nahkampf steht oder getroffen wurde, legt für einen Befehl eine Probe ab; ein Fehlschlag kostet die Aktionen oder verstümmelt den Befehl.
- O - Vorschlag: Weitere Einflüsse auf den SG der Befehlsprobe: Lärm, Drill, Moral.
- O - Vorschlag: Ob ein Schiff seinen Kurs hält, entscheidet eine Probe des Steuermanns mit den Erfolgsgraden; Segler kreuzen gegen den Wind (Windgürtel und Windstärke, Abschnitt 4), Galeeren rudern und ermüden.
- O - Später: Das Spiel erklärt, warum ein Kurs an der Grenze endet (Rechtsklick: „Grenze nach Osten erreicht, Wind zu stark“).
- O - Vorschlag: Feuer muss gelöscht werden (Befehl an die Mannschaft); brennbar sind Holz, Teer und Segeltuch.
- O - Vorschlag: Angriffe von unten (Merman, Leviathan) treffen Rumpf und Laderaum; dort schützt das Deck nicht.
- E - Abstimmung mächtiger Ereignisse: Zeigt die Simulation, dass Ereignisse oder Wesen zu stark sind, werden sie nicht abgeschwächt, sondern es entsteht ein Gegenmittel in der Welt, z. B. ein Material, das Leviathane vom Rumpf fernhält, oder ein Gestein, das Drachen besonders verletzt. Welche Gegenmittel es gibt, wird erst ausgearbeitet, wenn die Simulation läuft; sie müssen in der Welt vorkommen (Abschnitt 4) und bekommen einen Grund in der Lore.

**Zielwerte:** Wunschergebnisse, keine Regeln.

- O - Vorschlag: Ein gesetzter Kurs wird in rund 90 % der Fälle eingehalten.

## 8. Magie

Magie kostet KCAL und verknüpft damit Magie, Ernährung, Spezies-Größe und Wirtschaft.

- E - Magie basiert auf KCAL.
- E - Große Spezies haben mehr Reserve, aber höheren Grundumsatz. Nahrung wird zur Magieressource. Zauber haben ein Level, Kosten skalieren damit.
- E - Jeder hat eine KCAL-Reserve, relevant ist sie aber nur für Magier. Einzeln getrackt wird KCAL nur bei Magiern und anderweitig wichtigen Personen (dazu zählen alle Spielercharaktere), nicht bei Bauern.
- E - Die KCAL-Reserve ist eine feste Zahl, die mit der Zeit sinkt und durch Essen steigt. Die Anzeige markiert sie in Farbstufen (z. B. satt, hungrig, ausgehungert).
- O - Fettanteil: Eine größere Reserve ermöglicht mehr Magie, senkt aber andere Werte. Ausarbeitung durch den Entwickler.
- E - Für die Siedlung wirkt Magie wie Technologie: Personen, die sie gelernt haben, geben Boni.
- E - Auch die göttlichen Kräfte der Seele (Gottessicht, Wunder) kosten KCAL bzw. innere Kraft des Körpers, in dem sie steckt (Abschnitt 1).
- E - Magie stirbt mit ihrer Herkunft (Entscheidung 2026-12-15, `lore/Magiesystem.md`). Die Götter tragen die göttliche Magie; fällt einer, leidet sie. Rotten die Völker die Titanen aus, verschwindet die Elementmagie, ebenso die Magie anderer Herkünfte (z. B. Fel mit den Drachen). Der Tod einer Magie wiegt für die Welt viel schwerer als der Tod oder das Verschwinden aller Götter.
- O - Wie stark die göttliche Magie leidet, wenn ein Gott fällt, und ob sie sich erholt, wenn ein anderer seinen Platz einnimmt.
- E - Körpermagie: Eine Rasse kann selbst die Herkunft ihrer Magie sein. Sie wirkt angeboren im eigenen Körper, ist keine Tradition, muss nicht gelernt werden und kostet KCAL (`lore/Magiesystem.md`, z. B. Atmung der Veskral, Knochensinn der Gnolle).
- O - Vorschlag: KCAL ganzzahlig speichern.
- O - Reserve, Regeneration, Folgen von Überverbrauch (Erschöpfung, Abbau, Tod).
- O - Weitere Kosten, externe Speicher (Tränke, Kristalle) und wer zaubern kann; hängt auch von der Spezies ab.
- O - Unsterblichkeit über Magie, z. B. Nekromantie, Vampirismus oder Unsterblichkeit wie ein Lich (Pläne des Entwicklers). Ohne solche Magie ist kein Charakter unsterblich (Abschnitt 1).

**Zielwerte:** Prüfwerte, keine Schutzregeln.

- O - Vorschlag: Alle Herkünfte der Magie überleben die Vorsimulation. Schlägt der Prüfwert an, ist das ein Hinweis auf einen Fehler in der Simulation; mächtige Herkünfte wie die Drachen schützt schon ihr Level (Abschnitt 7).

## 9. Siedlung, Wirtschaft, Technologie, Konflikte

Der Herrscher vergibt Aufträge, die Einwohner arbeiten sie ab und bringen ihre Kultur ein; unterschiedliche Präferenzen erzeugen Konflikte, die er löst.

- E - Aufträge für Gebäude und Pläne, ausgeführt von den Einwohnern.
- E - Aufgabenlisten mit offenen und laufenden Aufgaben, filterbar nach Person, Dorf, Königreich.
- E - Gebäude nach Baukastenprinzip. Offizielle Gebäude müssen die Vorlieben der Bewohner berücksichtigen. Sonst bauen Einwohner nach eigenen Vorlieben.
- E - Schiffe sind bewegliche Gebäude aus Bauteilen (Rumpf, Masten, Segel, Ruder, Geschütze, Pulverkammer, Decks), deren Bereiche einzeln beschädigt werden können (Entscheidung 2026-12-15, Seekampf Abschnitt 7).
- O - Vorschlag: Der Zustand der Bauteile wirkt auf das Ganze (Segel auf die Geschwindigkeit, Ruder auf die Lenkung, Geschütze nur mit Mannschaft). Dasselbe Modell trägt Befestigungen bei Belagerungen (Mauern, Tore, Türme). Zerstörte Bauteile gehen in den Stoffkreislauf (Wrackteile, versunkene Geschütze, Treibgut).
- E - Jede Spezies hat eine Prioritäten- und Wunschliste, was sie im Dorf verändern will. Neubau und Erweiterung haben Vorrang vor Umbau und Abriss, damit Gruppen sich nicht gegenseitig abreißen.
- E - Ressourcen werden gesammelt oder gehandelt.
- E - Alles wird aus dem hergestellt, was existiert: Werkzeuge, Kleidung, Waren. Nichts entsteht aus dem Nichts.
- E - Werkzeuge stellen NPCs her; sie sind die Grundlage der Technologie. Anfangs Steinwerkzeug und Ähnliches. Bessere Werkzeuge entstehen in natürlicher Weiterentwicklung, je nachdem, was verfügbar ist.
- E - Gleiches gilt für Kleidung und andere Waren. Beispiel: Kobolde tragen anfangs einfaches Leder oder nichts und bauen später aus eigenem Interesse eine Spinnerei und einen Webstuhl.
- E - Spinnen braucht Fasern: Wolle, Baumwolle oder Fell. Tierische Fasern liefert die prähistorische Fauna (Abschnitt 5).
- E - Technologie als Rezepte mit Voraussetzungen (Wissen, Ressourcen, Werkzeug, Fähigkeit oder Level), kein fester Baum.
- E - Rezepte ergeben sich aus natürlich vorkommenden Pflanzen und Materialien. Es gibt keine feste Abfolge: Wo es Papyrus gibt, entsteht Papyrus, anderswo etwas anderes.
- E - Rezepte kommen auch über Personen: Ein Meisterschmied ermöglicht neue Materialien. Neue Technologien entwickeln NPCs selbst; der Spieler schafft dafür die Freiräume.
- E - Neue Technik beginnt unvollkommen und reift durch die Erfolge einzelner Personen; so entsteht aus den Voraussetzungen ein Baum nach unten, ohne festgelegt zu sein (Entscheidung 2026-12-15). Durchbrüche sind selten: Eine Person mit einer großen Idee kann Wissensschritte überspringen, nie aber Ressourcen oder Werkzeug. Was Material und Werkzeug nicht hergeben, entsteht nicht (in der Bronzezeit kein ausgereiftes Gewehr).
- O - Vorschlag: Reifere Fassungen derselben Erfindung (frühe Steinschlosspistole → ausgereiftes Gewehr) sind Rezeptvarianten mit eigenen Voraussetzungen und besseren Werten (Abschnitt 7, Waffen).
- E - Werkzeug ist Voraussetzung in Rezepten. Material und Level des Werkzeugs wirken auf Arbeitszeit und Qualität.
- E - Dinge werden stabil und zuverlässig gebaut. Reparatur hat Vorrang vor Neuanfertigung.
- E - Stoffkreislauf (Entscheidung 2026-12-11): Lagerstätte → Bestand → Verschleiß → Schrott → zurück in den Bestand, auf die Deponie oder verloren. Der Bestand wird je Siedlung als Menge je Material geführt, nicht je Gegenstand (z. B. „70 % der Bevölkerung nutzen Stahlwerkzeug“). Abbau senkt die Lagerstätte und erhöht den Bestand.
- E - Verlust gehört dazu: Metalle rosten oder nutzen sich ab, je Material mit eigener Rate. Ohne Verlust würde der Metallvorrat der Welt nach dem ersten Abbau nur noch wachsen.
- E - Ob Schrott wiederverwertet wird oder auf die Deponie geht, hängt vom Wert des Materials ab, nicht von einer festen Regel. Vor der Industrialisierung wird Metall fast vollständig umgearbeitet; Deponien sammeln Billiges (Scherben, Knochen, Asche) und füllen sich mit Metall erst, wenn es billig wird. Aus Deponien kann man Material zurückholen.
- E - Konkrete Gegenstände entstehen erst bei Bedarf aus dem Bestand, nach demselben Prinzip wie Personen (Abschnitt 10): das Inventar eines NPCs beim ersten Gespräch, der Inhalt einer Deponie beim Betreten. Erzeugtes bleibt bestehen (dieselbe Axt beim zweiten Besuch) und wird vom Bestand abgezogen.
- O - Wie fein der Bestand aufgelöst ist: Material allein oder Material × Gegenstandsklasse (Werkzeug, Waffe, Bau …).
- O - Vorschlag: Material × Gegenstandsklasse, denn 100 kg Eisen als Schwerter sind militärisch etwas anderes als 100 kg Eisen als Pflugscharen (Abschnitt 7).
- O - Vorschlag: Verbände führen Ausrüstung als Verteilung statt als Gegenstände (z. B. 60 % Gambeson, 30 % Bronzeschuppen, 10 % ohne). Gegenstände entstehen bei Bedarf daraus und werden abgezogen. Ein Schlachtfeld ist danach ein Ort wie eine Deponie; Plündern führt Ausrüstung in den Bestand zurück.
- O - Ob Bestände je Siedlung oder je Region geführt werden.
- O - Erschöpfung und Wiederaufbau des Bodens: Ernten laugen ihn aus; Mist, Fruchtwechsel, Brache, Hülsenfrüchte, Asche, Seetang und Mergel bauen ihn wieder auf. Bewässerung kann versalzen, Rodung am Hang führt zu Erosion. Über Jahrtausende ein Kernmechanismus, der ganze Gebiete verändert. Mineraldünger (Phosphorit, Guano, Kalisalz, Salpeter) zählt erst mit der Industrialisierung.
- O - Welche Pflanzen und Materialien natürlich vorkommen (Grundlage aller Rezepte). Arbeitsstand: `lore/materialien_und_boeden.md` und `lore/pflanzen.md`, noch nicht bestätigt; die Listen werden zu YAML unter `data/`.
- E - Das Spiel startet nicht im Kapitalismus. Bis Wohlstand entsteht, zählen Vertrauen und Beziehungen mehr; jeder kennt jeden, die Gemeinschaft hilft sich.
- E - Währung ergibt sich aus den Umständen: das Gut, das die Krone festlegt und das akzeptiert wird, oder ein Gut, das selten, aber verfügbar ist. Beispiel: Die Startkobolde handeln mit Zähnen oder Schuppen von Nagaji; wer Besucher will, muss die Nagaji beschützen.
- E - Tauschmittel gelten je Siedlung, auch mehrere zugleich. Jede Siedlung führt die Liste der Tauschmittel, die sie annimmt.
- O - Wie Tauschmittel entstehen, wechseln und gegeneinander bewertet werden (Wechselkurse, Wertverfall, Akzeptanz).

**Bedürfnisse**

- E - Bedürfnisse sind ein ausgearbeitetes Kernsystem. Zu jedem Bedürfnis gibt es Technologien oder Lösungen, die NPCs nutzen. Eigenes Interesse entsteht aus Bedürfnis, verfügbarem Material und Wissen (z. B. Kälte + Wolle vorhanden → Spinnerei).
- E - Viele Bedürfnisse wie Familie und Freude werden kostenlos erfüllt, etwa durch Feiern. Dadurch wird weniger gearbeitet.
- E - NPCs wollen ein gutes Leben, nicht arbeiten. Bier und stärkere Rauschmittel stehen weit oben. Leidenschaften dürfen dabei nicht zu kurz kommen.
- E - NPCs mit viel Freizeit suchen sich Beschäftigung.
- E - NPCs, die für ihr Überleben viel arbeiten müssen (Beeren sammeln, Holz hacken), tun wenig für den Herrscher.
- O - Vorschlag: Konflikte systemisch. Bedürfnisse und Tabus je Spezies und Kultur plus eine Haltungsmatrix ergeben Spannungen. Über einem Schwellenwert entsteht ein Ereignis mit Optionen aus generischen Vorlagen.
- O - Vorschlag: Startwerte der Haltungsmatrix kommen aus der Lore. Beispiel: Die übrigen Völker begegnen den NAGALITH mit Abscheu (`lore/voelker/nagalith.md`).

**Offen**

- O - Handel zwischen Siedlungen und Reichen: Tausch, Händler als Personen, Karawanen?
- O - Wie stark kann der Spieler Einwohner außerhalb der Party steuern, außer über Aufträge?
- O - Wie lösen NPC-Herrscher Konflikte in ihren Reichen? Vorschlag: dasselbe System, eine KI wählt die Option.

## 10. Simulationsebenen

Bei 100.000+ Einwohnern pro Reich und vielen parallelen Reichen wird nicht jeder Einwohner einzeln simuliert.

- E - Drei Detailstufen. Lokal (Umfeld der Spielercharaktere): Einzelpersonen in voller Auflösung. Eigenes Reich außerhalb des Fokus: Bevölkerungsgruppen und Produktionsraten, stündlich bis täglich. Fremde Reiche: strategisch (Bevölkerung, Wirtschaft, Diplomatie, Krieg), täglich bis wöchentlich.
- E - Benannte Personen (Spielercharaktere, Familie, Herrscher, Meister, alle mit Spielerkontakt) existieren dauerhaft als Objekte. Das übrige Volk ist Statistik je Siedlung.
- E - Relevante Personen und Kreaturen werden auch außerhalb des Fokus und in der Vorsimulation einzeln simuliert, nicht jede Person. Relevanz ergibt sich aus dem Level: Ab einem Schwellwert wird eine Kreatur einzeln simuliert (z. B. Abenteurer Stufe 5 jagen einen Drachen; daraus entsteht die Geschichte des Drachen). Welche Kreatur auf welchem Level liegt, legt eine Liste fest.
- O - Level-Schwellwert für die Einzelsimulation.
- E - Kriege und Schlachten gehören zur Simulation, auch in der Vorsimulation, damit Reiche und Länder jedes Mal etwas anders entstehen (Entscheidung 2026-12-15). Schlachten und Belagerungen können Monate dauern. Sie laufen statistisch (Gruppenregel, Abschnitt 7), bis ein Spielercharakter ankommt, und wechseln dann in die volle Auflösung; die Personen entstehen dabei aus der Statistik wie beim Betreten eines Orts. Wer im richtigen Moment eingreifen will, muss rechtzeitig dort sein.
- O - Vorschlag: Eine Belagerung ist ein Zustand mit Ereignissen (Hunger, Seuche, Untergraben, Verhandlung, Ausfall, Sturm), täglich ausgewertet. In voller Auflösung wird nur gerechnet, was an diesem Tag geschieht.
- E - Betritt ein Spielercharakter einen Ort, entstehen aus der Statistik konkrete Personen (deterministisch aus Seed und Ort). Sie bleiben benannt, weil Spieler sich an Namen erinnern (z. B. Schmiede, Magier).
- O - Vorschlag: Personen ohne Rolle und ohne Spielerkontakt über lange Zeit dürfen zurück in die Statistik, falls Speicher knapp wird.
- E - Massendaten in Arrays oder Structs statt tiefer Objektgraphen. Vor allem Zeitstempel loggen.
- E - Eine Übersicht zeigt, wo wie viel Aufwand in die Simulation fließt.
- E - Ein Simulations-Tick dauert höchstens 8 ms (Ziel: 120 FPS). Überschreitungen werden als Warning geloggt.
- O - Zeitbudget pro Spieltag im Zeitraffer.

## 11. Szenarien

Ein Szenario ist ein Einstiegspunkt in die fertig vorsimulierte Welt, kein absoluter Weltstart: Person, Ort, Umstände, Ziele.

- E - Szenarien stellen Bedingungen an den Startort statt ihn nur fest vorzugeben. Erfüllt die Welt sie am Punkt nicht, verschiebt das Szenario den Start in die Nähe (z. B. bis etwa 50 km, um eine Stadt oder Burg zu erreichen).

**Szenario 1: Expedition in die östlichen Lande**

- E - Start als Mensch einer Expedition in die östlichen Lande, zunächst allein. Ziel: Stadt und später Königreich über Generationen.
- E - Ein Gott startet die Expedition: Er fordert einen Menschen der HUMANIC auf, in den Osten zu reisen, und lässt ihn unmenschlich schnell dorthin gelangen. Dort übernimmt die Seele des Spielers den Körper und tötet dabei die eigentliche Seele (`lore/voelker/humanic.md`).
- O - Was der Körper von seinem früheren Leben behält (Sprache, Wissen, Erinnerungen, Fertigkeiten).
- O - Tötet jeder Eintritt der Seele die eigentliche Seele, auch beim Charakterwechsel über Generationen (Abschnitt 1, 6), oder nur dieser erste?
- E - Durch Erkundung kommen weitere Charaktere dazu, die alle besonders sind.
- E - Ein Kobold ist RPG-Begleiter und Tutorial; der Spieler redet mit ihm. Er gräbt selbstständig eine Höhle, danach kommen 3–4 Kobolde dazu und versorgen sich selbst. Mit ihrer Hilfe entsteht die erste Hütte.
- E - Nur die Dialoge des Kobolds sind gescriptet, sein Verhalten läuft über die normale Simulation. Tutorial-Fortschritt ist Szenario-Zustand.
- E - In 20–80 km Entfernung zum Start liegt immer eine Koboldkolonie.
- E - Die besonderen Charaktere sind nicht unsterblich (Abschnitt 1).
- O - Startort.

**Spätere Szenarien**

- E - Geboren bei den Naga. Gefangen bei den Hyrax, freihandeln oder freikämpfen.
- E - Das Naga-Szenario startet immer im Naga-Gebiet; in welcher Stadt, ergibt die Vorsimulation.
- O - Weiterführen einer bestehenden Welt in einem neuen Szenario.

## 12. UI, Logging, Speichern, Sprache

Logging ist Pflicht und dient zugleich als Chronik des Reiches im Spiel.

- E - Haupttext über `RichTextLabel` mit BBCode. Namen und Orte sind anklickbar (`meta_clicked`) und öffnen Personenkarte, Stammbaum oder Ort.
- E - Ortsansicht ist die erste Spielszene, für Siedlungen, Wildnis und RPG gleichermaßen. Aufbau:
  - Hintergrund: Bild der Ortsart über die ganze Fläche, alles andere liegt darüber; Textflächen halbtransparent (Theme-Variante).
  - Oben: Tauschmittel und Vorräte des aktiven Charakters (Tauschmittel, die hier nicht gelten, abgeblendet), Einwohnerzahl der Siedlung, Knöpfe Karte, Quests, Chronik und Menü.
  - Links: Charakterwechsel (◄ Name ►) durch die Party, Status des aktiven Charakters (Stufe, KCAL, Zustände; weitere Werte folgen mit dem Regelsystem, Abschnitt 7) und Knöpfe für Untermenüs (Charakter, Inventar, Zauber, Talente, Ausrüstung), die sich links anstelle des Status öffnen.
  - Mitte: Name des Orts groß über dem Bild, darunter ein scrollbarer Haupttext mit Absätzen und farbig abgesetzten Hinweisen, darunter ein Aktionsraster mit Tasten (1–6 und die Reihe darunter, belegt nach Tastenposition, nicht nach Buchstabe); Felder ohne Aktion bleiben leer.
  - Rechts: Navigation als aufklappbarer Baum des Ortsgraphen (nur Orte, die der aktive Charakter kennt; Siedlungen mit Einwohnerzahl), darunter Zeit (Datum im Kalender des aktiven Charakters; Play/Pause, Tag, Monat, Jahr, nächstes Ereignis) und Reise (Ziel, Dauer, Aufbrechen).
- E - Die Ortsansicht zeigt immer den aktiven Charakter: Party-Mitglieder können an verschiedenen Orten sein, ein Wechsel tauscht Ort, Bild, Text, Navigation und Inventar. Inventar ist je Person, ein gemeinsames Party-Inventar gibt es nicht.
- E - Einwohnerzahlen sind geschätzt („ca. 40“). Genau sieht sie nur der Herrscher im Haupthaus.
- E - Das Haupthaus ist das Verwaltungsgebäude einer Siedlung und ein Ort im Ortsgraphen. Betritt es ihr Herrscher, öffnet sich die Verwaltung als eigene Szene (Siedlungswerte, Aufträge, Einwohner); alle anderen sehen es als normalen Ort (Halle, Wachen, Audienz).
- O - Wo Ereignisse erscheinen, die eine Entscheidung brauchen (Vorschlag: als Absatz mit Optionen im Haupttext, die Zeit steht bis zur Wahl).
- O - Weitere Ansichten (Weltkarte im Spiel, Chronik, Stammbaum, Verwaltung im Haupthaus) im Einzelnen.
- E - Szenarioauswahl: Hauptmenü → Start → Szenarioauswahl auf der Weltkarte. Oben Jahresanzeige (Startjahr des gewählten Szenarios) und Buttons für Kartenmodi; links die Liste aller Szenarien und darunter die Details (Vorschaubild, Titel, Tags, Beschreibung); in der Mitte die Karte; unten die neuesten Szenarien mit Text zu Änderungen und Features; unten links Zurück (Hauptmenü), unten rechts Weiter.
- E - Die Karte lässt sich verschieben (Ziehen) und zoomen (Mausrad, Buttons, Zurücksetzen auf Gesamtansicht). Kartenmodi tauschen die Kartenebene, Ausschnitt und Zoom bleiben.
- E - Szenarien erscheinen zusätzlich als Punkte mit Icon auf der Karte. Punkt, Listeneintrag und News-Karte wählen dasselbe aus; die Auswahl fährt die Karte an den Punkt heran („Zoom zum Punkt“), abschaltbar. Doppelklick wirkt wie Weiter.
- E - Gesperrte bzw. geplante Szenarien erscheinen als gesperrt, zeigen ihre Details und lassen sich nicht starten.
- E - Szenarien werden über eine Konfigurationsdatei beschrieben (Position auf der Weltkarte, Icon, Vorschaubild, Startjahr, Texte über Schlüssel, Neuigkeiten mit Datum/Version). Icons liegen unter `resources/MapIcons/`.
- O - Vorschlag: Zustand der Punkte (normal, Hover, ausgewählt, gesperrt) über einen Ring bzw. Hintergrundkreis hinter dem Icon, da die Icons schwarz sind und sich per `Modulate` nicht einfärben lassen.
- E - Kartenmodi der Szenarioauswahl: Ressourcen, Bevölkerung, Politik, Flora/Fauna; Terrain liegt darunter. Sie zeigen Daten der vorsimulierten Welt und kommen daher mit der Weltsimulation (Meilenstein 5).
- E - Kartenebenen entstehen zur Laufzeit aus den Layern der Weltdaten (`data/world/*.bin`), nicht aus mitgelieferten Bildern: Der Kern gibt einen Layer als Snapshot heraus (Breite, Höhe, ein Byte je Zelle), Godot macht daraus eine Graustufen-Textur, und ein Shader färbt sie über die Farbtabelle des Kartenmodus über dem Terrain ein (Id-Raster über Farben je Id, Anteils-Layer 0–255 über einen Farbverlauf). Die Raster (2160 × 1080) werden auf die Weltkarte linear hochgerechnet. So liegt jeder Wert nur einmal vor, und die Karte zeigt den Stand der Simulation statt des Anfangsstands. Die Bilder unter `lore/ebenen/` sind Arbeitsansicht und werden nicht ausgeliefert (2026-12-06, T-131).
- E - Im Spiel gibt es eine eigene Weltkarte, u. a. mit der bekannten Welt (was der Spielercharakter kennt). Weitere Modi offen.
- O - Ob Weiter später einen Zwischenschritt öffnet (Charakter, Optionen) statt direkt zu starten; ob das Startjahr wählbar wird; welchen Stand der Welt die Kartenmodi der Szenarioauswahl zeigen (Vorschlag: vorsimulierte Welt im Startjahr des Szenarios); ob „Zoom zum Punkt“ gespeichert wird.
- E - Schriften: Eczar für alle UI-Texte, Cardo für Beschreibungstexte.
- E - Aufbau in Godot steht in den Szenen selbst (`scenes/ui/ScenarioSelect.tscn`, Module unter `scenes/ui/scenario/`, Theme `resources/ui/TiefbergTheme.tres`); die Scripts binden die Nodes ausschließlich über Exports, ohne Ersatzpfad; fehlt eine Zuweisung, wird das als Error geloggt und abgebrochen. Szenen und Theme baut der Entwickler im Editor, Scripts kommen dazu passend.
- O - Vorschlag: Tooltip am Kartenpunkt, Tastatursteuerung (Pfeil hoch/runter, Enter, Esc), letzte Auswahl merken, Schwierigkeit/Tags im Panel, Freischalt-Hinweis bei gesperrten Szenarien.
- E - Logging ist Pflicht, darf aber am Ende nicht viel Leistung kosten.
- E - Technisches Log über `Microsoft.Extensions.Logging` oder Serilog im Simulationskern, unabhängig von `GD.Print`. Logger per Konstruktor. Jede Simulationsmeldung trägt die Weltzeit.
- O - Vorschlag: Teure Meldungen nur nach Level-Prüfung erzeugen; im Release standardmäßig ab Warning.
- E - Jede Logzeile enthält Systemzeit und Klasse.Methode, damit Logs nach Abläufen und Laufzeit ausgewertet werden können.
- E - Log-Level: Error für Invariantenverletzungen, Warning für Budgetüberschreitungen, Information für System- und Szenariostarts, Debug für Würfe und Entscheidungen.
- E - Debug-Werkzeuge dürfen Spielern zugänglich sein, auch zum Cheaten. Spaß hat hohe Priorität.
- E - Das Debugmenü öffnet sich, wenn der Spieler die Buchstabenfolge D E B U G N O W eintippt.
- E - Weltereignislog (Geburten, Tode, Krönungen, Bauten, Kriege, Konflikte) als strukturierte Ereignisse. Daraus entsteht die Chronik.
- E - Weltzustand und Szenariozustand werden getrennt gespeichert; der Weltzustand weiß nichts vom Szenario. So kann das Szenario gewechselt werden. Speicherformat versioniert, Seed und Weltzeit werden mitgespeichert.
- E - Spielstände binär für schnelles Laden und Speichern.
- E - Regelmäßige Autosaves, nicht destruktiv (überschreiben keine älteren Stände ohne Rotation).
- E - Einstellungen zum Spielablauf (z. B. permanente Verletzungen, Abschnitt 7) werden je Spielstand gespeichert und sind jederzeit änderbar.
- E - Spiel komplett auf Englisch.
- E - Texte immer über Schlüssel, nie im Code, damit später weitere Sprachen möglich sind.

## 13. Meilensteine und Glossar

Erst ein kleiner spielbarer Prototyp mit voller Architektur, dann Inhaltsbreite. Offene Punkte stehen als `O -` direkt in den Abschnitten.

**Meilensteine (E)**

1. **Fundament:** Repo, Script-Ordner und Namespaces, Logging, Scheduler, Weltzeit, Würfeldienst, Speichern und Laden.
2. **Prototyp Expedition:** eine Siedlung, 30–50 Personen, 4 Spezies (Mensch, Kobold, eine sehr große, eine sehr kleine), 5 Gebäude, 3 Ressourcen, Aufgabenliste, Kobold-Tutorial bis zur Hütte.
3. **Generationen:** Geburt, Tod, Reproduktionstabelle, Charakterwechsel, Stammbaum, Chronik.
4. **Konflikte und Kultur:** Spannungssystem, erste Ereignisse, Kulturwandel.
5. **Weltsimulation:** Bitmap-Layer, statistische Bevölkerung, fremde Reiche, Handel.
6. **RPG-Ausbau:** Party, Dungeons, Kampf, Magie.

**Version 1 (Early Access)** (Entscheidung 2026-12-15)

Ziel ist eine spielbare Fassung, an der sich zeigt, ob der Kern trägt: eine Seele, die über Generationen durch Personen einer lebendigen Welt geht. Was nicht in Version 1 steht, bleibt im Dokument entschieden und kommt als Erweiterung; die Systeme bleiben dafür offen, nur die Inhalte kommen später.

- E - Version 1 enthält:
  - Meilensteine 1–3 (Fundament, Prototyp Expedition, Generationen).
  - Szenario 1 (Expedition) auf dem Ostkontinent mit Kobold-Tutorial; die vier Spezies des Prototyps (Mensch, Kobold, eine sehr große, eine sehr kleine).
  - Ortsansicht, Ortsgraph, Reisen, Zeitsteuerung.
  - Siedlung: Bedürfnisse, Aufträge, Gebäude nach Baukasten, Bestand und Stoffkreislauf, Rezepte; Technik bis zur Eisenzeit.
  - Generationen, Dynastie, Stammbaum, Chronik, Wechsel der Seele in andere Personen.
  - Gefecht der Party aus Meilenstein 6: Raster, drei Aktionen und Reaktion, Waffen und Rüstungen bis Eisen, Wunden, Einstellung zu permanenten Verletzungen.
  - Glaube in einfacher Form (ein Wert je Siedlung, getragen von Geschichten und Taten) und Gottessicht; Wunder und Reaktionen der Götter noch nicht.
  - Eine mitgelieferte vorsimulierte Welt; außerhalb des Ostkontinents läuft sie nur als Statistik (Meilenstein 5 in kleinem Umfang).
  - Speichern, Laden, Autosave, Englisch, Debugmenü.
- E - Erweiterungen nach Version 1, ungefähr in dieser Reihenfolge:
  1. Schlachten und Belagerungen (Verbände, Befehle auf der Zeitachse, Feldzüge).
  2. Götter als Erzähler, Wunder und Reaktionen der Götter.
  3. Seekampf.
  4. Weitere Kulturgruppen als Inhaltspakete (Modfreundlichkeit, Abschnitt 2).
  5. Schießpulver bis zur Industrialisierung.
  6. NSFW-Paket und grausame Mechaniken (als Datenpaket, abschaltbar, Abschnitt 1).
- E - Zurückgestellt, nicht gestrichen: Inhalte für Technik über das frühe Schießpulver hinaus; Schlachten mit Tausenden einzeln simulierter Soldaten (bis dahin Verbände nach der Gruppenregel, Abschnitt 7).
- E - Die Weltdaten (`WELT_FERTIGSTELLEN.md`) werden vor Version 1 vollständig, auch Lagerstätten für späte Technik, weil die Welt nur einmal erzeugt wird. Danach haben Meilenstein 1 und 2 Vorrang.
- O - Welche sehr große und sehr kleine Spezies in Version 1 kommen.
- O - Ob Grundzüge von Meilenstein 4 (Spannungen, erste Ereignisse) in Version 1 gehören.
- O - Zeitrahmen für die Weltdaten und für Version 1.

**Glossar**

| Begriff | Bedeutung |
| --- | --- |
| Seele | Spielerfigur, tritt in Personen ein |
| Spielercharakter | Person, in die die Seele eintreten kann |
| Benannte Person | Dauerhaft als Objekt simulierte Person |
| Bevölkerungsgruppe | Statistisch simulierte Menge von Personen |
| SG | Schwierigkeitsgrad einer W20-Probe |
| KCAL | Energie für Körper und Magie |
