"""Cord Curved Tracks. Local X along the lane, origin under the low point. mm."""
import json
import math
from pathlib import Path
import sys
from itertools import combinations

import cadquery as cq
import ezdxf
from ezdxf.path import make_path
from shapely.geometry import Polygon

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/"Projects/Domino-Board/source"), str(ROOT/"Tools/DXF")]
import deck
from rolling import EDGE, START, PARK, POCKET, DEPTH, STOP, Profile, bowl
import build as frame
from profiles import SheetPart, path, rect
from cord_joint import LENGTH, SHEET as T

FOLDER = ROOT/"Projects/Cord-Curved-Tracks"
CUTS = FOLDER/"DXF"
BALL, ROUND = 40, 1
DECK = 2*T  # Rail glue face, measured from the plywood underside.
FIT = .2
END = STOP+T
CURVE = Profile(bowl())
# The two lower frames meet the inside of the rails. Ball heights use the glue face.
straight = json.loads((FOLDER.parent/"Cord-Tracks/view.json").read_bytes())
CENTRE, = [pose[2][3] for _,_,pose,_,role,_ in straight["models"]["single"] if role=="ball"]
HALF = round(math.sqrt(BALL**2-straight["roll"]["rollingRadius"]**2),6)
OUTER = HALF+T
NORMAL = math.sqrt((BALL+ROUND)**2-(HALF+ROUND)**2)
LOW = CENTRE-NORMAL+ROUND
OFFSET = NORMAL-ROUND
ROLL = BALL*NORMAL/(BALL+ROUND)
CROWN = LOW+CURVE.point(EDGE)[0]
SINK = NORMAL-math.sqrt((BALL+ROUND)**2-(POCKET+ROUND)**2)
assert HALF == STOP-PARK and DEPTH > SINK+1


def height(x):
    return CENTRE+CURVE.point(x)[0] - (SINK if abs(x)==PARK else 0)


def profiles():
    # Offset along the surface normal, including the inside R1 roundover.
    top = [(x+OFFSET*math.sin(a), CENTRE+z-OFFSET*math.cos(a), a)
           for x,z,_,a,_ in CURVE.breaks]
    peak = top[-1][1]
    assert math.isclose(top[-1][0],EDGE)
    arcs = [(x,z,u,v,math.tan((a-b)/4)) for (x,z,a),(u,v,b) in zip(top,top[1:])]
    rail = [(-STOP,0,0),(STOP,0,0),(STOP,peak,0)]
    rail += [(u,v,k) for x,z,u,v,k in reversed(arcs)]
    rail += [(-x,z,k) for x,z,u,v,k in arcs]
    rail += [(-EDGE,peak,0),(-STOP,peak,0)]
    stop = path([(-OUTER,0),(OUTER,0),(OUTER,CROWN,3),(-OUTER,CROWN,3)])
    return SheetPart("Rail",T,rail),SheetPart("Stop",T,stop)


def seat(solid, stations):
    # Local +Y is up. +Z runs from the inside face to the outside of each wall.
    for x in stations:
        cutter = cq.Solid.makeCylinder(POCKET, DEPTH+1,
                                      (x,CROWN-DEPTH,-HALF), (0,1,0))
        solid = solid.cut(cutter).clean().Solids()[0]
    # Fillet the scallops and the adjoining inside edges as a single chain.
    edges = [e for e in solid.Edges() if abs(e.Center().y-CROWN)<1e-5
             and e.Center().z < T/2]
    return solid.fillet(ROUND,edges)


def pocket_drawing():
    # Looking down on the rails and stops, origin at their outside corner.
    doc = ezdxf.new("R2010",units=4)
    m = doc.modelspace()
    doc.layers.add("Reference_only",color=8)
    doc.layers.add(f"Pocket_{DEPTH}mm")
    for outline in [rect(0,0,2*OUTER,T), rect(0,END+STOP,2*OUTER,T),
                    rect(0,T,T,2*STOP), rect(T+2*HALF,T,T,2*STOP)]:
        m.add_lwpolyline(outline,format="xyb",close=True,dxfattribs={"layer":"Reference_only"})
    for y in (END-PARK,END+PARK):
        m.add_circle((OUTER,y),POCKET,dxfattribs={"layer":f"Pocket_{DEPTH}mm"})
    doc.saveas(CUTS/"Assembled-Seats.dxf")


def assembly():
    lower=rect(60-HALF,LENGTH/2-STOP,2*HALF,2*STOP,8)
    upper=rect(60-OUTER-FIT,LENGTH/2-END-FIT,2*(OUTER+FIT),2*(END+FIT),3)
    sheets=[SheetPart(k,T,deck.perimeter(lower=k!="Top"),[upper if k=="Top" else lower])
            for k in ("Bottom","Middle","Top")]
    deck.drawings(sheets,CUTS,lambda *_: None)
    parts,rows=deck.b.assembly(sheets,sliders=False,dowels=False,magnets=False)
    parts["Top"]=deck.g.round_rim(sheets[-1])
    deck.fit_tubes(parts,rows)
    rail,stop=profiles()
    pocket_drawing()
    for part in (rail,stop):
        doc=ezdxf.new("R2010",units=4)
        doc.layers.add("Outside")
        part.draw(doc.modelspace(),0,0,layer="Outside")
        doc.saveas(CUTS/(part.name+".dxf"))
    # Smooth the inside contact and the exposed outer lip independently.
    def arc(solid,z):
        # OCC follows the complete tangent chain, including the flats.
        return max((e for e in solid.Edges() if e.geomType()=="CIRCLE"
                    and abs(e.Center().z-z)<1e-5),key=lambda e:e.Length())
    inner=seat(rail.solid,[-PARK,PARK])
    parts["Rail"]=inner.fillet(3,[arc(inner,T)])
    # Leave the glue faces flat.
    rim=[e for e in stop.solid.Edges() if abs(e.Center().z-T)<1e-5 and e.Center().y>.01]
    parts["Stop"]=seat(stop.solid.fillet(4,rim),[0])
    origin=frame.move(LENGTH/2,0,DECK)
    for i in (0,1):
        turn=cq.Location((0,0,0),(0,0,1),180*i)
        side=frame.move(0,-HALF,0)*cq.Location((0,0,0),(1,0,0),90)
        end=frame.move(STOP,0,0)*frame.orient
        rows.append(("Rail_"+str(i),"Rail","Birch",origin*turn*side))
        rows.append(("Stop_"+str(i),"Stop","Birch",origin*turn*end))
    return parts,rows


def verify(parts,rows):
    for file in CUTS.glob("*.dxf"):
        d=ezdxf.readfile(file)
        assert d.units==4 and not d.audit().errors
        for e in d.modelspace():
            if e.dxftype()=="CIRCLE":
                continue
            assert e.closed and Polygon([v.xy for v in make_path(e).flattening(.005,12)]).is_valid
    solids={n:parts[k].located(loc) for n,k,_,loc in rows}
    top, = [solids[n] for n,k,_,loc in rows if k=="Top"]
    middle, = [solids[n] for n,k,_,loc in rows if k=="Middle"]
    probe=cq.Solid.makeBox(2*STOP-16,2*HALF-1,3*T+2,(LENGTH/2-STOP+8,-HALF+.5,-1))
    for obj in solids.values():
        assert obj.distance(probe)>.49
    for name,obj in solids.items():
        if name.startswith(("Rail","Stop")):
            assert abs(obj.BoundingBox().zmin-DECK)<1e-5
            assert obj.distance(middle)<1e-5 and obj.distance(top)>FIT-.001
    for obj in solids.values():
        assert obj.isValid() and len(obj.Solids())==1
    for (a,x),(b,y) in combinations(solids.items(),2):
        if x.distance(y)<1e-5:
            assert x.intersect(y).Volume()<1e-5,(a,b)
    stations = {0, 90, 150, 230, 305, START, EDGE, PARK-16, PARK}
    stations.update(round(x,8) for x,*_ in CURVE.breaks)
    for x in sorted(stations | {-x for x in stations}):
        sphere=cq.Solid.makeSphere(BALL,(LENGTH/2+x,0,DECK+height(x)),angleDegrees1=-90)
        assert sphere.distance(top)>3
        for name,obj in solids.items():
            distance=obj.distance(sphere)
            if name.startswith("Rail"):
                assert distance<1e-5 and obj.intersect(sphere).Volume()<1e-5,(name,x,distance)
            elif name.startswith("Stop"):
                if abs(x)==PARK and distance<1e-5:
                    assert obj.intersect(sphere).Volume()<1e-5
                else:
                    assert distance>1e-5
            else:
                assert distance>1,(x,name,distance)
        if abs(x)==PARK:
            assert min(solids["Stop_"+str(i)].distance(sphere) for i in (0,1))<1e-5
            # At seated height, either sideways or lengthwise movement needs lift.
            for dx,dy in ((1,0),(-1,0),(0,1),(0,-1)):
                moved=sphere.translate((dx,dy,0))
                assert any(obj.intersect(moved).Volume()>.01 for name,obj in solids.items()
                           if name.startswith(("Rail","Stop")))
    assert abs(height(0)-CENTRE)<1e-7
    assert height(EDGE)>height(START)>height(PARK)>CENTRE
    assert abs(height(EDGE)-height(PARK)-SINK)<1e-6
    print("Z at centre and stop",DECK+CENTRE,DECK+height(PARK),"low point",DECK+CENTRE-BALL,"seat depth",SINK)


def section():
    # Sections across the two minima. Coordinate origin at the lower wood face.
    y = 110-CENTRE
    contact = (HALF+ROUND)*BALL/(BALL+ROUND)
    z = y+ROLL
    pocket = math.sqrt(BALL**2-(CENTRE-24)**2)
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 181">
<rect width="300" height="181" rx="6" fill="#faf8ef"/>
<g fill="#183c39" font-family="system-ui,sans-serif" text-anchor="middle" font-size="7">
<text x="77" y="13">Cord Tracks · pocket</text>
<text x="223" y="13">Curved lane · centre</text>
<defs><g stroke="#996533" stroke-width=".34">
<g id="straight" fill="#efcb99" stroke="#996533" stroke-width=".34">
<path d="M{pocket} 110H60V98H{pocket}Z M{pocket} 98H60V86H{pocket}Z"/>
<path d="M40 86V80Q40 74 46 74H54Q60 74 60 80V86Z"/>
</g>
<g id="curve" fill="#efcb99" stroke="#996533" stroke-width=".34">
<path d="M32 110H60V122H32Z M32 122H60V134H32Z M44.2 110V98H54Q60 98 60 104V110Z"/>
<path d="M32 110v{-LOW+1}a1 1 0 0 1 1 -1h8a3 3 0 0 1 3 3V110Z" fill="#d39155"/>
</g></g>
<circle id="ball" r="40" cy="{y}" fill="#f3c64c" stroke="#b98415" stroke-width=".45"/>
</defs><g transform="translate(77 {DECK})"><use href="#straight"/><use href="#straight" transform="scale(-1 1)"/><use href="#ball"/>
<circle cx="{pocket}" cy="86" r="1.25"/><circle cx="{-pocket}" cy="86" r="1.25"/></g>
<g transform="translate(223 0)">
<use href="#curve"/><use href="#curve" transform="scale(-1 1)"/><use href="#ball"/>
<circle cx="{contact}" cy="{z}" r="1.25"/><circle cx="{-contact}" cy="{z}" r="1.25"/></g>
<path d="M60 {y+40+DECK}H154 M146 {y+40}H240 M150 {y+40}v{DECK}" stroke="#11685a" stroke-dasharray="2 1" stroke-width=".6"/>
<text x="150" y="99">{DECK} mm</text>
<path d="M17 134H283" stroke="#996533" stroke-width=".35"/>
<text x="77" y="159">{CENTRE-BALL:.2f} mm above the underside</text>
<text x="223" y="159">{DECK+CENTRE-BALL:.2f} mm above the underside</text>
<text x="150" y="172" font-size="5.5">Ø80 mm · dots mark rail contact · feet omitted</text>
</g></svg>"""
    (FOLDER/"Low.svg").write_text(svg,encoding="utf8",newline="\n")


def return_diagram(trial):
    """Side elevation at the left stop. The front rail hides part of each ball."""
    def xy(x,z):
        return f"{440-x:.3f} {194-z:.3f}"

    flat = 194-(height(EDGE)-OFFSET)
    outline = [f"M26 {flat} H{440-EDGE}"]
    for x,z,_,a,r in reversed(CURVE.breaks[:-1]):
        point = xy(x+OFFSET*math.sin(a),CENTRE+z-OFFSET*math.cos(a))
        radius = abs(r+OFFSET)
        outline.append(f"A{radius} {radius} 0 0 {int(r<0)} {point}")
    returned = -trial['travel'][trial['catch']//10][0]
    circles = []
    for x, label, tx, ty, color, fill in [
            (PARK,"Rest",42,22,"#915319","#ffe2a2"),
            (START,"Let go",88,13,"#13756a","none"),
            (returned,"First return",155,28,"#345397","none")]:
        u,v = 440-x,194-height(x)
        circles.append(f"""<g stroke="{color}" fill="{color}">
<circle cx="{u}" cy="{v}" r="{BALL}" fill="{fill}" stroke-width="1" stroke-dasharray="{'none' if x==PARK else '3 1.8'}"/>
<path d="M{tx} {ty+4} L{u} {ty+15} V{v}" fill="none" stroke-width=".65"/>
<circle cx="{u}" cy="{v}" r="1.5"/><text x="{tx}" y="{ty}" stroke="none">{label}</text></g>""")
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 210 200">
<rect width="210" height="200" fill="#faf8ef" rx="5"/>
<g font-family="system-ui,sans-serif" font-size="7.5" font-weight="600" text-anchor="middle">
{''.join(circles)}
<g fill="#eac18a" stroke="#996533" stroke-width=".6">
<path d="M14 194V{198-CROWN}Q14 {194-CROWN} 18 {194-CROWN}H26V194Z"/>
<path d="{' '.join(outline)} V194H26Z"/>
</g>
<path d="M26 {flat}H82" stroke="#915319" stroke-width="1.7"/>
<text x="54" y="{flat+12}" fill="#653b16">56 mm flat</text>
<text x="105" y="180" fill="#183c39" font-size="7">Return at {trial['loss']*100:g}% rolling resistance</text></g></svg>"""
    (FOLDER/"Return.svg").write_text(svg,encoding="utf8",newline="\n")


def build():
    ezdxf.options.write_fixed_meta_data_for_testing=True
    CUTS.mkdir(exist_ok=True,parents=True)
    parts,rows=assembly()
    verify(parts,rows)
    section()
    frame.parts.update(parts)
    motions = [CURVE.motion(BALL,ROLL,q,SINK) for q in (.005,.01,.02)]
    return_diagram(motions[1])
    data=dict(meshes={},sink=SINK,deck=DECK,low=DECK+CENTRE-BALL,drop=height(START)-CENTRE,motions=motions)
    frame.render_data(data,rows,"base")
    (FOLDER/"view.json").write_text(json.dumps(data,separators=(",",":")),encoding="utf8")
    frame.output_step(rows,"Cord-Curved-Tracks",FOLDER)
    solid=cq.importers.importStep(str(FOLDER/"Cord-Curved-Tracks.step")).val()
    assert solid.isValid() and len(solid.Solids())==len(rows)
    assert math.isclose(solid.Volume(),sum(parts[k].Volume() for _,k,_,_ in rows),rel_tol=1e-6)
    print("Checked STEP, all DXFs, both stops and both running contacts.")


if __name__=="__main__":
    build()
