"""Erreichbarkeitsprüfung: wie weit jedes Volk von einem Rohstoff entfernt ist (T-128).

Regeln: lore/welt_konfiguration.md Abschnitt 10 (Erreichbarkeit).
Quellen:
  data/world/climate_zones.bin     Land und Wasser
  data/world/rocks.bin             Gesteins-Layer (z. B. obsidian), tools/gestein.py
  data/world/deposits.bin          Lagerstätten-Layer (z. B. tin), tools/lagerstaetten.py
  data/peoples/cultures.yaml       Mittelpunkt und Radius je Volk
Ergebnis (nur Log, keine Datei):
  je Gruppe und Volk: Anteil des Heimatgebiets in Tages-, Wochen- und Monatsreise und der kleinste Abstand,
  dazu eine Zusammenfassung je Gruppe.

Das Heimatgebiet ist genähert als Land im Radius um den Mittelpunkt (nicht das berechnete Gebiet aus
HomelandCalculator). Abstände sind Luftlinie über Land und Meer, ohne Gelände (ebenen.wrapped_distance_km).

Aufruf aus dem Projektordner:
  python tools/erreichbarkeit.py                      alle Standardgruppen
  python tools/erreichbarkeit.py Zinn Kupfer          nur diese Standardgruppen
  python tools/erreichbarkeit.py "Waschgold=gold_seife"   eigene Gruppe: Name=Layer,Layer
Benötigt numpy, PyYAML.
"""

import logging
import sys
import time
from pathlib import Path

import numpy as np
import yaml

import ebenen

log = logging.getLogger("erreichbarkeit")

ROOT = Path(__file__).resolve().parent.parent
SRC_PEOPLES = ROOT / "data" / "peoples" / "cultures.yaml"

# Reisestrecken (welt_konfiguration.md Abschnitt 4 Vulkane, Erreichbarkeit): Tag, Woche, Monat
TRAVEL_KM = (("Tagesreise", 30.0), ("Wochenreise", 150.0), ("Monatsreise", 600.0))
# Zusammenfassung: wie viele Völker weiter als diese Strecken entfernt sind
FAR_KM = (600.0, 1200.0, 2000.0, 3000.0)

DEFAULT_GROUPS = {
    "Zinn": ["tin", "placer_tin"],
    "Zinnseife": ["placer_tin"],
    "Kupfer": ["native_copper", "porphyry_copper", "sedimentary_copper", "vein_copper"],
    "Eisen": ["banded_iron", "bog_iron", "laterite_iron", "magnetite", "hematite", "iron_sand",
              "meteoric_iron"],
    "Salz": ["rock_salt", "sea_salt"],
    "Obsidian": ["obsidian"],
    "Feuerstein": ["flint"],
}


def parse_groups(args):
    if not args:
        return dict(DEFAULT_GROUPS)
    groups = {}
    for arg in args:
        if "=" in arg:
            name, ids = arg.split("=", 1)
            groups[name.strip()] = [i.strip() for i in ids.split(",") if i.strip()]
        elif arg in DEFAULT_GROUPS:
            groups[arg] = DEFAULT_GROUPS[arg]
        else:
            raise ValueError(f"Unbekannte Gruppe {arg!r}; bekannt: {', '.join(DEFAULT_GROUPS)} oder Name=Layer,Layer")
    return groups


def read_layers():
    layers = dict(ebenen.read_layer_file("rocks.bin", b"TBRK"))
    for key, values in ebenen.read_layer_file("deposits.bin", b"TBDP").items():
        if key in layers:
            raise ValueError(f"Layer {key!r} steht in rocks.bin und deposits.bin")
        layers[key] = values
    return layers


def read_homelands(land):
    """Je Volk (ID, Landmaske im Radius um den Mittelpunkt), in der Reihenfolge der Datei."""
    if not SRC_PEOPLES.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_PEOPLES}")
    data = yaml.safe_load(SRC_PEOPLES.read_text(encoding="utf-8")) or {}
    height, width = land.shape
    lat = np.radians(ebenen.lat_of_rows(height))[:, None]
    lon = np.radians(ebenen.lon_of_cols(width))[None, :]
    homelands = []
    for culture in data.get("cultures") or []:
        for people in culture.get("peoples") or []:
            center_lat, center_lon = np.radians(people["center"][1]), np.radians(people["center"][0])
            a = (np.sin((lat - center_lat) / 2) ** 2
                 + np.cos(lat) * np.cos(center_lat) * np.sin((lon - center_lon) / 2) ** 2)
            distance = 2 * ebenen.PLANET_RADIUS_KM * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0)))
            home = (distance <= people["radius"] * ebenen.KM_PER_DEG) & land
            if not home.any():
                log.warning("%s: kein Land im Radius, Volk wird übersprungen", people["id"])
                continue
            homelands.append((people["id"], home))
    log.info("Völker geladen: %d", len(homelands))
    return homelands


def check_group(name, ids, layers, homelands):
    missing = [i for i in ids if i not in layers]
    if missing:
        raise ValueError(f"Gruppe {name}: Layer fehlen: {', '.join(missing)}")
    mask = np.logical_or.reduce([layers[i] > 0 for i in ids])
    if not mask.any():
        log.warning("Gruppe %s: kein Vorkommen", name)
        return
    distance = ebenen.wrapped_distance_km(mask)
    rows = []
    for people_id, home in homelands:
        values = distance[home]
        shares = [float((values <= km).mean()) for _, km in TRAVEL_KM]
        rows.append((people_id, float(values.min()), shares))
    rows.sort(key=lambda row: row[1])
    header = ", ".join(label for label, _ in TRAVEL_KM)
    log.info("== %s (%s) ==  Volk, kleinster Abstand, Anteil des Gebiets in %s", name, ", ".join(ids), header)
    for people_id, nearest, shares in rows:
        log.info("%s: %-14s %6.0f km  %s", name, people_id, nearest,
                 "  ".join(f"{share * 100:5.0f}%" for share in shares))
    nearest = np.array([row[1] for row in rows])
    reached = [sum(1 for row in rows if row[2][i] > 0) for i in range(len(TRAVEL_KM))]
    log.info("%s: Völker mit Vorkommen in %s; weiter als %s; weitester Abstand %.0f km", name,
             ", ".join(f"{label} {count}" for (label, _), count in zip(TRAVEL_KM, reached)),
             ", ".join(f"{km:.0f} km {int((nearest > km).sum())}" for km in FAR_KM), nearest.max())


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    try:
        groups = parse_groups(sys.argv[1:])
        zones = ebenen.read_raster("climate_zones.bin", b"TBCZ")
        land = ~np.isin(zones, list(ebenen.WATER_ZONES))
        layers = read_layers()
        homelands = read_homelands(land)
        for name, ids in groups.items():
            check_group(name, ids, layers, homelands)
    except Exception:
        log.exception("Erreichbarkeit konnte nicht geprüft werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
