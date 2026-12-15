"""Vorlage für den Meeresboden (T-121): wo Schelfe breit oder schmal werden, wo Rinnen liegen, dazu die Plattengrenzen.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Meeresboden). Das Bild ist ein Vorschlag zum Besprechen und Nachmalen;
die Heightmap ändert dieses Werkzeug nicht.
Quellen (Raster der Weltdaten, 2160 × 1080):
  Heightmap (ebenen.HEIGHTMAP)       Landhöhe hinter der Küste
  data/world/inland_waters.bin           Ozean (Nummer 1), Seen
  data/world/rock_provinces.bin      aktive Ränder (Kollision, Ophiolith, Bögen an einem Graben), Hotspots
  data/world/rivers.bin, flow_direction.bin   Mündungen der Riesenströme bekommen eine Rinne
  lore/platten.yaml                  Platten (tools/platten.py): Rücken, Gräben und Verschiebungen
Ergebnis:
  lore/meeresboden_vorlage.png       Schelf (Breite nach Hinterland), Plattengrenzen, Rinnen M…, mit Legende
Schelfbreite und Rinnen nutzt tools/meeresboden.py.

Annahmen (O - Vorschlag): Schelfe sind vor Tiefland breit und vor aktiven Rändern schmal; Rinnen liegen vor den
Mündungen der Riesenströme.

Aufruf aus dem Projektordner:  python tools/meeresboden_vorlage.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import ebenen
import fluesse
import gesteinsraeume
import platten
import seen

log = logging.getLogger("meeresboden_vorlage")

OUT_IMAGE = ebenen.ROOT / "lore" / "meeresboden_vorlage.png"
GRID_WIDTH, GRID_HEIGHT = ebenen.GRID_SIZE
CELL_KM = ebenen.KM_PER_DEG * 180.0 / GRID_HEIGHT       # Zellhöhe, rund 18,5 km
IMAGE_SCALE = 2                                         # Bild in doppelter Rastergröße, damit Linien und Nummern lesbar sind
SEED_ID = "meeresboden_vorlage"

# Schelf (Annahmen, O - Vorschlag)
HINTERLAND_SIGMA_KM = 250.0     # Landhöhe „hinter der Küste“: geglättet über diesen Umkreis, nur Land gezählt
SHELF_WIDE_KM = 220.0           # Schelfbreite vor Tiefland …
SHELF_NARROW_KM = 30.0          # … vor Bergland
ISLAND_SHELF_FACTOR = 0.3       # Inseln: Schelf höchstens dieser Anteil der Wurzel ihrer Fläche (10.000 km² → 30 km)
LOWLAND_M = 150.0               # bis hierhin gilt das Hinterland als Tiefland …
UPLAND_M = 900.0                # … ab hier als Bergland
ACTIVE_SHELF_KM = 20.0          # vor aktiven Rändern (Kollision, Ophiolith, aktive Bögen)
HOTSPOT_SHELF_KM = 15.0         # um Vulkaninseln
ACTIVE_REACH_KM = 300.0         # aktiver Rand zählt, wenn er so nah an der Küste liegt
SHELF_NOISE_SIGMA_KM = 500.0    # Strukturgröße der Zungen und Buchten am Schelfrand
SHELF_NOISE = 0.6               # Schwankung der Schelfbreite: Faktor exp(± …), breite und schmale Abschnitte im Wechsel
ACTIVE_TYPES = ("COLLISION", "OPHIOLITE")
ARC_TYPES = ("CONTINENTAL_ARC", "ISLAND_ARC")    # aktiv nur an einem Graben (platten.active_arcs, T-123)

# Rinnen
CANYON_MIN_CLASS = 3            # nur Riesenströme (fluesse.py CLASSES: ab 5000 m³/s)
CANYON_MERGE_KM = 150.0         # Mündungsarme eines Deltas näher als das ergeben eine Rinne
CANYON_BEYOND_SHELF_KM = 150.0  # Rinne reicht so weit über den Schelfrand hinaus

LAND_COLORS = [(0, (150, 150, 140)), (600, (175, 170, 155)), (2000, (205, 200, 190)), (4500, (235, 235, 230))]
DEEP_COLOR = (32, 52, 92)
SHELF_COLOR = (110, 185, 215)
CANYON_COLOR = (250, 210, 60)
PLATE_KINDS = ("RUECKEN", "GRABEN", "VERSCHIEBUNG")

LABEL_FONT_SIZE = 26


def checked_grid(name, magic):
    values = ebenen.read_raster(name, magic)
    if values.shape != (GRID_HEIGHT, GRID_WIDTH):
        raise ValueError(f"{name}: {values.shape[1]} × {values.shape[0]} statt {GRID_WIDTH} × {GRID_HEIGHT}")
    return values


def nearest_index(mask):
    """Zeile und Spalte der nächsten True-Zelle je Zelle, Ost-West umlaufend."""
    pad = GRID_WIDTH // 4
    padded = np.concatenate([mask[:, -pad:], mask, mask[:, :pad]], axis=1)
    _, (rows, cols) = ndimage.distance_transform_edt(~padded, return_indices=True)
    return rows[:, pad:pad + GRID_WIDTH], (cols[:, pad:pad + GRID_WIDTH] - pad) % GRID_WIDTH


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def land_smoothed_m(height, land):
    """Mittlere Landhöhe im Umkreis, nur über Land gemittelt (Meer zählt nicht als 0 m)."""
    sigma = HINTERLAND_SIGMA_KM / CELL_KM
    mode = ("nearest", "wrap")
    total = ndimage.gaussian_filter(np.where(land, height, 0.0).astype(np.float32), sigma, mode=mode)
    weight = ndimage.gaussian_filter(land.astype(np.float32), sigma, mode=mode)
    return total / np.maximum(weight, 1e-6)


def shelf_width_km(height, land, rooms, area):
    """Schelfbreite je Landzelle aus Hinterland, Gesteinsraum und Inselgröße; Meerzellen übernehmen die der nächsten
    Küste."""
    hinterland = land_smoothed_m(height, land)
    width = SHELF_WIDE_KM + (SHELF_NARROW_KM - SHELF_WIDE_KM) * smoothstep(
        (hinterland - LOWLAND_M) / (UPLAND_M - LOWLAND_M))
    arcs = np.isin(rooms, [gesteinsraeume.TYPE_ID[key] for key in ARC_TYPES])
    active = np.isin(rooms, [gesteinsraeume.TYPE_ID[key] for key in ACTIVE_TYPES]) | platten.active_arcs(arcs)
    width = np.where(ebenen.wrapped_distance_km(active) <= ACTIVE_REACH_KM, np.minimum(width, ACTIVE_SHELF_KM), width)
    width = np.where(rooms == gesteinsraeume.TYPE_ID["HOTSPOT"], HOTSPOT_SHELF_KM, width)
    labels, count = ebenen.label_wrapped(land)
    sizes = np.bincount(labels.ravel(), weights=area.ravel(), minlength=count + 1)
    width = np.minimum(width, ISLAND_SHELF_FACTOR * np.sqrt(sizes[labels]))
    noise = ebenen.smooth_noise(land.shape, SHELF_NOISE_SIGMA_KM / CELL_KM, ebenen.seeded_rng(SEED_ID))
    width = width * np.exp(SHELF_NOISE * noise)
    rows, cols = nearest_index(land)
    return width[rows, cols]


def canyon_path(start, ocean, coast_km, goal_km):
    """Von der Mündung immer zur Nachbarzelle im Meer, die am weitesten von Land weg ist, bis goal_km erreicht ist."""
    row, col = start
    path = [start]
    while coast_km[row, col] < goal_km[row, col] and len(path) < 200:
        best = None
        for dr, dc in fluesse.NEIGHBOURS:
            r, c = row + dr, (col + dc) % GRID_WIDTH
            if 0 <= r < GRID_HEIGHT and ocean[r, c] and (best is None or coast_km[r, c] > coast_km[best]):
                best = (r, c)
        if best is None or coast_km[best] <= coast_km[row, col]:
            break
        row, col = best
        path.append(best)
    return path


def canyons(ocean, coast_km, shelf_km):
    """Rinnen vor den Mündungen der Riesenströme, quer über den Schelf bis CANYON_BEYOND_SHELF_KM jenseits des Rands."""
    rivers = checked_grid(fluesse.OUT_RASTER.name, fluesse.MAGIC)
    directions = checked_grid(fluesse.OUT_DIRECTION.name, fluesse.DIRECTION_MAGIC)
    mouths = (directions == fluesse.DIRECTION_MOUTH) & (rivers >= CANYON_MIN_CLASS) & (rivers != fluesse.DRY_CLASS[0])
    merged = ndimage.binary_dilation(mouths, iterations=max(1, int(CANYON_MERGE_KM / CELL_KM / 2)))
    labels, count = ebenen.label_wrapped(merged)
    rows, cols = nearest_index(ocean)
    goal = shelf_km + CANYON_BEYOND_SHELF_KM
    result = []
    for label in range(1, count + 1):
        cells = np.argwhere((labels == label) & mouths)
        if len(cells) == 0:
            continue
        row, col = cells[len(cells) // 2]
        path = canyon_path((int(rows[row, col]), int(cols[row, col])), ocean, coast_km, goal)
        result.append((f"M{len(result) + 1}", [(int(row), int(col))] + path))
    log.info("Rinnen: %d vor Riesenströmen", len(result))
    return result

def ramp(values, legend):
    stops = np.array([s for s, _ in legend], np.float32)
    colors = np.array([c for _, c in legend], np.float32)
    return np.stack([np.interp(values, stops, colors[:, i]) for i in range(3)], axis=-1)


def cell_xy(row, col):
    return ((col + 0.5) * IMAGE_SCALE, (row + 0.5) * IMAGE_SCALE)


def lonlat_xy(lon, lat):
    return (((lon + 180.0) % 360.0) / 360.0 * GRID_WIDTH * IMAGE_SCALE, (90.0 - lat) / 180.0 * GRID_HEIGHT * IMAGE_SCALE)


def draw_polyline(draw, points, color, width):
    """Linie über lon/lat-Punkte; Sprünge über die Datumsgrenze werden nicht verbunden."""
    xy = [lonlat_xy(lon, lat) for lon, lat in points]
    for a, b in zip(xy, xy[1:]):
        if abs(a[0] - b[0]) < GRID_WIDTH * IMAGE_SCALE / 2:
            draw.line([a, b], fill=color, width=width)


def label(draw, xy, text, color, font):
    draw.text((xy[0] + 6, xy[1] - 14), text, fill=color, font=font, stroke_width=3, stroke_fill=(0, 0, 0))


def render(height, land, ocean, shelf, pieces, canyon_list):
    image = np.where(land[..., None], ramp(height, LAND_COLORS), np.array(DEEP_COLOR, np.float32))
    image[shelf] = SHELF_COLOR
    image[~land & ~ocean] = (70, 110, 150)
    big = Image.fromarray(image.astype(np.uint8)).resize((GRID_WIDTH * IMAGE_SCALE, GRID_HEIGHT * IMAGE_SCALE),
                                                          Image.NEAREST)
    draw = ImageDraw.Draw(big)
    font = ImageFont.truetype(ebenen.LEGEND_FONT, LABEL_FONT_SIZE)
    for piece in pieces:
        if piece["kind"] in PLATE_KINDS:
            draw_polyline(draw, piece["points"], platten.KIND_COLORS[piece["kind"]], 5)
    for name, path in canyon_list:
        xy = [cell_xy(*cell) for cell in path]
        for a, b in zip(xy, xy[1:]):
            if abs(a[0] - b[0]) < GRID_WIDTH * IMAGE_SCALE / 2:
                draw.line([a, b], fill=CANYON_COLOR, width=5)
        label(draw, xy[-1], name, CANYON_COLOR, font)
    entries = [(SHELF_COLOR, "Schelf (bis 140 m)"), (DEEP_COLOR, "Hang und Tiefsee")]
    entries += [(platten.KIND_COLORS[kind], platten.KIND_TEXT[kind]) for kind in PLATE_KINDS]
    entries += [(CANYON_COLOR, "Rinne M (Riesenstrom)"), ((70, 110, 150), "Seen")]
    ebenen.with_legend(np.array(big), "Meeresboden – Vorschlag", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Meeresboden-Vorlage")
    try:
        water = checked_grid(seen.OUT_NAME, seen.MAGIC)
        ocean, land = water == 1, water == 0
        rooms = checked_grid(gesteinsraeume.OUT_RASTER.name, gesteinsraeume.MAGIC)
        height = ebenen.to_grid(ebenen.surface_m(ebenen.read_heightmap()), GRID_WIDTH, GRID_HEIGHT)
        area = ebenen.cell_area_km2(GRID_HEIGHT, GRID_WIDTH)
        coast_km = ebenen.wrapped_distance_km(~ocean)
        shelf_km = shelf_width_km(height, land, rooms, area)
        shelf = ocean & (coast_km <= shelf_km)
        log.info("Schelf: %.1f Mio. km² (%.1f %% des Ozeans)", float(area[shelf].sum() / 1e6),
                 float(area[shelf].sum() / area[ocean].sum() * 100.0))
        render(height, land, ocean, shelf, platten.build()[4], canyons(ocean, coast_km, shelf_km))
    except Exception:
        log.exception("Meeresboden-Vorlage konnte nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
