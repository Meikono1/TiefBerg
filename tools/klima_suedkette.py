"""Regel 5 von tools/klima.py: Niederschlag der Südkette aus drei Quellen (T-156).

Regeln: lore/welt_konfiguration.md Abschnitt 6 (Klima ans neue Relief, Regel 5). Die Insel der Südkette liegt bei 16–27° N
unter dem subtropischen Hoch; die Zahlen von Lauf 2026-10-23 machen sie fast ganz zur Wüste. Drei Quellen bringen Regen,
jede als Zuschlag in mm je Monat, der mit dem Abstand von ihrer Küste abnimmt (Abstand gegen die Herkunft der Luft,
entlang der Zeile bzw. Spalte gemessen):
  Ost:  Passat aus Osten nimmt über dem Meer Feuchte auf, Ostküste und Hügel dahinter bekommen Regen (ganzjährig,
        Schwerpunkt Sommer).
  Süd:  Sommermonsun, die aufgeheizte Landmasse zieht feuchte Luft vom südlichen Meer an (nur Sommer).
  Nord: Winterregen, im Winter reicht der Westwindgürtel an die Nordküste (nur Winter).
Die Hügel im Osten verstärken den Zuschlag, weil tools/klima.py die Verhältnisse aus Regel 2 danach anwendet.
Wird von tools/klima.py verwendet, kein eigener Aufruf.
"""

import logging

import numpy as np

import ebenen

log = logging.getLogger("klima_suedkette")

# Startpunkt der Insel (welt_konfiguration.md Abschnitt 5; vorher Regel 2 „Südkette grüner“)
SEED = (4.0, 22.0)
# Auf dem Raster hängt die Insel im Nordosten über eine schmale Landbrücke (rund 20° O, 28–29° N) am Ostkontinent.
# Das Gebiet ist deshalb auf einen Rahmen um die Insel begrenzt, ohne die Landbrücke (je Länge von, bis; Breite von, bis).
FRAME = (-25.0, 22.0, 10.0, 31.0)
NECK = (19.0, 23.0, 27.5, 31.0)

# Je Quelle: Jahressumme am Ufer in mm, Abnahme e^(−Abstand / Reichweite) (O - Vorschlag, nach der Vorschau abstimmen)
EAST_MM, EAST_REACH_KM = 200.0, 300.0
SOUTH_MM, SOUTH_REACH_KM = 400.0, 300.0
NORTH_MM, NORTH_REACH_KM = 700.0, 250.0

# Verteilung über die Monate (Januar zuerst, Nordhalbkugel), je Summe 1
MONSOON = np.array([0.0, 0.0, 0.0, 0.02, 0.08, 0.18, 0.25, 0.25, 0.15, 0.05, 0.02, 0.0])
WINTER = np.array([0.20, 0.17, 0.12, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 0.06, 0.17, 0.23])
EAST_SEASON = 0.4 / 12.0 + 0.6 * MONSOON  # 40 % gleichmäßig, 60 % im Sommer


def island(ocean):
    """Zusammenhängendes Land (ohne Ozean, Binnengewässer zählen dazu) um den Startpunkt, in FRAME ohne NECK."""
    height, width = ocean.shape
    lon = ebenen.lon_of_cols(width)[None, :]
    lat = ebenen.lat_of_rows(height)[:, None]
    def box(lon_from, lon_to, lat_from, lat_to):
        return (lon >= lon_from) & (lon <= lon_to) & (lat >= lat_from) & (lat <= lat_to)

    frame = box(*FRAME) & ~box(*NECK)
    labels, _ = ebenen.label_wrapped(~ocean & frame)
    x = int((SEED[0] + 180.0) / 360.0 * width)
    y = int((90.0 - SEED[1]) / 180.0 * height)
    if labels[y, x] == 0:
        raise ValueError(f"Startpunkt der Südkette {SEED} liegt nicht an Land")
    return labels == labels[y, x]


def distance_from_east(ocean, km_x):
    """Abstand in km zur nächsten Ozeanzelle östlich in derselben Zeile (Ost-West umlaufend)."""
    height, width = ocean.shape
    distance = np.full(height, np.inf)
    result = np.empty(ocean.shape)
    for round_no in range(2):  # zweiter Umlauf, damit die Datumsgrenze stimmt
        for col in range(width - 1, -1, -1):
            distance = np.where(ocean[:, col], 0.0, distance + km_x)
            if round_no == 1:
                result[:, col] = distance
    return result


def distance_along_column(ocean, km_y, from_south):
    """Abstand in km zur nächsten Ozeanzelle südlich (from_south) bzw. nördlich in derselben Spalte."""
    height, width = ocean.shape
    distance = np.full(width, np.inf)
    result = np.empty(ocean.shape)
    rows = range(height - 1, -1, -1) if from_south else range(height)
    for row in rows:
        distance = np.where(ocean[row], 0.0, distance + km_y)
        result[row] = distance
    return result


def bonus(ocean, km_x):
    """Zuschlag in mm je Monat (12, Höhe, Breite), außerhalb der Insel 0."""
    km_y = ebenen.KM_PER_DEG * 180.0 / ocean.shape[0]
    area = island(ocean)
    east = np.exp(-distance_from_east(ocean, km_x) / EAST_REACH_KM)
    south = np.exp(-distance_along_column(ocean, km_y, True) / SOUTH_REACH_KM)
    north = np.exp(-distance_along_column(ocean, km_y, False) / NORTH_REACH_KM)
    result = (EAST_MM * EAST_SEASON[:, None, None] * east[None]
              + SOUTH_MM * MONSOON[:, None, None] * south[None]
              + NORTH_MM * WINTER[:, None, None] * north[None])
    result[:, ~area] = 0.0
    yearly = result.sum(0)[area]
    log.info("Regel 5 (Südkette): Insel %d Zellen, Zuschlag im Jahr (5/50/95 %%): %s mm", int(area.sum()),
             np.percentile(yearly, [5, 50, 95]).round(0).tolist())
    return result, area
