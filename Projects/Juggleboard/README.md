# Juggleboard

This is my CNC version of Craig Quat’s classic Juggleboard from Functional Juggling. You can experience juggling on your own or with someone else by rolling balls along the lanes, without having to throw or catch.

**Original idea and measurements** by Craig Quat ([Quatprops](https://www.quatprops.net/)). **CNC design** by Marc Bielert.

![Compact Juggleboard with five stageballs](Overview.png)

[Render](Review.html) · [Design notes](Notes.html) · [Original drawings](DXF/) · [File checks](Originals.json)

In the render, tap a ball to roll it to the opposite pocket. Once it settles, tap it again to send it back. You can also focus the board and press **1–5**, starting with red. **Play pattern** sends the five balls off in turn and repeats the sequence in the other direction. **Stop pattern** lets the balls finish their rolls.

## Compact v1.0

**Cut the Bottom profile twice and the Top profile once** from 12 mm plywood. The three sheets make a 600 × 960 × 36 mm board with five lanes on 120 mm centres.

| Position | Drawing | Slot width along the straight run |
| --- | --- | --- |
| Top | `Juggleboard_v1_Compact_Top.dxf` | 80 mm |
| Middle | `Juggleboard_v1_Compact_Bottom.dxf` | 60 mm |
| Base | `Juggleboard_v1_Compact_Bottom.dxf` | 60 mm |

Align the sheets with four 8 mm wooden dowels and glue the stack together. In the viewer, drag to rotate the board and use **Separate layers** to open a gap of up to 120 mm between adjacent sheets. The displayed gap is for inspection only.

## Maker’s mark

The [close-up](Stamp.png) shows my original EigenArts figure between two pockets. The model shows a 50 mm tall mark recessed 3 mm into the top sheet. The original DXFs don’t include it. The fine tips still need a trial cut.

## Ball clearance

The upper edges of the middle sheet support the ball 24 mm above the table. On the straight runs, an 80 mm stageball drops about 13.54 mm below those edges, leaving **10.46 mm of clearance** under the ball. This assumes a rigid sphere and sharp rail edges. Check the fit with the finished rails and actual balls.

## Drawing history

The original 2021 `Read Me.txt` in the ZIP describes a 24 mm board. This assembly follows Marc’s clarification to use the Bottom profile twice. The original files are unchanged.

Compact v1.0 is the final Juggleboard design. The combined drawing contains both profiles. The separate Top and Bottom files are the original machining layouts.

Marc Bielert published Compact v1.0 on 12 January 2021 under CC BY-SA 4.0.
