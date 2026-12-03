"""Land und Meer im Raster des Spielfelds (T-081): sagt, ob ein gewähltes Feld Land oder Wasser ist.

Regeln: lore/welt_konfiguration.md Abschnitt 8 (Spielfeld), Design-Referenz Abschnitt 4.
Quellen:
  lore/Version 8 HM.png            Heightmap (ebenen.HEIGHTMAP): Wasser ist, was auf oder unter dem Meeresspiegel liegt
  data/world/gewaesser.bin, .yaml  Seen über dem Meer mit Seespiegel (tools/fluesse.py, tools/seen.py)
Ergebnis:
  data/world/landmaske.bin         Ebenen-Datei mit einem Layer „land“ (255 = Land, 0 = Wasser), 8192 × 4096
  lore/landmaske.png               Land und Wasser
Ob Wasser Meer oder Binnengewässer ist, sagt das Raster der Klimazonen; die Maske unterscheidet nur Land und Wasser.
Seen über dem Meer stehen im Raster der Weltdaten (2160 × 1080); in voller Auflösung ist Wasser, was in einer Seezelle
oder bis eine Zelle daneben unter dem Seespiegel liegt und mit dem See zusammenhängt.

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

OUT_NAME = "landmaske.bin"
OUT_MAGIC = b"TBLM"
OUT_IMAGE = ebenen.ROOT / "lore" / "landmaske.png"
WIDTH, HEIGHT = ebenen.HEIGHTMAP_SIZE
LAND_COLOR = (95, 95, 95)


def raised_lakes(meters):
    """Wasser der Seen über dem Meer in voller Auflösung."""
    width, height = ebenen.GRID_SIZE
    lakes = ebenen.read_raster(seen.OUT_NAME, seen.MAGIC)
    if lakes.shape != (height, width):
        raise ValueError(f"{seen.OUT_NAME}: {lakes.shape[1]} × {lakes.shape[0]} statt {width} × {height}")
    levels = seen.read_lake_levels()
    table = np.zeros(256, np.float32)
    for number, level in levels.items():
        if level > 0.0:
            table[number] = level
    level = table[lakes]
    core = np.array(Image.fromarray(level).resize((WIDTH, HEIGHT), Image.NEAREST))
    reach = np.array(Image.fromarray(ndimage.maximum_filter(level, size=3, mode=("nearest", "wrap")))
                     .resize((WIDTH, HEIGHT), Image.NEAREST))
    candidates = (reach > 0.0) & (meters < reach)
    labels, _ = ndimage.label(candidates)
    keep = np.unique(labels[candidates & (core > 0.0)])
    water = np.isin(labels, keep[keep > 0])
    log.info("Seen über dem Meer: %d, %d Pixel Wasser", int((np.array(list(levels.values())) > 0.0).sum()),
             int(water.sum()))
    return water


def build():
    meters = ebenen.read_heightmap()
    land = (meters > 0.0) & ~raised_lakes(meters)
    area = ebenen.cell_area_km2(HEIGHT, WIDTH)
    log.info("Land: %.1f %% der Fläche (%.1f %% der Pixel)", float(area[land].sum() / area.sum() * 100.0),
             float(land.mean() * 100.0))
    return land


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
