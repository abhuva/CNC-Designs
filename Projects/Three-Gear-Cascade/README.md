# Three-Gear Cascade · R04

**Three travelling gears · right-hand crank · 620 × 266 × 97 mm · unbuilt**

![Three travelling gears and a longer handle on a rectangular tabletop case](Three-Gear-Cascade.png)

[Inspect](Review.html) · [Design notes](Notes.html) · [STEP](Three-Gear-Cascade.step) · [Setup sheet](Setup.svg) · [Parts](Parts.csv) · [DXF sheets](DXF/)

Three-Gear Cascade is a hand-cranked juggling toy. Three coloured gears take turns crossing the middle, tracing the pattern of a three-ball cascade. It’s a little mechanical curiosity for jugglers and for kids who like figuring out how things work.

The interesting bit is the handoff. How does a gear leave one wheel and find the other? Switch to **Guide** in the viewer to see the three pins underneath each gear travel through the grooves.

R04 returns to three colours. The 438 × 266 mm play window and pin paths come from R03. A straight side panel replaces the round extension and its insert. The 620 mm back, frame and deck run the length of the box. Use this revision’s drawings together.

**Adult workshop trial only.** Check all pins, handle components, magnets and pinch points before use. Keep this unbuilt design and any prototype away from children.

## Crank position and effort

The 56-tooth input gear replaces R03’s 70-tooth gear. Pitch diameter drops from 280 to 224 mm. The distance between the crank and grip centres increases from 45 to 60 mm. Turn clockwise. One crank revolution gives 1.4 revolutions at the right shaft. Five turns bring all three travellers back to their starting positions.

For the same resisting torque at the right shaft, the ideal tangential hand force is 60% of R03’s, from (1.4 / 60) ÷ (1.75 / 45). Measure effort and comfortable reach with the actual bearings and finished parts. The longer throw means the hand now traces a 120 mm circle.

Select **Closest pass** in the viewer. The crank axis is 53 mm to the right of the acrylic edge. When the handle points left, its rounded end reaches 22 mm over the lid and about 8.24 mm over the toothed opening. The grip centre remains 6.76 mm outside that opening. The 90 mm reference circle around the grip overlaps the opening by about 38 mm. Actual visibility depends on the player's hand and viewing angle.

## Lower drive

Work in millimetres. Look down through the lid with the crank to the right. Origin is the midpoint between the two sun shafts, +X right, +Y away from the player. The STEP shows a moment in play. **Start over** in the viewer and the full-size SVG show the indexing position.

1. Cut the Back and Deck from 9 mm plywood. Keep the Back flat. Machine the **Pocket4mm** layer from the top of the Deck only. Cut 4 mm deep, preserving all islands and 5 mm of backing. The grooves are nominally 3.52 mm wide away from junctions. Verify cutter reach, radii, runout and remaining webs on scrap before routing. Finish the tracks without closing up the clearances.
2. Locate the Back and Deck using three Ø12 shafts through the Ø12.4 bores at X = −80, +80 and +272, all at Y = 0. Dry-fit the 12 mm DriveFrame and three 9 mm gears. Allow one 1 mm acetal thrust washer on either side of each gear. The remaining 1 mm is total axial play. The cavity spans Z = 9 to 21. Check that the gears spin freely.
3. At the datum, point the handle right. A tooth on the left timing wheel faces a gap on the right wheel. A tooth on the large input wheel faces the right wheel's opposite gap. Secure the three gears to their shafts in that phase. Keep glue clear of the bearings and washers. Bond the sandwich only after checking both meshes by hand.
4. The CrankAxle and DriveTip are two sections of **one 63 mm shaft**. Make the first 51 mm round, Ø12. Plane a flat 4 mm from the axis on the final 12 mm with the flat facing the grip. Bond the 18 mm SideCap to the deck with its straight edge 1 mm from the acrylic. The Ø14 clearance bore lines up with the crank axle. Seat the crank on the shaft shoulder with 3 mm nominal clearance above both the lid and the side panel. Check the lowest point of the arm with axial play taken up toward the deck. Fit the Ø10 × 46 peg through the 12 mm arm into the Ø28 × 34 grip. Check the D socket on scrap and verify the assembled handle stays seated.

## Play surface and loading

1. Align the 7 mm Race and 6 mm RaceFace tooth for tooth. The small central reliefs are intentional. The four keeper recesses face up. Fit both 20-tooth sun gears 0.5 mm above the deck, with a tooth gap facing right at the datum. The 12 mm gears run in a 13 mm chamber. Verify the lid clears the shaft ends.
2. Use the same face up for all three travellers. Bond three Ø3 × 15 mm dowels into each, flush on top and projecting 3 mm below. When a traveller rests on the deck there is 1 mm to the pocket floor. Ease the ends, check squareness and remove any squeeze-out. In the zero orientation, one tooth points right and the pins are at (−25, 17), (14, −7) and (−11, 24) relative to the centre.
3. [Print the SVG](Setup.svg) at actual size, using tiled sheets if necessary. Check the 100 mm scale and 160 mm shaft spacing. The drawing shows the starting pose from above. Load in the order below to match the viewer. Angles are anticlockwise from the zero orientation. Return the shafts to the same datum when adding travellers.

| Order | Colour | X (mm) | Y (mm) | Angle |
|---|---|---:|---:|---:|
| 1 | Teal | 0 | 0 | 0° |
| 2 | Amber | −127.02 | 64.72 | 18° |
| 3 | Mint | 127.02 | −64.72 | 18° |

## Magnetic closure

Each keeper sits in an Ø11.4 mm seat in the last 6 mm of wood. The wood behind it closes the bore. Bond an Ø10 × 4 mm magnet to the bottom, pot it under 0.5 mm of resin and leave a 1.5 mm recess for the mating Ø10 × 1.5 mm mild steel disc bonded to the inside of the acrylic. Use a transfer template and a compatible adhesive tested on scrap. The STEP shows the magnets and steel discs. It omits adhesive, resin fill and finishing allowances. The recesses locate the lid laterally.

Point the handle to the right before lifting the lid. In this position the arm clears the edge by 38 mm. Lift straight up without removing the crank. The four lid magnets are the only magnets in this design.

## Checks and bench sequence

The two 20-tooth suns and three 20-tooth travellers run against 60-tooth internal arcs, all module 4. One orbit turns a traveller 540°. The guide holds its heading through the crossing. The motion is calculated from the gear ratios and fitted to the grooves.

All three traveller pairs were checked over 140,000 crank positions. At the closest approach the centres are 141.383 mm apart. Their outside circles are Ø87.6 mm. Allowing for motion between samples leaves over 53.76 mm of nominal clearance. Separate checks cover both rear meshes, 2,801 front gear poses, 7,201 pin poses, and the direct wrong exit on each side.

This is a geometry check. Turn the crank over the fully seated lid and check for rubbing or lift at the seam. Test one pinned gear on the dry deck, then close the lid and crank slowly. Stop, let go and restart at both approaches to the centre. Inspect for pin snags, rising gears, binding teeth and excessive hand force. Only add the next gear after a complete circuit works reliably. Test again after finishing the wood. The viewer cannot establish whether the guides steer reliably under load.

## Cutting and checks

Use [Parts.csv](Parts.csv) to match each stock thickness to its drawing. Each DXF includes the full quantity for one build and fits within 1 m square. Import at 1:1 in millimetres. Cut **Drill** circles and **Inside** contours before **Outside** profiles. Ignore **Note** text for cutting. Apply cutter compensation and hold-down allowances in CAM. Use the actual measured stock. Check internal radii, tool reach and fit on scrap. The involute profiles are chord approximations. Simulate the tooth roots with the intended cutter and relieve any uncut corners before attempting the complete drive.

The source checks reopen the DXFs and check the nominal component meshes. They cannot establish comfortable operating force, retention or durability. Stop at any binding. Check protection against pinch points and detached parts before considering use with other people.

## Rebuild and credits

Use Python 3.13 and the [pinned packages](source/requirements.txt). Run from the project directory in the checkout or the complete extracted ZIP. The ZIP includes the shared tools in source. In the repository they live in Tools/Automata and Tools/Rendering.

```sh
python source/model.py
python source/model.py --check
python source/model.py --step
python source/setup_sheet.py
python source/viewer.py
python source/render.py
```

[Model and motion checks](source/model.py) · [Viewer](source/viewer.py) · [Render](source/render.py)

Mechanism reference by S.CRAFT, [Juggling Gear](https://www.youtube.com/watch?v=09qdMTLUc8Y). S.CRAFT describes a magnetic selector and falling wheels. The guided tabletop transfer, hand drive and dimensions here are CNC Designs proposals. No original video frames or CAD are distributed.

CNC Designs · Marc Bielert (abhuva) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The Three.js licence is embedded in the viewer and included in the download.
