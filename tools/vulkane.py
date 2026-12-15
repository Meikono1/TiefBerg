"""Vulkane als einzelne Punkte (T-125): Lage, Höhe, Art und Zustand aus Platten, Gesteinsräumen und Hotspot-Spuren.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Vulkane), Design-Referenz Abschnitt 4.
Quellen:
  lore/Version 11 HM.png           Heightmap (ebenen.HEIGHTMAP): Gipfel und ihre Höhe
  data/world/inland_waters.bin         Land und Meer, Inseln und Festland
  data/world/rock_provinces.bin    Küsten- und Inselbögen, Hotspot-Land, Grabenbruch (tools/gesteinsraeume.py)
  lore/platten.yaml                Gräben, aktive Bögen, Plattenbewegung unter den Hotspots (tools/platten.py)
  lore/gesteinsraeume.yaml         Hotspot-Punkte, auch unter Eis (tools/meeresboden_berge.py hotspot_sources)
  lore/vulkanvorgaben.yaml         von Hand ergänzt, geändert, verschoben, gestrichen und benannt
Ergebnis:
  data/world/volcanoes.yaml          je Vulkan id, Herkunft, Art, Zustand, Lage und Höhe
  lore/vulkane.png                 Karte der Vulkane über dem Atlas
Dazu near_factor: Nähe zu den Vulkanen als Bedingung near_volcanoes für gestein.py, lagerstaetten.py, boeden.py (T-124).

Regeln (vom Entwickler bestätigt 2026-12-06, Zahlen O - Vorschlag), in dieser Reihenfolge; jeder Vulkan hält zu allen
vorher gesetzten den Mindestabstand seiner Regel:
  CONTINENTAL_ARC      aktive Bögen (platten.active_arcs): höchste Gipfel ab 1200 m bis 450 km hinter dem Graben, 150 km
  HOTSPOT              je Insel einer Hotspot-Gruppe der höchste Punkt; Anfang der Spur aktiv, nächste ruhend, ältere erloschen
  CONTINENTAL_HOTSPOT  Gesteinsraum HOTSPOT auf dem Festland: bis 8 Gipfel ab 1000 m, 200 km
  RIFT                 Gesteinsraum RIFT: bis 6 Gipfel ab 600 m, 250 km
  EXTINCT_ARC          erloschene Bögen: höchste Punkte ab 50 m, 280 km
Zustand an Bögen, Festland-Hotspot und Graben: der höhere Anteil ACTIVE_SHARE der Gipfel je zusammenhängendem Gebiet ist
aktiv (junge Kegel stehen höher), die übrigen ruhen. Art: Bogen → Schichtvulkan, Hotspot und Graben → Schildvulkan,
erloschener Bogen → Caldera auf großem Land, sonst Schichtvulkan.

Aufruf aus dem Projektordner:  python tools/vulkane.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time

import numpy as np
import yaml
from PIL import Image, ImageDraw

import ebenen
import gesteinsraeume
import meeresboden_berge as berge
import platten
import seen

log = logging.getLogger("vulkane")

SRC_RULES = ebenen.ROOT / "lore" / "vulkanvorgaben.yaml"
SRC_ATLAS = ebenen.ROOT / "lore" / "atlas.png"
SRC_MATERIALS = ebenen.ROOT / "data" / "nature" / "materials.yaml"
OUT_TABLE = ebenen.WORLD_DIR / "volcanoes.yaml"
OUT_IMAGE = ebenen.ROOT / "lore" / "vulkane.png"

ORIGINS = ["CONTINENTAL_ARC", "HOTSPOT", "CONTINENTAL_HOTSPOT", "RIFT", "EXTINCT_ARC"]
STATES = ["ACTIVE", "DORMANT", "EXTINCT"]
KINDS = ["STRATOVOLCANO", "SHIELD_VOLCANO", "CALDERA"]

ARC_REACH_KM = 450.0              # Küstenbogen: Gipfel bis so weit hinter dem Graben (obere Platte)
ARC_MIN_M, ARC_SPACING_KM = 1200.0, 150.0
LAND_HOTSPOT_MIN_M, LAND_HOTSPOT_SPACING_KM, LAND_HOTSPOT_LIMIT = 1000.0, 200.0, 8
RIFT_MIN_M, RIFT_SPACING_KM, RIFT_LIMIT = 600.0, 250.0, 6
EXTINCT_MIN_M, EXTINCT_SPACING_KM = 50.0, 280.0
ACTIVE_SHARE = 0.45               # höchster Anteil der Gipfel eines Gebiets ist aktiv
CALDERA_LAND_KM2 = 50000.0        # erloschener Bogen auf Land ab dieser Größe → Caldera (abgetragen, eingebrochen)
MATCH_KM = 100.0                  # Vorgaben: at trifft den berechneten Vulkan bis zu diesem Abstand

COLORS = {"ACTIVE": (230, 30, 30), "DORMANT": (250, 160, 20), "EXTINCT": (70, 70, 70)}
IMAGE_SCALE = 1.5                 # Bild in 1,5-facher Rastergröße (3240 × 1620)
MARK_PX = 7


# --- Geometrie ---------------------------------------------------------------------------------------------------

def km_between(points, vec):
    return berge.chord_to_km(np.linalg.norm(np.asarray(points) - vec, axis=-1))


class Grids:
    """Raster der Weltdaten und die Heightmap in voller Auflösung für die Gipfel."""

    def __init__(self):
        self.water = ebenen.read_raster(seen.OUT_NAME, seen.MAGIC)
        self.rooms = ebenen.read_raster(gesteinsraeume.OUT_RASTER.name, gesteinsraeume.MAGIC)
        self.height, self.width = self.water.shape
        self.land = self.water == 0
        self.meters = ebenen.read_heightmap()
        self.elevation = ebenen.to_grid(ebenen.surface_m(self.meters), self.width, self.height)
        lon, lat = np.meshgrid(ebenen.lon_of_cols(self.width), ebenen.lat_of_rows(self.height))
        self.vecs = platten.to_vec(lon, lat)
        self.labels, count = ebenen.label_wrapped(self.land)
        area = ebenen.cell_area_km2(self.height, self.width)
        self.sizes = np.bincount(self.labels.ravel(), weights=area.ravel(), minlength=count + 1)
        self.mainland = self.sizes >= gesteinsraeume.MAINLAND_MIN_KM2
        self.mainland[0] = False

    def summit(self, row, col):
        """Höchster Pixel der Heightmap in der Zelle: Länge, Breite, Höhe in m."""
        full_h, full_w = self.meters.shape
        r0, r1 = row * full_h // self.height, max((row + 1) * full_h // self.height, row * full_h // self.height + 1)
        c0, c1 = col * full_w // self.width, max((col + 1) * full_w // self.width, col * full_w // self.width + 1)
        block = self.meters[r0:r1, c0:c1]
        dr, dc = np.unravel_index(int(np.argmax(block)), block.shape)
        lon = (c0 + dc + 0.5) / full_w * 360.0 - 180.0
        lat = 90.0 - (r0 + dr + 0.5) / full_h * 180.0
        return round(float(lon), 2), round(float(lat), 2), int(round(float(block[dr, dc])))

    def cell(self, lon, lat):
        return platten.cell_of(platten.to_vec(lon, lat))


# --- Regeln ------------------------------------------------------------------------------------------------------

def pick_peaks(grids, cells, min_m, spacing_km, taken, limit=None):
    """Höchste Zellen zuerst, jede mit Mindestabstand zu allen bisher gesetzten Vulkanen (taken wird ergänzt)."""
    rows, cols = np.nonzero(cells & (grids.elevation >= min_m))
    result = []
    for index in np.argsort(-grids.elevation[rows, cols], kind="stable"):
        vec = grids.vecs[rows[index], cols[index]]
        if taken and km_between(taken, vec).min() < spacing_km:
            continue
        taken.append(vec)
        result.append((int(rows[index]), int(cols[index])))
        if limit and len(result) >= limit:
            break
    return result


def states_by_height(grids, picks, areas):
    """Je zusammenhängendem Gebiet (areas: Label-Raster) ist der höhere Anteil ACTIVE_SHARE aktiv, der Rest ruht."""
    states = {}
    groups = {}
    for row, col in picks:
        groups.setdefault(int(areas[row, col]), []).append((row, col))
    for members in groups.values():
        members.sort(key=lambda rc: -grids.elevation[rc])
        active = max(1, int(round(len(members) * ACTIVE_SHARE)))
        for rank, rc in enumerate(members):
            states[rc] = "ACTIVE" if rank < active else "DORMANT"
    return states


def volcano(grids, row, col, origin, state, kind):
    lon, lat, height_m = grids.summit(row, col)
    return {"origin": origin, "kind": kind, "state": state, "lon": lon, "lat": lat, "height_m": height_m}


def coastal_arcs(grids, raster, pieces, taken):
    arcs = np.isin(grids.rooms, [gesteinsraeume.TYPE_ID["CONTINENTAL_ARC"], gesteinsraeume.TYPE_ID["ISLAND_ARC"]])
    active = platten.active_arcs(arcs)
    front = grids.land & active & platten.overriding_near_trench(raster, pieces, ARC_REACH_KM)
    picks = pick_peaks(grids, front, ARC_MIN_M, ARC_SPACING_KM, taken)
    states = states_by_height(grids, picks, ebenen.label_wrapped(active)[0])
    return [volcano(grids, r, c, "CONTINENTAL_ARC", states[(r, c)], "STRATOVOLCANO") for r, c in picks], arcs & ~active


def ocean_hotspots(grids, raster, rotations, taken):
    """Je Insel einer Hotspot-Gruppe der höchste Punkt; Reihenfolge gegen die Plattenbewegung bestimmt das Alter."""
    result = []
    for cluster in berge.hotspot_sources(grids.water, grids.rooms):
        number = int(raster[platten.cell_of(cluster[0])])
        motion = berge.velocity(rotations, number, cluster[0])
        motion = motion / np.linalg.norm(motion)
        islands = sorted({int(grids.labels[platten.cell_of(vec)]) for vec in cluster} - {0})
        ranked = []
        for label in islands:
            cells = grids.labels == label
            row, col = np.unravel_index(int(np.argmax(np.where(cells, grids.elevation, -1.0))), cells.shape)
            ranked.append((float(np.dot(grids.vecs[row, col], motion)), int(row), int(col)))
        ranked.sort()
        for age, (_, row, col) in enumerate(ranked):
            state = "ACTIVE" if age == 0 else "DORMANT" if age == 1 else "EXTINCT"
            result.append(volcano(grids, row, col, "HOTSPOT", state, "SHIELD_VOLCANO"))
            taken.append(grids.vecs[row, col])
    return result


def land_rule(grids, cells, origin, kind, min_m, spacing_km, limit, taken):
    picks = pick_peaks(grids, cells, min_m, spacing_km, taken, limit)
    states = states_by_height(grids, picks, ebenen.label_wrapped(cells)[0])
    return [volcano(grids, r, c, origin, states[(r, c)], kind) for r, c in picks]


def extinct_arcs(grids, extinct, taken):
    result = []
    for row, col in pick_peaks(grids, grids.land & extinct, EXTINCT_MIN_M, EXTINCT_SPACING_KM, taken):
        big = grids.sizes[grids.labels[row, col]] >= CALDERA_LAND_KM2
        result.append(volcano(grids, row, col, "EXTINCT_ARC", "EXTINCT", "CALDERA" if big else "STRATOVOLCANO"))
    return result


def computed(grids):
    raster, _, rotations, _, pieces = platten.build()
    taken = []
    arcs, extinct = coastal_arcs(grids, raster, pieces, taken)
    hotspots = ocean_hotspots(grids, raster, rotations, taken)
    tid = gesteinsraeume.TYPE_ID
    land_hotspot = grids.land & (grids.rooms == tid["HOTSPOT"]) & grids.mainland[grids.labels]
    on_land = land_rule(grids, land_hotspot, "CONTINENTAL_HOTSPOT", "SHIELD_VOLCANO", LAND_HOTSPOT_MIN_M,
                        LAND_HOTSPOT_SPACING_KM, LAND_HOTSPOT_LIMIT, taken)
    rift = land_rule(grids, grids.land & (grids.rooms == tid["RIFT"]), "RIFT", "SHIELD_VOLCANO", RIFT_MIN_M,
                     RIFT_SPACING_KM, RIFT_LIMIT, taken)
    return arcs + hotspots + on_land + rift + extinct_arcs(grids, extinct, taken)


# --- Vorgaben ----------------------------------------------------------------------------------------------------

def check_values(entry, where, material_ids):
    for key, allowed in (("origin", ORIGINS), ("state", STATES), ("kind", KINDS)):
        if key in entry and entry[key] not in allowed:
            raise ValueError(f"{SRC_RULES.name}: {where}: {key} {entry[key]!r} ist nicht {allowed}")
    for material_id in entry.get("sites") or []:
        if material_id not in material_ids:
            raise ValueError(f"{SRC_RULES.name}: {where}: sites: {material_id!r} fehlt in {SRC_MATERIALS.name}")


def read_material_ids():
    if not SRC_MATERIALS.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_MATERIALS}")
    return {m["id"] for m in (yaml.safe_load(SRC_MATERIALS.read_text(encoding="utf-8")) or {}).get("materials") or []}


def check_point(point, where):
    if len(point) != 2 or not (-180.0 <= point[0] <= 180.0 and -90.0 <= point[1] <= 90.0):
        raise ValueError(f"{SRC_RULES.name}: {where}: Punkt {point!r} liegt nicht auf der Karte")


def matched(volcanoes, point, where):
    check_point(point, where)
    vec = platten.to_vec(*point)
    distances = [float(km_between(platten.to_vec(v["lon"], v["lat"]), vec)) for v in volcanoes]
    index = int(np.argmin(distances))
    if distances[index] > MATCH_KM:
        raise ValueError(f"{SRC_RULES.name}: {where}: kein Vulkan bis {MATCH_KM:.0f} km um {point!r} "
                         f"(nächster {distances[index]:.0f} km)")
    return index


def apply_rules(grids, volcanoes):
    if not SRC_RULES.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_RULES}")
    data = yaml.safe_load(SRC_RULES.read_text(encoding="utf-8")) or {}
    material_ids = read_material_ids()
    removed = set()
    for number, entry in enumerate(data.get("remove") or [], start=1):
        removed.add(matched(volcanoes, entry["at"], f"remove {number}"))
    for number, entry in enumerate(data.get("change") or [], start=1):
        where = f"change {number}"
        check_values(entry, where, material_ids)
        target = volcanoes[matched(volcanoes, entry["at"], where)]
        if "move_to" in entry:
            check_point(entry["move_to"], where)
            row, col = grids.cell(*entry["move_to"])
            target.update(volcano(grids, row, col, target["origin"], target["state"], target["kind"]))
        for key in ("state", "kind", "name_key", "sites"):
            if key in entry:
                target[key] = entry[key]
    result = [v for index, v in enumerate(volcanoes) if index not in removed]
    for number, entry in enumerate(data.get("add") or [], start=1):
        where = f"add {entry.get('id', number)}"
        for key in ("id", "point", "origin", "state", "kind"):
            if key not in entry:
                raise ValueError(f"{SRC_RULES.name}: {where}: {key} fehlt")
        check_values(entry, where, material_ids)
        check_point(entry["point"], where)
        row, col = grids.cell(*entry["point"])
        added = volcano(grids, row, col, entry["origin"], entry["state"], entry["kind"])
        added["id"] = entry["id"]
        for key in ("name_key", "sites"):
            if key in entry:
                added[key] = entry[key]
        result.append(added)
    log.info("Vorgaben: %d gestrichen, %d geändert, %d ergänzt", len(removed), len(data.get("change") or []),
             len(data.get("add") or []))
    return result


# --- Ausgabe -----------------------------------------------------------------------------------------------------

def assign_ids(volcanoes):
    """Feste ID aus Herkunft und Lage (ändert sich nur, wenn der Vulkan wandert); Vorgaben behalten ihre eigene."""
    for v in volcanoes:
        v.setdefault("id", f"{v['origin'].lower()}_{v['lon']:+07.2f}_{v['lat']:+06.2f}")
    ids = [v["id"] for v in volcanoes]
    if len(ids) != len(set(ids)):
        raise ValueError("Vulkane mit gleicher ID (zwei Vulkane auf demselben Gipfel?)")
    return sorted(volcanoes, key=lambda v: (ORIGINS.index(v["origin"]), v["lon"], v["lat"]))


def write_table(volcanoes):
    lines = [
        "# Vulkane (lore/welt_konfiguration.md Abschnitt 4, Vulkane; T-125). Erzeugt von tools/vulkane.py, nicht von",
        "# Hand ändern; Änderungen in lore/vulkanvorgaben.yaml. lon/lat: Gipfel in Grad, height_m über dem Meer.",
        "# origin: CONTINENTAL_ARC, HOTSPOT, CONTINENTAL_HOTSPOT, RIFT, EXTINCT_ARC; state: ACTIVE, DORMANT, EXTINCT;",
        "# kind: STRATOVOLCANO, SHIELD_VOLCANO, CALDERA; name_key nur bei benannten Vulkanen; sites: Materialien, deren",
        "# Fundort dieser Vulkan sicher trägt (near_volcanoes, T-124).",
        "volcanoes:",
    ]
    for v in volcanoes:
        name = f", name_key: {v['name_key']}" if v.get("name_key") else ""
        sites = f", sites: [{', '.join(v['sites'])}]" if v.get("sites") else ""
        lines.append(f"  - {{ id: {v['id']}, origin: {v['origin']}, kind: {v['kind']}, state: {v['state']}, "
                     f"lon: {v['lon']}, lat: {v['lat']}, height_m: {v['height_m']}{name}{sites} }}")
    OUT_TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Tabelle geschrieben: %s (%d Vulkane)", OUT_TABLE, len(volcanoes))


def draw_mark(draw, x, y, kind, color):
    s = MARK_PX
    if kind == "STRATOVOLCANO":
        draw.polygon([(x, y - s), (x - s, y + s * 0.8), (x + s, y + s * 0.8)], fill=color, outline=(255, 255, 255))
    elif kind == "SHIELD_VOLCANO":
        draw.ellipse((x - s * 0.8, y - s * 0.8, x + s * 0.8, y + s * 0.8), fill=color, outline=(255, 255, 255))
    else:
        draw.ellipse((x - s, y - s, x + s, y + s), outline=color, width=4)
        draw.ellipse((x - s - 2, y - s - 2, x + s + 2, y + s + 2), outline=(255, 255, 255), width=1)


def write_image(volcanoes, grids):
    if not SRC_ATLAS.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_ATLAS} (zuerst tools/atlas.py ausführen)")
    width, height = int(grids.width * IMAGE_SCALE), int(grids.height * IMAGE_SCALE)
    base = Image.open(SRC_ATLAS).convert("RGB").resize((width, height), Image.LANCZOS)
    draw = ImageDraw.Draw(base)
    for v in volcanoes:
        x = (v["lon"] + 180.0) / 360.0 * width
        y = (90.0 - v["lat"]) / 180.0 * height
        draw_mark(draw, x, y, v["kind"], COLORS[v["state"]])
    counts = {state: sum(v["state"] == state for v in volcanoes) for state in STATES}
    entries = [(COLORS[state], f"{state.capitalize()} ({counts[state]})") for state in STATES]
    entries += [((255, 255, 255), "Dreieck: Schichtvulkan"), ((255, 255, 255), "Punkt: Schildvulkan"),
                ((255, 255, 255), "Ring: Caldera")]
    ebenen.with_legend(np.array(base), f"Vulkane ({len(volcanoes)})", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


# --- Nähe zu Vulkanen (T-124): Bedingung near_volcanoes für gestein.py, lagerstaetten.py und boeden.py -------------

# Annahmen (O - Vorschlag): bis zu diesem Anteil des Radius voller Faktor, danach linear bis 0 am Radius; ein Fundort
# hat eine zufällige Ergiebigkeit zwischen NEAR_SITE_MIN und 1.
NEAR_FULL_SHARE = 0.5
NEAR_SITE_MIN = 0.4
NEAR_KEYS = {"km", "states", "origins", "share"}
_distance_cache = {}


def check_near(near, where, sites):
    """Prüft near_volcanoes: { km, states [Zustände], origins [Herkünfte, ohne = alle], share (nur sites) }.
    sites: Fundorte eines Materials (share erlaubt) statt eines Bodens (ohne share)."""
    if not isinstance(near, dict) or set(near) - NEAR_KEYS or "km" not in near or "states" not in near:
        raise ValueError(f"{where}: near_volcanoes braucht km und states, erlaubt sind {sorted(NEAR_KEYS)}: {near!r}")
    if not near["km"] > 0:
        raise ValueError(f"{where}: near_volcanoes.km {near['km']!r} ist nicht größer als 0")
    if "share" in near and (not sites or not 0 < near["share"] <= 1):
        raise ValueError(f"{where}: near_volcanoes.share {near['share']!r} gilt nur für Fundorte und liegt in (0, 1]")
    for key, allowed in (("states", STATES), ("origins", ORIGINS)):
        for value in near.get(key) or []:
            if value not in allowed:
                raise ValueError(f"{where}: near_volcanoes.{key}: {value!r} ist nicht {allowed}")


def read_table():
    if not OUT_TABLE.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {OUT_TABLE} (zuerst tools/vulkane.py ausführen)")
    return (yaml.safe_load(OUT_TABLE.read_text(encoding="utf-8")) or {}).get("volcanoes") or []


def matching(near):
    chosen = [v for v in read_table() if v["state"] in near["states"] and v["origin"] in (near.get("origins") or ORIGINS)]
    if not chosen:
        log.warning("Nähe zu Vulkanen %s: kein passender Vulkan in %s", near, OUT_TABLE.name)
    return chosen


def falloff(volcano, km, shape):
    """Faktor 0–1 um einen Gipfel: 1 bis NEAR_FULL_SHARE × km, dann linear bis 0 bei km (Abstand auf der Kugel von
    der Zellmitte zum Gipfel)."""
    if shape not in _distance_cache:
        height, width = shape
        lon, lat = np.meshgrid(ebenen.lon_of_cols(width), ebenen.lat_of_rows(height))
        _distance_cache[shape] = {"vecs": platten.to_vec(lon, lat)}
    cache = _distance_cache[shape]
    if volcano["id"] not in cache:
        cache[volcano["id"]] = km_between(cache["vecs"], platten.to_vec(volcano["lon"], volcano["lat"]))
    return np.clip((km - cache[volcano["id"]]) / (km * (1.0 - NEAR_FULL_SHARE)), 0.0, 1.0)


def near_factor(near, shape):
    """Böden: Faktor je Zelle des Rasters (Höhe, Breite) zum nächsten passenden Vulkan."""
    chosen = matching(near)
    result = np.zeros(shape)
    for v in chosen:
        result = np.maximum(result, falloff(v, near["km"], shape))
    log.info("Nähe zu Vulkanen %s: %d Vulkane", near, len(chosen))
    return result


def near_sites(near, shape, entry_id):
    """Materialien: je passendem Vulkan ein Fundort am Gipfel, aber nur an dem Anteil share der Vulkane. Ob ein Vulkan
    den Fundort hat und wie ergiebig er ist, hängt fest an Eintrag und Vulkan (bleibt, wenn andere Vulkane dazukommen).
    Vulkane mit dem Eintrag in sites (Vorgaben) tragen den Fundort sicher."""
    chosen = matching(near)
    for v in read_table():
        if entry_id in (v.get("sites") or []) and v not in chosen:
            raise ValueError(f"{OUT_TABLE.name}: {v['id']} soll {entry_id} tragen, passt aber nicht zu {near}")
    result = np.zeros(shape)
    sites = 0
    for v in chosen:
        rng = ebenen.seeded_rng(f"{entry_id}_{v['id']}")
        drawn = rng.random()
        if drawn >= near.get("share", 1.0) and entry_id not in (v.get("sites") or []):
            continue
        strength = NEAR_SITE_MIN + (1.0 - NEAR_SITE_MIN) * rng.random()
        result = np.maximum(result, strength * falloff(v, near["km"], shape))
        sites += 1
    log.info("%s: Fundorte an %d von %d Vulkanen (%s)", entry_id, sites, len(chosen), near)
    return result


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Vulkane")
    try:
        grids = Grids()
        volcanoes = assign_ids(apply_rules(grids, computed(grids)))
        for origin in ORIGINS:
            mine = [v for v in volcanoes if v["origin"] == origin]
            log.info("%-16s %3d (aktiv %d, ruhend %d, erloschen %d)", origin, len(mine),
                     *(sum(v["state"] == state for v in mine) for state in STATES))
        write_table(volcanoes)
        write_image(volcanoes, grids)
    except Exception:
        log.exception("Vulkane konnten nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
