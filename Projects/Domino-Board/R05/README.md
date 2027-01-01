# Domino Board · R05 · Magnetic lane

**Original idea** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

I’d like to roll a ball with one hand and tip a row of cards with the other. The ten cards now sit on a removable frame the same length and width as one [Track](../../Magnets-Tracks/README.md). Push the end card to send the wave across the table. The other player can send it back.

[Play the wave](Review.html) · [Design notes](Notes.html) · [Complete STEP](Domino_R05.step) · [Base STEP](Magnetic_base.step)

![Ten hinged cards on the magnetic Domino lane](Domino_R05.png)

## One lane at a time

One lane measures **120 × 960 mm**. Five side by side take up 600 mm. In **Layout**, try five magnetic lanes or put a Track alongside one lane. Tap a card or press **Play** to move the centre row. The slider follows the shape of the cards. I still need to check how hard to push the first card in wood.

In **Inspect**, open **Layers** at the top left. Switch off **Casing** to see where the frame fits into the deck. Switch off **Top** to see the magnets. Turn the lane over or [watch the sliders lock](Review.html#keys) to see how the rails and end panels attach. Switch **Bottom** back on to see the finger slots.

[Render](Review.html#render) puts the lane back together. Try a matte colour for the board and another for the cards. When you return to **Inspect**, the layers are as you left them.

## R05 cutting files

[Single sheet DXF](DXF/R05_Single_Sheet_12mm.dxf) · [Layout preview](R05_Single_Sheet.svg) · [Foot recesses on the reverse](DXF/R05_Underside_Feet_2mm.dxf)

All 41 plywood parts fit on one **1,000 × 950 × 12 mm** blank. The nearest outlines are 7 mm apart. Allow extra stock for your hold-downs if needed. The layout shows finished contours in millimetres. Set tool offsets in CAM for the 3.175 mm cutter.

1. Cut all the inner shapes through the sheet, including the six mortises in the bottom strip. Cut the outer profiles last.
2. Turn the bottom strip over. Use the separate foot drawing for the eight recesses on the other face. Register it to the dowel holes. The separate drawing runs lengthwise along Y. The strip in the full sheet runs along X.
3. Finish the sliders to 11.6 mm. Check the fit of a card axle in a disc before cutting the whole batch.

The individual drawings below are an alternative to the combined layout. Each layer is a single 120 × 960 mm sheet of 12 mm plywood with a 20 mm radius on the four corners. X runs across the short end and Y along the lane. The bottom sheet needs machining on both faces. Use the same dowel holes to register the flip.

| Drawing | Operation |
| --- | --- |
| [Bottom](DXF/R05_Bottom_12mm.dxf) | Cut four dowel holes, two finger slots and six mortises through the sheet, then cut the outline. |
| [Foot recesses](DXF/R05_Underside_Feet_2mm.dxf) | Pocket the eight 16.4 mm circles **2 mm deep** on the underside of the bottom sheet. |
| [Middle](DXF/R05_Middle_12mm.dxf) | Cut two slider guides, two centre mortises, four dowel holes, ten T-shaped magnet slots and the outline. The end mortises are part of the guides. |
| [Top](DXF/R05_Top_12mm.dxf) | Cut eight mortises, four dowel holes and the outline. This sheet closes the magnet slots. |
| [Casing](DXF/R05_Casing_12mm.dxf) | Cut two lower rails, two caps, two end panels and two T-shaped sliders from 12 mm plywood. Finish the sliders to 11.6 mm. |
| [Cards](DXF/R05_Cards_12mm.dxf) | Cut ten cards from 12 mm plywood. Each body is 70 mm wide with a 14 mm high ear on either side. |
| [Discs](DXF/R05_Discs_12mm.dxf) | Cut twenty Ø39 mm discs from 12 mm plywood. Each slot is 12.25 × 14.25 mm. |

The three layers add up to **36 mm**. Four 8 mm wooden dowels pass through 8.3 mm holes and finish flush. The holes are 65 mm from the nearest end and 27.5 mm from the side. The same eight 3M Bumpon SJ6115 feet as Tracks fit underneath. Each foot is 15.9 mm across and 4.75 mm high. With 2 mm in the recess, that leaves 2.75 mm below the wood.

## Lower casing and larger bearings

I wanted the cards to sit closer to the table. The 12 mm cards lean a little less at each end and have twice the mass of a 6 mm card cut to the same outline from the same material. The 60 mm side divides halfway up each 40 mm bearing hole. That leaves **10 mm of wood** above and below each bearing. Going much lower with this size of disc would thin the rail under it.

Each card has a 12 × 14 mm axle cut from the same sheet as the body. Fit a 12 mm thick disc on each end with its outer face flush with the tip of the axle. Leave **2.5 mm** between the shoulder of the card and the inner face of the disc. The disc turns with the card. Its radius is 19.5 mm, leaving 0.5 mm of radial play. The slot leaves just over 10 mm of wood around it, including the cutter reliefs.

The rails sit 72 mm apart on their inside faces. That allows 1 mm of travel each way for the 70 mm wide card. Even with two neighbouring cards shifted towards each other, the disc clears the other card by 0.5 mm in the model. The lower corner of the card stays at least 20.2 mm above the deck, allowing for the disc settling in the bearing. I still need to feel how much push the bigger discs take and check that the two halves of each bearing line up after assembly.

Use the R05 cards, discs, casing and base drawings together. The R04 pivot parts have different dimensions.

## Ginkgo joints

I wanted to be able to lift the frame without the middle of the cap bending away from the rail. Three leaves on each rail fit into the cap at **204, 480 and 756 mm** from the end of the lane. Each leaf has a 14 mm neck and curves out to 34 mm. It rises 19 mm above the seam, with a 48 mm radius across the crown. The socket allows 0.15 mm along the sides and crown. That leaves 10.85 mm of wood above the socket and about 11.7 mm to the nearest bearing.

[Slide the caps into place](Review.html#caps) from the outside with the cards seated. Cut the rails and caps from one face. The two lower rails face each other in the sheet layout so the leaves fit between the opposite cutouts.

Try the optional [test pair](DXF/R05_Ginkgo_Test_12mm.dxf) on a 224 × 102 mm piece of 12 mm scrap. It includes one joint and two discs. Check that the seam closes, the discs turn and the leaf catches when you lift the cap. Repeat with the planned finish. On the full frame, check that all three leaves fit at once. With both end panels fitted, pull sideways at the centre to see whether the cap can bow far enough to disengage.

## Two captive sliders

I want to take the frame off without having to collect loose fasteners. The sliders stay between the top and bottom sheets, even with the whole frame off. Each one moves **21 mm towards the nearest short end to lock** and back towards the centre to release.

The three tabs on each rail sit at 210, 480 and 750 mm along the lane, 18 mm in from the side. Each end panel has a single tab centred across the lane, 31 mm from that end. All eight tabs pass through the deck. The tabs are 60 × 12 mm and the deck mortises are 60.25 × 12.25 mm with corner reliefs for a 3.175 mm cutter.

- **Four outer rail tabs** have hooks that open towards the centre of the lane. The 98 mm wide head of each slider catches two hooks at once. The lower edge of each hook rises 0.6 mm over the first 14 mm. The head overlaps the hooks by 19 mm when locked.
- **Two end panel tabs** each have a 19.2 × 12.45 mm window. The 18 mm wide stem passes through it and reaches 4 mm beyond the tab.
- **Two centre tabs** keep the rails aligned. They project 22 mm and stop 2 mm above the bottom sheet.

The four hooked tabs and the two end tabs extend **36 mm** through all three layers. Their tips sit flush with the underside. Measure the stack before cutting the tabs and allow for the glue lines. Dry-fit the frame and check all six tips with a straightedge.

![Three layers of the magnetic base with the two T-shaped sliders above their guides](Magnetic_base.png)

## Fitting the casing

1. Measure the stock. For a 12 mm middle sheet, finish each 234 mm long slider to 11.6 mm. That leaves 0.4 mm of vertical play in the guide. Try the fit with the three layers clamped together. The 24 mm round finger hole should stay accessible through the 56 × 32 mm slot throughout the stroke.
2. Check the [magnet positions](#lining-up-the-magnets) and polarity. Fit the magnets and put both sliders in their guides with the stems pointing towards the short ends **before gluing the base closed**. Use the dowels to register the sheets. Keep paint, glue and squeeze-out clear of the moving parts. Check both sliders still move under clamping pressure.
3. Slide both towards the centre until they stop. Fit the discs to the card ears and check the [pivot fit](Hinge.html). Seat the ten cards in the lower rails. Lean the end cards towards the centre. Slide both caps in from the sides until the faces line up.
4. [Fit the end panels](Review.html#lock). Hold each panel **6 mm above** the bottom edges of the rails. Slide it over both rail ends, then lower it 6 mm until the bottom edges line up. The wood above each opening now sits behind a hook on the cap.
5. Keep the end panels seated as you lower all eight tabs into the deck. Support the casing and turn the lane over. [Push both sliders outwards](Review.html#keys) using the finger slots underneath. To take the frame off, slide both back towards the centre before lifting the casing. To take out the cards, lift the end panels 6 mm, slide them off, then slide the caps out sideways.

Each 12 mm end panel has two 12.25 × 37.25 mm openings for the rails. Their centres are 30 mm above the deck and 42 mm either side of the centreline. The narrowest margin around the openings is 10.4 mm after cutting the corner reliefs. The lower tongue starts 17.5 mm above the deck. It measures 12.5 mm up to the split and the upper tongue measures 18.5 mm at the neck. The notch in the cap is 12.25 mm wide and 6 mm deep. Both rail ends project 12 mm beyond the panel.

In the model, lifting either end panel by 1 mm brings its tab up against the slider before the panel can clear the cap hooks. There’s no detent. Try a complete joint in finished plywood before gluing the base. Check how much the panel moves when lifted, whether the slider binds and whether it works loose during play or transport.

The pivots are 30 mm above the deck and 92 mm apart. The 118 mm end panels leave 1 mm on either side. At 86 mm high they stop the cards 56 mm above the pivots. In the model the nearest corner of the end card clears the end by about 4.4 mm. Check the travel with two finished lanes touching end to end.

## Lining up the magnets

I’ve put the centres halfway up the middle sheet, **18 mm from the underside of the wood**. With the feet fitted that’s **20.75 mm above the table** before compression. The top of the base is 38.75 mm above the table.

Mark the Y = 0 end before assembly. Line it up with the E end of a Track. Looking down the lane from that end, use the same pole arrangement as Tracks.

| Edge | Centre positions in mm | Outward pole |
| --- | --- | --- |
| Left | 120, 360, 600, 840 from the marked end | North |
| Right | 120, 360, 600, 840 from the marked end | South |
| Marked end | 60 from the left | North |
| Far end | 60 from the left | South |

### Steel backing strips

I want the shoulders inside the middle layer to take the pull. There’s only 3 mm of plywood along the outer edge. Each magnet sits in front of a wider steel strip. The ends of the strip rest against the two shoulders of a T-shaped opening.

For one lane, cut ten 50 mm lengths of **10 × 3 mm S235 flat steel**. Use ten [20 × 10 × 10 mm N45 magnets](https://www.magnethandel.de/neodym-magnete-20-10-10-mm-n45) with the poles on the 20 × 10 mm faces. Check which 10 mm direction is magnetised before gluing. The 20 mm dimension runs along the edge.

1. Cut a sample in scrap first. Cut the T through the 12 mm middle sheet. The narrow part is 24 mm wide and starts 3 mm from the edge. The shoulders start 13.4 mm from the edge. The crossbar opening is 54 × 3.8 mm. The corners use R1.8 at the front and R1.65 at the back for a 3.175 mm cutter.
2. Deburr the steel. Centre each magnet on the broad face of a strip and bond them together with an adhesive suited to the steel and nickel coating. The model allows 0.2 mm for the bond. Dry-fit each assembly. Both ends of the strip should seat on wood with a nominal 0.2 mm left between the magnet and the thin wall. Measure actual parts and check the glue thickness.
3. Check polarity against a matching lane. Glue the assemblies in place, centred vertically, with 1 mm above and below and 0.8 mm behind a 3 mm strip. The extra room takes up small differences in steel thickness. Keep the guides clear of glue. Fit both sliders before sealing the magnets between the full top and bottom sheets.

The end slots reach 17.2 mm into the board. The slider stops sit 21 mm in, leaving **3.8 mm of wood** between each guide and the steel pocket. Check that web and the 3 mm outside wall on the sample before cutting a full lane. Test whether the strip stays seated after repeated pulls and impacts.

The R05 base has straight sides. Use the socket side of the magnetic Track against it. Four pairs line up along the long edge, two at a 480 mm offset and one end to end. The nominal distance between pole faces is 6.4 mm with either a Track or another Domino, before paint. I still need to test the pull, sideways slip, foot compression and magnet retention with the weight of the casing.

**Adult workshop trial only.** Keep loose magnets away from children. [Swallowed magnets can cause severe internal injuries](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Magnets). Test enclosed offcuts first. Stop if anything rattles or the wood or glue joint opens.

### Rebuild the magnetic lane

From `../source`, run `python magnetic.py` and `python verify.py magnetic`. These generate and check the R05 drawings, both STEP models and viewer data. Run `python render.py r05 complete magnetic` for the assembly and base images. Run `python viewer.py --r05` to rebuild both pages. The comparison uses the Magnets Tracks v2.0 model. A copy travels in the offline download.

## R04 · Previous removable frame

The earlier frame has its own drawings for the base, casing, cards and discs. [Open the five-lane model](Review.html#frame) to try the card movement.

23 December 2026 · Prototype geometry in mm. The R03 plain disc pivots and 960 × 600 footprint are unchanged. The trial base is now 960 × 144 to clear the border. R03 is available at Git commit `05d32fd`.

[Interactive assembly](Review.html#frame) · [Design notes](Notes.html) · [Through-tenon](Joint.png) · [Underside](Underside.png) · [Joint dimensions](Joints.png) · [Five lanes](Domino.png) · [Single lane](Single_lane.png)

Open Review.html offline. Select **Tenon** to remove the ring and inspect the notches, **Underside** to toggle the support border, or **Disassembly** to move through the release sequence. The exploded view illustrates the order. The rings must stretch to clear the lips in real life.

## R04 removable through-tenons

One ring surrounds each combined rail end. Both long rail halves pass through the same mortise. The split is 34 mm on the lower rail and 26 mm on the cap. This leaves 6 mm shoulders at both edges without moving the card axis. Each lower rail has three further tenons through the base. Each full-width end panel has three tenons through the base. The trial has one per end.

| Detail | R04 |
|---|---|
| Tenon width × thickness × length | 60 × 12 × 24 |
| Projection beyond 12 mm stock | 12 |
| Retaining profile | R2 semicircular notch on each edge, centred 16 from shoulder |
| Material after the notch | 6 to the tip, giving a 2 mm retaining lip |
| Nominal mortise | 60.25 × 12.25 with R1.5875 corner relief |
| Seated ring model | 3.5 cord around each tenon |
| Full board | 20 at the two ends, 30 under the rails, 6 under the end panels. Total 56 |
| Trial lane | 4 at the two ends, 6 under the rails, 2 under the end panels. Total 12 |

The retaining profile follows Marc’s `Newton_V01_Part_3_(12mm).dxf`. For example, a tenon runs from X70 to X94 with R2 notch centres at X86, Y170 and Y230. Part 2 uses 62 × 14 mortises. R04 retains the tighter 0.25 total fit allowance from the Domino board to limit play at the split bearings. Check it against actual plywood and finish. The R04 base and end panels must be cut as a matched set. The earlier end-panel tabs were only 40 wide.

The note in `Newton_Test_v2.dxf` describes approximately 43 mm diameter and 3.5 mm cord. It does not specify how diameter was measured. Try the actual Newton rings before ordering any. The rendered ring is a shaped reference. No rubber tension or clamping force has been verified. A centred 3.5 cord in this notch leaves 2.25 between the cord and panel face. Check for unwanted movement, especially between the cap and lower rail.

## First test

Cut [Test_Tenons_12mm.dxf](DXF/Test_Tenons_12mm.dxf) from the intended stock. The layout occupies a 266 × 112 area including margins. It provides a receiver, a solid base tenon and two halves of a rail-end tenon. Align the split halves along the straight edges with the notches facing out. Try both tenons side by side at the actual 20 mm pitch. Check fit, pull-out movement, ring installation and removal. The model leaves only 0.9 between the nearest loops. Check that the selected ring cannot roll off a lip under handling. This test precedes the full lane.

## Flat support and assembly

The proposed border stays with the base. Stand 12 mm plywood strips on their long edges for 18 mm height. Use two 924 long strips between two 598 end strips, or 142 end strips on the trial. The end strips start 6 in from each short edge. The outer long faces are 1 in from the long edges. Dry-fit and check all four strips on a flat surface before fixing them to the deck. Gluing these strips to the base is the proposed permanent step. Keep the rail and end-panel joints free of glue.

The lowest tenon ends are 12 below the deck, leaving 6 of nominal clearance above the table. The nearest seated ring clears the border by 2.45. Check these clearances under the actual board weight and test access with the border in place.

1. With the discs already fixed on the ears, load each lane and fit its cap. Slide the end panels onto the paired tenons and fit the end rings. Check that the split holes align.
2. Keep the frame together and lower all downward tenons into the deck. Support the board with access from below and fit the underside rings. Check seating, play and movement before setting it down.
3. To dismantle, remove the underside rings first. Lift the frame clear of the deck. Remove the end rings, slide off both ends, then lift the caps and take out the cards. Keep control of loose parts throughout.

[Master drawing](DXF/00_Master.dxf) · [Dimensioned joints](DXF/00_Joints.dxf) · [Side sections](DXF/00_Sections.dxf) · [Pivot fit](Hinge.html?r04) · [Exploded pivot](Pivot.png)

## Plain disc fit

Each card has two identical plain plywood discs. The rectangular slot makes the disc turn with the card. The outer edge rides directly in the split circular hole. The rail halves still meet at the pivot centre. No flange, axle or retaining groove is modelled.

A smooth round edge removes the rotating corner from the joint. An offset between the two half-holes can still narrow the opening. The nominal 0.5 radial gap is shared by cutting error, misalignment, finish and any eccentricity of the disc on the ear. It is not a guaranteed alignment tolerance.

| Dimension | R04 proposal |
|---|---|
| Rail / disc / card material thickness | 12 / 12 / 6 |
| Hole and disc diameters | 20 and 19 |
| Ear | 6 × 8 cross section, projecting 14.5 |
| Disc slot | 6.25 × 8.25 with corner reliefs for Ø3.175 cutter |
| Minimum material around slot | 4.30 at the corner relief |
| Card | 80 body width, 109 across tips, 154 overall height |
| Clear lane width | 82 giving 1 per side |
| Disc location | Outer face flush with ear tip, inner face 2.5 from shoulder |
| Axial overlap with rail | 10.5 centred, 9.5 minimum, 11.5 maximum |
| Protrusion beyond outer rail face | 1.5 centred, 0.5 to 2.5 at extremes |
| Minimum gap between discs in adjoining lanes | 3 |
| Clearance to nearby card body at opposed limits | 0.5 nominal |
| Pivot | 40 above deck and 150 below tip, 92 pitch |
| Five-lane / single-lane footprint | 960 × 600 / 960 × 144 |

### Why leave 2.5 between the shoulder and disc?

If a 10 thick disc starts at the card shoulder and the play is 2 on each side, the disc can project 4 into the lane. That leaves 6 inside a 10 thick rail, or 60% of the width. The same geometry leaves 8 in a 12 thick rail with a 12 thick disc. These numbers measure axial engagement. They do not predict bearing pressure or wear.

A second card can approach that projecting disc when the row lies nearly flat. In R04 the disc sits 2.5 out from the shoulder. With 1 of movement per card in opposite directions, there is still 0.5 between that disc and the next card body. This leaves 9.5 of the disc inside the rail at minimum, about 79%. Allowing more side travel would require another clearance check. The fit viewer compares sizes without changing the drawings.

## Start with a two-card bench check

- [Pair frame and four discs, 12 mm](DXF/Pair_Frame_and_Discs_12mm.dxf) and [two cards, 6 mm](DXF/Pair_Cards_6mm.dxf) reproduce the 92 pitch. Cut one layout of each. These are loose test strips for clamping. The upper strips are taller than the production caps.
- Measure finished thickness first. Dry-fit each disc with its outer face flush to the ear tip. The slot has 0.25 total allowance. It is a clearance fit and will not retain a loose disc by itself. For the trial, secure it to the ear with a suitable wood adhesive after checking the fit. Use a flat reference to keep the outer faces flush. Keep glue off the running edge and out of the rail. Check retention and concentricity before moving the cards.
- Set both inner rail faces 82 apart at the same height. Lower the card assemblies into the semicircles. Fit and clamp the upper strips with their edges aligned. Check the motion both ways, especially when almost flat. Push the two cards gently to opposite side limits, then reverse the offsets. Look for rubbing, rocking or binding. Repeat after reassembly.
- For a separate hole-size comparison, use [test rails](DXF/Test_Rails_12mm.dxf), [two test discs](DXF/Test_Discs_12mm.dxf) and [one test card](DXF/Test_Card_6mm.dxf). From the clipped end, the holes are Ø19.5, Ø20, Ø20.5. Use one matching station at a time.
- Try a full lane before committing to 100 discs. Check light push force, return travel, friction, wear, edge finish, moving gaps, retention and stability. The discs protrude slightly and need inspection during trials. Long-term fastening, safety and accessibility have not been established by the model.

## R04 drawings and quantities

[Master](DXF/00_Master.dxf) and [dimensioned sections](DXF/00_Sections.dxf) are 1:1 review drawings. Keep them out of CAM. The separate layouts contain finished outlines. Check tool compensation, part holding, stock and cutter access before machining. Plan the inner slots before freeing the small discs. The full base occupies the entire 600 stock width.

| Option | File | Copies |
|---|---|---:|
| Single lane | [Frame](DXF/Trial_Frame_12mm.dxf) | 1 |
| Single lane | [Border](DXF/Trial_Border_12mm.dxf) | 1 |
| Single lane | [Cards](DXF/Trial_Cards_6mm.dxf) | 1 |
| Single lane | [20 discs](DXF/04_Discs_12mm_per_lane.dxf) | 1 |
| Five lanes | [Base](DXF/01_Base_12mm.dxf) | 1 |
| Five lanes | [Rails and end](DXF/02_Rails_12mm_x2.dxf) | 2 |
| Five lanes | [Border](DXF/05_Border_12mm.dxf) | 1 |
| Five lanes | [25 cards](DXF/03_Cards_6mm_x2.dxf) | 2 |
| Five lanes | [20 discs](DXF/04_Discs_12mm_per_lane.dxf) | 5 |


## R04 checks and editable files

[Full assembly](Domino.step), [one lane](Single_lane.step) and [one disc](Disc.step) reopened as 233, 53 and 1 valid solids. Closed DXF sheet contours were compared with the solid areas. Checks included a centred 201-position sweep of the row in section, a sample of joint intersections and measurements of a neighbouring card and disc at opposing axial limits in both end poses. The viewer drives the angles geometrically. Actual propagation, load, deflection, glue fit and wear need physical checks.

The source folder contains Python 3.13 scripts. Install requirements.txt in an isolated environment. Run build.py, sections.py, joints.py, pair.py, verify.py, render.py r05 all and viewer.py --r05 from ../source. The CAD scripts rebuild in the source directory. The viewer builder writes Review.html and Notes.html to the R05 folder. For R04 run the step, fit, support and cards checks separately. Keep revision-specific dimensions in Hinge.html, drawing labels and layouts in sync when changing parameters. The 3D viewer embeds Three.js r160 with its MIT license.

## Earlier drawings

[Explore the original deck, plates and rail](../Originals/README.md) in a separate viewer.
