# Domino board · R03 · Plain wooden discs

23 December 2026 · Prototype geometry in mm. R01 and R02 are unchanged.

[Compare overlap](Hinge.html) · [Interactive assembly](Review.html) · [Exploded hinge](Pivot.png) · [Five lanes](Domino.png) · [Single lane](Single_lane.png) · [Sections](Sections.png)

## Fit

Each card has two identical plain plywood discs. The rectangular slot makes the disc turn with the card. The outer edge rides directly in the split circular hole. The rail halves still meet at the pivot centre. No flange, axle or retaining groove is modelled.

A smooth round edge removes the rotating corner from the joint. An offset between the two half-holes can still narrow the opening. The nominal 0.5 radial gap is shared by cutting error, misalignment, finish and any eccentricity of the disc on the ear. It is not a guaranteed alignment tolerance.

| Dimension | R03 proposal |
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
| Five-lane / single-lane footprint | 960 × 600 / 960 × 132 |

### Why leave 2.5 between the shoulder and disc?

If a 10 thick disc starts at the card shoulder and the play is 2 on each side, the disc can project 4 into the lane. That leaves 6 inside a 10 thick rail, or 60% of the width. The same geometry leaves 8 in a 12 thick rail with a 12 thick disc. These numbers measure axial engagement. They do not predict bearing pressure or wear.

A second card can approach that projecting disc when the row lies nearly flat. In R03 the disc sits 2.5 out from the shoulder. With 1 of movement per card in opposite directions, there is still 0.5 between that disc and the next card body. This leaves 9.5 of the disc inside the rail at minimum, about 79%. Allowing more side travel would require another clearance check. The fit viewer compares sizes without changing the drawings.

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
| Single lane | [Cards](DXF/Trial_Cards_6mm.dxf) | 1 |
| Single lane | [20 discs](DXF/04_Discs_12mm_per_lane.dxf) | 1 |
| Five lanes | [Base](DXF/01_Base_12mm.dxf) | 1 |
| Five lanes | [Rails and end](DXF/02_Rails_12mm_x2.dxf) | 2 |
| Five lanes | [25 cards](DXF/03_Cards_6mm_x2.dxf) | 2 |
| Five lanes | [20 discs](DXF/04_Discs_12mm_per_lane.dxf) | 5 |

Fit the discs to the cards first. Assemble the lower rails, cards and caps, then slide on the two end stops before lowering the frame into the slotted base. Confirm a method of retaining the caps and frame before use.

## Checks and editable files

[Full assembly](Domino.step), [one lane](Single_lane.step) and [one disc](Disc.step) reopened as 173, 37 and 1 valid solids. Closed DXF sheet contours were compared with the solid areas. Checks included a centred 201-position sweep of the row in section, a sample of joint intersections and measurements of a neighbouring card and disc at opposing axial limits in both end poses. The viewer drives the angles geometrically. Actual propagation, load, deflection, glue fit and wear need physical checks.

The source folder contains Python 3.13 scripts. Install requirements.txt in an isolated environment. Run build.py, sections.py, pair.py, verify.py, render.py all and viewer.py from the source folder. The scripts rebuild into their own directory. Keep revision-specific dimensions in Hinge.html, drawing labels and layouts in sync when changing parameters. The 3D viewer embeds Three.js r160 with its MIT license.

