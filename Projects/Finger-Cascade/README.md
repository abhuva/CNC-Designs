# Finger Cascade

**R01 · Three-ball rhythm trainer · Workshop prototype**

![An inclined wooden tablet with two coloured piano keys, two loops and a shared crossing](Finger-Cascade.png)

[Play in 3D](Review.html) · [Design notes](Notes.html) · [Assembly drawing](DXF/00_Assembly.dxf) · [STEP assembly](Finger-Cascade.step) · [Parts list](Parts.csv)

Start with two balls on the left and one on the right. Tap the left key, then the right. A ball travels up the outside lane, rounds the top and cuts diagonally to the other hand. Keep alternating. There is deliberately no bridge. Two balls can meet at the crossing.

**Pause and recover.** Let the balls settle. With three balls at one end, tap that side once and wait for the other pocket to fill. Restart on the side holding two. A jam or a ball stranded in the middle needs a manual reset with the keys immobilised.

## Try it in the viewer

- Tap the blue and amber pads, or use **F** and **J**. Use **Play demo** to see a steady sequence.
- **Strike together** shows a timing failure. The viewer pauses at contact. **Reset 2 + 1** restores the starting arrangement. **Try 3 + 0** sets up a recovery.
- **Key & catch** removes the near cheek and part of the track. Drag the stroke slider to see the tip enter the pocket and the second ball shift up the queue.
- **Layers** separates the removable guides, shield, fasteners and base.

The viewer follows sampled paths at an illustrative speed. It detects meetings at the crossing. It does not simulate rebounds, weak strikes, friction, real spring forces or all possible jams. The physical key gives the player control over launch speed.

## Shape and feel

| Feature | R01 |
| --- | --- |
| Deck | 350 × 280 mm, tilted 5° on tapered skids |
| Balls | Three matching Ø16 mm polished steel balls |
| Lane | Nominally 19 mm wide with 18 mm walls |
| Turn | 47 mm centreline radius, blending into a curved return |
| Crossing | Both paths share the same uninterrupted deck |
| Keys | 38 × 22 mm pads, centres 264 mm apart, 16 mm behind the front edge |
| Stroke | About 11.1 mm down at pad centre for 22° of rotation |
| Pocket | Ø16 ball spanning a 10 mm slot with an 8 mm striker |
| Cover | 3 mm clear polycarbonate with 2 mm nominal clearance over the balls |

The 12 mm deck provides a continuous rolling surface. Four removable 18 mm guide pieces form the two curves and the return funnels. This leaves the crossing free of ridges and makes it possible to revise the pocket separately. The moulded shape of a banked groove can be explored later if the flat turns lose too much speed.

## How the key and catch work

A single wooden L-shaped lever turns around a transverse axle. Pushing down at the front swings the lower tip uphill. The ball sits on two fixed shoulders so the key has a little free travel before contact. A light compression spring under the key lifts it after release. There is no latch or spring-powered launch.

The two balls in a loaded pocket touch on a shallow diagonal. As the first travels uphill, the next needs about **0.67 mm of sideways relief** along X. The narrow striker passes between the shoulders and occupies the seat while the key is held. When it withdraws, the next ball should settle into place. This relies on the queue being free to move. The key is not a positively locked escapement. Test for double feeds, pinching and rebound before relying on the rhythm.

From the seat to the top of the arc, the ball climbs about 16.6 mm vertically. For a solid sphere already rolling without slip, equating kinetic and potential energy gives a theoretical lower bound of 0.48 m/s to reach the crest. Allow extra speed for the turn, sliding and impacts. There is no measured launch threshold yet.

## Cut one catch first

The optional trial is the right front corner, 155 × 146 mm. These files are separate from the complete board.

| Trial file | Stock | Pieces |
| --- | --- | --- |
| [05 · Trial deck](DXF/05_Trial_12.dxf) | 12 mm ply | Corner with cheek and pilot locations |
| [06 · Trial guides](DXF/06_Trial_18.dxf) | 18 mm ply | Three cropped guide pieces |
| [07 · Trial key](DXF/07_Trial_8.dxf) | 8 mm ply | Two cheeks, one hammer, one pad |
| [08 · Trial shield](DXF/08_Trial_3.dxf) | 3 mm clear sheet | Cropped cover |

1. Support the test deck at 5° with its front edge low. Use the same hardware as one full key. The test corner starts at X +20, so the key axis lies 112 mm from its cut left edge. Align the shield and rails using the matching holes and the right edge inset of 4 mm. Clamp the cropped pieces against rotation.
2. The cut ends are open. Fit secure padded end stops and an enclosure around the test piece before striking a ball. Remove all loose balls before adjustments. Check the key by hand through its full stroke without a ball first.
3. Check seating with one ball. Add a second, then a third. Move the key slowly and watch for binding at the two shoulders. Hold the key down and check that the next ball cannot roll behind the tip. Release it and check that exactly one ball seats.
4. Try gentle, typical and strong taps. Record finger force, incomplete returns, double launches and bounce. Test the smallest and largest measured ball. A full board is needed to evaluate crest speed, collisions, recovery and capture from the other lane.

## Full cutting set

- [01 · Deck and skids](DXF/01_Deck_12.dxf) in 12 mm birch ply.
- [02 · Four guides](DXF/02_Guides_18.dxf) in 18 mm birch ply.
- [03 · Two keys](DXF/03_Keys_8.dxf) in 8 mm birch ply.
- [04 · Shield](DXF/04_Shield_3.dxf) in 3 mm clear polycarbonate.

Cut each full layout once. All layouts fit a 1 m square. The [assembly drawing](DXF/00_Assembly.dxf) is a reference. The [parts list](Parts.csv) gives stock and hardware. The STEP model represents screw heads separately, nuts as rings and springs as envelopes. Arrows and dots are optional surface markings.

All DXFs are 1:1 in millimetres. Cut **Inside** and **Drill** through features before **Outside** profiles. **Setout** marks the cheek footprints and glued spring pilots. **Paint** gives the arrows and dots. Exclude both marking layers from through cuts. Apply tool compensation, holding tabs, cutter radii and finishing allowances in CAM. Test the Ø4.3 travel slot, narrow shoulders and pivot holes in offcuts. Preserve the pocket corners and check the guide separation after tightening.

## Assembly

Use the [STEP model](Finger-Cascade.step) for placement. Coordinates below are in the board plane before tilting, with X zero at the centre, Y zero at the front edge and Z zero on the running surface.

1. Bond the two skids under the deck with centres at X ±116, spanning Y 10 to 270, thick ends at the rear. Check for rocking or sliding.
2. At X ±132, bond a Ø5 × 7 pilot at Y 19 and align each cheek pair to the deck markings. Leave a 9.2 mm clear gap. Dry-fit the Ø6 × 27 axle at Y 43, Z 36 before bonding the cheeks. The hammer must turn freely on its Ø6.3 bore.
3. Glue each pad to its hammer, centred along X and spanning Y 5 to 27 at rest. Fit a light compression spring over the pilot beneath the arm. Start with about 9 mm outside diameter, inside diameter greater than 5 mm, installed length 30 mm and enough travel to compress below 20 mm without binding. Select by measured return force. The drawn coil is illustrative. Check lateral retention and guard the spring and pinch gaps before use.
4. Retain the axle in the cheeks. Fit the Ø4 × 26 travel pin through the curved slots and secure it **only to the hammer**, at Y 44, Z 22 at rest. The pin should travel freely in both slots. Verify free return without hard impacts.
5. Register the guides to the deck. Load three balls with the deck supported and the keys immobilised. Install the shield with eleven M4 × 40 through screws and locking nuts. Check actual stack thickness, thread engagement, shield movement and clearance below the deck. Avoid distorting the cover. Remove the fasteners for service with the board level and the balls contained.

**Adult workshop testing only.** Loose steel balls are a choking hazard. Keep them away from young children. See [CPSC guidance on small balls and marbles](https://www.cpsc.gov/FAQ/Small-Parts-and-Choking-Hazard-Labeling-FAQs). The cover is intended to contain the balls. Its impact resistance, the exposed return springs, moving gaps, key effort and retention of hardware still need physical assessment.

## Rebuild and checks

Use Python 3.13 with [the pinned dependencies](source/requirements.txt). From this project folder run the following commands.

```sh
python source/path.py
python source/checks.py
python source/drawings.py
python source/step.py
python source/viewer.py
python source/render.py
```

[Model](source/model.py) · [Paths](source/path.py) · [Geometry checks](source/checks.py) · [Viewer](source/viewer.js)

The checks sample 601 points per direction and 89 key positions. They check the nominal routes, stop slot, key movement and space for the queued balls. They assume the following ball can move back freely. The model uses short chords on curved edges. These checks do not establish reliable operation.

CNC design by Marc Bielert (abhuva), [CNC Designs](https://github.com/abhuva/CNC-Designs), [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The [viewer](Review.html) includes Three.js and its MIT licence.
