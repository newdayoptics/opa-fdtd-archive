# A uniform silicon waveguide grating antenna

This snapshot documents a three-dimensional FDTD model from 21 May 2026.
It shows how a forward-propagating fundamental TE mode in a silicon
waveguide couples to a uniform row of silicon nitride teeth. The archive
contains two original Lumerical scripts, a parameter snapshot and one
historical power table.

## Geometry and excitation

The waveguide runs along +x. The silicon core is 500 nm wide and 220 nm
thick. A 50 nm silica spacer separates it from the 300 nm thick silicon
nitride teeth. Each of the 20 periods spans 600 nm. The duty cycle is 0.5,
so each tooth is 300 nm long along x and 2 µm wide along y. The design
length of 12 µm includes the final half-period gap.

The source wavelength is 1550 nm. The model uses fixed refractive indices
of 3.476 for silicon, 1.444 for silica and 2.0 for silicon nitride.

## Reading the archive

| File | Role |
| --- | --- |
| [Build script](../build_grating_antenna_3D.lsf) | Defines the geometry, mode source, mesh and monitors. |
| [Analysis script](../analyze_grating_results.lsf) | Reads five signed monitor fluxes from a solved project and calculates power ratios. |
| [Example parameters](../example/parameters.json) | A transcription of the main settings. The build script defines its parameters inline. |
| [Historical power table](../results/power_summary.csv) | Eighteen scalar readings from the same 20-period case. |

## Using the scripts

Reading the table and parameter file requires only a text editor.
The scripts target Ansys Lumerical FDTD 2026 R1. The software and saved
simulation project are excluded from this archive.

**Use an empty project in a fresh working directory.** The build script
switches to layout mode, deletes all objects in the active project and
saves `grating_antenna_3D_2026R1.fsp` in the working directory. The
default `run_full_simulation = 0` builds and saves the layout only.

The analysis script expects a completed simulation with monitor data
loaded in the active session and a writable `results/` directory.
It writes `results/power_summary.mat`. Field export is disabled by
default. The CSV here is a historical export. The scripts do not
regenerate that CSV directly.

## Interpreting the table

The signed quantities retain the monitor orientation. The ratios use
absolute fluxes. For example, `upward_efficiency` is
`Pup_abs / Pin_abs`, and `directionality` is
`Pup_abs / (Pup_abs + Pdown_abs)`. The historical balance diagnostic is

    abs(Pin_abs - Pref_abs - Pth_abs - Pup_abs - Pdown_abs) / Pin_abs

The finite monitor planes leave a residual of about 3.36% by this
definition. The table describes this geometry and monitor placement only.
The scripts and table were checked against archived files without running
a new simulation.
