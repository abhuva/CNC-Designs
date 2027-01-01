# Original drawing viewers

The archive keeps incoming DXF bytes separate from every derived file. Each project has an `Originals.json` manifest with the relative file path, SHA-256 digest, DXF units (4 means millimetres), modelspace entity and layer counts, and the number of errors and fixes reported by ezdxf. The audit runs in memory. It does not save a repaired DXF. Some drawings have legacy ownership metadata that triggers automatic audit fixes.

## Rebuild

Run from the root of a full checkout with Python 3.13. The published HTML already embeds Three.js and the meshes, so browsers do not need Python or a server.

```powershell
python -m pip install -r Tools/Originals/requirements.txt
python Tools/Originals/build.py
python Tools/Originals/viewer.py
python -m pip install bpy==5.3.1
python Tools/Originals/render.py all
```

The first script verifies the manifests and generates each project's `view.json`. To rebuild one set of meshes, append `Magnets-Juggleboard`, `Magnets-Tracks`, `Juggleboard`, `Tracks`, `Newton`, `Puzzle` or `Domino-Board/Originals` to the build command. Run the viewer script again to embed the updated data. Blender is optional and only needed to replace the overview renders. Pass the same folder name in place of `all` for one render.

## Separate designs

The standalone Juggleboard and Tracks use `Plain/`. Cut Plain-Lower twice. They share lane curves, branding and foot positions with the Magnets line. Only Magnets Juggleboard and Magnets Tracks use `Curved/`, the joint and magnet checks, the underside version engraving and the connected layouts. Build each project by its folder name. Run `python Tools/Originals/test_joints.py` to check the magnetic profiles against Magnets Base.

## Juggleboard

[Compact v2.0](../../Projects/Juggleboard/README.md) is the default. [Compact v1.0](../../Projects/Juggleboard/v1.0/README.md) keeps the 2021 files, including the SHA-256 inventory, the straight tapers and the two-sheet instructions. Both builders verify the same originals. Run the build, viewer and render commands with `Juggleboard/v1.0` for the historical model or `Juggleboard` for v2.0. Rebuild both viewers after a shared change. The archived model shows the clearance needed below the board and has no engraving.

The [lane generator](juggleboard_lanes.py) writes the three through-cut drawings, a tab skim and a comparison drawing to [Curved](../../Projects/Magnets-Juggleboard/Curved/). Each cubic spline starts where the original straight run ends. Its first three control points lie on the straight rail, so the slope and curvature match there. A 15 mm arc joins the spline to the circular pocket, tangent to both. The pocket centres and radii stay fixed. Check spline support in CAM before cutting.

The Middle and Bottom share the same 64 mm openings and pocket curves. The builder checks that the 14 magnet slots are the only differences between their through-cuts after turning the Bottom over. Each long edge shares the 240 mm spacing of Tracks. The three blocks along each short edge turn 90° so their pole faces point towards the adjoining board. The builder reads the DXFs back and checks the magnet footprints, remaining edge walls and coverage by both outer sheets. Keep the [joint section](../../Projects/Magnets-Juggleboard/Curved/Joint.svg) and workshop instructions in sync with any change to the magnet size or setback.

The [shared magnet joint](../DXF/magnet_joint.py) defines the pocket, magnet, steel strip and positions for Magnets Base, Tracks and Juggleboard. Each assembly has a 20 × 10 × 10 mm N45 block and a 50 × 10 × 3 mm steel strip. Both parts move together in the Magnets layer. The plan view in Joint.svg uses the cutting profile.

The shared underside generator writes separate 2 mm cuts for ten foot recesses and the [magnetic v2.0 lettering](Juggleboard-label.svg). The two extra recesses sit 24 mm from the short ends to clear the centre pockets. Inspect shows the empty cuts. The renderer turns the board over for `Underside.png`.

The shared V2 builder uses a radius of half the top sheet thickness for the mesh, the rolling path and the [cross-sections](lane-section.svg). The 6 mm roundover is a second operation along the outside and lane contours of Top.dxf. The dowel holes, lettering and lower edges stay square. The builder samples the rails every 0.25 mm through the transition. The ball touches the curved edge when their centres are 46 mm apart. The builder uses whichever sheet supports the ball higher. The animation shows that path at a set pace. It doesn’t predict changes in speed.

The [lane generator](juggleboard_lanes.py) sets the straight width of both lower V2 sheets with `LOWER_LANE_WIDTH`. Each transition starts on the new rail and keeps the original tangent at the 15 mm fillet. The pocket arcs stay fixed. The animation uses the distance from the ball centre down to the contact point to calculate rotation without slip. The 64 mm straight gives a 24 mm rolling radius. The viewer scales the travel time to keep the same spin rate on the straight as the 60 mm design.

The generator writes `Straight.svg` and `Pocket.svg` in the drawing folder for each V2 project. Both cuts use the nominal radii. The gap dimension follows the line between the ball centre and the centre of the roundover. A triangulated pocket can differ from the nominal circle by a few hundredths of a millimetre.

The [engraving generator](juggleboard_stamp.py) reads the [EigenArts signature](../../Branding/EigenArts.svg) and cuts it 3 mm into the top sheet of the Compact model. The E and A sit on either side of the middle pocket. The generator checks the remaining flat wood around the letter outlines, the enclosed volume and the pocket centres. Run `python Tools/Originals/build.py Juggleboard` after a geometry or artwork change. Then run the viewer command below, `python Tools/Originals/render.py Juggleboard` for the perspective overview and engraving detail, and `python website/render_previews.py juggleboard` for the catalogue card. The 2021 machining drawings stay unchanged.

Run `python Tools/Originals/viewer.py Juggleboard` to rebuild only [the viewer](../../Projects/Juggleboard/Review.html) and [Design notes](../../Projects/Juggleboard/Notes.html). The [template](juggleboard.template) uses the [shared header](../Rendering/shell.html) and links to the [design notes](Plain-notes.html). The [viewer](juggleboard.js) uses one perspective camera and [lighting controls](../Rendering/lighting.html) in the upper right of the canvas. Vertex positions and indices are packed as little-endian Float32 and Uint16 arrays in the viewer. Keep the original JSON and DXFs unchanged for viewer-only work.

## Tracks

Tracks v2.0 takes one lane and its dowel positions from the 2021 Modular layouts. The shared generator gives it the Compact curves and a 120 mm outline. On Magnets Tracks each long edge has four slots at 240 mm centres, starting 120 mm from the end. Each short end has one centred slot. The 26 mm E comes from [the standalone master](../../Branding/EigenArts-mark.svg). The model and separate engraving DXF use the same outlines. The staggered view offsets one row by 480 mm and records each track’s midpoint for the ball animation.

The underside uses the full signature and [custom version lettering](Tracks-label.svg). The two engraving drawings and the eight foot recesses share the same setup, with the underside up, the E end at Y = 0 and a depth of 2 mm. The generator reads back each drawing, checks the lettering and islands, and builds the foot recesses from the DXF circles. The non-magnetic build uses Plain-Lower.dxf for both lower sheets and omits the magnet label. The 21 mm signature, label and foot recesses sit on the centrelines of the 28 mm outer rails, 14 mm from the sides. Only the outer sheet gets the recesses.

Use the Compact commands above with `Tracks` for v2.0, `Tracks/v1.0` for the original connector model and `tracks` for the catalogue slug. The Magnets Tracks renderer also writes the three-track view to `Joined.png` and the underside close-up to `Underside.png`. Regenerate all six viewers after shared changes and check both editions, including lane changes during playback.

## Long edges on the magnetic versions

The [round tab profile](../DXF/round_tabs.py) sets the positions, radii and play for both v2.0 models and Domino R06. Use the marked end at Y = 0. Middle.dxf faces up with the tabs at negative X. Bottom.dxf faces down in the assembly and is already mirrored for cutting from underneath. Skim the middle tabs from above before cutting the profile. The underside engravings, recesses and through cuts share one setup.

After rebuilding both boards, run `python Tools/Originals/test_joints.py`. It reads both lower sheets from all three projects, checks the finished tab heights in the board meshes and tries both sides of each pairing at 240 mm intervals. Regenerate the Domino viewers too. They embed a copy of the Track.

## Juggleboard and Tracks together

The two v2.0 viewers open in **Inspect**. Follow the [shared view contract](../Rendering/ARCHITECTURE.md#inspect-and-render) to add a finish to another project. [The builder](viewer.py) reads connected pocket floors from the model to locate the feet. [The finish preview](finish.js) uses the [CC0 plywood texture by Rob Tuytel](https://polyhaven.com/a/plywood), simulated plies and a rounded approximation of the SJ6115 profile. The [picker](picker.js) offers five approximate matte colours and four sets of [80 mm stageballs](https://playjuggling.com/products/contact-stage-balls-80-mm-150-gr). The same coat covers the boards, dowels and engravings. Check the colours on an offcut. In **Inspect**, the ball icon opens the layer switches. **Render** keeps the chosen layout and shows all the parts together. **Inspect** restores the previous layer settings. Both modes use the same camera and ball animation.

The magnetic v2.0 notes share [a layout comparison](lane-sets.html). After rebuilding both models, run `python Tools/Originals/render.py sets` to recreate the one-, three-, six- and eight-lane views. The renderer puts a copy in each folder so both downloads work offline. The darker wood distinguishes the individual tracks in these illustrations. Rebuild both notes pages with `python Tools/Originals/viewer.py` and check the lane selectors and links in both exports.

## Reading the previews

The builder selects the relevant layers, tessellates lines, circles, arcs and splines, and extrudes closed outlines. It logs leftover line lengths. It omits construction lines, duplicate edges and loose ends from the solids. The original drawings retain those details. These meshes are intended for visual checks. Use the DXF files and the project notes for machining decisions.

The builder checks the modular connector centres, puzzle overlap, sheet profile counts and source inventories. Newton renders only the V2 assembly. The builder still checks all eight V01 cutting sheets and the downloads keep the original DXFs. Dimensions inferred for visualisation are recorded in each project's README.

The website rebuilds the viewers and checks all archive hashes before packaging. In an extracted ZIP, run `python source/originals/viewer.py` with Jinja2 installed to rebuild the original drawing pages. The bundled Three.js library keeps its [MIT licence](../Rendering/package/LICENSE).
