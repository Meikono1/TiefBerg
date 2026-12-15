"""Binnengewässer aus Heightmap und Wasserbilanz der Flüsse (T-111); wird von tools/fluesse.py aufgerufen.

Regeln: lore/welt_konfiguration.md Abschnitt 7 (Seen).
  Seen entstehen in Senken der Heightmap (Füllen von der Küste her) ab LAKE_MIN_DEPTH_M Tiefe. Der See wächst vom
  tiefsten Punkt aus, solange der Zufluss die Verdunstung der Seefläche deckt. Reicht er für die ganze Senke, läuft der
  See über und der Fluss fließt weiter (Durchflusssee); sonst endet der Fluss im See (Endsee).
  Gezeichnetes Wasser: Wasserflächen der Heightmap ohne Verbindung zum Ozean (0 m) bleiben immer See. Sie sind der
  Boden ihrer Senke, die immer zählt (auch unter LAKE_MIN_DEPTH_M und LAKE_MIN_KM2); reicht der Zufluss, steigt der
  See darüber hinaus wie jeder andere (Entscheidung 2026-12-03, T-117).
Ergebnis:
  data/world/inland_waters.bin    Kopf + ein Byte je Zelle: 0 = Land, 1 = Ozean, ab 2 = Binnengewässer (Nummer in inland_waters.yaml)
  data/world/inland_waters.yaml  je Binnengewässer: Art, Seespiegel, Fläche, Zu- und Abfluss
  lore/gewaesser.png          Land, Ozean und Binnengewässer nach Art
"""

import heapq
import logging
import struct

import numpy as np
import yaml

import ebenen

log = logging.getLogger("seen")

OUT_NAME = "inland_waters.bin"
MAGIC = b"TBIW"
OUT_TABLE = ebenen.WORLD_DIR / "inland_waters.yaml"
OUT_IMAGE = ebenen.ROOT / "lore" / "gewaesser.png"

LAND, OCEAN, FIRST_LAKE = 0, 1, 2
KIND_OUTFLOW, KIND_ENDORHEIC = "outflow", "endorheic"
KIND_COLORS = {KIND_OUTFLOW: (60, 200, 230), KIND_ENDORHEIC: (230, 120, 60)}
DRAWN_COLOR = (85, 140, 210)   # gezeichnetes Wasser im Bild, darüber hinaus gestiegenes Wasser in der Farbe der Art
LAND_COLOR = (200, 195, 175)

# Annahmen (O - Vorschlag, Abschnitt 7 Seen)
LAKE_MIN_DEPTH_M = 20.0       # Senke zählt erst ab dieser Tiefe unter ihrem Überlauf; flachere laufen einfach durch
LAKE_MIN_KM2 = 500.0          # kleinere Seen liegen unter der Auflösung; ihr Wasser verdunstet trotzdem in der Senke


class Basin:
    """Senke: Zellen (flacher Index), zuerst das gezeichnete Wasser, dann aufsteigend nach Höhe; Überlauf in m;
    Zusatzverdunstung als See. drawn: Zahl der Zellen gezeichneten Wassers, die immer See bleiben."""

    def __init__(self, cells, elevation, spill_m, loss, drawn_mask):
        order = np.lexsort((elevation[cells], ~drawn_mask[cells]))
        self.cells = cells[order]
        self.elevation = elevation[cells][order]
        self.spill_m = float(spill_m)
        self.drawn = int(drawn_mask[cells].sum())
        self.cumulative_loss = np.cumsum(loss[self.cells])

    def fill(self, inflow):
        """Zellen, die bei diesem Zufluss (m³/s) unter Wasser stehen, und ob der See überläuft."""
        count = int(np.searchsorted(self.cumulative_loss, inflow, side="right"))
        if count >= self.cells.size:
            return self.cells, True
        return self.cells[:max(count, self.drawn, 1)], False


def find_basins(elevation, ocean, drawn, loss):
    """Senken auf dem Zielraster: ab LAKE_MIN_DEPTH_M Tiefe oder mit gezeichnetem Wasser. elevation: Oberfläche in m
    (gezeichnetes Wasser 0 m), ocean: von dort wird gefüllt, drawn: gezeichnetes Wasser ohne Verbindung zum Ozean,
    loss: Zusatzverdunstung je Zelle, wenn sie See wäre (m³/s). Gezeichnetes Wasser zählt mit seinem Spiegel (0 m),
    nicht mit dem Mittel der Heightmap-Pixel, und gehört immer zu einer Senke, auch direkt an der Küste (Überlauf 0 m)."""
    elevation = np.where(drawn, 0.0, elevation)
    depth = ebenen.fill_depth(elevation, ocean)
    labels, count = ebenen.label_wrapped(((depth > 0.0) | drawn) & ~ocean)
    flat_labels = labels.ravel()
    order = np.argsort(flat_labels, kind="stable")
    bounds = np.searchsorted(flat_labels[order], np.arange(count + 2))
    flat_elevation, flat_depth, flat_drawn = elevation.ravel(), depth.ravel(), drawn.ravel()
    basins = []
    for label in range(1, count + 1):
        cells = order[bounds[label]:bounds[label + 1]]
        if flat_depth[cells].max() < LAKE_MIN_DEPTH_M and not flat_drawn[cells].any():
            continue
        basins.append(Basin(cells, flat_elevation, (flat_elevation[cells] + flat_depth[cells]).max(), loss.ravel(),
                            flat_drawn))
    covered = sum(basin.drawn for basin in basins)
    if covered != int(drawn.sum()):
        raise ValueError(f"Gezeichnetes Wasser: {int(drawn.sum()) - covered} Zellen liegen in keiner Senke")
    log.info("Senken: %d insgesamt, %d ab %.0f m Tiefe oder mit gezeichnetem Wasser (%d)", count, len(basins),
             LAKE_MIN_DEPTH_M, sum(basin.drawn > 0 for basin in basins))
    return basins


class Lakes:
    """Ergebnis der Wasserbilanz: Zellen je See, Art, Seespiegel; dazu Endsenken, deren Wasser ohne kartierten See
    verdunstet. Endseen und Endsenken kennen ihre ganze Senke (basin), weil deren Wasser vollständig dort endet."""

    def __init__(self, shape):
        self.shape = shape
        self.entries = []          # dict: cells, drawn (Zellen gezeichneten Wassers), basin, kind, level_m, inflow, outflow
        self.dry_sinks = []        # (Zellen, Senke) von Endseen unter LAKE_MIN_KM2 ohne gezeichnetes Wasser

    def terminal(self):
        """(Zellen, in denen das Wasser endet; ganze Senke) für Endseen und trockene Endsenken."""
        endorheic = [(entry["cells"], entry["basin"]) for entry in self.entries if entry["kind"] == KIND_ENDORHEIC]
        return endorheic + self.dry_sinks

    def sink_mask(self):
        """Zellen, in denen das Wasser endet: Endseen und trockene Endsenken."""
        mask = np.zeros(int(np.prod(self.shape)), bool)
        for cells, _ in self.terminal():
            mask[cells] = True
        return mask.reshape(self.shape)

    def passing(self):
        """Seen, deren Wasser weiterfließt (Durchflussseen): Zellen je See."""
        return [entry["cells"] for entry in self.entries if entry["kind"] == KIND_OUTFLOW]


def balance(basins, inflow, loss, area_km2):
    """Seen aus dem Zufluss je Senke (m³/s, gleiche Reihenfolge wie basins)."""
    lakes = Lakes(area_km2.shape)
    flat_area, flat_loss = area_km2.ravel(), loss.ravel()
    for basin, water_in in zip(basins, inflow):
        cells, overflows = basin.fill(water_in)
        if not overflows and basin.drawn == 0 and flat_area[cells].sum() < LAKE_MIN_KM2:
            lakes.dry_sinks.append((cells, basin.cells))
            continue
        level = basin.spill_m if overflows else float(basin.elevation[:cells.size].max())
        outflow = max(float(water_in) - float(flat_loss[cells].sum()), 0.0) if overflows else 0.0
        lakes.entries.append({"cells": cells, "drawn": basin.cells[:basin.drawn], "basin": basin.cells,
                              "kind": KIND_OUTFLOW if overflows else KIND_ENDORHEIC, "level_m": level,
                              "inflow": float(water_in), "outflow": outflow})
    if len(lakes.entries) > 255 - FIRST_LAKE:
        raise ValueError(f"{len(lakes.entries)} Binnengewässer passen nicht in ein Byte")
    return lakes


def route_into_sinks(receiver, lakes, elevation, tie_break):
    """Innerhalb jeder Endsenke fließt alles zum See: Flutung von den Seezellen aus über die Senke (Höhe ohne Rauschen).
    Seezellen bekommen kein Ziel (−1). Außerhalb der Senken bleibt das Fließnetz, wie es ist."""
    height, width = elevation.shape
    result = receiver.copy()
    flat_elevation = elevation.ravel()
    for sinks, basin in lakes.terminal():
        inside = np.zeros(receiver.size, bool)
        inside[basin] = True
        visited = np.zeros(receiver.size, bool)
        heap = []
        for index in sinks:
            visited[index] = True
            result[index] = -1
            heapq.heappush(heap, (flat_elevation[index], tie_break[index], int(index)))
        while heap:
            level, _, index = heapq.heappop(heap)
            y, x = divmod(index, width)
            for dy in (-1, 0, 1):
                ny = y + dy
                if ny < 0 or ny >= height:
                    continue
                for dx in (-1, 0, 1):
                    neighbour = ny * width + (x + dx) % width
                    if visited[neighbour] or not inside[neighbour]:
                        continue
                    visited[neighbour] = True
                    result[neighbour] = index
                    heapq.heappush(heap, (max(flat_elevation[neighbour], level), tie_break[neighbour], neighbour))
        if not visited[basin].all():
            raise ValueError(f"Endsenke mit {basin.size} Zellen: {int((~visited[basin]).sum())} Zellen nicht mit dem See "
                             "verbunden")
    return result


def log_lakes(lakes, area_km2):
    flat_area = area_km2.ravel()
    for kind in (KIND_OUTFLOW, KIND_ENDORHEIC):
        entries = [entry for entry in lakes.entries if entry["kind"] == kind]
        log.info("Seen %s: %d, %.0f km²", kind, len(entries), sum(flat_area[entry["cells"]].sum() for entry in entries))
    for entry in lakes.entries:
        if entry["drawn"].size:
            log.info("Gezeichnetes Wasser %.0f km² → See %s, %.0f km², Spiegel %.0f m, Zufluss %.0f m³/s",
                     flat_area[entry["drawn"]].sum(), entry["kind"], flat_area[entry["cells"]].sum(), entry["level_m"],
                     entry["inflow"])
    log.info("Trockene Endsenken (See unter %.0f km²): %d", LAKE_MIN_KM2, len(lakes.dry_sinks))


def raster(lakes, ocean):
    values = np.where(ocean, OCEAN, LAND).astype(np.uint8).ravel()
    for number, entry in enumerate(lakes.entries, start=FIRST_LAKE):
        values[entry["cells"]] = number
    return values.reshape(ocean.shape)


def write(lakes, ocean, area_km2):
    """inland_waters.bin, inland_waters.yaml und lore/gewaesser.png."""
    values = raster(lakes, ocean)
    height, width = values.shape
    path = ebenen.WORLD_DIR / OUT_NAME
    ebenen.WORLD_DIR.mkdir(parents=True, exist_ok=True)
    with open(path, "wb") as file:
        file.write(MAGIC)
        file.write(struct.pack("<III", ebenen.FORMAT_VERSION, width, height))
        file.write(np.ascontiguousarray(values, np.uint8).tobytes())
    log.info("Raster geschrieben: %s", path)

    flat_area = area_km2.ravel()
    lines = [
        "# Binnengewässer (lore/welt_konfiguration.md Abschnitt 7, Seen). Erzeugt von tools/fluesse.py (tools/seen.py),",
        "# nicht von Hand ändern. Raster: 0 = Land, 1 = Ozean, sonst id. kind: outflow (Senke läuft über),",
        "# endorheic (Fluss endet im See). level_m: Seespiegel über dem Meer. drawn_km2: davon gezeichnetes Wasser der",
        "# Heightmap (0 m), das immer See bleibt.",
        f"raster: {OUT_NAME}",
        "lakes:",
    ]
    lon, lat = ebenen.lon_of_cols(width), ebenen.lat_of_rows(height)
    for number, entry in enumerate(lakes.entries, start=FIRST_LAKE):
        rows, cols = np.divmod(entry["cells"], width)
        lines.append(f"  - {{ id: {number}, kind: {entry['kind']}, level_m: {entry['level_m']:.0f}, "
                     f"area_km2: {flat_area[entry['cells']].sum():.0f}, drawn_km2: {flat_area[entry['drawn']].sum():.0f}, "
                     f"inflow_m3s: {entry['inflow']:.0f}, "
                     f"outflow_m3s: {entry['outflow']:.0f}, lon: {lon[cols].mean():.1f}, lat: {lat[rows].mean():.1f} }}")
    OUT_TABLE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info("Tabelle geschrieben: %s", OUT_TABLE)

    image = np.where(ocean[..., None], np.array(ebenen.SEA_COLOR, np.uint8), np.array(LAND_COLOR, np.uint8)).reshape(-1, 3)
    for entry in lakes.entries:
        image[entry["cells"]] = KIND_COLORS[entry["kind"]]
        image[entry["drawn"]] = DRAWN_COLOR
    for cells, _ in lakes.dry_sinks:
        image[cells] = (150, 110, 90)
    entries = [(LAND_COLOR, "Land"), (ebenen.SEA_COLOR, "Ozean"), (DRAWN_COLOR, "Gezeichnetes Wasser (0 m)"),
               (KIND_COLORS[KIND_OUTFLOW], "Durchflusssee"), (KIND_COLORS[KIND_ENDORHEIC], "Endsee"),
               ((150, 110, 90), "Endsenke ohne See")]
    ebenen.with_legend(image.reshape(height, width, 3), "Gewässer", entries).save(OUT_IMAGE)
    log.info("Bild geschrieben: %s", OUT_IMAGE)


def read_water(width, height):
    """(ozean, binnengewaesser) aus inland_waters.bin; prüft das Raster."""
    values = ebenen.read_raster(OUT_NAME, MAGIC)
    if values.shape != (height, width):
        raise ValueError(f"{OUT_NAME}: {values.shape[1]} × {values.shape[0]} statt {width} × {height}")
    return values == OCEAN, values >= FIRST_LAKE


def read_lake_levels():
    """Nummer des Binnengewässers → Seespiegel in m aus inland_waters.yaml."""
    if not OUT_TABLE.is_file():
        raise FileNotFoundError(f"Quelle fehlt: {OUT_TABLE} (zuerst tools/fluesse.py ausführen)")
    data = yaml.safe_load(OUT_TABLE.read_text(encoding="utf-8")) or {}
    return {entry["id"]: float(entry["level_m"]) for entry in data.get("lakes") or []}
