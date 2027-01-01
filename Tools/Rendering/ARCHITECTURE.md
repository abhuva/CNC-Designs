# One viewer for the EigenArts sketchbook

Someone who has explored Juggleboard should already know how to move around Newton. Dragging a ball can mean something different on each board. Moving the view should always feel the same.

## What belongs where

| Change | Edit here | Example |
| --- | --- | --- |
| What the catalogue lists | [catalog.toml](../../website/catalog.toml) | Title, slug, folder, parent, categories and finished build status |
| What someone can make or try | Project README and design notes source | Pocket dimensions, directions for play and open questions |
| What the model contains | Project geometry generator or [originals builder](../Originals/build.py) | Sheets, balls, pockets and their dimensions in mm |
| How a person moves the view | [navigation.js](navigation.js) and [display.html](display.html) | Shift-drag, orbit, zoom, projection and lighting |
| What happens to a particular part | Project or family script | [Roll a ball](../Originals/juggleboard.js), [turn a crank](../Automata/automata.js) or [move two grips](../../Projects/Contour/source/viewer.js) |
| What every page contains | [viewer_pages.py](viewer_pages.py), [shell.html](shell.html), [render.css](render.css) and [notes.css](notes.css) | Header, tabs, stage, sidebar, common instructions and downloads |
| What gets published | [website/build.py](../../website/build.py) | Local links, archives, source files and licences |

Keep the drawings and optional STEP, STL and other manufacturing files in the project folder. Use the existing catalogue entry for filtering. A viewer can have several layouts without adding a card for every layout.

Use the [catalogue relationships](../../website/README.md#versions-variants-and-studies) for separately documented versions, variants and studies. The shared header switches to the matching viewer or Design notes page. Keep those links relative inside a family. A single-edition export points to the other edition online. Its manifest records that choice so rebuilding offline reproduces the same links. Use `viewer = "originals"` for a new design using this viewer family without an original drawing inventory, and `notes_file` to give the edition a distinct notes template.

## Interaction rules

1. Drag the background to rotate. Hold Shift when pressing to pan, even over a moving part. The model follows the pointer. Panning leaves the viewing angle, zoom, lighting, animation and part positions alone. Keep the gesture selected at press time until release or cancellation.
2. Scroll or use **+** and **−** to zoom. Arrow keys rotate the focused canvas. Shift + arrow keys move the model in the indicated direction. Keep browser shortcuts and sidebar controls independent. A tap can operate a part. A drag, cancelled pointer or Shift-click must never become a tap.
3. Use a single perspective camera for rendering and picking. Studio and Flat change the lighting without moving the view. Reset or Fit view clears the pan. A project may also restore a starting pose or reset a mechanism. Changing the lighting must preserve both.
4. Put the model beside its controls and keep the controls usable below the model on narrow screens. Keep Design notes and relative downloads available without WebGL. Provide a static preview when the renderer cannot start. Hide controls that need a live model.
5. Keep each exported project usable offline. Embed the common code at build time. Both the hosted page and the extracted ZIP must work with the same gestures. Keep the public catalogue link in offline copies.

## Layers and playback

Pass an ordered mapping of part keys to short labels as `layers` in `build_pages`. The builder includes the [controls](playback.html), [styles](playback.css) and [script](playback.js). The original ball drawings use an empty mapping with `ball_icon=True` for a single toggle.

Call `createPlayback($, update, togglePlay, action)` once in the adapter. Use `visible(key)` to group meshes, `enable(on)` to show Play and `playing(on)` to update the button. Stop the mechanism when its moving layer is hidden. Close the menu on view changes and reset the switches on Inspect reset. Use `createPartPicker` with the active camera and the full set of selectable and obstructing meshes. Keep the timing and part transforms in the adapter.

## Inspect and Render

The shared header opens **Inspect** at `Review.html` for every model. This is the technical view for outlines, part visibility and separation. **Render** at `Review.html#render` shows the assembled object, including its finishes and fitted hardware. Both views support movement, playback, lighting and navigation. The project keeps its Draft status until it has a working physical build.

Set `finished_view = true` once in the project’s catalogue entry when the finish is ready. This adds the Render link on the site and both offline pages. The [stage](stage.js) owns the active tab and browser history. Mark each set of controls with `data-only="inspect"` or `data-only="render"`. Start Render controls hidden. Keep common controls outside both groups.

Return `setView(view)` from the project adapter. Use the same geometry, camera, picking and animation state in both views. In Render, set the effective separation to zero, show all parts, and apply finish materials and accessories. Restore the inspection settings on return. The [matte colours](paint.js), [plywood shader and contact shadow](plywood.js) are shared. The build includes their sources and texture in ZIPs with a finish preview. See the [lane adapter](../Originals/juggleboard.js) and its [finish materials](../Originals/finish.js). Include assets and rebuild sources in the export and test the transition during playback, from hidden and separated states and via a direct link.

## A model you can inspect

Use `viewer = "static"` in the [catalogue](../../website/catalog.toml) for a model that only needs rotation, panning and zoom. Supply the usual project title, revision, cover image, summary, category and folder. Keep the README, drawings and `assembly.json` in that folder. No project script or HTML template is required.

The shared [inspection viewer](static.js) reads named meshes and placed parts. Each mesh contains a list of XYZ points in millimetres and a list of triangles with zero-based point indices. Each part supplies a mesh name, a colour in `#RRGGBB` and a row-major 4 × 4 transform. You can place the same mesh more than once. This complete example draws a tetrahedron.

```json
{
  "meshes": {
    "block": [
      [[0,0,0], [100,0,0], [0,100,0], [0,0,100]],
      [[0,2,1], [0,1,3], [1,2,3], [2,0,3]]
    ]
  },
  "parts": [
    ["block", "#cc8833", [[1,0,0,0], [0,1,0,0], [0,0,1,0], [0,0,0,1]]]
  ]
}
```

The default Design notes page uses the catalogue summary, the README link and the DXF and STEP files in the folder. For longer notes, add `source/notes.html` with a `__DOWNLOADS__` slot. The mesh is a separate visualisation input. Keep the original CAD files for fabrication. The viewer does not convert arbitrary STEP or DXF files.

## A model with moving parts

Use the closest family that supports the mechanism. Juggleboard and Tracks share [one script](../Originals/juggleboard.js). The four hand-driven machines use [another](../Automata/automata.js). Keep the geometry formats that suit their models. A regular project builder calls `assembly_pages` for standard assembly data or `build_pages` for a different format. The sidebar template contains project controls and optional styles.

[The stage](stage.js) creates one renderer, scene, camera and orbit state. It owns canvas sizing, WebGL startup, lighting, the static preview, input binding and the reset button. The project implements `createProject(stage)` and returns the following callbacks.

| Callback | Responsibility |
| --- | --- |
| `start(navigation)` | Load the initial assembly, bind its controls and draw the first pose. |
| `draw()` | Draw the current state. Use `display.frame(target, [width, height])` for a fixed span or `display.renderBounds(bounds, target)` to fit a complete range of movement. |
| `reset()` | Restore the intended project pose. The stage releases gestures and clears the pan first. |
| `resize()` | Optional. Recompute the fit if the project needs more than a redraw. |
| `actions` | Optional. Supply part-specific `begin`, `tap` or `hover` handlers. |

For a draggable part, return an object with a `move(event)` method from `begin(event)`. To remember a tapped part at press time, return an object with a `tap()` method. Return nothing to allow background rotation or `false` to ignore the press. Enable `multi` only for independent part drags. Cancel captured gestures before replacing their objects.

Use the supplied `camera` for picking. Change `orbit.yaw`, `orbit.pitch` and `orbit.zoom` to set the initial pose. Pass unusual limits or a Y-up orientation through the page builder. Keep project controls, dimensions, animation timing and part selection in the family code. Never add another wheel handler, lighting panel or renderer in a project.

## How a change reaches every copy

1. Edit the common source or a family script. [The rebuild command](README.md#rebuild) reads the catalogue. The website build also runs it automatically. All viewers use the same [stage markup](stage.html) and the [same licensed Three.js source](package/LICENSE).
2. The normal builder lives in `source/viewer.py` at the family root. A nested variant can use `viewer_args` to pass options to that builder. Use `viewer = "automata"` to include the hand-driven machinery sources. The original drawing sets use `archive = true` and their own inventory checks.
3. [The site builder](../../website/build.py) writes relative links for hosted pages. Each ZIP includes the complete offline pages, project data, the shared builder and a small `source/viewer.json` generated from that family's catalogue records. Keep builder dependencies in `BUILDER_FILES`.
4. Commit regenerated pages with their sources so a checkout works offline. CI checks the generated pages against Git. [The archive test](test_exports.py) extracts each ZIP without its Render and Design notes pages, rebuilds them and compares their bytes with the packaged and repository copies.

## Why this split

The 2026 review found twelve implementations of pointer input. Nine of the nineteen viewers lacked Shift-drag. Renderer startup and error handling also varied. The repository had ten identical copies of Three.js, and Domino Board could need an old page to recover its mesh.

All models now use the same stage and navigation. The [Domino assembly](../../Projects/Domino-Board/source/assembly.json) is an independent input to both the viewer and the preview renderer. The remaining duplication in exported HTML is intentional. It lets people open a downloaded project without a server or a network connection. A shared change still updates each generated page, so review the shared source and run the catalogue checks before publishing.
