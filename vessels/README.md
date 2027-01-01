# Capytaine vessel catalogue

With the [installed package](../README.md#installation), use `msscapytaine --list` to list examples and `msscapytaine --init supply` to copy the supply inputs into a new local folder. Run `msscapytaine supply` to generate the MAT-file. The package includes the configuration and source geometry for each case. Saved results and the viewers are available in the repository.

Each repository folder is named for the vessel or loading case and contains `config.json`, source geometry, a README and the main vessel MAT-file. Supporting hydrostatics, generated panels and plots are stored under `results/` or the configured `output_dir`.

Use `vessels/<case>/_local/` for private CAD files, reference PDFs, and other files specific to your checkout. Git ignores this directory in each vessel case. Keep the geometry referenced by `config.json` with the published case so the hydrodynamic results can be regenerated from a fresh checkout.

| Folder | Geometry | MAT filename |
| --- | --- | --- |
| [testShip](testShip/) | Native CSV offsets | `testShip.mat` |
| [LAUV_marie](LAUV_marie/) | CSV offsets, submerged vehicle | `LAUV_marie.mat` |
| [remus100](remus100/) | CSV offsets, submerged spheroid | `remus100.mat` |
| [blueROV2](blueROV2/) | Prepared STL, submerged open-frame vehicle | `blueROV2.mat` |
| [blueROV2Heavy](blueROV2Heavy/) | Prepared STL, eight-thruster Heavy Configuration | `blueROV2Heavy.mat` |
| [otter_55kg](otter_55kg/) | CSV offsets, approximate twin hull, no payload | `otter_55kg.mat` |
| [otter_80kg](otter_80kg/) | CSV offsets, same hull with 25 kg payload | `otter_80kg.mat` |
| [surveyUSV](surveyUSV/) | CSV offsets, generic shallow-V survey monohull | `surveyUSV.mat` |
| [supply](supply/) | Archived ShipX MGF sections | `supply.mat` |
| [s175](s175/) | Archived ShipX MGF sections | `s175.mat` |
| [tanker](tanker/) | WAMIT GDF panels | `tanker.mat` |
| [wigley](wigley/) | Public STL benchmark | `wigley.mat` |

Every case uses Capytaine. Imported geometry requires no commercial solver licence. CSV is the default workflow for hull offsets.

```sh
python main.py --list
python main.py supply
python main.py s175
```

The Python CLI and MATLAB viewers also accept a unique JSON `body_name` and former case names such as `remus100_csv`. Use the case folder name when several cases share a `body_name`. The Python CLI and geometry viewer also accept paths to `config.json`.

```matlab
addpath('/path/to/MSS-Capytaine/matlab')
plotVesselGeometry('s175')
plotVesselHydrodynamics('s175');
```

JSON contains geometry, loading, frequency, meshing and damping inputs. Derived vessel properties are computed; ShipX coefficient tables, roll-tank damping and drift forces are not appended. Current exports omit unused `vessel.main.S`, `Lwl` and `demihullSpacing`. Hull spacing remains in geometry configuration and the hydrostatics report. The remaining main fields support MSS dynamics, wave generation, loading checks or vessel displays.

All public geometry and results use MSS FSD. MGF/GDF keep their native file conventions and are converted internally. See the [JSON guide](../How%20to%20configure%20the%20vessel%20JSON%20file.md).

Each case defines `craft_CO_shift_m` from CG to the GNC origin and names that point in `craft_CO_description`. A zero shift puts CO at CG. REMUS 100 places CO on the hull centerline 0.02 m above CG.

The MGF cases produce zero-speed data. The solver exports diagonal Capytaine mean drift in `vessel.drift`, included in all supplied vessel MAT files. The testShip case also includes a line plot of the signed coefficients at all 36 headings. Cross-frequency QTFs are not computed.

MATLAB/Octave post-processing uses the Pierson–Moskowitz weighting from Fossen (2025), Eq. (7), with `omega_p = 1.0` rad/s by default. Damping settings are example inputs, checked for nonnegative additional viscous damping at that reference. See the [repository layout](../README.md#repository-layout) for the current vessel folders and output paths.

Geometry readers supply geometry only; Capytaine solves every case. Additional geometry formats can follow the same interface. No ShipX result comparison is required.
