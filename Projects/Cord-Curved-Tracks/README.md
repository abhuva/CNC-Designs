# Cord Curved Tracks · R01

Let go of a ball on the left. While it rolls, you have time to throw another ball to someone or catch one yourself. Pick up the first ball as it climbs the right side, or wait for it to come back.

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes and drawings](Notes.html#files) · [STEP](Cord-Curved-Tracks.step)

![A yellow ball in the seat at the end of the curved rails](Overview.png)

[Try a set in the Cord Shop preview](https://abhuva.github.io/CNC-Designs/cord-shop/)

## Fitting the lanes together

Line up the same short ends. Four round tabs on the left fit into the right edge of the next lane. They run through both lower sheets. The top sheet covers the joint. The body stays 120 mm wide and the tabs stick out another 6 mm on the outside of a row.

I’ve allowed 1 mm between the 6 mm tab radius and the 7 mm socket radius. The first pair sits 72 mm from the starting end. The other three follow at 240 mm intervals. The guides also line up half a lane apart. The cords need the ends flush. The guides alone won’t hold the lanes together.

The main model shows the rounded version with cords. For a simpler build, keep the same outlines and skip the decorative edge roundovers. Deburr the cut edges. The standard middle sheet has no magnet pockets and the top has no logo.

### Cut the middle sheet from above

The [middle sheet setup](Options/Middle-Setup.dxf) combines the outline and the shallow cuts on the upper face. Cut both tube grooves 6.2 mm wide and 6.2 mm deep. Skim 0.5 mm off the upper faces of the tabs. Keep the outside profile for last. Try two finished offcuts together to check the fit after painting.

Seat the tubes on the floors of the grooves. Their centres sit 20.8 mm above the plywood underside. The top sheet closes both grooves with 0.2 mm of clearance above each tube.

### Optional cuts

For magnets, add the [ten through pockets](Options/Middle-Magnets.dxf) before profiling. Fit a 50 × 3 × 10 steel backer behind each magnet. Bond and enclose the hardware before fitting the top. Use the same 20 × 10 × 10 blocks as on the straight Track, magnetised across the inward 10 mm dimension. Centre the magnets 18 mm above the plywood underside and match the polarity across adjoining lanes. The fit, bond, retention and pull still need testing.

The [E outline](Options/E-engrave-3mm.dxf) sits on the upper face, centred 20 mm from the short end. Use the outline for paint or a laser mark, or recess it 3 mm for the carved version. Leave it out for the plain version.

## Where the rails sit

I wanted to bring the curve a little closer to the table. The rails and end walls fit through the top sheet and sit on the middle one. You can see straight through between the rails.

![Sections through the straight pocket and the centre of the curved lane](Low.svg)

At the centre of the curve, the lowest point of the ball is **27.36 mm above the plywood underside**. The ball sits 24 mm higher than in the straight Track’s pocket. The rails are 20.03 mm high at the centre and 86.31 mm at the ends. The rise from the centre to each end stays the same.

## Where do I put my hand?

[![The circular cut in both rails and the end wall](Seat.png)](Review.html?view=rest)

I wanted to be able to put the ball down and leave it there until I’m ready. Looking down, the rails and the end wall form a U. They all finish at the same height. A single circular cut takes 3 mm from each of the three inside faces. An 80 mm ball sits about 4.7 mm lower here than on the flat.

![The ball at rest, at release and on its first return](Return.svg)

Lift the ball out of the seat and move it 30 mm towards the middle. That puts its centre 6 mm beyond the flat. Open your hand and it rolls down the curve. The two release points are 704 mm apart.

I liked the long curve on the Play Juggling version. You can put a ball down partway up the slope and pick it up at a different point on the other side. Here one circular arc runs almost all the way between the flats. The ball drops about 66 mm from the release mark to the middle.

These are estimates for the first trip out and back. The distance is measured along the board from where I let go. The time starts when I open my hand and ends when the ball turns again on my side.

| Assumed rolling resistance as a share of ball weight | Distance short of my hand | Time |
|---|---:|---:|
| 0.5% | 21 mm | 3.45 s |
| 1% | 40 mm | 3.44 s |
| 2% | 77 mm | 3.44 s |

The viewer treats the ball as a hollow sphere rolling without slipping. It takes the same amount of energy away for every millimetre travelled along the curve. I haven’t measured that loss yet. I want to try the finished rails with several balls, filming from the side with a ruler alongside the track. Release each ball from the same mark at both ends and compare the first return and the time it took.

## Three different lanes

![A curved track, a straight track and a row of eleven cards joined side by side](Mixed.png)

Two cords run through the lanes, 34.5 mm from each end. The four tabs fit the sockets on the neighbouring lane. Line up the short ends before threading the cords. I’ve allowed for 6 mm tubes with a 4 mm bore and a 3 mm braid. Both tube axes sit 20.8 mm above the plywood underside.

I bring the braid under a 50 × 9 mm wooden stick towards me, over the stick and down the back. Facing the tube, I make one clockwise turn around the part of the braid coming out of it. I’d fit the last tassel after threading. Choose **Cord wrap** in the [viewer](Review.html#render) to look behind the stick.

I want to see how much the slight stretch in the braid helps hold that last turn. I still need to check slippage, wear, release and what to do with spare cord. Loose cords and loops can be dangerous for young children. This is a workshop study for adults.

## Cutting drawings

All dimensions are in millimetres. The body measures 960 × 120. All wooden parts use 12 mm plywood. Each drawing shows one part at full size. The sheet drawings run from Y = 0 to 960, with X = 0 to 120 across the body. The rails and stops are drawn flat in their own coordinates.

| Part | Quantity | Machining |
|---|---:|---|
| [Bottom](DXF/Bottom.dxf) | 1 | The drawing shows the upper face. Mirror the outline about X = 60 to cut the profile and eight Ø16.4 foot recesses from below. Cut the recesses 2 deep. |
| [Middle](DXF/Middle.dxf) | 1 | Cut the tube grooves and skim the tabs from above before profiling. |
| [Tube grooves](DXF/Middle-Upper-6.2mm.dxf) | Same middle sheet | Two grooves, 6.2 wide and 6.2 deep, cut from above. |
| [Top](DXF/Top.dxf) | 1 | Cut the 88.4 × 852.4 opening with R3 corners. Round the upper outside rim R6 on the rounded version. |
| [Rail](DXF/Rail.dxf) | 2 | The R983.33 arc blends into each 56 mm flat through a short R16.67 arc. Round the inside running edge R1 and the outside edge R3. |
| [End wall](DXF/Stop.dxf) | 2 | 86.31 high from the middle sheet. The R3 corners face up. Round the outer back rim R4 along both sides and across the top. |
| [Ball seats](DXF/Assembled-Seats.dxf) | One operation from above | With the rails and end walls together, cut both Ø70 circles on the Pocket_8mm layer 8 deep from the flats. Skip the Reference_only outlines. Ease the inside edges and the three arcs at each seat R1. |

Use the outside corner of the 88 × 852 rail assembly as the origin for the ball seats. The centres are at (44, 44) and (44, 808). Each cut leaves 9 mm of the original 12 mm wall at its narrowest point. Try the cut on a spare U first. Check that the ball stays put and lifts out comfortably after painting.

Cut the same 64 × 828 opening with R8 corners through the bottom and middle sheets. That leaves 5.8 mm to the nearest foot recess. I still need to check how much the frame flexes.

Centre the 88 × 852 rail assembly on the 120 × 960 deck. Leave 16 mm on either side and 54 mm at each end. Both rails are 828 mm long. Use 64 mm spacers between their inside faces while gluing. The glue face is 24 mm above the underside. The wood stands 110.31 mm high. There’s 0.2 mm of room on each side before finishing. On the magnetic option this seam runs over the edge of the steel pockets. Check the fit and enclosure on a sample before bonding.

Allow two 120 mm tubes, eight 15.9 × 4.75 mm rubber feet and one 80 mm stageball per lane. I want to dry-fit both rails, check that they meet both stops and roll the ball through the middle before bonding. Check the cord passages again after glue-up and finishing.

The digital checks cover nominal fit, both running contacts and both stops. Plywood variation, ball deformation, a bowed table and wear can change the clearance. The STEP shows the wooden assembly, tubes and feet. The ball and shared cords are shown in the viewer.

CNC design by Marc Bielert · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The straight Juggleboard and Domino ideas come from Craig Quat ([Quatprops](https://www.quatprops.net/)).
