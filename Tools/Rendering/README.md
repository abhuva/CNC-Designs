# Rendering and offline viewing

## Interactive display

Juggleboard uses a single perspective camera and embeds [lighting.html](lighting.html) inside the 3D view. Rebuild both Juggleboard pages with `python Tools/Originals/viewer.py Juggleboard`. Other project viewers embed [display.html](display.html). Projection and lighting switch independently without resetting the model, camera angle or assembly controls. The defaults are Perspective and Studio. Preferences are saved in browser storage when available. Choose Flat to turn off shadow rendering.

The viewer template supplies the original orthographic camera for framing, the model centre and a reference width in millimetres. The shared controls use these to set the perspective view and shadow bounds. Picking must use `display.camera`, which is the camera currently rendering the model.

After editing the shared controls, regenerate the viewers using the project scripts, including both Marble Plate sizes and [the archive](../Originals/README.md). Copy the Domino Board viewer from its source directory into its project root. The website build checks that each viewer embeds the current controls. Website ZIPs include a copy in `source/` for the standalone builders. When moving a project out of the repository manually, copy `display.html` beside `viewer.py` to rebuild it there.

## Domino Board

The Domino Board [renderer](../../Projects/Domino-Board/source/render.py) uses Blender Cycles. The [viewer builder](../../Projects/Domino-Board/source/viewer.py) embeds the assembly and Three.js in a standalone HTML file. Both use the assembly data produced by the project build.

[Open the finished viewer locally](../../Projects/Domino-Board/Review.html)
