# Marble Plate · Three tracks · R01

23 December 2026 · Wooden prototype · Dimensions in mm · Workshop test pending

[Interactive viewer](Review.html) · [Design notes](Notes.html) · [Print the hand check](Hand-Check.html) · [Drawing](Drawing.png) · [Wooden plate STEP](Marble-Plate-3.step) · [Compare both sizes](../README.md)

![Three-track plate with one marble in each groove](Marble-Plate.png)

The **Ø200 × 25** plate fits three Ø10 marbles. The tracks keep the first three radii and groove shapes of the [five-track plate](../Review.html). Each floor and lip sits 7.5 higher above the flat underside. This keeps the outer rim at Z25 and reduces the dish to 7.5. The outer track centre is 20 from the plate edge.

## Section

Each opening measures 12 at the lower lip. Every track has an R6 bed, a 4 drop from its inner lip and a higher outer wall. The outside edge has an R3 roundover. The underside is Z0.

| Track | Radius | Floor Z | Inner lip Z | Outer lip Z | Outer wall height | Marble above outer lip |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 13.5 | 17.5 | 19.5 | 6 | 4 |
| 2 | 60 | 15.5 | 19.5 | 22 | 6.5 | 3.5 |
| 3 | 80 | 18 | 22 | 25 | 7 | 3 |

![Cut through the three tracks and seated marbles](Section.png)

## First checks

1. Print the [hand check](Hand-Check.html) on A4 at 100% and verify the 100 mm bar. Try three fingers on the dots. The spacing is 20 and the centre-to-centre span is 40.
2. The optional [sample](Hand-Test.png) is a 44° sector measuring approximately 73.6 × 70.4 × 25. Allow extra material for workholding. Its open tracks reproduce the full groove section for a short push test.
3. On the full plate, check for rocking after machining. Try each ring with your actual marbles and check finger access and retention in both directions. These physical checks are pending.

## Files for the workshop

Use the [plate STEP](Marble-Plate-3.step) or [plate STL](Marble-Plate-3.stl) for the wooden body. A [sample STEP](Hand-Test.step) and [sample STL](Hand-Test.stl) are included. Import the meshes in mm. The [assembly](Assembly.step) includes three marbles for review only.

The deepest cut on the face is 11.5 below the rim, leaving 13.5 of wood in a finished 25 thick blank. Confirm the blank thickness after flattening and simulate the relief and outside cut in CAM. No machine toolpaths are included.

- [Annotated DXF](DXF/00_Review.dxf) shows the plan, elevations and diametral section.
- [Revolve DXF](DXF/01_Revolve_RZ.dxf) contains one closed radial profile. Revolve 360° about X=0 with drawing Y as height.
- [Centreline DXF](DXF/02_Track_Centres.dxf) shows the three track centres and outside diameter in plan.

The CAD checks cover STEP dimensions, nominal marble contact, mesh volumes, watertightness and DXF geometry. See the [shared source and rebuild instructions](../README.md#digital-verification-and-rebuild). Use the `--three` option for this version.
