"""Domino Board R06. A glued frame with one-piece rails on a detachable deck."""
import json
import math
import sys
from pathlib import Path

import cadquery as cq

import build as frame
import dock
import registration
import magnetic as base
from magnetic import AXIS, COVER, LENGTH, WIDTH, THICK, RAIL_C, SEAT_R, RAIL_TABS
from motion import Fan
from profiles import SheetPart, path, rect, sheet

SRC = Path(__file__).resolve().parent
if not (SRC / "round_tabs.py").is_file():
    sys.path.insert(0,str(SRC.parents[2] / "Tools/DXF"))
from round_tabs import STATIONS, TAB_RADIUS, FACE_TRIM, edge_joint, skim_bounds

TAB_SKIMS = [rect(*skim_bounds(y)) for y in STATIONS]

PROJECT = SRC.parent
DXF = PROJECT / "DXF"
BASE = PROJECT.parent / "Magnets-Base"
BASE_DXF = BASE / "DXF"
COMBINED = BASE / "With-Domino"


def directory(part):
    if part=="Single_Sheet":
        return COMBINED
    return BASE_DXF if part in ("Bottom","Middle","Cover","Underside_Feet") else DXF
HEIGHT = AXIS + COVER
DEPTH = dock.BASE_HEIGHT+THICK
ROUNDOVER = THICK/2
PAD_WIDTH = 2*RAIL_C-THICK-1
CONTACT = frame.inner + THICK
MOTION = Fan(frame.N,frame.pitch,frame.reach,THICK,base.EAR/2,
             frame.start-CONTACT,HEIGHT-AXIS)


def casing():
    # The rail tips and end panels share the four outside corners.
    lo,hi=AXIS-base.WINDOW[1]/2,AXIS+base.WINDOW[1]/2
    def tongue(x, sign):
        face=x-sign*frame.fit/2
        tip=x+sign*THICK
        return [(face,0),(face,lo,'D'),(tip,lo),(tip,hi),(face,hi,'D'),(face,HEIGHT)]
    tabs=frame.tabs(RAIL_TABS,depths={x:dock.TENON_LENGTH for x in RAIL_TABS})
    left=tongue(frame.inner,-1)
    right=tongue(LENGTH-frame.inner,1)
    edge=path([left[0],*tabs,*right,*reversed(left[1:])],frame.bit)
    seats=[[(x-SEAT_R,AXIS,1),(x+SEAT_R,AXIS,1)] for x in frame.xs]
    rail=SheetPart("Rail",THICK,edge,seats)
    # Cut the sockets as part of the outside contour, open at both sides.
    def notch(sign):
        outer=sign*(RAIL_C+THICK/2)
        inner=sign*(RAIL_C-(THICK+frame.fit)/2)
        low,high=lo-frame.fit/2,hi+frame.fit/2
        return [(outer,0),(outer,low),(inner,low,'D'),(inner,high,'D'),
                (outer,high),(outer,HEIGHT)]
    foot=frame.tabs([0],depths={0:dock.TENON_LENGTH})
    end=SheetPart("Stop",THICK,path([*notch(1),*reversed(notch(-1)),*foot],frame.bit))
    # Leave the top contact edge square. Centre the cheek between the rails.
    cheek=SheetPart("Cheek",THICK,rect(-PAD_WIDTH/2,0,PAD_WIDTH,HEIGHT))
    return rail,end,cheek


def perimeter():
    # The two lower sheets share the same tab and socket profiles.
    corners=rect(0,0,WIDTH,LENGTH,20)
    sockets=[p for x in STATIONS for p in edge_joint(x,width=WIDTH,socket=True)]
    noses=[p for x in reversed(STATIONS) for p in edge_joint(x,width=WIDTH,socket=False)]
    return [*corners[:4],*sockets,*corners[4:],*noses]


def finish_tabs(blank):
    # Only the roof needs clearance. Leave the mating glue faces flat.
    skim=cq.Solid.makeBox(TAB_RADIUS+1,LENGTH,FACE_TRIM,(-TAB_RADIUS-1,0,THICK-FACE_TRIM))
    return blank.cut(skim)


def layers():
    yield SheetPart("Bottom",THICK,perimeter())
    yield SheetPart("Middle",THICK,perimeter(),[*base.magnet_slots(),*dock.openings(False)])
    yield SheetPart("Top",THICK,rect(0,0,WIDTH,LENGTH,20),
                    list(dock.openings(True)))


def mechanism(phase):
    # The card and disc transforms are common to both magnetic lanes.
    parts=base.mechanism(phase,motion=MOTION,caps=False,base_height=dock.BASE_HEIGHT)
    # Both pieces are machined on the +Z side of the flat blank. Turn the
    # opposite copies end for end so their rounded faces also point outwards.
    flip=cq.Location((0,0,0),(0,1,0),180)
    for i,(name,key,colour,loc) in enumerate(parts):
        x,y,_=loc.toTuple()[0]
        if key=="MountRail" and y>0:
            loc=loc*frame.move(LENGTH,0,THICK)*flip
        elif key=="MountStop" and x<LENGTH/2:
            loc=loc*frame.move(0,0,THICK)*flip
        else:
            continue
        parts[i]=(name,key,colour,loc)
    for x in (frame.inner,LENGTH-CONTACT):
        parts.append((f"Cheek_{x}", "Cheek", "Birch", frame.move(x,0,DEPTH)*frame.orient))
    return parts


def round_rim(part):
    """Second operation on the cut blank. Keep the 2D through cuts unchanged."""
    solid=part.solid
    if part.name=="Top":
        face=max(solid.Faces(), key=lambda f:f.Center().z)
        edges=face.outerWire().Edges()
    else:
        # The end panel also carries the last 12 mm of both long edges.
        edges=[e for e in solid.Edges() if math.isclose(e.Center().y,HEIGHT)
               and (math.isclose(e.Center().z,THICK) or (part.name=="Stop" and math.isclose(e.Center().z,THICK/2)))]
    result=solid.fillet(ROUNDOVER,edges)
    assert result.isValid()
    return result


def model():
    stock=list(layers())
    parts,items=base.assembly([*stock[:2],dock.cover(),stock[-1]],sliders=False,dowels=False)
    rail,end,cheek=casing()
    card,disc=base.moving_parts()
    parts.update(Top=round_rim(stock[-1]),Middle=finish_tabs(parts["Middle"]),
                 MountRail=round_rim(rail),
                 MountStop=round_rim(end),Cheek=cheek.solid,
                 MountCard=card.solid,MountDisc=disc.solid)
    dock.machine(parts)
    dock.hardware(parts,items)
    return parts,items,stock,(rail,end,cheek,card,disc)


def sheet_layout(stock,rail,end,cheek,card,disc):
    layout=[]
    y=7
    for part in [*stock,rail,rail]:
        angle=0 if part is rail else 3
        layout.append((part,10,y,angle))
        y+=(part.h if angle==0 else part.w)+7
    layout+=([(card,10+i*164,606+j*106,1) for i in range(5) for j in range(2)] +
            [(end,830,606+i*125,1) for i in range(2)] +
            [(cheek,114+i*620,846,0) for i in range(2)] +
            [(disc,251+i*46,838+j*46,0) for i in range(10) for j in range(2)])
    return layout


def drawings(stock,rail,end,cheek,card,disc):
    DXF.mkdir(exist_ok=True)
    BASE_DXF.mkdir(exist_ok=True,parents=True)
    dock.drawings(BASE_DXF,DXF)
    layout=sheet_layout(stock,rail,end,cheek,card,disc)
    registration.drawings(DXF,BASE_DXF,COMBINED,layout,TAB_SKIMS)
    doc=sheet(COMBINED/"R06_Single_Sheet_12mm.dxf",layout,1000,950)
    base.sheet_preview(doc,COMBINED,"R06")
    solo_drawings(layout)
    for layer in stock:
        # Register every sheet on the same origin. The tabs extend to X=-6.
        sheet(directory(layer.name)/f"R06_{layer.name}_12mm.dxf",[(layer,layer.x0,0,0)],
              WIDTH,LENGTH,min_x=layer.x0)
    sheet(DXF/"R06_Casing_12mm.dxf",
          [(rail,10,10+i*103,0) for i in range(2)] +
          [(end,10+i*125,216,0) for i in range(2)] +
          [(cheek,270+i*78,216,0) for i in range(2)],960,322)
    base.common_drawings(DXF,"R06",card,disc,BASE_DXF)


def solo_drawings(layout):
    from profiles import document, save
    doc=sheet(DXF/"R06_Lane_12mm.dxf",registration.solo_layout(layout),1000,registration.LANE.height)
    base.sheet_preview(doc,PROJECT,"R06",registration.LANE.height)
    layer="Skim_0.5mm"
    skim=document({layer:6})
    for loop in TAB_SKIMS:
        skim.modelspace().add_lwpolyline(loop,format="xyb",close=True,dxfattribs={"layer":layer})
    save(skim,BASE_DXF/"R06_Middle_Tab_Skim_0.5mm.dxf")


def bearing_comparison(card,disc):
    """Compare the same axle, cutter relief and bearing overlap at smaller diameters."""
    from profiles import wire
    rows=[]
    for diameter in (2*base.DISC_R,33,31,29,25):
        sample=disc if not rows else frame.make_disc(radius=diameter/2,ear=base.EAR,stock=THICK)
        rim=wire(sample.loops[0]).distance(wire(sample.loops[1]))
        rows.append(dict(diameter=diameter,rim=round(rim,4),volume=round(sample.solid.Volume(),4)))
    overlap=RAIL_C+THICK/2-(base.BODY/2+frame.stand)
    return dict(card=round(card.solid.Volume(),4),arm=round(card.solid.Center().y,4),
                overlap=overlap,reach=frame.reach,axle=[THICK,base.EAR],rows=rows)


def main():
    parts,items,stock,cuts=model()
    drawings(stock,*cuts)
    MOTION.check()
    print("End angle",math.degrees(MOTION.end))
    frame.parts.update(parts)
    upper=mechanism((frame.N-1)/2)
    fixed,solo=dock.split(items,upper)
    frame.output_step(fixed,"Magnetic_base_R06",BASE)
    frame.output_step(solo,"Domino_Solo_R06",PROJECT)
    frame.output_step(items+upper,"Domino_R06",COMBINED)
    data={"dock":dock.DATA,"meshes":{},"stations":STATIONS,"pitch":base.PITCH,"pivot":DEPTH+AXIS,"cardStock":THICK,"limit":MOTION.end,
          "views":{"magnetic":[[-.55,-1.45,1.15],1600,860,1.12,"Magnetic_base_R06"],
                   "complete":[[-.54,-1.55,1.05],1600,860,1.12,"Domino_R06"]}}
    data["bearing"]=bearing_comparison(*cuts[-2:])
    frame.render_data(data,items,"magnetic")
    frame.render_data(data,upper,"mechanism")
    (SRC/"glued.json").write_text(json.dumps(data,separators=(",",":")),encoding="utf8")


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target",nargs="?",choices=("all","registration"),default="all")
    if parser.parse_args().target=="registration":
        layout=sheet_layout(list(layers()),*casing(),*base.moving_parts())
        registration.drawings(DXF,BASE_DXF,COMBINED,layout,TAB_SKIMS)
    else:
        main()
