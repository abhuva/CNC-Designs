# Hand-driven automata

[Three-Gear Cascade](../../Projects/Three-Gear-Cascade/README.md) · [Crossweave](../../Projects/Crossweave/README.md) · [Twin Tides](../../Projects/Twin-Tides/README.md) · [Step Key](../../Projects/Step-Key/README.md)

From a project folder with its `source/requirements.txt` installed, run the following in order.

```sh
python source/model.py
python source/model.py --check
python source/model.py --step
python source/viewer.py
python source/render.py
```

The project model defines the shapes, assembly and motion. `workshop.py` exports the cutting sheets, parts list and viewer data. The separate STEP export uses the initial pose. `drive.py` provides the gear profiles and Crossweave drive. Twin Tides uses those profiles with a third gear and fixed island posts. Its STEP uses relief blanks. Use the three STLs for the finished terrain. Three-Gear Cascade uses its own `source/side_drive.py`. Run `python source/setup_sheet.py` in Three-Gear Cascade to generate its indexing sheet. The website build places the shared scripts and Three.js in each download so these commands also work from the extracted project folder.

Dimensions are in millimetres. Each profile is drawn in local XY, with thickness along +Z. In the DXFs, Outside and Inside are closed contours, Drill holds true-size circles and Note contains labels to exclude from toolpaths. Three-Gear Cascade's Pocket4mm contours define one blind pocket with islands. Cut it from the deck face to a depth of 4 mm. Check stock thickness, fit and cutter radius before CAM. When changing a stock group, remove obsolete sheets from that project's DXF folder.

The checks audit the DXFs, compare outline counts to the assembly, verify closed meshes and run the project's own motion checks. The interactive pages interpolate sampled positions. Transfer timing, friction and operating force need bench trials.
