# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Projekt

Tiefberg: 2D-Zivilisationssimulator mit RPG-Elementen (Textadventure mit GUI), Solo-Entwicklung. Godot 4.7.1 + C# auf .NET 10 (`net10.0`).

**Verbindliche Referenz:** `defines/ZivilisationArchitektur Design Referenz.md`. Bei Widerspruch zwischen Code und Dokument gilt das Dokument. Vor Arbeit an einem Spielsystem (Zeit, Welt, Völker, Personen, RPG, Magie, Siedlung, Simulationsebenen, Speichern) den passenden Abschnitt dort lesen, statt Annahmen zu treffen. Status-Präfixe im Dokument:
- `E -` entschieden → umsetzen.
- `O -` offen → nicht erfinden, `// TODO:` mit Abschnittsverweis setzen (z. B. `// TODO: Abschnitt 8 – Regeneration offen`).
- `O - Vorschlag:` darf umgesetzt werden, im Code als Annahme markieren.

**Keine Fremdnamen:** In Code, Kommentaren, Doku, Tickets und Daten keine Namen anderer Spiele, Firmen oder Fremdprodukte als Vorbild oder Vergleich nennen. Vorbilder beschreiben, was übernommen wird (z. B. „Szenarioliste links, Karte rechts“), nicht woher. Ausgenommen sind der eigene Technik-Stack (Godot, .NET, Bibliotheken) und Werkzeuge als Quellenangabe für erzeugte Daten (z. B. World Climate Lab in `lore/klima/`, `wind.yaml`).

**Keine Übergangslösungen:** Alles, was umgesetzt wird, ist so gebaut, als wäre es final. Keine Krücken „bis X fertig ist“, keine Ersatzwege für fehlende Zuweisungen oder Dateien, keine doppelten Pfade (mit/ohne). Fehlt eine Entscheidung oder ein Baustein, bleibt die Stelle bewusst leer: `// TODO:` mit Abschnitt bzw. Ticket und ein Eintrag in `ABLAUFPLAN.md`. Platzhalter sind nur als Inhalt erlaubt (Texte, Positionen, Bilder) und als solche markiert, nie als Code.

**Aufgaben:** `ABLAUFPLAN.md` ist die lebende Aufgabenliste. Vor einer Aufgabe dort nachsehen. `WELT_FERTIGSTELLEN.md` legt die Reihenfolge fest, die jetzt Vorrang hat; bei „Nächster Punkt“ zuerst dort. Vor der Umsetzung eines Punkts (auch bei „Nächster Punkt“) erst darüber sprechen: Punkt, geplantes Vorgehen und erkannte Probleme bzw. offene Entscheidungen nennen, dann auf Bestätigung warten. Erst danach Dateien ändern. Nach jeder erledigten Aufgabe aktualisieren: nach „Erledigt“ verschieben (Datum), Folgeaufgaben mit `← T-###` anlegen und die nächste freie ID hochzählen. Änderungen des Entwicklers an der Datei haben Vorrang und werden nicht zurückgedreht. Bei „Nächster Punkt“ auch ältere offene Tickets berücksichtigen, nicht nur die zuletzt angelegten. Tickets mit „(Entwickler)“ liefert der Entwickler, sie werden trotzdem gemeinsam durchgesprochen: Claude bringt Fragen, Vorschläge und Folgen ein, statt sie nur abzuwarten.

**Version 1 hat Vorrang:** Ziel ist die spielbare Version 1 (Early Access), Umfang in der Design-Referenz Abschnitt 13 (Entscheidung 2026-12-15). Reihenfolge: erst `WELT_FERTIGSTELLEN.md`, dann Meilenstein 1 und 2, dann der Rest von Version 1. Will der Entwickler ein Ticket bearbeiten, das nicht zu Version 1 gehört, oder ein neues System bzw. eine neue Richtung aufmachen, weist Claude darauf hin, bevor er anfängt, und schlägt den passenden Punkt aus Version 1 vor. Neue Ideen werden kurz als Erweiterung oder `O -` festgehalten, statt sie auszuarbeiten; ausgearbeitet wird erst, wenn Version 1 steht. Die Entscheidung bleibt beim Entwickler: Besteht er darauf, wird es gemacht.

**Zusammenarbeit:** Gespräch statt Diktat, besonders bei Lore und Design. Was der Entwickler schreibt, wird nicht 1:1 abgeschrieben oder ungeprüft übernommen, sondern durchdacht: Widersprüche, Lücken und Folgen ansprechen, Alternativen und eigene Ideen einbringen, auch widersprechen. Ziel ist eine gemeinsame Lösung, die beide tragen. Bei Punkten mit Gewicht erst austauschen, dann schreiben.

**Völker als Markdown:** Die Rassen und Kulturen aus `lore/Races V3.odt` werden in eine `.md`-Datei je Kulturgruppe unter `lore/voelker/` überführt (Vorbild `draconik.md`, T-060). Die `.md`-Dateien sind die Arbeitsgrundlage; die `.odt` ist nur noch Quelle und wird nicht weiter gepflegt.

**Erzeugte Raster immer auch als Bild:** Jedes Werkzeug in `tools/`, das Binärdaten erzeugt (z. B. `data/world/*.bin`), schreibt bei jedem Lauf automatisch ein PNG daneben nach `lore/` (z. B. `lore/fluesse.png`, `lore/klimazonen.png`), nicht nur auf Wunsch per Option. So ist der aktuelle Stand jederzeit ohne Werkzeug ansehbar. Das Bild zeigt das Ergebnis selbst (mit erkennbarem Land/Meer als Hintergrund); Vergleichsbilder dürfen als eigene Datei dazukommen. Gilt auch für neue Werkzeuge.

**Schreibstil in Lore-Texten:** Lore-Dateien (`lore/`, besonders `lore/voelker/`) sollen sich gern lesen lassen. Fließtext statt heruntergeratterter Fakten: zusammenhängende Absätze, die zeigen, wie etwas zusammenhängt und warum es so ist. Erzählt wird von außen, als blicke man von oben auf eine Siedlung und beschreibe, was dort geschieht. Stichpunkte und Listen sind erlaubt, wo sie helfen (Steckbriefe, Maße, Werte), aber der Text erklärt Ursachen, nicht nur Ergebnisse. Lore beschreibt, wie ein Volk funktioniert, nicht welche Zahlen am Ende herauskommen sollen: „Fliegen hängt von der Stufe ab“ gehört hinein, „etwa 1 % können fliegen“ nicht. Solche Zielwerte sind Wunschergebnisse der Simulation und keine Eigenschaft der Rasse; sie stehen in der Design-Referenz als Unterpunkt **Zielwerte** im jeweiligen Abschnitt, als `O - Vorschlag` (grobe Richtung), solange der Entwickler sie nicht ausdrücklich festlegt. Offene Punkte (`O -`) werden am Ende eines Abschnitts gesammelt, statt den Text zu zerhacken.

**Was Godot importiert:** Nur, was mit dem Spiel ausgeliefert wird: `resources/` (Schriften, Karten-Icons, Karten, UI), `scenes/`, `scripts/` (ohne den Kern), `data/`. Arbeitsordner haben ein `.gdignore`: `lore/`, `defines/`, `tools/`, `tests/`, `TestResults/`, `scripts/simulation/` (T-161). Neue Arbeitsordner bekommen ebenfalls eins; Bilder, die ins Spiel sollen, gehören nach `resources/`.

Detaillierte Regeln liegen in `.claude/rules/` (C#-Stil, Architektur, Godot) und werden je nach bearbeiteter Datei automatisch geladen.

## Befehle

```bash
dotnet build Tiefberg.sln              # baut Simulationskern, Tests + Godot-Projekt, schneller Compile-Check ohne Editor
dotnet test --solution Tiefberg.sln    # xUnit-Tests des Simulationskerns (tests/), ohne Godot
```

- Spiel starten: im Godot-Editor (F5), Hauptszene ist `scenes/ui/MainMenu.tscn`.
- Laufzeit-Check ohne Fenster (ca. 12 s, Log auf der Konsole; vorher `dotnet build Tiefberg.sln`):
  `& "C:\Users\Christian\Desktop\shadowrun\test\Godot_v4.7.1-stable_mono_win64_console.exe" --headless --path . --max-fps 120 --quit-after 1500 -- --new-game`
  Ohne `-- --new-game` bleibt das Spiel im Menü und die Simulation läuft nicht. Auch mit startet sie pausiert; Weltzeit läuft erst über Befehle (Ortsansicht T-095). `-- --continue` lädt den neuesten Spielstand. Beim Beenden entsteht ein Autosave.
- Spielstände: `user://saves/<slot>/world.sav` + `scenario.sav` (Windows: `%APPDATA%\Godot\app_userdata\Tiefberg\saves`).
- Tests: `tests/Tiefberg.Simulation.Tests` (xUnit v3 auf Microsoft.Testing.Platform, per `global.json`; daher `dotnet test --solution …` statt `dotnet test Tiefberg.sln`). Getestet wird nur der Godot-freie Kern; Logger dort `NullLogger<T>.Instance`. Linter gibt es noch nicht.
- Logs zur Laufzeit: `user://logs/game_*.log` (Windows: `%APPDATA%\Godot\app_userdata\Tiefberg\logs`), die letzten 10 werden behalten.

## Architektur

Ziel-Architektur (Dokument Abschnitt 2), noch größtenteils nicht umgesetzt:
- Schichten **Daten ← Simulation ← Szenario ← Präsentation**, Abhängigkeiten nur nach links.
- Simulationskern ist reines C# ohne `using Godot;`, tick-basiert, multicore-fähig. Godot liest nur Snapshots; die UI schickt Commands statt Methoden direkt aufzurufen.
- Inhalte (Spezies, Rezepte, Gebäude …) sind YAML-Daten, keine Klasse pro Eintrag.
- Zufall nur über seedbare RNG-Instanzen bzw. den zentralen Würfeldienst.
- Weltzeit: `ulong` Sekunden seit Weltstart; Kalender wird daraus berechnet.

Der Kern liegt als eigenes, Godot-freies Projekt `scripts/simulation/Tiefberg.Simulation.csproj` vor (Namespaces `TiefBerg.Data`, `TiefBerg.Simulation`, `TiefBerg.Scenario`); das Godot-Projekt referenziert es. Details: `.claude/rules/architecture.md`.

Aktueller Stand (Meilenstein 1 „Fundament“ begonnen):
- `GameManager` (`scripts/core/`) ist Autoload-Singleton (`/root/GameManager`, `GameManager.Instance`). Initialisiert und beendet das Logging, bündelt Szenenwechsel (`ChangeScene`) und Neues Spiel/Laden/Speichern/Beenden. Mit einem Spiel erzeugt bzw. lädt er eine `World` (Seed, Uhr, Scheduler, Würfel) und einen `ScenarioState`, startet den `SimulationThread` (`TiefBerg.Simulation.Control`, eigener Thread, pausiert). Ansichten lesen `GameManager.Snapshot` und schicken Befehle über `GameManager.Send` (Pause, Echtzeit 1:1, Abschnitt laufen lassen, nächstes Ereignis). `SimulationRunner.AdvanceTo` springt von Fälligkeit zu Fälligkeit und arbeitet fällige Systeme über den `Scheduler` ab (`TiefBerg.Simulation.Scheduling`, Systeme implementieren `ISimulationSystem`; registriert ist noch keins).
- Weltzeit: `WorldClock` / `WorldCalendar` / `Calendar` in `TiefBerg.Simulation.Time`. 1 Tick = 1 Weltsekunde. Die Vorsimulation beginnt bei Weltzeit 0, das Spiel rund 1000 Jahre später (Startjahr aus dem Szenario, T-025; heute startet das Spiel noch bei 0). Spezieskalender rechnen ab ihrer Epoche und kennen Daten davor („v. Z.“). Kern-Logzeilen zeigen die rohe Weltzeit als `[T=1-01-01 00:25:00]`.
- Logging: `LogManager` (statisch, Datei + Godot-Konsole, Thread-sicher, fängt unbehandelte Exceptions) und `GameLogger` pro Klasse über `LogManager.GetLogger<T>()`. Dieses Logging nutzt Godot-APIs und gehört damit zur Präsentations-/Host-Schicht. Der Simulationskern bekommt `ILogger<T>` (Microsoft.Extensions.Logging) per Konstruktor. `LogManager.SimulationLoggerFactory` erzeugt diese Logger, und `SimulationLoggerProvider` leitet sie in denselben `LogManager` um: eine Datei, ein Format, die Weltzeit aus `LogManager.WorldTimeSource` vorangestellt. Jede Zeile enthält Systemzeit und Klasse.Methode (`[CallerMemberName]`); im Kern ist das per Analyzer erzwungen.
- Zeitmessung: `TiefBerg.Diagnostics.Perf` misst pro Klasse.Methode, warnt bei Budgetüberschreitung (`PerfBudgets.TickMs = 8` ms für 120 FPS), Rechenscheiben enden nach `PerfBudgets.SliceMs = 6` ms, und `GameManager._Process` loggt alle 10 s eine Aufwandsübersicht.
- Zufall: `DiceService` / `RandomSource` in `TiefBerg.Simulation.Dice` (xoshiro256**, Zustand speicherbar), über `World.Dice`. `System.Random` ist im Kern gesperrt.
- Welt: `tools/klima.py` passt die Klimazahlen ans heutige Relief an (`lore/world/climate-adjusted/`, T-141), danach erzeugen `tools/fluesse.py` und `tools/klimazonen.py` die Raster `data/world/*.bin` (Doku `lore/welt_konfiguration.md`). Beim Weltstart liest `WorldDataFiles` (Godot) Raster, Tabellen und Völker (`data/peoples/`) und rechnet im Kern die Heimatgebiete (`HomelandCalculator`, `TiefBerg.Simulation.Geography`, rund 1,2 s); Ergebnis `GameManager.Homelands`. Die Werte eines Spielfelds (Pixel 8192 × 4096) berechnet `FieldSampler` (`TiefBerg.Simulation.Geography`) aus `landmask.bin`, den Einzelrastern und den Ebenen-Dateien (`LayerFileReader`); im Host noch nicht angebunden (T-094).
- Speichern: Format im Kern (`WorldStateSerializer`, `ScenarioStateSerializer`, `SaveFormat`), Dateien und Autosave-Rotation im `SaveService` (Godot). Simulationssysteme brauchen eine feste `Id` (Zuordnung im Spielstand).

## Bekannte Abweichungen (Stand jetzt)

- `scenes/ui/Map.tscn` ist eine leere 3D-Szene, das Spiel ist 2D; wird durch die Ortsansicht ersetzt (T-095).
