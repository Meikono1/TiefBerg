"""Tiefseeberge für tools/meeresboden.py (T-123): Spuren hinter Hotspots und vereinzelte Vulkanberge auf altem Boden.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Meeresboden aus Platten, Schritt Tiefseeberge).
Quellen:
  data/world/rock_provinces.bin      Inseln vom Typ HOTSPOT sind die Hotspots (tools/gesteinsraeume.py) …
  lore/gesteinsraeume.yaml           … dazu die Punkte vom Typ HOTSPOT (auch unter Eis), soweit nicht auf dem Festland
  data/world/inland_waters.bin       Ozean und Land: Hotspots auf dem Festland ziehen keine Spur durchs Meer
  lore/platten.yaml                  Platte und Bewegung unter jedem Hotspot (tools/platten.py)

Annahmen (O - Vorschlag): Der Hotspot steht fest, die Platte zieht über ihn hinweg und trägt die erloschenen Vulkane
mit; die Spur läuft darum vom Hotspot aus in Bewegungsrichtung der Platte, so weit, wie die Platte in TRACK_AGE_MA
zurücklegt, und endet an der Plattengrenze. Ältere Berge sind niedriger (abgekühlt und abgesunken). Dazu vereinzelte
Vulkanberge auf altem Tiefseeboden. Kein Berg reicht höher als TOP_M unter den Meeresspiegel: Land und Küste bleiben
gleich.
"""

import logging

import numpy as np
from scipy.spatial import cKDTree

import ebenen
import gesteinsraeume
import platten

log = logging.getLogger("meeresboden_berge")

KM = ebenen.PLANET_RADIUS_KM
SEED_ID = "meeresboden_berge"
TOP_M = 200.0                     # höchster Gipfel liegt so tief unter dem Meeresspiegel

# Hotspot-Spuren
MERGE_KM = 600.0                  # Hotspot-Punkte so nah beieinander sind ein Hotspot (Inseln einer Gruppe)
TRACK_AGE_MA = 50.0               # Spur reicht so weit, wie die Platte in dieser Zeit wandert (1 cm/Jahr = 10 km/Mio. J.)
TRACK_STEP_KM = 10.0
TRACK_SPACING_KM = (60.0, 140.0)  # Abstand der Berge entlang der Spur
TRACK_JITTER_KM = 25.0            # seitlicher Versatz
TRACK_HEIGHT_M = (3500.0, 1500.0) # Höhe über dem Boden am Hotspot und am Ende der Spur
TRACK_SIGMA_KM = (22.0, 32.0)     # Breite (Gauß) eines Bergs der Spur

# Vereinzelte Berge
SCATTER_PER_MKM2 = 4.0            # je Million km² altem Tiefseeboden
SCATTER_RIDGE_MIN_KM = 300.0      # nicht auf jungem Boden am Rücken
SCATTER_HEIGHT_M = (800.0, 2500.0)
SCATTER_SIGMA_KM = (8.0, 16.0)


def chord(km):
    return 2.0 * np.sin(km / KM / 2.0)


def chord_to_km(value):
    return 2.0 * KM * np.arcsin(np.clip(value / 2.0, 0.0, 1.0))


def hotspot_sources(water, rooms):
    """Hotspot-Inseln (Gesteinsraum HOTSPOT abseits des Festlands), nahe Inseln zusammengefasst: Liste von
    Einheitsvektoren (Inselmitten) je Hotspot."""
    land = water == 0
    labels, count = ebenen.label_wrapped(land)
    area = ebenen.cell_area_km2(*water.shape)
    sizes = np.bincount(labels.ravel(), weights=area.ravel(), minlength=count + 1)
    hotspot = land & (rooms == gesteinsraeume.TYPE_ID["HOTSPOT"]) & (sizes[labels] < gesteinsraeume.MAINLAND_MIN_KM2)
    lon, lat = np.meshgrid(ebenen.lon_of_cols(water.shape[1]), ebenen.lat_of_rows(water.shape[0]))
    vecs = platten.to_vec(lon, lat)
    points = []
    for label in np.unique(labels[hotspot]):
        cells = hotspot & (labels == label)
        center = (vecs[cells] * area[cells][:, None]).sum(axis=0)
        points.append(center / np.linalg.norm(center))
    island_count = len(points)
    chains, groups = gesteinsraeume.read_rules()          # auch Hotspots, deren Insel unter Eis liegt (ICE_SHEET)
    for entry in chains + groups:
        if entry["type"] != "HOTSPOT":
            continue
        for lon, lat in entry["points"]:
            vec = platten.to_vec(lon, lat)
            label = labels[platten.cell_of(vec)]
            if not (label and sizes[label] >= gesteinsraeume.MAINLAND_MIN_KM2):
                points.append(vec)
    clusters = []
    for vec in points:
        for cluster in clusters:
            if min(chord_to_km(np.linalg.norm(other - vec)) for other in cluster) <= MERGE_KM:
                cluster.append(vec)
                break
        else:
            clusters.append([vec])
    log.info("Hotspots: %d Inseln und %d Punkte aus %s → %d Hotspots (auf dem Festland ohne Spur durchs Meer)",
             island_count, len(points) - island_count, gesteinsraeume.SRC_RULES.name, len(clusters))
    return clusters


def velocity(rotations, number, vec):
    """Bewegung der Platte number am Punkt vec (Tangentialvektor, Länge in cm/Jahr)."""
    return np.cross(rotations[number - 1], vec)


def track(cluster, raster, rotations, rng):
    """Berge einer Spur: Liste (Mittelpunkt, Höhe, Breite). Beginnt am Punkt der Gruppe, der gegen die Bewegung am
    weitesten zurückliegt (dort sitzt der Hotspot heute)."""
    number = int(raster[platten.cell_of(cluster[0])])
    motion = velocity(rotations, number, cluster[0])
    speed = float(np.linalg.norm(motion))
    if speed < 1e-6:
        return [], 0.0
    start = min(cluster, key=lambda vec: float(np.dot(vec, motion / speed)))
    length = speed * 10.0 * TRACK_AGE_MA
    mounts, along, next_at, vec = [], 0.0, 0.0, start
    while along < length:
        if along >= next_at:
            age = along / length
            height = TRACK_HEIGHT_M[0] + (TRACK_HEIGHT_M[1] - TRACK_HEIGHT_M[0]) * age
            step = velocity(rotations, number, vec)
            side = np.cross(vec, step / np.linalg.norm(step))
            center = platten.offset(vec, side, float(rng.uniform(-TRACK_JITTER_KM, TRACK_JITTER_KM)))
            mounts.append((center / np.linalg.norm(center), height * float(rng.uniform(0.8, 1.1)),
                           float(rng.uniform(*TRACK_SIGMA_KM))))
            next_at += float(rng.uniform(*TRACK_SPACING_KM))
        direction = velocity(rotations, number, vec)
        vec = platten.offset(vec, direction / np.linalg.norm(direction), TRACK_STEP_KM)
        vec = vec / np.linalg.norm(vec)
        along += TRACK_STEP_KM
        if int(raster[platten.cell_of(vec)]) != number:
            break
    return mounts, along


def scattered(targets, area_km2, eligible, rng):
    """Vereinzelte Berge auf altem Tiefseeboden, flächengleich zufällig verteilt."""
    total = float(area_km2[eligible].sum())
    count = int(round(total / 1e6 * SCATTER_PER_MKM2))
    candidates = np.flatnonzero(eligible)
    if count == 0 or len(candidates) == 0:
        return []
    weights = area_km2[candidates] / area_km2[candidates].sum()
    chosen = rng.choice(candidates, size=count, replace=False, p=weights)
    log.info("Vereinzelte Berge: %d auf %.0f Mio. km² altem Tiefseeboden", count, total / 1e6)
    return [(targets[index], float(rng.uniform(*SCATTER_HEIGHT_M)), float(rng.uniform(*SCATTER_SIGMA_KM)))
            for index in chosen]


def mount_heights(targets, tree, mounts):
    """Höhe über dem Boden je Zielpunkt; überlappende Berge nehmen den höheren, nicht die Summe."""
    heights = np.zeros(len(targets), np.float32)
    for center, height, sigma in mounts:
        index = np.array(tree.query_ball_point(center, chord(3.0 * sigma)), int)
        if len(index) == 0:
            continue
        distance = chord_to_km(np.linalg.norm(targets[index] - center, axis=1))
        heights[index] = np.maximum(heights[index], height * np.exp(-(distance / sigma) ** 2))
    return heights


def raise_seafloor(depth, targets, area_km2, open_sea, ridge_km, trench, grids, raster, rotations):
    """Tiefe (m, positiv) mit Tiefseebergen; nur offenes Meer, kein Gipfel höher als TOP_M unter dem Meeresspiegel.
    grids: Gewässer und Gesteinsräume (Raster der Weltdaten)."""
    rng = ebenen.seeded_rng(SEED_ID)
    mounts = []
    for cluster in hotspot_sources(*grids):
        track_mounts, km = track(cluster, raster, rotations, rng)
        lon, lat = platten.to_lonlat(cluster[0])
        log.info("Hotspot-Spur bei %.0f° %.0f°: %.0f km, %d Berge", float(lon), float(lat), km, len(track_mounts))
        mounts.extend(track_mounts)
    eligible = (open_sea > 0.99) & (ridge_km >= SCATTER_RIDGE_MIN_KM) & (trench <= 0.0)
    mounts.extend(scattered(targets, area_km2, eligible, rng))
    heights = mount_heights(targets, cKDTree(targets), mounts) * open_sea
    result = np.minimum(depth, np.maximum(depth - heights, TOP_M))
    log.info("Tiefseeberge: %d Berge, %.2f %% der Ozeanpixel angehoben, flachster Gipfel %.0f m", len(mounts),
             float((heights > 50.0).mean() * 100.0), float(result[heights > 50.0].min()) if (heights > 50.0).any()
             else float("nan"))
    return result
