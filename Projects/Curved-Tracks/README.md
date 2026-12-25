# Curved Tracks · R01

23 December 2026 · Single lane · Dimensions in millimetres · Physical prototype pending

[Interactive model](Review.html) · [Design notes](Notes.html) · [Two lanes](Together.png) · [Magnetic joint](Joint.png) · [Assembly drawing](Drawing.png) · [Sections](Sections.png) · [DXF folder](DXF/) · [STEP](Curved-Tracks.step)

![One curved lane carrying a red stageball](Curved-Tracks.png)

Release an Ø80 stageball from either end. The ball rolls down a single circular arc, passes the low point and climbs the other side. Catch it on the upslope. The two end stops provide the same starting position in both directions. The open viewer runs offline. Select **Side** to move the ball, **Joined** for two lanes and **Parts** or **Magnet** to separate the components. **Play pass** illustrates the path and an example catch. Timing and actual return height have not been measured.

## Geometry and reach

| Detail | R01 |
|---|---|
| Overall base | 900 long × 118 wide × 12 high |
| Height to top of stops | 156 from the table |
| Clear width | 60 between inner faces, 84 across both rails |
| Running surface | R1260 circular arc on both rails, R1 roundover on the inside running edges |
| Rail height above deck | 42 at the middle, 122.07 at the two tips |
| Ball centre at either stop | X ±374 from the middle, 748 apart |
| Ball centre above table | 137.87 at the stops, 79.83 at midspan |
| Drop from either stop | 58.03 |
| Clearance under the ball | 27.83 above the deck at midspan |

The compact Juggleboard drawing spans 960. The modular top and bottom drawings have 920 straight sides and a 960 overall length. R01 shortens the base by 60 relative to those drawings and uses the modular board’s 118 width as the pitch between joined lanes. Try the reach with a mark 374 either side of the midpoint before routing the long panels.

**Why start at 60?** With the proposed R1 edges, the ball sits 14.17 below the rail tops at the centre, measured to its lowest point. A 56 gap would seat it about 12.0 deep and a 64 gap about 16.7 deep. These are geometric comparisons for an undeformed Ø80 sphere. The first trial keeps the proposed middle value. Look for side escape, drag, scuffing and the return height with the actual oiled edges and plastic balls.

![Lane section, stop tenons and hidden magnet pocket](Sections.png)

## Cut list for one lane

| Qty | Material and part | Drawing |
|---:|---|---|
| 1 | 12 plywood, base core 900 × 111 | [Plywood layout](DXF/01_Plywood_12mm.dxf) |
| 2 | 12 plywood, curved rail 884 long with three 80 wide feet | Same layout |
| 2 | 12 plywood, end stop with two side tenons and one 34 wide foot | Same layout |
| 1 | 6 plywood, magnet carrier 900 × 12 | [Blind pockets and outline](DXF/02_Carrier_6mm.dxf) |
| 6 | Ø8 × 5 axially magnetised neodymium discs, trial size | [Joint detail](Joint.png) |
| 1 | 900 × 12 × 1 magnetic mild steel strip, deburred | [Stock outline](DXF/03_Steel_1mm.dxf) |
| 1 | Ø80 stageball | [Assembly with reference ball](Assembly.step) |

The two [assembly](DXF/00_Assembly.dxf) and [section](DXF/00_Sections.dxf) DXFs are for review only. The STEP model [without the ball](Curved-Tracks.step) includes the lane hardware. All drawings use 1:1 mm. No toolpaths or cutter compensation have been applied.

## First cuts

1. Measure the actual stock and ball. The 12 mm layout uses closed **Inside** and **Outside** profiles, 0.25 total clearance per mortise dimension and corner reliefs for a Ø3.175 cutter. Confirm fit with the [short rail and base test](DXF/04_Test_12mm.dxf). Round over the two inward running edges R1. The short straight sample checks seating and joints only.
2. Use the [130 mm carrier test](DXF/05_Test_Carrier_6mm.dxf) and a 130 mm steel offcut on a second piece of wood. Measure the 6 mm stock before cutting. **Pocket the glue face only.** The **Pocket_5p10** circles are Ø8.2 flat-bottom recesses, 5.1 deep. Leave 0.9 intact at the front. Adjust for measured thickness and check the sample for breakthrough. Machine the outside last.
3. Bond the trial disc into the recess with its back flush to the glue face, then bond the carrier to the sample base with the pocket opening against the core. Test pull, sideways slip and repeated separation after cure, with the intended paint or finish. Inspect for cracking, loose components and delamination. Test the complete six-magnet connection separately before relying on it.

## Lane assembly

1. Cut the internal features first on the [920 × 530 layout](DXF/01_Plywood_12mm.dxf). Leave room for workholding. Mark the inside face of each rail. The two flat profiles are identical. Machine an R1 roundover on each inward curved edge as a separate operation before assembly. The STEP model includes this roundover. Smooth both edges evenly and ease exposed corners.
2. Fit both end stops between the rails. Their 42 high side tenons enter the rail mortises. Seat all eight feet in the deck, keeping the lane centred between the **finished** edges. The feet extend 11.5 into 12 thick stock, leaving 0.5 under the tips. Check that the base sits flat.
3. Use 60 spacers near the ends and in the middle to maintain the gap while bonding. Check both rails for matching elevation. R01 uses permanent glued tab joints within each lane. Keep adhesive off the running surface. Leave bonding areas free of oil.
4. The core is asymmetric. The **11 mm margin** from the outer rail face receives the **6 mm carrier**. The **16 mm margin** receives the **1 mm steel**. This gives equal finished shoulders of 17. The six pocket centres are 75, 225, 375, 525, 675 and 825 from the end, halfway up the strip. Install and enclose the discs as in the coupon. Bond the steel along the opposite edge. Keep both strips flush with the underside.
5. Apply the intended oil to the wood after bonding and let it cure. Place lanes in the same orientation so each magnetic edge meets steel. Test release from both ends on a level table. Record the furthest upslope position reached without pushing. Repeat with different balls before changing the gap or curve.

![Two matching lanes joined at the base](Together.png)

## Magnetic edge

![Exploded end segment showing one concealed disc, carrier and neighbouring steel](Joint.png)

The pocket opens inward. The disc sits behind a continuous wooden face and the base closes the pocket. The nominal magnet-to-steel distance is 1 before paint and assembly tolerances. The disc size, count and steel thickness are proposals. [Supermagnete’s guide to holding force](https://www.supermagnete.de/eng/faq/What-factors-affect-the-adhesive-force-and-strength-of-a-magnet) explains how gaps, paint and steel thickness affect the connection.

The wooden face and the strip bond both need physical testing. Keep loose magnets away from users. Inspect joints before use and withdraw the lane if a magnet is missing, a seam opens or the facing is damaged. Swallowing multiple magnets can cause severe internal injuries. [CPSC magnet safety guidance](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Magnets) covers this hazard.

## Verification and rebuild

The included [verification script](source/verify.py) checks reimported STEP bodies, part interference, two-edge ball contact at nine positions, end clearances, the joined module spacing, the six magnet gaps and DXF profiles. It does not measure ball deformation, friction, reach comfort or joint strength. The viewer uses the same CAD meshes as the renders. The exploded view illustrates joint locations.

Use Python 3.13 with [these dependencies](source/requirements.txt) in a working copy. Run from the project directory. Rebuilding replaces the exports. The [profile helper](source/profiles.py) follows the Domino Board tab and relief convention. The offline viewer includes [Three.js and its MIT licence](source/package/LICENSE).

```powershell
python source/build.py
python source/drawings.py
python source/verify.py
python source/viewer.py
python source/render.py all
```
