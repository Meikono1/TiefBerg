"""Vorgegebene Flussläufe im Relief (T-113): Quellsee als Hochbecken, Lauf als Tal mit stetigem Gefälle.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Relief aus der Absichtskarte, Flussvorgaben).
Quelle der Läufe: lore/flussvorgaben.yaml (dieselben Vorgaben wie tools/fluesse.py).
Beginnt ein Lauf in einem Binnengewässer, liegt dieses in der Heightmap sonst auf Meereshöhe und könnte nicht abfließen.
Es wird deshalb zu einer Senke im Land mit Seespiegel über dem Meer; ein Rand umschließt sie, nur der Lauf ist offen.
"""

import logging

import numpy as np
import yaml
from PIL import Image
from scipy import ndimage

import ebenen
import relief_werkzeuge as rw

log = logging.getLogger("relief_fluesse")

SRC_COURSES = ebenen.ROOT / "lore" / "flussvorgaben.yaml"

# Annahmen (O - Vorschlag, Abschnitt 4 Flussvorgaben)
LAKE_LEVEL_M = 350.0          # Seespiegel eines angehobenen Quellsees
LAKE_RIM_M = 80.0             # Rand über dem Seespiegel …
LAKE_RIM_KM = 60.0            # … erreicht nach dieser Strecke vom Ufer …
LAKE_UPLAND_KM = 300.0        # … danach fällt das Hochland über diese Strecke auf das alte Gelände ab
OUTLET_DROP_M = 5.0           # Talboden am Abfluss so viel unter dem Seespiegel (der See läuft dort über)
VALLEY_HALF_PX = 2.0          # Talboden: halbe Breite (Arbeitsraster, rund 20 km) …
VALLEY_SHOULDER_PX = 4.0      # … und die Hänge bis zum alten Gelände
SOURCE_REACH_PX = 4           # ein Lauf beginnt am See, wenn sein erster Landpunkt so nah am Ufer liegt


def read_courses():
    if not SRC_COURSES.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_COURSES}")
    data = yaml.safe_load(SRC_COURSES.read_text(encoding="utf-8")) or {}
    courses = [(entry["id"], [tuple(point) for point in entry["points"]]) for entry in data.get("courses", [])]
    log.info("Flussvorgaben: %d Läufe", len(courses))
    return courses


def to_pixel(lon, lat, width, height):
    return (90.0 - lat) / 180.0 * height, (lon + 180.0) / 360.0 * width


def course_cells(points, width, height):
    """Zellen entlang der Polylinie in Laufrichtung, ohne Wiederholung (Ost-West umlaufend)."""
    cells = []
    for (lon0, lat0), (lon1, lat1) in zip(points, points[1:]):
        y0, x0 = to_pixel(lon0, lat0, width, height)
        y1, x1 = to_pixel(lon1, lat1, width, height)
        steps = int(np.ceil(max(abs(x1 - x0), abs(y1 - y0)) * 2)) + 1
        for t in np.linspace(0.0, 1.0, steps):
            cell = (int(np.clip(y0 + (y1 - y0) * t, 0, height - 1)), int(x0 + (x1 - x0) * t) % width)
            if not cells or cells[-1] != cell:
                cells.append(cell)
    return cells


def source_lakes(courses, land_full):
    """Binnengewässer (volle Auflösung), in denen ein Lauf beginnt; der Ozean zählt nie."""
    rows, cols = land_full.shape
    labels, count = ndimage.label(~land_full)
    sizes = np.bincount(labels.ravel())
    sizes[0] = 0
    ocean = int(np.argmax(sizes))
    lakes = np.zeros(land_full.shape, bool)
    for course_id, points in courses:
        y, x = to_pixel(*points[0], cols, rows)
        window = labels[max(int(y) - 8, 0):int(y) + 9, max(int(x) - 8, 0):int(x) + 9]
        found = [label for label in np.unique(window) if label not in (0, ocean)]
        if not found:
            log.info("Lauf %s beginnt nicht an einem Binnengewässer, kein See angehoben", course_id)
            continue
        lake = max(found, key=lambda label: sizes[label])
        lakes |= labels == lake
        log.info("Lauf %s: Quellsee mit %d Pixeln wird auf %.0f m angehoben", course_id, int(sizes[lake]), LAKE_LEVEL_M)
    return lakes


def downsample(mask, width, height):
    rows, cols = mask.shape
    factor_y, factor_x = rows // height, cols // width
    return mask.reshape(height, factor_y, width, factor_x).mean(axis=(1, 3)) >= 0.5


def apply(height, land, lakes, lake_depth, courses, cell_km):
    """Hebt die Quellseen an (Hochland mit Rand) und schneidet die Läufe als Täler ein. Arbeitsraster.

    height: Landhöhe (m), land: Land ohne Seen, lakes: angehobene Seen, lake_depth: Wassertiefe der Seen (m, positiv).
    Ergebnis: neue Höhe (Seezellen tragen den Seeboden, Seespiegel minus Tiefe) und die Maske der Talböden.
    """
    rows, cols = height.shape
    result = height.copy()
    if lakes.any():
        shore_km = ndimage.distance_transform_edt(~lakes) * cell_km
        rim = LAKE_LEVEL_M + LAKE_RIM_M * rw.smoothstep(shore_km / LAKE_RIM_KM)
        upland = rim * (1.0 - rw.smoothstep((shore_km - LAKE_RIM_KM) / LAKE_UPLAND_KM))
        result = np.where(land, np.maximum(result, upland), result)
        result = np.where(lakes, np.maximum(LAKE_LEVEL_M - lake_depth, 1.0), result)
    valleys = np.zeros(height.shape, bool)
    for course_id, points in courses:
        result, valley = carve_course(result, land, lakes, course_cells(points, cols, rows), course_id, cell_km)
        valleys |= valley
    return result.astype(np.float32), valleys


def carve_course(height, land, lakes, cells, course_id, cell_km):
    """Talboden mit gleichmäßigem Gefälle vom Ausgangsniveau bis zur ersten Meereszelle; Hänge laufen ins Gelände aus."""
    path = [cell for cell in cells if not lakes[cell]]
    end = next((i for i, cell in enumerate(path) if not land[cell]), None)
    if not path or end is None or end == 0:
        log.warning("Lauf %s: kein Landstück zwischen Quelle und Meer, nichts eingeschnitten", course_id)
        return height, np.zeros(height.shape, bool)
    path = path[:end]
    row, col = path[0]
    near = lakes[max(row - SOURCE_REACH_PX, 0):row + SOURCE_REACH_PX + 1,
                 max(col - SOURCE_REACH_PX, 0):col + SOURCE_REACH_PX + 1]
    starts_at_lake = bool(near.any())
    top = LAKE_LEVEL_M - OUTLET_DROP_M if starts_at_lake else float(height[path[0]])
    length = np.concatenate([[0.0], np.cumsum([np.hypot(a[0] - b[0], a[1] - b[1]) for a, b in zip(path, path[1:])])])
    before = np.array([height[cell] for cell in path])
    # Wasser fließt nur bergab: Talboden fällt gleichmäßig und nie über eine schon tiefere Stelle davor.
    floor_along = np.minimum.accumulate(np.minimum(top * (1.0 - length / max(length[-1] + 1.0, 1.0)), before))
    mask = np.zeros(height.shape, bool)
    floor_at = np.zeros(height.shape, np.float32)
    for (row, col), value in zip(path, floor_along):
        mask[row, col] = True
        floor_at[row, col] = value
    distance, (near_y, near_x) = ndimage.distance_transform_edt(~mask, return_indices=True)
    floor = floor_at[near_y, near_x]
    blend = rw.smoothstep((distance - VALLEY_HALF_PX) / VALLEY_SHOULDER_PX)
    carved = np.where(height > floor, floor + (height - floor) * blend, height)
    result = np.where(land & ~lakes, carved, height)
    log.info("Lauf %s: %.0f km Land, Talboden %.0f → 0 m, eingeschnitten bis %.0f m (höchste Stelle vorher %.0f m)",
             course_id, length[-1] * cell_km, top, float((before - floor_along).max()), float(before.max()))
    return result, distance <= VALLEY_HALF_PX + 1.0


def lake_depth_m(raw, width, height, sea_level, m_per_unit):
    """Wassertiefe der Gewässer aus der Heightmap Version 6 (m, positiv), aufs Arbeitsraster gemittelt."""
    meters = (raw.astype(np.float32) / 65535.0 - sea_level) * m_per_unit
    depth = np.maximum(-meters, 0.0)
    return np.array(Image.fromarray(depth, mode="F").resize((width, height), Image.BOX))
