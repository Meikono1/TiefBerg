"""Passt die Klimazahlen an das neue Relief an, mit eigenen Regeln statt Simulatorlauf (T-141).

Regeln: lore/welt_konfiguration.md Abschnitt 6 (Klima ans neue Relief). Verfahren: Die Zahlen von Lauf 2026-10-23
kennen das Relief, auf dem sie gerechnet wurden (elevation, Version 5). Korrigiert wird nur der Unterschied zum heutigen
Relief, nicht neu gerechnet:
  1. Temperatur: Höhenunterschied der Oberfläche mal dem Temperaturgefälle, das der Lauf selbst hat (gemessen rund
     4,3 K je km, polnah 3,4), gedeckelt auf ± 15 K, gleich für alle Monate.
  2. Regenschatten und Luv: Windrichtung je Breite aus den Windgürteln (Design-Referenz Abschnitt 4); ein Faktor aus
     Anstieg (Luv) und Barriere (Lee) gegen den Wind, angewendet als Verhältnis Faktor(heute) / Faktor(alt), gewichtet
     danach, wie quer das heutige Gelände zum Wind steht (T-158).
  3. Große Binnengewässer, die der Lauf noch nicht kannte, mildern die Jahresschwankung im Umland und befeuchten die
     Seite unter dem Wind.
  4. Kessellagen: Wo höheres Gelände eine Zelle in den meisten Richtungen umschließt, fällt weniger Niederschlag und die
     Jahresschwankung der Temperatur wird größer; angewendet wie Regel 2 als geglättetes Verhältnis heute / alt.
  5. Südkette: Zuschlag aus Passat (Ostküste), Sommermonsun (Südküste) und Winterregen (Nordküste), tools/klima_suedkette.py.
Quellen:
  lore/world/climate-data/   Zahlen von Lauf 2026-10-23 (2048 x 1024), dazu elevation und land_mask dieses Laufs
  lore/Version 9 HM.png      Landstand (ebenen.read_surface): heutige Oberfläche, Küste und Binnengewässer auf Meereshöhe
Ergebnis:
  lore/world/climate-adjusted/   dieselben Ebenen im selben Format (16-Bit-PNG + JSON), Quelle aller Werkzeuge
  lore/klima_temperatur.png      Änderung der Jahrestemperatur
  lore/klima_niederschlag.png    Änderung des Jahresniederschlags

Läuft vor tools/fluesse.py. Aufruf aus dem Projektordner:  python tools/klima.py
Benötigt numpy, Pillow, scipy.
"""

import json
import logging
import shutil
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

import ebenen
import fluesse
import klima_suedkette

log = logging.getLogger("klima")

SRC_DIR = ebenen.CLIMATE_SOURCE_DIR
OUT_DIR = ebenen.CLIMATE_DIR
OUT_TEMPERATURE_IMAGE = ebenen.ROOT / "lore" / "klima_temperatur.png"
OUT_PRECIPITATION_IMAGE = ebenen.ROOT / "lore" / "klima_niederschlag.png"

GRID_WIDTH, GRID_HEIGHT = 2048, 1024  # Raster der Klimadaten
MONTHS = range(1, 13)

# 1. Temperatur (O - Vorschlag, Deckel im Gespräch 2026-12-15 festgelegt). Gefälle des Laufs selbst, nicht 6,5 K je km:
# Regression der Jahrestemperatur gegen die Höhe nach Abzug des großräumigen Verlaufs (Gauß 10 Zellen) ergibt 4,3 K je km
# bis 60° Breite und 3,4 K je km darüber. Mit 6,5 K je km würden abgetragene Blöcke wärmer als ihr Tiefland.
LAPSE_K_PER_KM = 4.3
LAPSE_POLAR_K_PER_KM = 3.4
LAPSE_POLAR_FROM_DEG = 60.0
MAX_TEMPERATURE_CHANGE_K = 15.0

# 2. Regenschatten und Luv (O - Vorschlag; Stärken nach der Vorschau abstimmen)
LUV_FETCH_KM = 150.0        # Anstieg gegenüber dem Mittel der Strecke gegen den Wind
LUV_PER_KM = 0.6            # Faktor 1 + 0,6 je km Anstieg
LEE_REACH_KM = 600.0        # so weit gegen den Wind zählt eine Barriere
LEE_DECAY_KM = 300.0        # ihre Wirkung fällt mit e^(−Abstand / 300 km)
LEE_PER_KM = 0.5            # Faktor e^(−0,5 je km Barriere)
MAX_SHIFT_PX = 200          # höchstens so viele Zellen gegen den Wind (polnah sind Zellen schmal)
RATIO_LIMITS = (0.33, 3.0)  # Verhältnis Niederschlag heute / alt
# Regenschatten wirkt auf großen Formen, nicht auf einzelnen Graten: Höhe vorher glätten, Verhältnis danach
# (Sigma in Zellen je (Nord-Süd, Ost-West); sonst Streifen entlang der Zeilen, weil der Wind rein zonal läuft)
HEIGHT_SIGMA_PX = (2.0, 2.0)
RATIO_SIGMA_PX = (2.0, 3.0)
# Querlage (T-158): Regel 2 wirkt nur, soweit das Gelände quer zum Wind steht. Gewicht = cos² des Winkels zwischen
# Gefälle und Windrichtung (Ost-West) auf der heutigen Höhe, geglättet mit Sigma 150 km (große Formen). Längs einer
# Ost-West-Kette ist das Gewicht nahe 0, dort bleiben die Zahlen des Laufs statt abwechselnd Luv und Lee je Gipfel.
CROSS_SIGMA_KM = 150.0
CROSS_MIN_SLOPE = 0.5       # m je km; flacher gilt die Richtung als unbestimmt, Gewicht anteilig gegen 0
# Windgürtel: bis 30° Passat aus Osten, 30–60° Westwinde, ab 60° polare Ostwinde; Übergang je ± 5°
BELT_EDGES_DEG = (30.0, 60.0)
BELT_BLEND_DEG = 5.0

# 3. Große Binnengewässer (O - Vorschlag)
LAKE_MIN_KM2 = 2000.0
LAKE_RANGE_KM = 60.0        # Wirkung auf die Temperatur fällt mit e^(−Abstand / 60 km)
LAKE_DAMPING = 0.3          # Jahresschwankung am Ufer um 30 % gemildert
LAKE_RAIN_REACH_KM = 200.0  # unter dem Wind bis 200 km
LAKE_RAIN_DECAY_KM = 80.0
LAKE_RAIN_BONUS = 0.2       # am Ufer unter dem Wind + 20 % Niederschlag

# 4. Kessellagen (O - Vorschlag, entschieden 2026-12-15 an der Hochmulde bei 51° O / 12° N; Stärken abstimmbar)
BASIN_DIRECTIONS = 16
BASIN_REACH_KM = 400.0      # Horizont in jeder Richtung bis 400 km
BASIN_STEP_KM = 20.0
BASIN_RISE_M = 400.0        # Richtung gilt als verschlossen, wenn der Horizont 400 m über der Zelle liegt
BASIN_FROM = 0.375          # ab 6 von 16 verschlossenen Richtungen beginnt die Wirkung …
BASIN_FULL = 0.75           # … voll ab 12 von 16
BASIN_DRY = 0.6             # voll umschlossen: 60 % weniger Niederschlag
BASIN_AMPLITUDE = 0.25      # voll umschlossen: Jahresschwankung um 25 % größer
# Die Stärke ist eine Stufe (Anzahl verschlossener Richtungen) und gibt ungeglättet harte Ringe; das Verhältnis heute /
# alt wird darum wie bei Regel 2 im Logarithmus geglättet (T-158, Sigma in Zellen je (Nord-Süd, Ost-West))
BASIN_RATIO_SIGMA_PX = (4.0, 6.0)
# Höhe für die Prüfung stärker geglättet als bei Regel 2 (rund 80 km): Schmale Längstäler zwischen den Graten einer Kette
# sind keine Kessel, große Mulden wie die Kuhle (rund 370 km) bleiben es (T-158)
BASIN_HEIGHT_SIGMA_PX = (4.0, 4.0)

COPIED = ["climate_classes.json"]


def read(stem):
    return fluesse.read_climate(SRC_DIR / stem, GRID_WIDTH, GRID_HEIGHT).astype(np.float64)


def read_land_mask():
    path = SRC_DIR / "land_mask.png"
    if not path.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {path}")
    mask = np.array(Image.open(path).convert("L")) > 127
    if mask.shape != (GRID_HEIGHT, GRID_WIDTH):
        raise ValueError(f"{path.name}: Größe {mask.shape[::-1]} statt {GRID_WIDTH} × {GRID_HEIGHT}")
    return mask


def km_per_px():
    """Breite einer Zelle in km je Zeile (Ost-West)."""
    lat = np.radians(ebenen.lat_of_rows(GRID_HEIGHT))
    return np.maximum(ebenen.KM_PER_DEG * 360.0 / GRID_WIDTH * np.cos(lat), 1.0)


def west_wind_weight():
    """Anteil Westwind je Zeile (0 = Ostwind, 1 = Westwind), weiche Übergänge an den Gürtelgrenzen."""
    lat = np.abs(ebenen.lat_of_rows(GRID_HEIGHT))
    inner, outer = BELT_EDGES_DEG
    rise = np.clip((lat - (inner - BELT_BLEND_DEG)) / (2 * BELT_BLEND_DEG), 0.0, 1.0)
    fall = np.clip(((outer + BELT_BLEND_DEG) - lat) / (2 * BELT_BLEND_DEG), 0.0, 1.0)
    return (rise * fall)[:, None]


def upwind(values, shift, from_east):
    """Wert der Zelle, die `shift` Zellen gegen den Wind liegt (Ost-West umlaufend)."""
    return np.roll(values, -shift if from_east else shift, axis=1)


def orographic_factor(height, from_east):
    """Faktor auf den Niederschlag aus Luv (Anstieg) und Lee (Barriere) für eine Windrichtung."""
    step = km_per_px()[:, None]
    fetch_sum = np.zeros_like(height)
    fetch_count = np.zeros_like(height)
    barrier = np.zeros_like(height)
    for shift in range(1, MAX_SHIFT_PX + 1):
        distance = step * shift
        if distance.min() > LEE_REACH_KM:
            break
        other = upwind(height, shift, from_east)
        in_fetch = distance <= LUV_FETCH_KM
        fetch_sum += np.where(in_fetch, other, 0.0)
        fetch_count += in_fetch
        weighted = (other - height) * np.exp(-distance / LEE_DECAY_KM)
        barrier = np.maximum(barrier, np.where(distance <= LEE_REACH_KM, weighted, 0.0))
    fetch_mean = np.where(fetch_count > 0, fetch_sum / np.maximum(fetch_count, 1), height)
    rise_km = np.maximum(height - fetch_mean, 0.0) / 1000.0
    return (1.0 + LUV_PER_KM * rise_km) * np.exp(-LEE_PER_KM * barrier / 1000.0)


def precipitation_factor(height):
    height = ndimage.gaussian_filter(height, HEIGHT_SIGMA_PX, mode=("nearest", "wrap"))
    west = west_wind_weight()
    return west * orographic_factor(height, False) + (1.0 - west) * orographic_factor(height, True)


def cross_wind_weight(height):
    """0 bis 1: wie quer das Gelände zum (Ost-West-)Wind steht, cos² des Winkels zwischen Gefälle und Wind."""
    km_x = km_per_px()[:, None]
    km_y = ebenen.KM_PER_DEG * 180.0 / GRID_HEIGHT
    sigma = (CROSS_SIGMA_KM / km_y, CROSS_SIGMA_KM / (ebenen.KM_PER_DEG * 360.0 / GRID_WIDTH))
    smooth = ndimage.gaussian_filter(height, sigma, mode=("nearest", "wrap"))
    grad_x = (np.roll(smooth, -1, axis=1) - np.roll(smooth, 1, axis=1)) / (2.0 * km_x)
    grad_y = np.gradient(smooth, axis=0) / km_y
    slope2 = grad_x ** 2 + grad_y ** 2
    weight = grad_x ** 2 / np.maximum(slope2, 1e-12)
    # in der Ebene ist die Richtung des Gefälles Zufall: Gewicht anteilig gegen 0
    return weight * np.clip(slope2 / CROSS_MIN_SLOPE ** 2, 0.0, 1.0)


def smoothed_ratio(ratio, sigma):
    """Verhältnis im Logarithmus geglättet (Ost-West umlaufend)."""
    return np.exp(ndimage.gaussian_filter(np.log(ratio), sigma, mode=("nearest", "wrap")))


def basin_strength(height):
    """Kessellage 0 bis 1 aus dem Anteil der Richtungen, in denen der Horizont BASIN_RISE_M über der Zelle liegt."""
    height = ndimage.gaussian_filter(height, BASIN_HEIGHT_SIGMA_PX, mode=("nearest", "wrap"))
    km_x = km_per_px()[:, None]
    km_y = ebenen.KM_PER_DEG * 180.0 / GRID_HEIGHT
    rows = np.arange(GRID_HEIGHT)[:, None]
    cols = np.arange(GRID_WIDTH)[None, :]
    closed = np.zeros_like(height)
    for direction in range(BASIN_DIRECTIONS):
        angle = 2.0 * np.pi * direction / BASIN_DIRECTIONS
        horizon = np.full_like(height, -np.inf)
        for distance in np.arange(BASIN_STEP_KM, BASIN_REACH_KM + 1.0, BASIN_STEP_KM):
            dx = np.rint(distance * np.cos(angle) / km_x).astype(int)
            dy = int(round(-distance * np.sin(angle) / km_y))
            horizon = np.maximum(horizon, height[np.clip(rows + dy, 0, GRID_HEIGHT - 1), (cols + dx) % GRID_WIDTH])
        closed += (horizon - height) >= BASIN_RISE_M
    return np.clip((closed / BASIN_DIRECTIONS - BASIN_FROM) / (BASIN_FULL - BASIN_FROM), 0.0, 1.0)


def heights():
    """Alte Oberfläche (elevation des Laufs, Meer 0 m) und heutige (Version 12, Wasser 0 m) auf dem Raster der Klimadaten."""
    old = read("elevation")
    meters = ebenen.read_surface()
    new = ebenen.to_grid(meters, GRID_WIDTH, GRID_HEIGHT).astype(np.float64)
    land = new > 0.0
    log.info("Höhen: alt bis %.0f m, heute bis %.0f m; Unterschied an Land (1/50/99 %%): %s m", old.max(), new.max(),
             np.percentile((new - old)[land], [1, 50, 99]).round(0).tolist())
    return old, new, meters


def new_lakes(lakes, old_land):
    """Große Binnengewässer aus der Heightmap (ab LAKE_MIN_KM2), soweit der Lauf dort noch Land hatte."""
    labels, count = ebenen.label_wrapped(lakes)
    area = ebenen.cell_area_km2(GRID_HEIGHT, GRID_WIDTH)
    sizes = np.bincount(labels.ravel(), weights=area.ravel(), minlength=count + 1)
    big = np.isin(labels, np.nonzero(sizes >= LAKE_MIN_KM2)[0]) & (labels > 0)
    result = big & old_land
    log.info("Binnengewässer: %d, davon %d ab %.0f km²; neu gegenüber dem Lauf %d Zellen",
             count, int((sizes[1:] >= LAKE_MIN_KM2).sum()), LAKE_MIN_KM2, int(result.sum()))
    return result


def lake_rain_factor(lakes):
    """Zuschlag auf den Niederschlag unter dem Wind großer neuer Binnengewässer."""
    step = km_per_px()[:, None]
    west = west_wind_weight()
    reach = {True: np.zeros(lakes.shape), False: np.zeros(lakes.shape)}
    source = lakes.astype(np.float64)
    for from_east in (True, False):
        for shift in range(1, MAX_SHIFT_PX + 1):
            distance = step * shift
            if distance.min() > LAKE_RAIN_REACH_KM:
                break
            weight = np.where(distance <= LAKE_RAIN_REACH_KM, np.exp(-distance / LAKE_RAIN_DECAY_KM), 0.0)
            reach[from_east] = np.maximum(reach[from_east], upwind(source, shift, from_east) * weight)
    fetch = west * reach[False] + (1.0 - west) * reach[True]
    return 1.0 + LAKE_RAIN_BONUS * np.maximum(fetch, source)


def adjust():
    started = time.perf_counter()
    temperature = np.stack([read(f"temperature_month_{m:02d}") for m in MONTHS])
    precipitation = np.stack([read(f"precipitation_month_{m:02d}") for m in MONTHS])
    old, new, meters = heights()
    old_land = read_land_mask()

    polar = np.abs(ebenen.lat_of_rows(GRID_HEIGHT))[:, None] >= LAPSE_POLAR_FROM_DEG
    raw_t = -np.where(polar, LAPSE_POLAR_K_PER_KM, LAPSE_K_PER_KM) * (new - old) / 1000.0
    delta_t = np.clip(raw_t, -MAX_TEMPERATURE_CHANGE_K, MAX_TEMPERATURE_CHANGE_K)
    capped = np.abs(raw_t) > MAX_TEMPERATURE_CHANGE_K
    log.info("Regel 1 (Höhe): Änderung %.1f bis %.1f K, gedeckelt in %d Zellen", delta_t.min(), delta_t.max(), int(capped.sum()))
    temperature = temperature + delta_t[None]

    cross = cross_wind_weight(new)
    ratio = np.exp(cross * np.log(precipitation_factor(new) / precipitation_factor(old)))
    ratio = np.clip(smoothed_ratio(ratio, RATIO_SIGMA_PX), *RATIO_LIMITS)
    log.info("Regel 2 (Regenschatten/Luv): Verhältnis %.2f bis %.2f, an Land (5/50/95 %%): %s; Querlage an Land im Mittel %.2f",
             ratio.min(), ratio.max(), np.percentile(ratio[new > 0], [5, 50, 95]).round(2).tolist(), cross[new > 0].mean())

    ocean, inland_waters = ebenen.water_on_grid(meters, GRID_WIDTH, GRID_HEIGHT)
    lakes = new_lakes(inland_waters, old_land)
    distance = ebenen.wrapped_distance_km(lakes) if lakes.any() else np.full(lakes.shape, np.inf)
    lake_weight = np.exp(-distance / LAKE_RANGE_KM)
    mean = temperature.mean(0)
    temperature = temperature - LAKE_DAMPING * lake_weight[None] * (temperature - mean[None])
    lake_rain = lake_rain_factor(lakes) if lakes.any() else np.ones(lakes.shape)
    log.info("Regel 3 (Binnengewässer): Temperatur gemildert in %d Zellen (Gewicht > 0,1), Niederschlag erhöht in %d Zellen",
             int((lake_weight > 0.1).sum()), int((lake_rain > 1.02).sum()))
    ratio = ratio * lake_rain

    basin_new, basin_old = basin_strength(new), basin_strength(old)
    basin_rain = smoothed_ratio((1.0 - BASIN_DRY * basin_new) / (1.0 - BASIN_DRY * basin_old), BASIN_RATIO_SIGMA_PX)
    ratio = np.clip(ratio * basin_rain, *RATIO_LIMITS)
    amplitude = smoothed_ratio((1.0 + BASIN_AMPLITUDE * basin_new) / (1.0 + BASIN_AMPLITUDE * basin_old), BASIN_RATIO_SIGMA_PX)
    mean = temperature.mean(0)
    temperature = mean[None] + (temperature - mean[None]) * amplitude[None]
    area = ebenen.cell_area_km2(GRID_HEIGHT, GRID_WIDTH)
    land_area = area[new > 0].sum()
    log.info("Regel 4 (Kessellagen): Kessel an Land heute %.2f %%, im Lauf %.2f %% der Fläche (Stärke > 0,5)",
             area[(new > 0) & (basin_new > 0.5)].sum() / land_area * 100,
             area[(new > 0) & (basin_old > 0.5)].sum() / land_area * 100)

    south_chain, _ = klima_suedkette.bonus(ocean, km_per_px())
    source_year = precipitation.sum(0)
    precipitation = (precipitation + south_chain) * ratio[None]
    # Verhältnis des ganzen Jahres heute / Lauf, für Regen, Schnee, Bodenwasser und das Vergleichsbild
    ratio = np.clip(precipitation.sum(0) / np.maximum(source_year, 1.0), 0.0, None)
    layers = {f"temperature_month_{m:02d}": temperature[m - 1] for m in MONTHS}
    layers |= {f"precipitation_month_{m:02d}": precipitation[m - 1] for m in MONTHS}
    layers["temperature_annual_mean"] = temperature.mean(0)
    layers["temperature_coldest_month"] = temperature.min(0)
    layers["temperature_warmest_month"] = temperature.max(0)
    layers["precipitation_annual"] = precipitation.sum(0)
    # Annahme (O - Vorschlag): Regen, Schnee und Bodenwasser ändern sich im selben Verhältnis wie der Niederschlag;
    # die Aufteilung in Regen und Schnee folgt nicht der geänderten Temperatur.
    layers["rainfall_annual"] = read("rainfall_annual") * ratio
    layers["snowfall_annual"] = read("snowfall_annual") * ratio
    layers["soil_water_index"] = np.clip(read("soil_water_index") * ratio, 0.0, 1.0)
    log.info("Klima angepasst in %.1f s", time.perf_counter() - started)
    return layers, delta_t, ratio, old_land, new > 0


def write_layer(stem, values):
    meta = json.loads((SRC_DIR / f"{stem}.json").read_text(encoding="utf-8"))
    encoding = meta["encoding"]
    low, high = encoding["encoding_min"], encoding["encoding_max"]
    if values.min() < low or values.max() > high:
        raise ValueError(f"{stem}: Werte {values.min():.1f} bis {values.max():.1f} außerhalb der Kodierung {low} bis {high}")
    raw = np.rint((values - low) / (high - low) * 65535.0).astype(np.uint16)
    Image.fromarray(raw).save(OUT_DIR / f"{stem}.png")
    meta["description"] = meta.get("description", "") + " Adjusted to the current relief by tools/klima.py (T-141)."
    meta["observed_min"], meta["observed_max"] = round(float(values.min()), 2), round(float(values.max()), 2)
    (OUT_DIR / f"{stem}.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


def write_outputs(layers):
    if OUT_DIR.exists():
        shutil.rmtree(OUT_DIR)
    OUT_DIR.mkdir(parents=True)
    for stem, values in layers.items():
        write_layer(stem, values)
    for name in COPIED:
        shutil.copy2(SRC_DIR / name, OUT_DIR / name)
    shutil.copy2(SRC_DIR / "land_mask.png", OUT_DIR / "land_mask.png")
    shutil.copy2(SRC_DIR / "land_mask.json", OUT_DIR / "land_mask.json")
    log.info("%d Ebenen geschrieben nach %s", len(layers), OUT_DIR)


def diverging_image(values, limit, land, path, title, unit_low, unit_high):
    """Blau (negativ) – grau (0) – rot (positiv) an Land, Meer dunkel; Legende rechts."""
    t = np.clip(values / limit, -1.0, 1.0)
    gray = np.array([200, 200, 200], np.float64)
    red, blue = np.array([200, 40, 30], np.float64), np.array([30, 70, 200], np.float64)
    color = np.where(t[..., None] >= 0, gray + (red - gray) * t[..., None], gray + (blue - gray) * -t[..., None])
    image = np.where(land[..., None], color, np.array(ebenen.SEA_COLOR, np.float64))
    entries = [(blue, unit_low), (gray, "unverändert"), (red, unit_high)]
    ebenen.with_legend(image.astype(np.uint8), title, entries).save(path)
    log.info("Bild geschrieben: %s", path)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    try:
        layers, delta_t, ratio, _, land = adjust()
        write_outputs(layers)
        annual_change = layers["temperature_annual_mean"] - read("temperature_annual_mean")
        diverging_image(annual_change, 10.0, land, OUT_TEMPERATURE_IMAGE, "Temperatur (Jahr)", "−10 K und kälter",
                        "+10 K und wärmer")
        diverging_image(np.log2(np.maximum(ratio, 0.01)), 1.0, land, OUT_PRECIPITATION_IMAGE, "Niederschlag (Jahr)", "halb so viel",
                        "doppelt so viel")
    except Exception:
        log.exception("Klima konnte nicht angepasst werden")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
