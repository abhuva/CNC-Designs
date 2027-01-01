"""Build the stand-alone, offline EigenArts configurator. No orders or payments."""
from pathlib import Path
import base64
import json
import shutil
import struct
import sys

WEB=Path(__file__).resolve().parent
ROOT=WEB.parent
SOURCE=WEB/"shop"
OUT=ROOT/"site/shop"
RENDER=ROOT/"Tools/Rendering"
sys.path[:0]=[str(RENDER),str(ROOT/"Tools/Cord"),str(ROOT/"Tools/DXF")]
import viewer_pages as vp
import lanes
from cord_joint import AXIS, STATIONS, LENGTH, CORD


def encoded(mesh):
    def pack(rows,fmt):
        encode=struct.Struct(fmt).pack
        return base64.b64encode(b"".join(encode(*r) for r in rows)).decode("ascii")
    v,f=mesh
    assert len(v)<65536
    return [pack(v,"<3f"),pack(f,"<3H")]


def assets():
    def model(name):
        return ROOT/"Projects"/("Cord-"+name)/"view.json"
    shared=lanes.scene(model("Domino"),model("Tracks"))
    variants=json.loads((SOURCE/"variants.json").read_bytes())
    for key,name in [("domino","Domino"),("track","Tracks"),("curve","Curved-Tracks"),("pendulum","Pendulum")]:
        d=json.loads(model(name).read_bytes())
        if key=="track":
            d["base"]=[[k,k,c,m] for k,c,m,_,role,*_ in d["models"]["single"] if role!="ball"]
            d["base"] += [[k,k,c,m] for k,c,m,role in shared["rows"]
                          if k=="Tube" and m[1][3]==0]
            d["base"] += [[k,k,c,lanes.shifted(m,-480,0)] for _,k,c,m in json.loads(model("Domino").read_bytes())["base"] if k=="Foot"]
            for k in ("Tube","Foot"):
                d["meshes"][k]=shared["meshes"][k]
            d["travel"]=shared["travel"]
            d["centre"]=next(m[2][3] for _,_,m,_,role,*_ in d["models"]["single"] if role=="ball")
        elif key=="curve":
            d["motion"]=d["motions"][1]
        for unused in ("motions","models","views","roll"):
            d.pop(unused,None)
        extra=variants[key]
        for k in ("square","squareBlock","magnetic","squareCut","cut","Rail","Stop"):
            if k in extra:
                d["meshes"]["opt"+k]=extra.pop(k)
        for i,ink in enumerate(extra.pop("ink")):
            d["meshes"]["ink"+str(i)]=ink
        d["variants"]=extra
        d["meshes"]={k:encoded(v) for k,v in d["meshes"].items()}
        yield key,d


def compact_board():
    """Use the original five-lane assembly including its dowels and pocket heights."""
    source=json.loads((ROOT/"Projects/Juggleboard/v1.0/view.json").read_bytes())
    parts=[]
    balls=[]
    for key,_,pose,_,role,*_ in source["models"]["compact"]:
        if role=="ball":
            balls.append([row[3] for row in pose[:3]])
        else:
            parts.append([key,pose])
    assert len(balls)==5 and min(z for x,y,z in balls)+15>40
    meshes={key:encoded(source["meshes"][key]) for key in dict(parts)}
    width=2*max(y for x,y,z in source["meshes"]["Bottom"][0])
    feet=[[x,y] for x in (-450,450) for y in (-270,270)]
    return dict(meshes=meshes,parts=parts,balls=balls,roll=source["roll"],width=width,feet=feet)


def models():
    data=dict(assets())
    data["board"]=compact_board()
    data["grain"]=vp.plywood_texture()
    data["stations"]=[s-LENGTH/2 for s in STATIONS]
    data["cordHeight"]=AXIS
    data["diameter"]=CORD
    return "const models="+json.dumps(data,separators=(",",":"))+";"


def build():
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"models.js").write_text(models(),encoding="utf8")
    (OUT/"runtime.js").write_text(vp.embedded_three()+"\n"+"\n".join(vp.read(n) for n in ("navigation.js","stage.js","plywood.js")),encoding="utf8")
    for path in (RENDER/"package/LICENSE",ROOT/"Branding/EigenArts.svg",ROOT/"Branding/EigenArts-mark.svg",ROOT/"Tools/Cord/wrap.js",
                 SOURCE/"shop.css",SOURCE/"shop.js",SOURCE/"products.js",SOURCE/"model.js",*(ROOT/"Projects/Cord-Shop").glob("*.webp")):
        shutil.copyfile(path,OUT/path.name)
    page=vp.fill(vp.read(SOURCE/"index.html"),LIGHTING=vp.read("lighting.html"),DISPLAY=vp.read("display.html"),
                 PROJECT='',KEYBOARD=vp.KEYBOARD,GUIDE=vp.GUIDE)
    (OUT/"index.html").write_text(page,encoding="utf8")
    print("Shop preview", OUT/"index.html")


if __name__=="__main__":
    build()
