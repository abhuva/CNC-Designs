"""Cord Pendulum R01. Coordinates in mm. X runs along the lane, Z from the plywood underside."""
from itertools import combinations
import json
import math
from pathlib import Path
import sys

import cadquery as cq
import ezdxf
from ezdxf.path import make_path
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"Projects/Domino-Board/source"), str(ROOT/"Tools/DXF")]
import deck
import build as frame
from profiles import SheetPart, rect
from cord_joint import LENGTH, WIDTH

FOLDER = ROOT/"Projects/Cord-Pendulum"
CUTS = FOLDER/"DXF"
MID = LENGTH/2
PIVOT, ARM, RADIUS = 464, 380, 36
FRAME_Y = 47
FOOT = 127
ANGLE = 58
LIMIT = 72
move = frame.move


def circle(x,y,r):
    return [(x-r,y,1),(x+r,y,1)]


def base():
    # The slot ends run 3.2 mm past each tenon to clear the cutter radius.
    slots = [rect(x-6.2,y-22.2,12.4,44.4,3)
             for x in (WIDTH/2-FRAME_Y,WIDTH/2+FRAME_Y) for y in (MID-FOOT,MID+FOOT)]
    stock = [SheetPart(name,12,deck.perimeter(lower=name!="Top"),slots if name=="Top" else [])
             for name in ("Bottom","Middle","Top")]
    deck.drawings(stock,CUTS,lambda *_: None)
    parts, rows = deck.b.assembly(stock,sliders=False,dowels=False,magnets=False)
    parts["Top"] = deck.g.round_rim(stock[-1])
    deck.fit_tubes(parts,rows)
    return parts, rows


# Depth runs down from the spindle. The two virtual bend intersections
# locate the sloping section. The neutral line runs halfway through the stock.
UPPER, LOWER, BEND_R = 22, 186, 11
OUTER_Y, INNER_Y = 33, 6
BEND = math.atan2(OUTER_Y-INNER_Y, LOWER-UPPER)
TANGENT = BEND_R*math.tan(BEND/2)
BEND_LENGTH = BEND_R*BEND
BEND_MARKS = (UPPER-TANGENT+BEND_LENGTH/2,
              UPPER+math.hypot(LOWER-UPPER,OUTER_Y-INNER_Y)-3*TANGENT+1.5*BEND_LENGTH)
EXTRA = BEND_MARKS[1]+BEND_LENGTH/2-TANGENT-LOWER
PINS = (204,228)
STEM_START, SHOULDER, STEM_END = 192, 240, 392
STEM_R = 8


def bent_strip():
    # Extrude the exact two offset arcs on each face across the strip width.
    # Rotate depth to -Z and trim the tips and holes on the two parallel lands.
    c,s = math.cos(BEND),math.sin(BEND)
    t,b = TANGENT,math.tan(BEND/4)
    a,d = UPPER,LOWER
    u,v = OUTER_Y,INNER_Y
    end = PINS[-1]+10
    section = [(-10,u+1,0),(a-t,u+1,-b),(a+t*c+s,u-t*s+c,0),
               (d-t*c+s,v+t*s+c,b),(d+t,v+1,0),(end,v+1,0),
               (end,v-1,0),(d+t,v-1,-b),(d-t*c-s,v+t*s-c,0),
               (a+t*c-s,u-t*s-c,b),(a-t,u-1,0),(-10,u-1,0)]
    blank = SheetPart("Section",20,section).solid
    blank = blank.rotate((0,0,0),(0,1,0),90).translate((-10,0,0))
    trim = cq.Solid.makeBox(20,40,PINS[-1],(-10,0,-PINS[-1])).fuse(
        cylinder(10,0,40),cylinder(10,0,40).translate((0,0,-PINS[-1])))
    part = blank.intersect(trim).cut(cylinder(6,0,40))
    for z in PINS:
        part = part.cut(cylinder(2.5,0,40).translate((0,0,-z)))
    return part.clean()


def stem():
    # Two opposite flats receive the parallel lower ends of the strips.
    rod = cq.Solid.makeCylinder(STEM_R,STEM_END-STEM_START,(0,0,-STEM_END))
    for y in (5,-15):
        rod = rod.cut(cq.Solid.makeBox(20,10,SHOULDER-STEM_START+1,(-10,y,-SHOULDER)))
    for z in PINS:
        rod = rod.cut(cylinder(2.5,-10,20).translate((0,0,-z)))
    return rod


def profiles():
    # One open arch cut twice. Two 38 x 11 tongues under the feet.
    outer = [(90,36,0),(FOOT-19,36,0),(FOOT-19,25,0),(FOOT+19,25,0),
             (FOOT+19,36,0),(164,36,0),(26,PIVOT,1),(-26,PIVOT,0),
             (-164,36,0),(-FOOT-19,36,0),(-FOOT-19,25,0),(-FOOT+19,25,0),
             (-FOOT+19,36,0),(-90,36,0),(-16,378,-1),(16,378,0)]
    arch = SheetPart("Frame",12,outer,[circle(0,PIVOT,8.1)])
    length = PINS[-1]+EXTRA
    strip = SheetPart("Strip",2,[(-10,-length,1),(10,-length,0),(10,0,1),(-10,0,0)],
                      [circle(0,0,6)]+[circle(0,-z-EXTRA,2.5) for z in PINS])
    for part in (arch,strip):
        doc=ezdxf.new("R2010",units=4)
        for layer in ("Outside","Inside"):
            doc.layers.add(layer)
        part.draw(doc.modelspace(),0,0)
        if part is strip:
            doc.layers.add("Bend_reference",color=3)
            for station in BEND_MARKS:
                y=length+10-station
                doc.modelspace().add_line((0,y),(20,y),dxfattribs={"layer":"Bend_reference"})
        doc.saveas(CUTS/(part.name+".dxf"))
    formed = bent_strip()
    assert math.isclose(formed.Volume(),strip.solid.Volume(),rel_tol=1e-7)
    return arch.solid, formed


def cylinder(r,y,span):
    return cq.Solid.makeCylinder(r,span,(0,y,0),(0,1,0))


def mechanism(parts,rows):
    parts["Frame"],parts["Strip"] = profiles()
    # These are fitting envelopes. Threads, bearing fit and bonds need trials.
    parts["Bush"] = cylinder(8,41,12).fuse(cylinder(11,39,2)).cut(cylinder(6.1,38,16))
    parts["Spindle"] = cylinder(6,-53.5,107).cut(cylinder(3,-54,108))
    # Spacers locate the strips between the flanges, leaving 0.5 mm each side.
    parts["Spacer"] = cylinder(8,-32,64).cut(cylinder(6,-33,66))
    parts["Collar"] = cylinder(8,34,4.5).cut(cylinder(6,33,7))
    parts["Cap"] = cylinder(9,53.5,4).fuse(cylinder(3,43.5,10))
    sphere = cq.Solid.makeSphere(RADIUS,angleDegrees1=-90)
    socket = cq.Solid.makeCylinder(STEM_R,RADIUS+STEM_END-ARM+1,(0,0,ARM-STEM_END))
    parts["Bob"] = sphere.cut(socket)
    parts["Stem"] = stem()
    parts["Pin"] = cylinder(2.5,-7,14).fuse(cylinder(5,-9,2),cylinder(5,7,2))
    hinge = move(MID,0,PIVOT)
    bob = move(MID,0,PIVOT-ARM)
    swing = [("Spindle","Spindle","Steel",hinge),("Spacer","Spacer","Bar",hinge),
             ("Bob","Bob","Amber",bob),("Stem","Stem","Bar",hinge)]
    for i,z in enumerate(PINS):
        swing.append((f"Pin_{i}","Pin","Steel",move(MID,0,PIVOT-z)))
    upright = cq.Location((0,0,0),(1,0,0),90)
    for i,side in enumerate((-1,1)):
        turn = cq.Location((0,0,0),(0,0,1),180 if side<0 else 0)
        rows.append((f"Frame_{i}","Frame","Birch",move(MID,side*FRAME_Y+6,0)*upright))
        rows.append((f"Bush_{i}","Bush","Bar",hinge*turn))
        swing.append((f"Collar_{i}","Collar","Bar",hinge*turn))
        swing.append((f"Cap_{i}","Cap","Bar",hinge*turn))
        swing.append((f"Strip_{i}","Strip","Steel",hinge*turn))
    return swing


def verify(parts,rows,swing):
    for file in CUTS.glob("*.dxf"):
        d=ezdxf.readfile(file)
        assert d.units==4 and not d.audit().errors
        for e in d.modelspace():
            if e.dxf.layer=="Bend_reference":
                assert file.stem=="Strip" and e.dxftype()=="LINE"
            elif e.dxftype()!="CIRCLE":
                assert e.closed and Polygon([v.xy for v in make_path(e).flattening(.005,12)]).is_valid
    fixed={("Top" if k=="Top" else n):parts[k].located(loc) for n,k,_,loc in rows}
    moving={n:parts[k].located(loc) for n,k,_,loc in swing}
    for obj in [*fixed.values(),*moving.values()]:
        assert obj.isValid() and len(obj.Solids())==1
        box=obj.BoundingBox()
        assert box.ymin>=-WIDTH/2-1e-5 and box.ymax<=WIDTH/2+6+1e-5
    for (a,x),(b,y) in combinations({**fixed,**moving}.items(),2):
        bx,by=x.BoundingBox(),y.BoundingBox()
        if any(getattr(bx,d+"max")<getattr(by,d+"min")-1e-6 or
               getattr(by,d+"max")<getattr(bx,d+"min")-1e-6 for d in "xyz"):
            continue
        if x.distance(y)<1e-5:
            assert x.intersect(y).Volume()<1e-5,(a,b)
    # Rotation about Y preserves width. Only the spindle and end caps pass
    # through or beyond the bushings. All three are coaxial solids of revolution.
    for name,obj in moving.items():
        if name.startswith("Collar"):
            assert max(abs(obj.BoundingBox().ymin),abs(obj.BoundingBox().ymax))<=38.5001
            continue
        if name.startswith("Cap") or name=="Spindle":
            continue
        bb=obj.BoundingBox()
        assert max(abs(bb.ymin),abs(bb.ymax))<=37.0001
    gap = PIVOT-ARM-RADIUS-36
    lateral = FRAME_Y-6-RADIUS
    assert gap==12 and lateral==5 and ARM-RADIUS-SHOULDER==104
    assert moving["Stem"].distance(moving["Bob"])<1e-6
    for i in range(2):
        strip = moving[f"Strip_{i}"]
        assert strip.distance(moving["Stem"])<1e-6
        assert strip.distance(moving["Bob"])>100
        assert strip.distance(moving["Spindle"])<1e-6
        for j in range(2):
            assert strip.distance(moving[f"Pin_{j}"])<1e-6
    for angle in (-LIMIT,-ANGLE,-30,0,30,ANGLE,LIMIT):
        turn=cq.Location((MID,0,PIVOT),(0,1,0),angle)*move(-MID,0,-PIVOT)
        for name,obj in moving.items():
            placed=obj.moved(turn)
            bb=placed.BoundingBox()
            assert bb.xmin>0 and bb.xmax<LENGTH and bb.zmin>=36+gap-1e-5,(name,angle,bb.zmin)
            if name=="Bob":
                # The blind socket shifts the centre of mass off the sphere centre.
                centre = turn * move(MID,0,PIVOT-ARM)
                assert abs(centre.toTuple()[0][0]-(MID-ARM*math.sin(math.radians(angle))))<.001
                assert placed.distance(fixed["Top"])>=gap-1e-5
                assert all(placed.distance(fixed[f"Frame_{i}"])>=lateral-1e-5 for i in (0,1))
    print(f"Checked the Y, {gap} mm under the ball and {lateral} mm to the frames.")
    print(f"Strip {PINS[-1]+20+EXTRA:.3f}, bends {math.degrees(BEND):.3f} degrees at {BEND_MARKS}")


def diagram():
    a=math.radians(ANGLE)
    reach=ARM*math.sin(a)
    drop=ARM*math.cos(a)
    deck_y=PIVOT-36
    gap=deck_y-ARM-RADIUS
    # Draw the side elevation in pivot coordinates at 1 SVG unit per mm.
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="-500 -65 1000 565" role="img" aria-labelledby="title">
<title id="title">Pendulum at both catches and at the bottom of the swing</title>
<rect x="-500" y="-65" width="1000" height="565" fill="#faf8f1"/>
<g fill="#e1ceb1" stroke="#ad9374" stroke-width="2">
<rect x="-480" y="{deck_y}" width="960" height="36" rx="6"/>
<path d="M-164 {deck_y} L-26 0 A26 26 0 0 1 26 0 L164 {deck_y} H90 L16 86 A16 16 0 0 0 -16 86 L-90 {deck_y}Z"/>
</g>
<g fill="none" stroke="#2b5961" stroke-width="3">
<path d="M{-reach} {drop} A{ARM} {ARM} 0 0 0 {reach} {drop}" stroke-dasharray="9 7"/>
<path d="M{-reach} {drop} L0 0 L{reach} {drop} M0 0V{ARM}" stroke-width="8"/>
<path d="M{-reach} -12 H-46 M46 -12 H{reach} M{-reach} -23 V{drop} M{reach} -23 V{drop}" stroke-width="2"/>
<path d="M{-103*math.sin(a)} {103*math.cos(a)} A103 103 0 0 0 0 103"/>
<path d="M0 {deck_y-gap/2} l175 -78 h35" stroke-width="2"/>
</g>
<g fill="#f58938" stroke="#b6551a" stroke-width="3">
<circle cx="{-reach}" cy="{drop}" r="{RADIUS}"/><circle cx="{reach}" cy="{drop}" r="{RADIUS}"/>
<circle cy="{ARM}" r="{RADIUS}" fill="#f8d7af"/>
</g>
<g fill="#18383e" font-family="system-ui,sans-serif" font-size="29" text-anchor="middle" font-weight="600">
<circle r="10"/>
<text y="-29">{2*reach:.0f} mm</text><text x="-84" y="146">{ANGLE}°</text>
<text x="226" y="{deck_y-gap/2-70}" text-anchor="start">{gap} mm gap</text>
</g></svg>
"""
    (FOLDER/"Swing.svg").write_text(svg,encoding="utf8",newline="\n")


def build():
    ezdxf.options.write_fixed_meta_data_for_testing=True
    CUTS.mkdir(exist_ok=True,parents=True)
    parts,rows=base()
    swing=mechanism(parts,rows)
    verify(parts,rows,swing)
    diagram()
    frame.parts.update(parts)
    data=dict(meshes={},pivot=PIVOT,length=ARM,angle=ANGLE,limit=LIMIT)
    frame.render_data(data,rows,"base")
    frame.render_data(data,swing,"moving")
    (FOLDER/"view.json").write_text(json.dumps(data,separators=(",",":")),encoding="utf8")
    frame.output_step(rows+swing,"Cord-Pendulum",FOLDER)
    solid=cq.importers.importStep(str(FOLDER/"Cord-Pendulum.step")).val()
    assert solid.isValid() and len(solid.Solids())==len(rows+swing)
    assert math.isclose(solid.Volume(),sum(parts[k].Volume() for _,k,_,_ in rows+swing),rel_tol=1e-6)


if __name__=="__main__":
    build()
