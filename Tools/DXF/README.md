# DXF generation

The Domino Board [profile functions](../../Projects/Domino-Board/source/profiles.py) turn outlines into CAD wires and closed DXF polylines. [build.py](../../Projects/Domino-Board/source/build.py) shows how the design uses them for sheet layouts.

For two-sided work, follow the [registration convention](../../Documentation/Two-Sided-Machining.md). The [R06 generator](../../Projects/Domino-Board/source/registration.py) places each face in machine coordinates and keeps the diagram separate from the cuts. Run `python glued.py registration` and `python verify.py registration` in the Domino Board source folder to rebuild and check just those files.

See the [project guide](../../Projects/Domino-Board/README.md) for the build environment and commands.
