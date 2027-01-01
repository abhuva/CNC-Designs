"""Shared plywood outlines and cord hardware for inset mechanisms."""
import cadquery as cq
import ezdxf
import glued as g
import cord_joint as joint
from build import move
from profiles import rect
from round_tabs import STATIONS, edge_joint, FACE_TRIM

b=g.base


def perimeter(*, lower=False):
    corners=rect(0,0,joint.WIDTH,joint.LENGTH,20)
    if not lower:
        return corners
    def edge(y, socket):
        return edge_joint(y,width=joint.WIDTH,socket=socket,play=joint.SOCKET_PLAY)
    return [*corners[:4],*(p for y in STATIONS for p in edge(y,True)),
            *corners[4:],*(p for y in reversed(STATIONS) for p in edge(y,False))]


def drawings(stock,cuts,extra,*,layers=()):
    joint.channels(cuts)
    skim=ezdxf.new("R2010",units=4)
    layer=f"Skim_{FACE_TRIM:g}mm"
    skim.layers.add(layer)
    for outline in g.TAB_SKIMS:
        skim.modelspace().add_lwpolyline(outline,format="xyb",close=True,dxfattribs={"layer":layer})
    skim.saveas(cuts/f"Middle-Tab-Skim-{FACE_TRIM:g}mm.dxf")
    for part in stock:
        doc=ezdxf.new("R2010",units=4)
        for layer in ("Outside","Inside","Feet_2mm",*layers):
            doc.layers.add(layer)
        m=doc.modelspace()
        # Blank coordinates stay registered to the 120 mm rectangle.
        for j,loop in enumerate(part.loops):
            m.add_lwpolyline(loop,format="xyb",close=True,
                dxfattribs={"layer":"Inside" if j else "Outside"})
        if part.name=="Bottom":
            for xy in b.FEET:
                m.add_circle(xy,b.PAD_R,dxfattribs={"layer":"Feet_2mm"})
        extra(part,doc,m)
        doc.saveas(cuts/(part.name+".dxf"))


def fit_tubes(parts, rows):
    parts['Middle']=g.finish_tabs(parts['Middle'])
    parts['Tube']=cq.Solid.makeCylinder(joint.OD/2,120,(0,-60,0),(0,1,0)).cut(
        cq.Solid.makeCylinder(joint.ID/2,122,(0,-61,0),(0,1,0)))
    for i,y in enumerate(joint.STATIONS):
        cutter=cq.Solid.makeBox(128,joint.GROOVE,joint.GROOVE+1,(-4,y-joint.GROOVE/2,joint.FLOOR))
        parts['Middle']=parts['Middle'].cut(cutter).clean()
        rows.append(('Tube_'+str(i),'Tube','Steel',move(y,0,joint.AXIS)))
