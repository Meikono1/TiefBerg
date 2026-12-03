"""Vorlage der Relief-Absichtskarte (T-112): heutiges Relief grob in Klassen, zum Nachmalen von Hand.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Relief-Absichtskarte).
Quellen:
  lore/Version 5 HM.png              Heightmap, 16 Bit, 8192 × 4096, Grauwert × 8849 m, Meer = 0
  lore/Version5 Meermaske.png        255 = Land, 0 = Meer, 8192 × 4096
  data/world/gesteinsraeume.bin      Gesteinsraum je Zelle (tools/gesteinsraeume.py), 2160 × 1080
Ergebnis:
  lore/relief_absicht_vorlage.png    4096 × 2048, nur Klassenfarben (CLASSES), Meer dunkelblau
Die nachgemalte Fassung speichert der Entwickler als lore/relief_absicht.png; dieses Werkzeug schreibt sie nie.

Aufruf aus dem Projektordner:  python tools/relief_vorlage.py
Benötigt numpy, Pillow, scipy.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

import ebenen

log = logging.getLogger("relief_vorlage")

SRC_HEIGHT = ebenen.ROOT / "lore" / "Version 5 HM.png"
SRC_MASK = ebenen.ROOT / "lore" / "Version5 Meermaske.png"
SRC_ROOMS = "gesteinsraeume.bin"
SRC_ROOMS_MAGIC = b"TBGR"
OUT_IMAGE = ebenen.ROOT / "lore" / "relief_absicht_vorlage.png"
WIDTH, HEIGHT = 4096, 2048
SOURCE_WIDTH, SOURCE_HEIGHT = 8192, 4096
PEAK_M = 8849.0

# Klassen der Absichtskarte: ID, Schlüssel, Farbe. Gilt auch für das Reliefwerkzeug (T-113).
CLASSES = [
    (0, "MEER", (30, 40, 60)),
    (1, "TIEFLAND", (140, 200, 100)),
    (2, "HUEGELLAND", (200, 210, 90)),
    (3, "BECKEN", (90, 190, 180)),
    (4, "TAFELLAND", (230, 150, 60)),
    (5, "ALTGEBIRGE", (150, 100, 60)),
    (6, "HOCHGEBIRGE", (200, 50, 50)),
    (7, "EISSCHILD", (255, 255, 255)),
]
CLASS_ID = {key: class_id for class_id, key, _ in CLASSES}

# Gesteinsräume (data/world/gesteinsraeume.yaml), die junges Hochgebirge tragen
YOUNG_ROOMS = {4, 5, 6, 7, 9}         # KOLLISION, OPHIOLITH, KUESTENBOGEN, INSELBOGEN, HOTSPOT
OLD_ROOM = 3                          # ALTGEBIRGE
BASIN_ROOM = 2                        # BECKEN
RIFT_ROOM = 8                         # GRABEN
ICE_ROOM = 10                         # EISSCHILD

# Annahmen (O - Vorschlag): Schwellen der Vorbelegung. Nur ein Startpunkt, der Entwickler malt nach.
LOWLAND_BELOW_M = 300.0
YOUNG_FROM_M = 1800.0                 # Hochgebirge in jungen Gesteinsräumen
ANY_HIGH_FROM_M = 3000.0              # Hochgebirge überall
OLD_FROM_M = 700.0                    # Altgebirge im Gesteinsraum ALTGEBIRGE
RUGGED_FROM_M = 1000.0                # Altgebirge anderswo, wenn das Gelände unruhig ist
PLATEAU_FROM_M = 600.0                # Tafelland: hoch und …
PLATEAU_RELIEF_M = 120.0              # … ruhig (Standardabweichung der Umgebung darunter)
RELIEF_SIGMA_PX = 8                   # Umgebung für die Unruhe (rund 0,35°)
BASIN_ROOM_DEPTH_M = 50.0             # Becken: Gesteinsraum BECKEN, wenn so viel unter dem weiten Umland …
BASIN_COAST_KM = 150.0                # … und so weit von der Küste (sonst Küstenebene); GRABEN immer
DEPRESSION_SIGMA_PX = 70              # weites Umland (rund 3°)
CLOSED_DEPTH_M = 20.0                 # sonst nur geschlossene Senken (ohne Abfluss) ab dieser Tiefe …
CLOSED_SCALE = 4                      # … auf grobem Raster gesucht, damit kleine Rauschsenken nicht zählen
MAJORITY_SIZE = 5                     # Mehrheitsfilter gegen Sprenkel (Pixel)


def read_inputs():
    for path in (SRC_HEIGHT, SRC_MASK):
        if not path.is_file():
            raise FileNotFoundError(f"Quelle fehlt: {path}")
    raw = Image.open(SRC_HEIGHT)
    mask = Image.open(SRC_MASK).convert("L")
    for name, image in ((SRC_HEIGHT.name, raw), (SRC_MASK.name, mask)):
        if image.size != (SOURCE_WIDTH, SOURCE_HEIGHT):
            raise ValueError(f"{name}: {image.size[0]} × {image.size[1]} statt {SOURCE_WIDTH} × {SOURCE_HEIGHT}")
    meters = np.array(raw).astype(np.float32) / 65535.0 * PEAK_M
    height = meters.reshape(HEIGHT, 2, WIDTH, 2).mean(axis=(1, 3))
    land = (np.array(mask) > 127).reshape(HEIGHT, 2, WIDTH, 2).mean(axis=(1, 3)) >= 0.5
    rooms = np.array(Image.fromarray(ebenen.read_raster(SRC_ROOMS, SRC_ROOMS_MAGIC)).resize((WIDTH, HEIGHT),
                                                                                           Image.NEAREST))
    return height, land, rooms


def local_relief(height, land):
    """Standardabweichung der Landhöhe in der Umgebung (normierte Faltung, Meer zählt nicht)."""
    weight = ndimage.gaussian_filter(land.astype(np.float32), RELIEF_SIGMA_PX, mode=("nearest", "wrap"))
    values = np.where(land, height, 0.0).astype(np.float32)
    mean = ndimage.gaussian_filter(values, RELIEF_SIGMA_PX, mode=("nearest", "wrap")) / np.maximum(weight, 1e-6)
    square = ndimage.gaussian_filter(values * values, RELIEF_SIGMA_PX, mode=("nearest", "wrap")) \
        / np.maximum(weight, 1e-6)
    return np.sqrt(np.maximum(square - mean * mean, 0.0))


def wide_surroundings(height, land):
    weight = ndimage.gaussian_filter(land.astype(np.float32), DEPRESSION_SIGMA_PX, mode=("nearest", "wrap"))
    values = np.where(land, height, 0.0).astype(np.float32)
    return ndimage.gaussian_filter(values, DEPRESSION_SIGMA_PX, mode=("nearest", "wrap")) / np.maximum(weight, 1e-6)


def closed_depth(height, land):
    """Tiefe unter dem Überlauf der eigenen Senke, auf grobem Raster gefüllt und zurück auf volle Auflösung."""
    rows, cols = HEIGHT // CLOSED_SCALE, WIDTH // CLOSED_SCALE
    coarse = height.reshape(rows, CLOSED_SCALE, cols, CLOSED_SCALE).mean(axis=(1, 3)).astype(np.float64)
    coarse_land = land.reshape(rows, CLOSED_SCALE, cols, CLOSED_SCALE).mean(axis=(1, 3)) >= 0.5
    depth = ebenen.fill_depth(coarse, ~coarse_land).astype(np.float32)
    return np.array(Image.fromarray(depth, mode="F").resize((WIDTH, HEIGHT), Image.BILINEAR))


def classify(height, land, rooms):
    relief = local_relief(height, land)
    surroundings = wide_surroundings(height, land)
    young = np.isin(rooms, list(YOUNG_ROOMS))

    classes = np.full(height.shape, CLASS_ID["HUEGELLAND"], np.uint8)
    classes[height < LOWLAND_BELOW_M] = CLASS_ID["TIEFLAND"]
    inland = ebenen.wrapped_distance_km(~land) >= BASIN_COAST_KM
    basin = (rooms == RIFT_ROOM) | ((rooms == BASIN_ROOM) & inland & (height < surroundings - BASIN_ROOM_DEPTH_M)) \
        | (closed_depth(height, land) >= CLOSED_DEPTH_M)
    classes[basin] = CLASS_ID["BECKEN"]
    classes[(height >= PLATEAU_FROM_M) & (relief < PLATEAU_RELIEF_M)] = CLASS_ID["TAFELLAND"]
    old = ((rooms == OLD_ROOM) & (height >= OLD_FROM_M)) | ((height >= RUGGED_FROM_M) & (relief >= PLATEAU_RELIEF_M))
    classes[old] = CLASS_ID["ALTGEBIRGE"]
    classes[(young & (height >= YOUNG_FROM_M)) | (height >= ANY_HIGH_FROM_M)] = CLASS_ID["HOCHGEBIRGE"]
    classes[rooms == ICE_ROOM] = CLASS_ID["EISSCHILD"]

    classes = majority(classes, land)
    classes[~land] = CLASS_ID["MEER"]
    return classes


def majority(classes, land):
    """Häufigste Landklasse im Fenster; entfernt Sprenkel, ohne Meer hineinzuziehen."""
    best = classes.copy()
    best_count = np.zeros(classes.shape, np.float32)
    for class_id, key, _ in CLASSES:
        if key == "MEER":
            continue
        count = ndimage.uniform_filter(((classes == class_id) & land).astype(np.float32), MAJORITY_SIZE,
                                       mode=("nearest", "wrap"))
        better = count > best_count
        best[better] = class_id
        best_count[better] = count[better]
    return np.where(land, best, classes)


def write_image(classes):
    palette = np.array([color for _, _, color in CLASSES], np.uint8)
    Image.fromarray(palette[classes]).save(OUT_IMAGE)
    log.info("Vorlage geschrieben: %s", OUT_IMAGE)


def log_shares(classes, land):
    area = ebenen.cell_area_km2(HEIGHT, WIDTH)
    for class_id, key, _ in CLASSES:
        if key != "MEER":
            log.info("%-12s %5.1f %% der Landfläche", key, ebenen.coverage_percent(classes == class_id, land, area))


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Vorlage der Relief-Absichtskarte")
    try:
        height, land, rooms = read_inputs()
        classes = classify(height, land, rooms)
        log_shares(classes, land)
        write_image(classes)
    except Exception:
        log.exception("Vorlage fehlgeschlagen")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
