"""Seen im Relief (T-119): Seen vertiefen, Grabensee mit Rinne und unregelmäßigem Ufer, uralter Einschlagskrater.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Seen im Relief, Export Version 9).
Quellen:
  lore/Version 8 HM.png            Heightmap aus tools/relief.py; daraus rechnet das Werkzeug die Seen selbst
                                   (Wasserbilanz wie tools/fluesse.py), es braucht keine früheren Ergebnisse
  lore/reliefformen.yaml           Sonderformen: Grabensee, Einschlagskrater
Ergebnis:
  lore/Version 9 HM.png            Heightmap 16 Bit, 8192 × 4096, Skala wie Version 8 (ebenen.SCALE_TO_V9)
  lore/relief_seen.png             Seetiefen (halbe Auflösung) mit Legende

Seeböden unter 0 m zählen in allen Werkzeugen als gezeichnetes Wasser: Diese Seen bleiben immer See.
Aufruf aus dem Projektordner:  python tools/relief_seen.py
Benötigt numpy, Pillow, scipy, PyYAML, numba.
"""

import logging
import sys
import time

import numpy as np
import yaml
from PIL import Image
from scipy import ndimage

import ebenen
import fluesse
import landmaske
import seen

log = logging.getLogger("relief_seen")

SRC_HEIGHT = ebenen.ROOT / "lore" / "Version 8 HM.png"    # Ergebnis von tools/relief.py
SRC_FORMS = ebenen.ROOT / "lore" / "reliefformen.yaml"
OUT_HEIGHT = ebenen.ROOT / "lore" / "Version 9 HM.png"   # Skala ebenen.SCALE_TO_V9
OUT_IMAGE = ebenen.ROOT / "lore" / "relief_seen.png"
WIDTH, HEIGHT = ebenen.HEIGHTMAP_SIZE
GRID_WIDTH, GRID_HEIGHT = ebenen.GRID_SIZE
PIXEL_KM = ebenen.KM_PER_DEG * 180.0 / HEIGHT            # Pixelhöhe, rund 4,9 km
SEED_ID = "relief_seen"

# Annahmen (O - Vorschlag, Abschnitt 4 Seen im Relief)
DEPTH_PER_KM = 3.5              # größte Tiefe eines Sees je km größtem Uferabstand …
DEPTH_MAX_M = 600.0             # … höchstens (Sonderformen ausgenommen); das Rauschen geht nie darüber
DEPTH_PROFILE = 0.7             # Profil (Uferabstand / größter Uferabstand)^p: kleiner = steileres Ufer, flacherer Boden
DEPTH_NOISE = 0.25              # Schwankung der Tiefe (Anteil), Strukturen …
DEPTH_NOISE_PX = 12.0           # … um rund 60 km
MIN_LAKE_PX = 20                # kleinere Wasserflächen bleiben, wie sie sind
SHORE_BAND_KM = 60.0            # Grabensee: Ufer wird in diesem Band verändert …
SHORE_NOISE_M = 45.0            # … um bis zu so viel Höhe …
SHORE_NOISE_PX = (16.0, 6.0)    # … in Strukturen um rund 80 und 30 km (Buchten, Landzungen)
CRATER_WALL = (0.60, 0.95)      # Krater: Innenhang des Ringwalls (Anteil des Radius), breit wie abgerutschte Terrassen …
CRATER_APRON = 1.2              # … außen fällt er bis hierhin auf das alte Gelände ab (abgetragen: kurzer Außenhang)
CRATER_RIM_M = 320.0            # Ringwall über dem Umland …
CRATER_RIM_SPREAD = 0.6         # … schwankt stark (abgetragen, stellenweise unterbrochen) …
CRATER_RIM_ABOVE_LEVEL_M = 30.0 # … bleibt aber über dem bisherigen Seespiegel, damit der See im Krater bleibt
CRATER_WARP = (0.08, 0.04)      # Unrundheit des Kraters (Anteil des Radius): großräumig und kleinräumig
CRATER_FLOOR_NOISE_M = 40.0
CRATER_BREACH_PX = 3             # Täler durch den Ringwall: halbe Breite rund 15 km …
CRATER_BREACH_KM2 = 1000.0       # … entlang der Abflusswege mit mindestens diesem Einzugsgebiet
CRATER_RING = (0.45, 0.045)      # innerer Hügelring: Lage und Breite (Anteil des Radius) …
CRATER_ISLAND_M = 350.0         # … ragt bis so hoch über den bisherigen Seespiegel …
CRATER_RING_GAPS = -0.2         # … und ist dort unterbrochen, wo das Rauschen unter dieser Schwelle liegt
DEPTH_LEGEND = [(0, (160, 210, 235)), (50, (110, 175, 220)), (200, (70, 130, 200)), (500, (40, 90, 170)),
                (1000, (20, 55, 130)), (1500, (10, 25, 80))]
LAND_COLOR = (200, 195, 175)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def read_forms():
    if not SRC_FORMS.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_FORMS}")
    forms = (yaml.safe_load(SRC_FORMS.read_text(encoding="utf-8")) or {}).get("forms") or []
    for form in forms:
        if form["kind"] not in ("graben", "krater"):
            raise ValueError(f"Reliefform {form['id']}: unbekannte Art {form['kind']}")
    log.info("Reliefformen: %d", len(forms))
    return forms


def lakes_of(meters):
    """Seen wie tools/fluesse.py sie aus dieser Heightmap rechnet: Gewässerraster, Spiegel je Nummer, Wasser in voller
    Auflösung und Gewässernummer je Pixel."""
    _, directions, lakes, ocean, area_km2 = fluesse.build(meters)
    grid = seen.raster(lakes, ocean)
    levels = {number: entry["level_m"] for number, entry in enumerate(lakes.entries, start=seen.FIRST_LAKE)}
    water = (meters <= 0.0) | landmaske.raised_lakes(meters, grid, levels)
    ids = ebenen.nearest_nonzero_full(grid)
    level_table = np.zeros(256, np.float32)
    for number, level in levels.items():
        level_table[number] = max(level, 0.0)
    drains = catchment_km2(directions, ocean, area_km2) >= CRATER_BREACH_KM2
    return grid, level_table, water & (ids >= seen.FIRST_LAKE), ids, drains


def catchment_km2(directions, ocean, area_km2):
    """Einzugsgebiet je Zelle entlang der Fließrichtung (flow_direction.bin-Werte, tools/fluesse.py)."""
    height, width = directions.shape
    index = np.arange(height * width)
    flat = directions.ravel()
    flowing = (flat >= 1) & (flat <= len(fluesse.NEIGHBOURS))
    offsets = np.array(fluesse.NEIGHBOURS)[np.clip(flat.astype(np.int64) - 1, 0, len(fluesse.NEIGHBOURS) - 1)]
    target = (index // width + offsets[:, 0]) * width + (index % width + offsets[:, 1]) % width
    receiver = np.where(flowing, target, -1).astype(np.int64)
    order = fluesse.topological_order(receiver, ~ocean.ravel())
    total, _ = fluesse.accumulate(np.where(ocean, 0.0, area_km2), receiver, order)
    return total.reshape(height, width)


def lake_at(grid, form):
    row = int((90.0 - form["lat"]) / 180.0 * GRID_HEIGHT)
    col = int((form["lon"] + 180.0) / 360.0 * GRID_WIDTH) % GRID_WIDTH
    number = int(grid[row, col])
    if number < seen.FIRST_LAKE:
        raise ValueError(f"Reliefform {form['id']}: Punkt {form['lon']}, {form['lat']} liegt in keinem See")
    return number


def padded_box(mask, pad):
    rows, cols = np.nonzero(mask)
    return (slice(max(rows.min() - pad, 0), min(rows.max() + pad + 1, HEIGHT)),
            slice(max(cols.min() - pad, 0), min(cols.max() + pad + 1, WIDTH)))


def sampling(box):
    """Pixelmaß in km (Zeile, Spalte) in der Mitte des Ausschnitts."""
    lat = 90.0 - (box[0].start + box[0].stop) / 2.0 * 180.0 / HEIGHT
    return PIXEL_KM, PIXEL_KM * max(np.cos(np.radians(lat)), 0.1)


def roughen_shore(meters, lake, level, rng):
    """Grabensee: Gelände im Uferband verrauschen, danach ist See, was unter dem Spiegel liegt und mit ihm zusammenhängt."""
    pad = int(SHORE_BAND_KM / PIXEL_KM) + 4
    box = padded_box(lake, pad)
    part, step = lake[box].copy(), sampling(box)
    distance = np.where(part, ndimage.distance_transform_edt(part, sampling=step),
                        ndimage.distance_transform_edt(~part, sampling=step))
    weight = np.clip(1.0 - distance / SHORE_BAND_KM, 0.0, 1.0)
    noise = sum(ebenen.smooth_noise(part.shape, sigma, rng) * share
                for sigma, share in zip(SHORE_NOISE_PX, (0.7, 0.3)))
    region = meters[box]
    region += (SHORE_NOISE_M * weight * noise).astype(np.float32)
    labels, _ = ndimage.label(region < level)
    keep = np.unique(labels[part & (region < level)])
    new_part = np.isin(labels, keep[keep > 0])
    lake[box] = new_part
    log.info("Grabensee: Ufer verrauscht, Wasser %d → %d Pixel", int(part.sum()), int(new_part.sum()))


def deepen(meters, lake, level_table, ids, max_depth, rng):
    """Seen zur Mitte hin vertiefen: nur Pixel unter dem Spiegel werden tiefer, Ufer und Spiegel bleiben.
    max_depth: Nummer → feste größte Tiefe (Sonderformen), sonst DEPTH_PER_KM · größter Uferabstand."""
    labels, count = ndimage.label(lake)
    deepest, changed = {}, 0
    for index, box in enumerate(ndimage.find_objects(labels), start=1):
        box = tuple(slice(max(axis.start - 2, 0), axis.stop + 2) for axis in box)
        part = labels[box] == index
        if part.sum() < MIN_LAKE_PX:
            continue
        number = int(np.bincount(ids[box][part]).argmax())
        distance = ndimage.distance_transform_edt(part, sampling=sampling(box))
        reach = float(distance.max())
        target = max_depth.get(number, min(DEPTH_PER_KM * reach, DEPTH_MAX_M))
        noise = np.clip(1.0 + DEPTH_NOISE * ebenen.smooth_noise(part.shape, DEPTH_NOISE_PX, rng), 0.5, 1.5)
        depth = np.minimum(target * (distance / reach) ** DEPTH_PROFILE * noise, target)
        region = meters[box]
        floor = np.where(part, level_table[number] - depth, np.inf).astype(np.float32)
        region[part] = np.minimum(region[part], floor[part])
        deepest[number] = max(deepest.get(number, 0.0), float((level_table[number] - region[part]).max()))
        changed += int(part.sum())
    log.info("Vertieft: %d Wasserflächen, %d Pixel", count, changed)
    for number, depth in sorted(deepest.items(), key=lambda item: -item[1])[:15]:
        log.info("See %d: größte Tiefe %.0f m unter dem Spiegel %.0f m", number, depth, level_table[number])


def crater(meters, form, level, ocean, drains, rng):
    """Uralter, abgetragener Einschlagskrater: ebener Boden, zerbrochener innerer Hügelring, flacher äußerer Ringwall,
    der nach außen ins alte Gelände übergeht. Die Abflusswege von Version 8 mit größerem Einzugsgebiet (drains, Raster der
    Weltdaten) brechen durch den Wall: entlang ihrer Täler bleibt das alte Gelände, so laufen Zu- und Abfluss wie vorher.
    Meer bleibt unberührt."""
    radius_px = form["radius_km"] / PIXEL_KM
    center_row = (90.0 - form["lat"]) / 180.0 * HEIGHT
    center_col = (form["lon"] + 180.0) / 360.0 * WIDTH
    reach = int(radius_px * (CRATER_APRON + 0.1) / max(np.cos(np.radians(form["lat"])), 0.1)) + 2
    box = (slice(max(int(center_row - radius_px * (CRATER_APRON + 0.1)), 0),
                 min(int(center_row + radius_px * (CRATER_APRON + 0.1)), HEIGHT)),
           slice(max(int(center_col) - reach, 0), min(int(center_col) + reach, WIDTH)))
    rows, cols = np.mgrid[box[0], box[1]].astype(np.float32)
    lat = np.radians(90.0 - (rows + 0.5) * 180.0 / HEIGHT)
    dy, dx = rows - center_row, (cols - center_col) * np.cos(lat)
    shape = rows.shape
    warp = CRATER_WARP[0] * ebenen.smooth_noise(shape, radius_px / 3, rng) \
        + CRATER_WARP[1] * ebenen.smooth_noise(shape, radius_px / 15, rng)
    r = np.sqrt(dy * dy + dx * dx) / radius_px * (1.0 + warp)
    original = meters[box].copy()
    outside = (r > 1.1) & (r < 1.4) & (original > 0.0)
    surround = float(np.median(original[outside]))
    floor = level - form["floor_depth_m"] + CRATER_FLOOR_NOISE_M * ebenen.smooth_noise(shape, 6.0, rng)
    rim = np.maximum(surround + CRATER_RIM_M * (1.0 + CRATER_RIM_SPREAD * ebenen.smooth_noise(shape, radius_px / 6, rng)),
                     level + CRATER_RIM_ABOVE_LEVEL_M)
    wall_in = smoothstep((r - CRATER_WALL[0]) / (CRATER_WALL[1] - CRATER_WALL[0]))
    apron = smoothstep((r - CRATER_WALL[1]) / (CRATER_APRON - CRATER_WALL[1]))
    shape_m = np.where(r < CRATER_WALL[1], floor + (rim - floor) * wall_in, rim + (original - rim) * apron)
    ring_noise = ebenen.smooth_noise(shape, radius_px / 10, rng)
    ring = np.exp(-((r - CRATER_RING[0]) / CRATER_RING[1]) ** 2) * np.clip((ring_noise - CRATER_RING_GAPS) / 0.8, 0, 1)
    ridged = 0.6 + 0.4 * np.abs(ebenen.smooth_noise(shape, 2.0, rng))
    shape_m = np.maximum(shape_m, floor + (level + CRATER_ISLAND_M - floor) * ring * ridged)
    rivers_full = np.array(Image.fromarray(drains.astype(np.uint8) * 255).resize((WIDTH, HEIGHT), Image.NEAREST))[box] > 0
    valley = np.clip(ndimage.gaussian_filter(ndimage.binary_dilation(rivers_full, iterations=CRATER_BREACH_PX)
                                             .astype(np.float32), CRATER_BREACH_PX) * 2.0, 0.0, 1.0)
    shape_m = shape_m + (np.minimum(shape_m, original) - shape_m) * valley * (r > CRATER_WALL[0])
    inside = (r < CRATER_APRON) & ~ocean[box]
    meters[box] = np.where(inside, shape_m, original).astype(np.float32)
    islands = (r < CRATER_WALL[0]) & (shape_m > level)
    log.info("Krater %s: Radius %.0f km, Umland %.0f m, Boden %.0f m, Ringwall %.0f–%.0f m, %d Pixel Inseln über dem "
             "bisherigen Spiegel %.0f m", form["id"], form["radius_km"], surround, float(np.median(floor)),
             float(rim[(r > 0.9) & (r < 1.0)].min()), float(rim[(r > 0.9) & (r < 1.0)].max()), int(islands.sum()), level)


def ocean_size(meters):
    labels, _ = ebenen.label_wrapped(meters <= 0.0)
    return int(np.bincount(labels.ravel())[1:].max())


def build():
    rng = ebenen.seeded_rng(SEED_ID)
    meters = ebenen.read_heightmap(SRC_HEIGHT, ebenen.SCALE_TO_V9)
    ocean_before = ocean_size(meters)
    grid, level_table, lake, ids, drains = lakes_of(meters)
    ocean = (meters <= 0.0) & (ids == seen.OCEAN)
    max_depth = {}
    for form in read_forms():
        number = lake_at(grid, form)
        if form["kind"] == "krater":
            crater(meters, form, float(level_table[number]), ocean, drains, rng)
            lake[ids == number] = False
        else:
            mask = lake & (ids == number)
            roughen_shore(meters, mask, float(level_table[number]), rng)
            lake[ids == number] = False
            lake |= mask
            max_depth[number] = float(form["max_depth_m"])
    deepen(meters, lake, level_table, ids, max_depth, rng)
    if ocean_size(meters) != ocean_before:
        raise ValueError("Ozean verändert: ein Seeboden unter 0 m ist mit dem Meer verbunden")
    return meters, level_table, ids


def write_image(meters, level_table, ids):
    half = (slice(None, None, 2), slice(None, None, 2))
    height, number = meters[half], ids[half]
    lake = (number >= seen.FIRST_LAKE) & (height < level_table[number])
    depth = level_table[number] - height
    image = np.where((height <= 0.0)[..., None] & (number == seen.OCEAN)[..., None], np.array(ebenen.SEA_COLOR, np.float32),
                     np.array(LAND_COLOR, np.float32))
    stops = np.array([v for v, _ in DEPTH_LEGEND], np.float32)
    colors = np.array([c for _, c in DEPTH_LEGEND], np.float32)
    ramp = np.stack([np.interp(depth, stops, colors[:, i]) for i in range(3)], axis=-1)
    image = np.where(lake[..., None], ramp, image)
    entries = [(c, f"Seetiefe {v} m") for v, c in DEPTH_LEGEND]
    ebenen.with_legend(image, "Seetiefen (Spiegel aus Version 8)", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Seen im Relief")
    try:
        meters, level_table, ids = build()
        Image.fromarray(ebenen.meters_to_raw(meters, ebenen.SCALE_TO_V9)).save(OUT_HEIGHT)
        log.info("Heightmap geschrieben: %s", OUT_HEIGHT)
        write_image(meters, level_table, ids)
    except Exception:
        log.exception("Seen im Relief konnten nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
