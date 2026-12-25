# Capytaine vessel catalogue

Vessels are listed directly by name, followed by their geometry format. Each folder contains `config.json`, source geometry, a README and the main vessel MAT file. Supporting hydrostatics, generated panels and plots are stored under `results/` (or the configured `output_dir`).

Use `vessels_capytaine/<case>/_local/` for private CAD files, reference PDFs, and other files specific to your checkout. Git ignores this directory in each vessel case. Keep the geometry referenced by `config.json` with the published case so the hydrodynamic results can be regenerated from a fresh checkout.

| Folder | Geometry | MAT filename |
| --- | --- | --- |
| [testShip_csv](testShip_csv/) | Native CSV offsets | `testShip.mat` |
| [LAUV_marie_csv](LAUV_marie_csv/) | CSV offsets, submerged vehicle | `LAUV_marie.mat` |
| [remus100_csv](remus100_csv/) | CSV offsets, submerged spheroid | `remus100.mat` |
| [blueROV2_stl](blueROV2_stl/) | Prepared STL, submerged open-frame vehicle | `blueROV2.mat` |
| [blueROV2Heavy_stl](blueROV2Heavy_stl/) | Prepared STL, eight-thruster Heavy Configuration | `blueROV2Heavy.mat` |
| [otter_55kg_csv](otter_55kg_csv/) | Approximate twin hull, no payload | `otter_55kg.mat` |
| [otter_80kg_csv](otter_80kg_csv/) | Same hull, 25 kg payload | `otter_80kg.mat` |
| [surveyUSV_csv](surveyUSV_csv/) | Generic shallow-V survey monohull | `surveyUSV.mat` |
| [supply_mgf](supply_mgf/) | Archived ShipX MGF sections | `supply.mat` |
| [s175_mgf](s175_mgf/) | Archived ShipX MGF sections | `s175.mat` |
| [tanker_gdf](tanker_gdf/) | WAMIT GDF panels | `tanker.mat` |
| [wigley_stl](wigley_stl/) | Public STL benchmark | `wigley.mat` |

The suffix identifies geometry, not the hydrodynamic solver. Every case is solved by Capytaine. Imported geometry requires no commercial solver licence. CSV remains the default native workflow.

```sh
python main.py --list
python main.py supply_mgf
python main.py s175_mgf
```

A unique JSON `body_name`, such as `supply` or `s175`, is also accepted. Use the full folder name when more than one geometry represents the same vessel. Direct JSON paths also work. `body_name` and the MAT filename retain the vessel identity without the format suffix.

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
