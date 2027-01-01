# Rendering and offline viewing

Read the [viewer architecture and interaction rules](ARCHITECTURE.md) before changing a viewer. Each catalogue entry has two offline pages. [The shared builder](viewer_pages.py) uses [one header](shell.html) with Home, Inspect and Design notes. Models with a finish preview also have a [Render tab](ARCHITECTURE.md#inspect-and-render). [The viewer](render.css) places the model beside a scrollable control panel and moves that panel below the model on small screens. [Design notes](notes.css) opens without WebGL. Start the notes with the movement a person can make and why the device might help.

## Interactive display

Drag to rotate. Hold Shift and drag to move the model across the screen. Scroll to zoom. With the model in focus, use the arrow keys to rotate, Shift + arrow keys to pan and plus or minus to zoom. Reset or Fit view brings the model back.

All projects use [shared navigation](navigation.js) and the [display helper](display.html) with one Three.js perspective camera. The [sun button](lighting.html) at the top right switches between Studio with shadows and Flat without them. The viewer remembers this choice when local storage is available.

Projects with multiple editions use the [version menu](edition.html) beside Home on both pages. Domino Board, Juggleboard and Tracks share the [layer menu and playback buttons](playback.html) and their [interaction code](playback.js). The [lane script](../Originals/juggleboard.js) moves the balls. The [Domino script](../../Projects/Domino-Board/source/viewer.js) moves the cards. In Inspect, hiding the balls stops the pattern and hides Play. Showing the balls again leaves the pattern stopped.

## Rebuild

Run these commands from the repository root with Python 3.13, Playwright and Edge. The [builder](rebuild.py) reads the catalogue and uses existing geometry. The website build also regenerates every viewer.

```powershell
python -m pip install -r website/requirements.txt
python Tools/Rendering/rebuild.py
python Tools/Rendering/test_viewers.py
python Projects/Contour/source/test_viewer.py
python website/build.py
python Tools/Rendering/test_exports.py
```

For a single original, append its folder name to the [archive viewer command](../Originals/README.md). Stage new assets and generated pages before packaging. The [browser checks](test_viewers.py) exercise the shared controls, static previews, ball picking and context recovery. The [archive checks](test_exports.py) rebuild every page from the downloaded sources. Also check narrow screens, drawings and downloads.

### From an extracted ZIP

Open `Review.html` directly to use the viewer. To rebuild, run the appropriate command in the extracted family folder with Python 3.13. Original drawing sets require Jinja2.

| Project | Command |
| --- | --- |
| Standard project | `python source/viewer.py` |
| Marble Plate with three tracks | `python source/viewer.py --three` |
| Original drawings | `python source/originals/viewer.py` |
| Inspection-only assembly | `python source/viewer_pages.py` |

## Domino Board

The Domino Board [renderer](../../Projects/Domino-Board/source/render.py) uses Blender Cycles. The [viewer builder](../../Projects/Domino-Board/source/viewer.py) embeds the assembly and Three.js in a standalone HTML file. Both use the assembly data produced by the project build.

[Open the finished viewer locally](../../Projects/Domino-Board/Review.html)
