# HEXA Parcours

**R02 · 450 mm barefoot course · Workshop draft**

![HEXA Parcours with a raised path and textured tiles](Hexa.png)

[Arrange a course](Review.html) · [Design notes](Notes.html) · [Parts and stock sizes](Parts.csv) · [Example layouts](Layouts.csv)

A child can follow a raised line, step off it onto a different surface, then find the line again. To explore touch on its own, place two different textures beside a plain tile. Keep the sequence the same and swap just one surface.

This is a concept for supervised barefoot movement for ages 3–6. **Keep R02 for adult workshop trials.** Load, slip, trip, entrapment and impact performance remain unverified. A High tile contains about 6.63 litres of wood, roughly 4.3 kg at an assumed 650 kg/m³. Adults should move and assemble the pieces.

## Rock, Pebbles and Sand

The three centre samples in the viewer show the same 144 × 144 mm area at the same vertical scale. The square test cuts keep the 30 mm base datum and omit the tile joints. Rotate to a low angle to compare the changes in height. The course stays in place while you look at a sample.

| Surface | Source image | 144 mm square | Finished tile | Measured top above floor |
| --- | --- | --- | --- | ---: |
| [Rock](Review.html#Rock) | [Heightmap](Heightmaps/Rock.png) | [Test cut](Samples/Rock.stl) | [STL](Trail/Rock.stl) | 68.885 mm |
| [Pebbles](Review.html#Pebbles) | [Heightmap](Heightmaps/Pebbles.png) | [Test cut](Samples/Pebbles.stl) | [STL](Trail/Pebbles.stl) | 47.998 mm |
| [Sand](Review.html#Sand) | [Heightmap](Heightmaps/Sand.png) | [Test cut](Samples/Sand.stl) | [STL](Trail/Sand.stl) | 32.957 mm |

Each tile uses one generated grayscale source. The [terrain sampler](source/terrain.py) treats brighter pixels as higher ground. It maps 1,254 × 1,254 pixels onto a central 360 mm square with image top toward +Y. It blends two filtered readings from the same image to soften narrow spikes. The nominal relief limits are 40, 18 and 3 mm respectively. The surface fades to the flat 30 mm base at the perimeter and around all sockets. The PNG alone does not include that transition.

Each XY position has one top height. The textured area uses a **0.48 mm grid** in the STL and a 1.25 mm preview in the course. The interactive centre samples use the STL grid at 0.01 mm height precision. The triangle diagonals can differ. These are digital samples of synthetic terrain. Fine sand grains and narrow gaps between stones are especially sensitive to cutter diameter, stepover and finishing. Try a small area in the intended wood, compare the CAM simulation and inspect the cut after sanding before milling full tiles.

## First fit test

Each tile has three tabs alternating with three sockets. Lower a tile vertically to connect it. Lift it straight out to change the middle of a layout without dismantling the rest. The round heads resist sideways separation but allow lift.

Orient tiles alike or turn them through 120° or 240°. A 60° turn swaps tabs and sockets. In the viewer, choose a tile to turn or replace, or tap a plus to extend the layout. **Save layout CSV** before changing layouts. Coordinates use an axial grid. Side 0 faces east at 0°, with sides numbered anticlockwise.

Start with the [joint pair](DXF/06_TestTrail.dxf). Test after sanding, finishing and allowing the wood to acclimatise. Check a physical seven-tile cluster for lift, rocking and accidental separation. The nominal hexagon measures 450 mm point to point with a 389.711 mm centre pitch and 0.60 mm target clearance. The tabs give an XY envelope of 450.111 × 449.788 mm at 0°. Leave extra stock for clamping and facing.

## Raised paths

Start with [Crossing](DXF/00_Crossing.dxf). It uses Entry A, Straight and Entry B, four textures and 18 edge pieces. Switch to **Circuit** for a continuous loop, **Climb** for the higher route or **Fork** for three branches. A coloured stripe in the render suggests a finish on the wood. The raised surface is integral.

| Relief | STL files | Finished top |
| --- | --- | --- |
| Other surfaces | [Plain](Trail/Plain.stl), [Ridges](Trail/Ridges.stl), [Waves](Trail/Waves.stl), [Hill](Trail/Hill.stl) | 30–85 mm |
| Entry or exit | [A](Trail/EntryA.stl), [B](Trail/EntryB.stl) | 30 to 60 mm |
| Straight sections | [Low](Trail/Straight.stl), [High](Trail/High.stl) | 60 or 90 mm |
| 60° turn | [A](Trail/Turn60A.stl), [B](Trail/Turn60B.stl) | 60 mm |
| 120° turn | [A](Trail/Turn120A.stl), [B](Trail/Turn120B.stl) | 60 mm |
| Three-way junction | [A](Trail/ForkA.stl), [B](Trail/ForkB.stl) | 60 mm |
| Change of height | [A](Trail/RiseA.stl), [B](Trail/RiseB.stl) | 60 to 90 mm |

The balance path has an 88 mm flat crown and a 28 mm shoulder on either side. Each mating end is straight across the full lock. The [exit drawing](DXF/08_Ports.dxf) labels total height from the floor. Match 60 to 60 and 90 to 90. Finish raised routes with the appropriate ramps before fitting perimeter pieces. Never end a high path directly at a flat edge.

### Tapered perimeter

Each exposed side takes one trim piece. It covers the whole joint at the 30 mm base height. Beyond the first 63 mm, the top curves down over 87 mm to a 4 mm toe. The overall projection is 150 mm from the nominal hexagon side. The toe remains a small step. Test it for catching, breakage and lift.

**Tab** means the exposed tile has a tab, so its trim has a socket. **Socket** takes the opposite part. Looking from the tile centre towards its exposed side, read the right corner first, then the left. O denotes an outside corner. I denotes an inside corner where another tile occupies the adjacent side.

| Exposed tile side | Both outside | Outside then inside | Inside then outside | Both inside |
| --- | --- | --- | --- | --- |
| Tab | [Tab-OO](Edges/Tab-OO.stl) | [Tab-OI](Edges/Tab-OI.stl) | [Tab-IO](Edges/Tab-IO.stl) | [Tab-II](Edges/Tab-II.stl) |
| Socket | [Socket-OO](Edges/Socket-OO.stl) | [Socket-OI](Edges/Socket-OI.stl) | [Socket-IO](Edges/Socket-IO.stl) | [Socket-II](Edges/Socket-II.stl) |

Use [the eight trim outlines](DXF/05_Edges.dxf) for 2D reference. **Save layout CSV** gives the trim names and angles for your own arrangement. The trim’s XY datum is the centre of its parent tile. The STL origin follows the same convention. Check unsupported or enclosed spaces when building custom layouts.

### Before any barefoot trial

Check every surface and joint for splinters, sharp transitions, toe traps and pinch gaps. Ease exposed arrises on the sample and recheck the finished fit. R02 models sharp machining boundaries and leaves final edge rounding to the workshop. Check individual tiles, perimeter pieces and assembled groups for slip and lift under off-centre and lateral loads on the intended floor. Evaluate a continuous non-slip support. Check the high path shoulders, entry slopes, space around the course and impact protection with a qualified person before considering child use. No child testing has taken place. See [DGUV guidance for movement activities in early education](https://publikationen.dguv.de/widgets/pdf/download/article/1425).

## Making the pieces

Use the [outline](DXF/01_Trail.dxf) and [flat STEP](Trail-Flat.step) for the blank. Use the STL for the relief. Import in millimetres and verify the envelope against Parts.csv. The highest path is 90 mm tall. Confirm stock, tool reach, collet clearance and usable travel on the actual setup. A 450 mm square blank is slightly too narrow.

**Outside** is a closed profile. **Reference** and **Note** are non-cutting. Profile after roughing and finishing the relief. Joint clearance is included. Apply normal cutter compensation in CAM. Red dots in the viewer mark unmatched path heights.

## Digital checks and source

The checks cover the seven-tile fit, all eight perimeter combinations, joint heights, 27 closed course solids, three test cuts and five DXF sheets. For the three new surfaces the checks compare top vertices with the PNG-derived height field. Physical fit and comfort remain untested.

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
