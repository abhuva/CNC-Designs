# Tracks · Modular v2.0

Roll a ball along one track and let someone sitting opposite you roll it back. With a second track beside it, try sending a ball with each hand. You can move the tracks further apart or bring them together again.

Tracks is my single-lane version of [Craig Quat’s](https://www.quatprops.net/) Juggleboard from Functional Juggling. It lets you experience juggling without throwing or catching.

![One track with an 80 mm ball in the pocket beside the E](Overview.png)

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes](Notes.html) · [Three tracks together](Joined.png)

## One track

My 2021 design used wooden bars to join three or five tracks. This time I wanted to be able to add one track at a time. Each track has its own base and magnets inside all four edges.

One track measures **120 × 960 × 36 mm**. The old tracks were 118 mm wide with a 2 mm gap. I’ve kept the lanes 120 mm apart and used the extra 2 mm so the edges can touch.

In the viewer, tap the ball or press **1** with the track in focus. **Play** rolls it back and forth. Choose three or five tracks to see the same part repeated and send the balls off in turn.

In **Inspect**, tap the ball icon in the top left to show or hide layers. Try hiding the top sheet to see the magnets. Choose a layout, then switch to **Render** to try a matte board colour and a set of ball colours. A single track uses the centre ball from the set. Turn the track over to see the signature and eight rubber feet. The colours are approximate.

## Adding a Juggleboard

Start with one track and add two more when you want to play across three lanes. If you add a five-lane Juggleboard later, the same three tracks give you eight lanes. You can also leave one beside the board and take the other two to another table.

![A five-lane Juggleboard with three separate tracks on the right](Lanes-8.webp)

On the magnetic v2.0 models, line up the long edges with the E and the EigenArts signature at the same end. All four magnet pairs line up and the lane centres stay 120 mm apart. [Compare the four layouts in the design notes](Notes.html#lanes). I still need to try the join in wood with matching feet fitted.

## Three sheets of plywood

The ball rests deeper in a pocket. On a table, two sheets of 12 mm plywood leave too little room underneath. With the third sheet, a rigid 80 mm ball clears the table by about 3.4 mm in the pocket and 8 mm on the straight, before fitting the feet.

For a magnetic track, cut one of each sheet. Four 8 mm wooden dowels line up the layers while the glue sets. They can stay in the track, flush with the outside faces.

| Drawing | Stock | Operation |
| --- | --- | --- |
| [Top](Curved/Top.dxf) | 12 mm | Cut the 80 mm lane and dowel holes |
| [Middle](Curved/Middle.dxf) | 12 mm | Cut the 64 mm lane, dowel holes and 10 magnet slots |
| [Bottom](Curved/Bottom.dxf) | 12 mm | Cut the 64 mm lane and dowel holes |
| [E engraving](Curved/E-engrave-3mm.dxf) | On the Top | Recess 3 mm from the upper face |

The rails curve in towards the pockets. I’ve rounded the two points at each entrance with a 15 mm radius, just as on the Compact Juggleboard. Check that the splines and arcs form closed contours in your CAM software. Try rolling an actual ball out of the pocket after sanding.

I’ve moved each rail out by 2 mm on both the middle and bottom sheets. The edges line up all the way into the pockets. The ball sits lower on the straight and needs about 10% more turns to cover the same distance if it rolls without slipping. The Top carries the ball briefly at the narrow entrance to each pocket.

![The original taper shown as a dashed line beside the curved rail](Curved/Lane.svg)

### Top edges

I’ve rounded the edges where your hands meet the track. Use the outline and lane contour in [Top.dxf](Curved/Top.dxf) for a separate **6 mm radius roundover** on the upper face. Follow the rails right around both pockets. Leave the dowel holes, E and lower edges square.

The lower 6 mm of the top sheet stays straight. The 80 mm opening widens to 92 mm at the surface. In the model the ball sits just as deep in the pocket and climbs about 17.6 mm on the way out. [Compare the two cross-sections](Notes.html#contact).

## Joining tracks

![Three identical tracks together with the E marks at the same end](Joined.png)

Keep the E marks facing the same way. You can join long edges side by side or put the tracks end to end. Each ball still comes to rest in its own pocket.

Put two tracks end to end and make a second row alongside them. Slide one row forward by half a track (480 mm). The end of one track now sits beside the middle of another. Choose **Half-track offset** in the viewer to see this arrangement.

The magnets along each long edge are 240 mm apart. The first and last sit 120 mm from the ends, so the spacing stays the same across a joint. With a half-track offset, six pairs line up along the shared edge of the two rows. Each short end still has one magnet in the middle.

Each magnetic track takes ten [N42 neodymium blocks](https://www.supermagnete.de/eng/data_sheet_Q-20-10-05-N.pdf). Each one is 20 mm along the edge, 10 mm tall and magnetised through the 5 mm thickness. Check the poles before gluing. Stand at the E looking along the track.

| Edge | Slot centres | Pole facing out |
| --- | --- | --- |
| Left | 120, 360, 600 and 840 mm from the E | North |
| Right | 120, 360, 600 and 840 mm from the E | South |
| End with the E | 60 mm from the left | North |
| Opposite end | 60 mm from the left | South |

### Workshop trial

1. Try a short end in scrap first. The 24 × 5.4 mm through slots have 1.8 mm corner radii for a 3.175 mm cutter. There’s 3 mm of plywood between each slot and the outside edge. Check for voids and splitting.
2. Seat each magnet against the outer wall, centred along the slot and halfway up the sheet. Allow for the measured plywood thickness. Secure the blocks with adhesive suitable for nickel and wood, fill the remaining space and keep the glue faces flat. Glue on the top and base to close the slots.
3. Test two enclosed samples with the intended finish, then two complete tracks. The model leaves 6 mm between facing magnets. Check the pull, sideways slip and repeated separation on both long and short edges. Inspect the wood and glue lines after each trial.

**Adult workshop trial only.** Keep loose magnets away from children. [Swallowed magnets can cause severe internal injuries](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Magnets). Stop using a track if an edge cracks, a seam opens or anything rattles. I still need to test the fit, pull and magnet retention in wood.

## The E

![The EigenArts E between the two dowels at one end](Stamp.png)

I put the E at one end so I can tell which way round the track goes. The mark is 26 mm tall, leaving about 1 mm of flat wood between the tips and the rounded edges. Import the engraving drawing at the same origin and scale as the Top. Keep it as a separate shallow operation. The fine tips need a trial cut.

## Underneath the track

![The two inner pairs of foot recesses flank the EigenArts and Magnets V2.0 engravings](Underside.png)

The magnets disappear inside the track when I glue it together. I want you to be able to tell which version you have just by turning it over.

The [EigenArts signature](Curved/Underside-EigenArts-2mm.dxf) and [Magnets V2.0](Curved/Underside-Magnets-V2.0-2mm.dxf) are separate engravings. Each sits halfway along a 28 mm rail. The signature is 21 mm tall, leaving 3.5 mm on each side. Both engravings are 2 mm deep, leaving 10 mm of the bottom sheet beneath the cuts.

Cut the Bottom **underside up**. The outline and dowel holes are symmetrical, so you can drill the holes and cut all three underside drawings in one setup. Use the Bottom drawing’s origin, with the E end at Y = 0. Import at full scale without mirroring. Keep the centres of the letters and numbers intact. Try the fine strokes on scrap first.

**For a track without magnets**, cut one Top and two copies of the Bottom. Use one copy as the middle sheet. Cut the foot recesses and signature on the underside only and leave off the “Magnets V2.0” engraving.

### Grip on the table

I want the track to stay put when you roll the ball. There’s room for four self-adhesive feet along each rail, with the lettering between the two inner ones.

Pocket all eight circles in the [feet drawing](Curved/Underside-Feet-2mm.dxf) to **2 mm deep** on the outer face of the Bottom only. Each recess is 16.4 mm across. The centres are 14 mm in from either long edge, at 40, 333⅓, 626⅔ and 920 mm from the E end.

I’ve allowed for eight [3M Bumpon SJ6115 feet](https://www.3mdeutschland.de/3M/de_DE/p/d/v000057481/). At 15.9 mm across and 4.75 mm high, they would stand 2.75 mm proud before compression. Switch to **Inspect** to see the empty recesses.

Try a recess on a finished offcut first. Check that the foot sits flat and stays attached when pushed sideways. With all eight fitted, check for rocking and see whether two tracks line up end to end. Then put a second pair alongside them and check whether the ends stay aligned as you play.

Original idea and measurements by Craig Quat. CNC design by Marc Bielert · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
