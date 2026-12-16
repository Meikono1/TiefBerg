"""Köppen-Geiger-Einteilung aus Monatswerten der Klimadaten (T-114).

Regeln: lore/welt_konfiguration.md Abschnitt 5, Regel 8 (Regenwald Ost) und Regel 9 (Relief, T-141).
Quellen (2048 x 1024):
  lore/world/climate-adjusted/temperature_month_01..12  Monatsmittel der Temperatur in °C (tools/klima.py)
  lore/world/climate-adjusted/precipitation_month_01..12  Monatsniederschlag in mm (tools/klima.py)
  lore/world/climate-data/…_month_…                    dieselben Werte von Lauf 2026-10-23, nur für den Vergleich
                                                       vorher/nachher in Regel 9
Ergebnis: Köppen-Code je Zelle; Grenzwerte nach Köppen-Geiger (C ab über 0 °C im kältesten Monat).
Bei Sommer- und Wintertrockenheit zugleich gilt Wintertrockenheit (w vor s); so trifft die Einteilung
die Klassen desselben Laufs (climate_class.png) zu 96 %.

Wird von tools/klimazonen.py verwendet, kein eigener Aufruf.
"""

import logging

import numpy as np
from PIL import Image

import ebenen
import fluesse

log = logging.getLogger("koeppen_monate")

GRID_WIDTH, GRID_HEIGHT = 2048, 1024  # Raster der Klimadaten
MONTHS = range(1, 13)
SUMMER_MONTHS_NORTH = range(3, 9)  # April bis September (Index 3..8); im Süden die übrigen sechs
TROPICAL_MIN_C = 18.0
TEMPERATE_MIN_C = 0.0
POLAR_MAX_C = 10.0
HOT_ARID_MEAN_C = 18.0
WARM_SUMMER_C = 22.0
VERY_COLD_WINTER_C = -38.0
RAINFOREST_DRIEST_MM = 60.0
SUMMER_DRY_MM = 40.0


def read_months(directory):
    """Liest Temperatur und Niederschlag aller zwölf Monate auf dem Raster der Klimadaten."""
    temperature = np.stack([fluesse.read_climate(directory / f"temperature_month_{m:02d}", GRID_WIDTH, GRID_HEIGHT)
                            for m in MONTHS]).astype(np.float64)
    precipitation = np.stack([fluesse.read_climate(directory / f"precipitation_month_{m:02d}", GRID_WIDTH, GRID_HEIGHT)
                              for m in MONTHS]).astype(np.float64)
    log.info("Monatswerte gelesen aus %s: Temperatur %.1f bis %.1f °C, Monatsniederschlag bis %.0f mm",
             directory.name, temperature.min(), temperature.max(), precipitation.max())
    return temperature, precipitation


def classify(temperature, precipitation):
    """Köppen-Code je Zelle (Array aus Strings). temperature/precipitation: (12, Höhe, Breite), Norden zuerst."""
    months, height, width = temperature.shape
    if months != 12 or precipitation.shape != temperature.shape:
        raise ValueError(f"Monatswerte passen nicht: {temperature.shape} / {precipitation.shape}")
    lat = 90.0 - (np.arange(height) + 0.5) * 180.0 / height
    north = np.broadcast_to((lat >= 0)[:, None], (height, width))
    summer = np.stack([north if m in SUMMER_MONTHS_NORTH else ~north for m in range(12)])

    t_min, t_max, t_mean = temperature.min(0), temperature.max(0), temperature.mean(0)
    p_year = precipitation.sum(0)
    p_summer = np.where(summer, precipitation, 0.0).sum(0)
    p_winter = p_year - p_summer
    summer_driest = np.where(summer, precipitation, np.inf).min(0)
    summer_wettest = np.where(summer, precipitation, -np.inf).max(0)
    winter_driest = np.where(~summer, precipitation, np.inf).min(0)
    winter_wettest = np.where(~summer, precipitation, -np.inf).max(0)
    driest = precipitation.min(0)
    # Trockengrenze P_th = 2 · T, + 14 bei ausgeglichenem, + 28 bei sommerlichem Niederschlag; trocken unter 10 · P_th mm
    threshold = np.where(p_winter >= 0.7 * p_year, 2 * t_mean,
                         np.where(p_summer >= 0.7 * p_year, 2 * t_mean + 28, 2 * t_mean + 14))

    polar = t_max < POLAR_MAX_C
    arid = ~polar & (p_year < 10 * threshold)
    tropical = ~polar & ~arid & (t_min >= TROPICAL_MIN_C)
    temperate = ~polar & ~arid & ~tropical & (t_min > TEMPERATE_MIN_C)
    continental = ~polar & ~arid & ~tropical & ~temperate

    codes = np.full((height, width), "", dtype="<U3")
    codes[polar] = np.where(t_max[polar] > 0, "ET", "EF")
    desert = p_year < 5 * threshold
    hot = t_mean >= HOT_ARID_MEAN_C
    codes[arid] = np.where(desert, np.where(hot, "BWh", "BWk"), np.where(hot, "BSh", "BSk"))[arid]
    rainforest = driest >= RAINFOREST_DRIEST_MM
    monsoon = driest >= 100.0 - p_year / 25.0
    dry_summer = (summer_driest < RAINFOREST_DRIEST_MM) & (summer_driest < winter_driest)
    codes[tropical] = np.where(rainforest, "Af", np.where(monsoon, "Am", np.where(dry_summer, "As", "Aw")))[tropical]

    winter_dry = winter_driest < summer_wettest / 10.0
    summer_dry = (summer_driest < SUMMER_DRY_MM) & (summer_driest < winter_wettest / 3.0)
    second = np.where(winter_dry, "w", np.where(summer_dry, "s", "f"))
    warm_months = (temperature >= 10.0).sum(0)
    third = np.where(t_max >= WARM_SUMMER_C, "a", np.where(warm_months >= 4, "b", "c"))
    third_continental = np.where((third == "c") & (t_min < VERY_COLD_WINTER_C), "d", third)
    codes[temperate] = np.char.add(np.char.add("C", second), third)[temperate]
    codes[continental] = np.char.add(np.char.add("D", second), third_continental)[continental]

    if (codes == "").any():
        raise ValueError(f"{int((codes == '').sum())} Zellen ohne Köppen-Klasse")
    return codes


def to_numbers(codes, numbers, width, height):
    """Köppen-Codes → Nummern (wie climate_classes.json), per nächstem Nachbarn aufs Zielraster gebracht."""
    unknown = sorted(set(np.unique(codes).tolist()) - set(numbers))
    if unknown:
        raise ValueError(f"Köppen-Codes ohne Nummer: {unknown}")
    values = np.zeros(codes.shape, np.uint8)
    for code in np.unique(codes):
        values[codes == code] = numbers[code]
    return np.array(Image.fromarray(values).resize((width, height), Image.NEAREST))


def classes_on_grid(numbers, width, height):
    """Köppen-Nummern aus den angepassten Monatswerten (tools/klima.py) auf dem Zielraster."""
    codes = classify(*read_months(ebenen.CLIMATE_DIR))
    log.info("Köppen aus Monatswerten: %d Klassen, Raster %d x %d", len(np.unique(codes)), width, height)
    return to_numbers(codes, numbers, width, height)


def relief_changes(numbers, width, height):
    """Regel 9: Köppen-Nummern vor (Lauf 2026-10-23) und nach der Anpassung ans Relief, beide aus Monatswerten.
    Ergebnis (vorher, nachher) auf dem Zielraster; wo sie sich unterscheiden, hat das neue Relief die Klasse geändert."""
    before = classify(*read_months(ebenen.CLIMATE_SOURCE_DIR))
    after = classify(*read_months(ebenen.CLIMATE_DIR))
    log.info("Regel 9: Klasse aus Monatswerten geändert in %d von %d Zellen", int((before != after).sum()), before.size)
    return to_numbers(before, numbers, width, height), to_numbers(after, numbers, width, height)
