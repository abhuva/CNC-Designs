# Magnets Base · R06

I want to tip the first card with one hand and roll a ball with the other. The base lets me put [Domino](https://abhuva.github.io/CNC-Designs/files/Domino-Board/Notes.html) beside [Magnets Tracks](https://abhuva.github.io/CNC-Designs/files/Magnets-Tracks/Notes.html) or [Magnets Juggleboard](https://abhuva.github.io/CNC-Designs/files/Magnets-Juggleboard/Notes.html). When I take Domino off, I can play on another table and leave the magnets behind.

[Inspect the base](Review.html) · [Attach Domino](Review.html#dock) · [Design notes](Notes.html) · [Base STEP](Magnetic_base_R06.step) · [Combined STEP](With-Domino/Domino_R06.step)

The base measures **120 × 960 × 25 mm** before adding the feet and hooks. Allow 126 mm across the tabs. Only Domino R06 needs this separate base. The other two Magnets designs have their own joints. The plain Tracks and Juggleboard don’t connect.

CNC design by Marc Bielert. The original idea for Domino is by Craig Quat ([Quatprops](https://www.quatprops.net/)).

## Joining two lanes

I want to tip the first card without nudging one lane along the other. The magnets pull the edges together. Four round tabs on the left fit into sockets on the right of the next lane. Each tab is made from the middle and bottom sheets glued together. Each socket runs through the middle and bottom sheets. The birch cover on the base bridges the socket.

Stand at the marked end (Y = 0) looking down both lanes. Keep those ends pointing the same way. [All four tabs meet](Review.html#pair) with the ends level. Pull the lanes apart by more than 6 mm before moving one along. [Two tabs meet](Review.html#stagger) at a 480 mm offset. The centres of adjacent lanes stay 120 mm apart. Allow **126 × 960 mm** for one lane including the projecting tabs.

[Look underneath the joint](Review.html#socket) and lift the socket side. The recess opens downwards so this side can come away. Lifting the tab side catches the underside of the other base’s 1 mm cover. Pull the lanes apart before carrying them.

- The centres are 72, 312, 552 and 792 mm from the marked end. The tabs project 6 mm. Each R6 nose blends into the straight edge with R2.5 shoulders. The sockets reach 6.5 mm into the wood.
- Cut the same tabs and sockets on both lower sheets. The separate layer DXFs share the same origin. The body spans X = 0 to 120 mm and the tabs reach X = −6 mm. Use a jig to register the two sheets.
- Leave the glue faces flat right out to the tips. Take 0.5 mm off the top of each projecting tab on the middle sheet only. This leaves 23.5 mm of wood on a tab made from two 12 mm sheets. Sand a sample first and allow for paint and glue. Keep glue out of the sockets.
- With both edges together, the model allows about 0.52 mm of travel along the seam either way and 0.5 mm above each tab. Check that the four tabs enter together after painting. Try repeated separation and check the roots for splitting. I still need to see how much the tabs help during play.

## Two-sided machining

I want the rubber feet to slide into the grooves without catching. I’ve put two pin holes in the waste so I can turn the plywood over without having to line it up by eye. The drawings are in millimetres. Use 12 mm stock and a flat sacrificial MDF board.

![Two faces of the same sheet with pin positions and check holes](With-Domino/R06_Registration.svg)

Choose **one pair** of files per blank. A shows the underside. B shows the upper face as you see it after the flip. The whole sheet includes all 39 pieces of 12 mm plywood. Cut the 1 mm cover separately. Use the Bottom pair for the base alone. The middle panel needs only its upper face machined.

| Job | Blank, X × Y | Pin centres (X, Y) | Files |
| --- | --- | --- | --- |
| Scrap test | 160 × 160 | (80, 10) and (80, 150) | [Test A](DXF/Registration/R06_Test_A.dxf) · [Test B](DXF/Registration/R06_Test_B.dxf) |
| Full sheet | 1,000 × 950 | (10, 475) and (990, 475) | [Sheet A](With-Domino/Registration/R06_Sheet_A.dxf) · [Sheet B](With-Domino/Registration/R06_Sheet_B.dxf) |
| Bottom | 160 × 1,000 | (80, 10) and (80, 990) | [Bottom A](DXF/Registration/R06_Bottom_A.dxf) · [Bottom B](DXF/Registration/R06_Bottom_B.dxf) |

**Keep the same XY zero at the lower left of the blank.** Import both files at their saved coordinates, without centring on the drawing or mirroring again. The pin holes and the outlines have different bounding boxes. The grey outlines on A in the diagram are only a guide.

1. Try the Test pair on scrap first. Mark the left end of the full sheet, or the end at Y = 0 on the narrow blanks and test piece. Mark both faces.
2. Clamp the blank. On A, use `Pins_6mm` for two nominal Ø6 mm bores through the waste into fixed sacrificial MDF. Choose the depth for your pins and MDF. Allow for the measured fit and keep the pins below the top surface. Leave the pins out while cutting these holes. The narrow fixture can be reused for both panels with the same XY origin.
3. Bore the two Ø4 mm `Check_through_4mm` holes through the waste. Cut `Pocket_2mm` for the feet on production blanks. Leave the outside profiles intact.
4. Clear the chips, insert the pins and turn the sheet about the line between them. On the full sheet turn near edge to far edge around Y = 475. Keep the left end on the left. On the other blanks turn left to right around X = 80. Keep the marked end at Y = 0. Seat the blank flat, clamp it and check Z on the new surface.
5. On B, cut only `Check_1mm` first. The Ø10 mm pockets are 1 mm deep. Each should leave a 3 mm ring around the Ø4 mm hole. Check both rings before going further. Half the difference in opposite ring widths gives the centre error in that direction. If a ring is off centre, check the flip, pin fit, seating and XY zero. The test piece ends here.
6. On the production blank, cut the pockets to the depths in their layer names. `Skim_0.5mm` on Sheet B relieves the four projecting tabs on the middle panel. The combined Sheet B also includes eight blind mortises on `Pocket_9mm` for the 8 mm tenons on Domino. Leave 3 mm of plywood under them. Cut `Inside` through next and `Outside` through last. Plan the hold-downs, bridges and lead-ins in CAM. Round the outside rims in a separate pass.

On each narrow blank the body runs from X = 20 to 140 and Y = 20 to 980. The bottom tabs reach X = 14. Centring on the width including those tabs would put the axis 3 mm off centre and shift the second face by 6 mm.

I’ve checked the two faces against the part drawings in CAD. The closest waste hole has 5 mm to the outline, leaving about 1.8 mm after a 3.175 mm outside cut. Keep lead-ins away from the holes. I still need to measure the fit and repeatability on the machine.

## Individual drawings and through cuts

To make Domino and Magnets Base together, the [single sheet DXF](With-Domino/R06_Single_Sheet_12mm.dxf) shows just the through cuts for the 39 thicker parts on a **1,000 × 950 × 12 mm** blank. The nearest outlines are 7 mm apart. Allow extra stock for hold-downs. Set tool offsets in CAM for the 3.175 mm cutter. Cut inside contours first and outside profiles last.

![The 39 parts laid out for cutting](With-Domino/R06_Single_Sheet.svg)

These local drawings have different origins from the registered A and B files. The registered sheet moves the original through cuts 10 mm along X to make room for the pins. Keep the two layouts separate.

| Drawing | Pieces |
| --- | --- |
| [Bottom](DXF/R06_Bottom_12mm.dxf) | Four tabs and four open sockets |
| [Middle](DXF/R06_Middle_12mm.dxf) | Four tabs, four open sockets, ten T-shaped through cuts, four hook slots and one sleeve hole |
| [Birch cover, 1 mm](DXF/R06_Cover_1mm.dxf) | Eight sliding openings for the feet, four hook slots and one sleeve hole |

The separate pocket drawings use the same XY origin as the individual panel drawings. Y runs along the lane. The registered A and B pairs already include the corresponding pockets.

| Face | Operation |
| --- | --- |
| Middle upper face | [Eight 18 × 32 mm recesses, 3.5 mm deep](DXF/R06_Middle_Upper_3.5mm.dxf) for the sliding feet, plus the [0.5 mm skim](DXF/R06_Middle_Tab_Skim_0.5mm.dxf) on the projecting tabs |
| Bottom upper face | [Four hook seats, 1.1 mm deep](DXF/R06_Bottom_Upper_1.1mm.dxf) and [one sleeve seat, 7 mm deep](DXF/R06_Bottom_Upper_7mm.dxf) |
| Bottom underside | [Eight foot seats, 2 mm deep](DXF/R06_Underside_Feet_2mm.dxf) |

I’ve moved the deck feet out towards the long edges to give the lane a wider stance when someone presses on one side. The foot centres are 14 mm in from either side on both the lane and its base. The four corner feet line up, 40 mm from each end. The other two pairs on the deck sit 48 mm beyond the magnets at 360 and 600 mm. This leaves 12 mm between each sliding groove and the slot for the steel strip.

On the deck, cut the eight seats at X = 14 and 106 mm, Y = 40, 408, 648 and 920 mm. On the bottom sheet, keep the four pairs evenly spaced from 40 to 920 mm. Each groove in the middle sheet runs from 9 mm before its foot centre to 23 mm beyond it for the 14 mm slide. That leaves 5 mm of wood between the groove and the long edge.

The foot seats are 16.4 mm across. The 3M Bumpon SJ6115 feet measure 15.9 × 4.75 mm and project 2.75 mm before compression. Fit eight on the lane, plus eight if making the base.

## Finishing the two pieces

When I lift off the lane, I want to be able to put it straight on the table. I also want all ten magnets and their steel strips to stay enclosed in the base. I’ve kept both 12 mm sheets and added a **1 mm three-ply birch cover**. It stays glued to the middle sheet. The base now measures 25 mm through the wood.

Cut the [120 × 960 mm cover](DXF/R06_Cover_1mm.dxf) from one face. For the narrow fixture use the [160 × 1,000 mm layout](DXF/Registration/R06_Cover_1mm.dxf) instead. Support the thin stock on a flat carrier and secure it across its face. The two optional 6 mm holes in the waste match the narrow jig. Drill those first if needed. Keep all pins clear of the cutter. Cut the thirteen openings before the outline. There’s no flip.

Mark the same end on the cover and the middle sheet. Dry-fit all eight foot openings over the grooves, then check the four hook slots and the centre hole. The grooves are offset along the lane. Turning the cover end for end would partly block them.

Try the assembly on a short sample first. Keep the glue faces bare. Bond the cover flat to the middle sheet and keep glue out of the openings. Fit the hooks and the magnet assemblies from below before closing the base with the bottom sheet. Check the bond around each pocket and test the unsupported lip over each socket for splitting when a tab presses up against it.

Finish the exposed faces and edges of both pieces, including the underside of the deck, the top of the cover and the edges of its openings. Let the finish cure before fitting the feet. Check the slide again with the actual glue lines and finish. The drawings use nominal stock thicknesses.

## Adding the magnetic base

Lower the deck over the four [Z hooks](Review.html#hook), starting 14 mm towards the far end. Slide it back to the marked end. The hooks overlap the deck by 12 mm. The [spring catch](Review.html#catch) rises into the centre hole as the ends line up. Slide the lane clear of the hooks before lifting. The eight feet slide through the cover openings into the 3.5 mm recesses. With 2.75 mm of foot below the deck, that leaves 1.75 mm to the floor of each groove.

- Use four 16 × 1 mm steel strips with 1 mm inside bend radii. See the base STEP for the finished profile. The hook stations are 112, 296, 664 and 848 mm along the centreline. Each heel fits between the sheets in a 24 × 18 mm seat. A finished hook won’t pass straight through the 6 mm slot. Try feeding the upright through from below with the heel already formed. Test a jig for bending the upper lip in place without loading the plywood. Gauge the underside of the lip at 12.25 mm above the cover before bonding the heels into their seats. The model leaves only 0.25 mm above the deck. Try a sample with the actual finish and adjust for stock thickness and the glue line.
- The model uses a [GN 614 spring plunger](https://www.ganternorm.com/de/produkte/3.1-Rasten-Arretieren-Sperren-mit-Bolzen-und-Kugeln/Federnde-Druckstuecke/GN-614-Federnde-Edelstahl-Druckstuecke-zum-Einpressen-mit-Kugel) as a reference. It shows the housing and ball. The spring in the section is schematic. The 18 mm sleeve fits an 18.2 mm bore 20 mm deep at Y = 480 mm. The sleeve is 19.75 mm tall and ends 0.25 mm below the cover. Size the metal insert to the actual plunger fit before bonding it into the base.
- The 10 mm ball projects 3.75 mm into a 10.2 mm hole in the deck. Check that it can retract flush. Test the release force, wear at the hole and the grip of the hooks with a sample before making a full lane. The catch resists sliding. The hooks take the lift.

![Birch cover with eight foot openings, four steel hooks and a spring catch](Magnetic_base_R06.png)

## Lining up the magnets

I’ve put the centres halfway up the middle sheet, **18 mm from the underside of the wood**. With the feet fitted that’s **20.75 mm above the table** before compression. The upper face of the cover sits 27.75 mm above the table. The magnet centres stay level with those in Magnets Tracks and Magnets Juggleboard.

Mark the Y = 0 end before assembly. Line it up with the E end of a Track. Looking down the lane from that end, use the same pole arrangement as Magnets Tracks.

| Edge | Centre positions in mm | Outward pole |
| --- | --- | --- |
| Left | 120, 360, 600, 840 from the marked end | North |
| Right | 120, 360, 600, 840 from the marked end | South |
| Marked end | 60 from the left | North |
| Far end | 60 from the left | South |

### Steel backing strips

I want the shoulders inside the middle layer to take the pull. There’s only 3 mm of plywood along the outer edge. Each magnet sits in front of a wider steel strip. The ends of the strip rest against the two shoulders of a T-shaped opening.

For one lane, cut ten 50 mm lengths of **10 × 3 mm S235 flat steel**. Use ten [20 × 10 × 10 mm N45 magnets](https://www.magnethandel.de/neodym-magnete-20-10-10-mm-n45) with the poles on the 20 × 10 mm faces. Check which 10 mm direction is magnetised before gluing. The 20 mm dimension runs along the edge.

1. Cut a sample in scrap first. Cut the T through the 12 mm middle sheet. The narrow part is 24 mm wide and starts 3 mm from the edge. The shoulders start 13.4 mm from the edge. The crossbar opening is 54 × 3.8 mm. The corners use R1.8 at the front and R1.65 at the back for a 3.175 mm cutter.
2. Deburr the steel. Centre each magnet on the broad face of a strip and bond them together with an adhesive suited to the steel and nickel coating. The model allows 0.2 mm for the bond. Dry-fit each assembly. Both ends of the strip should seat on wood with a nominal 0.2 mm left between the magnet and the thin wall. Measure actual parts and check the glue thickness.
3. Check polarity against a matching lane. Glue the assemblies in place, centred vertically, with 1 mm above and below and 0.8 mm behind a 3 mm strip. The extra room takes up small differences in steel thickness. The cover and bottom sheet close the pockets. Test the bond to the wood and the retention of both parts with the lane off.

Four magnet pairs line up along a long edge, two at a 480 mm offset and one end to end. The magnetic Track and Juggleboard use the same tabs and sockets on both lower sheets. In the Track comparison, the tabs on the Track fit into the right side of the base. The nominal distance between pole faces is 6.4 mm with either a Track or another Domino, before paint. I still need to test the pull, sideways slip, foot compression and magnet retention with the weight of the casing.

**Adult workshop trial only.** Keep loose magnets away from children. [Swallowed magnets can cause severe internal injuries](https://www.cpsc.gov/Safety-Education/Safety-Education-Centers/Magnets). Keep the base out of play until retention has been tested. Stop if anything rattles, the cover cracks or a glue joint opens.

## Rebuild R06

From Projects/Domino-Board/source in the full repository, install the packages in requirements.txt in a Python 3.13 environment. To generate just the registered layouts and diagram, run `python glued.py registration` and check them with `python verify.py registration`. To regenerate Domino and Magnets Base together run `python glued.py`, `python verify.py glued`, `python render.py solo complete magnetic` and `python viewer.py`. The R05 drawings have their own generator, `magnetic.py`. Run `python viewer.py --r05` for the older viewer. The comparison lane uses the Magnets Tracks v2.0 geometry. The standalone ZIP includes a copy.
