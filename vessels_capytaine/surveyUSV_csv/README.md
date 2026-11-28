# surveyUSV

`surveyUSV` is a generic shallow-V survey monohull with hard chines and a wetted transom. It supplies the six-degree-of-freedom hydrodynamics for the Gyrostab zero-speed roll-stabilization case. The design targets are a 9.0 m waterline length, a 2.6 m waterline beam, and a loaded mass of 5,500 kg including the gyro. The wetted hull lines are synthetic.

## Hull and loading

| Quantity | Value |
| --- | ---: |
| Waterline length | 9.0 m |
| Maximum waterline beam | 2.6 m |
| Design draft | 0.491 m |
| Loaded mass | 5,500 kg |
| Seawater density | 1,025 kg/m³ |
| Center of gravity in MSS FSD | `[-0.9582, 0, -0.30]` m |
| Roll, pitch and yaw radii of gyration about CG | `[0.78, 2.25, 2.34]` m |
| Transverse metacentric height, calculated | 1.119 m |
| Undamped coupled natural roll period, calculated | 1.843 s |

The [offset table](offset_points.csv) defines keel, chine and waterline positions at 14 stations. The transom is 2.24 m wide at the waterline and has a deadrise of about 7°. The deadrise increases toward the bow. The keel stays nearly level through the midbody and most of the forebody, then rises near the stem. Published photographs and profile views of a survey craft informed the proportions and shape. The submerged sections are estimated.

The vertical offsets were scaled to displace 5.366 m³ at the design waterline. The origin is midships on that waterline, with x forward, y starboard and z down. The longitudinal CG is aligned with the center of buoyancy for upright trim. The CG height and radii of gyration are engineering estimates for the loaded case.

The [configuration](config.json) uses total surge, sway and yaw velocity-decay targets of 4, 1.3 and 1.6 s. The roll damping inputs are an additional linear damping ratio of 0.05 and a quadratic multiplier of 1.0 s/rad. The natural period in the table uses the coupled eigenproblem with frequency-dependent added mass. Run `python main.py surveyUSV --update-damping` to refresh damping settings in the MAT file after calibration.

## Generate and use in MSS

```sh
python main.py surveyUSV
python tests/check_mean_drift.py vessels_capytaine/surveyUSV_csv/surveyUSV.mat
```

```matlab
addpath('matlab')
plotVesselGeometry('surveyUSV')
plotVesselHydrodynamics('surveyUSV');
```

The offset table gives the starboard half-breadths. The plot mirrors the offsets, and the saved mesh includes 1,979 wetted panels on each side of the centerplane. For a plan view of both sides, run `view(2)` after `plotVesselGeometry('surveyUSV')`.

The exported [`surveyUSV.mat`](surveyUSV.mat) contains rigid-body inertia, hydrostatic restoring, frequency-dependent added mass and radiation damping, six-DOF force and motion RAOs, and diagonal mean-drift coefficients in surge, sway and yaw. Matrices and generalized loads use MSS FSD axes about CG. The first-order and mean-drift data cover 36 wave propagation headings and 38 finite frequencies from 0.1 to 8.0 rad/s at zero forward speed in deep water. Capytaine flagged the panel resolution at 7.5 and 8.0 rad/s.

At seven frequencies from 2.0 to 4.5 rad/s, the saved mesh and a coarser mesh differed by 0.37% in the relative norm of the complex beam-sea roll moment RAO and 0.69% in roll radiation damping. At 7.5 and 8.0 rad/s, a finer mesh with 61 stations and 24 samples per section gave differences of up to 0.49% in the complex beam-sea roll moment RAO and 1.3% in roll radiation damping. At 1.0 rad/s, the radiation damping matrix had a 1.03% local reciprocity residual before symmetrization.

Load the MAT file once at the start of the MSS simulation. In the Gyrostab case, use the force RAOs with all six vessel degrees of freedom. Apply the dynamic-positioning commands as surge and sway forces and a yaw moment at CG. The time-domain simulation supplies the gyrostabilizer moment.
