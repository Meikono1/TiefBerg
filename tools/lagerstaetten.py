"""Berechnet die Lagerstätten als Ebenen (T-082).

Regeln: lore/welt_konfiguration.md Abschnitt 10, Inhalte: lore/materialien_und_boeden.md Abschnitte 5.2–5.6.
Quellen:
  data/nature/materials.yaml       Lagerstätten (rule.kind deposit) mit ihren Bedingungen
  data/nature/soils.yaml          Boden-IDs (Reihenfolge der Layer in soils.bin)
  lore/gesteinsraeume.yaml         Ketten, auf die Bedingungen verweisen können (chains)
  data/world/climate_zones.bin, koeppen.bin, rock_provinces.bin, rocks.bin, soils.bin, soil_moisture.bin,
  rivers.bin, flow_direction.bin
  data/world/volcanoes.yaml        Vulkane für near_volcanoes (tools/vulkane.py, T-124)
  lore/Version 9 HM.png            Landstand (ebenen.read_surface über boeden; Höhe, Gefälle)
Ergebnis:
  data/world/deposits.bin          Ebenen-Datei: je Lagerstätte ein Layer 0–255 (255 = ergiebigste Stelle)
  lore/lagerstaetten.png           wichtige Lagerstätten farbig über dem Land
  lore/ebenen/lagerstaetten/<id>.png   ein Graustufenbild je Layer

Aufruf aus dem Projektordner:  python tools/lagerstaetten.py
Benötigt numpy, Pillow, scipy, PyYAML.
"""

import logging
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy import ndimage
import yaml

import bedingungen
import bodenfeuchte
import boeden
import ebenen
import gesteinsraeume
import seifen
import vorkommen
from gestein import read_names, room_weights
from klimazonen import label_wrapped

log = logging.getLogger("lagerstaetten")

ROOT = Path(__file__).resolve().parent.parent
SRC_MATERIALS = ROOT / "data" / "nature" / "materials.yaml"
SRC_SOILS = ROOT / "data" / "nature" / "soils.yaml"
SRC_KOEPPEN_TABLE = ROOT / "data" / "world" / "koeppen.yaml"
SRC_ROOM_TABLE = ROOT / "data" / "world" / "rock_provinces.yaml"
OUT_NAME = "deposits.bin"
OUT_MAGIC = b"TBDP"
OUT_MAIN_IMAGE = ROOT / "lore" / "lagerstaetten.png"
CATEGORY = "lagerstaetten"

DISTRIBUTIONS = {"WIDESPREAD", "CLUSTERED", "DERIVED", "LOCALIZED", "PLACER"}
META_KEYS = {"kind", "sites_per_region", "placer"}
# Annahmen (welt_konfiguration.md Abschnitt 10, O - Vorschlag):
SITE_NOISE_SIGMA = 3.0        # sites_per_region: Fundort an der besten Stelle (Eignung × Rauschen dieser Strukturgröße)
SITE_EDGE = 0.1               # Fundort reicht so weit, wie das geglättete Zentrum über diesem Wert liegt (schwache kleiner)
SITE_MIN_STRENGTH = 0.3       # Ergiebigkeit des Fundorts im kleinsten Gebiet; das größte Gebiet hat 1
PLACER_POINT_SHARE = 0.5      # LOCALIZED mit Seife: Anteil der Zielabdeckung für die primären Fundorte

# Übersichtsbild: Gruppen in Zeichenreihenfolge (häufige zuerst), seltene Gruppen um eine Zelle verbreitert
OVERVIEW_GROUPS = [
    ("Eisen", ["banded_iron", "bog_iron", "laterite_iron", "magnetite", "hematite", "iron_sand",
               "meteoric_iron"], (170, 70, 50), False),
    ("Kohle", ["coal", "lignite"], (25, 25, 25), False),
    ("Salz", ["rock_salt", "sea_salt"], (245, 245, 245), False),
    ("Kupfer", ["native_copper", "porphyry_copper", "sedimentary_copper", "vein_copper"], (40, 190, 160), False),
    ("Silber", ["silver", "native_silver"], (160, 170, 230), True),
    ("Gold", ["gold", "placer_gold"], (255, 205, 30), True),
    ("Zinn", ["tin", "placer_tin"], (240, 60, 200), True),
]
LAND_COLOR = (95, 95, 95)


def read_deposits(known):
    if not SRC_MATERIALS.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {SRC_MATERIALS}")
    data = yaml.safe_load(SRC_MATERIALS.read_text(encoding="utf-8")) or {}
    targets = data.get("rarity_classes") or {}
    deposits = [m for m in data.get("materials") or [] if m.get("rule", {}).get("kind") == "deposit"]
    known = dict(known, layers=set(known["layers"]) | {m["id"] for m in deposits})
    for material in deposits:
        where = f"{SRC_MATERIALS.name}: {material['id']}"
        if material.get("rarity") not in targets:
            raise ValueError(f"{where}: unbekannte Seltenheit {material.get('rarity')!r}")
        if material.get("distribution") not in DISTRIBUTIONS:
            raise ValueError(f"{where}: Verteilung {material.get('distribution')!r} wird nicht erzeugt")
        rule = material["rule"]
        bedingungen.validate({k: v for k, v in rule.items() if k not in META_KEYS}, where, known)
        if material["distribution"] == "PLACER" and not bedingungen.source_ids(rule):
            raise ValueError(f"{where}: PLACER braucht eine Quelle")
        if "near_volcanoes" in rule and (material["distribution"] != "LOCALIZED" or "sites_per_region" in rule
                                         or rule.get("placer")):
            raise ValueError(f"{where}: near_volcanoes braucht LOCALIZED ohne sites_per_region und placer "
                             "(die Fundorte sind die Vulkane)")
        if "sites_per_region" in rule:
            sites = rule["sites_per_region"]
            if material["distribution"] != "LOCALIZED" or rule.get("placer"):
                raise ValueError(f"{where}: sites_per_region gilt nur für LOCALIZED ohne placer")
            if not isinstance(sites, dict) or set(sites) != {"min_km2"} or not sites["min_km2"] > 0:
                raise ValueError(f"{where}: sites_per_region braucht genau {{ min_km2: > 0 }}")
    log.info("Lagerstätten geladen: %d", len(deposits))
    return deposits, targets


def load_grids():
    zones = ebenen.read_raster("climate_zones.bin", b"TBCZ")
    height, width = zones.shape
    lake = zones == ebenen.INLAND_WATER_ZONE
    ocean = np.isin(zones, list(ebenen.WATER_ZONES)) & ~lake
    land = ~ocean & ~lake
    koeppen_ids = read_names(SRC_KOEPPEN_TABLE, "code")
    codes = np.empty(256, object)
    codes[:] = ""
    for code, number in koeppen_ids.items():
        codes[number] = code
    room_ids = read_names(SRC_ROOM_TABLE, "key")
    rooms = ebenen.read_raster("rock_provinces.bin", b"TBRP")
    soil_ids = [s["id"] for s in (yaml.safe_load(SRC_SOILS.read_text(encoding="utf-8")) or {}).get("soils") or []]
    soils = ebenen.read_layer_file("soils.bin", b"TBSL")
    moisture = ebenen.read_layer_file("soil_moisture.bin", b"TBSM")
    rivers = ebenen.read_raster("rivers.bin", b"TBRV")
    elevation, slope = boeden.read_terrain(width, height)
    grids = SimpleNamespace(
        land=land, lake=lake, ocean=ocean, area=ebenen.cell_area_km2(height, width),
        ice=rooms == room_ids["ICE_SHEET"], koeppen_codes=codes[ebenen.read_raster("koeppen.bin", b"TBKP")],
        room_keys=boeden.room_keys(rooms, room_ids), room_weights=room_weights(rooms, land, room_ids),
        soils=soils, wetland=moisture["wetland"].astype(np.float64) / 255.0, rivers=rivers,
        river_band=bodenfeuchte.river_band(rivers), elevation=elevation, slope=slope,
        ocean_km=ebenen.wrapped_distance_km(ocean), lake_km=ebenen.wrapped_distance_km(lake),
    )
    network = seifen.FlowNetwork(ebenen.read_raster("flow_direction.bin", b"TBFD"), rivers, lake, slope, land)
    known = {"rooms": set(room_ids), "koeppen": set(koeppen_ids), "soils": set(soil_ids)}
    return grids, network, known


def place_sites(material, suitability, grids, rng):
    """sites_per_region: je zusammenhängendem geeignetem Gebiet ab min_km2 ein Fundort an der besten Stelle
    (Eignung × Rauschen). Die Ergiebigkeit wächst mit der Fläche des Gebiets (logarithmisch, SITE_MIN_STRENGTH
    im kleinsten, 1 im größten), so stechen große Reviere hervor und kleine Gebiete liefern wenig. Weil der Rand bei
    SITE_EDGE liegt, sind schwache Fundorte auch in der Fläche kleiner."""
    min_km2 = material["rule"]["sites_per_region"]["min_km2"]
    allowed = grids.land & ~grids.ice
    regions, count = label_wrapped(allowed & (suitability > 0))
    sizes = np.bincount(regions.ravel(), weights=grids.area.ravel(), minlength=count + 1)
    chosen = np.flatnonzero(sizes >= min_km2)
    chosen = chosen[chosen > 0]
    if chosen.size == 0:
        raise ValueError(f"{material['id']}: kein geeignetes Gebiet ab {min_km2} km²")
    value = np.where(allowed, suitability * np.exp(ebenen.smooth_noise(suitability.shape, SITE_NOISE_SIGMA, rng)), 0.0)
    positions = ndimage.maximum_position(value, regions, chosen)
    logs = np.log(sizes[chosen])
    span = max(float(logs.max() - logs.min()), 1e-9)
    strengths = SITE_MIN_STRENGTH + (1.0 - SITE_MIN_STRENGTH) * (logs - logs.min()) / span
    weighted = np.zeros(value.shape, np.float32)
    for (y, x), strength in zip(positions, strengths):
        weighted[y, x] = strength
    field = np.clip(ndimage.gaussian_filter(weighted, vorkommen.POINT_SIGMA, mode=("nearest", "wrap")) / point_peak(),
                    0.0, 1.0)
    layer = np.where((field >= SITE_EDGE) & allowed, np.rint(1.0 + field * 254.0), 0.0).astype(np.uint8)
    lat, lon = ebenen.lat_of_rows(value.shape[0]), ebenen.lon_of_cols(value.shape[1])
    log.info("%s: %d Fundorte in %d geeigneten Gebieten (ab %.0f km²), Ergiebigkeit %.2f–1", material["id"],
             chosen.size, count, min_km2, SITE_MIN_STRENGTH)
    for (y, x), strength, label in sorted(zip(positions, strengths, chosen), key=lambda e: -e[1]):
        log.info("%s: Fundort (%.0f°, %.0f°), Gebiet %.0f km², Ergiebigkeit %.2f", material["id"],
                 lon[x], lat[y], sizes[label], strength)
    log.info("%s: Abdeckung %.3f %% des Landes", material["id"],
             ebenen.coverage_percent(layer > 0, grids.land, grids.area))
    return layer


def point_peak():
    """Höchstwert eines geglätteten Einzelpunkts, damit ein allein liegender Fundort im Zentrum genau 1 erreicht."""
    size = int(8 * vorkommen.POINT_SIGMA) | 1
    impulse = np.zeros((size, size), np.float32)
    impulse[size // 2, size // 2] = 1.0
    return float(ndimage.gaussian_filter(impulse, vorkommen.POINT_SIGMA).max())


def generate(material, target, conditions, layers, grids, network):
    rule = material["rule"]
    suitability = conditions.factor({k: v for k, v in rule.items() if k not in META_KEYS}, layers, material["id"])
    allowed = grids.land & ~grids.ice
    rng = ebenen.seeded_rng(material["id"])
    if "sites_per_region" in rule:
        return place_sites(material, suitability, grids, rng)
    if material["distribution"] == "PLACER":
        value = np.where(allowed, network.carry(np.where(allowed, suitability, 0.0)), 0.0)
    elif "near_volcanoes" in rule:                         # Fundorte an den Vulkanen, schon in der Eignung
        value = np.where(allowed, suitability, 0.0)
    else:
        value = np.where(allowed, suitability * vorkommen.distribution_noise(material["distribution"],
                                                                           suitability.shape, rng), 0.0)
        if rule.get("placer"):
            points, _, _ = vorkommen.calibrate(material["id"], value, target * PLACER_POINT_SHARE, grids.land, grids.area)
            value = np.where(allowed, network.carry(points.astype(np.float64) / 255.0), 0.0)
    values, possible, threshold = vorkommen.calibrate(material["id"], value, target, grids.land, grids.area)
    vorkommen.log_result(material, values, target, possible, threshold, grids.land, grids.area)
    return values


def build():
    grids, network, known = load_grids()
    rocks = ebenen.read_layer_file("rocks.bin", b"TBRK")
    chains = {chain["id"]: chain for chain in gesteinsraeume.read_rules()[0]}
    deposits, targets = read_deposits(dict(known, layers=set(rocks), chains=set(chains)))
    conditions = bedingungen.Conditions(grids, chains)
    layers = dict(rocks)
    for material in vorkommen.topological(deposits, lambda m: bedingungen.source_ids(m["rule"])):
        layers[material["id"]] = generate(material, targets[material["rarity"]], conditions, layers, grids, network)
    return [(m["id"], layers[m["id"]]) for m in deposits], grids


def write_images(layers, land):
    by_id = dict(layers)
    for _, ids, _, _ in OVERVIEW_GROUPS:
        for layer_id in ids:
            if layer_id not in by_id:
                raise ValueError(f"Übersichtsbild: Lagerstätte {layer_id!r} fehlt")
    image = np.where(land[..., None], np.array(LAND_COLOR, np.uint8), np.array(ebenen.SEA_COLOR, np.uint8))
    area = ebenen.cell_area_km2(*land.shape)
    entries = []
    for name, ids, color, widen in OVERVIEW_GROUPS:
        mask = np.logical_or.reduce([by_id[i] > 0 for i in ids])
        entries.append((color, f"{name}  {ebenen.coverage_percent(mask, land, area):.2f} %"))
        if widen:
            mask = ndimage.binary_dilation(mask, np.ones((3, 3), bool)) & land
        image[mask] = color
    ebenen.with_legend(image, "Lagerstätten", entries).save(OUT_MAIN_IMAGE)
    log.info("Bild geschrieben: %s", OUT_MAIN_IMAGE)
    ebenen.ensure_layer_image_dir()
    for layer_id, values in layers:
        ebenen.write_layer_image(CATEGORY, layer_id, values, land)
    log.info("Einzelbilder geschrieben: %s (%d)", ebenen.LAYER_IMAGE_DIR / CATEGORY, len(layers))


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Lagerstätten")
    try:
        layers, grids = build()
        ebenen.write_layer_file(OUT_NAME, OUT_MAGIC, layers)
        write_images(layers, grids.land)
    except Exception:
        log.exception("Lagerstätten konnten nicht erzeugt werden")
        return 1
    log.info("Ende Lagerstätten nach %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
