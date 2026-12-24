# Building the historical layouts

These files are design scripts for Ansys Lumerical FDTD. Use a new, disposable project and working directory. Both standalone builders delete the objects in the active layout. Changing a solved project to layout mode discards loaded results.

## Independent starting points

* [2D example](grating_antenna_2D_minimal.lsf) creates a minimal cross section. Its coordinates and monitors are specific to that model.
* [3D example](../build_grating_antenna_3D.lsf) creates the 20-period model. See [model details](../docs/uniform-model.md) for the wavelength, source, material indices and default save behavior.

## Extending the 3D model

1. Open a fresh copy of the 20-period layout for each branch. [Change the period count](update_period_number.lsf) defaults to 50. The [100-period script](update_period_number_N100.lsf) also starts from 20.
2. For the width and cladding variants, first create a writable `grating_N100/model/` directory relative to the Lumerical working directory. Open the 100-period layout and [set the transverse widths](fix_N100_width_0p5.lsf). This sets the silicon waveguide, spacer and teeth to 0.5 µm width.
3. Starting from separate copies of that width-adjusted layout, compare [top-only silica](make_N100_width0p5_topSiO2_model.lsf) with [deposited silica](make_N100_width0p5_depositedSiO2_model.lsf). The latter also fills the gaps. The scripts rely on the original object names.
4. The [flux analysis](../analyze_grating_results.lsf) requires a solved project with its monitors available. Its output is a MAT file. The published CSV tables are archived exports.

The variant scripts modify open projects. The archive contains no saved FSP projects. The fine-mesh power table preserves a separate historical reading. The scripts here do not reconstruct that mesh state.
