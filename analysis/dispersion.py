"""Centered least-squares line fit for dispersion checks. Functions archived on 2026-10-07."""

from __future__ import annotations

import numpy as np


def line_fit(x, y):
    """Center x for numerical stability; equally weighted points, no confidence."""
    x = np.asarray(x, dtype=float); y = np.asarray(y, dtype=float)
    origin = float(x.mean()); scale = float(np.ptp(x))
    if x.size < 2 or scale <= 0 or not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError('Invalid fit coordinates')
    design = np.column_stack(((x-origin)/scale, np.ones(x.size)))
    coefficients = np.linalg.lstsq(design, y, rcond=None)[0]
    slope = float(coefficients[0]/scale)
    prediction = design@coefficients; residual = y-prediction
    return dict(slope=slope, intercept=float(coefficients[1]-slope*origin),
                residuals=residual.tolist(), residual_rms=float(np.sqrt(np.mean(residual**2))),
                residual_max=float(np.max(np.abs(residual))), point_count=int(x.size))
