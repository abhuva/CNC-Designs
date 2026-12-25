# Domino board · R04 · Removable frame

**Original idea** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

23 December 2026 · Prototype geometry in mm. The R03 plain disc pivots and 960 × 600 footprint are unchanged. The trial base is now 960 × 144 to clear the border. R03 is available at Git commit `05d32fd`.

[Interactive assembly](Review.html) · [Design notes](Notes.html) · [Through-tenon](Joint.png) · [Underside](Underside.png) · [Joint dimensions](Joints.png) · [Five lanes](Domino.png) · [Single lane](Single_lane.png)

Open Review.html offline. Select **Tenon** to remove the ring and inspect the notches, **Underside** to toggle the support border, or **Disassembly** to move through the release sequence. The exploded view illustrates the order. The rings must stretch to clear the lips in real life.

## Removable through-tenons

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

[Master drawing](DXF/00_Master.dxf) · [Dimensioned joints](DXF/00_Joints.dxf) · [Side sections](DXF/00_Sections.dxf) · [Pivot fit](Hinge.html) · [Exploded pivot](Pivot.png)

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

## Drawings and quantities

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


## Checks and editable files

[Full assembly](Domino.step), [one lane](Single_lane.step) and [one disc](Disc.step) reopened as 233, 53 and 1 valid solids. Closed DXF sheet contours were compared with the solid areas. Checks included a centred 201-position sweep of the row in section, a sample of joint intersections and measurements of a neighbouring card and disc at opposing axial limits in both end poses. The viewer drives the angles geometrically. Actual propagation, load, deflection, glue fit and wear need physical checks.

The source folder contains Python 3.13 scripts. Install requirements.txt in an isolated environment. Run build.py, sections.py, joints.py, pair.py, verify.py, render.py all and viewer.py from the source folder. The CAD scripts rebuild in the source directory. The viewer builder writes Review.html and Notes.html to the project root. The verification script accepts step, fit, support and cards as separate checks. Keep revision-specific dimensions in Hinge.html, drawing labels and layouts in sync when changing parameters. The 3D viewer embeds Three.js r160 with its MIT license.

## Earlier drawings

[Explore the original deck, plates and rail](Originals/README.md) in a separate viewer.
