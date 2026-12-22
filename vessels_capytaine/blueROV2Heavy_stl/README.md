# BlueROV2 Heavy Configuration

This case models the eight-thruster BlueROV2 Heavy Configuration at zero forward speed, with the mesh origin 1.0 m below the free surface. It is a separate hydrodynamic dataset for the variant with four horizontal and four outboard vertical thrusters.

![BlueROV2 Heavy Configuration with four outboard vertical thrusters](BlueROV2Heavy-Iso.jpg)

*Photograph courtesy of Blue Robotics, reproduced from Fig. 2 in Skaldebø et al. (2023). [Paper](https://doi.org/10.1109/ICMA57826.2023.10215600)*

Run the case from the repository root.

```sh
python main.py blueROV2Heavy
```

The case writes `blueROV2Heavy.mat` beside `config.json`. Add the repository's `matlab/` directory to the MATLAB or Octave path to use the viewers.

```matlab
plotVesselGeometry('blueROV2Heavy')
plotVesselHydrodynamics('blueROV2Heavy')
```

## Geometry

- `_local/BlueROV2Heavy.stl.gz` is the local archive of the supplied SolidWorks assembly STL, with 1,860,526 triangles. The source coordinates are in millimetres, with +Y up and +Z pointing toward the camera dome. Its length, width and height are approximately 0.457 × 0.575 × 0.254 m.
- `blueROV2Heavy_mesh.stl` is the prepared Capytaine input. It contains 3,936 outward-facing triangles and is watertight and symmetric about the centerplane. Its coordinates use MSS forward–starboard–down axes in metres, centered on the source assembly's bounding box. The preparation simplifies the thruster and frame details and preserves the main openings.

The published case includes the prepared STL for direct use in Capytaine. To rebuild the mesh, supply the original assembly as `_local/BlueROV2Heavy.stl.gz` or pass the path to an STL or compressed STL as a positional argument to the mesh generator. The generator reconstructs the wetted exterior from the assembly, simplifies it and checks its closure and symmetry.

```sh
python -m pip install libigl==2.6.3
python -m vessels_capytaine.blueROV2Heavy_stl.prepare_mesh
python main.py blueROV2Heavy
```

## Rigid-body and hydrostatic inputs

Table III of Skaldebø et al. (2023) supplies the nominal mass of 11.5 kg, the diagonal rigid-body inertia of 0.16 kg·m² on each axis, and the 20 mm vertical separation between CG and CB. The three gyration radii in `config.json` are 0.117953565 m, calculated as `sqrt(0.16/11.5)`. These inputs describe the paper's reference configuration and can be updated for a different payload or ballast arrangement.

The prepared mesh gives the displaced volume and the position of CB. Its volume of 0.01158 m³ gives about 3.6 N of positive buoyancy at the configured seawater density. The nominal CG lies 20 mm below this CB. `vessel.hydrodynamic_reference = 'CG'` identifies the reference for the matrices and moments. The supplied zero CO shift gives `vessel.r_bG = [0; 0; 0]` and `vessel.r_bB` approximately `[0; 0; -0.02]` m. Capytaine's panel integration puts CB 0.019 mm aft and 19.986 mm above the nominal CG.

## Hydrodynamic data

Capytaine computes the added mass, radiation damping, wave excitation, motion RAOs, and diagonal mean drift from the Heavy mesh. The frequency grid uses 0.05 rad/s spacing from 1.50 to 3.20 rad/s to resolve the low-frequency rotational response. The motion RAOs and mean drift use potential-flow radiation damping. Peak values near lightly damped modes are sensitive to the frequency grid and damping.

Before symmetrization, Capytaine reported global reciprocity residuals of 1.38% for added mass and 0.164% for radiation damping. The exported matrices use the solver workflow's symmetric coefficients.

The viscous damping settings are initial simulation values shared with the standard BlueROV2 case. They can be adjusted in `config.json` and exported with `python main.py blueROV2Heavy --update-damping`.

## Reference

M. Skaldebø, H. B. Amundsen, B. Su, and E. Kelasidi (2023). “Modeling of Remotely Operated Vehicle (ROV) Operations for Aquaculture.” *IEEE International Conference on Mechatronics and Automation*, pp. 705–712. [DOI](https://doi.org/10.1109/ICMA57826.2023.10215600)
