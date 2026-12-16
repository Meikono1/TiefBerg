"""Land und Meer im Raster des Spielfelds (T-081): sagt, ob ein gewähltes Feld Land oder Wasser ist.

Regeln: lore/welt_konfiguration.md Abschnitt 8 (Spielfeld), Design-Referenz Abschnitt 4.
Quellen:
  lore/Version 9 HM.png            Landstand (ebenen.read_surface): Wasser ist, was auf oder unter dem Meeresspiegel liegt
  data/world/inland_waters.bin, .yaml  Seen über dem Meer mit Seespiegel (tools/fluesse.py, tools/seen.py)
Ergebnis:
  data/world/landmask.bin          Ebenen-Datei mit einem Layer „land“ (255 = Land, 0 = Wasser), 8192 × 4096
  lore/landmaske.png               Land und Wasser
Ob Wasser Meer oder Binnengewässer ist, sagt das Raster der Klimazonen; die Maske unterscheidet nur Land und Wasser.
Seen über dem Meer stehen im Raster der Weltdaten (2160 × 1080); in voller Auflösung ist Wasser, was in einer Seezelle
oder bis LAKE_REACH_PX daneben unter dem Spiegel des nächsten Sees liegt und mit dem See zusammenhängt.
Umgekehrt liefert mostly_land() die Seezellen, die in voller Auflösung überwiegend Land sind; tools/klimazonen.py
macht sie im Raster zu Land (Mosaik aus Inseln und Wasser, T-122).

Aufruf aus dem Projektordner:  python tools/landmaske.py
Benötigt numpy, Pillow.
"""

import logging
import sys
import time

import numpy as np
from PIL import Image
from scipy import ndimage

import ebenen
import seen

log = logging.getLogger("landmaske")

OUT_NAME = "landmask.bin"
OUT_MAGIC = b"TBLM"
OUT_IMAGE = ebenen.ROOT / "lore" / "landmaske.png"
WIDTH, HEIGHT = ebenen.HEIGHTMAP_SIZE
LAND_COLOR = (95, 95, 95)
LAKE_REACH_PX = 4.0             # Wasser eines Sees reicht in voller Auflösung höchstens so viele Pixel (rund eine
                                # Rasterzelle, 19 km) über seine Seezellen hinaus, solange es zusammenhängt
LAKE_LAND_SHARE = 0.5           # Seezelle mit so viel Land in voller Auflösung ist im Raster Land (T-122, O - Vorschlag)


def raised_lakes(meters, lakes, levels):
    """Wasser der Seen über dem Meer in voller Auflösung. lakes: Gewässerraster (seen.raster), levels: Nummer → Spiegel."""
    width, height = ebenen.GRID_SIZE
    if lakes.shape != (height, width):
        raise ValueError(f"Gewässerraster: {lakes.shape[1]} × {lakes.shape[0]} statt {width} × {height}")
    table = np.zeros(256, np.float32)
    for number, level in levels.items():
        if level > 0.0:
            table[number] = level
    level = table[lakes]
    core = np.array(Image.fromarray(level).resize((WIDTH, HEIGHT), Image.NEAREST))
    # Spiegel des nächsten Sees; die Reichweite zählt in Pixeln ab den Seezellen. Eine Grenze an den Zellkanten ergäbe an
    # flachen Ufern, deren Gelände um den Spiegel schwankt, ein Schachbrett aus Wasser und Land.
    _, (rows, cols) = ndimage.distance_transform_edt(level <= 0.0, return_indices=True)
    reach = np.array(Image.fromarray(level[rows, cols].astype(np.float32)).resize((WIDTH, HEIGHT), Image.NEAREST))
    near = ndimage.distance_transform_edt(core <= 0.0) <= LAKE_REACH_PX
    candidates = near & (reach > 0.0) & (meters < reach)
    labels, _ = ndimage.label(candidates)
    keep = np.unique(labels[candidates & (core > 0.0)])
    water = np.isin(labels, keep[keep > 0])
    log.info("Seen über dem Meer: %d, %d Pixel Wasser", int((np.array(list(levels.values())) > 0.0).sum()),
             int(water.sum()))
    return water


def build():
    meters = ebenen.read_surface()
    lakes = ebenen.read_raster(seen.OUT_NAME, seen.MAGIC)
    land = (meters > 0.0) & ~raised_lakes(meters, lakes, seen.read_lake_levels())
    area = ebenen.cell_area_km2(HEIGHT, WIDTH)
    log.info("Land: %.1f %% der Fläche (%.1f %% der Pixel)", float(area[land].sum() / area.sum() * 100.0),
             float(land.mean() * 100.0))
    return land


def land_share_on_grid(land):
    """Landanteil je Zelle des Weltdatenrasters (2160 × 1080) aus der Maske in voller Auflösung."""
    width, height = ebenen.GRID_SIZE
    rows = (np.arange(HEIGHT) * height) // HEIGHT
    cols = (np.arange(WIDTH) * width) // WIDTH
    cells = (rows[:, None] * width + cols[None, :]).ravel()
    pixels = np.bincount(cells, minlength=width * height)
    return (np.bincount(cells, land.ravel(), minlength=width * height) / pixels).reshape(height, width)


def mostly_land(lakes):
    """Seezellen (Raster der Weltdaten), die in voller Auflösung zu mindestens LAKE_LAND_SHARE Land sind (T-122).

    Im Raster zählen sie als Land mit eigener Zone, Boden und Pflanzen; für Flüsse und Wasserbilanz bleiben sie Teil
    ihres Sees (inland_waters.bin unverändert, daraus entsteht auch die Maske)."""
    share = land_share_on_grid(build())
    result = lakes & (share >= LAKE_LAND_SHARE)
    area = ebenen.cell_area_km2(*lakes.shape)
    log.info("Seezellen mit Landanteil ab %.0f %%: %d von %d (%.0f km²), werden Land", LAKE_LAND_SHARE * 100.0,
             int(result.sum()), int(lakes.sum()), float(area[result].sum()))
    return result


def write_image(land):
    image = np.where(land[..., None], np.array(LAND_COLOR, np.uint8), np.array(ebenen.SEA_COLOR, np.uint8))
    Image.fromarray(image.astype(np.uint8)).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def main():
    sys.stderr.reconfigure(encoding="utf-8")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(funcName)s: %(message)s")
    started = time.perf_counter()
    log.info("Start Landmaske")
    try:
        land = build()
        ebenen.write_layer_file(OUT_NAME, OUT_MAGIC, [("land", np.where(land, 255, 0).astype(np.uint8))])
        write_image(land)
    except Exception:
        log.exception("Landmaske konnte nicht erzeugt werden")
        return 1
    log.info("Fertig in %.1f s", time.perf_counter() - started)
    return 0


if __name__ == "__main__":
    sys.exit(main())
