# HEXA Mini

**R01 · 60 mm tabletop tiles · Workshop draft**

![Nineteen HEXA Mini tiles forming a geometric weave](Patterns.png)

[Play with patterns](Review.html) · [Design notes](Notes.html) · [Parts and stock sizes](Parts.csv) · [Example layouts](Layouts.csv)

Start with Weave and follow one line across the tiles with your finger. Turn the centre tile by 120° and follow it again. Can you close the line into a loop? In Mosaic, swap a tile to change several routes at once.

## Patterns

Choose **Flat print** to see a suggested paint or engraving treatment on the [9 mm blank](Patterns/Blank.stl). Choose **Raised** for a 2.4 mm relief on the same base. Each pattern meets every side at the centre of its connector. Keep one surface style across the field for a continuous line height.

- [Loop](Patterns/Loop.stl) and [Bloom](Patterns/Bloom.stl) link alternate pairs of adjacent sides.
- [Ribbon](Patterns/Ribbon.stl) joins two opposite sides and turns back at the other four. Rotate tiles to weave long runs.
- [Star](Patterns/Star.stl) has three intersecting straight lines.
- [Prism](Patterns/Prism.stl) adds a hexagonal centre with three internal rays.

## Joint and fit

Each tile has three tabs alternating with three sockets. Lower a tile vertically to connect it. Lift it straight out to change the middle of a layout without dismantling the rest. The round heads resist sideways separation but allow lift.

Orient tiles alike or turn them through 120° or 240°. A 60° turn swaps tabs and sockets. In the viewer, choose a tile to turn or replace, or tap a plus to extend the layout. **Save layout CSV** before changing layouts. Coordinates use an axial grid. Side 0 faces east at 0°, with sides numbered anticlockwise.

The nominal hexagon measures 60 mm point to point. The centre pitch is 51.962 mm. At 0° the XY envelope including tabs is 59.875 × 59.832 mm. The target joint gap is 0.22 mm. Check [three test tiles](DXF/07_TestPatterns.dxf) in the intended stock with the actual cutter and finish before making a full set. Check the necks and raised lines for breakage and keep small pieces and broken fragments away from young children.

## Making the pieces

Use the [outline](DXF/02_Pattern.dxf) or [flat STEP](Pattern-Flat.step) for the 9 mm blank. Raised motifs finish at 11.4 mm. Import in millimetres and check the size against Parts.csv.

[Five engraving templates](DXF/03_Engrave.dxf) · [Twenty-tile sheet](DXF/04_Twenty.dxf)

**Outside** is a closed profile, **Engrave** marks the line centre and **Note** is non-cutting. Engrave or finish the relief before profiling. Clearance is included. Apply normal cutter compensation in CAM and check the small inside radii.

## Digital checks and source

The checks cover a seven-tile fit, the line height on every connector, six closed STL volumes and four DXF sheets. Physical fit is pending.

Use Python 3.13 and the [pinned packages](source/requirements.txt). Run these commands from the project directory. Regenerate the STL files before updating the schedules and rendering the project.

```sh
python source/build.py
python source/build.py --viewer
python source/drawings.py
python source/step.py
python source/verify.py
python source/viewer.py
python source/render.py
```

[Geometry](source/geometry.py) · [Layouts](source/layouts.py) · [Verification](source/verify.py) · [Viewer](source/viewer.js)

CNC design by Marc Bielert (abhuva), [CNC Designs](https://github.com/abhuva/CNC-Designs), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [viewer](Review.html) includes Three.js and its MIT licence.
