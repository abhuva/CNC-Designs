# Two-sided CNC work

The second face has to line up with the first even if the sawn edges are uneven. Two pins in the waste locate the blank after it turns over. The clamps hold it down.

## Drawing convention

- Give each setup a pair of DXFs with the same stock size, units and XY origin. Draw each face as the operator sees it from above. Apply the reflection once in the generator. Import both files at their saved coordinates.
- Put two nominal Ø6 mm pin holes far apart on the flip axis, outside the finished parts. Leave room for the tool at full diameter, the clamps and any lead-ins. Show the axis and the end that stays put on a separate diagram.
- For a vertical axis at X = a, the other face uses X′ = 2a − X and keeps Y. For a horizontal axis at Y = b, use Y′ = 2b − Y and keep X. Reverse the sign of any reflected DXF arc bulge.
- Use the centre of the intended body for an individual part with uneven projections. A whole sheet has one flip axis for the entire layout. Reflect the placement of each part along with its features.
- Put two offset check holes in scrap. Cut small through holes on A and shallow larger circles around the same centres on B. Make their placement asymmetric so turning the wrong way shows up before the first pocket is cut.
- Mark through cuts, pockets and their depths on separate layers. Keep the outside profiles for the final operation. Keep pins and check marks out of the assembly model.

## Setting up

Use a flat sacrificial board fixed to the machine. Check the actual pin diameter and cut a small test using the intended plywood, cutter and machine. Aim for a slip fit without sideways movement. Record the measured fit and the CAM adjustment. A nominal Ø6 mm circle alone cannot guarantee the fit.

Bore the two holes through the waste into the sacrificial board, keeping clear of the machine bed. For a repeat fixture, retain the two holes in the board and use the same XY origin. Remove the pins before boring a fresh blank. Check the pin length against the actual materials. The pins should locate the blank without projecting above it. Keep the cutter, holder and clamps clear.

Mark the fixed end on both faces. On face A, cut only the registration holes and the two small check holes. Leave the pockets on both faces until you’ve checked the flip. Clear chips from the mating surfaces and holes. Turn the blank around the line joining the pins. Seat it flat and clamp again. Keep XY and touch off Z on the new face if depths are measured from the surface.

On face B, cut only the shallow check circles first. Compare the ring widths on opposite sides at both ends. Half the difference gives the centre error along that direction. An equal shift at both ends suggests an origin error. If the error grows along the sheet, check for rotation, pin play and debris. Stop and resolve any mismatch outside the job’s tolerance before machining the parts.

Once the checks pass, cut the face B pockets. Clean, flip, seat and clamp the blank again using the same pins and XY origin. Check Z on face A, cut its pockets and leave the outside profiles until last.

## Reference job

[Domino Board R06](../Projects/Domino-Board/README.md#two-sided-machining) uses a 1,000 × 684 mm sheet. [Magnets Base](../Projects/Magnets-Base/README.md#two-sided-machining) includes the combined 1,000 × 950 mm layout. Both provide a scrap test and a 160 × 1,000 mm blank. The narrow blanks use the same fixture for a 120 × 960 mm body. Check other designs against the fixture before reusing it.

For a new job, read back both DXFs, reflect A, compare the features with the original part drawings and check the clearance to all pins and waste cuts. Confirm the result on scrap and then at full length. Record those workshop results separately from the geometry checks.
