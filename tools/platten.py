"""Tektonische Platten (T-121): Plattenflächen, Bewegung und Art jeder Grenze aus lore/platten.yaml.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Meeresboden, Platten).
Quellen:
  lore/platten.yaml                Grenzlinien, je Platte ein Punkt darin und die Bewegung am Mittelpunkt
  data/world/inland_waters.bin     Land und Meer (Raster der Weltdaten): Kontinent- oder Ozeanseite einer Grenze
Ergebnis:
  lore/platten.png                 Karte: Platten, Bewegungspfeile, Grenzen farbig nach Art
  lore/platten_globus.png          dieselbe Karte als Globus (Nordpol, Südpol, vier Seitenansichten)
Das Werkzeug schreibt keine Binärdaten; tools/meeresboden_vorlage.py und der Meeresboden nutzen build().

Grenzarten (Annahmen, O - Vorschlag):
  RUECKEN       Platten driften auseinander (im Meer Ozeanrücken, an Land Grabenbruch)
  GRABEN        Platten laufen aufeinander zu, eine Seite ist Ozean: sie taucht ab, der Graben liegt auf ihrer Seite
  KOLLISION     Platten laufen aufeinander zu, beide Seiten Kontinent: Gebirge statt Graben
  VERSCHIEBUNG  Platten gleiten aneinander vorbei
  RUHIG         kaum Bewegung gegeneinander

Aufruf aus dem Projektordner:  python tools/platten.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time

import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage
from scipy.spatial import cKDTree

import ebenen
import seen

log = logging.getLogger("platten")

SRC_PLATES = ebenen.ROOT / "lore" / "platten.yaml"
OUT_IMAGE = ebenen.ROOT / "lore" / "platten.png"
OUT_GLOBE = ebenen.ROOT / "lore" / "platten_globus.png"
GRID_WIDTH, GRID_HEIGHT = ebenen.GRID_SIZE
CELL_KM = ebenen.KM_PER_DEG * 180.0 / GRID_HEIGHT

SAMPLE_KM = 5.0                 # Abstand der Punkte beim Zeichnen einer Grenze (deutlich unter einer Zelle)
CLASSIFY_STEP_KM = 50.0         # Abstand der Punkte, an denen die Grenzart bestimmt wird
SIDE_PROBE_KM = 60.0            # so weit neben der Linie wird nachgesehen, welche Platte dort liegt
CONTINENT_PROBE_KM = 600.0      # Land bis so weit auf einer Seite … (weit genug, dass ein schmaler Küstenstreifen
                                # vor einem Gebirge die Seite nicht zum Kontinent macht)
CONTINENT_SHARE = 0.5           # … ab diesem Anteil gilt die Seite als Kontinent
QUIET_CM_YEAR = 1.0             # Relativbewegung darunter: ruhige Grenze
SHEAR_RATIO = 1.0               # |Öffnen oder Schließen| < Verschieben · SHEAR_RATIO → Verschiebung (bis 45° schräg)
ARC_REACH_KM = 600.0            # aktiver Rand: obere Platte bis so weit hinter einem Graben (T-123, O - Vorschlag);
                                # Vulkanbögen weiter weg gelten als erloschen

KINDS = ["RUECKEN", "GRABEN", "KOLLISION", "VERSCHIEBUNG", "RUHIG"]
KIND_COLORS = {"RUECKEN": (240, 100, 40), "GRABEN": (170, 50, 200), "KOLLISION": (220, 30, 30),
               "VERSCHIEBUNG": (240, 240, 240), "RUHIG": (120, 200, 120)}
KIND_TEXT = {"RUECKEN": "Rücken (auseinander)", "GRABEN": "Graben (Zähne: taucht ab)",
             "KOLLISION": "Kollision", "VERSCHIEBUNG": "Verschiebung", "RUHIG": "ruhig"}
IMAGE_SCALE = 2


# --- Kugelgeometrie --------------------------------------------------------------------------------------------

def to_vec(lon, lat):
    lon, lat = np.radians(lon), np.radians(lat)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


def to_lonlat(vec):
    vec = vec / np.linalg.norm(vec, axis=-1, keepdims=True)
    return np.degrees(np.arctan2(vec[..., 1], vec[..., 0])), np.degrees(np.arcsin(np.clip(vec[..., 2], -1.0, 1.0)))


def east_north(vec):
    """Einheitsvektoren nach Osten und Norden an einem Punkt (nicht an den Polen)."""
    east = np.cross([0.0, 0.0, 1.0], vec)
    east = east / np.linalg.norm(east, axis=-1, keepdims=True)
    return east, np.cross(vec, east)


def slerp_path(points, step_km):
    """Punkte entlang der Großkreise zwischen den Stützpunkten im Abstand höchstens step_km, als Einheitsvektoren."""
    result = []
    for a, b in zip(points, points[1:]):
        va, vb = to_vec(*a), to_vec(*b)
        angle = float(np.arccos(np.clip(np.dot(va, vb), -1.0, 1.0)))
        count = max(1, int(np.ceil(angle * ebenen.PLANET_RADIUS_KM / step_km)))
        for t in np.arange(count) / count:
            if angle < 1e-9:
                result.append(va)
                continue
            result.append((np.sin((1 - t) * angle) * va + np.sin(t * angle) * vb) / np.sin(angle))
    result.append(to_vec(*points[-1]))
    return np.array(result)


def cell_of(vec):
    lon, lat = to_lonlat(vec)
    col = (((lon + 180.0) % 360.0) / 360.0 * GRID_WIDTH).astype(int) % GRID_WIDTH
    row = np.clip(((90.0 - lat) / 180.0 * GRID_HEIGHT).astype(int), 0, GRID_HEIGHT - 1)
    return row, col


def offset(vec, direction, km):
    """Punkt km weit von vec in Richtung direction (Tangentialvektor, Einheitslänge)."""
    angle = km / ebenen.PLANET_RADIUS_KM
    return np.cos(angle) * vec + np.sin(angle) * direction


# --- Daten -------------------------------------------------------------------------------------------------------

def read_plates():
    if not SRC_PLATES.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_PLATES}")
    data = yaml.safe_load(SRC_PLATES.read_text(encoding="utf-8")) or {}
    boundaries, plates = data.get("boundaries") or [], data.get("plates") or []
    for entry in boundaries:
        if len(entry.get("points") or []) < 2:
            raise ValueError(f"{SRC_PLATES.name}: Grenze {entry.get('id')!r} braucht mindestens zwei Punkte")
    for entry in plates:
        for key in ("id", "short", "seed", "azimuth_deg", "speed_cm_year"):
            if key not in entry:
                raise ValueError(f"{SRC_PLATES.name}: Platte {entry.get('id')!r} ohne {key}")
    ids = [entry["id"] for entry in boundaries + plates]
    if len(ids) != len(set(ids)):
        raise ValueError(f"{SRC_PLATES.name}: doppelte IDs")
    log.info("Platten geladen: %d Platten, %d Grenzlinien", len(plates), len(boundaries))
    return boundaries, plates


def touching(path):
    """Verdichtet den Pfad, bis aufeinanderfolgende Punkte in benachbarten Zellen liegen (Polnähe: Zellen sind dort
    sehr schmal, ein fester Abstand ließe Lücken, durch die zwei Platten zusammenliefen)."""
    for _ in range(30):
        rows, cols = cell_of(path)
        step_cols = np.abs((np.diff(cols) + GRID_WIDTH // 2) % GRID_WIDTH - GRID_WIDTH // 2)
        gaps = np.flatnonzero((np.abs(np.diff(rows)) > 1) | (step_cols > 1))
        if len(gaps) == 0:
            return path
        middle = path[gaps] + path[gaps + 1]
        path = np.insert(path, gaps + 1, middle / np.linalg.norm(middle, axis=1, keepdims=True), axis=0)
    raise ValueError("Grenzlinie lässt sich nicht lückenlos ins Raster legen")


def rasterize(boundaries):
    lines = np.zeros((GRID_HEIGHT, GRID_WIDTH), bool)
    for entry in boundaries:
        lines[cell_of(touching(slerp_path(entry["points"], SAMPLE_KM)))] = True
    return lines


def plate_raster(lines, plates):
    """Plattennummer (1 …) je Zelle; Grenzzellen bekommen die nächste Platte. Jede Fläche braucht genau einen Punkt."""
    labels, count = ebenen.label_wrapped(~lines)
    owner = np.zeros(count + 1, np.int32)
    for number, plate in enumerate(plates, start=1):
        row, col = cell_of(to_vec(*plate["seed"]))
        label = labels[row, col]
        if label == 0:
            raise ValueError(f"Platte {plate['id']}: Punkt liegt auf einer Grenzlinie")
        if owner[label]:
            raise ValueError(f"Platte {plate['id']}: Fläche gehört schon zu {plates[owner[label] - 1]['id']} "
                             f"(Grenze nicht geschlossen?)")
        owner[label] = number
    area = ebenen.cell_area_km2(GRID_HEIGHT, GRID_WIDTH)
    sizes = np.bincount(labels.ravel(), weights=area.ravel(), minlength=count + 1)
    orphans = [label for label in range(1, count + 1) if not owner[label] and sizes[label] > 5.0e4]
    if orphans:
        raise ValueError(f"{len(orphans)} Flächen ohne Platte (größte {sizes[orphans].max() / 1e6:.2f} Mio. km²)")
    raster = owner[labels]
    _, (rows, cols) = ndimage.distance_transform_edt(raster == 0, return_indices=True)
    return raster[rows, cols]


def plate_rotations(raster, plates):
    """Drehvektor je Platte (Länge = cm/Jahr am Plattenmittelpunkt bezogen auf den Einheitsradius) und Mittelpunkt."""
    lon, lat = np.meshgrid(ebenen.lon_of_cols(GRID_WIDTH), ebenen.lat_of_rows(GRID_HEIGHT))
    vecs = to_vec(lon, lat)
    area = ebenen.cell_area_km2(GRID_HEIGHT, GRID_WIDTH)
    rotations, centers = [], []
    for number, plate in enumerate(plates, start=1):
        mask = raster == number
        center = (vecs[mask] * area[mask][:, None]).sum(axis=0)
        center = center / np.linalg.norm(center)
        east, north = east_north(center)
        azimuth = np.radians(plate["azimuth_deg"])
        direction = np.sin(azimuth) * east + np.cos(azimuth) * north
        rotations.append(plate["speed_cm_year"] * np.cross(center, direction))
        centers.append(center)
        log.info("Platte %-18s %5.1f Mio. km², %s, %.1f cm/Jahr Richtung %d°", plate["id"],
                 float(area[mask].sum() / 1e6), "Mittelpunkt %.0f° %.0f°" % tuple(np.round(to_lonlat(center), 0)),
                 plate["speed_cm_year"], plate["azimuth_deg"])
    return np.array(rotations), np.array(centers)


def continent_share(land, vec, direction):
    """Landanteil auf einer Seite der Grenze: Punkte in 50 bis CONTINENT_PROBE_KM Abstand."""
    probes = [offset(vec, direction, km) for km in np.linspace(50.0, CONTINENT_PROBE_KM, 12)]
    return float(np.mean([land[cell_of(probe)] for probe in probes]))


def sinking_sides(marks):
    """Abtauchende Platte je Punkt: je zusammenhängendem Grabenlauf (gleiche Platten links und rechts) einmal für
    den ganzen Lauf, die Seite mit insgesamt weniger Land; so springt sie nicht an jeder Insel hin und her."""
    sinking = [0] * len(marks)
    start = 0
    while start < len(marks):
        kind, left, right, _, _ = marks[start]
        end = start + 1
        while end < len(marks) and marks[end][:3] == (kind, left, right):
            end += 1
        if kind == "GRABEN":
            side = left if sum(mark[3] for mark in marks[start:end]) < 0.0 else right
            sinking[start:end] = [side] * (end - start)
        start = end
    return sinking


def classify(boundaries, raster, rotations, land):
    """Grenzstücke gleicher Art: Liste von dict(id, kind, left, right, sinking, points [lon, lat], rate)."""
    pieces = []
    for entry in boundaries:
        path = slerp_path(entry["points"], CLASSIFY_STEP_KM)
        marks = []                                             # je Punkt: Art, links, rechts, Landüberhang links, Rate
        for index, vec in enumerate(path):
            ahead = path[min(index + 1, len(path) - 1)] - path[max(index - 1, 0)]
            tangent = ahead - np.dot(ahead, vec) * vec
            tangent = tangent / np.linalg.norm(tangent)
            normal = np.cross(vec, tangent)                    # zeigt nach links
            left = int(raster[cell_of(offset(vec, normal, SIDE_PROBE_KM))])
            right = int(raster[cell_of(offset(vec, -normal, SIDE_PROBE_KM))])
            excess, rate = 0.0, 0.0
            if left == right:
                kind = "RUHIG"
            else:
                relative = np.cross(rotations[right - 1] - rotations[left - 1], vec)   # rechts gegenüber links
                opening = -float(np.dot(relative, normal))     # > 0: rechte Platte entfernt sich
                shear = float(np.dot(relative, tangent))
                rate = float(np.hypot(opening, shear))
                if rate < QUIET_CM_YEAR:
                    kind = "RUHIG"
                elif abs(opening) < abs(shear) * SHEAR_RATIO:
                    kind = "VERSCHIEBUNG"
                elif opening > 0:
                    kind = "RUECKEN"
                else:
                    land_left = continent_share(land, vec, normal)
                    land_right = continent_share(land, vec, -normal)
                    kind = "KOLLISION" if min(land_left, land_right) >= CONTINENT_SHARE else "GRABEN"
                    excess = land_left - land_right
            marks.append((kind, left, right, excess, rate))
        sinking_of = sinking_sides(marks)
        current = None
        for index, vec in enumerate(path):
            kind, left, right, _, rate = marks[index]
            sinking = sinking_of[index]
            key = (kind, left, right, sinking)
            if current is None or current["key"] != key:
                if current is not None:
                    current["points"].append(to_lonlat(vec))
                current = {"id": entry["id"], "key": key, "kind": kind, "left": left, "right": right,
                           "sinking": sinking, "points": [], "rates": []}
                pieces.append(current)
            current["points"].append(to_lonlat(vec))
            current["rates"].append(rate)
    for piece in pieces:
        piece["rate"] = float(np.mean(piece["rates"]))
        del piece["key"], piece["rates"]
    lengths = {kind: 0.0 for kind in KINDS}
    for piece in pieces:
        lengths[piece["kind"]] += (len(piece["points"]) - 1) * CLASSIFY_STEP_KM
    log.info("Grenzen: %s", ", ".join(f"{kind} {km:.0f} km" for kind, km in lengths.items()))
    return pieces


def build():
    """Plattenraster (Nummer je Zelle, 1 = erste Platte der Datei), Platten, Drehvektoren, Mittelpunkte, Grenzstücke."""
    boundaries, plates = read_plates()
    raster = plate_raster(rasterize(boundaries), plates)
    rotations, centers = plate_rotations(raster, plates)
    water = ebenen.read_raster(seen.OUT_NAME, seen.MAGIC)
    pieces = classify(boundaries, raster, rotations, water == 0)
    return raster, plates, rotations, centers, pieces


def overriding_near_trench(raster, pieces, reach_km=ARC_REACH_KM):
    """Zellen des Weltdatenrasters auf der oberen Platte eines Grabens, höchstens reach_km von ihm entfernt (T-123).

    Nur hier sind Vulkanbögen (Gesteinsräume KUESTENBOGEN, INSELBOGEN) aktiv. Zählt nur ein Graben, unter den die
    Nachbarplatte abtaucht: Ein Bogen auf der abtauchenden Seite liegt nicht über der Abtauchzone.
    """
    lon, lat = np.meshgrid(ebenen.lon_of_cols(GRID_WIDTH), ebenen.lat_of_rows(GRID_HEIGHT))
    vecs = to_vec(lon, lat)
    bound = 2.0 * np.sin(reach_km / ebenen.PLANET_RADIUS_KM / 2.0)
    result = np.zeros(raster.shape, bool)
    for number in np.unique(raster):
        paths = [slerp_path(piece["points"], SAMPLE_KM) for piece in pieces
                 if piece["kind"] == "GRABEN" and number in (piece["left"], piece["right"])
                 and piece["sinking"] != number]
        if not paths:
            continue
        mask = raster == number
        chord, _ = cKDTree(np.concatenate(paths)).query(vecs[mask], distance_upper_bound=bound)
        result[mask] = np.isfinite(chord)
    return result


def active_arcs(arcs):
    """Bogenzellen (bool-Raster der Weltdaten), deren zusammenhängender Bogen den aktiven Rand berührt.

    Ein Bogen ist ganz aktiv oder ganz erloschen; seine Zellen reichen weit ins Land, der Abstand einzelner Zellen zur
    Skizzenlinie des Grabens sagt darum wenig.
    """
    raster, _, _, _, pieces = build()
    margin = overriding_near_trench(raster, pieces)
    labels, count = ebenen.label_wrapped(arcs)
    hit = np.zeros(count + 1, bool)
    hit[np.unique(labels[arcs & margin])] = True
    hit[0] = False
    active = hit[labels]
    log.info("Vulkanbögen: %d Zellen, davon aktiv %d (%d von %d zusammenhängenden Bögen, Rand bis %.0f km hinter "
             "einem Graben)", int(arcs.sum()), int(active.sum()), int(hit.sum()), count, ARC_REACH_KM)
    return active


# --- Bilder ------------------------------------------------------------------------------------------------------

def xy(lon, lat):
    return (((lon + 180.0) % 360.0) / 360.0 * GRID_WIDTH * IMAGE_SCALE, (90.0 - lat) / 180.0 * GRID_HEIGHT * IMAGE_SCALE)


def draw_path(draw, points, color, width):
    coords = [xy(lon, lat) for lon, lat in points]
    for a, b in zip(coords, coords[1:]):
        if abs(a[0] - b[0]) < GRID_WIDTH * IMAGE_SCALE / 2:
            draw.line([a, b], fill=color, width=width)


def draw_teeth(draw, piece, raster):
    """Kleine Dreiecke auf der Seite der abtauchenden Platte."""
    points = piece["points"]
    for (lon0, lat0), (lon1, lat1) in list(zip(points, points[1:]))[::3]:
        vec = to_vec(lon0, lat0)
        tangent = to_vec(lon1, lat1) - vec
        if np.linalg.norm(tangent) < 1e-9:
            continue
        tangent = tangent / np.linalg.norm(tangent)
        normal = np.cross(vec, tangent)
        side = normal if int(raster[cell_of(offset(vec, normal, SIDE_PROBE_KM))]) == piece["sinking"] else -normal
        tip = xy(*to_lonlat(offset(vec, side, 90.0)))
        base_a, base_b = xy(*to_lonlat(offset(vec, tangent, 25.0))), xy(*to_lonlat(offset(vec, -tangent, 25.0)))
        if max(abs(tip[0] - base_a[0]), abs(tip[0] - base_b[0])) < GRID_WIDTH * IMAGE_SCALE / 2:
            draw.polygon([base_a, tip, base_b], fill=KIND_COLORS["GRABEN"])


def draw_arrow(draw, center, rotation, font, name):
    east, north = east_north(center)
    velocity = np.cross(rotation, center)
    speed = float(np.linalg.norm(velocity))
    lon, lat = to_lonlat(center)
    start = np.array(xy(lon, lat))
    if speed > 1e-6:
        direction = np.array([np.dot(velocity, east), -np.dot(velocity, north)]) / speed
        end = start + direction * (30.0 + 22.0 * speed)
        draw.line([tuple(start), tuple(end)], fill=(255, 255, 255), width=6)
        side = np.array([-direction[1], direction[0]])
        head = [tuple(end + direction * 18), tuple(end + side * 12), tuple(end - side * 12)]
        draw.polygon(head, fill=(255, 255, 255))
    draw.text((start[0] - 40, start[1] + 12), name, fill=(255, 255, 255), font=font, stroke_width=4,
              stroke_fill=(0, 0, 0))


def render_map(raster, plates, rotations, centers, pieces):
    water = ebenen.read_raster(seen.OUT_NAME, seen.MAGIC)
    rng = ebenen.seeded_rng("platten")
    palette = rng.integers(60, 200, (len(plates) + 1, 3)).astype(np.float32)
    image = palette[raster]
    image = np.where((water == 0)[..., None], image * 0.45 + 120.0, image * 0.55)
    big = Image.fromarray(image.astype(np.uint8)).resize((GRID_WIDTH * IMAGE_SCALE, GRID_HEIGHT * IMAGE_SCALE),
                                                          Image.NEAREST)
    draw = ImageDraw.Draw(big)
    font = ImageFont.truetype(ebenen.LEGEND_FONT, 30)
    for piece in pieces:
        draw_path(draw, piece["points"], KIND_COLORS[piece["kind"]], 7)
    for piece in pieces:
        if piece["kind"] == "GRABEN":
            draw_teeth(draw, piece, raster)
    for number, (plate, rotation, center) in enumerate(zip(plates, rotations, centers), start=1):
        draw_arrow(draw, center, rotation, font, f"P{number}")
    entries = [(KIND_COLORS[kind], KIND_TEXT[kind]) for kind in KINDS]
    entries += [((255, 255, 255), "Pfeil: Bewegung")]
    entries += [(palette[number], f"P{number} {plate['short']}") for number, plate in enumerate(plates, start=1)]
    ebenen.with_legend(np.array(big), "Platten – Vorschlag", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)
    return np.array(big)


def orthographic(base, lat0, lon0, size):
    ys, xs = np.mgrid[0:size, 0:size]
    x = (xs - size / 2) / (size / 2)
    y = -(ys - size / 2) / (size / 2)
    rho = np.hypot(x, y)
    inside = rho <= 1.0
    c = np.arcsin(np.clip(rho, 0.0, 1.0))
    phi0, lam0 = np.radians(lat0), np.radians(lon0)
    with np.errstate(invalid="ignore", divide="ignore"):
        lat = np.arcsin(np.cos(c) * np.sin(phi0) + np.where(rho > 0, y * np.sin(c) * np.cos(phi0) / rho, 0.0))
        lon = lam0 + np.arctan2(x * np.sin(c), rho * np.cos(c) * np.cos(phi0) - y * np.sin(c) * np.sin(phi0))
    height, width = base.shape[:2]
    row = np.clip(((90.0 - np.degrees(lat)) / 180.0 * height).astype(int), 0, height - 1)
    col = (((np.degrees(lon) + 180.0) % 360.0) / 360.0 * width).astype(int) % width
    return Image.fromarray(np.where(inside[..., None], base[row, col], 20).astype(np.uint8))


def render_globe(base):
    views = [("Nordpol", 90, 0), ("Südpol", -90, 0), ("Blick auf 120° W", 0, -120),
             ("Blick auf 0°", 0, 0), ("Blick auf 120° O", 0, 120), ("Blick auf 60° W", 0, -60)]
    size = 800
    sheet = Image.new("RGB", (3 * size, 2 * (size + 50)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(ebenen.LEGEND_FONT, 30)
    for index, (name, lat, lon) in enumerate(views):
        x0, y0 = (index % 3) * size, (index // 3) * (size + 50)
        sheet.paste(orthographic(base, lat, lon, size), (x0, y0 + 50))
        draw.text((x0 + 12, y0 + 8), name, fill=(240, 240, 240), font=font)
    sheet.save(OUT_GLOBE)
    log.info("Bild geschrieben: %s", OUT_GLOBE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Platten")
    try:
        raster, plates, rotations, centers, pieces = build()
        render_globe(render_map(raster, plates, rotations, centers, pieces))
    except Exception:
        log.exception("Platten konnten nicht ausgewertet werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
