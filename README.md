# MSS-Capytaine

Version **1.3.0** · [Installation](#installation) · [Python API](#python-api) · [Repository layout](#repository-layout)

MSS-Capytaine is a Python add-on for the [Marine Systems Simulator (MSS)](https://github.com/cybergalactic/MSS), maintained independently of the [Capytaine](https://capytaine.org/) project. It uses the Capytaine boundary-element solver to compute 6-DOF linear potential-flow hydrodynamics and exports the results as the standard MATLAB/Octave `vessel` structure used by MSS.

The project provides an open-source hydrodynamic-data workflow for MSS users without access to commercial potential-flow solvers. Capytaine performs the boundary-element calculations, and this repository includes standalone MATLAB and GNU Octave result viewers. Use MSS to test the export in a preliminary simulation, then build a craft-specific model and simulator.

**License and use.** The original MSS-Capytaine code is available under the [MIT License](LICENSE), including for commercial use. See [License](#license) for the Capytaine adaptation.

**Use at your own risk.** This software is supplied without warranty or guarantee of accuracy, reliability, safety or fitness for a particular purpose. Users are responsible for validating results and ensuring safe application. To the extent permitted by law, the author and contributors accept no liability for accidents, personal injury, property damage or other loss arising from its use. See the [MIT license](LICENSE).

![MATLAB previews of testShip and LAUV Marie: CSV offset sections above their saved Capytaine hull meshes, shown in MSS FSD coordinates.](docs/images/vessel-geometry.png)

Geometry previews from `plotVesselGeometry`: the synthetic surface vessel **testShip** and idealized submerged vehicle **LAUV Marie**. Source offset sections are shown above the saved meshes; red crosses mark the CG. Each column has matching axes for comparison. These are example geometries, not measured hull reconstructions.

**Validation highlight:** For the supplied tanker, Capytaine agrees closely with the WAMIT reference: relative norm differences are **below 0.7% for diagonal added mass, 1.8% for diagonal radiation damping, and 0.7% for complex excitation forces**, over 0.0424–1.8003 rad/s. This is a strong numerical check of the Capytaine-to-MSS workflow. See the [results and interpretation](#tanker-comparison-with-wamit) and the [Python comparison test](tests/compare_tanker_wamit.py).

Supply your own hull geometry through any of four input formats:

| Geometry format | Geometry input | What MSS-Capytaine does |
| --- | --- | --- |
| **CSV — default** | Your own CSV hull-section points | Generates panels using free, open-source software. No commercial software or licence is required. |
| STL | An existing STL triangle mesh in metres and MSS FSD | Reads the panels directly; accepts ASCII and binary STL. |
| MGF | ShipX/VERES MGF hull sections | Clips to the selected draft and generates panels. |
| GDF | WAMIT Geometric Data File containing a hull panel mesh | Loads the panels with Capytaine's native GDF reader, including symmetry. |

MGF, GDF and STL supply geometry, not precomputed added mass, damping or wave-force results. Capytaine computes these results without requiring a commercial ShipX or WAMIT solver.

The [vessel catalogue](vessels/README.md) lists the supplied cases, their geometry formats, and links to the case files and documentation.

Author: Thor I. Fossen

## Guides for new users

- [How to configure a JSON file](How%20to%20configure%20the%20vessel%20JSON%20file.md): create a case, choose CSV, MGF, GDF or STL geometry, enter mass and CG in MSS FSD, and configure frequencies, mesh resolution, and damping.
- [How to generate offset points using AI](How%20to%20generate%20offsets%20points%20using%20AI.md): prepare source material, use a copyable prompt, and check the resulting CSV.

## MSS Toolbox Integration

Each case has a folder `vessels/<case>/` containing `config.json`, its geometry, a README and results after solving. The configuration's `geometry_file` names the source geometry. JSON centers, CSV points, STL vertices, full inertia matrices, exported panels and plots use **MSS FSD: x forward, y starboard, z down**. Python converts MGF and GDF files from their native conventions.

1. **Generate the vessel MAT-file.** Create a case using the [JSON guide](How%20to%20configure%20the%20vessel%20JSON%20file.md), then run `python main.py myVessel`. Review solver warnings and check mesh convergence. Use `plotVesselGeometry('myVessel')` and `plotVesselHydrodynamics('myVessel')` to inspect the mesh and results.
2. **Run preliminary tests in MSS.** Open the case's `config.json` or exported MAT-file in [`SIMhydroVessel`](https://github.com/cybergalactic/MSS/blob/master/CRAFT/SIMhydroVessel.m). Use **Plot hydrodynamics** or **Check MAT-file** to inspect the data, then select **Run simulation** to test the baseline response with the generic `hydroVessel.m` equations.
3. **Build a craft-specific model and simulator.** Use the checked MAT-file in your own `myVessel.m` and `SIMmyVessel.m`. Add the craft's propulsion, actuator dynamics and limits, and guidance, navigation, and control (GNC) for the intended application. Follow the [MSS build guide](https://github.com/cybergalactic/MSS/blob/master/DOCS/BUILD-YOUR-OWN-SIMULATOR.md).

Damping inputs, including `nonlinear_456`, are stored in JSON and exported under `vessel.powerBased`. MATLAB/Octave computes `A_eq`, `B_eq` and the additional viscous damping `Bv` using the Pierson–Moskowitz weighting from Fossen (2025), Eq. (7), with `omega_p = 1.0` rad/s by default. Supply, S175 and tanker use roll damping-ratio increments of 0.1, 0.2 and 0.1 respectively. After a damping-only JSON edit, run `python main.py myVessel --update-damping` and use the refreshed MAT-file in your simulator. The update preserves the frequency-dependent coefficients and RAOs and reuses the existing BEM solution.

### MSS model refinement and validation

The exported mass, added-mass, radiation-damping, restoring, and wave-excitation data define a linear model about the selected equilibrium condition. They are not, by themselves, a validated nonlinear maneuvering model. Experimental data can come from model-basin tests, free-decay tests, captive tests, or full-scale trials; recorded input-output time series can also be used for parameter estimation. The calibration data should cover the operating conditions in which the model will be used.

MSS [`hydroVessel.m`](https://github.com/cybergalactic/MSS/blob/master/CRAFT/hydroVessel.m) shows how to extend this baseline with the velocity-dependent rigid-body and added-mass Coriolis–centripetal matrices, ITTC-1957 quadratic surge resistance, strip-theory cross-flow drag, and quadratic roll, pitch, and yaw damping. The supporting MSS functions include `rbody`, `m2c`, `XuuITTC`, and `crossFlowDrag`. Application models can additionally represent the forces and moments produced by control surfaces, thrusters, and propellers, together with relevant actuator dynamics and limits. These nonlinear terms and their coefficients are modeling assumptions; calibrate them against measurements and validate the complete model on data that were not used for calibration.

MSS-Capytaine converts the Capytaine results to the MSS conventions before export:

- Six degrees of freedom ordered as surge, sway, heave, roll, pitch, and yaw;
- Forward-starboard-down (FSD) body axes;
- Hydrodynamic matrices referenced to the CG;
- Wave headings expressed as MSS propagation directions on the fixed 10° grid;
- Zero vessel speed for the current Capytaine calculation; and
- A full 0°–350° directional set obtained by mirroring the symmetric 0°–180° solution.

The exported `vessel` structure contains:

| Field | Contents |
| --- | --- |
| `main` | Vessel particulars, mass properties, centers, and metacentric heights |
| `MRB` | Rigid-body mass matrix |
| `A` | Zero-, finite-, and infinite-frequency added mass |
| `B` | Potential damping |
| `C` | Hydrostatic restoring matrix |
| `forceRAO` | First-order wave-excitation force RAOs |
| `motionRAO` | First-order motion RAOs computed with potential damping `B` |
| `hydrodynamic_reference` | Reference point for `MRB`, `A`, `B`, `C`, RAOs and wave drift (`'CG'`) |
| `craft_CO_shift_m` | 3×1 vector from CG to the configured GNC origin (CO) in FSD metres |
| `craft_CO_description` | Physical description of the configured CO |
| `r_bG`, `r_bB` | Column vectors from `CO` to CG and CB, respectively, in FSD metres |
| `drift.w`, `drift.coeff{1:3}` | Finite-frequency, signed mean-drift coefficients for surge/sway/yaw per squared wave amplitude |
| `freqs` | Coefficient frequency grid |
| `headings` | Full directional grid |
| `velocities` | Vessel-speed grid, currently `[0]` |
| `powerBased` | Inputs used by MATLAB to compute the constant power-based `Bv` |

Set `craft_CO_shift_m` and `craft_CO_description` in `config.json`. A zero shift places CO at CG. REMUS 100 places CO on the hull centerline 0.02 m above CG. The exporter saves `vessel.r_bG = -vessel.craft_CO_shift_m` and `vessel.r_bB = vessel.main.CB(:) - vessel.main.CG(:) - vessel.craft_CO_shift_m`. `vessel.main.CG` and `vessel.main.CB` locate the centers from the geometry origin. When a controller uses a displaced CO, the equations at CG use the CG-relative lever arms and loads.

For surface vessels, `vessel.main.CF` stores the center of flotation in the same geometry coordinates as `vessel.main.CG` and `vessel.main.CB`. Thus `x_F = CF(1) - CG(1)`. The hydrostatic restoring matrix is constructed as `G35 = G53 = -G33*x_F` and includes the corresponding `G33*x_F^2` contribution in `G55`.

Pre-generated copies of selected cases are included in the MSS [`HYDRO/vessels_capytaine`](https://github.com/cybergalactic/MSS/tree/master/HYDRO/vessels_capytaine) catalog. You need Python and Capytaine to regenerate the hydrodynamic data, but not to load the included `.mat` files in MSS.

## Installation

Use Python 3.11 or later. Both methods below install MSS-Capytaine and all its required Python dependencies automatically, including Capytaine 3.x, NumPy, SciPy, Xarray, and Matplotlib.

Pip installs into the environment used by `python`. You can use an existing environment that allows pip installs or create a virtual environment to keep MSS-Capytaine separate.

### Install from PyPI

MSS-Capytaine is now available on PyPI. Run the command below from any directory. [Package page](https://pypi.org/project/msscapytaine/)

```sh
python -m pip install msscapytaine
```

### Install from a local checkout

To install a version directly from the source, download or clone the MSS-Capytaine repository and run this command from the repository root.

```sh
python -m pip install .
```

For development, use `python -m pip install -e .` so source changes take effect immediately.

### Optional virtual environment

If you choose to create a virtual environment, activate it before running either install command. On macOS and Linux, use these commands.

```sh
python -m venv .venv
source .venv/bin/activate
```

On Windows, use the same creation command, then activate the environment with `.venv\Scripts\Activate.ps1` in PowerShell or `.venv\Scripts\activate.bat` in Command Prompt.

If you created a virtual environment, activate it again in each new terminal where you want to run MSS-Capytaine.

After installing, run `msscapytaine --version` to check that the command is available.

## Quick start

### Create your own vessel

Choose a working directory for your vessel cases, such as a new folder outside the repository. Replace `myVessel` with a new name of your choice.

```sh
msscapytaine --init myVessel
```

This creates a new folder using **testShip** as a template. The original example stays unchanged. If the folder already exists, `--init` stops without overwriting it.

Before solving, edit the two files in `myVessel/`:

1. Replace the sample hull sections in `offset_points.csv` with your own geometry.
2. Update the mass, center of gravity, radii of gyration and solver settings in `config.json`. For STL, MGF or GDF geometry, set `geometry_file` to your filename. See the [configuration guide](How%20to%20configure%20the%20vessel%20JSON%20file.md).

From the directory containing `myVessel/`, run:

```sh
msscapytaine myVessel
```

The solver writes `myVessel/myVessel.mat` and supporting files in `myVessel/results/`. Running it again replaces the computed results. If you change only the damping settings, update the existing MAT-file without repeating the solve:

```sh
msscapytaine myVessel --update-damping
```

### Run a supplied example

Use `msscapytaine --list` to see the examples. In an empty working directory, `msscapytaine testShip` copies the example inputs and solves the case in one step.

The command checks `<case>/config.json` first, then `vessels/<case>/config.json`, then the packaged examples. **Running a supplied case by name from the repository root can overwrite its saved results.** To select a specific configuration, use an explicit path such as `msscapytaine myVessel/config.json`.

You can also use `python -m msscapytaine` with the same arguments. The [repository](https://github.com/cybergalactic/MSS-Capytaine) includes the MATLAB/Octave viewers, Python plotting script and saved results. For external cases, pass the JSON path to the MATLAB viewers. Only the MSS simulation models require MSS.

## Python API

Both functions accept a JSON filename as a string or `pathlib.Path` and return the path to the MAT-file.

```python
import msscapytaine as mss

config = "myVessel/config.json"
mat_file = mss.run(config)

# After editing only the damping settings
mss.update_damping(config)
```

## Running from a GitHub checkout

The original workflow remains available without installing the package. Install the dependencies with `python -m pip install -r requirements.txt`. The examples below use the repository's `vessels/` catalogue.

Run the default surface-vessel calculation from the repository root:

```sh
python main.py
```

`main.py` reads `vessels/testShip/config.json` and writes the main result to `vessels/testShip/testShip.mat`, beside the JSON. Supporting hydrostatics, generated panels and plots are stored under `results/`.

Use `--list` to see the catalogue cases. Run a case by name with `python main.py`:

```sh
python main.py --list
python main.py testShip
python main.py LAUV_marie
python main.py remus100
python main.py blueROV2
python main.py blueROV2Heavy
python main.py otter_55kg
python main.py otter_80kg
python main.py surveyUSV
python main.py supply
python main.py s175
python main.py tanker
python main.py wigley
```

A direct path to another configuration is also accepted:

```sh
python main.py path/to/config.json
```

Run the submerged LAUV Marie case with:

```sh
python main.py LAUV_marie
```

This writes `vessels/LAUV_marie/LAUV_marie.mat`. The case uses NTNU's published 2.15 m length and 34 kg mass for Marie, the published 0.15 m OceanScan LAUV-family diameter, and a documented idealized tapered-cylinder hull. Its finite-frequency grid extends to 9.5 rad/s; 10 rad/s remains the plotting location for the separately computed infinite-frequency result.

To inspect either result, add the MSS-Capytaine MATLAB directory to the MATLAB or GNU Octave path. The result viewers automatically locate and load the generated vessel data.

For `testShip`:

```matlab
addpath('/path/to/MSS-Capytaine/matlab')
plotVesselGeometry('testShip')
plotVesselHydrodynamics('testShip');
```

For `LAUV_marie`:

```matlab
plotVesselGeometry('LAUV_marie')
plotVesselHydrodynamics('LAUV_marie');
```

`plotVesselGeometry` shows source geometry and the saved Capytaine hull mesh in two subplots. It works before solving too, with a message in the mesh subplot until results are available. `plotVesselHydrodynamics` loads the saved vessel structure, computes equivalent matrices and damping from the exported inputs, and draws the RAOs, drift and coefficients directly. A local coupled calculation reports heave, roll and pitch periods for surface vessels; fully submerged vehicles have no hydrostatic heave stiffness, so that calculation is skipped. If a natural-frequency root is not bracketed by the saved frequency grid, the viewer warns and still shows the plots.

## Repository layout

```text
pyproject.toml                  Package metadata, command and public case inputs
main.py                         Run a case directly from the checkout
plot_vessel_mat_file.py         Plot hydrodynamics from a saved MSS vessel MAT-file
src/                            Installed as msscapytaine
  __init__.py                   Public run and update_damping functions
  cli.py                        Shared command-line interface
tests/                          Checks and numerical comparisons
  compare_tanker_wamit.py       Compare saved tanker results with MSS WAMIT
matlab/                         Two public plotting functions
  plotVesselGeometry.m          Source geometry and saved Capytaine mesh
  plotVesselHydrodynamics.m     Saved hydrodynamic results (standalone)
  private/                      Internal source/mesh readers and catalogue lookup
vessels/
  LAUV_marie/
  remus100/
  blueROV2/
  blueROV2Heavy/
  otter_55kg/
  otter_80kg/
  surveyUSV/
  testShip/
  supply/
  s175/
  tanker/
  wigley/
```

Each vessel directory contains `config.json`, the geometry file, a README and the main `<vessel>.mat` result. Supporting output stays in `results/` (or the configured `output_dir`):

```text
supply/
  config.json
  supply.mgf
  supply.mat
  results/
    hydrostatics.json
    generated_hull_panels.mat
    generated_hull_panels.npz
    plots/
```

`output_filename` names the main MAT file beside the JSON; `output_dir` controls only supporting output. The two root-level guides explain configuration and AI-assisted CSV creation.


## Plot geometry and mesh

Geometry uses two rows and one column: source above, saved mesh below, with matching axis limits and linked viewing angles. There are two public MATLAB/Octave plotting functions, both displaying MSS FSD:

| Function | Displays | Needs a completed solve | Needs MSS |
| --- | --- | --- | --- |
| `plotVesselGeometry` | Source geometry (top) and saved Capytaine hull mesh (bottom) | No; mesh shown when available | No |
| `plotVesselHydrodynamics` | Hydrodynamic coefficients, RAOs, mean drift and damping | Yes | No |

Add only `matlab/` to the path; its `private/` support functions are found automatically. Preview source geometry with:

```matlab
addpath('/path/to/MSS-Capytaine/matlab')
plotVesselGeometry('testShip')
plotVesselGeometry('supply')
plotVesselGeometry('tanker')
plotVesselGeometry('wigley')
```

The top subplot needs no solve, result file, Python process or MSS installation. CSV/MGF display hull sections (MGF highlights the wetted portions); GDF/STL display source panels. The JSON CG is marked in red. The bottom subplot reads `generated_hull_panels.mat` from the configured `output_dir` (default `results/`) and shows the saved hull panels, without the internal solver lid. It uses the saved vessel CG when available. Before solving it displays a message instead. After editing geometry or meshing settings, rerun Python to refresh the saved mesh; plotting itself never generates or updates it. A unique vessel name or a JSON path also works. When an extension is missing, the reader identifies the file contents.

The README preview is exported from these same MATLAB plots using [exportGeometryPreview.m](tests/exportGeometryPreview.m). With saved meshes available, regenerate it without a BEM solve:

```matlab
addpath('tests')
exportGeometryPreview()
```

## Plot in Python

After running `main.py`, use Matplotlib to plot the saved MATLAB result:

```sh
python plot_vessel_mat_file.py
python plot_vessel_mat_file.py remus100.mat
python plot_vessel_mat_file.py --heading 90
```

With no filename, the script reads `vessels/testShip/testShip.mat`. For a filename such as `remus100.mat`, it checks the current directory first, then looks for a unique match in the catalogue. If several cases contain that filename, pass the path to the desired file.

The script opens the figures on screen and saves the PNGs in the case's `results/plots/` by default. Add `--no-show` for a save-only run. It includes `mean_drift.png` when the MAT-file contains drift data. Coefficient plots show the infinite-frequency values as separate markers at the `10 rad/s` label. RAO plots use finite frequencies.

You can also pass a path explicitly or choose the output directory with `--output-dir`:

```sh
python plot_vessel_mat_file.py vessels/LAUV_marie/LAUV_marie.mat
python plot_vessel_mat_file.py vessels/LAUV_marie/LAUV_marie.mat --heading 90
```

These figures are saved in `vessels/LAUV_marie/results/plots/`. All six RAO panels use the same frequency limits. At symmetry headings such as 0° and 180°, the sway, roll, and yaw responses are identically zero for a port-starboard symmetric body; their phase is undefined and is labeled as such instead of being plotted on an arbitrary autoscaled frequency axis.

RAO phase figures use the principal interval from -180° to 180°. This maps equivalent 0° and 360° values to the same phase and removes artificial two-pi jumps. Curves are broken at genuine 180° phase reversals, and phase is hidden where the RAO magnitude is negligible, since phase is undefined at a zero response.

## Tanker comparison with WAMIT

**WAMIT is the reference benchmark for the project's 3D potential-flow comparison.** WAMIT and Capytaine both solve three-dimensional radiation and diffraction problems using boundary-element methods. Comparing the same tanker geometry and loading condition provides a direct check of the BEM results and the conversion to MSS conventions.

The [tanker GDF comparison](vessels/tanker/validation/README.md) compares existing Capytaine and MSS WAMIT results at the same CG in MSS FSD, including added mass, radiation damping, and complex force RAOs. Overlay plots and error tables cover 40 finite samples over 0.0424–1.8003 rad/s:

| Compared quantity | Relative norm differences across the six DOFs |
| --- | ---: |
| Diagonal added mass A | 0.31–0.69% |
| Diagonal radiation damping B | 0.49–1.72% |
| Complex excitation-force RAOs, pooling all 36 headings per DOF | 0.09–0.61% |

**The close agreement supports confidence in the solver workflow and the MSS axis, unit, reference-point and phase conversions.** These percentages are norm differences over the stated frequency band, not maximum errors at every sample. This benchmark checks agreement with an independent numerical solver; it does not establish mesh convergence for every vessel or agreement with experiments. The current tanker grid uses rounded WAMIT frequencies, so the comparison includes interpolation. Higher finite frequencies were excluded following mesh-resolution warnings.

Inspect or reproduce the calculation with the [Python comparison test](tests/compare_tanker_wamit.py):

```sh
python tests/compare_tanker_wamit.py
```

It uses saved results and does not rerun either hydrodynamic solver.

## Configuration reference

See [How to configure a JSON file](How%20to%20configure%20the%20vessel%20JSON%20file.md) for the complete field reference, FSD origins and signs, CSV/MGF/GDF/STL selection, submerged depth, damping models with [equations and worked examples](How%20to%20configure%20the%20vessel%20JSON%20file.md#viscous-damping-equations-and-examples), and frequency limits. The solver always uses zero forward speed and the fixed 10-degree heading grid.

### Panel size and the internal lid

`max_panel_radius_m` is optional and means different things for generated and imported geometry. For CSV/MGF section meshes it subdivides large hull panels and, for a surface vessel, also sizes the internal waterplane lid. For a surface STL/GDF it sizes only the lid; the imported wetted-hull panels remain unchanged. A submerged body has no lid, so the field affects a generated CSV hull but has no effect on an imported STL/GDF. Start by omitting it for a new surface STL/GDF and refine the source file itself when the wetted hull is too coarse. The [panel-radius guide](How%20to%20configure%20the%20vessel%20JSON%20file.md#panel-radius-and-lid-resolution) gives the complete selection table and convergence procedure.

## Outputs

Panel MAT and NPZ files store MSS FSD `vertices`, `faces`, and `coordinate_system = MSS_FSD`; MAT faces are one-based and NPZ faces are zero-based. These contain the full hull in body-fixed coordinates without the solver lid or submerged equilibrium-depth translation.

`vessels/testShip/testShip.mat` contains `MRB`, `A`, `B`, `C`, the power-based damping inputs, force and motion RAOs, frequencies, and headings in MSS forward-starboard-down axes at the center of gravity. For a surface vessel, the hydrostatic restoring matrix `C` is confined to the heave, roll, and pitch block. For a fully submerged vehicle, heave waterplane stiffness is zero; `LAUV_marie` has restoring stiffness only in roll and pitch from its assumed vertical CG–CB separation. The exported `vessel.main` structure records the `submerged` flag and nominal `submergenceDepth` used by the free-surface solve.

The coefficient frequency grid includes zero frequency and the infinite-frequency radiation solution, labeled `10 rad/s`. The force and motion RAOs use only the positive finite frequencies below `10 rad/s`. The fixed 19 headings from 0° to 180° in 10° increments are mirrored to the full 36-heading set from 0° to 350° required by MSS.

Every value configured in `omega_rad_s` must be strictly below 10 rad/s. The solver rejects values greater than or equal to 10 because the exporter always reserves and appends 10 rad/s for the separately computed infinite-frequency radiation result.

The results directory also contains `hydrostatics.json` and the generated hull panels in `.mat` and `.npz` formats. The testShip hull and inertia are synthetic demonstration data; numerical accuracy depends on mesh resolution.

## Twin hulls and catamarans

**Monohulls and rigid, port-starboard symmetric catamarans are supported.** Choose the geometry input as follows:

| Input | Catamaran geometry |
| --- | --- |
| CSV offsets | Supply one locally symmetric demi-hull and set `demihull_spacing_m` to the centerline-to-centerline separation. The mesher builds two identical hulls at y = ±spacing/2. |
| STL mesh | Include both hulls at their actual separation in one file, in metres and MSS FSD. |
| WAMIT GDF | Supply the complete assembly, or native symmetry flags that expand to both hulls. |
| ShipX MGF | The current importer handles monohull sections only. |

Use the total vessel mass, combined CG and full-vessel inertia. Both hulls share the same six rigid-body motions, and the panel solve includes their hydrodynamic interaction. Inspect mesh resolution and the internal lid; the open-water gap must remain fluid and must not be covered by artificial hull or lid panels.

The Otter examples use the same assumed physical hull at [55 kg](vessels/otter_55kg) and [80 kg](vessels/otter_80kg) (MSS's 55 kg vessel plus 25 kg payload). Each has its own waterline, equilibrium attitude, CG and full inertia. The 55 kg case finds its changed static heave and trim on the same hull. These are not measured Otter lines or validated wave models. Preview them with `plotVesselGeometry('otter_55kg')` and `plotVesselGeometry('otter_80kg')` before solving.

Asymmetric demi-hulls need complete GDF/STL geometry, with overall port/starboard symmetry for the current heading mirroring. See the [geometry guide](How%20to%20configure%20the%20vessel%20JSON%20file.md#twin-hulls-and-catamarans).

Set the Pierson–Moskowitz frequency parameter in MATLAB/Octave with `plotVesselHydrodynamics('otter_55kg', 1.5)`. This sets `omega_p` to 1.5 rad/s and places the spectral peak at approximately 1.32 rad/s. Omitting the second argument uses `omega_p = 1.0` rad/s. Post-processing reweights the saved A/B data without a Python rerun. See the [JSON and processing guide](How%20to%20configure%20the%20vessel%20JSON%20file.md#what-the-matlaboctave-viewer-computes) for the spectrum formula.

JSON stores linear damping inputs and `nonlinear_456` roll/pitch/yaw multipliers in one place. Surface damping inputs use **`T_126` in seconds** for total surge, sway and yaw velocity-decay targets, together with `delta_zeta_345` for the restored modes. The former `kappa_126` percentage field is rejected with migration instructions. Submerged `T_1236` inputs are unchanged. MATLAB prints specified time constants beside the potential-flow maximum values and stops if a target requires negative additional viscous damping. These are diagonal equivalent-model targets; coupled decay times can differ.

After editing only damping inputs, update the saved MAT metadata without BEM:

```sh
python main.py supply --update-damping
```

Then call `vessel = plotVesselHydrodynamics('supply')` to obtain the processed model and plots. The local helper checks all requested damping targets against their potential-flow maxima and applies the catalogue time constants without calling MSS. Geometry, mass and frequency changes still require the appropriate new solve/export.

## Current scope and limitations

- The calculation is restricted to zero forward speed.
- First-order RAOs are exported alongside diagonal mean-drift coefficients for surge, sway and yaw. Cross-frequency difference-frequency loads are not computed.
- Directional mirroring assumes a port-starboard symmetric rigid vessel.
- Catamaran hulls move together as one rigid vessel; independent hull motions and structural flexibility are outside the current model.
- Zero- and infinite-frequency radiation calculations currently require infinite water depth.
- Mesh convergence and frequency-range convergence must be checked for each new hull.

## Mean-drift export (Chapter 10)

New solves also compute Capytaine far-field diagonal mean drift, using the same potential-flow motion response as the saved first-order RAOs. The MAT layout is:

```matlab
vessel.drift.w(k)                    % Positive finite omega, rad/s
vessel.drift.coeff{j}(k,i,speed_no)   % j=1,2,3: surge, sway, yaw
```

These are real, signed coefficients about CG in MSS FSD. Multiply them by incident **wave amplitude squared**, not wave height squared. Force units are N/m²; yaw units are N m/m². Headings use `vessel.headings` (propagation directions in radians), and `speed_no=1` is zero speed. Zero and infinity markers are excluded. The calculation uses [Capytaine's far-field formulation](https://capytaine.org/stable/theory_manual/theory.html#mean-drift-force); the yaw moment is transferred from the coordinate origin to CG before axis conversion.

Generate, check and plot a case with:

```sh
python main.py testShip
python tests/check_mean_drift.py
python plot_vessel_mat_file.py
```

In MATLAB, `plotVesselHydrodynamics('testShip')` opens two tabbed windows: **Wave loads** contains the six force RAOs and a **Wave drift** tab; **Coefficients** contains **Added mass**, **Potential damping**, **Viscous lateral damping**, and **Viscous longitudinal damping** tabs. The vessel name appears in the window titles rather than the tab labels. GNU Octave uses separate figures. Mean drift is shown when `vessel.drift` is present and retains signed coefficients at every saved heading.

The checker verifies the saved layout, finite grid and heading symmetry. `mean_drift.png` contains three line plots for surge, sway and yaw, with one signed coefficient curve for each of the 36 propagation headings. Solid lines represent 0°–170° and dashed lines 180°–350°; the legend identifies every heading. The RAO `--heading` selection does not limit this all-heading drift figure. Running `python plot_vessel_mat_file.py` updates the figures from the saved MAT file without a BEM solve.

The saved testShip mean-drift export passes the layout, finite-value and heading-symmetry checks over 25 frequencies from 0.01 to 4.5 rad/s and 36 headings. Comparing 0.5° and 1° Kochin sampling gives relative norm differences below 1e-12 for surge/sway and about 0.27% for yaw. Unit checks cover normalization, radiation/motion combination, reference-point translation, fixed-cylinder BEM symmetry and angular resolution, and the complete MAT export/read path. These checks do not establish hull-mesh convergence or experimental accuracy.

`mean_drift_theta_step_deg` optionally sets the Kochin angular spacing (default 0.5°, covering the complete circle with periodic neighbors). Each solve also compares with twice that spacing without an additional BEM solve. `hydrostatics.json` records the three relative norm differences and the program warns above 2%. This checks angular integration, not hull-mesh convergence. High-frequency mean drift is sensitive to mesh errors and cancellation; negative or noisy curves must be investigated rather than clipped. The computation retains source details and adds far-field processing time and memory, but does not solve a separate second-order BEM problem.

Only diagonal mean drift is exported: cross-frequency QTFs and fluctuating difference-frequency loads are excluded. Additional viscous damping and nonlinear MSS damping are not embedded in these coefficients. Damping-only metadata refreshes cannot add drift to an older MAT file; regeneration is required.

## Recommended citation

If you use MSS-Capytaine in your work, please cite the software as:

> Fossen, Thor I. (2026). *MSS-Capytaine* [Computer software]. GitHub. https://github.com/cybergalactic/MSS-Capytaine

BibTeX:

```bibtex
@software{Fossen2026_MSScapytaine,
  author  = {Fossen, Thor I.},
  title   = {MSS-Capytaine},
  year    = {2026},
  url     = "https://github.com/cybergalactic/MSS-Capytaine"
}
```

## License

The original MSS-Capytaine code is distributed under the [MIT License](LICENSE), copyright 2026 Thor I. Fossen. Retain the copyright and license notices in copies or substantial portions of that code.

Capytaine 3.x is a dependency and is licensed under Apache 2.0. The `bounded_lid` routine in [`src/hull_geometry.py`](src/hull_geometry.py) adapts Capytaine 3.0.0's `Mesh.generate_lid` and is distributed under [Apache 2.0](LICENSES/Apache-2.0.txt).

## Related projects

- [MSS](https://github.com/cybergalactic/MSS) — MATLAB and GNU Octave marine systems simulation library.
- [Capytaine](https://github.com/capytaine/capytaine) — Python boundary-element solver for linear potential-flow hydrodynamics.

## MGF supply and S175 workflow

CSV, MGF, GDF and STL are geometry inputs. Capytaine is the hydrodynamic solver for all four supported formats. No commercial solver licence or ShipX result files are required.

The supply and S175 MGF cases use 36 positive finite frequencies through 3.141593 rad/s, with zero- and infinite-frequency radiation computed separately by Capytaine. Local panel refinement limits the hull-panel radius to 0.75 m. Inspect panel resolution and convergence for your application.

```sh
python main.py supply
python main.py s175
```

The supply MAT file has been regenerated on the extended grid with 13,160 hull panels. Its saved matrices and RAOs pass frequency, dimension and finite-value checks. S175 has also been solved with 15,684 hull panels. Its saved data pass the numerical consistency checks and a 60-second first-order simulation with the configured damping settings. This checks implementation consistency, not experimental agreement or mesh convergence. The included supply and S175 results also contain Capytaine mean-drift coefficients. ShipX coefficient tables, roll-tank damping and drift forces are not imported or appended; ShipX numerical comparisons and their reports have been removed.
