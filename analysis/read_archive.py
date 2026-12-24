"""Read the published tables and integrate an archived grating profile offline."""

import csv
import hashlib
import math
from pathlib import Path

from quadrature import integral


ROOT = Path(__file__).resolve().parents[1]


def rows(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def verify_catalog():
    entries = rows(ROOT / "catalog.csv")
    paths = set()
    for entry in entries:
        name = entry["file"]
        path = (ROOT / name).resolve()
        if ROOT not in path.parents or name in paths:
            raise ValueError(f"Invalid or repeated table path {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
            raise ValueError(f"Digest mismatch for {name}")
        if len(rows(path)) != int(entry["rows"]):
            raise ValueError(f"Row count mismatch for {name}")
        paths.add(name)
    expected = {p.relative_to(ROOT).as_posix() for directory in ("results", "studies")
                for p in (ROOT / directory).rglob("*.csv")}
    if paths != expected:
        raise ValueError(f"Catalog mismatch {paths ^ expected}")
    print(f"{len(paths)} tables verified")


def power_comparison():
    base = ROOT / "studies" / "01-uniform-gratings"
    comparison = {r["metric"]: r for r in rows(base / "period-count.csv")}
    print("Periods    Upward     Through     Balance residual")
    for periods in (20, 50, 100):
        path = ROOT / "results" / "power_summary.csv" if periods == 20 else (
            base / f"{periods}-periods.csv")
        values = {r["quantity"]: float(r["value"]) for r in rows(path)}
        incoming = values["Pin_abs"]
        up = values["Pup_abs"] / incoming
        through = values["Pth_abs"] / incoming
        outputs = ("Pref_abs", "Pth_abs", "Pup_abs", "Pdown_abs")
        balance = abs(incoming - math.fsum(values[k] for k in outputs)) / incoming
        for name, value in (("upward_efficiency", up), ("transmission_efficiency", through),
                            ("power_balance_error", balance)):
            recorded = float(comparison[name][f"N{periods}"])
            if not math.isclose(value, recorded, abs_tol=1e-9):
                raise ValueError(f"Check archived {name} for N={periods}")
        print(f"{periods:>7}   {up:>7.2%}     {through:>7.2%}       {balance:>7.2%}")


def profile():
    data = rows(ROOT / "studies" / "08-flux-and-projection" / "uniform-profile.csv")
    x = [float(r["ux"]) for r in data]
    p = [float(r["marginal_over_Psrc"]) for r in data]
    if not all(b > a for a, b in zip(x, x[1:])):
        raise ValueError("Direction coordinates must be strictly increasing")
    peak = max(range(len(p)), key=p.__getitem__)
    print(f"Sampled maximum at {float(data[peak]['theta_deg']):.4f} degrees")
    print(f"Integral over ux = {integral(x, p, x[0], x[-1]):.6f} projection units")


if __name__ == "__main__":
    verify_catalog()
    power_comparison()
    profile()
