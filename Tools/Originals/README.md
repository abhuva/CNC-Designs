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

The first script verifies the manifests and generates each project's `view.json`. To rebuild one set of meshes, append `Juggleboard`, `Tracks`, `Newton`, `Puzzle` or `Domino-Board/Originals` to the build command. Run the viewer script again to embed the updated data. Blender is optional and only needed to replace the overview renders. Pass the same folder name in place of `all` for one render.

## Juggleboard

[Compact v2.0](../../Projects/Juggleboard/README.md) is the default. [Compact v1.0](../../Projects/Juggleboard/v1.0/README.md) keeps the 2021 files, including the SHA-256 inventory, the straight tapers and the two-sheet instructions. Both builders verify the same originals. Run the build, viewer and render commands with `Juggleboard/v1.0` for the historical model or `Juggleboard` for v2.0. Rebuild both viewers after a shared change. The archived model shows the clearance needed below the board and has no engraving.

The [lane generator](juggleboard_lanes.py) writes three draft DXFs and a comparison drawing to [Curved](../../Projects/Juggleboard/Curved/). Each cubic spline starts where the original straight run ends. Its first three control points lie on the straight rail, so the slope and curvature match there. A 15 mm arc joins the spline to the circular pocket, tangent to both. The pocket centres and radii stay fixed. Check spline support in CAM before cutting.

Middle uses the Bottom outline with 12 additional through slots. The three blocks along each short edge turn 90° so their pole faces point towards the adjoining board. The builder reads the DXFs back and checks the magnet footprints, remaining edge walls and coverage by both outer sheets. Keep the [joint section](../../Projects/Juggleboard/Curved/Joint.svg) and workshop instructions in sync with any change to the magnet size or setback.

The viewer takes the ball height from the two sheet profiles. The builder samples the distance to each rail every 0.25 mm through the transition and uses whichever sheet supports the ball higher. The animation shows that path at a set pace. It doesn’t predict changes in speed.

The [engraving generator](juggleboard_stamp.py) reads the [EigenArts signature](../../Branding/EigenArts.svg) and cuts it 3 mm into the top sheet of the Compact model. The E and A sit on either side of the middle pocket. The generator checks the 6 mm minimum clearance around the letter outlines, the enclosed volume and the pocket centres. Run `python Tools/Originals/build.py Juggleboard` after a geometry or artwork change. Then run the viewer command below, `python Tools/Originals/render.py Juggleboard` for the perspective overview and engraving detail, and `python website/render_previews.py juggleboard` for the catalogue card. The 2021 machining drawings stay unchanged.

Run `python Tools/Originals/viewer.py Juggleboard` to rebuild only [Render](../../Projects/Juggleboard/Review.html) and [Design notes](../../Projects/Juggleboard/Notes.html). The [template](juggleboard.template) uses the [shared header](../Rendering/shell.html) and links to the [design notes](Juggleboard-notes.html). The [viewer](juggleboard.js) uses one perspective camera and [lighting controls](../Rendering/lighting.html) in the upper right of the canvas. Vertex positions and indices are packed as little-endian Float32 and Uint16 arrays in the viewer. Keep the original JSON and DXFs unchanged for viewer-only work.

## Tracks

Tracks shares the Compact viewer and engraving method. Its ball heights come from its own straight tapers. Each lane uses the same top mesh with the earlier 36 mm tall figure centred between the dowel holes at one end. Rebuild with the same commands as above, using `Tracks` for the project and `tracks` for the catalogue slug. After a shared viewer change, regenerate both projects and check single, three-lane and five-lane rolls, including a change of view during playback.

## Reading the previews

The builder selects the relevant layers, tessellates lines, circles, arcs and splines, and extrudes closed outlines. It logs leftover line lengths. It omits construction lines, duplicate edges and loose ends from the solids. The original drawings retain those details. These meshes are intended for visual checks. Use the DXF files and the project notes for machining decisions.

The builder checks the modular connector centres, puzzle overlap, sheet profile counts and source inventories. Newton renders only the V2 assembly. The builder still checks all eight V01 cutting sheets and the downloads keep the original DXFs. Dimensions inferred for visualisation are recorded in each project's README.

The website rebuilds the viewers and checks all archive hashes before packaging. In an extracted ZIP, run `python source/originals/viewer.py` with Jinja2 installed to rebuild the original drawing pages. The bundled Three.js library keeps its [MIT licence](../Rendering/package/LICENSE).
