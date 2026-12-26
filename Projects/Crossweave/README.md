# Crossweave

**R01 · 398 × 232 mm case · Adult workshop draft**

![The open ends of the twelve slots face each other at the centre. The guide lies under the wheels.](Crossweave.png)

[Interactive model](Review.html) · [Design notes](Notes.html) · [Assembly STEP](Crossweave.step) · [Parts and stock](Parts.csv) · [DXF sheets](DXF/)

The hand can keep turning in one direction while a counter changes its direction of travel. At the middle it leaves one wheel and joins the other. The player can slow down here, stop and follow the route with a finger on the window.

Choose one counter and follow the red disc around both wheels. Stop just before the crossing and predict which slot will pick it up. Then add four more counters and look for the red one again.

**Adult bench trials only.** Loose magnets, moving parts and small components require containment. Keep the prototype away from children. Test retention and fit before turning the mechanism with the cover installed.

## Hand drive

Work from the back towards the clear cover. The flat face drawing has its origin midway between the two shaft centres. The right shaft is at X = 84 mm and the left at −84 mm. The front layer stack in the STEP file is the assembly reference. The DXFs space out the parts for cutting.

1. Dry assemble the 9 mm back, 12 mm drive frame and deck. Register through the Ø12.4 mm bearings with two parallel Ø12 mm shafts at 168 mm centres. Polish the bearings and check both spindles turn without rocking. Fit the two 42-tooth timing wheels. They are module 4, with a 20° pressure angle and clearance in the profiles. Fit a 1 mm acetal thrust washer on either side of each 9 mm wheel. Keep the washers free. Centre the wheels in the cavity and check each mesh before bonding the wheels to the shafts.
2. With the crank pointing right at the datum, a rear tooth on the left faces a gap on the right. Align the front wheels as described below. Assemble the rear sandwich with the drive trapped inside. Check timing, glue only the fixed frame faces and keep squeeze-out away from the rotating parts. The front working parts remain accessible under the window.
3. **DriveTip is the end of CrankAxle.** Turn one continuous Ø12 mm shaft, 69 mm overall. The parts list gives the full blank length. Leave the first 57 mm round. Plane the last 12 mm to a flat 4 mm from the axis. The flat faces the grip. The handle includes two corner reliefs. Fit it for a snug pull-off by hand after finishing. Verify retention, especially on the upright case. Bond the Ø10 × 46 mm peg through the lever and into the bored grip. The crank radius is 55 mm.
4. Pull the crank straight off its flat-ended shaft. The window then lifts clear of the drive without disturbing the timing wheels. In the viewer, **Open** also hides both slotted wheels so you can watch the runners move through the figure-eight guide.

## The crossing

Use the 398 × 232 mm case flat on a table. Turn the right handle clockwise. The two visible 12-slot wheels are separate. A 1.2 mm gap separates their outside diameters. The meshing timing wheels beneath them carry the torque.

The centre of each carrier follows a 72 mm radius around most of each wheel. A straight tangent leads into the crossing. The two tangents meet at about 62°. As the follower approaches the middle, its pin slides out in one fork and into the other. The common drive keeps two slots facing each other at handoff. The follower has no powered parts.

## Assembly details

1. Use the 6 mm deck. Lay the 6 mm GuideFence and the two separate islands on it. Use both shafts to register the islands and a 13.4 mm gauge to set the track. Keep glue clear of the track. The two longer straight runs through the centre must line up. Let the deck cure flat.
2. Fit the 12 mm rim and 6 mm crown. Fit each 9 mm star 0.5 mm above the guide. Both stars have a slot centred on the horizontal line between the shafts at the datum. The six round cutouts are for sight and weight reduction. Never mesh the stars directly.
3. Fit a 30 × 10 × 5.5 mm acetal Runner to an Ø8 × 21.5 mm stud. The rounded ends straddle the crossing. The stud must be square. Use a mechanical press fit established on scrap for the acetal. The Ø12 × 10 mm Sleeve has an 8.2 mm bore and turns freely on the stud. The 6 mm wooden Counter traps the sleeve. Secure the stud in the counter. Back off the sleeve ends slightly during finishing if needed for rotation.
4. Place the runners with their studs in the guide, slide the sleeves over the studs and lower both stars over the sleeves. Add the caps last. To change the carrier count after a trial, lift off the stars with the caps and studs together. Use a snug removable fit on the shaft for these trials. Mark the angular datum on each hub and check that the stars cannot slip under load.
5. For five counters, start at the central transfer with the red counter. Measure along the route in 30° increments of the driving wheel. Place the remaining centres at ticks 5, 10, 15 and 20 of the 24-tick circuit. A dry layout using the STEP file gives the same phasing at the illustrated angle. Two counters placed twelve ticks apart would try to enter the crossing together.

## What was checked

At 721 sampled positions the runner fits inside the guide, the Ø12 sleeve clears both forks and the five discs clear each other. These are geometry checks. A fork can lose purchase while crossing, and the runner can yaw in the slot. Try the handoff slowly in both directions. Check one carrier first, then all five.

## Magnetic closure

Each keeper sits in an Ø11.4 mm seat in the last 6 mm of wood. The wood behind it closes the bore. Bond an Ø10 × 4 mm magnet to the bottom, pot it under 0.5 mm of resin and leave a 1.5 mm recess for the mating Ø10 × 1.5 mm mild steel disc bonded to the inside of the acrylic. Use a transfer template and a compatible adhesive tested on scrap. The STEP shows the magnets and steel discs. It omits adhesive, resin fill and finishing allowances. The recesses locate the lid laterally.

Pull the crank straight off its flat-ended shaft. The window then lifts clear of the drive without disturbing the timing wheels. Check the pull-off force, impact resistance and retention of every insert after repeated openings. The window is a service cover. It is not a child-resistant guard.

## Cutting and checks

Use [Parts.csv](Parts.csv) to match each stock thickness to its drawing. Each DXF includes the full quantity for one build and fits within 1 m square. Import at 1:1 in millimetres. Cut **Drill** circles and **Inside** contours before **Outside** profiles. Ignore **Note** text for cutting. Apply cutter compensation and hold-down allowances in CAM. Use the actual measured stock. Check internal radii, tool reach and fit on scrap. The involute profiles are chord approximations. Simulate the tooth roots with the intended cutter and relieve any uncut corners before attempting the complete drive.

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

Mechanism reference by S.CRAFT, [Juggling Mechanism](https://www.youtube.com/watch?v=FyxCSVHEoI4). The hand drive, enclosure and dimensions here are CNC Designs adaptations inferred from the visible motion. Internal construction and timing are proposals. No original video frames or CAD are distributed.

CNC Designs · Marc Bielert (abhuva) · [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The Three.js licence is embedded in the viewer and included in the download.
