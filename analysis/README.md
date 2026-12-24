# Working with the analysis functions

[read_archive.py](read_archive.py) reads the published tables with standard Python. [quadrature.py](quadrature.py) clips each linear interval of the sampled profile before integrating with respect to direction cosine. In the example profile the largest grid sample is at −6.3153° and the integral is 37.383109 in the original projection units. This area depends on the field normalization. It is not an efficiency.

For the other modules use NumPy 2 or later and a compatible SciPy release. The following example uses the archived profile from the repository root.

```python
import numpy as np
from analysis.marginal import peak
from analysis.power import fwhm_degrees

data = np.genfromtxt(
    "studies/08-flux-and-projection/uniform-profile.csv",
    names=True, delimiter=",", encoding="utf-8-sig"
)
x = data["ux"]
power = data["marginal_over_Psrc"]
print(peak(x, power)["theta_deg"])
print(fwhm_degrees(x, power))
```

The first value uses a local log-quadratic peak fit. It can differ from the direction of the largest grid sample. The second value uses the half-height crossings of the sampled profile.

| Module | Source date | Purpose |
| --- | --- | --- |
| [power.py](power.py) | 2026-07-27 | Interpolated crossings, beam width and sidelobe diagnostics |
| [maxima.py](maxima.py) | 2026-09-09 | Local maxima and peak refinement on sampled angular grids |
| [marginal.py](marginal.py) | 2026-09-29 | Transverse integration of an intensity grid, peak fitting and angular windows |
| [dispersion.py](dispersion.py) | 2026-10-07 | Centered line fit and residuals |
| [quadrature.py](quadrature.py) | 2026-11-12 | Piecewise-linear integration on a clipped interval |

The five modules preserve selected historical function bodies. Their imports are limited to the packages needed by those routines. The catalog reader is an archive utility added for this release. Field generation, workstation control and solver automation are outside this selection.
