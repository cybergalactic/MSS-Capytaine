# BlueROV2

This case models the standard six-thruster BlueROV2 at zero forward speed. Blue Robotics specifies a length of 0.457 m, width of 0.338 m, height of 0.254 m, and an air mass of 11–12 kg with the standard ballast and battery. The configuration uses 11.5 kg. The body-fixed origin is at the center of the source bounding box. Capytaine places that origin 1.0 m below the free surface. [Blue Robotics specifications](https://bluerobotics.com/store/rov/bluerov2/#technical-details)

![Isometric view of a BlueROV2 showing its open frame and thrusters](BlueROV2-Iso.png)

*Photograph by Blue Robotics. [Media kit](https://bluerobotics.com/press/)*

Eleni Kelasidi photographed the BlueROV2 used in the SINTEF ACE field trials. See Figure 10(a) in the [author manuscript by Amundsen et al. (2024)](https://hdl.handle.net/11250/3128347).

Run the case from the repository root.

```sh
python main.py blueROV2_stl
```

The case writes `blueROV2.mat` beside `config.json`. The MATLAB/Octave viewers accept `plotVesselGeometry('blueROV2')` and `plotVesselHydrodynamics('blueROV2')` with the repository's `matlab/` directory on the path.

## Geometry and simulation origins

`vessel.main.CG` and `vessel.main.CB` locate the two centers relative to the mesh origin in MSS FSD. `vessel.hydrodynamic_reference = 'CG'` identifies the reference for the matrices and wave moments. The supplied `craft_CO_shift_m = [0, 0, 0]` gives `vessel.r_bG = [0; 0; 0]` and `vessel.r_bB = vessel.main.CB(:) - vessel.main.CG(:)`. The MSS BlueROV2 model also subtracts the mesh-relative CG position from the mesh coordinates of the thrusters to form their moment arms.

For a screw transformation from CG to another simulation origin, use the vector from that origin to CG as the argument to `Hmtrx`. At CG, `Hmtrx(r_bG)` is the identity. When the target is the mesh origin, the argument is `vessel.main.CG(:)`.

## Frequency grid and mean drift

The catalogue uses 47 finite frequencies from 0.1 to 9.5 rad/s, with 0.05 rad/s spacing from 2 to 3 rad/s. This spacing shows the drift sign changes around the pitch and roll modes at about 2.37 and 2.66 rad/s. Treat the peak values near these modes as qualitative. The motion response in the far-field drift calculation uses radiation damping alone, and both modes radiate very weakly. [Drift grid comparison](results/plots/blueROV2_mean_drift_2to3.png)

For quantitative drift predictions near these modes, include the configured linear viscous roll and pitch damping in the motion response supplied to the drift calculation. Then compare the damped drift curves at 0.05 and 0.025 rad/s spacing. This requires a new drift calculation.

## STL source and panel mesh

- `BlueRov2.stl` is the source assembly from Patrick José Pereira's ROS playground. The binary STL header contains the GitHub reference. All bytes after the header match the download. The original 180,450 triangles include open and non-manifold edges and use the source axes and scale. The upstream ROS package declares LGPLv3. [Source STL](https://github.com/patrickelectric/bluerov_ros_playground/blob/master/model/BlueRov2.stl) · [Package metadata](https://github.com/patrickelectric/bluerov_ros_playground/blob/master/package.xml)
- `blueROV2_mesh.stl` is the prepared Capytaine input. Coordinates are in metres and MSS forward–starboard–down axes. The 2,952 outward-facing triangles form a watertight, port–starboard-symmetric surface of approximately 0.455 × 0.340 × 0.253 m. The mesh preserves the main gaps through the frame and simplifies small assembly details.

The generator scales the STL by 0.1, aligns the longitudinal axis toward the camera dome, reconstructs the exterior on a voxel grid, and simplifies it with intersection blocking. It then mirrors one side and subdivides edges longer than 0.09 m. The mesh displaces about 11.72 kg in seawater, giving about 0.22 kg of positive buoyancy with the assumed loading. The CG is set 20 mm below the mesh-derived CB. The radii of gyration come from a uniform box with the published overall dimensions.

A check at seven finite frequencies using 4,852 panels on the same surface changed the roll force RAO amplitude by 0.82% in relative norm across the checked frequencies and headings. It reduced the reported global radiation-damping skew from 1.24% to 1.07%. Capytaine still reported a reciprocity warning before symmetrization. These results document discretization sensitivity for the example and have yet to be validated against experiments.

## Viscous damping

The first model uses `T_1236 = [4, 4, 5, 5]` s for surge, sway, heave and yaw and `delta_zeta_45 = [0.2, 0.2]` for roll and pitch. The rule-of-thumb multipliers `nonlinear_456 = [5, 5, 5]` s/rad add rate-dependent damping in roll, pitch and yaw. Each corresponding diagonal damping coefficient is multiplied by `1 + 5 * abs(angular_rate)` with rates in rad/s. At 2°/s the increase is about 17%. These inputs are modeling assumptions. After a damping-only edit, run `python main.py blueROV2_stl --update-damping` to update the MAT file.

## Regenerate the panel STL

With the standard project requirements installed, run these commands from the repository root.

```sh
python -m pip install libigl==2.6.3
python -m vessels_capytaine.blueROV2_stl.prepare_mesh
python main.py blueROV2_stl
```

The generator reads the included source STL and checks winding, watertightness and symmetry before replacing `blueROV2_mesh.stl`. Use `--output path/to/mesh.stl` to write a separate copy. The supplied prepared STL works with the standard project requirements. The optional dependency is used only during mesh preparation.
