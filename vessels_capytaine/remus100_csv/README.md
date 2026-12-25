# REMUS 100

This case uses the same idealized prolate spheroid, mass properties, meshing
settings and finite-frequency grid as the REMUS 100 case in FossenMarineCraftModel.
The spheroid uses the scaled semiaxes from MSS `remus100.m`, giving an overall
length of about 1.615 m, a maximum diameter of about 0.192 m and a mass of
31.9005 kg. The geometry origin and GNC origin (CO) are at midships on the
centerline, 0.02 m above the center of gravity in MSS forward-starboard-down axes.

Capytaine solves the zero-speed case with the geometry origin 2 m below the free
surface. The output includes added mass, radiation damping, hydrostatic restoring,
first-order excitation and motion RAOs, and diagonal mean drift. The hydrodynamic
coefficients and loads are referenced to the center of gravity.
FossenMarineCraftModel uses the force RAOs and mean drift with its analytical
REMUS inertia and damping.

The catalogue exports `T_1236 = [20, 20, 20, 1]` s and
`delta_zeta_45 = [0.3, 0.8]` for MSS power-based post-processing. The time
constants use the analytical model's surge, sway, heave and yaw settings.
The roll and pitch entries are additional damping-ratio inputs for the
power-based model.

Run from the repository root.

```sh
python main.py remus100
python plot_results.py vessels_capytaine/remus100_csv/remus100.mat
```

The solver writes `remus100.mat` beside the config and saves the panel mesh
and hydrostatics in `results/`. With `matlab/` on the MATLAB or GNU Octave
path, use `plotVesselGeometry('remus100')` and
`plotVesselHydrodynamics('remus100')` to inspect the export.

The MSS catalogue copy is at `HYDRO/vessels_capytaine/remus100/remus100.mat` in the MSS repository. With MSS on the MATLAB or GNU Octave path, run
`checkHydroVessel('remus100.mat')` to inspect it.
