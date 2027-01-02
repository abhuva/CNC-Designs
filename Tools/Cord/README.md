# Cord Tracks, Cord Domino, Cord Curved Tracks and Pendulum

All four lanes have a 120 × 960 mm body with R20 corners. They share the tube stations, groove, bore and cord dimensions in `Tools/DXF/cord_joint.py`. The two passages run across the lane, with axes at Z = 20.8 mm. Every lane uses cords, including the ones with magnets. One cord runs through the whole row at each end, so the ends need to sit flush. Magnets only supplement this connection. The mixed layout joins Domino, a straight Track and the curved lane. The five-lane layout places three straight Tracks between two Domino lanes.

## Regenerating the designs

Run from the root of the checkout. The generators use separate Python processes, since the two CAD families have their own build modules.

1. With `Tools/Cord/requirements.txt` installed, run `python Tools/Cord/tracks.py`. It checks the original drawing inventory and uses the existing lane generator. The plain version omits both logo cuts to save machining time. The eight foot recesses stay on the underside. Manifold cuts the two upper grooves in the inspection mesh.
2. With the Domino CAD environment (CadQuery 2.8, ezdxf and Shapely), run `python Tools/Cord/domino.py`. It generates the three sheets, end block, card, STEP assemblies and viewer data. It checks contacts along the wave, fitting the top over the pins, solid intersections and STEP round trips.
3. With the same CAD environment run `python Tools/Cord/curved.py` after regenerating the straight Track. It uses the straight lane’s gap and a 24 mm offset above its pocket, checks the rail contacts and exports a section through both low points. The curved lane and Domino share `deck.py` for the sheet outlines, tube placement and cuts.
4. With the same CAD environment run `python Tools/Cord/pendulum.py`. It builds the Cord deck, two frames, strips, fittings and ball. It checks the solids and clearances at the lowest point, the default release, intermediate angles and both ends of the viewer range, then reimports the STEP and draws the side elevation.
5. Run `python Tools/Cord/variants.py` with the Tracks environment after any geometry change and before the final DXF checks. It generates the optional operations and single-face middle sheet setups in each Options folder and the extra meshes in `website/shop/variants.json`. Run it again after changing the standalone Juggleboard profiles or signature. The shop uses that board’s plain lower sheet for both bases and its own finish options. Cut both cord channels 6.2 mm deep from the upper face of the middle sheet. The 6 mm tubes rest on the groove floors with 0.2 mm to the top sheet. No flip is needed for this sheet. Selecting magnets adds the same ten T-shaped pockets for 20 × 10 × 10 mm blocks on every lane.

6. In the Tracks environment run `python Tools/Cord/verify.py`. This reads the four sets of DXFs back and checks the guide profiles and all sixteen pairings flush and offset by 480 mm. The first magnetic projects retain their original 0.5 mm allowance. The new sockets allow 1 mm radially. Then run `python Projects/Cord-Tracks/source/viewer.py`, `python Projects/Cord-Domino/source/viewer.py`, `python Projects/Cord-Curved-Tracks/source/viewer.py` and `python Projects/Cord-Pendulum/source/viewer.py` with website Python to rebuild all four viewers after any model changes.

The viewer takes its aluminium tubes from the Domino assembly and places the same tubes in every Track. The 3 mm braid, sticks and tassels come from `wrap.js` in the four viewers and the shop. Separating lanes in Inspect stretches the displayed span to show the passage. The mock-up does not model tension, slippage or spare cord. Check the bore, leader, cord management and retention with physical samples.

The packaging step adds the three companion meshes and shared viewer files to each download. Inside the extracted folder `python source/viewer.py` only rebuilds the two offline pages.

## Pendulum

The centre lane swaps its complete sheet stack and moving parts while keeping both cord passages. The two bent strips meet at a double-flat stem. Two pins join them above the hand. The crossbar, strips, spacers, stem, pins and ball rotate together around the transverse Y axis. The side frames and bushings stay fixed. All geometry uses the same transforms in Inspect and Render. In the mixed view a straight Track sits on either side.

The flat Strip drawing marks two reverse bends on the Bend_reference layer. The developed length assumes a neutral radius of 11 mm. The generator compares both volumes, checks contact at the pins and stem, and keeps the centre of the round grip at the original 380 mm radius. The 72 mm grip has 5 mm of nominal side clearance and clears the deck by 12 mm.

For a simple pendulum of length L in mm, angular acceleration in radians per second squared is −9810 sin(θ) / L. The viewer starts from rest and steps by 1 ms with velocity Verlet to the vertical. It reflects that motion for the upward part and repeats it in reverse for Play. The default 58° setting gives 2 × 380 × sin(58°) ≈ 645 mm of travel between catches. This is a timing study with massless strips and no drag. Measure actual inertia, friction and clearances on a prototype.

## Curved lane

The 88 × 852 mm assembly sits on the middle sheet at Z = 24 mm. The top opening gives 0.2 mm of clearance per side. The two lower sheets share a 64 × 828 mm opening with R8 corners. The ball clears the plywood underside by 27.36 mm at the low point. Use 64 mm spacers to check the running gap before gluing.

The profile in `rolling.py` follows the centre of the ball. The long arc is R960, with a tangent R40 reverse curve onto each flat. The peak incline is about 21°. The crest runs out horizontally 358 mm from the middle. Offset the centre path along the normal by 23.331 mm for the sharp rail outline before the R1 running roundover. The drawing already includes this offset. The main R983.331 rail arc spans 704.1 mm. Each end blends out over the next 6 mm of horizontal travel.

The end wall is flush with the flats. The separate top operation in `Assembled-Seats.dxf` uses the 88 × 852 rail assembly as its datum. The 35 mm pocket radius and 1 mm roundover lower the resting centre by √(41² − 33²) − √(41² − 36²) = 4.71 mm. The cut is 8 mm deep to clear the ball below the rim. Only the hand movements enter this seat. The rolling calculation begins 30 mm inboard of the parked centre.

The two contacts give an effective rolling radius of 23.74 mm. For an ideal thin spherical shell, kinetic energy per unit mass is ½v²[1 + ⅔(40/23.74)²]. Each leg starts from rest and ends when the height lost equals the path length times the assumed resistance fraction. Sample both legs independently. The hand placement, catch and reset sit outside this calculation.

The inspiration is the continuous sweep of the Play Juggling track. Its visible rise is roughly 9–10% of its curved span in a near side view. This is a proportion estimated from perspective. The radii and dimensions here are choices for the Cord base. At an assumed 1% resistance a release 352 mm from centre gives a first turn after about 1.76 s and a return 40 mm short in 3.44 s. This model leaves out deformation, slip and speed-dependent losses.
