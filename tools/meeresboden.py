"""Meeresboden aus Schelf, Platten und Flussrinnen (T-121, T-123): Version 9 → Version 12, Land und Seen bleiben gleich.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Meeresboden, Platten).
Quellen:
  lore/Version 9 HM.png              Heightmap, Skala bis Version 9 (ebenen.SCALE_TO_V9)
  data/world/inland_waters.bin       Ozean (Nummer 1); nur Ozeanpixel bekommen einen neuen Boden
  lore/platten.yaml                  Platten und Grenzarten (tools/platten.py): Rücken, Gräben, Verschiebungen
  Schelfbreite und Rinnen            wie tools/meeresboden_vorlage.py (Hinterland, Gesteinsräume, Riesenströme)
  Tiefseeberge                       tools/meeresboden_berge.py (Hotspot-Spuren, vereinzelte Vulkanberge)
Ergebnis:
  lore/Version 12 HM.png             Heightmap 16 Bit, 8192 × 4096, Skala ebenen.SCALE_V10 (Meeresspiegel 0,5)
  lore/meeresboden.png               Meerestiefe (Viertelauflösung) mit Legende

Aufbau des Bodens (Annahmen, O - Vorschlag): Schelf von COAST_DEPTH_M bis SHELF_BREAK_M über die Schelfbreite der
nächsten Küste, Kontinentalhang bis zur Tiefsee; Tiefsee am Rücken flach (RIDGE_CREST_M) und mit dem Abstand zum
Rücken tiefer (älterer, abgekühlter Boden); am Rücken ein Längstal, an Verschiebungen eine Bruchzone, an Gräben ein
Tiefseegraben als geglätteter Bogen mit Küstenabstand, steiler Flanke zur oberen Platte, Vorschwelle auf der
abtauchenden und auslaufenden Enden; Tiefseeberge hinter Hotspots und vereinzelt auf altem Boden; Rinnen vor
Riesenströmen quer über Schelf und Hang.

Aufruf aus dem Projektordner:  python tools/meeresboden.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

import ebenen
import gesteinsraeume
import meeresboden_berge as berge
import meeresboden_vorlage as vorlage
import platten
import seen

log = logging.getLogger("meeresboden")

SRC_HEIGHT = ebenen.ROOT / "lore" / "Version 9 HM.png"
OUT_HEIGHT = ebenen.ROOT / "lore" / "Version 12 HM.png"
OUT_IMAGE = ebenen.ROOT / "lore" / "meeresboden.png"
WIDTH, HEIGHT = ebenen.HEIGHTMAP_SIZE
WORK = 2                          # Boden auf halber Auflösung rechnen (rund 10 km je Pixel), dann hochskalieren
SEED_ID = "meeresboden"
KM = ebenen.PLANET_RADIUS_KM

# Schelf und Hang
COAST_DEPTH_M = 10.0
SHELF_BREAK_M = 140.0
SLOPE_MIN_KM = 50.0               # Hangbreite vor schmalem Schelf (aktiver Rand) …
SLOPE_PER_SHELF = 0.6             # … plus dieser Anteil der Schelfbreite
SLOPE_MAX_KM = 200.0
SHELF_SMOOTH_KM = 80.0            # Schelfbreite weich zeichnen: Nachbarküsten mit anderer Breite gehen ineinander über

# Tiefsee
RIDGE_CREST_M = 2700.0            # Tiefe auf dem Rücken
ABYSS_M = 5500.0                  # Tiefe fern jedes Rückens
RIDGE_AGE_KM = 1200.0             # Abstand, auf dem der Boden zu 63 % auf ABYSS_M absinkt
NO_RIDGE_DEPTH_M = 4800.0         # Meere ohne Rücken in Reichweite liegen nicht tiefer (Bezug: RIDGE_REACH_KM)
RIDGE_REACH_KM = 4000.0
RIDGE_VALLEY_M = 350.0            # Längstal auf dem Rücken
RIDGE_VALLEY_KM = 12.0
TRANSFORM_M = 600.0               # Bruchzone entlang einer Verschiebung
TRANSFORM_KM = 15.0
TRENCH_M = 7300.0                 # Grabensohle …
TRENCH_NOISE_M = 500.0            # … schwankend entlang des Grabens
TRENCH_STEP_KM = 5.0              # Punktabstand der Grabenachse
TRENCH_SMOOTH_KM = 250.0          # Grenzlinie entlang glätten: Bogen statt Knick an den Stützpunkten
TRENCH_COAST_MIN_KM = 120.0       # Grabenachse mindestens so weit von der nächsten Küste …
TRENCH_SHIFT_MAX_KM = 250.0       # … dafür höchstens so weit zur abtauchenden Platte hin verschoben
TRENCH_SHIFT_ROUNDS = 6
TRENCH_GAP_KM = 400.0             # Grabenstücke einer Grenze über so kurze Unterbrechungen hinweg verbinden
TRENCH_LAND_KM = 25.0             # Flanke zur oberen Platte (steil, Gauß-Breite)
TRENCH_SEA_KM = 45.0              # Flanke zur abtauchenden Platte (flacher)
TRENCH_TAPER_KM = 300.0           # an den Enden läuft der Graben über diese Strecke aus
TRENCH_COAST_KM = (20.0, 120.0)   # Graben voll erst so weit von Land; näher wird er flacher (Meerengen)
OUTER_RISE_M = 300.0              # Vorschwelle vor dem Graben auf der abtauchenden Platte …
OUTER_RISE_AT_KM = 160.0          # … so weit von der Achse …
OUTER_RISE_KM = 70.0              # … und so breit
CANYON_M = 500.0                  # Rinne quer über Schelf und Hang
CANYON_KM = 7.0
DEPTH_LIMIT_M = 8600.0            # tiefster Punkt; Skala reicht bis 8849 m

# Unruhe
BROAD_NOISE_M, BROAD_NOISE_KM = 250.0, 400.0
HILLS_NOISE_M, HILLS_NOISE_KM = 90.0, 25.0

DEPTH_LEGEND = [(0, (120, 190, 225)), (150, (80, 150, 205)), (1000, (50, 110, 175)), (3000, (35, 80, 145)),
                (5000, (20, 50, 110)), (7000, (10, 25, 70)), (8849, (5, 10, 35))]
LAND_COLOR = (150, 150, 140)


def unit_grid(width, height):
    lon, lat = np.meshgrid(ebenen.lon_of_cols(width), ebenen.lat_of_rows(height))
    return platten.to_vec(lon, lat).astype(np.float64)


def chord_to_km(chord):
    return 2.0 * KM * np.arcsin(np.clip(chord / 2.0, 0.0, 1.0))


def line_distance_km(points, targets, limit_km=None):
    """Abstand auf der Kugel von jedem Zielpunkt zur nächsten Linie (Punkte als Einheitsvektoren) und Index."""
    if len(points) == 0:
        return np.full(len(targets), np.inf), np.zeros(len(targets), int)
    bound = np.inf if limit_km is None else 2.0 * np.sin(limit_km / KM / 2.0)
    chord, index = cKDTree(points).query(targets, distance_upper_bound=bound)
    return np.where(np.isfinite(chord), chord_to_km(np.where(np.isfinite(chord), chord, 0.0)), np.inf), index


def piece_points(pieces, kind):
    paths = [platten.slerp_path(piece["points"], 5.0) for piece in pieces if piece["kind"] == kind]
    return np.concatenate(paths) if paths else np.zeros((0, 3))


def sphere_noise(shape, sigma_px, rng):
    """Geglättetes Rauschen (Mittel 0, Abweichung 1) mit gleicher Körnung in km auf der ganzen Kugel.

    Nord-Süd mit sigma_px, Ost-West mit sigma_px / cos(Breite) (zu den Polen hin mehr Pixel je km), umlaufend per
    FFT; so liegen an den Polen keine gestauchten Flecken.
    """
    h, w = shape
    noise = ndimage.gaussian_filter1d(rng.standard_normal(shape), sigma_px, axis=0, mode="reflect")
    stretch = 1.0 / np.maximum(np.cos(np.radians(ebenen.lat_of_rows(h))), 1e-3)
    sigma_cols = np.minimum(sigma_px * stretch, w / 4.0)
    freq = np.fft.rfftfreq(w)
    transfer = np.exp(-2.0 * (np.pi * freq[None, :] * sigma_cols[:, None]) ** 2)
    noise = np.fft.irfft(np.fft.rfft(noise, axis=1) * transfer, n=w, axis=1)
    noise *= np.sqrt(sigma_cols / sigma_px)[:, None]      # stärkere Glättung je Zeile ausgleichen
    return ((noise - noise.mean()) / max(noise.std(), 1e-9)).astype(np.float32)


def trench_chains(pieces):
    """Grabenstücke einer Grenze mit derselben abtauchenden Platte zu Ketten verbinden: (Punkte, Seite der Platte).

    Kurze Unterbrechungen anderer Art (bis TRENCH_GAP_KM, Rauschen der Einteilung je 50 km) gehören zum Graben.
    Seite +1: abtauchende Platte links der Laufrichtung (platten.classify), sonst -1.
    """
    chains = []
    for piece in pieces:
        if piece["kind"] != "GRABEN":
            continue
        side = 1.0 if piece["sinking"] == piece["left"] else -1.0
        last = chains[-1] if chains else None
        gap_km = (float(np.arccos(np.clip(np.dot(platten.to_vec(*last["points"][-1]),
                                                 platten.to_vec(*piece["points"][0])), -1.0, 1.0))) * KM
                  if last is not None else np.inf)
        if last is not None and last["id"] == piece["id"] and last["sinking"] == piece["sinking"] \
                and gap_km <= TRENCH_GAP_KM:
            last["points"].extend(piece["points"] if gap_km > 1.0 else piece["points"][1:])
        else:
            chains.append({"id": piece["id"], "sinking": piece["sinking"], "side": side,
                           "points": list(piece["points"])})
    return chains


def side_normals(path, side):
    tangent = np.gradient(path, axis=0)
    tangent -= np.sum(tangent * path, axis=1, keepdims=True) * path
    tangent /= np.maximum(np.linalg.norm(tangent, axis=1, keepdims=True), 1e-12)
    return np.cross(path, tangent) * side


def trench_axes(pieces, coast_tree):
    """Grabenachsen als Punkte (Einheitsvektoren), Normalen zur abtauchenden Platte und Stärke (Auslauf an den Enden).

    Die Grenze aus platten.yaml ist eine grobe Skizze: Sie wird zum Bogen geglättet und, wo sie näher als
    TRENCH_COAST_MIN_KM an einer Küste liegt, zur abtauchenden Platte hin verschoben (Verschiebung ebenfalls glatt).
    """
    smooth = TRENCH_SMOOTH_KM / TRENCH_STEP_KM
    all_points, all_normals, all_strength = [], [], []
    for chain in trench_chains(pieces):
        path = platten.slerp_path(chain["points"], TRENCH_STEP_KM)
        if len(path) < 3:
            log.warning("Graben %s zu kurz (%d Punkte), übersprungen", chain["id"], len(path))
            continue
        path = ndimage.gaussian_filter1d(path, smooth, axis=0, mode="nearest")
        path /= np.linalg.norm(path, axis=1, keepdims=True)
        normals = side_normals(path, chain["side"])
        shift = np.zeros(len(path))
        for _ in range(TRENCH_SHIFT_ROUNDS):
            angle = (shift / KM)[:, None]
            axis = np.cos(angle) * path + np.sin(angle) * normals
            coast_km = chord_to_km(coast_tree.query(axis)[0])
            shift = np.clip(shift + np.maximum(TRENCH_COAST_MIN_KM - coast_km, 0.0), 0.0, TRENCH_SHIFT_MAX_KM)
            shift = ndimage.gaussian_filter1d(shift, smooth, mode="nearest")
        angle = (shift / KM)[:, None]
        axis = np.cos(angle) * path + np.sin(angle) * normals
        axis /= np.linalg.norm(axis, axis=1, keepdims=True)
        along = np.arange(len(axis)) * TRENCH_STEP_KM
        strength = (vorlage.smoothstep(along / TRENCH_TAPER_KM)
                    * vorlage.smoothstep((along[-1] - along) / TRENCH_TAPER_KM))
        coast_km = chord_to_km(coast_tree.query(axis)[0])
        log.info("Graben %s: %.0f km, Verschiebung bis %.0f km, Küstenabstand mindestens %.0f km",
                 chain["id"], float(along[-1]), float(shift.max()), float(coast_km.min()))
        all_points.append(axis)
        all_normals.append(side_normals(axis, chain["side"]))
        all_strength.append(strength)
    if not all_points:
        return np.zeros((0, 3)), np.zeros((0, 3)), np.zeros(0)
    return np.concatenate(all_points), np.concatenate(all_normals), np.concatenate(all_strength)


def trench_profile(targets, axes, noise, coast_taper):
    """Grabentiefe und Vorschwelle je Zielpunkt: steile Flanke zur oberen Platte, flache zur abtauchenden."""
    points, normals, strength = axes
    trench, rise = np.zeros(len(targets)), np.zeros(len(targets))
    if len(points) == 0:
        return trench, rise
    reach_km = OUTER_RISE_AT_KM + 3.0 * OUTER_RISE_KM
    chord, index = cKDTree(points).query(targets, distance_upper_bound=2.0 * np.sin(reach_km / KM / 2.0))
    near = np.isfinite(chord)
    nearest = index[near]
    offset_vec = targets[near] - points[nearest]
    across = chord_to_km(chord[near]) * np.where(np.sum(offset_vec * normals[nearest], axis=1) >= 0.0, 1.0, -1.0)
    width = np.where(across >= 0.0, TRENCH_SEA_KM, TRENCH_LAND_KM)
    weight = strength[nearest] * coast_taper[near]
    trench[near] = (TRENCH_M + TRENCH_NOISE_M * noise[near]) * np.exp(-(across / width) ** 2) * weight
    rise[near] = (OUTER_RISE_M * np.exp(-((across - OUTER_RISE_AT_KM) / OUTER_RISE_KM) ** 2)
                  * (across > 0.0) * strength[nearest])
    return trench, rise


def smoothed_on_ocean(values, ocean, sigma_km):
    """Werte der Ozeanpixel weich zeichnen (Ost-West umlaufend); Nicht-Ozean übernimmt den nächsten Ozeanwert."""
    h, w = ocean.shape
    field = np.zeros((h, w), np.float32)
    field[ocean] = values
    _, (rows, cols) = ndimage.distance_transform_edt(~ocean, return_indices=True)
    sigma = sigma_km / (ebenen.KM_PER_DEG * 180.0 / h)
    return ndimage.gaussian_filter(field[rows, cols], sigma, mode=("nearest", "wrap"))[ocean]


def grid_inputs():
    """Schelfbreite je Landzelle des Weltdatenrasters (wie die Vorlage), Rinnen als Zellpfade, Gewässer und
    Gesteinsräume."""
    water = vorlage.checked_grid(seen.OUT_NAME, seen.MAGIC)
    ocean, land = water == 1, water == 0
    rooms = vorlage.checked_grid(gesteinsraeume.OUT_RASTER.name, gesteinsraeume.MAGIC)
    height = ebenen.to_grid(ebenen.surface_m(ebenen.read_heightmap(SRC_HEIGHT, ebenen.SCALE_TO_V9)),
                            vorlage.GRID_WIDTH, vorlage.GRID_HEIGHT)
    area = ebenen.cell_area_km2(vorlage.GRID_HEIGHT, vorlage.GRID_WIDTH)
    coast_km = ebenen.wrapped_distance_km(~ocean)
    shelf_km = vorlage.shelf_width_km(height, land, rooms, area)
    canyon_list = vorlage.canyons(ocean, coast_km, shelf_km)
    return shelf_km, canyon_list, (water, rooms)


def work_ocean(meters_full, ids_full):
    """Ozean und Land auf der Arbeitsauflösung (Mehrheit je Block)."""
    h, w = HEIGHT // WORK, WIDTH // WORK
    ocean_full = (ids_full == seen.OCEAN) & (meters_full <= 0.0)
    share = ocean_full.reshape(h, WORK, w, WORK).mean(axis=(1, 3))
    return share >= 0.5, ocean_full


def depth_field(ocean, shelf_grid, canyon_list, plates):
    """Tiefe in m (positiv) auf der Arbeitsauflösung für alle Ozeanpixel. plates: Gewässer und Gesteinsräume,
    Plattenraster, Drehvektoren und Grenzstücke."""
    grids, raster, rotations, pieces = plates
    h, w = ocean.shape
    vecs = unit_grid(w, h)
    targets = vecs[ocean]
    rows, cols = np.nonzero(ocean)
    log.info("Arbeitsraster %d × %d, %d Ozeanpixel", w, h, len(targets))

    # Küste: Pixel des Nicht-Ozeans, die an Ozean grenzen
    coast_mask = ~ocean & ndimage.binary_dilation(ocean, structure=np.ones((3, 3)))
    coast_tree = cKDTree(vecs[coast_mask])
    coast_chord, coast_index = coast_tree.query(targets)
    coast_km = chord_to_km(coast_chord)
    coast_rows, coast_cols = np.nonzero(coast_mask)
    nearest_shelf = shelf_grid[(coast_rows[coast_index] * shelf_grid.shape[0]) // h,
                               (coast_cols[coast_index] * shelf_grid.shape[1]) // w]
    shelf_km = smoothed_on_ocean(nearest_shelf, ocean, SHELF_SMOOTH_KM)
    slope_km = np.clip(SLOPE_MIN_KM + SLOPE_PER_SHELF * shelf_km, SLOPE_MIN_KM, SLOPE_MAX_KM)
    log.info("Küstenabstand: %d Küstenpixel, größter Abstand %.0f km", int(coast_mask.sum()), float(coast_km.max()))

    rng = ebenen.seeded_rng(SEED_ID)
    pixel_km = ebenen.KM_PER_DEG * 180.0 / h
    broad = sphere_noise((h, w), BROAD_NOISE_KM / pixel_km, rng)[ocean]
    hills = sphere_noise((h, w), HILLS_NOISE_KM / pixel_km, rng)[ocean]
    trench_noise = sphere_noise((h, w), 400.0 / pixel_km, rng)[ocean]

    ridge_km, _ = line_distance_km(piece_points(pieces, "RUECKEN"), targets)
    reach = np.clip(ridge_km / RIDGE_REACH_KM, 0.0, 1.0)
    abyss = RIDGE_CREST_M + (ABYSS_M - RIDGE_CREST_M) * (1.0 - np.exp(-ridge_km / RIDGE_AGE_KM))
    abyss = abyss * (1.0 - reach) + NO_RIDGE_DEPTH_M * reach
    abyss = abyss + BROAD_NOISE_M * broad + HILLS_NOISE_M * hills
    abyss += RIDGE_VALLEY_M * np.exp(-(ridge_km / RIDGE_VALLEY_KM) ** 2)

    shelf_t = np.clip(coast_km / np.maximum(shelf_km, 1.0), 0.0, 1.0)
    shelf_depth = COAST_DEPTH_M + (SHELF_BREAK_M - COAST_DEPTH_M) * shelf_t
    slope_t = vorlage.smoothstep((coast_km - shelf_km) / slope_km)
    depth = np.where(coast_km <= shelf_km, shelf_depth, SHELF_BREAK_M + (abyss - SHELF_BREAK_M) * slope_t)

    transform_km, _ = line_distance_km(piece_points(pieces, "VERSCHIEBUNG"), targets, 5.0 * TRANSFORM_KM)
    open_sea = vorlage.smoothstep((coast_km - shelf_km) / slope_km)
    depth += TRANSFORM_M * np.exp(-(transform_km / TRANSFORM_KM) ** 2) * open_sea

    coast_taper = vorlage.smoothstep((coast_km - TRENCH_COAST_KM[0]) / (TRENCH_COAST_KM[1] - TRENCH_COAST_KM[0]))
    trench, rise = trench_profile(targets, trench_axes(pieces, coast_tree), trench_noise, coast_taper)
    depth = np.maximum(depth, trench) - rise * open_sea
    area = ebenen.cell_area_km2(h, w)[ocean]
    depth = berge.raise_seafloor(depth, targets, area, open_sea, ridge_km, trench, grids, raster, rotations)

    grid_h, grid_w = shelf_grid.shape
    canyon_vecs = []
    for _, path in canyon_list:
        cells = np.array(path)
        lon = ebenen.lon_of_cols(grid_w)[cells[:, 1]]
        lat = ebenen.lat_of_rows(grid_h)[cells[:, 0]]
        canyon_vecs.append(platten.slerp_path(list(zip(lon, lat)), 3.0) if len(cells) > 1
                           else platten.to_vec(lon, lat))
    if canyon_vecs:
        canyon_km, _ = line_distance_km(np.concatenate(canyon_vecs), targets, 5.0 * CANYON_KM)
        on_margin = coast_km <= shelf_km + slope_km
        depth += CANYON_M * np.exp(-(canyon_km / CANYON_KM) ** 2) * on_margin
    depth = np.clip(depth, COAST_DEPTH_M, DEPTH_LIMIT_M)
    log.info("Tiefe: Mittel %.0f m, Median %.0f m, tiefster Punkt %.0f m, Schelf (bis %d m) %.1f %% der Pixel",
             float(depth.mean()), float(np.median(depth)), float(depth.max()), int(SHELF_BREAK_M),
             float((depth <= SHELF_BREAK_M).mean() * 100.0))
    field = np.zeros((h, w), np.float32)
    field[rows, cols] = depth
    return field


def to_full(field, ocean_work):
    """Tiefe auf volle Auflösung; Ozeanpixel ohne Wert am Rand übernehmen den des nächsten Arbeitspixels."""
    _, (rows, cols) = ndimage.distance_transform_edt(~ocean_work, return_indices=True)
    filled = field[rows, cols]
    return np.array(Image.fromarray(filled, mode="F").resize((WIDTH, HEIGHT), Image.BILINEAR))


def build():
    meters = ebenen.read_heightmap(SRC_HEIGHT, ebenen.SCALE_TO_V9)
    ids = ebenen.nearest_nonzero_full(ebenen.read_raster(seen.OUT_NAME, seen.MAGIC))
    shelf_grid, canyon_list, grids = grid_inputs()
    raster, plate_list, rotations, _, pieces = platten.build()
    log.info("Platten: %d, Grenzstücke %d", len(plate_list), len(pieces))
    ocean_work, ocean_full = work_ocean(meters, ids)
    depth = to_full(depth_field(ocean_work, shelf_grid, canyon_list, (grids, raster, rotations, pieces)), ocean_work)
    result = np.where(ocean_full, -np.maximum(depth, COAST_DEPTH_M), meters).astype(np.float32)
    changed_land = int(((result > 0.0) != (meters > 0.0)).sum())
    if changed_land or not np.array_equal(result[~ocean_full], meters[~ocean_full]):
        raise ValueError(f"Land oder Seen verändert ({changed_land} Pixel wechseln Land/Wasser)")
    log.info("Ozeanpixel neu: %d, Land und Seen unverändert", int(ocean_full.sum()))
    return result, ocean_full


def write_image(meters, ocean):
    step = 4
    small, sea = meters[::step, ::step], ocean[::step, ::step]
    colors = np.where(sea[..., None], vorlage.ramp(-small, DEPTH_LEGEND), np.array(LAND_COLOR, np.float32))
    colors = np.where((~sea & (small <= 0.0))[..., None], np.array((70, 110, 150), np.float32), colors)
    entries = [(color, f"{depth} m") for depth, color in DEPTH_LEGEND]
    ebenen.with_legend(colors, f"Meerestiefe ({OUT_HEIGHT.stem.removesuffix(' HM')})", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Meeresboden (%s → %s, %s)", SRC_HEIGHT.name, OUT_HEIGHT.name, ebenen.SCALE_V10)
    try:
        meters, ocean = build()
        raw = ebenen.meters_to_raw(meters, ebenen.SCALE_V10)
        Image.fromarray(raw).save(OUT_HEIGHT)
        back = (raw.astype(np.float32) / 65535.0 - ebenen.SCALE_V10.sea_level) * ebenen.SCALE_V10.m_per_unit
        if ((back > 0.0) != (meters > 0.0)).any():
            raise ValueError("Rundung auf 16 Bit verschiebt die Küste")
        log.info("Heightmap geschrieben: %s (größte Rundungsabweichung %.2f m)", OUT_HEIGHT,
                 float(np.abs(back - meters).max()))
        write_image(meters, ocean)
    except Exception:
        log.exception("Meeresboden konnte nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
