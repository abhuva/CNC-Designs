# Tracks · v2.0

Roll a ball along one track and let someone sitting opposite you roll it back. With a second track beside it, try sending a ball with each hand. You can move the tracks further apart or bring them together again.

Tracks is my single-lane version of [Craig Quat’s](https://www.quatprops.net/) Juggleboard from Functional Juggling. It lets you experience juggling without throwing or catching.

![Tracks on its own](Overview.png)

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes](Notes.html) · [2021 drawings](v1.0/README.md)

The sides are straight. This design has no magnets or connecting joints and can’t attach to the Magnets line. For the matching magnetic design see [Magnets Tracks](https://abhuva.github.io/CNC-Designs/files/Magnets-Tracks/Notes.html).

## Room for the ball

I use three sheets of 12 mm plywood. An 80 mm ball rests lower in the pockets than on the 64 mm rails. In the model it clears the table by 3.36 mm in the pocket and 8 mm on the straight, even before I fit the feet. [Compare the sections](Notes.html#contact).

## Cutting the plywood

The finished wood measures **120 × 960 × 36 mm**. The drawings are in millimetres. Keep the marked end at Y = 0. Check the contours in CAM and measure the stock before cutting.

1. Cut one [top](Plain/Top.dxf) and two [matching lower sheets](Plain/Plain-Lower.dxf). The two lower lane profiles line up through the curves and pockets.
2. Cut the [top engraving](Plain/E-engrave-3mm.dxf) 3 mm deep. Use a 6 mm radius roundover on the upper face along the rim, rails and pockets. Leave the dowel holes and the lower sheets square.
3. With the bottom sheet underside up, cut the [foot recesses](Plain/Underside-Feet-2mm.dxf) 16.4 mm across and 2 mm deep. Add the [signature](Plain/Underside-EigenArts-2mm.dxf) 2 mm deep on the underside in the same setup.
4. Dry-fit with four 8 mm dowels. Check the rail alignment and try rolling the ball out of both pockets before gluing. After the finish cures, fit 8 rubber feet. I’ve allowed for 3M Bumpon SJ6115 feet, 15.9 × 4.75 mm.

This is a draft. I still need to try the fine strokes of the engraving, check the grip and see how a real ball rolls on the finished edges.

CNC design by Marc Bielert · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
