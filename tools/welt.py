"""Weltkette in einem Lauf (T-140): ruft alle Erzeuger der Weltdaten in der Reihenfolge ihrer Abhängigkeiten auf.

Regeln: lore/welt_konfiguration.md Abschnitt 8 (Weltkette). Jeder Schritt läuft als eigener Prozess (wie von Hand aus dem
Projektordner aufgerufen, eigener Speicher, eigenes Log). Beim ersten Fehler bricht die Kette ab; die Schritte danach
laufen nicht, damit keine Ebene auf einem halben Stand rechnet.

Reihenfolge (Kreislauf aufgelöst über den Landstand, ebenen.read_surface):
  1. Relief: relief.py → relief_seen.py schreiben den Landstand (Land und Binnengewässer endgültig).
  2. Land: klima, fluesse (mit seen), landmaske, klimazonen, gesteinsraeume lesen nur die Oberfläche des Landstands.
  3. Meeresboden: meeresboden.py baut aus Landstand, Flüssen und Gesteinsräumen dieses Laufs die Heightmap (HEIGHTMAP).
  4. Natur: atlas (vor vulkane, deren Bild auf den Atlas zeichnet), vulkane, gezeiten, gestein, boeden (mit
     bodenfeuchte), lagerstaetten (mit seifen), pflanzen, erreichbarkeit (nur Log).
Nicht in der Kette: hoehenmodell_meer.py (Version 5 → 6, feste Grundlage des Reliefs) und die Vorlagen für Gespräche
(relief_vorlage.py, meeresboden_vorlage.py, platten.py), die nur Bilder schreiben.

Ergebnis: Log mit Dauer je Schritt und den Dateien, die der Lauf neu angelegt, geändert oder entfernt hat (verglichen
über den Inhalt in data/world, lore/*.png, lore/*.yaml, lore/ebenen und lore/world/climate-adjusted).

Aufruf aus dem Projektordner:  python tools/welt.py [--ab SCHRITT]
  --ab SCHRITT   erst ab diesem Schritt (z. B. --ab klima, wenn die Absichtskarte unverändert ist)
"""

import argparse
import hashlib
import logging
import subprocess
import sys
import time
from pathlib import Path

import ebenen

log = logging.getLogger("welt")

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = ebenen.ROOT

# (Name für --ab, Werkzeug, Teil der Kette); Reihenfolge = Abhängigkeiten, siehe Modulkommentar
STEPS = [
    ("relief", "relief.py", "Relief"),
    ("relief_seen", "relief_seen.py", "Relief"),
    ("klima", "klima.py", "Land"),
    ("fluesse", "fluesse.py", "Land"),
    ("landmaske", "landmaske.py", "Land"),
    ("klimazonen", "klimazonen.py", "Land"),
    ("gesteinsraeume", "gesteinsraeume.py", "Land"),
    ("meeresboden", "meeresboden.py", "Meeresboden"),
    ("atlas", "atlas.py", "Natur"),          # vor vulkane: lore/vulkane.png zeichnet auf den Atlas
    ("vulkane", "vulkane.py", "Natur"),
    ("gezeiten", "gezeiten.py", "Natur"),
    ("gestein", "gestein.py", "Natur"),
    ("boeden", "boeden.py", "Natur"),
    ("lagerstaetten", "lagerstaetten.py", "Natur"),
    ("pflanzen", "pflanzen.py", "Natur"),
    ("erreichbarkeit", "erreichbarkeit.py", "Natur"),
]

# Wo die Werkzeuge schreiben; nur hier werden Änderungen gesucht
WATCHED = [
    (ROOT / "data" / "world", "**/*"),
    (ROOT / "lore", "*.png"),
    (ROOT / "lore", "*.yaml"),
    (ROOT / "lore" / "ebenen", "**/*"),
    (ROOT / "lore" / "world" / "climate-adjusted", "**/*"),
]
HASH_CHUNK = 1 << 20


def file_digest(path):
    digest = hashlib.blake2b(digest_size=16)
    with path.open("rb") as stream:
        while chunk := stream.read(HASH_CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def snapshot():
    """Inhalt aller beobachteten Dateien als {relativer Pfad: Prüfsumme}."""
    result = {}
    for folder, pattern in WATCHED:
        if not folder.is_dir():
            continue
        for path in folder.glob(pattern):
            if path.is_file():
                result[path.relative_to(ROOT).as_posix()] = file_digest(path)
    return result


def run_step(name, script):
    """Führt ein Werkzeug als eigenen Prozess aus dem Projektordner aus; Rückgabe: Dauer in s. Fehler bricht ab."""
    path = TOOLS_DIR / script
    if not path.is_file():
        raise FileNotFoundError(f"Werkzeug fehlt: {path}")
    log.info("──── Schritt %s (%s)", name, script)
    started = time.perf_counter()
    completed = subprocess.run([sys.executable, str(path)], cwd=ROOT)
    duration = time.perf_counter() - started
    if completed.returncode != 0:
        raise RuntimeError(f"Schritt {name} ({script}) endete mit Code {completed.returncode} nach {duration:.0f} s")
    log.info("──── Schritt %s fertig in %.0f s", name, duration)
    return duration


def log_changes(before, after):
    added = sorted(set(after) - set(before))
    removed = sorted(set(before) - set(after))
    changed = sorted(p for p in set(before) & set(after) if before[p] != after[p])
    unchanged = len(set(before) & set(after)) - len(changed)
    log.info("Dateien: %d geändert, %d neu, %d entfernt, %d unverändert", len(changed), len(added), len(removed),
             unchanged)
    for title, paths in (("geändert", changed), ("neu", added), ("entfernt", removed)):
        for path in paths:
            log.info("  %-9s %s", title, path)


def parse_args(argv):
    names = [name for name, _, _ in STEPS]
    parser = argparse.ArgumentParser(description="Weltkette in einem Lauf (T-140)")
    parser.add_argument("--ab", choices=names, default=names[0], help="erst ab diesem Schritt")
    return parser.parse_args(argv)


def main(argv=None):
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    args = parse_args(sys.argv[1:] if argv is None else argv)
    start_index = next(i for i, (name, _, _) in enumerate(STEPS) if name == args.ab)
    steps = STEPS[start_index:]
    log.info("Weltkette: %d Schritte ab %s", len(steps), args.ab)
    started = time.perf_counter()
    durations = []
    try:
        before = snapshot()
        log.info("Ausgangsstand: %d Dateien", len(before))
        for name, script, part in steps:
            durations.append((name, part, run_step(name, script)))
    except Exception:
        log.exception("Weltkette abgebrochen; die folgenden Schritte sind nicht gelaufen")
        return 1
    finally:
        for name, part, duration in durations:
            log.info("  %-12s %-15s %6.0f s", part, name, duration)
    log_changes(before, snapshot())
    log.info("Weltkette fertig in %.1f min", (time.perf_counter() - started) / 60.0)
    return 0


if __name__ == "__main__":
    sys.exit(main())
