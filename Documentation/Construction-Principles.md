# Construction principles

Keep a design’s source, drawings, assembly instructions and test pieces together in its project folder. Use relative links within the folder so that a standalone export works offline.

Separate review drawings from cutting layouts. Include stock thickness, units and part counts. For a removable assembly, show how to reach and release each fastener.

For work on both faces, follow the [two-sided machining convention](Two-Sided-Machining.md). Provide a shared origin, pin holes in the waste, separate A and B files, a flip diagram and a test piece.

## Magnetic long edges

I want to add a lane without the pieces sliding past each other as we play. Magnets Tracks, Magnets Juggleboard and Magnets Base share the [same long-edge joint](../Tools/DXF/round_tabs.py). Use the body edges for the lane spacing. Allow another 6 mm for the exposed tabs on the outside of a row.

- Looking from the marked end, put tabs on the left and sockets on the right. Cut both lower sheets. The sockets open underneath. Skim 0.5 mm off the top of each middle tab. [See the section](../Projects/Magnets-Tracks/Curved/Long-edge.svg).
- Repeat the tabs 72 mm from the marked end and every 240 mm after that. The magnets follow 48 mm later. Keep the magnet centres 18 mm above the underside of the wood. Match the feet so the centres stay level on the table.
- Check both sides of the joint with the ends aligned and with a 480 mm offset. Pull the pieces apart before shifting a row. Check the fit and the glue joints again after finishing.

## Checks

Record which checks were performed in CAD and which were tried in the workshop. A small test piece can answer a fit question before a full sheet is cut.
