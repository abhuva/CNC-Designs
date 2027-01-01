"""R06 detachable deck. Flat patterns use X across, Y along the lane."""
import math

import cadquery as cq

import build as frame
from magnetic import LENGTH, WIDTH, THICK, PAD_R, POCKET, LIFT, FOOT_SIDE, FOOT_END, PITCH, RAIL_TABS, mortises
from profiles import SheetPart, document, rect, save, sheet, wire

HOOKS = (112,296,664,848)
TRAVEL = 14
BALL_R, EXPOSURE, HOLE_R = 5, 3.75, 5.1
CENTRE = WIDTH/2
CATCH = LENGTH/2
# Match the four base corners. Put the inner pairs beyond the two middle
# magnets so the full sliding recess clears each 54 mm backing slot.
PAD_OFFSET = CENTRE-FOOT_SIDE
INNER_PADS = (CATCH-PITCH//2+48,CATCH+PITCH//2+48)
PADS = [(x,y) for x in (FOOT_END,*INNER_PADS,LENGTH-FOOT_END)
        for y in (-PAD_OFFSET,PAD_OFFSET)]
SKIN = 1
BASE_HEIGHT = 2*THICK+SKIN
DECK = ("Top","Grip")
DATA = dict(baseHeight=BASE_HEIGHT,skin=SKIN,travel=TRAVEL,r=BALL_R,exposure=EXPOSURE,hole=HOLE_R,hooks=HOOKS)


def circle(x,y,r):
    return [(x-r,y,1),(x+r,y,1)]


def openings(deck):
    offset,length,radius = (-15,18,HOLE_R) if deck else (-3,6,9.1)
    for x in HOOKS:
        yield rect(CENTRE-9,x+offset,18,length,2)
    yield circle(CENTRE,CATCH,radius)


# Sheet, machining face, depth and profiles. Same origin as the through cuts.
GROOVES = [rect(CENTRE-y-9,x-9,18,18+TRAVEL,8.9) for x,y in PADS]
# Blind frame joints, measured from the deck's upper face. Leave room below the tips.
FLOOR = 3
MORTISE_DEPTH = THICK - FLOOR
TENON_LENGTH = MORTISE_DEPTH - 1
POCKETS = [
    ("Top","Upper",MORTISE_DEPTH,list(mortises(RAIL_TABS))),
    ("Bottom","Upper",1.1,[rect(CENTRE-9,x-21,18,24,2) for x in HOOKS]),
    ("Bottom","Upper",7,[circle(CENTRE,CATCH,9.1)]),
    ("Middle","Upper",3.5,GROOVES),
    ("Top","Underside",POCKET,[circle(CENTRE-y,x,PAD_R) for x,y in PADS]),
]


def cover():
    # Bridge the sockets. Keep the T pockets completely inside the bonded base.
    return SheetPart("Cover",SKIN,rect(0,0,WIDTH,LENGTH,20),[*openings(False),*GROOVES])


def band(loop,z,height):
    return cq.Solid.extrudeLinear(wire(loop),[],(0,0,height)).translate((0,0,z))


def machine(parts):
    for key,face,depth,loops in POCKETS:
        z = THICK-depth if face=="Upper" else -1
        parts[key]=parts[key].cut(*(band(loop,z,depth+1) for loop in loops))


def drawings(directory, lane):
    sheet(directory/"R06_Cover_1mm.dxf",[(cover(),0,0,0)],WIDTH,LENGTH)
    for key,face,depth,loops in POCKETS:
        layer=f"Pocket_{depth:g}mm"
        doc=document({layer:4})
        for loop in loops:
            doc.modelspace().add_lwpolyline(loop,format="xyb",close=True,dxfattribs={"layer":layer})
        save(doc,(lane if key=="Top" else directory)/f"R06_{key}_{face}_{depth:g}mm.dxf")


def hardware(parts,items):
    # Section through the 1 mm strip, with 1 mm inside bend radii.
    q=math.tan(math.pi/8)
    lip=BASE_HEIGHT+THICK+.25
    strip=[(-20,11,0),(-1,11,q),(1,13,0),(1,lip-1,-q),(2,lip,0),(15,lip,0),
           (15,lip+1,0),(2,lip+1,q),(0,lip-1,0),(0,13,-q),(-1,12,0),(-20,12,0)]
    parts["Clip"]=band(strip,0,16)
    for x in HOOKS:
        items.append((f"Hook_{x}","Clip","Steel",frame.move(x,8,0)*frame.along))
    # Envelope only. The spring and internal retention are supplied with the catch.
    def cylinder(r,h,z):
        return cq.Solid.makeCylinder(r,h,(0,0,z))
    # Keep the original bottom seat. Lengthen only the sleeve below the plunger.
    rim=BASE_HEIGHT-.25
    parts["Insert"]=cylinder(9,rim-5,5).cut(cylinder(6,19,rim-16.75))
    parts["Body"]=cylinder(6,16,rim-16).cut(cylinder(5.02,16,rim-13.75))
    parts["Ball"]=cq.Solid.makeSphere(BALL_R,angleDegrees1=-90)
    for key,colour,z in [("Insert","Bar",0),("Body","Steel",0),
                         ("Ball","Steel",BASE_HEIGHT+EXPOSURE-BALL_R)]:
        items.append((key,key,colour,frame.move(CATCH,0,z)))
    parts["Grip"]=parts["Foot"]
    for x,y in PADS:
        items.append((f"Grip_{x}_{y}","Grip","Rubber",frame.move(x,y,BASE_HEIGHT-LIFT)))


def split(items,upper):
    fixed=[item for item in items if item[1] not in DECK]
    moving=[item for item in items if item[1] in DECK]+upper
    solo=[(label,key,c,frame.move(0,0,-BASE_HEIGHT)*loc) for label,key,c,loc in moving]
    return fixed,solo
