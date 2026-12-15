"""Berechnet die Flussebene: Hauptflüsse und Seen aus Höhe und Niederschlag (T-069, T-111).

Regeln: lore/welt_konfiguration.md, Abschnitt 7. Quellen (Abschnitt 6):
  lore/Version 11 HM.png                                       Heightmap (ebenen.HEIGHTMAP): Höhe, Küste, Senken
  lore/world/climate-data/precipitation_annual                 Niederschlag mm/Jahr (Lauf 2026-10-23)
  lore/world/climate-data/temperature_annual_mean              Temperatur °C (für die Verdunstung)
  lore/flussvorgaben.yaml                                      von Hand vorgegebene Flussläufe
Vergleich (nur Vorschau): lore/world/all-layers/06-rivers-raw.png (Lauf 2026-10-10)
Ergebnis:
  data/world/rivers.bin          Kopf + ein Byte Größenklasse je Zelle (0 = kein Fluss), Raster der Klimazonen
  data/world/rivers.yaml         Größenklassen (ID, Namensschlüssel, Mindestabfluss, Farbe)
  data/world/flow_direction.bin  Kopf + ein Byte Abflussrichtung je Zelle (T-075, Abschnitt 10; Werte siehe DIRECTION_*)
  data/world/inland_waters.bin       Land, Ozean, Binnengewässer; dazu inland_waters.yaml und lore/gewaesser.png (tools/seen.py)
  lore/fluesse.png               Ergebnis; lore/fluesse_vergleich.png Ergebnis neben dem Vergleichsbild
  lore/fliessrichtung.png        Abflussrichtung als Farbton

Läuft vor tools/klimazonen.py, das Land, Ozean und Binnengewässer aus inland_waters.bin übernimmt.
Aufruf aus dem Projektordner:  python tools/fluesse.py
Benötigt numpy, Pillow, scipy, PyYAML, numba.
"""

import heapq
import json
import logging
import struct
import sys
from pathlib import Path

import numpy as np
from numba import njit
from PIL import Image
from scipy import ndimage
import yaml

import ebenen
import seen

log = logging.getLogger("fluesse")

ROOT = Path(__file__).resolve().parent.parent
CLIMATE_DATA = ROOT / "lore" / "world" / "climate-data"
SRC_PRECIPITATION = CLIMATE_DATA / "precipitation_annual"
SRC_TEMPERATURE = CLIMATE_DATA / "temperature_annual_mean"
SRC_COURSES = ROOT / "lore" / "flussvorgaben.yaml"
SRC_COMPARE = ROOT / "lore" / "world" / "all-layers" / "06-rivers-raw.png"
OUT_DIR = ROOT / "data" / "world"
OUT_RASTER = OUT_DIR / "rivers.bin"
OUT_TABLE = OUT_DIR / "rivers.yaml"
OUT_DIRECTION = OUT_DIR / "flow_direction.bin"
OUT_IMAGE = ROOT / "lore" / "fluesse.png"
OUT_COMPARE_IMAGE = ROOT / "lore" / "fluesse_vergleich.png"
OUT_DIRECTION_IMAGE = ROOT / "lore" / "fliessrichtung.png"

MAGIC = b"TBRV"
DIRECTION_MAGIC = b"TBFD"
FORMAT_VERSION = 1
WIDTH, HEIGHT = ebenen.GRID_SIZE

PLANET_RADIUS_M = 6371000.0  # Abschnitt 1, Körperparameter
SECONDS_PER_YEAR = 365.256 * 86400.0

# Die Heightmap ist auf rund 60 % des Landes nahezu flach (unter 2 m Abweichung zur Umgebung). Ohne Unruhe laufen die
# Flüsse dort und auf gleichmäßigen Hängen als gerade, parallele Linien. Annahme: Rauschen im Gelände (Standardabweichung
# 100 m, Strukturen von 1–8 Zellen) und zufällige Reihenfolge auf gleicher Höhe ergeben natürlich verzweigte Flüsse;
# 40 m ließ an steilen Küsten noch parallele Linien, 200 m überdeckt das Relief. Fester Startwert, damit das Ergebnis gleich bleibt.
TERRAIN_NOISE_M = 100.0
TERRAIN_NOISE_OCTAVES = [(1.0, 0.5), (3.0, 1.0), (8.0, 1.0)]  # (Glättung in Zellen, Gewicht)
RANDOM_SEED = 1

# Hauptfluss erst ab diesem Einzugsgebiet. Ohne diese Grenze werden an sehr nassen Küsten schon kurze Küstenbäche zum
# Fluss (eine Zelle liefert dort über 20 m³/s). Annahme: 20.000 km², etwa 60 Zellen.
MIN_CATCHMENT_KM2 = 20000.0

# Größenklassen nach mittlerem Abfluss in m³/s.
# Annahme: Grenzen gesetzt, bis die Dichte der Hauptflüsse zum Vergleichsbild passt.
CLASSES = [
    (1, "RIVER", 150.0, (90, 160, 220)),
    (2, "RIVER_LARGE", 1000.0, (50, 120, 210)),
    (3, "RIVER_GREAT", 5000.0, (20, 70, 180)),
]

# Trockenfluss: Flussbett, das nur in der Regenzeit Wasser führt. Ein Lauf, der ohne Verdunstung ein Hauptfluss wäre
# (Abfluss und Einzugsgebiet wie oben), mit Verdunstung aber unter dem kleinsten Mindestabfluss bleibt (Annahme).
DRY_CLASS = (4, "RIVER_DRY", (200, 140, 80))

# Vorgegebene Verläufe werden als Korridor so tief eingeschnitten, dass sie jede Flutung über das umliegende Gelände
# gewinnen. Im Korridor bleibt das Rauschen erhalten, damit der Fluss darin mäandert statt als Linie zu laufen.
COURSE_DEPTH_M = 1000.0
COURSE_RADIUS_CELLS = 2
COURSE_SLOPE_M = 2.0  # Gefälle je Zelle Richtung Mündung

NEIGHBOURS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

# Fließrichtung je Zelle: 0 = Meer, 1–8 = Nachbar aus NEIGHBOURS (1 = Nordwest, 2 = Nord, 3 = Nordost, 4 = West, 5 = Ost,
# 6 = Südwest, 7 = Süd, 8 = Südost), 9 = Küstenzelle, mündet direkt ins Meer, 10 = Endsee: das Wasser verdunstet hier.
# Binnengewässer, die überlaufen, haben eine Richtung wie Land.
DIRECTION_SEA = 0
DIRECTION_MOUTH = 9
DIRECTION_SINK = 10


def read_climate(stem, width, height):
    """Liest eine Ebene der Klimadaten (16-Bit-PNG + JSON mit linearer Kodierung) und skaliert sie aufs Zielraster."""
    meta_path, image_path = stem.with_suffix(".json"), stem.with_suffix(".png")
    for path in (meta_path, image_path):
        if not path.is_file():
            raise FileNotFoundError(f"Quelle fehlt: {path}")
    encoding = json.loads(meta_path.read_text(encoding="utf-8"))["encoding"]
    if encoding["type"] != "linear" or encoding["bits"] != 16:
        raise ValueError(f"{meta_path.name}: Kodierung {encoding['type']}/{encoding['bits']} wird nicht unterstützt")
    raw = np.array(Image.open(image_path)).astype(np.float32)
    values = encoding["encoding_min"] + raw / 65535.0 * (encoding["encoding_max"] - encoding["encoding_min"])
    return np.array(Image.fromarray(values, mode="F").resize((width, height), Image.BILINEAR))


def turc_limit_mm(temperature):
    """L der Formel von Turc: höchste Verdunstung bei dieser Temperatur (mm/Jahr).
    Annahme: Für Kälte unter etwa −8 °C wird L klein; dort verdunstet fast nichts, darum L mindestens 50."""
    t = temperature
    return np.maximum(300.0 + 25.0 * t + 0.05 * t ** 3, 50.0)


def runoff_mm(precipitation, temperature):
    """Abfluss = Niederschlag − Verdunstung. Verdunstung nach der Formel von Turc:
    ET = P / sqrt(0,9 + P² / L²), L = 300 + 25 T + 0,05 T³ (P in mm/Jahr, T in °C)."""
    p = np.maximum(precipitation, 0.0)
    evaporation = p / np.sqrt(0.9 + (p / turc_limit_mm(temperature)) ** 2)
    return np.maximum(p - evaporation, 0.0)


def lake_loss_mm(precipitation, temperature, runoff):
    """Zusätzliche Verdunstung, wenn die Zelle See statt Land ist: offene Wasserfläche verdunstet L (Annahme, O - Vorschlag),
    Land nur die tatsächliche Verdunstung P − Abfluss."""
    return np.maximum(turc_limit_mm(temperature) - (np.maximum(precipitation, 0.0) - runoff), 0.0)


def cell_area_m2(width, height):
    lat = np.radians(90.0 - (np.arange(height) + 0.5) * 180.0 / height)
    area = PLANET_RADIUS_M ** 2 * (2 * np.pi / width) * (np.pi / height) * np.cos(lat)
    return np.broadcast_to(area[:, None], (height, width))


def terrain_noise(shape, rng):
    noise = np.zeros(shape)
    for sigma, weight in TERRAIN_NOISE_OCTAVES:
        layer = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode=("nearest", "wrap"))
        noise += weight * layer / layer.std()
    return TERRAIN_NOISE_M * noise / noise.std()


def flow_network(elevation, ocean, tie_break):
    """Füllt Senken von der Küste aus (Prioritätsflutung) und legt dabei für jede Landzelle fest, wohin sie abfließt.
    Ergebnis: Ziel je Zelle (−1 = mündet ins Meer) und Reihenfolge von der Mündung flussaufwärts.
    Jede Zelle bekommt genau ein Ziel, das vor ihr erreicht wurde; Kreise sind so ausgeschlossen."""
    height, width = elevation.shape
    receiver = np.full(height * width, -1, np.int64)
    visited = ocean.ravel().copy()
    filled = elevation.ravel().astype(np.float64).copy()
    heap = []
    # Start: Landzellen an der Küste, sie münden direkt ins Meer
    coast = ndimage.binary_dilation(ocean, np.ones((3, 3), bool)) & ~ocean
    for index in np.flatnonzero(coast.ravel()):
        heapq.heappush(heap, (filled[index], tie_break[index], int(index)))
        visited[index] = True
    order = []
    while heap:
        level, _, index = heapq.heappop(heap)
        order.append(index)
        y, x = divmod(index, width)
        for dy, dx in NEIGHBOURS:
            ny = y + dy
            if ny < 0 or ny >= height:
                continue
            neighbour = ny * width + (x + dx) % width
            if visited[neighbour]:
                continue
            visited[neighbour] = True
            filled[neighbour] = max(filled[neighbour], level)
            receiver[neighbour] = index
            heapq.heappush(heap, (filled[neighbour], tie_break[neighbour], neighbour))
    raised = (filled - elevation.ravel()) > 0.0
    log.info("Fließnetz: %d Landzellen, %d in aufgefüllten Senken", len(order), int(raised.sum()))
    return receiver, np.array(order, np.int64)


@njit(cache=True)
def _accumulate(local, receiver, order, group_of_head, curve_offsets, curve_values, fixed_loss):
    """Von oben nach unten sammeln. Am Kopf einer Gruppe (Senke oder See) kommt der ganze Zufluss an; eine Senke mit
    Füllkurve läuft nur über, wenn der Zufluss die Verdunstung der ganzen Fläche deckt, sonst gibt sie nichts weiter."""
    total = local.copy()
    inflow = np.zeros(fixed_loss.size)
    for k in range(order.size - 1, -1, -1):
        index = order[k]
        group = group_of_head[index]
        if group >= 0:
            water = total[index]
            inflow[group] = water
            start, end = curve_offsets[group], curve_offsets[group + 1]
            if end > start:
                total[index] = water - curve_values[end - 1] if water >= curve_values[end - 1] else 0.0
            else:
                total[index] = max(water - fixed_loss[group], 0.0)
        target = receiver[index]
        if target >= 0:
            total[target] += total[index]
    return total, inflow


def accumulate(local, receiver, order, groups=(), curves=None, fixed_loss=None):
    """Abfluss sammeln: jede Zelle gibt ihre Menge an ihr Ziel weiter. Jede Gruppe (Zellen eines Sees oder einer Senke)
    zählt als ein Gewässer: alle ihre Zellen geben an die zuerst erreichte Zelle (Kopf) weiter, dort wird verdunstet.
    curves: je Gruppe die Füllkurve (kumulierte Verdunstung) oder None; fixed_loss: sonst feste Verdunstung (m³/s).
    Ergebnis: Menge je Zelle und Zufluss je Gruppe."""
    position = np.empty(receiver.size, np.int64)
    position[order] = np.arange(order.size)
    grouped = receiver.copy()
    group_of_head = np.full(receiver.size, -1, np.int64)
    offsets, values = [0], []
    for number, cells in enumerate(groups):
        head = cells[np.argmin(position[cells])]
        grouped[cells] = head
        grouped[head] = receiver[head]
        group_of_head[head] = number
        curve = curves[number] if curves is not None else None
        values.append(curve if curve is not None else np.zeros(0))
        offsets.append(offsets[-1] + (curve.size if curve is not None else 0))
    loss = np.asarray(fixed_loss if fixed_loss is not None else np.zeros(len(groups)), np.float64)
    curve_values = np.concatenate(values).astype(np.float64) if values else np.zeros(0)
    return _accumulate(local.ravel().astype(np.float64), grouped, order, group_of_head, np.array(offsets, np.int64),
                       curve_values, loss)


def course_cells(points, width, height):
    """Zellen entlang eines Verlaufs ([Länge, Breite] je Punkt), von der Quelle zur Mündung, ohne Wiederholung."""
    cells = []
    for (lon0, lat0), (lon1, lat1) in zip(points, points[1:]):
        x0, y0 = (lon0 + 180.0) / 360.0 * width, (90.0 - lat0) / 180.0 * height
        x1, y1 = (lon1 + 180.0) / 360.0 * width, (90.0 - lat1) / 180.0 * height
        steps = int(np.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2)) + 1
        for t in np.linspace(0.0, 1.0, steps):
            cell = (int(np.clip(y0 + (y1 - y0) * t, 0, height - 1)), int(x0 + (x1 - x0) * t) % width)
            if not cells or cells[-1] != cell:
                cells.append(cell)
    return cells


def carve_courses(elevation, noise, water):
    """Schneidet die vorgegebenen Verläufe als Korridor ein: tief unter das Gelände, zur Mündung hin fallend, mit dem
    Rauschen des Geländes. Der Verlauf muss im Meer oder in einem Binnengewässer enden."""
    if not SRC_COURSES.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_COURSES}")
    data = yaml.safe_load(SRC_COURSES.read_text(encoding="utf-8")) or {}
    height, width = elevation.shape
    carved = elevation + noise
    for course in data.get("courses") or []:
        course_id = course.get("id")
        points = course.get("points") or []
        if not course_id or len(points) < 2:
            raise ValueError(f"Flussvorgabe {course_id!r}: id und mindestens zwei Punkte nötig")
        for lon, lat in points:
            if not (-180.0 <= lon <= 180.0 and -90.0 <= lat <= 90.0):
                raise ValueError(f"Flussvorgabe {course_id}: Punkt ({lon}, {lat}) liegt nicht auf der Karte")
        cells = course_cells(points, width, height)
        if not water[cells[-1]]:
            raise ValueError(f"Flussvorgabe {course_id}: letzter Punkt liegt nicht im Meer oder in einem Binnengewässer")
        corridor = np.full((height, width), np.inf)
        for step, (y, x) in enumerate(cells):
            for dy in range(-COURSE_RADIUS_CELLS, COURSE_RADIUS_CELLS + 1):
                for dx in range(-COURSE_RADIUS_CELLS, COURSE_RADIUS_CELLS + 1):
                    ny, nx = y + dy, (x + dx) % width
                    if 0 <= ny < height and dy * dy + dx * dx <= COURSE_RADIUS_CELLS ** 2:
                        corridor[ny, nx] = min(corridor[ny, nx], -COURSE_DEPTH_M - (len(cells) - step) * COURSE_SLOPE_M)
        inside = np.isfinite(corridor) & ~water
        carved[inside] = np.minimum(carved[inside], corridor[inside] + noise[inside])
        log.info("Flussvorgabe %s eingeschnitten: %d Zellen", course_id, len(cells))
    return carved


def topological_order(receiver, active):
    """Reihenfolge von der Mündung flussaufwärts (jedes Ziel vor seinen Zuflüssen), nach Kahn von den Quellen her."""
    flows = receiver >= 0
    inflow = np.bincount(receiver[flows], minlength=receiver.size)
    frontier = np.flatnonzero(active & (inflow == 0))
    levels = []
    while frontier.size:
        levels.append(frontier)
        targets = receiver[frontier]
        unique, counts = np.unique(targets[targets >= 0], return_counts=True)
        inflow[unique] -= counts
        frontier = unique[inflow[unique] == 0]
    order = np.concatenate(levels)[::-1] if levels else np.zeros(0, np.int64)
    if order.size != int(active.sum()):
        raise ValueError(f"Fließnetz enthält Kreise: {int(active.sum()) - order.size} Zellen nicht erreicht")
    return order


def find_lakes(receiver, order, elevation, ocean, sea_lakes, local, loss_m3s, area_km2):
    """Zufluss je Senke im Fließnetz messen, daraus die Seen (tools/seen.py). Gezeichnetes Wasser (sea_lakes) ist der
    Boden seiner Senke und bleibt immer See.
    Die Füllkurven gelten von oben nach unten: ein Endsee flussaufwärts gibt den Senken darunter nichts weiter."""
    basins = seen.find_basins(elevation, ocean, sea_lakes, loss_m3s)
    groups = [basin.cells for basin in basins]
    curves = [basin.cumulative_loss for basin in basins]
    _, inflow = accumulate(local, receiver, order, groups, curves, np.zeros(len(basins)))
    lakes = seen.balance(basins, inflow, loss_m3s, area_km2)
    seen.log_lakes(lakes, area_km2)
    return lakes


def build(meters):
    """Flüsse und Seen aus einer Heightmap in Metern (ebenen.read_heightmap)."""
    width, height = WIDTH, HEIGHT
    ocean, sea_lakes = ebenen.water_on_grid(meters, width, height)
    elevation = ebenen.to_grid(ebenen.surface_m(meters), width, height)
    precipitation = read_climate(SRC_PRECIPITATION, width, height)
    temperature = read_climate(SRC_TEMPERATURE, width, height)
    runoff = np.where(ocean, 0.0, runoff_mm(precipitation, temperature))
    log.info("Abfluss: Mittel über Land %.0f mm/Jahr (Niederschlag %.0f mm/Jahr)",
             runoff[~ocean].mean(), precipitation[~ocean].mean())
    area_km2 = ebenen.cell_area_km2(height, width)
    local = runoff / 1000.0 * cell_area_m2(width, height) / SECONDS_PER_YEAR  # m³/s je Zelle
    rng = np.random.default_rng(RANDOM_SEED)
    base = carve_courses(elevation, terrain_noise(elevation.shape, rng), ocean | sea_lakes)
    tie_break = rng.random(height * width)
    receiver, order = flow_network(base, ocean, tie_break)
    loss_m3s = np.where(ocean, 0.0, lake_loss_mm(precipitation, temperature, runoff)) / 1000.0 *         cell_area_m2(width, height) / SECONDS_PER_YEAR
    lakes = find_lakes(receiver, order, elevation, ocean, sea_lakes, local, loss_m3s, area_km2)

    # In Endsenken fließt alles zum See und endet dort; Seen mit Abfluss verlieren die Verdunstung ihrer Fläche
    receiver = seen.route_into_sinks(receiver, lakes, elevation, tie_break)
    order = topological_order(receiver, ~ocean.ravel())
    groups = lakes.passing()
    losses = [loss_m3s.ravel()[cells].sum() for cells in groups]
    discharge, _ = accumulate(local, receiver, order, groups, fixed_loss=losses)
    rain_only = np.where(ocean, 0.0, precipitation) / 1000.0 * cell_area_m2(width, height) / SECONDS_PER_YEAR
    discharge_without_evaporation, _ = accumulate(rain_only, receiver, order)
    catchment, _ = accumulate(np.where(ocean, 0.0, area_km2), receiver, order)
    discharge, discharge_without_evaporation, catchment = (values.reshape(height, width) for values in
                                                           (discharge, discharge_without_evaporation, catchment))
    water = seen.raster(lakes, ocean) != seen.LAND
    smallest = CLASSES[0][2]
    rivers = np.zeros((height, width), np.uint8)
    rivers[(discharge < smallest) & (discharge_without_evaporation >= smallest)] = DRY_CLASS[0]
    for class_id, _, minimum, _ in CLASSES:
        rivers[discharge >= minimum] = class_id
    rivers[(catchment < MIN_CATCHMENT_KM2) | water] = 0
    log.info("Größter Abfluss: %.0f m³/s", discharge[~ocean].max())
    return rivers, flow_directions(receiver, ocean, lakes.sink_mask()), lakes, ocean, area_km2


def flow_directions(receiver, ocean, sinks):
    """Ziel je Zelle → Richtungscode (siehe DIRECTION_*). Ost-West läuft über die Datumsgrenze."""
    height, width = ocean.shape
    index = np.arange(height * width)
    has_target = receiver >= 0
    dy = np.where(has_target, receiver // width - index // width, 0)
    dx = np.where(has_target, receiver % width - index % width, 0)
    dx = (dx + 1) % width - 1  # −1, 0, 1 auch über die Datumsgrenze
    directions = np.full(height * width, DIRECTION_MOUTH, np.uint8)
    for code, (oy, ox) in enumerate(NEIGHBOURS, start=1):
        directions[has_target & (dy == oy) & (dx == ox)] = code
    unknown = has_target & ((np.abs(dy) > 1) | (np.abs(dx) > 1) | ((dy == 0) & (dx == 0)))
    if unknown.any():
        raise ValueError(f"Fließnetz: {int(unknown.sum())} Zellen fließen nicht in eine Nachbarzelle")
    directions[sinks.ravel()] = DIRECTION_SINK
    directions[ocean.ravel()] = DIRECTION_SEA
    log.info("Fließrichtung: %d Landzellen, %d münden direkt ins Meer, %d in Endseen",
             int((directions != DIRECTION_SEA).sum()), int((directions == DIRECTION_MOUTH).sum()),
             int((directions == DIRECTION_SINK).sum()))
    return directions.reshape(height, width)


def drains_to_sink(directions):
    """Zellen, deren Wasser entlang der Fließrichtung in einem Endsee oder einer Endsenke endet (DIRECTION_SINK)."""
    height, width = directions.shape
    index = np.arange(height * width)
    target = index.copy()
    flat = directions.ravel()
    for code, (dy, dx) in enumerate(NEIGHBOURS, start=1):
        cells = np.flatnonzero(flat == code)
        rows = cells // width + dy
        inside = (rows >= 0) & (rows < height)
        target[cells[inside]] = rows[inside] * width + (cells[inside] % width + dx) % width
    # Zeiger verdoppeln, bis jede Zelle an ihrem Ende steht (Meer, Mündung, Endsee oder Rand)
    for _ in range(64):
        jumped = target[target]
        if np.array_equal(jumped, target):
            break
        target = jumped
    else:
        raise ValueError("flow_direction.bin: Fließnetz enthält Kreise")
    ends = flat[target] == DIRECTION_SINK
    log.info("Wasser endet in Endsee oder Endsenke: %d von %d Zellen", int(ends.sum()), int((flat != DIRECTION_SEA).sum()))
    return ends.reshape(height, width)


def write_raster(values, path, magic):
    """Format: 4 Byte Kennung („TBRV“ Größenklasse, 0 = kein Fluss; „TBFD“ Fließrichtung), dann uint32 Version, Breite,
    Höhe (Little Endian), danach Breite × Höhe Bytes, zeilenweise von Norden nach Süden, Spalten ab 180° W."""
    height, width = values.shape
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as file:
        file.write(magic)
        file.write(struct.pack("<III", FORMAT_VERSION, width, height))
        file.write(np.ascontiguousarray(values, np.uint8).tobytes())
    log.info("Raster geschrieben: %s (%d Bytes)", path, path.stat().st_size)


def write_table():
    lines = [
        "# Hauptflüsse, Größenklassen nach mittlerem Abfluss (lore/welt_konfiguration.md Abschnitt 7).",
        "# Erzeugt von tools/fluesse.py, nicht von Hand ändern. 0 im Raster = kein Fluss.",
        f"raster: {OUT_RASTER.name}",
        "classes:",
    ]
    for class_id, key, minimum, color in CLASSES:
        lines.append(f"  - {{ id: {class_id}, name_key: {key}, seasonal: false, min_discharge_m3s: {minimum:g}, "
                     f"color: [{color[0]}, {color[1]}, {color[2]}] }}")
    dry_id, dry_key, dry_color = DRY_CLASS
    lines.append(f"  - {{ id: {dry_id}, name_key: {dry_key}, seasonal: true, min_discharge_m3s: 0, "
                 f"color: [{dry_color[0]}, {dry_color[1]}, {dry_color[2]}] }}")
    OUT_TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Klassentabelle geschrieben: %s", OUT_TABLE)


def background(land):
    return np.where(land[..., None], np.array([200, 195, 175], np.uint8), np.array([30, 40, 60], np.uint8))


def write_images(rivers, directions, land):
    """Ergebnis, Ergebnis neben dem Vergleichsbild des gültigen Laufs und Fließrichtung als Farbton."""
    height, width = rivers.shape
    image = background(land)
    for class_id, _, _, color in CLASSES + [(DRY_CLASS[0], None, None, DRY_CLASS[2])]:
        image[rivers == class_id] = color
    result = Image.fromarray(image.astype(np.uint8))
    result.save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)
    if not SRC_COMPARE.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_COMPARE}")
    compare = Image.open(SRC_COMPARE).convert("RGB").resize((width, height), Image.BOX)
    sheet = Image.new("RGB", (width * 2, height))
    sheet.paste(result, (0, 0))
    sheet.paste(compare, (width, 0))
    sheet.save(OUT_COMPARE_IMAGE)
    log.info("Bild geschrieben: %s", OUT_COMPARE_IMAGE)
    # Farbton = Richtung im Uhrzeigersinn ab Nord, Mündungen weiß
    image = background(land)
    for code, (dy, dx) in enumerate(NEIGHBOURS, start=1):
        hue = (np.arctan2(dx, -dy) / (2 * np.pi)) % 1.0
        rgb = Image.new("HSV", (1, 1), (int(hue * 255), 200, 230)).convert("RGB").getpixel((0, 0))
        image[directions == code] = rgb
    image[directions == DIRECTION_MOUTH] = (255, 255, 255)
    image[directions == DIRECTION_SINK] = (0, 0, 0)
    Image.fromarray(image.astype(np.uint8)).save(OUT_DIRECTION_IMAGE)
    log.info("Bild geschrieben: %s", OUT_DIRECTION_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    try:
        rivers, directions, lakes, ocean, area_km2 = build(ebenen.read_heightmap())
        counts = np.bincount(rivers.ravel(), minlength=DRY_CLASS[0] + 1)
        ids = [class_id for class_id, *_ in CLASSES] + [DRY_CLASS[0]]
        log.info("Zellen je Klasse: %s", {class_id: int(counts[class_id]) for class_id in ids})
        write_raster(rivers, OUT_RASTER, MAGIC)
        write_table()
        write_raster(directions, OUT_DIRECTION, DIRECTION_MAGIC)
        seen.write(lakes, ocean, area_km2)
        write_images(rivers, directions, seen.raster(lakes, ocean) == seen.LAND)
    except Exception:
        log.exception("Flussebene konnte nicht erzeugt werden")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
