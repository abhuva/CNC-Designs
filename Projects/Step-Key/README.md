# Step Key

**R01 · 350 × 196 mm base · Adult workshop draft**

![A single lever raises the teal steps. Lift the clear roof to reach the rear lane.](Step-Key.png)

[Interactive model](Review.html) · [Design notes](Notes.html) · [Assembly STEP](Step-Key.step) · [Parts and stock](Parts.csv) · [DXF sheets](DXF/)

A short downward press raises four marbles together. Hold the key until they have rolled off the moving steps. Let go, wait for the next marble to settle, and press again. The hand can stay in one place throughout.

Start with a single marble on the lowest moving step. Count four presses and watch for its return behind the stairs. With four marbles, one reaches the top on every complete press once the steps are loaded.

**Adult bench trials only.** Loose magnets, moving parts and small components require containment. Keep the prototype away from children. Test retention and fit before turning the mechanism with the cover installed.

## Press and release

Place the 350 × 196 mm plinth on a level table. The height including the roof is 213 mm. The 70 × 42 mm key top pivots about an Ø10 mm hardwood dowel. At its centre the vertical travel is about 19.7 mm. The 47 mm heel arm lifts the comb 22 mm. Gravity acting on the comb is intended to return the lever. No spring or motor is fitted.

The moving treads sit just below the preceding fixed ledge at rest. At the top of the stroke each projects about 1 mm above the next ledge at its exit. The marble rolls down a 4 mm fall across each tread. The fixed ledges rise by 12 mm per pair. Wait at the top of the stroke, then release fully. The rear lane drops 11 mm over 216 mm.

## Cutting the turns

The two end blocks have compound slopes. The SlopeBlank DXFs give the 32 × 46 mm rectangular footprints. Start with at least 25 mm for [LowTurn](LowTurn.stl) and 54 mm for [HighTurn](HighTurn.stl), plus facing and hold-down allowance. Use the STLs in millimetres for 3D machining or use the solid faces in the assembly STEP. In the individual STL, +X is right and +Y points to the back. The underside is Z = 0. Both mount on piers 100 mm above the plinth. The high end drains toward the rear, the low end toward the front.

## Assembly details

1. Centre the back on the plinth with the back face 32 mm from the rear edge. Make the two side stacks in order from back to front using 18, 18, 4 and 6 mm layers. Put the magnet seats at the front. Fit the end piers and return rail between the sides. The return rail spans the space between the piers, with its bottom at the height of their tops. Bond it to the back. Set the two sloped blocks on their respective piers.
2. Register the 6 mm divider against the return rail. Fix the five 20 mm deep ledges to its front at 48 mm centres, left to right from Ledge0 through Ledge4. Their bottom edges all sit at 77 mm above the plinth. Use the 18 mm comb as a dry gauge with 0.6 mm nominal clearance per side. Check tool radii at its inside corners. Relieve or square the corners by hand so the beam can touch the bottom stops on the ledges.
3. Fit the two 20 × 12 mm stops to the divider at X = ±60 mm with their tops 41 mm above the plinth. The comb rests here. At full lift, the 14 mm tie bar touches the ledges. Check for free movement throughout the 20 mm deep front lane. The front window retains the comb.
4. Centre the blade between its two cheeks. Pivot centre is 42 mm above the plinth and 92 mm forward of the back face. The 10.4 mm lever bore runs on the 10 mm axle. Fix the axle ends in the cheeks. Bond the touch pad to the flat face of the blade, centred 42 mm forward of the pivot along the blade. Check the blade clears the window notch throughout the stroke.
5. Fit the front and roof keeper sets. To open, remove the roof and balls first. Pull the front forward to disengage the keepers and lift its open notch past the lever. Support the comb when the window is off. Refit the front before loading through the roof.

## What was checked

The model samples 361 lever positions for heel contact, comb-to-ledge clearance, marble spacing and front tread clearance. The animation assigns time for the balls to roll and return. It does not predict rolling speeds, bouncing or the behaviour at the two end turns. Check the empty gravity return, then the end transitions, then the timing of a complete four-ball cycle.

## Magnetic closure

Each keeper sits in an Ø11.4 mm seat in the last 6 mm of wood. The wood behind it closes the bore. Bond an Ø10 × 4 mm magnet to the bottom, pot it under 0.5 mm of resin and leave a 1.5 mm recess for the mating Ø10 × 1.5 mm mild steel disc bonded to the inside of the acrylic. Use a transfer template and a compatible adhesive tested on scrap. The STEP shows the magnets and steel discs. It omits adhesive, resin fill and finishing allowances. The recesses locate the lid laterally.

Four keepers register the window, and a second set secures the roof. Remove the roof first to reach the marble lane. Check the pull-off force, impact resistance and retention of every insert after repeated openings. The window is a service cover. It is not a child-resistant guard.

## Cutting and checks

Use [Parts.csv](Parts.csv) to match each stock thickness to its drawing. Each DXF includes the full quantity for one build and fits within 1 m square. Import at 1:1 in millimetres. Cut **Drill** circles and **Inside** contours before **Outside** profiles. Ignore **Note** text for cutting. Apply cutter compensation and hold-down allowances in CAM. Use the actual measured stock. Check internal radii, tool reach and fit on scrap. The sloping blocks need the second operation described above.

The source checks reopen the DXFs and check the nominal component meshes. They cannot establish comfortable operating force, retention or durability. Stop at any binding. Check protection against pinch points and detached parts before considering use with other people.

## Rebuild and credits

Use Python 3.13 and the [pinned packages](source/requirements.txt). Run from the project directory in the checkout or the complete extracted ZIP. The checkout uses the shared Automata and Rendering tools. The ZIP includes their required files beside the project scripts.

```sh
python source/model.py
python source/model.py --check
python source/model.py --step
python source/viewer.py
python source/render.py
```

[Model and motion checks](source/model.py) · [Viewer](source/viewer.py) · [Render](source/render.py)

Mechanism reference by S.CRAFT, [Marble Machine](https://www.youtube.com/watch?v=BjNHURFSF_I). The hand drive, enclosure and dimensions here are CNC Designs adaptations inferred from the visible motion. Internal construction and timing are proposals. No original video frames or CAD are distributed.

CNC Designs · Marc Bielert (abhuva) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The Three.js licence is embedded in the viewer and included in the download.
