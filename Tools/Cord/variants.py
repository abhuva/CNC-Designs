"""Build the shop options from the standalone board and four lane assemblies."""
from pathlib import Path
import json
import math
import sys
import ezdxf
from ezdxf.path import make_path
import numpy as np
import shapely as sh
import trimesh as tr

root=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(root/"Tools/Originals"),str(root/"Tools/DXF")]
from build import slab, polygons, matrix, ball_rise
from shapely.affinity import translate, rotate
from juggleboard_stamp import signature, engraving, detail_drawing, engraved_top, lettering
from magnet_joint import magnet_slots, blocks, HARDWARE
from rolling import Profile, bowl
from cord_joint import GROOVE_FILE, GROOVE_LAYER

ezdxf.options.write_fixed_meta_data_for_testing=True
out=root/"website/shop/variants.json"


def polygon(e):
    return sh.Polygon([(v.x,v.y) for v in make_path(e).flattening(.01,16)])


def profile(folder,name):
    doc=ezdxf.readfile(folder/"DXF"/(name+".dxf"))
    outer,=[polygon(e) for e in doc.modelspace() if e.dxf.layer in ("Outside","Outline")]
    return outer.difference(sh.union_all([polygon(e) for e in doc.modelspace() if e.dxf.layer=="Inside"]))


def subtract(mesh,tools):
    obj=tr.boolean.difference([mesh,*tools],engine="manifold")
    assert obj.is_volume
    return obj


def pack(mesh):
    mesh.remove_unreferenced_vertices()
    return [mesh.vertices.round(5).tolist(),mesh.faces.tolist()]


def drilled(folder,model,track):
    target=folder/"Options"/"Middle-Magnets.dxf"
    with detail_drawing(target,"Through") as drawing:
        for loop in magnet_slots():
            drawing.add_lwpolyline(loop,format="xyb",close=True,dxfattribs={"layer":"Through"})
    doc=ezdxf.readfile(target)
    slots=[polygon(e) for e in doc.modelspace()]
    assert len(slots)==10 and not doc.audit().errors
    # Compare in sheet coordinates. Only the Tracks meshes use assembly coordinates.
    turn=matrix((-480,60,0),z=-90) if track else np.eye(4)
    blank=tr.Trimesh(*model["meshes"]["Middle"])
    cuts=[slab(s,14).apply_translation([0,0,-1]).apply_transform(turn) for s in slots]
    option=subtract(blank,cuts)
    assert abs(blank.volume-option.volume-12*sum(s.area for s in slots))<1,folder
    hardware=[]
    for key,size,setback in HARDWARE:
        for station,y,angle in blocks(setback):
            length,width,h=size
            dx,dy=(width,length) if not angle else (length,width)
            shape=sh.box(60-y-dx/2,station-dy/2,60-y+dx/2,station+dy/2)
            assert sum(s.buffer(.001).covers(shape) for s in slots)==1
            hardware.append([key,[length,width,h],station-480,y,angle])
    return pack(option),hardware


def plain(folder,model,kind):
    if kind=="track":
        top,=[p for p in polygons(folder/"DXF/Top.dxf") if p.bounds==(0,0,120,960)]
        return slab(top).apply_transform(matrix((-480,60,0),z=-90))
    blank=slab(profile(folder,"Top"))
    if kind!="domino":
        return blank
    seats=[slab(polygon(e),3.6).apply_translation([0,0,-1]) for e in
           ezdxf.readfile(folder/"DXF/Top.dxf").modelspace() if e.dxf.layer=="Seats_2.6mm"]
    assert len(seats)==22
    return subtract(blank,seats)


def curve_parts(folder,deck):
    # The unrounded contact changes the height by the difference in rolling radii.
    rail=slab(profile(folder,"Rail"))
    rail.apply_translation([-414,0,0])
    stop=slab(profile(folder,"Stop")).apply_translation([-44,0,0])
    crown=rail.bounds[1,1]
    def seat(mesh,positions):
        cutters=[tr.creation.cylinder(35,10,sections=192,transform=matrix((x,crown-3,-32),x=90))
                 for x in positions]
        return pack(subtract(mesh,cutters))
    assert rail.bounds[0,1]==stop.bounds[0,1]==0
    roll=math.sqrt(40**2-32**2)
    centre=deck+crown-Profile(bowl()).point(382)[0]+roll
    assert centre-40-deck>3
    return dict(Rail=seat(rail,[-382,382]),Stop=seat(stop,[0]),
                motion=Profile(bowl()).motion(40,roll,.01,roll-math.sqrt(40**2-35**2)),
                centre=centre)


def middle_setup(folder):
    # All operations share the upper face. Profile only after the shallow cuts.
    doc=ezdxf.new("R2010",units=4)
    for file in (GROOVE_FILE,"Middle-Tab-Skim-0.5mm","Middle"):
        for entity in ezdxf.readfile(folder/"DXF"/(file+".dxf")).modelspace():
            copy=entity.copy()
            if copy.dxf.layer=="0":
                copy.dxf.layer="Profile_through"
            if copy.dxf.layer not in doc.layers:
                doc.layers.add(copy.dxf.layer)
            doc.modelspace().add_entity(copy)
    dest=folder/"Options"/"Middle-Setup.dxf"
    doc.saveas(dest)
    check=ezdxf.readfile(dest)
    assert not check.audit().errors
    assert sum(e.dxf.layer==GROOVE_LAYER for e in check.modelspace())==2


def board_options():
    """Keep the five curved lanes and full signature from the standalone v2 drawings."""
    folder=root/"Projects/Juggleboard"
    cuts=folder/"Plain"
    def panel(name):
        sheet,=[p for p in polygons(cuts/name) if p.bounds==(0,0,600,960)]
        return rotate(translate(sheet,-300,-480),-90,origin=(0,0))
    top=panel("Top.dxf")
    lower=panel("Plain-Lower.dxf")
    mark=sh.Polygon()
    for path in ezdxf.readfile(cuts/"EigenArts-engrave-3mm.dxf").modelspace():
        mark=mark.symmetric_difference(sh.Polygon([(y-480,300-x) for x,y in path.get_points("xy")]))
    x0,y0,x1,y1=mark.bounds
    # Read the colours from the master, but use the exact DXF contours for both inks.
    orange=lettering(root/"Branding/EigenArts.svg",((x0+x1)/2,(y0+y1)/2),x1-x0,fill="#ff6800")
    groups=[[],[]]
    for stroke in mark.geoms:
        fraction=stroke.intersection(orange).area/stroke.area
        assert fraction<.001 or fraction>.999
        groups[int(fraction>.5)].append(slab(stroke,.12))
    ink=[pack(tr.util.concatenate(group).apply_translation([0,0,12])) for group in groups]
    square=slab(top)
    rounded=engraved_top(top,12,sh.MultiPolygon(),roundover=6)
    square_cut=engraved_top(top,12,mark)
    model=json.loads((folder/"view.json").read_bytes())
    cut=tr.Trimesh(*model["meshes"]["Top"])
    assert abs(rounded.volume-cut.volume-mark.area*3)<1
    assert model["roll"]==ball_rise(lower,top,6,lower)
    print("board checked full signature, both rims and curved rail contact",flush=True)
    return dict(ink=ink, square=pack(square), squareCut=pack(square_cut),
                rounded=pack(rounded), squareRoll=ball_rise(lower,top,0,lower))


def build(kind,name):
    folder=root/"Projects"/("Cord-"+name)
    model=json.loads((folder/"view.json").read_bytes())
    options=folder/"Options"
    options.mkdir(exist_ok=True)
    middle_setup(folder)
    mid,hardware=drilled(folder,model,kind=="track")
    result=dict(magnetic=mid,hardware=hardware)
    face="Block" if kind=="domino" else "Top"
    top=plain(folder,model,kind)
    result["square"]=pack(top)
    normal=tr.Trimesh(*model["meshes"][face])
    if face=="Block":
        top=slab(profile(folder,"End-block-12mm")).apply_translation([0,-24,0])
        result["squareBlock"]=pack(top)
    if kind=="curve":
        result.update(curve_parts(folder,model["deck"]))
    if kind=="track":
        def panel(key):
            plate,=[p for p in polygons(folder/"DXF"/(key+".dxf")) if p.bounds[2:]==(120,960)]
            return rotate(translate(plate,-60,-480),-90,origin=(0,0))
        result["rise"]=ball_rise(panel("Middle"),panel("Top"),0)["rise"]
    # One common E. The Domino mark goes on the end block, clear of the card.
    x=32 if face=="Block" else 20
    mark=signature((x-480,0),26,initial=True)
    engraving(mark,options/"E-engrave-3mm.dxf",half_width=60)
    transform=np.eye(4) if kind=="track" else matrix((480,0,0)) if face=="Block" else matrix((60,480,0),z=90)
    cutters=[slab(s,4).apply_translation([0,0,9]).apply_transform(transform) for s in mark.geoms]
    result["ink"]=[pack(slab(s,.12).apply_translation([0,0,12]).apply_transform(transform)) for s in mark.geoms]
    for key,mesh in [("cut",normal),("squareCut",top)]:
        cut=subtract(mesh,cutters)
        assert abs(mesh.volume-cut.volume-mark.area*3)<1
        result[key]=pack(cut)
    print(kind,"checked 10 magnet seats and both rim options",flush=True)
    return result


if __name__=="__main__":
    variants={k:build(k,n) for k,n in [("track","Tracks"),("domino","Domino"),
                                       ("curve","Curved-Tracks"),("pendulum","Pendulum")]}
    variants["board"]=board_options()
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(variants,separators=(",",":")),encoding="utf8")
