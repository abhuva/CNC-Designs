# Newton

**Original idea** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

![Newton frame with coloured balls on opposing cords](Overview.png)

[Open the 3D viewer](Review.html) · [Design notes](Notes.html) · [Original drawings](DXF/) · [File checks](Originals.json)

## Inspect the assembly

**Full** shows the assembled frame with the balls, cords, coloured clips, U-bolts, nuts, saddle plates and wooden dowels. Choose **Play** to send a wave through all ten pairs. The wave travels across the five front balls and then along the five on the right. Each time a ball goes down, its partner rises by the same distance on the opposite face.

Choose **Pause** to hold the balls in place. You can also drag a ball up or down. This pauses the wave and highlights the cord that connects the pair.

**Exploded** hides the balls, cords and coloured clips. It separates all 290 remaining parts, including the individual rails and corner braces. The U-bolts and nuts pull away from opposite sides of the drilled face. The ten saddle plates remain visible near the lower panel.

Under **Inspect**, choose **Whole frame**, **Top panel**, **Side panel A** or **Side panel B**. A has two tabs along each of its top and bottom edges. B has three. The tabs on A’s uprights fit into slots in B’s uprights.

Move **Separation** to see how each side’s four rails, four corner braces and 16 dowels fit together. Uncheck **Show hardware & dowels** to see just the woodwork. Scroll to zoom and hold Shift while dragging to pan. **Full** and **Exploded** bring the whole frame back into view.

The top and bottom use the same stack, flipped so the bows face the balls. Each panel has three layers, listed from the outside towards the balls.

| Layer | What to look for |
| --- | --- |
| Cover | The scalloped yellow cover closes the nut pockets and leaves the side tabs exposed. |
| Middle | The gold layer has 20 round Ø35 mm openings for the nuts, five along each edge. |
| Face | Four yellow strips carry 20 pairs of Ø7 mm holes. The two holes in each pair are 14 mm apart, centre to centre. |

Each metal bow is the U-bolt from a wire rope clip. Its legs pass through the face and the nuts sit in the middle layer. The separate saddle plate from the clip joins the ends of the cord into a loop. The viewer represents it with a small metal block on each lower return.

The five loops in each direction cross at different heights.

## Drawing basis

The [four-sided V2 study](DXF/Studies/Newton_Test_v2.dxf) matches the photographed frame's four rows of guides and the two- and three-tab sides. The viewer combines the slots from layer 0 with the Ø35 mm holes from `Layer Unterteil 1` in a single middle layer. The paired holes follow `Layer Unterteil 2`. This is a reconstruction for visual inspection. The original drawing keeps these patterns on separate outlines.

The model measures 968 × 938 × 848 mm overall and assumes 12 mm stock for all three layers. The 104 dowels follow aligned Ø8.2 mm bores. The viewer assumes flush Ø8 mm dowels, 36 mm long through the panels and 24 mm through the sides and braces. The Ø62 mm balls, purchased hardware and cord paths are illustrative. Check actual hardware fit before machining.

## Original cutting sheets

The eight V01 sheets are available as [original DXFs](DXF/) and in [Design notes](Notes.html). The thickness comes from each filename. The counts below cover the closed part profiles on layer 0.

| Sheet | Material thickness | Closed profiles |
| --- | --- | --- |
| 1–6 | 12 mm | 28 |
| 7 | 10 mm | 16 |
| 8 | 6 mm | 4 |

## Development files

The archive also preserves the [combined V01 backup](DXF/Construction/) and [nine test drawings](DXF/Studies/). These are development records, separate from the eight numbered sheets.
