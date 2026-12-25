# Hexa

**R01 · Two sizes of one-piece wooden tiles · Workshop draft**

![Seven Hexa Trail tiles with a turquoise raised path and a tapered wooden border](Hexa.png)

[Arrange Trail tiles](Review.html) · [Design notes](Notes.html) · [Arrange Patterns tiles](Review.html#patterns) · [Parts and stock sizes](Parts.csv) · [Example layouts](Layouts.csv)

Hexa uses three tabs and three sockets on alternating sides. Lower each tile vertically. The round heads resist sideways separation. Lift any tile straight out, including the centre of a complete ring. All joints are part of the wood. Each tile has a flat bottom and a single milled upper face.

## First fit test

Start with the [Trail joint pair](DXF/06_TestTrail.dxf) and [three miniature tiles](DXF/07_TestPatterns.dxf). Both sheets are 1:1 in millimetres. Cut them from the intended stock with the intended tools. Test after sanding, finishing and allowing the wood to acclimatise.

| Dimension | Trail | Patterns |
| --- | ---: | ---: |
| Nominal hexagon, point to point | 450 mm | 60 mm |
| Centre spacing across a shared side | 389.711 mm | 51.962 mm |
| Actual XY envelope at 0°, including tabs | 450.111 × 449.788 mm | 59.875 × 59.832 mm |
| Thickness at a plain edge | 30 mm | 9 mm |
| Maximum finished height | 90 mm | 11.4 mm |
| Target gap between mating outlines | 0.60 mm | 0.22 mm |

The plan-view puzzle joint replaces the sketch’s opposing hooks. At a three-way corner, one tile would have to pass over one neighbour and under the other. The vertical profile removes this conflict. It also **allows upward movement**. Check for lift, rocking and accidental separation. A tab is not a hold-down.

Orient all tiles alike at first. Clockwise or anticlockwise turns of 120° preserve the connectors. A 60° turn swaps tabs and sockets. Use the A and B files for complementary path orientations. In the viewer, try **Lift selected tile** on the centre of Crossing. Check a physical seven-tile cluster before making a full set.

## Hexa Trail

Trail is a concept for supervised barefoot movement for ages 3–6. **Keep R01 for adult workshop trials.** It has no verified load, slip, trip, entrapment or impact performance. Even a single High tile has about 6.63 litres of wood, roughly 4.3 kg at an assumed 650 kg/m³. Adults should move and assemble the pieces.

Start with [Crossing](DXF/00_Crossing.dxf). It uses Entry A, Straight and Entry B, four textures and 18 edge pieces. Switch to **Circuit** for a continuous loop, **Climb** for the higher route or **Fork** for three branches. A coloured stripe in the render suggests a finish on the wood. The raised surface is integral.

| Relief | STL files | Finished top |
| --- | --- | --- |
| Texture samples | [Plain](Trail/Plain.stl), [Pebbles](Trail/Pebbles.stl), [Ridges](Trail/Ridges.stl), [Waves](Trail/Waves.stl), [Rock](Trail/Rock.stl), [Hill](Trail/Hill.stl) | 30–85 mm |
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

Check every surface and joint for splinters, sharp transitions, toe traps and pinch gaps. Ease exposed arrises on the sample and recheck the finished fit. R01 models sharp machining boundaries and leaves final edge rounding to the workshop. Check individual tiles, perimeter pieces and assembled groups for slip and lift under off-centre and lateral loads on the intended floor. Evaluate a continuous non-slip support. Check the high path shoulders, entry slopes, space around the course and impact protection with a qualified person before considering child use. No child testing has taken place. See [DGUV guidance for movement activities in early education](https://publikationen.dguv.de/widgets/pdf/download/article/1425).

## Hexa Patterns

![Nineteen coloured miniature tiles with raised lines forming a geometric weave](Patterns.png)

[Open the miniature layout editor](Review.html#patterns) · [Five engraving templates](DXF/03_Engrave.dxf) · [Twenty-tile sheet](DXF/04_Twenty.dxf)

Choose **Flat print** to see a suggested paint or engraving treatment on the [9 mm blank](Patterns/Blank.stl). Choose **Raised** for a 2.4 mm relief on the same base. Each pattern meets every side at the centre of its connector. Keep one surface style across the field for a continuous line height.

- [Loop](Patterns/Loop.stl) and [Bloom](Patterns/Bloom.stl) link alternate pairs of adjacent sides.
- [Ribbon](Patterns/Ribbon.stl) joins two opposite sides and turns back at the other four. Rotate tiles to weave long runs.
- [Star](Patterns/Star.stl) has three intersecting straight lines.
- [Prism](Patterns/Prism.stl) adds a hexagonal centre with three internal rays.

The miniature set is for tabletop pattern play. Keep it separate from the walking course. The small necks and raised lines need breakage testing. Keep small pieces and broken fragments away from young children.

## Making the pieces

1. Use [the Trail outline](DXF/01_Trail.dxf) or [the Patterns outline](DXF/02_Pattern.dxf). The named [Trail flat STEP](Trail-Flat.step) and [Patterns flat STEP](Pattern-Flat.step) are editable blanks. Use the corresponding **STL** for the finished relief. Import in millimetres and verify the envelope against [Parts.csv](Parts.csv).
2. Leave extra stock for clamping and facing. A nominal 450 mm square is slightly too narrow for the Trail profile at the drawn orientation. Each part fits individually on a 1 m square bed. The largest finished piece is 90 mm high. Confirm stock clearance, tool reach, collet clearance and usable travel on the actual setup before machining.
3. In the DXFs, **Outside** is a closed profile, **Engrave** is a line centre and **Note** and **Reference** are non-cutting. Profile after engraving and roughing and finishing the relief. The mating clearance is included. Apply normal cutter compensation in CAM. Use a tool that reaches the internal curves without eroding the neck. The miniature joint needs a fine cutter. Verify the toolpath on the fit samples.
4. The example CSV uses axial grid positions and counterclockwise angles. At 0°, side 0 points east and has a tab. Sides 1 to 5 follow anticlockwise. For custom layouts, select a tile, choose a replacement or tap a plus to add a neighbour. Red dots indicate unmatched path heights. Switching layouts resets edits, so export first.

## Digital checks and source

The geometry checks cover vertical insertion in a seven-tile cluster at each scale, connector clearance, all eight perimeter combinations and matching relief heights along the six sides. All 32 STL files were checked as closed volumes. These tests cover nominal geometry only. They do not predict swelling, strength, friction, machining errors or comfort.

With Python 3.13 and the [pinned packages](source/requirements.txt), run these from the project directory.

```sh
python source/build.py
python source/build.py --viewer
python source/drawings.py
python source/step.py
python source/verify.py
python source/viewer.py
python source/render.py
```

[Geometry](source/geometry.py) · [Layouts](source/layouts.py) · [Verification](source/verify.py) · [Viewer](source/viewer.template)

CNC design by Marc Bielert (abhuva), [CNC Designs](https://github.com/abhuva/CNC-Designs), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). [Three.js licence](source/package/LICENSE).
