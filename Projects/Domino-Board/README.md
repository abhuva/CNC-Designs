# Domino · R06

**Original idea** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

Push the first card and watch the row fall. The last card rests at an angle so the person opposite you can send the wave back. I want to take the lane out of its case, put it on the table and start playing.

[Play the wave](Review.html) · [Lane on its own](Review.html#solo) · [Magnetic base](Review.html#base) · [Attach the lane](Review.html#dock) · [Lane STEP](Domino_Solo_R06.step) · [See the end stop](Review.html#stop) · [Lift the socket side](Review.html#socket) · [Design notes](Notes.html)

![Ten cards in a glued frame on a single plywood deck](Domino_Solo_R06.png)

The lane can stand on its own eight feet. I only need the magnets if I want to join it to another lane or Magnets Tracks. The [Magnets Base project](https://abhuva.github.io/CNC-Designs/files/Magnets-Base/Notes.html) includes a layout for making both pieces together. The frame stays glued to its 120 × 960 × 12 mm deck. The deck sits 14.75 mm above the table on its own and 39.75 mm up on the magnetic base, before the feet compress.

The R05 frame comes apart for transport. Both versions use the same cards, discs and magnetic spacing. The version menu beside Home opens R05, including the ginkgo joints and the two sliding catches.

## One-piece rails

Each rail has ten 40 mm holes at 92 mm intervals. The pivots sit 30 mm above the deck. Before rounding the rim, there’s 10 mm of wood above and below each bearing. The rails are 72 mm apart on their inside faces. Each card is 70 mm wide and has a 12 × 14 mm axle cut from the same sheet as the body.

Each 39 mm disc has a 12.25 × 14.25 mm slot. The disc sits flush with the tip of the axle, 2.5 mm from the shoulder of the card. That gives the bearing 0.5 mm of radial play. Check the [hinge fit](Hinge.html) after finishing the wood. Even a small amount of paint on both faces can change how freely the row moves.

I want to know how much easier a smaller disc would turn. [Compare the disc sizes and try a square opening](Hinge.html#turning). In the calculation a 31 mm disc reduces the turning resistance by about a quarter. The thinnest part of the disc drops from 10.1 to 6.1 mm. The drawings still use 39 mm discs. I need to compare a pair of finished samples before changing the whole row.

## Where the end card rests

The 96 mm wide end panels and the rails all stand **60 mm above the deck**. I glue a 71 × 60 × 12 mm stop to the inside of each end panel, leaving 0.5 mm on each side between the rails. Keep the top edges level. The inner edge sits 17 mm from the first pivot, 30 mm above it. The card leans about **19.5° from upright** in the model. A second 12 mm layer would leave only 5 mm for the 6 mm half-thickness of an upright card.

The frame measures **910 × 96 mm**. The 37 mm high rail tongues finish flush with the front and back faces. Each end panel has an open notch on each side, 12.125 mm deep and 37.25 mm high. The cutter reliefs sit at the inside corners. Check that the faces line up before gluing.

I wanted to hide the ends of the tenons when you turn the lane over. The six rail tenons and two end tenons now extend **8 mm** into **9 mm deep** pockets. That leaves 1 mm clear below the tips and 3 mm of wood underneath on a 12 mm deck. Each pocket measures 60.25 × 12.25 mm with cutter reliefs. Measure the plywood before cutting. A thinner deck leaves less wood under the pockets.

## Rounding the outside edges

I use the same **6 mm radius** as on Tracks and Juggleboard. The DXFs show the full outlines for the through cuts. The roundover is a separate operation before assembly. The lane STEP model includes the finished edges.

- On the deck, follow the upper outside edge all the way around. Leave the underside, hook openings, catch hole and tenon pockets square.
- On each rail, round the long top edge on the outside face. At the top of each bearing, 4 mm of straight wall remains below the curve.
- On each end panel, continue the curve across the top of the outside face and along both 12 mm returns so it meets the rails. Mark the outward faces before cutting. Keep the tenons, notches and inside edges square.

Leave the two inner stops square where the cards rest. Dry-fit the frame and check that the curves meet at all four corners.

## Two-sided machining

I want the rubber feet to slide into the grooves without catching. I’ve put two pin holes in the waste so I can turn the plywood over without having to line it up by eye. The drawings are in millimetres. Use 12 mm stock and a flat sacrificial MDF board.

![Two faces of the same sheet with pin positions and check holes](R06_Registration.svg)

Choose **one pair** of files per blank. A shows the underside. B shows the upper face as you see it after the flip. The whole sheet includes all 37 plywood pieces. Use the Top pair for the deck alone.

| Job | Blank, X × Y | Pin centres (X, Y) | Files |
| --- | --- | --- | --- |
| Scrap test | 160 × 160 | (80, 10) and (80, 150) | [Test A](DXF/Registration/R06_Test_A.dxf) · [Test B](DXF/Registration/R06_Test_B.dxf) |
| Full sheet | 1,000 × 684 | (10, 342) and (990, 342) | [Sheet A](DXF/Registration/R06_Lane_A.dxf) · [Sheet B](DXF/Registration/R06_Lane_B.dxf) |
| Deck | 160 × 1,000 | (80, 10) and (80, 990) | [Top A](DXF/Registration/R06_Top_A.dxf) · [Top B](DXF/Registration/R06_Top_B.dxf) |

**Keep the same XY zero at the lower left of the blank.** Import both files at their saved coordinates, without centring on the drawing or mirroring again. The pin holes and the outlines have different bounding boxes. The grey outlines on A in the diagram are only a guide.

1. Try the Test pair on scrap first. Mark the left end of the full sheet, or the end at Y = 0 on the narrow blanks and test piece. Mark both faces.
2. Clamp the blank. On A, use `Pins_6mm` for two nominal Ø6 mm bores through the waste into fixed sacrificial MDF. Choose the depth for your pins and MDF. Allow for the measured fit and keep the pins below the top surface. Leave the pins out while cutting these holes.
3. Bore the two Ø4 mm `Check_through_4mm` holes through the waste. Cut `Pocket_2mm` for the feet on production blanks. Leave the outside profiles intact.
4. Clear the chips, insert the pins and turn the sheet about the line between them. On the full sheet turn near edge to far edge around Y = 342. Keep the left end on the left. On the other blanks turn left to right around X = 80. Keep the marked end at Y = 0. Seat the blank flat, clamp it and check Z on the new surface.
5. On B, cut only `Check_1mm` first. The Ø10 mm pockets are 1 mm deep. Each should leave a 3 mm ring around the Ø4 mm hole. Check both rings before going further. Half the difference in opposite ring widths gives the centre error in that direction. If a ring is off centre, check the flip, pin fit, seating and XY zero. The test piece ends here.
6. On the deck, cut the eight mortises on B using `Pocket_9mm`. Keep the four hook holes and the centre catch hole on `Inside`. Cut `Inside` through next and `Outside` through last. Plan the hold-downs, bridges and lead-ins in CAM. Round the outside rims in a separate pass.

On each narrow blank the body runs from X = 20 to 140 and Y = 20 to 980.

I’ve checked the two faces against the part drawings in CAD. The closest waste hole has 5 mm to the outline, leaving about 1.8 mm after a 3.175 mm outside cut. Keep lead-ins away from the holes. I still need to measure the fit and repeatability on the machine.

## Individual drawings and through cuts

For a separate CAM layout, the [single sheet DXF](DXF/R06_Lane_12mm.dxf) shows just the through cuts for the 37 parts on a **1,000 × 684 × 12 mm** blank. The nearest outlines are 7 mm apart. Allow extra stock for hold-downs. Set tool offsets in CAM for the 3.175 mm cutter. Cut inside contours first and outside profiles last.

![The 37 parts laid out for cutting](R06_Single_Sheet.svg)

These local drawings have different origins from the registered A and B files. The registered sheet moves the original through cuts 10 mm along X to make room for the pins. Keep the two layouts separate.

| Drawing | Pieces |
| --- | --- |
| [Top](DXF/R06_Top_12mm.dxf) | Four hook openings and one hole for the spring catch |
| [Casing](DXF/R06_Casing_12mm.dxf) | Two rails, two ends and two stops |
| [Cards](DXF/R06_Cards_12mm.dxf) | Ten cards |
| [Discs](DXF/R06_Discs_12mm.dxf) | Twenty discs |

The separate pocket drawings use the same XY origin as the individual panel drawings. Y runs along the lane. The registered A and B pairs already include the corresponding pockets.

| Face | Operation |
| --- | --- |
| Deck upper face | [Eight blind mortises, 9 mm deep](DXF/R06_Top_Upper_9mm.dxf) |
| Deck underside | [Eight foot seats, 2 mm deep](DXF/R06_Top_Underside_2mm.dxf) |

I’ve moved the deck feet out towards the long edges to give the lane a wider stance when someone presses on one side. The foot centres are 14 mm in from either side on both the lane and its base. The four corner feet line up, 40 mm from each end. The other two pairs on the deck sit 48 mm beyond the magnets at 360 and 600 mm. This leaves 12 mm between each sliding groove and the slot for the steel strip.

On the deck, cut the eight seats at X = 14 and 106 mm, Y = 40, 408, 648 and 920 mm.

The foot seats are 16.4 mm across. The 3M Bumpon SJ6115 feet measure 15.9 × 4.75 mm and project 2.75 mm before compression. Fit eight on the lane.

## Assembly in the workshop

1. Measure the stock and try the eight tenons in the deck. Check that the shoulders sit flat on the deck and the tips clear the pocket floors.
2. Fit the stops to the inside of the ends. Keep the tongue openings clear. Fit the discs to the card axles. Use a spacing jig to hold the ten cards with their pivots aligned. Lean both end cards inwards.
3. Slide the one-piece rails over the two rows of discs. Slide each end panel onto the rail tongues. Seat the frame in the deck and test the wave both ways. Check that the cards clear the stops, except where the end cards rest.
4. Once the fit works, glue the fixed joints, including the tenons in the deck. Keep glue and squeeze-out out of the bearings. Check that the rails stay parallel and the discs turn freely as the glue sets.

I still need to try this in finished plywood. The assembly order matters because a damaged card will be hard to replace once the frame is glued.

## Rebuild R06

From Projects/Domino-Board/source in the full repository, install the packages in requirements.txt in a Python 3.13 environment. To generate just the registered layouts and diagram, run `python glued.py registration` and check them with `python verify.py registration`. To regenerate Domino and Magnets Base together run `python glued.py`, `python verify.py glued`, `python render.py solo complete magnetic` and `python viewer.py`. The R05 drawings have their own generator, `magnetic.py`. Run `python viewer.py --r05` for the older viewer. The comparison lane uses the Magnets Tracks v2.0 geometry. The standalone ZIP includes a copy.
