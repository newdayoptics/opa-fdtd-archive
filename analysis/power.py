"""Beam width, sidelobes and peak counting. Functions archived on 2026-07-27."""

from __future__ import annotations

import math
import numpy as np


def crossing_position(
    axis: np.ndarray,
    profile: np.ndarray,
    left_index: int,
    right_index: int,
    target: float,
) -> float:
    x0 = float(axis[left_index])
    x1 = float(axis[right_index])
    y0 = float(profile[left_index])
    y1 = float(profile[right_index])
    if y1 == y0:
        return 0.5 * (x0 + x1)
    return x0 + (target - y0) * (x1 - x0) / (y1 - y0)


def fwhm_degrees(direction_coordinate: np.ndarray, profile: np.ndarray) -> float:
    axis = np.asarray(direction_coordinate, dtype=float).reshape(-1)
    values = np.asarray(profile, dtype=float).reshape(-1)
    values = np.nan_to_num(values, nan=0.0, posinf=0.0, neginf=0.0)
    if values.size != axis.size or values.size < 3 or np.max(values) <= 0:
        return math.nan
    values = values / np.max(values)
    peak = int(np.argmax(values))
    left = peak
    while left > 0 and values[left] >= 0.5:
        left -= 1
    right = peak
    while right < values.size - 1 and values[right] >= 0.5:
        right += 1
    if left == 0 and values[left] >= 0.5:
        return math.nan
    if right == values.size - 1 and values[right] >= 0.5:
        return math.nan
    left_u = crossing_position(axis, values, left, left + 1, 0.5)
    right_u = crossing_position(axis, values, right - 1, right, 0.5)
    left_angle = math.degrees(math.asin(max(-1.0, min(1.0, left_u))))
    right_angle = math.degrees(math.asin(max(-1.0, min(1.0, right_u))))
    return abs(right_angle - left_angle)


def nearest_local_minimum(values: np.ndarray, peak: int, direction: int) -> int:
    index = peak + direction
    fallback = peak
    while 1 <= index < values.size - 1:
        fallback = index
        if values[index] <= values[index - 1] and values[index] <= values[index + 1]:
            return index
        index += direction
    return fallback


def sidelobe_db(profile: np.ndarray) -> float:
    values = np.asarray(profile, dtype=float).reshape(-1)
    values = np.nan_to_num(values, nan=0.0, posinf=0.0, neginf=0.0)
    peak_value = float(np.max(values)) if values.size else 0.0
    if values.size < 5 or peak_value <= 0:
        return math.nan
    values = values / peak_value
    peak = int(np.argmax(values))
    left_boundary = nearest_local_minimum(values, peak, -1)
    right_boundary = nearest_local_minimum(values, peak, 1)
    candidates: list[float] = []
    if left_boundary > 0:
        candidates.append(float(np.max(values[:left_boundary])))
    if right_boundary < values.size - 1:
        candidates.append(float(np.max(values[right_boundary + 1 :])))
    if not candidates:
        return math.nan
    return 10.0 * math.log10(max(max(candidates), 1e-15))


def count_high_peaks(intensity: np.ndarray) -> int:
    matrix = np.asarray(intensity, dtype=float)
    matrix = np.nan_to_num(matrix, nan=0.0, posinf=0.0, neginf=0.0)
    maximum = float(np.max(matrix)) if matrix.size else 0.0
    if maximum <= 0 or matrix.ndim != 2:
        return 0
    normalized = matrix / maximum
    peaks: list[tuple[int, int, float]] = []
    for row in range(2, normalized.shape[0] - 2):
        for column in range(2, normalized.shape[1] - 2):
            value = normalized[row, column]
            if value < 0.5:
                continue
            local = normalized[row - 1 : row + 2, column - 1 : column + 2]
            if value >= float(np.max(local)):
                if all((row - r) ** 2 + (column - c) ** 2 > 36 for r, c, _ in peaks):
                    peaks.append((row, column, float(value)))
    return len(peaks)
