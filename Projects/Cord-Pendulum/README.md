# Pendulum · R01

Hold the ball at one end of the board and let go. The person opposite can catch it as it slows down, or let it come back to you.

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes and drawings](Notes.html#files) · [STEP](Cord-Pendulum.step)

[![An orange ball on a single stem below a Y-shaped hanger](Overview.png)](Review.html#render)

[Try a set in the Cord Shop preview](https://abhuva.github.io/CNC-Designs/cord-shop/)

## Fitting the lanes together

Line up the same short ends. Four round tabs on the left fit into the right edge of the next lane. They run through both lower sheets. The top sheet covers the joint. The body stays 120 mm wide and the tabs stick out another 6 mm on the outside of a row.

I’ve allowed 1 mm between the 6 mm tab radius and the 7 mm socket radius. The first pair sits 72 mm from the starting end. The other three follow at 240 mm intervals. The guides also line up half a lane apart. The cords need the ends flush. The guides alone won’t hold the lanes together.

The main model shows the rounded version with cords. For a simpler build, keep the same outlines and skip the decorative edge roundovers. Deburr the cut edges. The standard middle sheet has no magnet pockets and the top has no logo.

### Cut the middle sheet from above

The [middle sheet setup](Options/Middle-Setup.dxf) combines the outline and the shallow cuts on the upper face. Cut both tube grooves 6.2 mm wide and 6.2 mm deep. Skim 0.5 mm off the upper faces of the tabs. Keep the outside profile for last. Try two finished offcuts together to check the fit after painting.

Seat the tubes on the floors of the grooves. Their centres sit 20.8 mm above the plywood underside. The top sheet closes both grooves with 0.2 mm of clearance above each tube.

### Optional cuts

For magnets, add the [ten through pockets](Options/Middle-Magnets.dxf) before profiling. Fit a 50 × 3 × 10 steel backer behind each magnet. Bond and enclose the hardware before fitting the top. Use 20 × 10 × 10 blocks, magnetised across the inward 10 mm dimension. Centre the magnets 18 mm above the plywood underside and match the polarity across adjoining lanes. The fit, bond, retention and pull still need testing.

The [E outline](Options/E-engrave-3mm.dxf) sits on the upper face, centred 20 mm from the short end. Use the outline for paint or a laser mark, or recess it 3 mm for the carved version. Leave it out for the plain version.

## Where does my hand go?

I want to close my hand around the ball from either side. The two strips come together above my hand. From there, a single 16 mm round stem runs into the top of the ball. There are 104 mm of clear stem between the joint and the ball.

![Two aluminium strips meet at a short joint above the round stem. Both sides of the ball are clear.](Grip.png)

## How far do I have to reach?

I chose a 72 mm ball and a distance of 380 mm from the bar to the middle of the ball. At 58° from vertical the catches are 645 mm apart. The ball passes 12 mm above the deck. To bring the catches closer together, start lower.

![Path of the centre of the ball from one catch to the other](Swing.svg)

Tap the ball for one pass. Tap it in motion to pause it. Play repeats the swing. The release angle changes both the distance between hands and the time it takes. At 58° the model takes about 0.66 seconds each way. It puts the moving mass at the centre of the ball and ignores friction. I still need to measure the effect of the strips, the bearings and the weight of the ball.

[![Pendulum between two straight Tracks](Mixed.png)](Review.html?view=pendulumSet#render)

## Pieces for one lane

Draft for a bench prototype. All dimensions in mm. The three sheets share a 120 × 960 outline. The bare deck is 36 high. The top of each frame is 490 above the underside of the plywood. The feet add another 2.75 before compression.

| Drawing | Count | Stock and cuts |
|---|---:|---|
| [Bottom](DXF/Bottom.dxf) | 1 | 12 birch plywood. Cut eight Ø16.4 recesses 2 deep on the underside. |
| [Middle](DXF/Middle.dxf) and [tube grooves](DXF/Middle-Upper-6.2mm.dxf) | 1 | 12 birch plywood. With the upper face up, cut the two 6.2 wide grooves 6.2 deep before cutting the outline. Their centres are 34.5 from each end. |
| [Top](DXF/Top.dxf) | 1 | 12 birch plywood. Cut four 12.4 × 44.4 slots through with R3 corners. Round the upper outside rim R6. |
| [Frame](DXF/Frame.dxf) | 2 | 12 birch plywood. Each foot has a 38 wide tongue extending 11 into the top sheet. The Ø16.2 hole takes a flanged bush. |
| [Strip](DXF/Strip.dxf) | 2 | 2 aluminium, 20 wide and 250.2 long before forming. Ø12 at the bar and two Ø5 holes at the joint. The Bend_reference lines mark bend centres. Leave them uncut. |

The outlines show finished dimensions. Cut test slots for the actual plywood and try the bushes in scrap before cutting both frames. Seat the shoulders on the deck. There’s 1 mm below each tongue and 0.2 per side across the thickness. The extra length clears the cutter at the corners. The shoulders and both frames need holding square while the glue sets.

## Making the Y

Use the same drawing for both strips. Measure from the centre of the Ø12 hole towards the narrow end of the Y. The bend centres on the flat blank are 22.0 and 188.2 away. Bend in opposite directions by 9.35° each with a 10 inside radius. Turn one strip around the length of the hanger to mirror the other. The straight ends should be parallel with 64 between the inside faces at the bar and 10 at the stem.

The drawing assumes the neutral line runs halfway through the thickness. Try one blank first, check the offset and springback, and transfer the small holes after forming if necessary. Deburr both faces and ease the long edges.

For the stem I’d try a Ø16 × 200 beech dowel with a dark matte finish on the exposed part. Cut two opposing flats 48 long at the upper end, leaving 10 between them. The two Ø5 cross holes are 12 and 36 from that end. Check the wood around both holes under load before choosing the final material.

## Hardware and assembly

1. Fit two 120 long aluminium tubes, Ø6 outside and Ø4 inside. Keep both ends flush and check the passages after bonding the sheets. Fit eight Ø15.9 × 4.75 rubber feet. Two shared Ø3 braids run across adjacent lanes at a height of 20.8 from the plywood underside.
2. Fit one plain bush in each frame, flanges inward. The model uses Ø16 outside, Ø12.2 bore, a 12 long body and a Ø22 × 2 flange. The bar axis is 464 above the plywood underside.
3. Lay out a Ø12 × 107 steel bar with the two strips on it. Put a 64 long spacer between the strips and a 4.5 collar outside each one. The spacers are Ø16 with a Ø12 bore. The stack is 77 wide between flanges 78 apart. I’d trial bonding the strips and spacers to the bar as one rotating assembly. The ends of the bar run in the bushes.
4. Fit the stem between the strips. Two Ø5 pins span the 14 wide joint with room for Ø10 × 2 heads on both sides. A single pin here would give the stem a second pivot. For the grip I’d try a Ø72 foam ball with a blind Ø16 socket 48 deep from the top. The stem ends 12 past the centre, leaving 24 of foam underneath. Test the bond and pull-out resistance on a sample.
5. Fit the frames over the bar before seating the feet in the top sheet. Check the swing with both frames clamped in place. The model allows Ø18 × 4 for each bar retainer with a Ø6 shank going 10 into the end. The bar bore, pin heads and end screws show the space required. Threads, retention, bond clearances and bearing fits still need samples.

## The wrap

I bring the braid under a 50 × 9 mm wooden stick towards me, over the stick and down the back. Facing the tube, I make one clockwise turn around the part of the braid coming out of it. I’d fit the last tassel after threading. Choose **Cord wrap** in the [viewer](Review.html#render) to look behind the stick.

I want to see how much the slight stretch in the braid helps hold that last turn. I still need to check slippage, wear, release and what to do with spare cord. Loose cords and loops can be dangerous for young children. This is a workshop study for adults.

## What I need to check

The STEP includes the hanging ball, hardware, feet and both tubes. The cords and end fittings appear in the shared viewer. Four round tabs line up with sockets on the next lane. The model clears both frames through the illustrated swing. The 72° setting is a viewer limit. There’s no mechanical stop.

Before trying it with another person I want to test the frame against a sideways pull, check retention at both ends of each strip and measure the real clearance under load. The round ball passes the legs with 5 mm of space on either side in the model. The gap below the ball, moving strips, frames and pivot leave pinch points. I still need to work out guarding, hand clearance beside neighbouring lanes and how to secure the cords without loose loops. Keep this draft to bench trials.

Design by Marc Bielert · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The straight Juggleboard idea comes from Craig Quat ([Quatprops](https://www.quatprops.net/)).
