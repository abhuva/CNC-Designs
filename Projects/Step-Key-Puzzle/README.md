# Step Key Puzzle

Can you bring every marble back to your hands? Turn the tops to make a path to the brass ring beside D4. Each press of the long key lifts eight squares together. Four smaller keys turn the round tops in pairs.

[Run the 3D model](Review.html) · [Layout cards](Handbook.html) · [Print the cards](Handbook.pdf) · [Inspect the mechanism](Notes.html)

**Draft · R01.** Try **Four corners**. Leave the keys off, turn on Trails and press Step twice. Do two marbles arrive together? Does one knock the other across a top, or do they stay together until the next press?

Unbuilt adult workshop study. Use the model to identify physical tests. It cannot establish safety, accessibility or measured effort. Loose caps, moving gaps and marbles require guarding. Keep unguarded parts away from children.

## Try a stroke

- Press Step or Space. The plate rises 22 mm, dwells for 480 ms, then lowers. Every complete stroke advances the counter, even when the marbles barely move. There is no route check. You can press again as soon as the mechanism finishes, including while marbles are moving or after all have dropped.
- D, F, J and K turn fixed-height pairs through a quarter turn. A selector stroke takes 270 ms. The drives operate one at a time. Hold lift up keeps the selector lock engaged until Lower. Gravity continues throughout the hold.
- Pause freezes both the actuator and the marbles. The frame button advances ten solver ticks, or 1/60 s. You can start a stroke while paused and advance it frame by frame. Resume to continue.
- Playback scales simulated time. Change the actual rise and fall time separately in Contact & lift. The quick 80 ms setting can throw a marble clear of the surface. Compare that with 240 and 480 ms. The pivot setting changes thumb travel for the same plate motion.
- Trails draw up to two seconds of centre positions. The stripe follows spin. Number labels face the camera. Max is the current highest centre speed. Ball impacts counts sphere contacts approaching faster than 32 mm/s. Home counts a passage through the sleeve. The marble continues to roll and collide after crossing that point.
- Undo Step restores the state before the press, including velocities, spin, key positions, returns and counter. The current material settings still apply. Restart reloads the original starts.

## Try a different setup

Open Set up to change a copy of the starting layout. Turn any cap by 90°, or use Marbles to place one to eight marbles on any combination of tops. A marble on a round top can roll away as soon as the layout is released. Play layout accepts shared destinations, routes into the rim and layouts with no paper solution. Print my layout opens a card with the arrows and starting positions. Bookmark its local address to keep it. A new layout replaces the previous custom entry in the viewer.

The six original cards still have arrow puzzles on paper. Their routes assume two ideal transfers per Step. Compare the paper prediction with what actually happens. The route search in `source/paper.js` runs only in the handbook and its tests. The live viewer has no route graph, hint system, forced landings or minimum press count.

| Key | Pair | Colour |
| --- | --- | --- |
| D | A1 + B2 | Purple |
| F | A3 + B4 | Red |
| J | C3 + D4 | Blue |
| K | C1 + D2 | Ochre |

## Contact model

`source/physics.js` integrates rigid spheres in millimetres and seconds with gravity of 9,810 mm/s². The fixed step is 1/600 s. The solver uses solid-sphere inertia, normal restitution, tangential impulses limited by Coulomb friction and rolling resistance. Ten sequential impulse iterations handle simultaneous contacts. Penetration correction is separate from the velocity impulses. Bounce is suppressed for approach speeds below 45 mm/s to avoid chatter. Slow playback and frame advance use the same time step.

The solver projects onto the same curved profiles as the visible tops, bounded by 52 mm squares or 50 mm circles. It includes vertical faces, the surface velocity of translating and rotating caps, sphere contacts, the rim, guide deck, lip, tube, tilted lane, lid and end stops. The return cutaway hides the lid visually. The actuator trajectory is prescribed. A trapped ball cannot slow the motor or flex the plate. The solver approximates edge detail, the housing and surfaces beyond the playfield. An escaped ball can fall to a plane at table height. Very fast impacts or pinches can produce overlap.

These adjustable starting values have yet to be measured on workshop samples.

| Preset | Sliding friction | Rolling resistance | Wood restitution | Ball restitution | Ball friction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Glass on wood | 0.31 | 0.014 | 0.32 | 0.83 | 0.15 |
| Glass on varnish | 0.20 | 0.007 | 0.44 | 0.83 | 0.15 |
| Steel on varnish | 0.16 | 0.005 | 0.36 | 0.88 | 0.12 |

All balls in a run have the same material and 20 mm diameter. Mass cancels for these equal solid spheres against prescribed surfaces. Material selection changes contact coefficients. It cannot predict thumb effort from steel weight. To calibrate a sample, compare rebound height after a short drop, travel on a level strip and time down a known ramp. Change one value at a time.

## Prototype questions

All dimensions are nominal millimetres. Use the meshes for motion study. They omit joinery, some supports, guards and manufacturing clearances.

1. **Square fit.** Try a 14 × 14 × 6 hardwood tenon and a 14.6 square opening through a separate 7 thick socket layer under the cap. The shoulder takes the weight. Allow for tool radii at the inside corners. Check every orientation on a scrap square and round top. Measure lift-off effort, backlash and accidental unseating. Test a gentle detent if the tops lift with a marble. Do the reconfiguration with marbles removed.
2. **Transfer.** Start with B3, B4, C4 and D4 at 54 pitch. A fixed-height ramp sits midway between the two lift heights. Check the central 22 stroke and the 20 diameter marble through a straight, a corner and a reversal. Check a marble waiting against a higher neighbour while that neighbour turns. Test containment and retrieval at a blocked edge before trying multiple marbles.
3. **Lift and selectors.** The 16 diameter pushrods pass through 22 holes in the 9 thick base. The pivot positions lie 96, 107 and 118 from the lift rod measured horizontally with the plate down. Compare all three effort and travel settings. Four guide posts now start on the two outer bearing bars, leaving the return lane free. The four selector strips move 15 between end stops. Test crank clearance, the lock pins and launch timing.
4. **Return.** The ring lies outside D4. Check entry into a 26.4 opening and rebound at the bottom of the drop. The lane falls about 11 per 100 towards the front. Try a removable transparent cover first. Check the queue, retrieval and clearance below the throat with all eight marbles. The sleeve now ends 27 mm above the lane at its centre. The earlier 10 mm outlet would obstruct a 20 mm ball. Test the clearance under a rebound.
5. **Counter.** Two ten-tooth wheels turn in 36° increments. Take the drive from the plate so the stroke is the same at all three lever settings. Try arming a pawl only at the upper stop and advancing one tooth on the return. A holding pawl keeps each wheel seated. A peg near the units wheel rollover could trip a second pawl for the tens. Test partial strokes, bounce, reverse motion, reset, 09 to 10 and 99 to 00 independently. The wheels are animated. The drive, carry and reset are proposals. The on-screen score retains the full count.

## Rebuild and verification

Run from the project folder in the repository or the extracted ZIP. The generator uses Python and the shared Three.js stage. Node runs the logic checks. The browser scripts accept an optional Chromium executable path as their first argument and use Playwright.

```sh
node source/test-physics.cjs
node source/test-mechanism.cjs
python source/viewer.py
node source/previews.cjs
python source/viewer.py
node source/print.cjs
node source/test-steps.cjs
node source/test-viewer.cjs
```

The physics checks cover free fall, rolling, slip, impacts, live strokes, hold, replay, a centred drop, lip deflection and the uncovered outlet. The same card data drives the handbook and viewer. The checks cover the six shortest routes, all key settings and lift occupancies per card, fixed versus moving caps, lever positions, wheel carry, browser controls, custom card reopening and mobile layout. They do not establish physical clearance throughout the assembly, successful transfers or measured effort.

## References

The original Step Key drew on [Marble Machine by S.CRAFT](https://www.youtube.com/watch?v=BjNHURFSF_I). [Roons](https://whomtech.com/show-hn/) also explores shaped tiles on alternating moving bars.

EigenArts · Marc Bielert · CC BY-SA 4.0. Three.js licence embedded in the viewer.
