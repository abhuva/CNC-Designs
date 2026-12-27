# Rendering and offline viewing

Each catalogue entry has two offline pages. [The shared builder](viewer_pages.py) uses [one header](shell.html) with Home, Render and Design notes. [Render](render.css) places the model beside a scrollable control panel and moves that panel below the model on small screens. [Design notes](notes.css) opens without WebGL. Keep project controls, the guide and the model script in the project template. Start the notes with the movement a person can make and why the device might help.

## Interactive display

Use one Three.js perspective camera. The [lighting controls](lighting.html) sit inside the top-right of the stage. Studio enables shadows and Flat turns them off. The viewer remembers this choice when local storage is available. The [display helper](display.html) frames the model from its target, reference extent and visible width. Use the same camera for picking and `display.panScale()` for pointer movement. Juggleboard and Tracks share a [viewer](../Originals/juggleboard.js) that fits the bounding box directly and uses the lighting helper.

Run `python Tools/Rendering/test_viewers.py` with Playwright and Edge to check Shift-drag on static previews and automatic redraw after WebGL recovers.

## Rebuild

Run the following from the repository root with the project dependencies installed. The scripts use existing geometry. The Domino Board builder can also read its embedded assembly from the committed viewer.

```powershell
python Tools/Originals/viewer.py
foreach ($project in 'Contour','Curved-Tracks','Domino-Board','Finger-Cascade','Flip-Flop','HEXA-Parcours','HEXA-Mini','Marble-Plate','Tower','Three-Gear-Cascade','Crossweave','Twin-Tides','Step-Key') {
    python "Projects/$project/source/viewer.py"
}
python Projects/Marble-Plate/source/viewer.py --three
```

For a single original, append its folder name to the [archive viewer command](../Originals/README.md). After editing a shared file, rebuild all affected pages. Stage the generated pages and run the [website checks](../../website/README.md). Check navigation, lighting, reset, controls, narrow screens and the extracted ZIP. Website packages for projects with a local viewer script include the shared files beside it in `source/`.

## Domino Board

The Domino Board [renderer](../../Projects/Domino-Board/source/render.py) uses Blender Cycles. The [viewer builder](../../Projects/Domino-Board/source/viewer.py) embeds the assembly and Three.js in a standalone HTML file. Both use the assembly data produced by the project build.

[Open the finished viewer locally](../../Projects/Domino-Board/Review.html)
