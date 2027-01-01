"""R05 magnetic Domino lane. DXF X goes across the track, Y away from the reference end."""
from pathlib import Path
import sys
import json
import math

import cadquery as cq
from profiles import SheetPart, document, path, rect, save, sheet
import build as frame
from motion import Fan

SRC = Path(__file__).resolve().parent
if not (SRC / "magnet_joint.py").is_file():
    sys.path.insert(0, str(SRC.parents[2] / "Tools/DXF"))
from magnet_joint import BACKER, BLOCK, HARDWARE, POCKET_END, PITCH, blocks, magnet_slots

PROJECT = SRC.parent / "R05"
DXF = PROJECT / "DXF"
WIDTH, LENGTH, THICK = 120, 960, 12
POCKET = 2
PAD_D, PAD_H = 15.9, 4.75
PAD_R = 8.2
LIFT = PAD_H - POCKET
PINS = [(x,y) for x in (27.5, WIDTH-27.5) for y in (65, LENGTH-65)]
FOOT_SIDE, FOOT_END = 14, 40
FEET = [(x,FOOT_END+i*(LENGTH-2*FOOT_END)/3)
        for x in (FOOT_SIDE, WIDTH-FOOT_SIDE) for i in range(4)]


RAIL_TABS = (210, LENGTH/2, LENGTH-210)
# Captive sliders, measured along the assembled lane from the nearer end.
# Positive travel retracts the key towards the centre and releases all three tabs.
KEY_TIP = 21  # Leave 3.8 mm of wood between the stop and end backing pocket.
KEY_TRAVEL = 42-KEY_TIP
KEY_THICK, KEY_Z = 11.6, 12.3
STEM, HEAD = 18, 98
MOUTH = RAIL_TABS[0]+frame.tabwidth/2
HEAD_START = KEY_TIP+200  # Keep the existing 234 mm sliders.
HEAD_END = HEAD_START+34
FINGER = HEAD_START+2
HOOK_DEPTH = 3*THICK  # Both rail hooks and end tabs finish flush underneath.
RAMP, RISE, SEAT = 14, .6, 24
BEARING = THICK+.2
LOCATOR_DEPTH = 2*THICK - 2  # 10 mm engagement in the middle sheet, 2 mm tip clearance.
END_TABS = (frame.inset+THICK/2, LENGTH-frame.inset-THICK/2)
DROP = 6  # Lift the end panel to pass the cap hooks, then lower it flush with the rails.
# The rail split runs through the centre of the bearing. Keep the card
# pitch, reach, side play and stop rise. Use the actual stock for contact.
AXIS, COVER = 30, 30
DISC_R, SEAT_R = 19.5, 20
EAR = 14
RAIL_C = 42
BODY = 2*(RAIL_C-THICK/2-frame.sideplay)
DISC_C = BODY/2+frame.stand+frame.disc_t/2
SPAN = DISC_C+frame.disc_t/2
WINDOW = (AXIS,37)  # centre and clear tongue height before fit allowance
STOP_HEIGHT = AXIS+56
MOTION = Fan(frame.N,frame.pitch,frame.reach,THICK,EAR/2,
             frame.start-frame.inner,STOP_HEIGHT-AXIS)


def mirror_profile(points):
    """Complete a symmetric outline from its lower edge, left to right."""
    return [*points, *((x,-y,*r) for x,y,*r in reversed(points))]


def guide():
    # The stem passes through the short panel. Merge that mortise with
    # the guide so the cutter follows one closed contour per end.
    neck = STEM/2+.4
    wall = HEAD/2+.5
    a, b = frame.inset-.3, frame.inner+.3
    half = frame.tabwidth/2+.3
    start = MOUTH-frame.tabwidth-3
    return path(mirror_profile([
        (KEY_TIP,-neck,1.75),(a,-neck,1.75),(a,-half,'D'),(b,-half,'D'),
        (b,-neck,2),(start,-neck,3),(start,-wall,3),
        (HEAD_END+KEY_TRAVEL,-wall,2)]),frame.bit)


def at_ends(loop):
    # Rotate into DXF coordinates. The second guide is turned 180 degrees.
    for sign in (1,-1):
        yield [(WIDTH/2-sign*y, x if sign==1 else LENGTH-x, bulge) for x,y,bulge in loop]


def mortises(stations, ends=True):
    for station in stations:
        for sign in (-1,1):
            yield frame.slot(WIDTH/2+sign*RAIL_C,station,THICK,frame.tabwidth)
    if ends:
        for station in END_TABS:
            yield frame.slot(WIDTH/2,station,frame.tabwidth,THICK)


def bottom_mortises():
    return list(mortises((RAIL_TABS[0],RAIL_TABS[-1])))


def rail_tabs():
    # Inward-facing mouths let the key travel out towards the end panel.
    x = MOUTH
    z = BEARING-3*THICK
    near = [(x-frame.tabwidth,0,'D'),(x-frame.tabwidth,-HOOK_DEPTH),
            (x,-HOOK_DEPTH),(x,z-RISE),(x-RAMP,z),(x-SEAT,z,'D'),
            (x-SEAT,-THICK+frame.fit,'D'),(x,-THICK+frame.fit),(x,0,'D')]
    centre = frame.tabs([LENGTH/2],depths={LENGTH/2:LOCATOR_DEPTH})
    far = [(LENGTH-x,y,*detail) for x,y,*detail in reversed(near)]
    return near + centre + far


def locking_key(travel=0):
    """Extend the trailing edge for a swept clearance check."""
    shoulder = HEAD_START-22-KEY_TIP
    wing = HEAD_START-KEY_TIP
    outline = path(mirror_profile([
        (0,-STEM/2,3),(shoulder,-STEM/2,5),(shoulder,-27,4),
        (wing,-27,4),(wing,-HEAD/2,4),(HEAD_END-KEY_TIP+travel,-HEAD/2,4)]))
    centre = FINGER-KEY_TIP
    return SheetPart("Key",KEY_THICK,outline,[[(centre-12,0,1),(centre+12,0,1)]])


LEAF_HEIGHT, LEAF_GAP = 19, .15
LEAVES = {i: (frame.xs[i]+frame.xs[i+1])/2 for i in (1,4,7)}
CAP_TRAVEL = 36


def ginkgo(x,gap):
    from math import atan2, cos, pi, radians, sin, sqrt, tan
    # Tangent arcs, millimetres. The crown and outer corner share a tangent,
    # then a second arc connects that corner to the flare above the neck.
    NECK, HALF_WIDTH = 7, 17
    ROOT, FLARE, TIP, CROWN = 2, 4, 3, 48
    angle = radians(35)
    cx = HALF_WIDTH-TIP
    cy = LEAF_HEIGHT-CROWN+sqrt((CROWN-TIP)**2-cx**2)
    ux,uy = cos(angle), -sin(angle)
    sx,sy = NECK+FLARE-FLARE*ux, ROOT-FLARE*uy
    dx,dy = cx-sx,cy-sy
    # Distance from the large flank arc centre to the tip centre is its radius + TIP.
    flank = (dx**2+dy**2-TIP**2)/(2*(dx*ux+dy*uy+TIP))
    fx,fy = sx+flank*ux,sy+flank*uy
    theta = atan2(cy-fy,fx-cx)
    beta = atan2(cy-LEAF_HEIGHT+CROWN,cx)
    assert 0 < angle < theta < pi/2
    assert min(ROOT,FLARE-gap,flank-gap,TIP,CROWN)>frame.bit/2

    # Right to left. Offset the arcs along their normals so the curved
    # shoulders clear each other. Move the root fillet onto the flat seam.
    half = [
        (NECK+ROOT+gap,0,-pi/2),
        (NECK+gap,ROOT,-angle),
        (sx+gap*ux,sy+gap*uy,angle-theta),
        (cx+(TIP+gap)*cos(theta),cy-(TIP+gap)*sin(theta),theta+beta),
        (cx+(TIP+gap)*cos(beta),cy+(TIP+gap)*sin(beta),pi-2*beta),
    ]
    pts=[(x+a,AXIS+b,tan(sweep/4)) for a,b,sweep in half]
    pts.extend((x-half[i][0],AXIS+half[i][1],tan(half[i-1][2]/4) if i else 0)
               for i in reversed(range(len(half))))
    return pts


def casing():
    joint = dict(drop=DROP,pivot=AXIS,cover=COVER,bearing=SEAT_R,window=WINDOW)
    def leaves(gap):
        return {i:ginkgo(x,gap) for i,x in LEAVES.items()}
    rail = frame.side(False, lower_tabs=rail_tabs(), joints=leaves(0), **joint)
    cap = frame.side(True, joints=leaves(LEAF_GAP), **joint)
    end = frame.endwall(WIDTH-2, [-RAIL_C,RAIL_C], [0], STOP_HEIGHT,
                        depths={0:HOOK_DEPTH},window=WINDOW)
    window = rect(-(STEM+1.2)/2,-2*THICK-.2,STEM+1.2,THICK+.45,'D',frame.bit)
    return rail, cap, SheetPart("Stop",THICK,end.loops[0],[*end.loops[1:],window])


def moving_parts():
    return (frame.paddle(body=BODY,span=SPAN,ear=EAR,foot=EAR/2,stock=THICK),
            frame.make_disc(radius=DISC_R,ear=EAR,stock=THICK))


def mechanism(phase, *, motion=MOTION, caps=True, base_height=2*THICK):
    parts = frame.assembly(True, [phase], rings=False, motion=motion,
                           pivot=AXIS,rail_c=RAIL_C,disc_c=DISC_C)
    keys = {"Rail":"MountRail", "Cap":"MountCap", "Stop1":"MountStop",
            "Card":"MountCard", "Disc":"MountDisc"}
    return [(label, keys.get(key,key), color, frame.move(0,0,base_height)*loc)
            for label,key,color,loc in parts if key != "Base1" and "Border" not in key
            and (caps or key != "Cap")]


def sheets():
    perimeter = rect(0,0,WIDTH,LENGTH,20)
    holes = [[(x-4.15,y,1), (x+4.15,y,1)] for x,y in PINS]
    access = rect(204,-16,56,32,14)  # Existing bottom slot, centred at 232 mm.
    yield SheetPart("Bottom",THICK,perimeter,[*holes,*at_ends(access),*bottom_mortises()])
    yield SheetPart("Middle",THICK,perimeter,[
        *holes,*mortises((LENGTH/2,),ends=False),*at_ends(guide()),*magnet_slots()])
    yield SheetPart("Top",THICK,perimeter,[*holes,*mortises(RAIL_TABS)])


def assembly(layers, *, sliders=True, dowels=True, magnets=True):
    from build import move
    recesses = [cq.Solid.makeCylinder(PAD_R, POCKET, (x,y,0)) for x,y in FEET]
    solids = dict(Magnet=cq.Solid.makeBox(*BLOCK, tuple(-d/2 for d in BLOCK)),
                  Backer=cq.Solid.makeBox(*BACKER,tuple(-d/2 for d in BACKER)),
                  Pin=cq.Solid.makeCylinder(4, 3*THICK),
                  Foot=cq.Solid.makeCylinder(PAD_D/2, PAD_H))
    items = []

    def add(key, color, loc):
        items.append((f"{key}_{len(items):02}", key, color, loc))

    turn = cq.Location((0, WIDTH/2, 0), (0,0,1), -90)
    z=0
    for layer in layers:
        solids[layer.name] = layer.solid.cut(*recesses) if layer.name=="Bottom" else layer.solid
        add(layer.name, "Birch", move(0,0,z)*turn)
        z+=layer.depth
    if sliders:
        solids["Key"] = locking_key().solid
        for x,angle in ((KEY_TIP,0),(LENGTH-KEY_TIP,180)):
            add("Key", "Hub", cq.Location((x,0,KEY_Z),(0,0,1),angle))
    for key, _, depth in (HARDWARE if magnets else ()):
        color = "Steel" if key == "Magnet" else "Bar"
        for x,y,angle in blocks(depth):
            add(key, color, cq.Location((x,y,1.5*THICK), (0,0,1), angle))
    for x,y in (PINS if dowels else []):
        add("Pin", "Hub", move(y,WIDTH/2-x,0))
    for x,y in FEET:
        add("Foot", "Rubber", move(y,WIDTH/2-x,-LIFT))
    return solids, items


def svg_contour(entity,fill,line):
    """Preserve the DXF arcs in the top-down drawing."""
    pts=list(entity.get_points("xyb"))
    commands=[f"M{pts[0][0]:g} {pts[0][1]:g}"]
    for (x,y,b),(X,Y,_) in zip(pts,pts[1:]+pts[:1]):
        if b:
            r=math.hypot(X-x,Y-y)*(1+b*b)/(4*abs(b))
            commands.append(f"A{r:g} {r:g} 0 {int(abs(b)>1)} {int(b>0)} {X:g} {Y:g}")
        else:
            commands.append(f"L{X:g} {Y:g}")
    return f'<path fill="{fill}" stroke="{line}" d="{" ".join(commands)}Z"/>'


def sheet_preview(doc, project=PROJECT, revision="R05", height=950):
    """Draw the saved cutting contours in plan, preserving the DXF arc bulges."""
    count = len(doc.modelspace().query('LWPOLYLINE[layer=="Outside"]'))
    face=", inside face up" if revision=="R05" else ""
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 950">',
           f'<title>{revision} · {count} parts on 1000 × 950 mm plywood{face}</title>',
           '<rect width="1000" height="950" fill="#f3efe6"/>',
           '<g stroke-width="1.6" stroke-linejoin="round" transform="translate(0 950) scale(1 -1)">']
    inks = {"Outside":("#d7e8e1","#1d6059"),"Inside":("#f3efe6","#1d6059")}
    for entity in doc.modelspace():
        svg.append(svg_contour(entity,*inks[entity.dxf.layer]))
    svg.extend(['</g>','<g fill="#173f3b" font-family="sans-serif" font-size="21" text-anchor="middle">'])
    for x,y,label in [(104,34,"1,000 × 950 mm"),(882,34,"12 mm plywood"),
                      (490,641,"Top"),(490,768,"Middle"),(490,895,"Bottom")]:
        svg.append(f'<text x="{x}" y="{y}">{label}</text>')
    if height != 950:
        svg = [s.replace("950",str(height)) if i < 4 or "mm</text>" in s else s
               for i,s in enumerate(svg) if "Middle</text>" not in s and "Bottom</text>" not in s]
    (project/f"{revision}_Single_Sheet.svg").write_text("\n".join([*svg,"</g></svg>"]),encoding="utf8",newline="\n")


def single_sheet(layers, rail, cap, end, key, card, disc):
    """The bottom is the first strip, rotated clockwise. Leave 7 mm between rows."""
    layout = ([(layer,10,10+i*127,3) for i,layer in enumerate(layers)] +
              # Face the leaves into the opposite bearing cutouts.
              [(rail,10,391,0),(rail,10+frame.pitch/2,460,2)] +
              [(cap,10,552+i*37,0) for i in range(2)] +
              [(card,10+i*164,626+j*106,1) for i in range(5) for j in range(2)] +
              [(end,830,626+i*125,1) for i in range(2)] +
              [(key,10,838,0),(key,720,838,2)] +
              [(disc,251+i*46,838+j*46,0) for i in range(10) for j in range(2)])
    dest=DXF/"R05_Single_Sheet_12mm.dxf"
    doc=sheet(dest,layout,1000,950)
    sheet_preview(doc)


def test_pair(disc):
    """Two adjoining bearing seats and one leaf for a test cut in scrap."""
    def sample(upper):
        mid=80
        y=AXIS+COVER if upper else 0
        arc=1 if upper else -1
        left,right=mid-frame.pitch/2,mid+frame.pitch/2
        loop=[(0,y,0),(2*mid,y,0),(2*mid,AXIS,0),
              (right+SEAT_R,AXIS,arc),(right-SEAT_R,AXIS,0),
              *ginkgo(mid,LEAF_GAP if upper else 0),
              (left+SEAT_R,AXIS,arc),(left-SEAT_R,AXIS,0),(0,AXIS,0)]
        return SheetPart('Cap' if upper else 'Rail',THICK,loop)
    sheet(DXF/"R05_Ginkgo_Test_12mm.dxf",
          [(sample(False),8,8,0),(sample(True),8,65,0),
           (disc,176,8,0),(disc,176,55,0)],224,102)


def draw(layers, rail, cap, end, key, card, disc):
    DXF.mkdir(exist_ok=True)
    test_pair(disc)
    single_sheet(layers, rail, cap, end, key, card, disc)
    for layer in layers:
        sheet(DXF/f"R05_{layer.name}_12mm.dxf", [(layer,0,0,0)], WIDTH, LENGTH)
    sheet(DXF/"R05_Casing_12mm.dxf",
          [(rail,10,8+i*92,0) for i in range(2)] +
          [(cap,10,192+i*37,0) for i in range(2)] +
          [(end,10+i*134,272,0) for i in range(2)] +
          [(key,290+i*248,272,0) for i in range(2)], 960,402)
    common_drawings(DXF,"R05",card,disc)


def common_drawings(directory,revision,card,disc,feet_dir=None):
    sheet(directory/f"{revision}_Cards_12mm.dxf",
          [(card,8+i*108,8+j*166,0) for i in range(5) for j in range(2)],550,340)
    sheet(directory/f"{revision}_Discs_12mm.dxf",
          [(disc,8+i*46,8+j*46,0) for i in range(10) for j in range(2)],470,100)
    doc = document({"Pocket_2mm":4})
    for x,y in FEET:
        doc.modelspace().add_circle((x,y), PAD_R, dxfattribs={"layer":"Pocket_2mm"})
    save(doc, (feet_dir or directory)/f"{revision}_Underside_Feet_2mm.dxf")


def main():
    from build import parts, output_step, render_data
    layers = list(sheets())
    rail, cap, end = casing()
    key = locking_key()
    card, disc = moving_parts()
    draw(layers, rail, cap, end, key, card, disc)
    solids, items = assembly(layers)
    parts.update(solids, MountRail=rail.solid, MountCap=cap.solid, MountStop=end.solid,
                 MountCard=card.solid, MountDisc=disc.solid)
    output_step(items, "Magnetic_base", PROJECT)
    MOTION.check()
    phase = (frame.N-1)/2
    upper = mechanism(phase)
    output_step(items + upper, "Domino_R05", PROJECT)
    data = {"meshes":{}, "drop":DROP, "keyTravel":KEY_TRAVEL, "frameLift":HOOK_DEPTH+4,
            "capTravel":CAP_TRAVEL,
            "pivot":3*THICK+AXIS, "cardStock":THICK, "limit":MOTION.end, "views":{"magnetic":[[-.55,-1.45,1.15],1600,860,1.12,"Magnetic_base"]}}
    render_data(data, items, "magnetic")
    render_data(data, upper, "mechanism")
    data["views"]["complete"] = [[-.54,-1.55,1.05],1600,860,1.12,"Domino_R05"]
    (SRC/"magnetic.json").write_text(json.dumps(data, separators=(",",":")), encoding="utf8")


if __name__ == "__main__":
    main()
