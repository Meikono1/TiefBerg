"""Atlas-Karte (T-118): Grundlage zum Zeichnen von Ländern und Fraktionen und um zu beurteilen, ob die Welt natürlich wirkt.

Regeln: lore/welt_konfiguration.md Abschnitt 13 (Atlas-Karte).
Quellen:
  lore/Version 12 HM.png           Heightmap (ebenen.HEIGHTMAP): Höhe, Meerestiefe, Reliefschattierung
  data/world/landmask.bin          Land und Wasser in voller Auflösung (tools/landmaske.py)
  data/world/inland_waters.bin, .yaml  Ozean, Seen mit Seespiegel und Art (tools/fluesse.py, tools/seen.py)
  data/world/koeppen.bin           Köppen-Klasse je Zelle, ergibt die Vegetationsfarbe (tools/klimazonen.py)
  data/world/rock_provinces.bin    Eisschild weiß (tools/gesteinsraeume.py)
  data/world/rivers.bin            Größenklasse je Zelle (tools/fluesse.py)
  data/world/flow_direction.bin    Abflussrichtung je Zelle, ergibt den Linienverlauf der Flüsse
Ergebnis:
  lore/atlas.png                   8192 × 4096, ohne Gitter und Text (Zeichengrundlage)
  lore/atlas_gitter.png            dasselbe mit Gradnetz alle 10° und Gradzahlen am Rand

Aufruf aus dem Projektordner:  python tools/atlas.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

import ebenen
import fluesse
import seen

log = logging.getLogger("atlas")

OUT_IMAGE = ebenen.ROOT / "lore" / "atlas.png"
OUT_GRID_IMAGE = ebenen.ROOT / "lore" / "atlas_gitter.png"
WIDTH, HEIGHT = ebenen.HEIGHTMAP_SIZE
GRID_WIDTH, GRID_HEIGHT = ebenen.GRID_SIZE
SCALE = WIDTH / GRID_WIDTH

LANDMASK_NAME, LANDMASK_MAGIC = "landmask.bin", b"TBLM"
KOEPPEN_NAME, KOEPPEN_MAGIC = "koeppen.bin", b"TBKP"
KOEPPEN_TABLE = ebenen.WORLD_DIR / "koeppen.yaml"
ROOMS_NAME, ROOMS_MAGIC = "rock_provinces.bin", b"TBRP"
ICE_ROOM_ID = 10                       # ICE_SHEET (data/world/rock_provinces.yaml)

# Annahmen (O - Vorschlag, Abschnitt 13): gedämpfte Vegetationsfarben je Köppen-Klasse
ICE_COLOR = (240, 242, 245)
VEGETATION_SIGMA_CELLS = 1.0           # weicht die Treppen der Klimagrenzen auf (Rasterzelle rund 18,5 km)
KOEPPEN_COLORS = {
    "Af": (35, 85, 45), "Am": (45, 95, 50), "Aw": (122, 135, 70), "As": (130, 135, 75),
    "BWh": (218, 198, 152), "BWk": (202, 188, 152), "BSh": (192, 166, 110), "BSk": (182, 166, 122),
    "Cfa": (95, 135, 70), "Cfb": (85, 125, 70), "Cfc": (80, 115, 75),
    "Csa": (150, 150, 90), "Csb": (132, 140, 85), "Csc": (120, 130, 85),
    "Cwa": (105, 135, 70), "Cwb": (95, 125, 70), "Cwc": (90, 115, 70),
    "Dfa": (90, 125, 75), "Dfb": (75, 110, 75), "Dfc": (60, 95, 75), "Dfd": (75, 95, 85),
    "Dsa": (130, 135, 90), "Dsb": (110, 125, 85), "Dsc": (85, 105, 85), "Dsd": (90, 100, 90),
    "Dwa": (95, 125, 75), "Dwb": (80, 115, 75), "Dwc": (65, 100, 78), "Dwd": (80, 98, 88),
    "ET": (150, 150, 140), "EF": ICE_COLOR,
}
# Höhenfarben: Vegetation geht von HIGH_START_M bis HIGH_FULL_M in diese Skala über
HIGH_START_M, HIGH_FULL_M = 1200.0, 3200.0
HIGH_LEGEND = [(1200, (165, 145, 105)), (1500, (155, 130, 98)), (3500, (138, 115, 92)), (4500, (150, 145, 140)),
               (6000, (245, 245, 245)), (8849, (255, 255, 255))]
# Meer nach Tiefe; flacher Anfang ohne harte Stufe am Schelfrand
SEA_LEGEND = [(0, (132, 196, 224)), (100, (108, 176, 214)), (300, (78, 142, 196)), (1000, (52, 106, 170)),
              (2000, (33, 73, 136)), (3000, (19, 46, 101)), (4500, (12, 32, 78)), (6500, (6, 18, 50)),
              (8849, (2, 8, 28))]
LAKE_LEGEND = [(0, (112, 172, 212)), (60, (72, 132, 192)), (300, (46, 96, 162)), (800, (32, 72, 140)),
               (1500, (20, 48, 110))]
SALT_LAKE_LEGEND = [(0, (168, 212, 206)), (60, (122, 186, 186)), (300, (86, 150, 160)), (800, (60, 118, 135)),
                    (1500, (40, 88, 110))]

# Reliefschattierung: Licht aus Nordwest, 45° hoch; Höhe überhöht nach Glättung
LIGHT_AZIMUTH_DEG, LIGHT_ALTITUDE_DEG = 315.0, 45.0
EXAGGERATION = 40.0
SHADE_SIGMA_PX = 1.0
PIXEL_M = ebenen.KM_PER_DEG * 180.0 / HEIGHT * 1000.0
SHADE_LAND, SHADE_LAND_BRIGHT, SHADE_SEA = 0.45, 0.70, 0.25   # Stärke; helle Flächen (Wüste) stärker
BRIGHT_FROM, BRIGHT_FULL = 0.45, 0.75                         # Helligkeit der Grundfarbe für die stärkere Schattierung

# Flüsse: Klasse → (Farbe, Breite in Pixeln); Trockenflüsse dünn und blass
RIVER_STYLE = {4: ((150, 166, 182), 1), 1: ((70, 130, 205), 2), 2: ((50, 105, 195), 3), 3: ((30, 80, 180), 4)}
RIVER_ORDER = (4, 1, 2, 3)

GRID_STEP_DEG = 10
GRID_COLOR = (255, 255, 255)
GRID_ALPHA = 0.35
EQUATOR_ALPHA = 0.6
LABEL_FONT_SIZE = 28


def ramp(values, legend):
    stops = np.array([v for v, _ in legend], np.float32)
    colors = np.array([c for _, c in legend], np.float32)
    return np.stack([np.interp(values, stops, colors[:, i]) for i in range(3)], axis=-1)


def checked_grid(name, magic):
    values = ebenen.read_raster(name, magic)
    if values.shape != (GRID_HEIGHT, GRID_WIDTH):
        raise ValueError(f"{name}: {values.shape[1]} × {values.shape[0]} statt {GRID_WIDTH} × {GRID_HEIGHT}")
    return values


def upscale(values, resample):
    """Raster der Weltdaten auf volle Auflösung; RGB als uint8, sonst einzelne Ebene."""
    return np.array(Image.fromarray(values).resize((WIDTH, HEIGHT), resample))


def read_land():
    land = ebenen.read_layer_file(LANDMASK_NAME, LANDMASK_MAGIC)["land"]
    if land.shape != (HEIGHT, WIDTH):
        raise ValueError(f"{LANDMASK_NAME}: {land.shape[1]} × {land.shape[0]} statt {WIDTH} × {HEIGHT}")
    return land > 127


def vegetation_colors():
    """Vegetationsfarbe je Pixel: Köppen-Farbe der Zelle, Eisschild weiß; Wasserzellen bekommen die Farbe des nächsten
    Landes, damit das Hochskalieren an der Küste nicht ins Wasser mischt."""
    table = yaml.safe_load(KOEPPEN_TABLE.read_text(encoding="utf-8")) or {}
    palette = np.zeros((256, 3), np.uint8)
    for entry in table.get("classes") or []:
        code = entry["code"]
        if code in KOEPPEN_COLORS:
            palette[entry["id"]] = KOEPPEN_COLORS[code]
        elif not code.startswith("W"):
            raise ValueError(f"Köppen-Klasse {code} hat keine Atlasfarbe")
    colors = palette[checked_grid(KOEPPEN_NAME, KOEPPEN_MAGIC)]
    ice = checked_grid(ROOMS_NAME, ROOMS_MAGIC) == ICE_ROOM_ID
    colors[ice] = ICE_COLOR
    ice |= (colors == ICE_COLOR).all(axis=2)
    has_color = colors.any(axis=2)
    if not has_color.any():
        raise ValueError(f"{KOEPPEN_NAME}: keine Landzelle")
    _, (rows, cols) = ndimage.distance_transform_edt(~has_color, return_indices=True)
    colors = ndimage.gaussian_filter(colors[rows, cols].astype(np.float32), (VEGETATION_SIGMA_CELLS,
                                     VEGETATION_SIGMA_CELLS, 0), mode=("nearest", "wrap", "nearest"))
    colors[ice] = ICE_COLOR
    log.info("Vegetationsfarben: %d Landzellen, %d Wasserzellen mit Farbe des nächsten Landes",
             int(has_color.sum()), int((~has_color).sum()))
    return upscale(np.clip(np.rint(colors), 0, 255).astype(np.uint8), Image.BILINEAR).astype(np.float32)


def read_lake_kinds():
    data = yaml.safe_load(seen.OUT_TABLE.read_text(encoding="utf-8")) or {}
    return {entry["id"]: entry["kind"] for entry in data.get("lakes") or []}


def water_ids():
    """Gewässernummer je Pixel (1 = Ozean, ab 2 Seen): Wasser der Landmaske übernimmt die Nummer der nächsten
    Wasserzelle des Rasters, weil die Küste der Heightmap feiner ist als das Raster."""
    return ebenen.nearest_nonzero_full(checked_grid(seen.OUT_NAME, seen.MAGIC))


def water_colors(meters, ids, water):
    """Meer nach Tiefe; Seen nach Tiefe unter ihrem Spiegel, Endseen heller und grünlicher (Salz)."""
    levels, kinds = seen.read_lake_levels(), read_lake_kinds()
    level_table = np.zeros(256, np.float32)
    salt_table = np.zeros(256, bool)
    for number, level in levels.items():
        level_table[number] = max(level, 0.0)
        salt_table[number] = kinds.get(number) == seen.KIND_ENDORHEIC
    w_ids = ids[water]
    depth = np.maximum(level_table[w_ids] - meters[water], 0.0)
    ocean = w_ids == seen.OCEAN
    salt = salt_table[w_ids]
    colors = np.where(ocean[:, None], ramp(depth, SEA_LEGEND),
                      np.where(salt[:, None], ramp(depth, SALT_LAKE_LEGEND), ramp(depth, LAKE_LEGEND)))
    log.info("Wasser: %d Pixel Ozean, %d Pixel Seen, davon %d Pixel Endseen", int(ocean.sum()), int((~ocean).sum()),
             int(salt.sum()))
    return colors, ocean


def hillshade(meters):
    """Beleuchtung je Pixel, 1 = ebene Fläche; Ost-West läuft über die Datumsgrenze."""
    pad = 2
    wrapped = np.concatenate([meters[:, -pad:], meters, meters[:, :pad]], axis=1)
    smooth = ndimage.gaussian_filter(wrapped, SHADE_SIGMA_PX, mode="nearest")[:, pad:-pad] * EXAGGERATION
    smooth = np.concatenate([smooth[:, -1:], smooth, smooth[:, :1]], axis=1)
    dz_east = (smooth[:, 2:] - smooth[:, :-2]) / (2.0 * PIXEL_M)
    dz_north = np.zeros_like(meters)
    dz_north[1:-1] = (smooth[:-2, 1:-1] - smooth[2:, 1:-1]) / (2.0 * PIXEL_M)
    azimuth, altitude = np.radians(LIGHT_AZIMUTH_DEG), np.radians(LIGHT_ALTITUDE_DEG)
    light = np.array([np.cos(altitude) * np.sin(azimuth), np.cos(altitude) * np.cos(azimuth), np.sin(altitude)])
    shade = (-dz_east * light[0] - dz_north * light[1] + light[2]) / np.sqrt(dz_east ** 2 + dz_north ** 2 + 1.0)
    return np.clip(shade, 0.0, None) / np.sin(altitude)


def land_colors(meters, land, vegetation):
    """Vegetation, ab HIGH_START_M in Höhenfarben übergehend."""
    height = meters[land]
    blend = np.clip((height - HIGH_START_M) / (HIGH_FULL_M - HIGH_START_M), 0.0, 1.0)[:, None]
    base = vegetation[land]
    ice = (base == ICE_COLOR).all(axis=1)
    high = ramp(np.maximum(height, HIGH_START_M), HIGH_LEGEND)
    colors = np.where(ice[:, None], base, base * (1.0 - blend) + high * blend)
    log.info("Land: %d Pixel, %.1f %% über %d m, %.1f %% Eis", int(land.sum()),
             float((height > HIGH_START_M).mean() * 100.0), int(HIGH_START_M), float(ice.mean() * 100.0))
    return colors


def shade_strength(colors):
    """Helle Grundfarben (Wüste, Steppe) brauchen mehr Schattierung, damit ihr Relief sichtbar bleibt."""
    brightness = colors.mean(axis=1) / 255.0
    bright = np.clip((brightness - BRIGHT_FROM) / (BRIGHT_FULL - BRIGHT_FROM), 0.0, 1.0)
    return SHADE_LAND + (SHADE_LAND_BRIGHT - SHADE_LAND) * bright


def compose(meters, land, vegetation, ids):
    image = np.zeros((HEIGHT, WIDTH, 3), np.float32)
    shade = hillshade(meters)
    colors = land_colors(meters, land, vegetation)
    factor = 1.0 + shade_strength(colors) * (shade[land] - 1.0)
    image[land] = colors * factor[:, None]
    water = ~land
    colors, ocean = water_colors(meters, ids, water)
    sea_factor = np.where(ocean, 1.0 + SHADE_SEA * (shade[water] - 1.0), 1.0)
    image[water] = colors * sea_factor[:, None]
    return np.clip(image, 0.0, 255.0).astype(np.uint8)


def river_segments():
    """Je Größenklasse die Linien von Zellmitte zu Zellmitte des Abflussziels; Zellen in Seen und Abschnitte über die
    Datumsgrenze werden ausgelassen."""
    rivers = checked_grid(fluesse.OUT_RASTER.name, fluesse.MAGIC)
    directions = checked_grid(fluesse.OUT_DIRECTION.name, fluesse.DIRECTION_MAGIC)
    water = checked_grid(seen.OUT_NAME, seen.MAGIC)
    lakes = water >= seen.FIRST_LAKE
    _, (sea_rows, sea_cols) = ndimage.distance_transform_edt(water != seen.OCEAN, return_indices=True)
    neighbours = np.array(fluesse.NEIGHBOURS)
    segments = {}
    for river_class in RIVER_ORDER:
        rows, cols = np.nonzero((rivers == river_class) & ~lakes)
        codes = directions[rows, cols]
        flowing = (codes >= 1) & (codes <= len(neighbours))
        mouth = codes == fluesse.DIRECTION_MOUTH
        offsets = neighbours[np.where(flowing, codes, 1) - 1]
        # Mündung: Linie bis zur nächsten Meereszelle, damit der Fluss die Küste erreicht
        to_rows = np.where(flowing, rows + offsets[:, 0], sea_rows[rows, cols])
        to_cols = np.where(flowing, cols + offsets[:, 1], sea_cols[rows, cols])
        keep = flowing | mouth
        rows, cols, to_rows, to_cols = rows[keep], cols[keep], to_rows[keep], to_cols[keep]
        inside = (to_cols >= 0) & (to_cols < GRID_WIDTH) & (np.abs(to_cols - cols) <= 2)
        segments[river_class] = np.stack([cols[inside], rows[inside], to_cols[inside], to_rows[inside]], axis=1)
        log.info("Flussklasse %d: %d Zellen, %d Abschnitte", river_class, len(rows), int(inside.sum()))
    return segments


def draw_rivers(image, segments):
    sheet = Image.fromarray(image)
    draw = ImageDraw.Draw(sheet)
    for river_class in RIVER_ORDER:
        color, width = RIVER_STYLE[river_class]
        points = (segments[river_class].astype(np.float32) + 0.5) * SCALE
        radius = width / 2.0
        for x0, y0, x1, y1 in points:
            draw.line((x0, y0, x1, y1), fill=color, width=width)
            if width > 1:
                draw.ellipse((x1 - radius, y1 - radius, x1 + radius, y1 + radius), fill=color)
    return sheet


def with_grid(sheet):
    """Gradnetz alle GRID_STEP_DEG Grad, Äquator kräftiger, Gradzahlen oben und links."""
    overlay = Image.new("RGBA", sheet.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.truetype(ebenen.LEGEND_FONT, LABEL_FONT_SIZE)
    line = (*GRID_COLOR, int(255 * GRID_ALPHA))
    for lon in range(-180 + GRID_STEP_DEG, 180, GRID_STEP_DEG):
        x = (lon + 180.0) / 360.0 * WIDTH
        draw.line((x, 0, x, HEIGHT), fill=line, width=1)
        draw.text((x + 4, 4), f"{abs(lon)}° {'O' if lon > 0 else 'W' if lon < 0 else ''}".strip(), fill=GRID_COLOR,
                  font=font)
    for lat in range(-90 + GRID_STEP_DEG, 90, GRID_STEP_DEG):
        y = (90.0 - lat) / 180.0 * HEIGHT
        alpha = EQUATOR_ALPHA if lat == 0 else GRID_ALPHA
        draw.line((0, y, WIDTH, y), fill=(*GRID_COLOR, int(255 * alpha)), width=2 if lat == 0 else 1)
        draw.text((4, y + 4), f"{abs(lat)}° {'N' if lat > 0 else 'S' if lat < 0 else ''}".strip(), fill=GRID_COLOR,
                  font=font)
    return Image.alpha_composite(sheet.convert("RGBA"), overlay).convert("RGB")


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Atlas-Karte")
    try:
        meters = ebenen.read_heightmap()
        land = read_land()
        image = compose(meters, land, vegetation_colors(), water_ids())
        del meters
        sheet = draw_rivers(image, river_segments())
        sheet.save(OUT_IMAGE)
        log.info("Bild geschrieben: %s", OUT_IMAGE)
        with_grid(sheet).save(OUT_GRID_IMAGE)
        log.info("Bild geschrieben: %s", OUT_GRID_IMAGE)
    except Exception:
        log.exception("Atlas-Karte konnte nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
