# Cord Domino · R01

Tip the first card and watch the row fall. The last card leans against a low block so the player at the other end can send the wave back. I wanted to be able to reach round a ball on the next lane without bumping my hand on a high frame.

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes and drawings](Notes.html#files)

![Eleven cards partway through a wave](Overview.png)

Original idea by Craig Quat ([Quatprops](https://www.quatprops.net/)). CNC design by Marc Bielert · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).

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

The [E outline](Options/E-engrave-3mm.dxf) sits on the first end block, centred 32 mm from the short end in board coordinates. Use the outline for paint or a laser mark, or recess it 3 mm for the carved version. Leave it out for the plain version.

## Two cords across the table

Each lane is 120 mm wide and 960 mm long. Two cords run across the lanes, one 34.5 mm from each end. Line up the ends so the tubes meet. Fit the four round tabs into the next lane and pull the cords snug. I still need to check how well the lanes stay in line during play.

I’ve allowed for a 120 mm tube at each end, 6 mm outside and 4 mm inside. The centre of the bore is 20.8 mm above the plywood underside. The idea is to thread a 3 mm braid through the tubes with a blunt leader. The thickest part of the leader and splice has to pass through the 4 mm bore. I still need to try this with several finished lanes.

I bring the braid under a 50 × 9 mm wooden stick towards me, over the stick and down the back. Facing the tube, I make one clockwise turn around the part of the braid coming out of it. I’d fit the last tassel after threading. Choose **Cord wrap** in the [viewer](Review.html#render) to look behind the stick.

I want to see how much the slight stretch in the braid helps hold that last turn. I still need to check slippage, wear, release and what to do with spare cord. Loose cords and loops can be dangerous for young children. This is a workshop study for adults.

## The cards

Eleven 70 mm wide cards turn on 5 × 89 mm pins spaced 80 mm apart. Their centres sit 24 mm above the underside. Each pin rests between two matching 5.2 mm wide seats, 2.6 mm deep on each face. The middle drawing shows the upper face. The top drawing uses the same plan coordinates for the seats on its underside. The top is symmetric across its width. The bottom profile is drawn **upper face up**. Mirror the outline about X = 60 if cutting from below. The foot pattern is symmetric.

The [card drawing](DXF/Card.dxf) shows one 12 mm plywood card. The rebates open out at the lower end. The shallow cut is 2.3 mm deep and the deeper cut finishes at 4.75 mm from the original face. Two 3.2 mm through holes take the rivets. The DXF stops at the through holes. For each hole I’d counterbore both outer faces separately, Ø5.5 mm and 1 mm deep on the back of the plywood and the same on the exposed face of the aluminium hinge. That leaves room for both Ø5.2 mm rivet heads. The [hinge assembly](Riveted-Card.step) shows both faces and the aluminium section. The section, adhesive allowance and rivets are provisional. I need to check the actual profile, swing, side loading and pin retention before gluing the top down.

Two [end blocks](End-block-12mm.step) sit flush with the short ends. Each is 48 × 69.1 × 12 mm. The three exposed upper edges have a 6 mm roundover. The straight contact edge stays square. The end card rests about 11.3° from upright in the model. The deck has a 6 mm outside roundover and a 2 mm roundover around the opening. Stop both under the blocks, leaving the flat seats shown in the [whole lane](Cord-Domino.step).

## The plywood

I’ve drawn three sheets of 12 mm plywood. The deck is 36 mm high before adding the feet. All drawings are in millimetres. Keep the same short end at Y = 0. The width of the body runs from X = 0 to 120.

Both grooves run out into the waste at either side. The tube ends should sit flush with the finished sides. Check for burrs, glue in the bore and misalignment across the join.

Eight rubber feet sit in 16.4 mm diameter recesses, 2 mm deep on the underside of the bottom sheet. I’ve allowed for 15.9 × 4.75 mm feet. The drawings show the nominal sizes. Check the stock, cutter and glue line on scrap first.

[Top](DXF/Top.dxf) · [Middle](DXF/Middle.dxf) · [Cord grooves](DXF/Middle-Upper-6.2mm.dxf) · [Bottom](DXF/Bottom.dxf)
