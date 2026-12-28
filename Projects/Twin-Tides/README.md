# Twin Tides

**R01 · 493 × 232 mm · tabletop · unbuilt workshop draft**

![Five wooden boats sailing between two carved mountains with the crank to the right](Twin-Tides.png)

[Inspect](Review.html) · [Design notes](Notes.html) · [Section](Section.svg) · [Assembly with relief blanks](Twin-Tides.step) · [Parts](Parts.csv) · [DXF sheets](DXF/)

Five little wooden boats sail a figure eight. They pass through the same narrow crossing, each one rounding a mountain before coming back the other way. The hand turning the crank stays off to the right.

The idea came from the open view of Crossweave. Once the slotted wheels disappeared, the counters looked like boats. Twin Tides moves those wheels below the guide and covers the mechanism with a wooden lake. Only a narrow slot and the short pin beneath each hull give it away. Looking straight into the slot can reveal moving parts.

## How the boats move

[Open the section drawing](Section.svg). A 3 mm brass pin connects each hull to a long runner. The runner follows a 13.4 mm channel under the water. A loose sleeve around the lower end of the pin sits in a slot of one of two wheels. At the crossing, a slot on the other wheel comes round to meet it. The length of the runner helps it continue straight across the junction.

The two centres inside the figure eight are separate pieces. Each stands on a fixed post through a rotating hollow hub. The hub connects a 42-tooth timing gear below the deck to a slotted wheel above it. The post carries the island and keeps the waterway free of bridges. Restrain the island against rotation when fixing it. Even a small alignment error can narrow the slot.

The 119 mm right-hand extension carries a third gear with 28 teeth. Its 35 mm crank radius and 12 mm grip radius leave the moving hardware 2 mm outside the water panel on the inward stroke. Allow space for the hand too. Three clockwise turns make the left wheel turn twice clockwise and the right wheel twice anticlockwise. Each boat visits both islands.

## Files and stock

- Use [Parts.csv](Parts.csv) and the [DXFs](DXF/) at 1:1 in millimetres. Each stock sheet contains the required quantities. Cut Inside and Drill before Outside. Exclude Note text from CAM. Check stock thickness, runout, fits, cutter reach and inside radii on scrap. The module 4 gear profiles use a 20° pressure angle.
- The [STEP](Twin-Tides.step) shows assembly placement, including the three **uncarved relief blanks**. The STL surfaces below are the finished parts. The viewer and render use lighter meshes sampled from the same elevation data.
- Carve [Mount Rainier](Rainier.stl) from a 36 mm blank and [Mount St. Helens](StHelens.stl) from 30 mm. Both are Ø108 mm, with the bottom centre at local (0, 0, 0). Place the centres at X = −84 and +84 respectively. Carve [Shore](Shore.stl) from 12 mm stock. It uses the assembly coordinates. All three are single-sided, flat underneath and taper to a 3 mm edge. Set Z zero at the bottom of each blank. Rough and finish the relief before cutting its outline.
- Use dark blue or teal for the water, slot edges and concealed moving parts. Leave a contrasting colour on each low hull. The tiny cabins cover the ends of the pins. The model uses separate funnels. For a first bench test leave them off.

## Assembly datum

Look down from above with the crank at the right. Origin is the crossing. +X points towards the crank and +Y away from the player. The underside is Z = 0. Choose **Start over** in the viewer for the following indexing position. The STEP and cover picture show the boats partway through a circuit.

1. Dry-fit two straight Ø12 × 49 posts perpendicular to the 9 mm Back at X = ±84, Y = 0. Each post passes through a 26 mm long hub with an Ø18 outside and Ø12.4 bore. Turn or bore these hubs accurately. The DXF gives the end profile. Check free rotation, lateral play and squareness under load.
2. Fit the 12 mm DriveFrame and three 9 mm gears. The crank axis is at (224, 0). Fit 1 mm acetal washers above and below each gear. At nominal position the lower gear faces and the hub bottoms sit at Z = 10.5. Keep 0.5 mm axial clearance on either end of each washer stack. A tooth faces +X on the left timing gear and the input gear. Rotate the right gear anticlockwise by half a tooth (4.286°). Fit the 6 mm deck over the hubs. Secure each timing gear to its hub and the input wheel to the crank shaft. Verify torque transfer on scrap, especially if using acetal. Do not rely on ordinary wood glue to hold an acetal hub.
3. Fit the 10 mm Rim. The two slotted wheels sit at Z = 27.5 to 36.5 with both sets of slots on the X axis at the datum. Lock the wheels to the hubs in phase. The slots push the sleeves. The wheels themselves stay 1.2 mm apart. Check for rubbing with the lower gears shifted to both limits of their axial play.
4. Locate GuideEdge and the two inner guide pieces at Z = 37. Align with the posts and use 13.4 mm spacers across the guide. Assemble each 30 × 10 × 5.5 runner with a Ø3 × 30 brass pin. The nominal pin runs from Z = 27.25 to 57.25. Below the runner, fit the Ø12 × 10 sleeve with a 3.3 mm bore. It must turn freely. The deck traps it from below. Lower each sleeve into the indexed slot and lay its runner along the path.
5. The three 6 mm water panels sit at Z = 43. Fit WaterEdge to the outer guide. Align WaterL and WaterR on the posts. Gauge the 4.8 mm slot around both loops and at the crossing. Fix the inner panels and inner guides together on the stationary posts only after dry trials. Confirm that neither island turns or tilts. Fit the 12 mm SideCap over the right extension.
6. Fit each hull above the water on its own pin, with a nominal 1.25 mm gap below the hull and the pin flush at the top. Orient the bow using the table. Fit cabins 2 mm aft of the pin and funnels 4 mm aft. The count selector is for inspection. Changing the real count requires disassembly. Attach the reliefs once the entire mechanism runs freely.
7. Make the crank from one Ø12 × 71 hardwood shaft. Plane the last 12 mm to a flat 4 mm from the axis on the grip side. The arm sits at Z = 59, leaving 4 mm above the cap. Test the D socket on scrap. Fit the Ø10 × 44 peg through the arm into the Ø24 × 32 grip. Check retention before use.

| Hull | X mm | Y mm | Bow angle anticlockwise from +X |
|---|---:|---:|---:|
| Red | 0 | 0 | 301.00° |
| Gold | −146.35 | 36 | 60° |
| Blue | −48 | −62.35 | 210° |
| Mint | 84 | 72 | 180° |
| Walnut | 120 | −62.35 | 30° |

## First bench trial

Start with two slotted wheels, one runner, the real water slot and a single hull. Stop just before the crossing, at its centre and just after it. Reverse slowly at each stop. Check that the runner stays on course when the sleeve changes wheels. A pin has only 0.9 mm nominal lateral clearance in the slot. The runner has more play than this. Check for drag at the slot edges, wheel lift, hub slip and yaw of the islands. Test again with the wood finished. A successful handoff in the viewer cannot establish reliability under load.

The geometry checks cover the drive meshes, runner, pin and hull paths, boat spacing, crank envelope and closed cut profiles. The viewer prescribes the motion. There is no force or friction simulation. Keep this unbuilt prototype for adult bench tests. The moving slot, loose components and crank require a separate safety assessment before play.

## Rebuild and sources

Install [the pinned dependencies](source/requirements.txt) with Python 3.13. In this directory or in the extracted ZIP, run these commands.

```sh
python source/model.py
python source/model.py --check
python source/model.py --step
python source/section.py
python source/viewer.py
python source/render.py
```

[Mechanism](source/model.py) · [Terrain](source/relief.py) · [Viewer](source/viewer.py) · [Render](source/render.py)

The mountains use [USGS 3DEP elevation data](https://elevation.nationalmap.gov/arcgis/rest/services/3DEPElevation/ImageServer). The included Rainier.npy and StHelens.npy files are 512 × 512 float elevation grids from exportImage, EPSG:4326, bilinear interpolation, no rendering function. West, south, east and north bounds are (−121.861, 46.789, −121.660, 46.927) and (−122.270, 46.143, −122.100, 46.260). Heights are smoothed, rescaled independently and tapered at the banks. Shore uses a stretched crop of the Rainier grid. The two mountains are brought together for this imaginary lake.

Based on the Crossweave transfer, inspired by S.CRAFT’s [Juggling Mechanism](https://www.youtube.com/watch?v=FyxCSVHEoI4). The concealed drive, side crank, landscape and boat design are CNC Designs adaptations.

CNC Designs · Marc Bielert (abhuva) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The Three.js licence is embedded in the viewer and included in the download.
