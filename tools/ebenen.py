"""Gemeinsame Hilfen der Natur-Ebenen (Gestein, Böden, Lagerstätten, Pflanzen; T-077).

Formate und Regeln: lore/welt_konfiguration.md Abschnitt 8.
  Einzelraster (climate_zones.bin, koeppen.bin, rock_provinces.bin …): Kennung, uint32 Version, Breite, Höhe, ein Byte je Zelle.
  Ebenen-Datei (rocks.bin …): Kennung, uint32 Version, Breite, Höhe, Anzahl Layer, je Layer ID (uint16 Länge + UTF-8)
  und Länge der gepackten Daten, danach die Layer, je ein Byte je Zelle, einzeln mit zlib gepackt.
"""

import logging
import struct
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

log = logging.getLogger("ebenen")

ROOT = Path(__file__).resolve().parent.parent
WORLD_DIR = ROOT / "data" / "world"
LAYER_IMAGE_DIR = ROOT / "lore" / "ebenen"
# Klimazahlen (welt_konfiguration.md Abschnitt 6): Lauf 2026-10-23 als Quelle, angepasst ans heutige Relief von
# tools/klima.py (T-141). Alle Werkzeuge lesen die angepassten Zahlen; die Quelle braucht nur tools/klima.py und der
# Vergleich der Köppen-Klassen vorher/nachher (tools/koeppen_monate.py).
CLIMATE_SOURCE_DIR = ROOT / "lore" / "world" / "climate-data"
CLIMATE_DIR = ROOT / "lore" / "world" / "climate-adjusted"

# Heightmap (welt_konfiguration.md Abschnitt 4): 16 Bit, linear, Gipfel 8849 m über dem Meer bei Grauwert 1,0; dieselbe
# Skala gilt unter dem Meer. Einzige Quelle für Höhe, Küste und Meerestiefe (T-111).
HEIGHTMAP = ROOT / "lore" / "Version 12 HM.png"
# Landstand (T-140): Ergebnis von tools/relief_seen.py, Land und Binnengewässer endgültig, der Meeresboden noch nicht.
# tools/meeresboden.py baut daraus HEIGHTMAP und braucht dafür Flüsse und Gesteinsräume, die aus dem Land entstehen.
# Wer nur die Oberfläche braucht (Höhe an Land, Wasser = 0 m), liest deshalb read_surface(); nur wer Meerestiefe braucht,
# liest read_heightmap() und läuft nach tools/meeresboden.py (Reihenfolge in tools/welt.py).
LAND_HEIGHTMAP = ROOT / "lore" / "Version 9 HM.png"
HEIGHTMAP_SIZE = (8192, 4096)
PEAK_M = 8849.0


class Scale:
    """Skala einer Heightmap-Fassung: Grauwert des Meeresspiegels; Meter je Grauwert-Einheit folgen aus dem Gipfel."""

    def __init__(self, sea_level):
        self.sea_level = sea_level
        self.m_per_unit = PEAK_M / (1.0 - sea_level)
        self.max_depth_m = sea_level * self.m_per_unit

    def __repr__(self):
        return f"Meeresspiegel {self.sea_level}, {self.m_per_unit:.0f} m je Einheit, bis {self.max_depth_m:.0f} m Tiefe"


SCALE_TO_V9 = Scale(0.3)      # Version 6 bis 9: bis 3792 m Tiefe
SCALE_V10 = Scale(0.5)        # ab Version 10 (T-121, auch Version 11 und 12): bis 8849 m Tiefe
SCALE = SCALE_V10             # Skala von HEIGHTMAP
# Raster der Weltdaten (Klimazonen, Flüsse, Natur-Ebenen), Abschnitt 8
GRID_SIZE = (2160, 1080)

FORMAT_VERSION = 1
PLANET_RADIUS_KM = 6371.0
KM_PER_DEG = PLANET_RADIUS_KM * np.pi / 180.0
WATER_ZONES = {20, 21, 22, 23, 24, 25}
INLAND_WATER_ZONE = 25
SEA_COLOR = (30, 40, 60)

# Fester Startwert der Welt (welt_konfiguration.md Abschnitt 8); je Eintrag mit der ID kombiniert.
WORLD_SEED = 1

FILL_MAX_ITERATIONS = 5000


def lat_of_rows(height):
    return 90.0 - (np.arange(height) + 0.5) * 180.0 / height


def lon_of_cols(width):
    return -180.0 + (np.arange(width) + 0.5) * 360.0 / width


def label_wrapped(mask):
    """Zusammenhangskomponenten (4er-Nachbarschaft), die über die Datumsgrenze hinweg verbunden sind."""
    labels, count = ndimage.label(mask)
    parent = np.arange(count + 1)

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    left, right = labels[:, 0], labels[:, -1]
    for a, b in zip(left[(left > 0) & (right > 0)], right[(left > 0) & (right > 0)]):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    roots = np.array([find(i) for i in range(count + 1)])
    _, compact = np.unique(roots, return_inverse=True)
    return compact.reshape(-1)[labels], int(compact.max())


def read_heightmap(path=HEIGHTMAP, scale=SCALE):
    """Heightmap in voller Auflösung als Meter über dem Meeresspiegel; Meer und Binnengewässer auf Meereshöhe sind
    negativ (Tiefe), Land ist positiv. Angehobene Seen (z. B. Quellsee des Wüstenstroms) liegen als Seeboden über 0.
    path, scale: nur die Erzeuger der Heightmap und read_surface lesen eine frühere Fassung, alle anderen HEIGHTMAP."""
    if not path.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {path}")
    raw = np.array(Image.open(path))
    if raw.dtype != np.uint16 or raw.shape[::-1] != HEIGHTMAP_SIZE:
        raise ValueError(f"{path.name}: {raw.dtype} {raw.shape[1]} × {raw.shape[0]} statt 16 Bit "
                         f"{HEIGHTMAP_SIZE[0]} × {HEIGHTMAP_SIZE[1]}")
    meters = (raw.astype(np.float32) / 65535.0 - scale.sea_level) * scale.m_per_unit
    log.info("Heightmap %s (%s): höchster Punkt %.0f m, tiefster %.0f m, Land %.1f %% der Pixel", path.name, scale,
             meters.max(), meters.min(), float((meters > 0).mean() * 100.0))
    return meters


def read_surface():
    """Oberfläche aus dem Landstand (LAND_HEIGHTMAP) in voller Auflösung: Land in m über dem Meeresspiegel, Meer und
    Binnengewässer auf Meereshöhe 0 m. Gleich der Oberfläche von HEIGHTMAP; tools/meeresboden.py prüft das."""
    return surface_m(read_heightmap(LAND_HEIGHTMAP, SCALE_TO_V9))


def meters_to_raw(meters, scale=SCALE):
    """Meter → 16-Bit-Grauwert der Heightmap (Skala wie read_heightmap). Tiefer als scale.max_depth_m ist ein Fehler."""
    if float(meters.min()) < -scale.max_depth_m - 1.0:
        raise ValueError(f"Tiefster Punkt {float(meters.min()):.0f} m liegt unter der Skala ({scale})")
    raw = np.round((scale.sea_level + meters / scale.m_per_unit) * 65535.0)
    # Land bleibt Land und Wasser Wasser, auch wenn die Rundung auf die andere Seite des Meeresspiegels fiele.
    sea_raw = scale.sea_level * 65535.0
    raw = np.where(meters > 0.0, np.maximum(raw, np.floor(sea_raw) + 1.0), np.minimum(raw, np.ceil(sea_raw) - 1.0))
    return np.clip(raw, 0, 65535).astype(np.uint16)


def nearest_nonzero_full(values):
    """Raster der Weltdaten auf volle Auflösung; jede Zelle mit 0 übernimmt den Wert der nächsten Zelle ungleich 0
    (z. B. Gewässernummer für Wasserpixel der Heightmap, deren Küste feiner ist als das Raster)."""
    _, (rows, cols) = ndimage.distance_transform_edt(values == 0, return_indices=True)
    return np.array(Image.fromarray(values[rows, cols]).resize(HEIGHTMAP_SIZE, Image.NEAREST))


def surface_m(meters):
    """Oberfläche für Landregeln: Meer und Binnengewässer auf Meereshöhe zählen als Wasserspiegel (0 m), nicht als Boden."""
    return np.maximum(meters, 0.0)


def to_grid(values, width, height):
    """Mittelwert je Zielzelle (nicht Stichprobe, damit Gipfel nicht zufällig ausfallen oder hinzukommen)."""
    return np.array(Image.fromarray(values.astype(np.float32), mode="F").resize((width, height), Image.BOX))


def water_on_grid(meters, width, height):
    """Wasser (Höhe ≤ 0) auf dem Zielraster, nächster Nachbar wie die Küste der Klimazonen; Ozean ist die größte
    zusammenhängende Wasserfläche, der Rest sind Binnengewässer auf Meereshöhe. Ergebnis: (ozean, binnengewaesser)."""
    water = np.array(Image.fromarray((meters <= 0.0).astype(np.uint8) * 255).resize((width, height), Image.NEAREST)) > 127
    labels, count = label_wrapped(water)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    ocean = labels == sizes.argmax()
    lakes = water & ~ocean
    log.info("Wasser auf %d × %d: Ozean %d Zellen, %d Binnengewässer auf Meereshöhe mit %d Zellen", width, height,
             int(ocean.sum()), count - 1, int(lakes.sum()))
    return ocean, lakes


def fill_depth(elevation, ocean):
    """Tiefe unter dem Überlauf der eigenen Senke (Füllen von der Küste her, morphologische Rekonstruktion)."""
    pad = 1
    level = np.where(ocean, elevation, np.inf)
    for iteration in range(FILL_MAX_ITERATIONS):
        wrapped = np.concatenate([level[:, -pad:], level, level[:, :pad]], axis=1)
        lowest = ndimage.grey_erosion(wrapped, size=(3, 3), mode="nearest")[:, pad:-pad]
        updated = np.where(ocean, elevation, np.maximum(elevation, np.minimum(level, lowest)))
        if np.array_equal(updated, level):
            log.info("Senken gefüllt nach %d Durchläufen", iteration + 1)
            break
        level = updated
    else:
        raise RuntimeError(f"Senken nach {FILL_MAX_ITERATIONS} Durchläufen nicht gefüllt")
    return np.where(np.isfinite(level), level - elevation, 0.0)


def read_raster(name, magic):
    """Einzelraster aus data/world lesen und prüfen."""
    path = WORLD_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {path}")
    data = path.read_bytes()
    if data[:4] != magic:
        raise ValueError(f"{name}: Kennung {data[:4]!r} statt {magic!r}")
    version, width, height = struct.unpack("<III", data[4:16])
    if version != FORMAT_VERSION or len(data) != 16 + width * height:
        raise ValueError(f"{name}: Version {version} oder Größe passt nicht")
    return np.frombuffer(data, np.uint8, offset=16).reshape(height, width)


def write_layer_file(name, magic, layers):
    """Schreibt eine Ebenen-Datei; layers ist eine Liste (ID, uint8-Array) in fester Reihenfolge."""
    if not layers:
        raise ValueError(f"{name}: keine Layer")
    height, width = layers[0][1].shape
    packed = [(layer_id.encode("utf-8"), zlib.compress(np.ascontiguousarray(values, np.uint8).tobytes(), 9))
              for layer_id, values in layers]
    path = WORLD_DIR / name
    WORLD_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as file:
        file.write(magic)
        file.write(struct.pack("<IIII", FORMAT_VERSION, width, height, len(packed)))
        for key, data in packed:
            file.write(struct.pack("<H", len(key)))
            file.write(key)
            file.write(struct.pack("<I", len(data)))
        for _, data in packed:
            file.write(data)
    log.info("Ebenen geschrieben: %s (%d Layer, %.1f MB)", path, len(packed), path.stat().st_size / 1e6)


def read_layer_file(name, magic):
    """Liest eine Ebenen-Datei; Ergebnis: dict ID → uint8-Array (Reihenfolge wie in der Datei)."""
    path = WORLD_DIR / name
    if not path.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {path}")
    data = path.read_bytes()
    if data[:4] != magic:
        raise ValueError(f"{name}: Kennung {data[:4]!r} statt {magic!r}")
    version, width, height, count = struct.unpack("<IIII", data[4:20])
    if version != FORMAT_VERSION:
        raise ValueError(f"{name}: Version {version} wird nicht unterstützt")
    offset, entries = 20, []
    for _ in range(count):
        (key_length,) = struct.unpack("<H", data[offset:offset + 2])
        key = data[offset + 2:offset + 2 + key_length].decode("utf-8")
        (length,) = struct.unpack("<I", data[offset + 2 + key_length:offset + 6 + key_length])
        entries.append((key, length))
        offset += 6 + key_length
    layers = {}
    for key, length in entries:
        layers[key] = np.frombuffer(zlib.decompress(data[offset:offset + length]), np.uint8).reshape(height, width)
        offset += length
    return layers


def quantize_shares(shares, ids, land):
    """Anteile (Summe 1 je Landzelle) auf ganze Bytes mit Summe 255 je Landzelle (größte Reste zuerst)."""
    stack = np.stack([shares[key] for key in ids]) * 255.0
    floor = np.floor(stack)
    remainder = stack - floor
    missing = (255 - floor.sum(axis=0)).astype(int)
    order = np.argsort(-remainder, axis=0)
    rank = np.empty_like(order)
    np.put_along_axis(rank, order, np.arange(len(ids))[:, None, None], axis=0)
    result = floor + (rank < missing[None]).astype(np.float64)
    result[:, ~land] = 0
    return {key: result[i].astype(np.uint8) for i, key in enumerate(ids)}


def cell_area_km2(height, width):
    lat = np.radians(lat_of_rows(height))
    area = PLANET_RADIUS_KM ** 2 * (2 * np.pi / width) * (np.pi / height) * np.cos(lat)
    return np.broadcast_to(area[:, None], (height, width))


def coverage_percent(mask, land, area):
    """Flächengewichteter Anteil der Landfläche in %."""
    return float(area[mask & land].sum() / area[land].sum() * 100.0)


def seeded_rng(entry_id):
    return np.random.default_rng([WORLD_SEED, zlib.crc32(entry_id.encode("utf-8"))])


def smooth_noise(shape, sigma, rng):
    """Geglättetes Rauschen mit Mittelwert 0 und Standardabweichung 1, Ost-West umlaufend."""
    noise = ndimage.gaussian_filter(rng.standard_normal(shape), sigma, mode=("nearest", "wrap"))
    return (noise - noise.mean()) / max(noise.std(), 1e-9)


def wrapped_distance_km(mask_from):
    """Ungefährer Abstand zur nächsten True-Zelle in km (Zellhöhe als Maß, Ost-West umlaufend)."""
    height, width = mask_from.shape
    pad = width // 4
    padded = np.concatenate([mask_from[:, -pad:], mask_from, mask_from[:, :pad]], axis=1)
    cell_km = KM_PER_DEG * 180.0 / height
    return ndimage.distance_transform_edt(~padded)[:, pad:pad + width] * cell_km


def write_layer_image(category, layer_id, values, land):
    """Graustufenbild eines Layers: Meer dunkelblau, Land von dunkelgrau (0) bis weiß (255)."""
    folder = LAYER_IMAGE_DIR / category
    folder.mkdir(parents=True, exist_ok=True)
    gray = (60 + values.astype(np.float32) * (195.0 / 255.0)).astype(np.uint8)
    image = np.where(land[..., None], np.repeat(gray[..., None], 3, axis=2), np.array(SEA_COLOR, np.uint8))
    Image.fromarray(image.astype(np.uint8)).save(folder / f"{layer_id}.png")


LEGEND_WIDTH = 380
LEGEND_FONT = "arial.ttf"


def with_legend(image, title, entries):
    """Hängt rechts eine Legende an: Titel, dann je Eintrag Farbfeld und Text. entries: Liste (Farbe, Text)."""
    height, width = image.shape[:2]
    sheet = Image.new("RGB", (width + LEGEND_WIDTH, height), SEA_COLOR)
    sheet.paste(Image.fromarray(image.astype(np.uint8)), (0, 0))
    draw = ImageDraw.Draw(sheet)
    title_font = ImageFont.truetype(LEGEND_FONT, 30)
    font = ImageFont.truetype(LEGEND_FONT, 24)
    x, y = width + 24, 30
    draw.text((x, y), title, fill=(240, 240, 240), font=title_font)
    y += 60
    row = min(44, (height - y - 20) // max(len(entries), 1))
    for color, text in entries:
        draw.rectangle([x, y, x + 34, y + row - 12], fill=tuple(int(c) for c in color), outline=(230, 230, 230))
        draw.text((x + 48, y + (row - 12) // 2 - 13), text, fill=(235, 235, 235), font=font)
        y += row
    return sheet


def ensure_layer_image_dir():
    """lore/ebenen/ mit .gdignore, damit Godot die vielen Einzelbilder nicht importiert."""
    LAYER_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    marker = LAYER_IMAGE_DIR / ".gdignore"
    if not marker.exists():
        marker.write_text("", encoding="utf-8")
