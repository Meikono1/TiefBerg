"""Heightmap mit Meeresboden (T-109): Ausgangskarte für den Form-Editor der Klimasimulation, Meeresspiegel bei 0,3.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Meeresboden, Export Version 6).
Quellen:
  lore/Version 5 HM.png          Heightmap, 16 Bit, 8192 × 4096, Grauwert × 8849 m, Meer = 0
  lore/Version5 Meermaske.png    255 = Land, 0 = Meer und Binnengewässer, 8192 × 4096
Ergebnis:
  lore/Version 6 HM.png          Heightmap, 16 Bit, 8192 × 4096. Meeresspiegel = Grauwert 0,3, Gipfel (8849 m über dem
                                 Meer) = 1,0. Land: 0,3 + 0,7 · alt (Höhen über dem Meer bleiben gleich), Meer und
                                 Binnengewässer: erzeugter Boden unter 0,3 (bis rund 3790 m Tiefe)
  lore/hoehenmodell_meer.png     Vorschau (halbe Auflösung): Meerestiefe in Blau, Land in Höhenstufen, mit Legende
Die Karte ist ein Ausgangspunkt; Gräben, Rücken und Feinheiten entstehen von Hand im Editor.

Aufruf aus dem Projektordner:  python tools/hoehenmodell_meer.py
Benötigt numpy, Pillow, scipy.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

import ebenen

log = logging.getLogger("hoehenmodell_meer")

SRC_HEIGHT = ebenen.ROOT / "lore" / "Version 5 HM.png"
SRC_MASK = ebenen.ROOT / "lore" / "Version5 Meermaske.png"
OUT_HEIGHT = ebenen.ROOT / "lore" / "Version 6 HM.png"
OUT_IMAGE = ebenen.ROOT / "lore" / "hoehenmodell_meer.png"
WIDTH, HEIGHT = 8192, 4096

PEAK_M = ebenen.PEAK_M                    # Gipfel über dem Meeresspiegel (Abschnitt 4, Export)
SEA_LEVEL = ebenen.SCALE_TO_V9.sea_level  # Grauwert des Meeresspiegels, so im Editor einzustellen
M_PER_UNIT = ebenen.SCALE_TO_V9.m_per_unit  # 12 641 m je Grauwert-Einheit, gilt über und unter dem Meer
MAX_DEPTH_M = SEA_LEVEL * M_PER_UNIT      # 3792 m bei Grauwert 0

# Annahmen (O - Vorschlag, Abschnitt 4 Meeresboden): Startwerte für die Bearbeitung im Editor.
COAST_DEPTH_M = 10.0          # Tiefe direkt an der Küste
SHELF_BREAK_M = 140.0         # Schelfkante
SHELF_KM_FLAT = 120.0         # Schelfbreite vor flacher Küste
SHELF_KM_STEEP = 25.0         # Schelfbreite vor Gebirgsküste
SLOPE_KM_FLAT = 140.0         # Breite des Kontinentalhangs vor flacher Küste
SLOPE_KM_STEEP = 60.0         # … vor Gebirgsküste
STEEP_FROM_M = 200.0          # mittlere Landhöhe nahe der Küste, ab der der Schelf schmaler wird
STEEP_FULL_M = 1200.0         # … ab der er am schmalsten ist
COAST_HEIGHT_SIGMA_PX = 40    # Glättung der Landhöhe für „nahe der Küste“ (rund 200 km)
SHELF_NOISE = 0.35            # Schwankung der Schelfbreite (Anteil)
ABYSS_M = 3150.0              # mittlere Tiefe der Tiefseeebene
ABYSS_NOISE_M = 300.0         # großräumige Schwankung der Tiefseeebene
FLOOR_NOISE_M = 90.0          # kleinräumige Unruhe am Boden
DEPTH_LIMIT_M = 3650.0        # tiefster erzeugter Punkt; der Rest bis 3792 m bleibt für Gräben im Editor
LAKE_M_PER_KM = 2.5           # Binnengewässer: Tiefe wächst mit dem Uferabstand …
LAKE_MAX_M = 250.0            # … bis höchstens hierhin
DISTANCE_PAD_PX = 256         # Ost-West-Umlauf beim Küstenabstand (rund 1250 km reichen für den Hang)
NOISE_SCALE = 4               # Rauschen auf grobem Raster rechnen und hochskalieren (spart Zeit und Speicher)
NOISE_SEED_ID = "hoehenmodell_meer"

# Vorschau: Tiefenstufen (m) und Höhenstufen (m) mit Farben
DEPTH_LEGEND = [(0, (120, 190, 225)), (150, (80, 150, 205)), (500, (50, 110, 175)), (1500, (35, 80, 145)),
                (2500, (25, 55, 115)), (3300, (15, 35, 85)), (3792, (8, 18, 50))]
LAND_LEGEND = [(0, (95, 140, 85)), (500, (150, 165, 100)), (1500, (175, 150, 105)), (3000, (150, 120, 100)),
               (5000, (215, 210, 205)), (8849, (255, 255, 255))]


def read_sources():
    for path in (SRC_HEIGHT, SRC_MASK):
        if not path.is_file():
            raise FileNotFoundError(f"Quelle fehlt: {path}")
    raw = Image.open(SRC_HEIGHT)
    mask = Image.open(SRC_MASK).convert("L")
    for name, image in ((SRC_HEIGHT.name, raw), (SRC_MASK.name, mask)):
        if image.size != (WIDTH, HEIGHT):
            raise ValueError(f"{name}: {image.size[0]} × {image.size[1]} statt {WIDTH} × {HEIGHT}")
    height = np.array(raw).astype(np.float32) / 65535.0
    land = np.array(mask) > 127
    mismatch = int((land & (height <= 0.0)).sum() + (~land & (height > 0.0)).sum())
    if mismatch:
        log.warning("%d Pixel: Maske und Heightmap widersprechen sich; es gilt die Maske", mismatch)
    return height, land


def coarse_noise(rng, sigma_px):
    """Geglättetes Rauschen (Mittel 0, Std 1) auf grobem Raster, bilinear auf volle Auflösung gebracht."""
    small = ebenen.smooth_noise((HEIGHT // NOISE_SCALE, WIDTH // NOISE_SCALE), sigma_px / NOISE_SCALE, rng)
    return np.array(Image.fromarray(small.astype(np.float32), mode="F").resize((WIDTH, HEIGHT), Image.BILINEAR))


def coast_distance_km(land):
    """Abstand jedes Wasserpixels zum nächsten Landpixel in km (Pixelhöhe als Maß, Ost-West umlaufend)."""
    padded = np.concatenate([land[:, -DISTANCE_PAD_PX:], land, land[:, :DISTANCE_PAD_PX]], axis=1)
    distance = ndimage.distance_transform_edt(~padded).astype(np.float32)[:, DISTANCE_PAD_PX:DISTANCE_PAD_PX + WIDTH]
    return distance * np.float32(ebenen.KM_PER_DEG * 180.0 / HEIGHT)


def ocean_mask(water):
    """Wasser, das mit dem größten zusammenhängenden Wasserkörper verbunden ist (über die Datumsgrenze hinweg)."""
    labels, count = ndimage.label(water)
    if count == 0:
        raise ValueError("Maske enthält kein Wasser")
    parent = np.arange(count + 1)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    seam = water[:, 0] & water[:, -1]
    for a, b in set(zip(labels[seam, 0].tolist(), labels[seam, -1].tolist())):
        root_a, root_b = find(a), find(b)
        if root_a != root_b:
            parent[root_b] = root_a
    roots = np.array([find(i) for i in range(count + 1)])
    merged = roots[labels]
    sizes = np.bincount(merged[water])
    ocean_root = int(np.argmax(sizes))
    ocean = merged == ocean_root
    log.info("Wasserkörper: %d, Ozean %.1f %% des Wassers, Binnengewässer %d", len(np.unique(roots[1:])),
             float(sizes[ocean_root] / water.sum() * 100.0), len(np.unique(roots[1:])) - 1)
    return ocean


def coastal_land_height_m(height, land):
    """Mittlere Landhöhe der Umgebung (normierte Faltung), auch über dem Wasser nahe der Küste definiert."""
    meters = np.where(land, height * PEAK_M, 0.0).astype(np.float32)
    weight = ndimage.gaussian_filter(land.astype(np.float32), COAST_HEIGHT_SIGMA_PX, mode=("nearest", "wrap"))
    summed = ndimage.gaussian_filter(meters, COAST_HEIGHT_SIGMA_PX, mode=("nearest", "wrap"))
    return summed / np.maximum(weight, 1e-6)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def sea_depth_m(height, land):
    """Erzeugter Boden in m Tiefe für alle Wasserpixel (Land 0)."""
    water = ~land
    distance = coast_distance_km(land)
    ocean = ocean_mask(water)
    rng = ebenen.seeded_rng(NOISE_SEED_ID)

    steep = smoothstep((coastal_land_height_m(height, land) - STEEP_FROM_M) / (STEEP_FULL_M - STEEP_FROM_M))
    shelf_km = (SHELF_KM_FLAT + (SHELF_KM_STEEP - SHELF_KM_FLAT) * steep) \
        * np.clip(1.0 + SHELF_NOISE * coarse_noise(rng, 60), 0.3, 2.0)
    slope_km = SLOPE_KM_FLAT + (SLOPE_KM_STEEP - SLOPE_KM_FLAT) * steep
    abyss = ABYSS_M + ABYSS_NOISE_M * coarse_noise(rng, 120)
    floor_noise = FLOOR_NOISE_M * coarse_noise(rng, 8)

    on_shelf = distance <= shelf_km
    shelf_depth = COAST_DEPTH_M + (SHELF_BREAK_M - COAST_DEPTH_M) * np.clip(distance / shelf_km, 0.0, 1.0) ** 0.8
    slope_t = smoothstep((distance - shelf_km) / slope_km)
    deep_depth = SHELF_BREAK_M + (abyss - SHELF_BREAK_M) * slope_t + floor_noise * slope_t
    ocean_depth = np.where(on_shelf, shelf_depth + 0.1 * floor_noise * np.clip(distance / shelf_km, 0.0, 1.0),
                           deep_depth)
    lake_depth = np.minimum(COAST_DEPTH_M + LAKE_M_PER_KM * distance, LAKE_MAX_M)

    depth = np.where(ocean, ocean_depth, lake_depth)
    depth = np.clip(depth, COAST_DEPTH_M, DEPTH_LIMIT_M)
    depth[land] = 0.0
    for label, part in (("Ozean", ocean), ("Binnengewässer", water & ~ocean)):
        if part.any():
            log.info("%s: Tiefe Median %.0f m, Maximum %.0f m, Anteil Schelf (< %.0f m) %.1f %%", label,
                     float(np.median(depth[part])), float(depth[part].max()), SHELF_BREAK_M + 1,
                     float((depth[part] <= SHELF_BREAK_M + 1).mean() * 100.0))
    return depth.astype(np.float32)


def build():
    height, land = read_sources()
    depth = sea_depth_m(height, land)
    gray = np.where(land, SEA_LEVEL + (1.0 - SEA_LEVEL) * height, SEA_LEVEL - depth / M_PER_UNIT)
    values = np.clip(np.round(gray * 65535.0), 0, 65535).astype(np.uint16)
    sea_level_raw = SEA_LEVEL * 65535.0
    if (values[land] <= sea_level_raw).any() or (values[~land] >= sea_level_raw).any():
        raise ValueError("Küste verletzt: Land unter oder Wasser über dem Meeresspiegel")
    log.info("Grauwert Meeresspiegel %.1f, Land %d–%d, Wasser %d–%d, %.2f m je Stufe", sea_level_raw,
             int(values[land].min()), int(values[land].max()), int(values[~land].min()), int(values[~land].max()),
             M_PER_UNIT / 65535.0)
    return values, land, depth, height


def ramp(values, legend):
    stops = np.array([v for v, _ in legend], np.float32)
    colors = np.array([c for _, c in legend], np.float32)
    return np.stack([np.interp(values, stops, colors[:, i]) for i in range(3)], axis=-1)


def write_image(land, depth, height):
    half = (slice(None, None, 2), slice(None, None, 2))
    land_half, depth_half, height_half = land[half], depth[half], height[half]
    image = np.where(land_half[..., None], ramp(height_half * PEAK_M, LAND_LEGEND), ramp(depth_half, DEPTH_LEGEND))
    entries = [(c, f"Tiefe {v} m") for v, c in DEPTH_LEGEND] + [(c, f"Höhe {v} m") for v, c in LAND_LEGEND]
    ebenen.with_legend(image, "Höhe und Meerestiefe", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Höhenmodell mit Meeresboden")
    try:
        values, land, depth, height = build()
        Image.fromarray(values).save(OUT_HEIGHT)
        log.info("Heightmap geschrieben: %s", OUT_HEIGHT)
        write_image(land, depth, height)
    except Exception:
        log.exception("Höhenmodell fehlgeschlagen")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
