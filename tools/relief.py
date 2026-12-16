"""Relief aus der Absichtskarte (T-113): Grundform je Landform-Klasse, Wahrzeichen-Berg, Durchgänge und Erosion.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Relief aus der Absichtskarte).
Quellen:
  lore/relief_absicht.png          Absichtskarte 4096 × 2048 in den Klassenfarben (tools/relief_vorlage.py, CLASSES),
                                   dazu Sonderfarben: Wahrzeichen-Berg (Lila), Durchgang (Schwarz)
  lore/Version 6 HM.png            Heightmap mit Meeresboden (tools/hoehenmodell_meer.py): Land, Meer, alte Gipfelhöhen
  lore/world/all-layers/02-climate_zones-raw.png
                                   gestaltetes Zonenbild (klimazonen.SRC_CLIMATE); Eisklima (EF) wird zu Eisschild.
                                   Bewusst nicht data/world/koeppen.bin: Die entsteht aus dem Klima auf dieser Heightmap
                                   (klima.py → klimazonen.py), das Relief hinge sonst vom Lauf davor ab (T-157)
Ergebnis:
  lore/flussvorgaben.yaml          vorgegebene Flussläufe; ihre Quellseen werden angehoben, ihr Lauf eingeschnitten
  lore/Version 8 HM.png            Heightmap 16 Bit, 8192 × 4096, Meeresspiegel 0,3, Gipfel 8849 m = 1,0. Meer und Küste
                                   unverändert aus Version 6, Land neu
  lore/relief.png                  Vorschau mit Schummerung (halbe Auflösung) und Legende

Aufruf aus dem Projektordner:  python tools/relief.py
Benötigt numpy, Pillow, scipy, numba.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

import ebenen
import hoehenmodell_meer as meer
import klimazonen
import relief_fluesse as rf
import relief_werkzeuge as rw
from relief_vorlage import CLASSES, CLASS_ID

log = logging.getLogger("relief")

SRC_INTENT = ebenen.ROOT / "lore" / "relief_absicht.png"
SRC_BASE = meer.OUT_HEIGHT
OUT_HEIGHT = ebenen.ROOT / "lore" / "Version 8 HM.png"
OUT_IMAGE = ebenen.ROOT / "lore" / "relief.png"
WIDTH, HEIGHT = 4096, 2048                    # Arbeitsraster (Absichtskarte)
FULL_WIDTH, FULL_HEIGHT = 8192, 4096          # Heightmap
CELL_KM = ebenen.KM_PER_DEG * 180.0 / HEIGHT  # 9,8 km je Zelle des Arbeitsrasters
SEED_ID = "relief"

# Sonderfarben der Absichtskarte (Standardfarben des Malprogramms)
LANDMARK_COLOR = (163, 73, 164)               # Lila: Wahrzeichen-Berg, Fleck in Größe des Bergfußes
PASS_COLOR = (0, 0, 0)                        # Schwarz: Durchgang, Strich quer durch eine Kette
COLOR_WARN_DISTANCE = 60.0                    # Farbabstand, ab dem ein Pixel als unklar gemeldet wird
ICE_CLIMATE_COLOR = next(color for color, name in klimazonen.LEGEND.items() if name == "EF")

# Annahmen (O - Vorschlag, Abschnitt 4 Relief aus der Absichtskarte): Formen je Klasse
BASE_M = {"TIEFLAND": 90.0, "HUEGELLAND": 380.0, "BECKEN": 300.0, "TAFELLAND": 500.0, "ALTGEBIRGE": 650.0,
          "HOCHGEBIRGE": 900.0, "EISSCHILD": 400.0}
ROUGHNESS_M = {"TIEFLAND": 25.0, "HUEGELLAND": 130.0, "BECKEN": 40.0, "TAFELLAND": 40.0, "ALTGEBIRGE": 120.0,
               "HOCHGEBIRGE": 150.0, "EISSCHILD": 5.0}
ERODIBILITY = {"TIEFLAND": 0.02, "HUEGELLAND": 0.03, "BECKEN": 0.02, "TAFELLAND": 0.025, "ALTGEBIRGE": 0.04,
               "HOCHGEBIRGE": 0.03, "EISSCHILD": 0.0}
BASE_BLUR_PX = 5.0                # Übergänge zwischen den Grundhöhen (rund 50 km)
COAST_RISE_KM = 250.0             # Grundhöhe steigt von der Küste über diese Strecke auf den vollen Wert …
COAST_RISE_SPREAD = 0.7           # … je Küste verschieden (Faktor e^(± Schwankung), steile und flache Küsten)
COAST_FLOOR = 0.25                # Anteil der Grundhöhe direkt an der Küste …
COAST_FLOOR_SPREAD = 0.15         # … und seine Schwankung
PLATEAU_M = 1000.0                # Tafelland: Höhe der Hochfläche …
PLATEAU_SPREAD_M = 350.0          # … und ihre großräumige Schwankung
PLATEAU_EDGE_PX = 2.0             # Schärfe der Abbruchkante …
PLATEAU_EDGE_WARP_PX = 6          # … und wie unregelmäßig sie verläuft
PLATEAU_TILT_LOW = 0.3            # Kippung: Anteil der Stufenhöhe auf der niedrigen Seite (dort läuft es sanft aus)
PLATEAU_TIER_MIN_CELLS = 400      # Plateaus ab dieser Größe bekommen eine zweite Stufe …
PLATEAU_TIER_M = 250.0            # … so hoch …
PLATEAU_TIER_INSIDE = 0.45        # … ab diesem Anteil des größten Randabstands
BUTTE_BAND_PX = (1.5, 6.0)        # Zeugenberge: Abstand vor der Steilkante (Pixel) …
BUTTE_THRESHOLD = 2.0             # … und wie selten (Schwelle im Rauschen, größer = seltener)
HIGH_MIN_M = 4000.0               # Hochgebirge: Kammhöhe mindestens …
HIGH_MAX_M = 7000.0               # … und höchstens (nur der Wahrzeichen-Berg geht darüber)
HIGH_SPREAD_PX = 2.5              # Vorgebirge: Weichheit des Gebirgsrands
HIGH_SEGMENT = 0.35               # Aufbrechen: Kammhöhe schwankt entlang der Kette um bis zu diesen Anteil (Sättel)
HIGH_PROFILE = 0.55               # Sockel des Kammprofils (Rest folgt den Graten)
OLD_M = 950.0                     # Altgebirge: Kammhöhe …
OLD_SPREAD_M = 350.0              # … und Schwankung
ICE_DOME_M = 3000.0               # Eisschild: Kuppelhöhe über der Grundhöhe …
ICE_DOME_KM = 300.0               # … erreicht nach etwa dieser Strecke vom Rand
ICE_COAST_KM = 120.0              # eisfreier Küstensaum mit Bergen (wird Altgebirge) …
ICE_COAST_SPREAD_KM = 50.0        # … und seine Schwankung
LANDMARK_M = meer.PEAK_M          # Wahrzeichen-Berg: höchster Punkt der Welt (8849 m)
LANDMARK_RIDGES = 0.2             # Anteil des Gratrauschens (Nebengipfel, Rippen)
LANDMARK_SPURS = 6                # Anzahl der strahlenförmigen Hauptgrate …
LANDMARK_SPUR_BEND = 1.5          # … wie stark sie sich winden (Bogenmaß) …
LANDMARK_ARM_HEIGHT = 0.8         # … und ihre Höhe relativ zum Hauptgipfel
LANDMARK_CORE = 0.55              # Hauptgipfel: Anteil des Fußradius (kleiner = steilere Wände)
LANDMARK_FOOT = 2.0               # Fußradius als Vielfaches des gemalten Flecks
LANDMARK_SHAPE = 1.2              # Profil des Hauptgipfels (größer = schlanker)
PASS_HALF_WIDTH_PX = 2.5          # Durchgang: halbe Breite (rund 25 km) …
PASS_FLOOR_M = 150.0              # … und Talboden über der Grundhöhe
BASIN_DEPTH_M = 250.0             # Becken: Mulde, so tief …
BASIN_RISE_KM = 150.0             # … erreicht nach dieser Strecke vom Rand
EROSION_ITERATIONS = 40
EROSION_EXPONENT = 0.5
EROSION_DIFFUSION = 0.05
LAND_MIN_M = 20.0                 # niedrigstes Land (über dem Meeresspiegel)
DETAIL_SHARE = 0.3                # Feinstruktur auf voller Auflösung: Anteil der örtlichen Unruhe …
DETAIL_MIN_M = 6.0                # … und mindestens
ICE_DETAIL = 0.1                  # auf dem Eisschild nur dieser Anteil (glatte Kuppel)
SHADE_EXAGGERATION = 0.01         # Schummerung der Vorschau
ICE_COLOR = np.array((235, 240, 248), np.float32)  # Eisschild in der Vorschau


def read_base():
    if not SRC_BASE.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_BASE} (zuerst tools/hoehenmodell_meer.py)")
    raw = np.array(Image.open(SRC_BASE))
    if raw.shape != (FULL_HEIGHT, FULL_WIDTH):
        raise ValueError(f"{SRC_BASE.name}: {raw.shape[1]} × {raw.shape[0]} statt {FULL_WIDTH} × {FULL_HEIGHT}")
    land_full = raw > meer.SEA_LEVEL * 65535.0
    meters = (raw.astype(np.float32) / 65535.0 - meer.SEA_LEVEL) * meer.M_PER_UNIT
    old = np.where(land_full, meters, 0.0).reshape(HEIGHT, 2, WIDTH, 2).mean(axis=(1, 3))
    land = land_full.reshape(HEIGHT, 2, WIDTH, 2).mean(axis=(1, 3)) >= 0.5
    return raw, land_full, land, old.astype(np.float32)


def read_intent(land):
    """Klassen je Zelle, Maske des Wahrzeichen-Bergs und der Durchgänge."""
    if not SRC_INTENT.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_INTENT}")
    rgb = np.array(Image.open(SRC_INTENT).convert("RGB")).astype(np.float32)
    if rgb.shape[:2] != (HEIGHT, WIDTH):
        raise ValueError(f"{SRC_INTENT.name}: {rgb.shape[1]} × {rgb.shape[0]} statt {WIDTH} × {HEIGHT}")
    colors = [color for _, _, color in CLASSES] + [LANDMARK_COLOR, PASS_COLOR]
    best = np.full((HEIGHT, WIDTH), np.inf, np.float32)
    index = np.zeros((HEIGHT, WIDTH), np.int16)
    for i, color in enumerate(colors):
        distance = ((rgb - np.array(color, np.float32)) ** 2).sum(axis=2)
        closer = distance < best
        best[closer], index[closer] = distance[closer], i
    unclear = int((land & (best > COLOR_WARN_DISTANCE ** 2)).sum())
    if unclear:
        log.warning("%d Landpixel mit unklarer Farbe, der nächsten Klasse zugeordnet", unclear)
    landmark = ndimage.binary_fill_holes(index == len(CLASSES))
    passes = index == len(CLASSES) + 1
    classes = np.where(index < len(CLASSES), index, -1).astype(np.int16)
    classes[landmark] = CLASS_ID["HOCHGEBIRGE"]
    unknown = land & ((classes < 0) | (classes == CLASS_ID["MEER"]))
    if unknown.any():
        source = land & ~unknown
        _, (rows, cols) = ndimage.distance_transform_edt(~source, return_indices=True)
        classes[unknown] = classes[rows[unknown], cols[unknown]]
    still = land & ((classes < 0) | (classes == CLASS_ID["MEER"]))
    if still.any():
        log.warning("%d Landpixel ohne Landklasse in der Nähe, gesetzt auf Tiefland", int(still.sum()))
        classes[still] = CLASS_ID["TIEFLAND"]
    classes[~land] = CLASS_ID["MEER"]
    log.info("Wahrzeichen-Berg: %d Pixel, Durchgänge: %d Pixel", int(landmark.sum()), int(passes.sum()))
    return classes.astype(np.uint8), landmark & land, passes & land


def apply_ice_climate(classes, land):
    if not klimazonen.SRC_CLIMATE.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {klimazonen.SRC_CLIMATE}")
    zones = np.array(Image.open(klimazonen.SRC_CLIMATE).convert("RGB").resize((WIDTH, HEIGHT), Image.NEAREST))
    ice_climate = np.all(zones == np.array(ICE_CLIMATE_COLOR, np.uint8), axis=-1)
    # Eisklima im Gebirge stammt von den alten Gipfelhöhen (Gletscher, keine Eiskuppel) und zählt dort nicht.
    mountains = np.isin(classes, [CLASS_ID["HOCHGEBIRGE"], CLASS_ID["ALTGEBIRGE"]])
    ice = land & ice_climate & ~mountains
    log.info("Eisklima: %d Zellen werden Eisschild (vorher %d)", int(ice.sum()),
             int((classes == CLASS_ID["EISSCHILD"]).sum()))
    classes[ice] = CLASS_ID["EISSCHILD"]


def ice_free_coast(classes, land, rng):
    """Eisschild an der Küste wird eisfreies Bergland (Küstengebirge), die Kuppel beginnt erst dahinter."""
    strip = ICE_COAST_KM + ICE_COAST_SPREAD_KM * rw.octave_noise(classes.shape, 8, rng)
    coast = (classes == CLASS_ID["EISSCHILD"]) & (ebenen.wrapped_distance_km(~land) < strip)
    classes[coast] = CLASS_ID["ALTGEBIRGE"]
    log.info("Eisfreier Küstensaum: %d Zellen", int(coast.sum()))


def per_class(classes, values, default=0.0):
    table = np.full(len(CLASSES), default, np.float32)
    for key, value in values.items():
        table[CLASS_ID[key]] = value
    return table[classes]


def blurred(field, land, sigma):
    """Gaußglättung nur über Land (normierte Faltung), Ost-West umlaufend."""
    mode = ("nearest", "wrap")
    weight = ndimage.gaussian_filter(land.astype(np.float32), sigma, mode=mode)
    return ndimage.gaussian_filter(np.where(land, field, 0.0).astype(np.float32), sigma, mode=mode) \
        / np.maximum(weight, 1e-6)


def soft(mask, sigma):
    return ndimage.gaussian_filter(mask.astype(np.float32), sigma, mode=("nearest", "wrap"))


def build_shape(classes, land, old, rng):
    """Grundform vor der Erosion: Grundhöhe, Tafelland, Gebirge, Eis."""
    shape = (HEIGHT, WIDTH)
    coast_km = ebenen.wrapped_distance_km(~land)
    base = blurred(per_class(classes, BASE_M), land, BASE_BLUR_PX)
    rise_km = COAST_RISE_KM * np.exp(COAST_RISE_SPREAD * rw.octave_noise(shape, 40, rng))
    floor = np.clip(COAST_FLOOR + COAST_FLOOR_SPREAD * rw.octave_noise(shape, 40, rng), 0.05, 0.6)
    base *= floor + (1.0 - floor) * rw.smoothstep(coast_km / rise_km)
    base += blurred(per_class(classes, ROUGHNESS_M), land, BASE_BLUR_PX) * rw.fbm(shape, (24, 12, 6, 3), rng)

    height = base + plateau_lift(classes == CLASS_ID["TAFELLAND"], base, rng)

    high = soft(classes == CLASS_ID["HOCHGEBIRGE"], HIGH_SPREAD_PX)
    envelope = np.clip(ndimage.maximum_filter(old, size=9, mode=("nearest", "wrap")), HIGH_MIN_M, HIGH_MAX_M)
    envelope = ndimage.gaussian_filter(envelope, 4, mode=("nearest", "wrap"))
    segment = 1.0 - HIGH_SEGMENT * rw.smoothstep(0.5 + 0.6 * rw.fbm(shape, (25, 12), rng))
    # Grate über das ganze Land gestreckt, nicht nur über die Gebirge: Sonst verschiebt ein neu gemaltes Gebirge die Grate
    # aller anderen (T-157). Das Rauschen ist überall gleich verteilt, die Streckung bleibt praktisch dieselbe.
    ridges = rw.normalized(rw.warp(rw.ridged(shape, (20, 10, 5, 2.5, 1.2), rng), rng, 40, 12), land)
    height += high ** 0.8 * np.maximum(envelope * segment - base, 0.0) * (HIGH_PROFILE + (1.0 - HIGH_PROFILE) * ridges ** 0.6)

    old_mountains = soft(classes == CLASS_ID["ALTGEBIRGE"], HIGH_SPREAD_PX)
    old_crest = OLD_M + OLD_SPREAD_M * rw.octave_noise(shape, 40, rng)
    old_ridges = rw.normalized(ndimage.gaussian_filter(rw.warp(rw.ridged(shape, (16, 8, 4, 2), rng), rng, 40, 10),
                                                       1.0), land)
    height += old_mountains * np.maximum(old_crest - base, 0.0) * (0.25 + 0.75 * old_ridges)

    ice = classes == CLASS_ID["EISSCHILD"]
    if ice.any():
        inside_km = ndimage.distance_transform_edt(ice) * CELL_KM
        dome = ICE_DOME_M * (1.0 - np.exp(-(inside_km / ICE_DOME_KM) ** 1.6))
        height = np.where(ice, np.maximum(height, base + dome), height)

    return np.minimum(height, HIGH_MAX_M), base


def plateau_lift(plateau, base, rng):
    """Anhebung durch Tafelland: gekippte Hochflächen (steile Stufe auf einer Seite, sanftes Auslaufen auf der
    anderen), eine zweite Stufe auf großen Plateaus und Zeugenberge vor der Steilkante."""
    shape = plateau.shape
    if not plateau.any():
        return np.zeros(shape, np.float32)
    labels, count = ndimage.label(plateau)
    _, (near_y, near_x) = ndimage.distance_transform_edt(~plateau, return_indices=True)
    nearest = labels[near_y, near_x]
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32)
    position = np.zeros(shape, np.float32)                # 0 = niedrige Seite, 1 = Steilkante
    inside = ndimage.distance_transform_edt(plateau)
    tier = np.zeros(shape, bool)
    for index, region in enumerate(ndimage.find_objects(labels), start=1):
        part = labels[region] == index
        angle = rng.uniform(0.0, 2.0 * np.pi)
        along = xx[region] * np.cos(angle) + yy[region] * np.sin(angle)
        low, high = float(along[part].min()), float(along[part].max())
        grow = tuple(slice(max(axis.start - 8, 0), axis.stop + 8) for axis in region)
        around = nearest[grow] == index
        along_around = xx[grow] * np.cos(angle) + yy[grow] * np.sin(angle)
        position[grow][around] = np.clip((along_around[around] - low) / max(high - low, 1.0), 0.0, 1.0)
        if part.sum() >= PLATEAU_TIER_MIN_CELLS:
            depth = inside[region]
            tier[region] |= part & (depth >= PLATEAU_TIER_INSIDE * float(depth[part].max()))
    rise = PLATEAU_TILT_LOW + (1.0 - PLATEAU_TILT_LOW) * position
    top = PLATEAU_M + PLATEAU_SPREAD_M * rw.octave_noise(shape, 60, rng)
    step = np.maximum(top - base, 0.0) * rise
    edge = rw.smoothstep((rw.warp(soft(plateau, PLATEAU_EDGE_PX), rng, 20, PLATEAU_EDGE_WARP_PX) - 0.3) / 0.4)
    upper = rw.smoothstep((rw.warp(soft(tier, PLATEAU_EDGE_PX), rng, 20, PLATEAU_EDGE_WARP_PX) - 0.3) / 0.4)
    outside = ndimage.distance_transform_edt(~plateau)
    band = (outside >= BUTTE_BAND_PX[0]) & (outside <= BUTTE_BAND_PX[1]) & (position > 0.5)
    buttes = band & (rw.octave_noise(shape, 1.2, rng) > BUTTE_THRESHOLD)
    butte = rw.smoothstep((soft(buttes, 0.7) - 0.15) / 0.3)
    log.info("Tafelland: %d Plateaus, %d mit zweiter Stufe, %d Zellen Zeugenberge", count,
             len(np.unique(labels[tier])), int(buttes.sum()))
    return (np.maximum(edge, butte) * step + upper * PLATEAU_TIER_M * rise).astype(np.float32)


def landmark_geometry(landmark):
    """Mitte (Zeile, Spalte) und Fußradius (Pixel) des Wahrzeichen-Bergs im Arbeitsraster; None, wenn keiner gemalt."""
    if not landmark.any():
        log.warning("Kein Wahrzeichen-Berg gemalt")
        return None
    labels, count = ndimage.label(landmark)
    if count > 1:
        log.warning("Wahrzeichen-Berg: %d Flecken gemalt, nur der größte zählt", count)
    largest = 1 + int(np.argmax(np.bincount(labels.ravel())[1:]))
    rows, cols = np.nonzero(labels == largest)
    foot = max(np.sqrt(len(rows) / np.pi) * LANDMARK_FOOT, 12.0)
    log.info("Wahrzeichen-Berg bei Zeile %.0f, Spalte %.0f (Arbeitsraster), Fußradius %.0f km", rows.mean(),
             cols.mean(), foot * CELL_KM)
    return rows.mean(), cols.mean(), foot


def add_landmark(height, geometry, scale, rng):
    """Wahrzeichen-Berg als Massiv: steiler Hauptgipfel, strahlenförmige Grate mit Nebengipfeln, tiefe Kare dazwischen.

    scale = Auflösung relativ zum Arbeitsraster."""
    if geometry is None:
        return height
    rows, cols = height.shape
    center_y, center_x, foot = (value * scale for value in geometry)
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    dx = (xx - center_x + cols / 2) % cols - cols / 2
    dy = yy - center_y
    x = np.sqrt(dy * dy + dx * dx) / foot
    angle = np.arctan2(dy, dx)
    bend = rw.octave_noise(height.shape, 6 * scale, rng) * LANDMARK_SPUR_BEND
    spurs = (0.5 + 0.5 * np.cos(LANDMARK_SPURS * angle + bend)) ** 1.5
    core = np.clip(1.0 - x / LANDMARK_CORE, 0.0, 1.0) ** LANDMARK_SHAPE
    arms = np.clip(1.0 - x, 0.0, 1.0) ** 0.9 * spurs * rw.smoothstep(x / 0.15) * LANDMARK_ARM_HEIGHT
    detail = rw.warp(rw.ridged(height.shape, tuple(s * scale for s in (6, 3, 1.5)), rng), rng, 10 * scale, 4 * scale)
    profile = LANDMARK_M * np.maximum(core, arms) * (1.0 - LANDMARK_RIDGES + LANDMARK_RIDGES * detail)
    profile[int(round(center_y)), int(round(center_x)) % cols] = LANDMARK_M
    return np.maximum(height, profile).astype(np.float32)


def finish_land(height, base, classes, land, passes):
    """Nach der Erosion: Becken als Mulden, Durchgänge als schmale Täler."""
    basin = classes == CLASS_ID["BECKEN"]
    if basin.any():
        inside_km = ndimage.distance_transform_edt(basin) * CELL_KM
        height -= BASIN_DEPTH_M * rw.smoothstep(inside_km / BASIN_RISE_KM) * basin
    if passes.any():
        distance = ndimage.distance_transform_edt(~passes)
        floor = base + PASS_FLOOR_M
        cut = rw.smoothstep(distance / PASS_HALF_WIDTH_PX)
        height = np.where(height > floor, floor + (height - floor) * cut, height)
    return np.where(land, np.maximum(height, LAND_MIN_M), 0.0).astype(np.float32)


def local_relief(height, sigma=2.0):
    """Standardabweichung der Höhe in der Umgebung (rund 20 km): groß im Gebirge, klein auf Ebenen und Hochflächen."""
    mode = ("nearest", "wrap")
    mean = ndimage.gaussian_filter(height, sigma, mode=mode)
    return np.sqrt(np.maximum(ndimage.gaussian_filter(height * height, sigma, mode=mode) - mean * mean, 0.0))


def to_full(height, land_full, calm, geometry, rng):
    """Bikubisch auf volle Auflösung, Feinstruktur nach örtlicher Unruhe; calm (0 … 1) dämpft sie (Eis, Talböden)."""
    size = (FULL_WIDTH, FULL_HEIGHT)
    full = np.array(Image.fromarray(height, mode="F").resize(size, Image.BICUBIC))
    amplitude = np.maximum(local_relief(height) * DETAIL_SHARE, DETAIL_MIN_M) * calm
    amplitude = np.array(Image.fromarray(amplitude.astype(np.float32), mode="F").resize(size, Image.BILINEAR))
    full += rw.fbm(full.shape, (3, 1.5, 0.8), rng) * amplitude
    full = add_landmark(full, geometry, FULL_WIDTH // WIDTH, rng)
    return np.where(land_full, np.clip(full, LAND_MIN_M, LANDMARK_M), 0.0).astype(np.float32)


def write_heightmap(raw, land_full, full):
    land_values = np.round((meer.SEA_LEVEL + full / meer.M_PER_UNIT) * 65535.0)
    values = np.where(land_full, np.clip(land_values, 0, 65535), raw).astype(np.uint16)
    sea_level_raw = meer.SEA_LEVEL * 65535.0
    if (values[land_full] <= sea_level_raw).any() or (values[~land_full] >= sea_level_raw).any():
        raise ValueError("Küste verletzt: Land unter oder Wasser über dem Meeresspiegel")
    Image.fromarray(values).save(OUT_HEIGHT)
    log.info("Heightmap geschrieben: %s", OUT_HEIGHT)
    return values


def write_preview(values, ice, lakes):
    half = values[::2, ::2].astype(np.float32) / 65535.0
    meters = (half - meer.SEA_LEVEL) * meer.M_PER_UNIT
    land = meters > 0
    gy, gx = np.gradient(np.where(land, meters, 0.0) * SHADE_EXAGGERATION)
    shade = np.clip(0.75 + (-gx + gy) * 0.5, 0.35, 1.25)
    land_colors = np.where((ice & land)[..., None], ICE_COLOR, meer.ramp(meters, meer.LAND_LEGEND))
    colors = np.where(land[..., None], land_colors * shade[..., None], meer.ramp(-meters, meer.DEPTH_LEGEND))
    lake_water = lakes & (meters < rf.LAKE_LEVEL_M)
    colors = np.where(lake_water[..., None], meer.ramp(rf.LAKE_LEVEL_M - meters, meer.DEPTH_LEGEND), colors)
    entries = [(c, f"Tiefe {v} m") for v, c in meer.DEPTH_LEGEND] + [(c, f"Höhe {v} m") for v, c in meer.LAND_LEGEND]         + [(tuple(ICE_COLOR.astype(int)), "Eisschild")]
    ebenen.with_legend(np.clip(colors, 0, 255), "Relief", entries).save(OUT_IMAGE)
    log.info("Vorschau geschrieben: %s", OUT_IMAGE)


def log_classes(height, classes, land):
    for class_id, key, _ in CLASSES:
        part = land & (classes == class_id)
        if part.any():
            log.info("%-12s Median %5.0f m, 90 %% unter %5.0f m, Maximum %5.0f m", key, float(np.median(height[part])),
                     float(np.percentile(height[part], 90)), float(height[part].max()))


def build():
    rng = ebenen.seeded_rng(SEED_ID)
    raw, land_full, land, old = read_base()
    classes, landmark, passes = read_intent(land)
    courses = rf.read_courses()
    lakes_full = rf.source_lakes(courses, land_full)
    lakes = rf.downsample(lakes_full, WIDTH, HEIGHT)
    apply_ice_climate(classes, land)
    ice_free_coast(classes, land, rng)
    shape_height, base = build_shape(classes, land, old, rng)
    high = classes == CLASS_ID["HOCHGEBIRGE"]
    log.info("Vor der Erosion: Hochgebirge Median %.0f m, 90 %% unter %.0f m", float(np.median(shape_height[high])),
             float(np.percentile(shape_height[high], 90)))
    eroded, _ = rw.erode(np.where(land, shape_height, 0.0), land, EROSION_ITERATIONS,
                         per_class(classes, ERODIBILITY), EROSION_EXPONENT, EROSION_DIFFUSION, CELL_KM)
    geometry = landmark_geometry(landmark)
    height = finish_land(add_landmark(eroded, geometry, 1, rng), base, classes, land, passes)
    height, valleys = rf.apply(height, land, lakes, rf.lake_depth_m(raw, WIDTH, HEIGHT, meer.SEA_LEVEL, meer.M_PER_UNIT),
                      courses, CELL_KM)
    log_classes(height, classes, land)
    land_full = land_full | lakes_full
    calm = (1.0 - (1.0 - ICE_DETAIL) * soft(classes == CLASS_ID["EISSCHILD"], 1.5)) * (1.0 - soft(valleys, 1.0))
    full = to_full(height, land_full, calm, geometry, rng)
    log.info("Land auf voller Auflösung: Median %.0f m, Maximum %.0f m", float(np.median(full[land_full])),
             float(full.max()))
    return raw, land_full, full, classes == CLASS_ID["EISSCHILD"], lakes


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Relief aus der Absichtskarte")
    try:
        raw, land_full, full, ice, lakes = build()
        values = write_heightmap(raw, land_full, full)
        write_preview(values, ice, lakes)
    except Exception:
        log.exception("Relief fehlgeschlagen")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
