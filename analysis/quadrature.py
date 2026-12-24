"""Clipped linear-segment quadrature. Archived 2026-11-12. """

import math


def integral(xs, ys, low, high):
    if not xs[0] <= low < high <= xs[-1]:
        raise ValueError("Requested interval is outside actual direction support")
    pieces = []
    for x0, x1, y0, y1 in zip(xs, xs[1:], ys, ys[1:]):
        lo, hi = max(x0, low), min(x1, high)
        if lo >= hi:
            continue
        if x1 <= x0:
            raise ValueError("Direction coordinate is not strictly increasing")
        slope = (y1 - y0) / (x1 - x0)
        left = y0 + slope * (lo - x0)
        right = y0 + slope * (hi - x0)
        pieces.append((hi - lo) * (left + right) / 2.0)
    if not pieces:
        raise ValueError("Interval has no data")
    return math.fsum(pieces)
