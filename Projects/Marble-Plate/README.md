# Marble Plate

Both sizes take Ø10 marbles in 12 mm grooves on 20 mm centres. Each plate has a flat bottom and a finished height of 25 mm.

![Three-track plate on the left and five-track plate on the right, shown at the same scale](Comparison.png)

| Version | Diameter | Finger span | Centre to rim rise | Minimum thickness | Open |
|---|---:|---:|---:|---:|---|
| [Three tracks · R01](Three-Track/README.md) | 200 mm | 40 mm | 7.5 mm | 13.5 mm | [3D](Three-Track/Review.html) · [Hand check](Three-Track/Hand-Check.html) · [STEP](Three-Track/Marble-Plate-3.step) · [DXF](Three-Track/DXF/) |
| [Five tracks · R02](#five-tracks--r02) | 280 mm | 80 mm | 15 mm | 6 mm | [3D](Review.html) · [Design notes](Notes.html) · [Hand check](Hand-Check.html) · [STEP](Marble-Plate.step) · [DXF](DXF/) |

## Five tracks · R02

23 December 2026 · Wooden prototype · All dimensions in mm · Workshop test pending

**R02 uses a 25 mm finished thickness.** The top surface, track spacing and hand test are unchanged from R01 (commit `58c0fb9`). Only the underside moved. The plate contains about 60% less wood by volume.

Push one marble around each of five concentric tracks. Both hands can approach the same rings from opposite sides. The stepped surface rises from the centre toward the rim, so each track has a higher outer wall to help keep a moving marble in its groove.

[Explore in 3D](Review.html) · [Print the hand check](Hand-Check.html) · [Section view](Section.png) · [Drawing](Drawing.png) · [Plate STEP](Marble-Plate.step) · [Hand test STEP](Hand-Test.step)

![Maple plate with five coloured marbles](Marble-Plate.png)

## First fit check

1. Open [Hand-Check.html](Hand-Check.html) locally. Print on A4 portrait at 100%, with margins and headers off. Verify the 100 mm bar. Try both hands in turn on the dots. Can all five fingertips follow the arcs comfortably? The 20 mm pitch gives an 80 mm span from first to last centre.
2. Open [Review.html](Review.html) offline, choose **Top**, then **Align for one hand**. Try **Section** and toggle the marbles to see the lip shape. The slider changes position only. The viewer shows ideal geometry and does not simulate rolling.
3. For a physical check, cut the [44° test piece](Hand-Test.step) in the intended wood. Its envelope is 113.6 × 100.4 × 25. Allow extra stock for workholding. The sample has the same 25 mm height, track profile and 6 mm minimum thickness as the full plate. The ends are open. Check short strokes, rolling resistance after finishing and how often the outer lips touch the fingertips.
4. Measure the actual marbles. Try one per track on the complete plate at slow and faster pushes. Record any escapes inward or outward, especially on the tight inner circle. The open test piece cannot establish retention over a full lap.

![Small sector for the first hand test](Hand-Test.png)

## Profile

The Ø280 plate has a flat bottom at Z0 and a rim at Z25. The flat centre sits at Z10. The dish comes from five increasing steps with rounded transitions. The centre-to-rim rise is 15. The lowest track floor is 19 below the rim. Floor Z in the table is also the wood thickness beneath each groove.

**Stock check.** Measure the blank after flattening. A 19 mm cut into 25 mm leaves 6 mm at radius 40. The same cut into 24 mm would leave 5 mm. Use the finished thickness when setting up CAM. For this prototype, support the base on a flat table. After unclamping, check the full disc for rocking, warping and flex under normal finger pressure. The sector alone cannot verify full-board stiffness.

![Section through all five seated marbles on one side of the plate](Section.png)

Every track has an R6 bed, a 12 opening measured horizontally at the lower lip and a 4 drop from that lip. The lip blends are about R1.03. The top outside edge is R3. The projection of a nominal Ø10 marble is 6 above every inner lip. Check the last ring first for finger access, as only 2 projects above its outer lip.

| Ring from centre | Radius | Floor Z | Inner lip Z | Outer lip Z | Outer wall from floor | Marble above outer lip |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 40 | 6 | 10 | 12 | 6 | 4 |
| 2 | 60 | 8 | 12 | 14.5 | 6.5 | 3.5 |
| 3 | 80 | 10.5 | 14.5 | 17.5 | 7 | 3 |
| 4 | 100 | 13.5 | 17.5 | 21 | 7.5 | 2.5 |
| 5 | 120 | 17 | 21 | 25 | 8 | 2 |

## CAD and CAM

| File | Use |
|---|---|
| [Marble-Plate.step](Marble-Plate.step) · [STL](Marble-Plate.stl) | One complete wooden body. Prefer STEP for 3D CAM. Import the mesh in mm. |
| [Hand-Test.step](Hand-Test.step) · [STL](Hand-Test.stl) | One optional sector for a 25 thick sample. |
| [Assembly.step](Assembly.step) | Review only. Includes the wooden plate and five separate Ø10 spheres. |
| [00_Review.dxf](DXF/00_Review.dxf) | Annotated plan, section, nominal ball positions and elevations. |
| [01_Revolve_RZ.dxf](DXF/01_Revolve_RZ.dxf) | One closed profile with true circular arcs. Import at 1:1, set drawing X to radius and drawing Y to height. Revolve 360° about the vertical line X=0. |
| [02_Track_Centres.dxf](DXF/02_Track_Centres.dxf) | Five reference centrelines and outside diameter. These circles omit the height changes. |

The relief is accessible from above. The finished envelope fits the [nominal TTC-H40 work volume](https://twotrees3d.com/collections/machine/products/twotrees-ttc-h40-cnc-router-machine-20w-laser-module-800w-spindle). Check actual stock, spoilboard, tool reach, holder clearance and clamps in your setup. Simulate roughing and finishing against the STEP solid, especially the short vertical walls on the outer tracks. Cutting the full 25 mm perimeter depth is a separate reach and workholding decision. No toolpaths or machine code are included.

## Digital verification and rebuild

The STEP solids were reimported. At the nominal resting positions, all five spheres touch both versions of the track profile with zero overlap within CAD tolerance. Both meshes are watertight and their volumes match STEP within 0.02%. The three millimetre DXFs passed the file audit. The R02 section matches the R01 hand test across all five grooves. Physical stiffness, comfort, tolerances after finishing and retention in motion remain open.

The source is in [source](source/). Work in a copy of the project, as rebuilding replaces the exports. With Python 3.13 and the packages in [requirements.txt](source/requirements.txt), run these commands from the project directory for the five-track model.

```powershell
python source/build.py
python source/verify.py
python source/viewer.py
python source/fit.py
python source/drawing.py
python source/render.py all
```

For the smaller version, pass `--three` to each command. The exports go in [Three-Track](Three-Track/). Keep both versions together so verification can compare their profiles.

```powershell
python source/build.py --three
python source/verify.py --three
python source/viewer.py --three
python source/fit.py --three
python source/drawing.py --three
python source/render.py all --three
python source/render.py Comparison
```

[geometry.py](source/geometry.py) defines the radial profile. The CAD build exports the sampled section to [shape.json](shape.json) for the viewer and Blender renders. The annotated dimensions, camera presets and print layout are specific to the two sizes above. Check those when revising the geometry. The renderer uses procedural maple as a visual reference. The offline viewer includes [Three.js and its MIT licence](source/package/LICENSE).
