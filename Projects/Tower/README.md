# Tower

**R02 · Open-front ramp study · Ø80 mm stageball · Workshop tests pending**

![Seven alternating wooden ramps with a red stageball, side wings and braced back](Tower.png)

[Open the 3D viewer](Review.html) · [Design notes](Notes.html) · [Assembly drawing](DXF/00_Assembly.dxf) · [STEP model](Tower.step) · [Transfer test](DXF/08_Test_Ends.dxf) · [Parts list](Parts.csv)

Release one ball at the high end. At the other end the running slot opens into a drop. The ball lands on a ramp facing the other way. The final ramp has a closed end so the ball stays within reach.

## Open front

The clear span between the front posts is now **848 mm**, up from 500 mm in R01. Both 53 mm wide posts sit beyond the drop openings. Each removable Ø14 mm rod passes from a front post through both bearing blocks and into the back. The two rod axes moved 140 mm outwards at each end. The footprint, 920 mm deck, grid pitch, stops and centreline of the drop are unchanged.

The wider support spacing makes both rolling settings gentler. Test the longer span for deflection, the narrower posts for movement and the gentle setting for reliable starts. Use the R02 bearing blocks, decks, post holes and base mortises together. R01 parts have a different mounting pattern.

## Try the layout

In **Tower**, choose one or two modules and the number of ramps. Each module adds 728 mm. The assembled heights are 764 and 1,492 mm including the 36 mm base. The short frame holds up to three ramps and the tall frame up to seven. Changing the count restores the regular spacing and gentle slope.

Select a ramp, set its high row and choose a slope. Uncheck **Apply slope to every ramp** for independent settings. The viewer reports the left and right pin rows as seen from the open front. To make space, move the bottom ramp down first. Removing a ramp allows more positions. The viewer limits choices to keep at least seven grid intervals between neighbouring high pins.

**Transfer** isolates the selected outlet and its receiving ramp. **Ramp** shows the individual parts and their mounting pins. Drag **Position** to trace the path. **Play path** illustrates the sequence and pauses are available throughout. Level lanes require a push, so automatic playback is disabled when a level lane is in view. The path is geometric and the timing is illustrative.

## Three settings on one grid

The two pin axes are 880 mm apart horizontally. Row 1 is 50 mm above the floor. The 28 mm pitch continues through the joint between modules. There are 26 rows per module. Use rows 4–22 for the short frame or 4–48 for the tall frame as the starting end of a ramp.

| Setting | Downstream pin | Fall over 880 mm | Angle |
| --- | --- | --- | --- |
| Level | Same row | 0 mm | 0° |
| Gentle | One row down | 28 mm | 1.82° |
| Steep | Two rows down | 56 mm | 3.64° |

The round bore locates the high end. A 14.4 mm wide slot with 3.2 mm of centre travel at the low end accommodates the 1.78 mm change in distance between pins at maximum slope. The two bearing blocks at each end sit under the deck to keep the Ø14 mm hardwood axle below the ball.

Start with these row numbers, counted from the bottom. The modules meet between rows 26 and 27.

| Ramp from top | Left | Right | Destination |
| --- | --- | --- | --- |
| 1 | 48 | 47 | Right |
| 2 | 40 | 41 | Left |
| 3 | 34 | 33 | Right |
| 4 | 26 | 27 | Left |
| 5 | 20 | 19 | Right |
| 6 | 12 | 13 | Left |
| 7 | 6 | 5 | Catch |

## Test the handoff first

Each deck is 920 mm long, 160 mm across the ends and 116 mm across the waist. The two running edges are 60 mm apart. A rigid Ø80 mm sphere rests 26.46 mm above those edges at its centre and projects 13.54 mm below them. The 96 × 104 mm opening has rounded corners. It starts at X +324 as before and ends at X +420. The last 24 mm of the old opening behind the stop is now solid wood. Even as the ramp pivots, its opening stays at least 3.2 mm inside the front post in projection. The outlet stop sits 16 mm further in than the receiving stop. This leaves space for the ball to pass the top corner of the tilted receiving stop.

Use [the two short ends](DXF/08_Test_Ends.dxf) before cutting a frame. The test sheet includes the two ends, fences, stops, a pin gauge and both bearing profiles. Clamp the ends independently in a rigid jig, keeping their original end edges aligned as in **Transfer**. At the gentle setting, the target difference in ball centre heights at the transfer is about 173 mm. The corresponding drop at the steep setting is about 149 mm. The high pins of adjacent full ramps are 196 mm apart vertically in both cases.

1. Check the actual stageball diameter and compliance. Try the pin fit on finished stock. Check the round and slotted blocks for binding or excessive play.
2. Roll the ball slowly through the mouth. Inspect the lower stop, both side fences and the underside of the upper plate. Test the actual finish and edge treatment.
3. Next test two full ramps low to the ground. A short coupon cannot reproduce the arrival speed. Try both slopes and both directions with the real ball. Check for bounce, wedging, escape, pin movement and whether the ball starts back reliably.
4. Test wider spacing separately. Larger drops can increase rebound. Keep the final catch accessible from the open front. A higher release point may require assistance.

## Freestanding base and stability

The 990 × 860 mm plinth consists of two bonded sheets. The end panels flare to 808 mm at the floor. The back has an integral diagonal web. The end splice plates bridge the module joint. These are proposed measures against tipping and racking. **The tall assembly has no verified load rating.** Do not use the frame as a handhold or climbing support.

| Estimate | Value |
| --- | --- |
| Assumed density for all wood | 650 kg/m³ |
| Laminated base alone | 19.8 kg |
| Short frame, three ramps | About 35.3 kg |
| Tall frame, seven gentle ramps, no ball | About 51.1 kg |
| Calculated centre of mass above floor | 449 mm |
| Smaller front or rear lever arm | 420 mm |
| Static restoring moment about that edge | About 211 N·m |

For a horizontal force at 1.492 m, the ideal rigid-body balance is 211 N·m / 1.492 m ≈ 141 N. With only the top two ramps fitted it falls to about 118 N. These figures describe the onset of tipping on a flat, fully bearing base with no sliding. They are **not allowable push forces**. See [Engineering Statics on sliding and tipping](https://engineeringstatics.org/Chapter_09-slipping-vs--tipping.html).

The estimates use mesh volumes and nominal stock. The simplified meshes omit some small mating bores. Actual mass, contact area, joint stiffness and floor friction matter. A moving impact, someone pulling on a ramp or a lifted edge can change the result. Before use, weigh the assembly and validate sliding, tipping in both directions, deflection, pin retention, seam movement and repeated transfers in a controlled workshop setup with a restraint to arrest a fall. Check projecting pins, loose keepers, finger traps and the wide base edges before supervised play. Start with one module.

## Drawings and cut counts

Use [00 Assembly](DXF/00_Assembly.dxf) for reference only. The other DXFs are 1:1 in millimetres. Cut the indicated repetitions from measured 18 mm plywood. Each layout fits within 1,000 × 1,000 mm. The plinth leaves only 5 mm per side on a 1 m working width. Confirm cutter travel, leads and workholding. Profiles are nominal, with no toolpaths or cutter compensation. The **Drill** layer contains actual diameter circles. **Inside** and **Outside** contain closed polylines. Curves on these contours use short chords.

| Layout | Copies for seven ramps | Parts per layout |
| --- | --- | --- |
| [01 Plinth](DXF/01_Plinth_x2.dxf) | 2 | One base sheet |
| [02 Lower back](DXF/02_BackBase_x1.dxf) | 1 | Braced back with tongues |
| [03 Upper back](DXF/03_BackTop_x1.dxf) | 1 | Braced back |
| [04 Lower end](DXF/04_EndBase_x2.dxf) | 2 | One flared end |
| [05 Sides](DXF/05_Sides_x2.dxf) | 2 | Lower and upper front posts, one upper end and a splice plate |
| [06 Through ramps](DXF/06_Through_x2.dxf) | 2 | Three decks and their stops, fences and bearing blocks |
| [07 Catch](DXF/07_Catch_x1.dxf) | 1 | One closed deck and its fittings |

[Parts.csv](Parts.csv) gives counts and blanks. Turn the hardwood pins and collars separately. The STEP file includes the edge bores and pin cross-drilling. These secondary operations are not in the flat cut layouts.

## Assembly notes

1. **Base.** Square the four through-mortise corners by hand or relieve them in CAM. Dry-fit the 36 × 35 mm tongues in the 36.6 × 18.4 mm openings. Align both sheets and bond them flat. The ends of the tongues sit 1 mm above the floor.
2. **Frame.** Each module has a full back, two front posts and two end walls. Keep 168 mm clear front to back between the inner faces. Register the Ø8.2 holes on the end walls with the edges of the front and back sheets. Drill the mating holes on the 9 mm centreline with a jig, 20 mm deep. Keep these holes clear of the rod bores. Use Ø8 × 36 mm glued dowels and bond the joints square. The lower module seats into the plinth. Transfer the eight base holes to the flared bottom edges, drill 26 mm deep and use Ø8 × 60 mm dowels from below. Keep everything flush underneath.
3. **Stack.** Join empty modules first. Centre the two 184 × 316 mm plates over the outside seams. Use eight Ø16 × 66 pins per end, with collars inside. Use a Ø24 × 8 collar bored to fit and glued flush with the head of each pin. Cross-drill the opposite end 12 mm from the tip for a Ø5 × 36 hardwood keeper. The keeper runs horizontally across the pin. Check the keeper fit on scrap. Retention and joint play need physical verification.
4. **Ramps.** Work in local deck coordinates. X runs from −460 at the start to +460 at the outlet. Y is zero on the centreline. Set the rod axes at X ±440 and 36 mm below the running face. Centre the blocks at Y ±63. Each block extends 62 mm towards the middle and 18 mm towards the nearest tip, leaving 2 mm at the end of the deck. Check the fit with the rods before bonding. The round bores face the start and the two slots extend towards the outlet. Stop faces sit at X −424 and +408 on a through ramp, or −424 and +424 on the catch. Glue each pair of 104 mm fences against the inside of its stop at Y ±65, with the low ends pointing towards the middle. Use a square jig. The outlet stop bridges the hole, with its ends supported on the two lands. Verify this joint under impact.
5. **Load from above.** Install the catch first, then the remaining ramps from the bottom up, reversing each one. Support each ramp while inserting two Ø14 × 234 axles from the front. Glue Ø24 × 8 collars at the front ends. Cross-drill each axle 14 mm from the rear tip and insert its Ø5 × 36 keeper from the side. Check engagement through both posts and both bearing blocks. Have help supporting the assembly and ramps during installation. Allow overhead clearance.
6. **Adjust.** Remove the ball, support the deck, release the rear keeper and withdraw the low axle. Pivot to the chosen row, replace the axle and secure it. To change both rows support the entire deck. To remove ramps, unload from the top. Remove the ramps before separating the modules.

## Checks and source

The reference assembly uses seven gentle ramps. The check covers the sweep of the opening past the posts, the bearing footprints and the separation between the edge bores and the rod holes. The CAD checks reopen 229 STEP solids, compare their bounds to the viewer, audit the DXFs and check the slot travel. A sampled Ø80 mm sphere clears the two-ramp geometry on the specified centreline through all nine adjacent slope combinations at seven grid intervals. The vertical test path is 367 mm from the middle. The ball can follow a different path in actual play. The viewer represents a proposed route, not a dynamics simulation.

Rebuild from the project directory with Python 3.13 and the packages in [source/requirements.txt](source/requirements.txt). The commands regenerate the review files in place.

```powershell
python source/build.py
python source/drawings.py
python source/step.py
python source/verify.py
python source/viewer.py
python source/render.py
```

CNC design by Marc Bielert. The running gap and lane concept draw on Tracks and the Juggleboard, originally conceived by Craig Quat ([Quatprops](https://www.quatprops.net/)). The split frame draws on Newton. Shared under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
