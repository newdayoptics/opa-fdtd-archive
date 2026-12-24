# Optical phased arrays · FDTD grating studies

**Newday Optics** · Silicon waveguides and silicon nitride grating antennas · May–November 2026

How do the dimensions of a grating change where light goes? Start with a 20-period antenna, compare it with two longer gratings, then follow the power and angular measurements through changes in cladding, mesh spacing and monitor placement.

**[Explore the interactive project site ↗](https://newdayoptics.github.io/opa-fdtd-archive/)** · [Model and dimensions](docs/uniform-model.md) · [All 53 tables](catalog.csv) · [Simulation scripts](models/) · [Python analysis](analysis/)

![Two archived sweeps showing upward power versus tooth height and peak angle versus grating period for two widths](docs/sweeps.png)

Each panel represents a separate study. Lines connect the archived samples. [Height data](studies/02-power-and-symmetry/tooth-height.csv) · [Period data](studies/04-geometry-and-cladding/period-scan.csv)

## Try it offline

From the root of a checkout, run the following command with Python 3.9 or later. The reader uses only the standard library and writes no simulation files.

```sh
python -B analysis/read_archive.py
```

The reader verifies the SHA-256 and row count of each CSV in the catalog, recomputes three power ratios from signed-monitor exports and integrates a separate 1,601-point longitudinal profile.

| Uniform grating | Upward fraction | Through fraction | Power balance residual |
| --- | ---: | ---: | ---: |
| [20 periods](results/power_summary.csv) | 5.17% | 87.31% | 3.36% |
| [50 periods](studies/01-uniform-gratings/50-periods.csv) | 11.72% | 71.48% | 7.42% |
| [100 periods](studies/01-uniform-gratings/100-periods.csv) | 20.10% | 51.39% | 12.40% |

The longer layouts send more power through the upward monitor. The balance residual also grows. The [six-face records](studies/02-power-and-symmetry/signed-box-flux.csv) show how the accounting changed when lateral flux was recorded. Monitor coverage and geometry differ between studies.

## Explore the archive

| Study | Question | Tables |
| --- | --- | ---: |
| [Uniform gratings](studies/01-uniform-gratings/) | What changes with 20, 50 and 100 periods? | 8 |
| [Power and symmetry](studies/02-power-and-symmetry/) | How much power escapes the monitor box? | 6 |
| [Angular response](studies/03-angular-response/) | How does the definition of pointing affect the angle? | 4 |
| [Geometry and cladding](studies/04-geometry-and-cladding/) | How do duty cycle, width, cladding and pitch affect direction? | 6 |
| [Discretization](studies/05-discretization/) | How do mesh and time settings shift the reported peak? | 8 |
| [Sampling and registration](studies/06-sampling-and-registration/) | How sensitive are results to vertical registration? | 7 |
| [Cross-platform reproduction](studies/07-reproduction/) | Which measurements reproduce on a second workstation? | 8 |
| [Flux and projection](studies/08-flux-and-projection/) | How do flux orientation and angular resolution affect the result? | 6 |

## What the archive contains

The [3D builder](build_grating_antenna_3D.lsf) defines its own parameters. The [example configuration](example/parameters.json) records them for inspection. The [analysis script](analyze_grating_results.lsf) reads a solved project. Use a disposable working directory for Lumerical scripts because some clear the active layout or save a project. See the [order of operations](models/README.md).

The catalog dates refer to source snapshots in China Standard Time, including copies of older results reused in later studies. Its descriptions distinguish estimates, parameter sweeps and repeat analyses. Table rows can refer to the same field at several integration resolutions. The release materials and Git commits were prepared later.

This selection covers source files dated 11 May through 13 November 2026, with a cutoff before 15 November. It omits proprietary solver software, project binaries, raw field volumes, operational logs, manuscripts and subsequent design work.

## License

The [MIT license](LICENSE) applies to the Python and Lumerical source files (`*.py`, `*.lsf`) in this repository. All rights in the datasets, example configuration, figures and documentation are reserved by their respective owners. They are excluded from the MIT grant.
