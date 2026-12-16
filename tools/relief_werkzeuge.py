"""Bausteine des Reliefwerkzeugs (T-113): Rauschen, Senken füllen, Abflussnetz und Erosion.

Regeln: lore/welt_konfiguration.md Abschnitt 4 (Relief aus der Absichtskarte).
Alle Raster sind Nord zuerst, Ost-West umlaufend, Nord- und Südrand offen. Rechenintensive Teile laufen mit numba.
"""

import logging

import numba
import numpy as np
from scipy import ndimage

import ebenen

log = logging.getLogger("relief_werkzeuge")

# Nachbarn (Zeile, Spalte) in fester Reihenfolge
NEIGHBOR_DY = np.array([-1, -1, -1, 0, 0, 1, 1, 1], np.int64)
NEIGHBOR_DX = np.array([-1, 0, 1, -1, 1, -1, 0, 1], np.int64)


# ---------------------------------------------------------------- Rauschen

def octave_noise(shape, sigma, rng):
    """Eine Oktave: geglättetes Rauschen, Mittel 0, Std 1, Ost-West umlaufend."""
    return ebenen.smooth_noise(shape, sigma, rng).astype(np.float32)


def warp(field, rng, sigma, amount_px):
    """Verzerrt ein Feld mit zwei groben Rauschfeldern (Domain-Warp); bricht gerade Strukturen auf."""
    rows, cols = field.shape
    dy = octave_noise(field.shape, sigma, rng) * amount_px
    dx = octave_noise(field.shape, sigma, rng) * amount_px
    yy, xx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    coords = np.stack([np.clip(yy + dy, 0, rows - 1), (xx + dx) % cols])
    return ndimage.map_coordinates(field, coords, order=1, mode="grid-wrap").astype(np.float32)


def fbm(shape, sigmas, rng, gain=0.5):
    """Summe mehrerer Oktaven, grob zuerst; Ergebnis etwa Mittel 0, Std 1."""
    total = np.zeros(shape, np.float32)
    amplitude, norm = 1.0, 0.0
    for sigma in sigmas:
        total += amplitude * octave_noise(shape, sigma, rng)
        norm += amplitude ** 2
        amplitude *= gain
    return total / np.float32(np.sqrt(norm))


def ridged(shape, sigmas, rng, gain=0.55):
    """Kammrauschen (ridged multifractal), 0 … 1: schmale, verzweigte Grate, feinere Oktaven folgen den groben."""
    total = np.zeros(shape, np.float32)
    weight = np.ones(shape, np.float32)
    amplitude, norm = 1.0, 0.0
    for sigma in sigmas:
        signal = (1.0 - np.minimum(np.abs(octave_noise(shape, sigma, rng)) / 2.0, 1.0)) ** 2
        signal *= weight
        weight = np.clip(signal * 2.0, 0.0, 1.0)
        total += amplitude * signal
        norm += amplitude
        amplitude *= gain
    return total / np.float32(norm)


def normalized(field, where, low=2.0, high=98.0):
    """Streckt ein Feld so, dass es innerhalb von where von 0 (Perzentil low) bis 1 (Perzentil high) reicht."""
    if not where.any():
        return np.clip(field, 0.0, 1.0)
    lo, hi = np.percentile(field[where], [low, high])
    return np.clip((field - lo) / max(float(hi - lo), 1e-6), 0.0, 1.0).astype(np.float32)


def smoothstep(x):
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


# ---------------------------------------------------------------- Abfluss und Erosion (numba)

@numba.njit(cache=True)
def _before(keys, values, a, b):
    """Heap-Ordnung: zuerst nach Höhe, bei gleicher Höhe nach Zellnummer. Ohne die feste Auflösung hinge die Reihenfolge
    gleich hoher Zellen (Ebenen, gefüllte Senken) vom ganzen Heap ab, und eine Reliefänderung an einer Stelle verschöbe
    Abfluss und Erosion in Ebenen auf der ganzen Welt (T-157)."""
    return keys[a] < keys[b] or (keys[a] == keys[b] and values[a] < values[b])


@numba.njit(cache=True)
def _heap_push(keys, values, size, key, value):
    i = size
    keys[i] = key
    values[i] = value
    while i > 0:
        parent = (i - 1) // 2
        if not _before(keys, values, i, parent):
            break
        keys[parent], keys[i] = keys[i], keys[parent]
        values[parent], values[i] = values[i], values[parent]
        i = parent
    return size + 1


@numba.njit(cache=True)
def _heap_pop(keys, values, size):
    key, value = keys[0], values[0]
    size -= 1
    keys[0], values[0] = keys[size], values[size]
    i = 0
    while True:
        left, right, smallest = 2 * i + 1, 2 * i + 2, i
        if left < size and _before(keys, values, left, smallest):
            smallest = left
        if right < size and _before(keys, values, right, smallest):
            smallest = right
        if smallest == i:
            break
        keys[smallest], keys[i] = keys[i], keys[smallest]
        values[smallest], values[i] = values[i], values[smallest]
        i = smallest
    return key, value, size


@numba.njit(cache=True)
def fill_and_route(z, outlet, step_x, step_y, epsilon):
    """Füllt Senken von den Abflüssen (Meer) her und bestimmt den Empfänger jeder Zelle.

    Ergebnis: gefüllte Höhe, Empfänger (flacher Index, Abfluss = sich selbst), Abstand zum Empfänger (km) und die
    Reihenfolge, in der die Zellen erreicht wurden (Empfänger stets vor Spender).
    """
    rows, cols = z.shape
    count = rows * cols
    filled = np.empty(count, np.float64)
    receiver = np.empty(count, np.int64)
    distance = np.ones(count, np.float64)
    order = np.empty(count, np.int64)
    done = np.zeros(count, np.bool_)
    keys = np.empty(count, np.float64)
    values = np.empty(count, np.int64)
    size = 0
    flat = z.ravel()
    outlet_flat = outlet.ravel()
    for i in range(count):
        if outlet_flat[i]:
            filled[i] = flat[i]
            receiver[i] = i
            done[i] = True
            size = _heap_push(keys, values, size, flat[i], i)
    position = 0
    while size > 0:
        level, i, size = _heap_pop(keys, values, size)
        order[position] = i
        position += 1
        row, col = i // cols, i % cols
        for k in range(8):
            r = row + NEIGHBOR_DY[k]
            if r < 0 or r >= rows:
                continue
            c = (col + NEIGHBOR_DX[k]) % cols
            j = r * cols + c
            if done[j]:
                continue
            done[j] = True
            filled[j] = max(flat[j], level + epsilon)
            receiver[j] = i
            dx = step_x[row] * NEIGHBOR_DX[k]
            dy = step_y * NEIGHBOR_DY[k]
            distance[j] = np.sqrt(dx * dx + dy * dy)
            size = _heap_push(keys, values, size, filled[j], j)
    return filled.reshape(rows, cols), receiver, distance, order[:position]


@numba.njit(cache=True)
def drainage_area(receiver, order, cell_area):
    area = cell_area.copy()
    for n in range(order.shape[0] - 1, -1, -1):
        i = order[n]
        r = receiver[i]
        if r != i:
            area[r] += area[i]
    return area


@numba.njit(cache=True)
def stream_power(z, receiver, distance, order, area, erodibility, exponent):
    """Implizite Flusserosion (Stromleistung, n = 1): z_i ← (z_i + F · z_r) / (1 + F), F = K · A^m / Abstand."""
    flat = z.ravel()
    erodibility_flat = erodibility.ravel()
    for n in range(order.shape[0]):
        i = order[n]
        r = receiver[i]
        if r == i:
            continue
        factor = erodibility_flat[i] * area[i] ** exponent / distance[i]
        lowered = (flat[i] + factor * flat[r]) / (1.0 + factor)
        if lowered < flat[i]:
            flat[i] = max(lowered, flat[r])


def diffuse(z, land, rate):
    """Hangabtrag als Diffusion (explizit, Ost-West umlaufend); nur Land ändert sich."""
    padded = np.pad(z, ((1, 1), (0, 0)), mode="edge")
    laplace = (padded[:-2] + padded[2:] + np.roll(z, 1, axis=1) + np.roll(z, -1, axis=1) - 4.0 * z)
    return np.where(land, z + rate * laplace, z)


def erode(z, land, iterations, erodibility, exponent, diffusion, cell_km):
    """Erosion auf dem ganzen Raster; Meer ist Abfluss und bleibt unverändert. Gibt die erodierte Höhe zurück."""
    rows, cols = z.shape
    lat = np.radians(ebenen.lat_of_rows(rows))
    step_x = (cell_km * np.cos(lat)).astype(np.float64)
    cell_area = np.repeat(step_x * cell_km, cols).astype(np.float64)
    outlet = ~land
    surface = z.astype(np.float64)
    for iteration in range(iterations):
        filled, receiver, distance, order = fill_and_route(surface, outlet, step_x, cell_km, 1e-3)
        if order.shape[0] != rows * cols:
            raise RuntimeError(f"Abflussnetz unvollständig: {order.shape[0]} von {rows * cols} Zellen erreicht")
        area = drainage_area(receiver, order, cell_area)
        surface = filled.copy()
        stream_power(surface, receiver, distance, order, area, erodibility.astype(np.float64), exponent)
        surface = diffuse(surface, land, diffusion)
        if iteration % 10 == 0 or iteration == iterations - 1:
            log.info("Erosion %d/%d: Landhöhe Mittel %.0f m, größtes Einzugsgebiet %.0f km²", iteration + 1,
                     iterations, float(surface[land].mean()), float(area.max()))
    return surface.astype(np.float32), area.reshape(rows, cols).astype(np.float32)
