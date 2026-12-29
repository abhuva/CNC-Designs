# Juggleboard Compact v2.0

This is my CNC version of Craig Quat’s classic Juggleboard from Functional Juggling. You can experience juggling on your own or with someone else by rolling balls along the lanes, without having to throw or catch.

**Original idea and measurements** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

![Compact Juggleboard with five stageballs](Overview.png)

[Inspect](Review.html) · [Render](Review.html#render) · [Design notes](Notes.html) · [Top DXF](Curved/Top.dxf) · [Middle DXF](Curved/Middle.dxf) · [Bottom DXF](Curved/Bottom.dxf)

Tap a ball to roll it to the opposite pocket. Once it settles, tap it again to send it back. You can also focus the board and press **1–5**.

**Play** sends the balls off in turn and repeats the sequence in the other direction. **Stop** lets the balls finish their rolls. To see the original board, open the version menu beside **Home**.

In **Inspect**, tap the ball icon in the top left to show or hide layers. Try hiding the top sheet to see the magnets. In **Render**, choose a matte board colour and a set of ball colours. Turn the board over to see the ten rubber feet. The colours are approximate.

## A sixth lane

Put a magnetic v2.0 Track alongside either long edge of the board. Keep the E and the EigenArts signature at the same end. The next lane is still 120 mm from its neighbour, and the four pairs of magnets line up inside the plywood.

![A five-lane Juggleboard with one separate track on the right](Lanes-6.webp)

If you already have three tracks, you can use all three for eight lanes or take them to another table. [Compare the four layouts in the design notes](Notes.html#lanes). I still need to test the join in wood with matching feet fitted.

## Curved lanes · v2.0

I made the lanes narrower at each end to slow the ball down as it rolls into the pocket and speed it up on the way out. In practice, I’ve rarely found that makes much difference. The narrow opening does help keep the ball in the pocket.

In the original drawing each rail changes direction quite suddenly. In this draft the rail curves in gradually. I’ve rounded off the two thin points where it meets the pocket. The dashed line shows the original cut.

The 15 mm radius on each side widens the opening from 52 to about 56 mm in the Top sheet and from 36 to about 40 mm in the Bottom sheets. The ball still sits at the same depth in the model. I’d like to see how much of a push it takes to roll it out.

![Top sheet with the original straight taper overlaid on the rounded pocket entrance](Curved/Lane.svg)

All three drawings use cubic splines and circular arcs. Check that your CAM software reads them and that the outlines close before cutting.

### Top edges

I’ve rounded the edges where your hands meet the board. In the model the ball still sits just as deep in the pocket. It climbs about 17.6 mm on the way out. [Compare the two cross-sections](Notes.html#contact).

Use the outline and all five lane contours in [Top.dxf](Curved/Top.dxf) for a separate **6 mm radius roundover** on the upper face. Follow each rail right around both pockets. Leave the dowel holes, signature and lower edges square. The lower 6 mm of the top sheet stays straight. The 80 mm opening widens to 92 mm at the surface.

## Why three layers?

The ball sits deeper in a pocket than it does on the straight part of the lane. With two layers of 12 mm plywood and the board flat on a table, the ball touches the table before it can settle. I added a third layer underneath to give it room.

I chose 12 mm plywood because it was easy to get. Large sheets cost me a little less per square metre and I could cut them down to a size I could handle myself.

**Cut each profile once** from 12 mm plywood. Only the middle sheet has slots for magnets. The three sheets make a 600 × 960 × 36 mm board with five lanes on 120 mm centres.

| Position | Compact v2.0 | Slot width along the straight run |
| --- | --- | --- |
| Top | [Top](Curved/Top.dxf) | 80 mm |
| Middle | [Middle with 14 magnet slots](Curved/Middle.dxf) | 64 mm |
| Base | [Bottom](Curved/Bottom.dxf) | 64 mm |

Four 8 mm wooden dowels line up the sheets. Fit the magnets before gluing the stack together. In the viewer, use **Separate layers** to lift the magnets out of the middle sheet and see where they sit.

## Joining boards

I’d like to slide two boards together on a table and feel them click into place. You can put them side by side or end to end. Keep the logos facing the same way. Each lane still ends in its own pocket.

![Cross-section through two adjoining boards, with the south and north poles facing each other through 6 mm of plywood](Curved/Joint.svg)

The four magnets along each long edge are 240 mm apart, just as on Tracks. There’s 120 mm from the last magnet to the end of the board, so the spacing stays the same across a joint. Slide one board forward by half its length (480 mm) and two pairs still line up.

Each board takes 14 [N42 neodymium blocks](https://www.supermagnete.de/eng/data_sheet_Q-20-10-05-N.pdf), four along each long edge and three at each short end. Each block is 20 mm along the edge, 10 mm tall and magnetised through its 5 mm thickness.

Stand at the engraved end with the logo facing you. Check the outward poles on all four edges before gluing.

| Edge | Slot centres | Pole facing out |
| --- | --- | --- |
| Left | 120, 360, 600 and 840 mm from the engraved end | North |
| Right | 120, 360, 600 and 840 mm from the engraved end | South |
| Engraved end | 100, 300 and 500 mm from the left | North |
| Far end | 100, 300 and 500 mm from the left | South |

### Workshop trial

1. Cut a test slot in scrap from the same sheet first. The through slots are 24 × 5.4 mm with 1.8 mm corner radii for a 3.175 mm cutter. The straight sides are 20.4 mm long. Leave 3 mm of wood at the finished edge.
2. Seat each block against the outside wall of its slot, centred along the slot and halfway up the sheet. Allow for the actual plywood thickness. At 12 mm there’s 1 mm above and below the magnet. Secure it with an adhesive suitable for nickel and wood, fill the remaining space and keep the glue faces flat. The uncut top and base cover the slots.
3. Test two enclosed samples with the intended finish, then try the full boards side by side and end to end. Check the pull across each join, sliding along it and how easily you can separate the boards from one corner. Repeat the test and inspect the thin outer walls and glue lines for damage.

**Adult workshop trial only.** Keep loose magnets away from children. [Swallowing magnets can cause severe internal injuries](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Magnets). Stop using a board if anything rattles, an edge cracks or a seam opens. I still need to test the joint and magnet retention in wood.

## Maker’s mark

I’ve centred the [EigenArts signature](Stamp.png) along one short edge. The E and A reach into the gaps on either side of the middle pocket. In the model the lettering is about 177 mm wide, 51 mm high and cut 3 mm into the top sheet. The signature on top is only in the model. The fine strokes still need a trial cut.

## Underneath the board

![Ten empty foot recesses and the magnetic v2.0 engraving on the underside](Underside.png)

I want the board to stay put when you roll the balls. I’ve made room for ten self-adhesive feet. Once the magnets are hidden inside the board, you can still tell which version you have by turning it over.

Cut the Bottom **underside up**. Keep the end with the logo at Y = 0. Drill the dowel holes and make both shallow cuts in the same setup. Use the Bottom drawing’s origin at full scale without mirroring.

- [Foot recesses](Curved/Underside-Feet-2mm.dxf). Pocket the ten circles to **2 mm deep**, each 16.4 mm across. The four centres along each long edge sit 14 mm in, at 40, 333⅓, 626⅔ and 920 mm from the logo end. The two extra centres sit halfway across the board, 24 mm from each end.
- [magnetic v2.0](Curved/Underside-magnetic-v2.0-2mm.dxf). Engrave the lettering **2 mm deep** on the outer rail. Keep the centres of the letters and numbers intact. Use this mark only on boards with magnets.

The [3M Bumpon SJ6115 feet](https://www.3mdeutschland.de/3M/de_DE/p/d/v000057481/) are 15.9 mm across and 4.75 mm high. They would project 2.75 mm before compression. Try one on a finished offcut first. Check the fit and adhesion, then check for rocking with all ten fitted. Try joining two boards both level and with one shifted half a length.

## Ball clearance

The middle and bottom sheets follow the same curve all the way into each pocket. Both openings are 64 mm wide on the straight and 70 mm across in the pocket. The ball sits lower on the straight and closer to the top rails. I’d like to see if that makes it easier to guide a ball that’s pushed a little sideways.

With the board flat on the table before fitting the feet, a rigid 80 mm ball clears the table by **8 mm on the straight** and **3.36 mm in the pocket**. Check how easily a real ball rolls out after sanding and painting.

## Drawing history

I published Compact v1.0 on 12 January 2021. It had two layers and straight tapers. For v2.0 I’ve added a third layer, curved the rails and rounded the pocket entrances. I still need to test this version in wood.
