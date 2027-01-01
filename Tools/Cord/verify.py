"""Reimport all four sets of DXFs and check the joint between every pair of lanes."""
from itertools import product
import json
from pathlib import Path
import sys

import ezdxf
from ezdxf.path import make_path
import numpy as np
import shapely as sh
from shapely.affinity import translate

root = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(root/"Tools/Originals"), str(root/"Tools/DXF")]
from build import polygons
from cord_joint import AXIS, GROOVE, OD, ID, CORD, STATIONS, LENGTH, WIDTH, FLOOR, SHEET, GROOVE_FILE, GROOVE_LAYER
from round_tabs import STATIONS as GUIDES, TAB_RADIUS, FACE_TRIM
from cord_joint import SOCKET_PLAY
from rolling import EDGE, PARK, START, POCKET, DEPTH, Profile, bowl


def check_return(rail, model):
    profile = Profile(bowl())
    assert profile.point(PARK)[0] == profile.point(EDGE)[0] > profile.point(START)[0]
    assert profile.point(EDGE)[2] == 0 < profile.point(START)[2]
    # Check the long circular run in the actual DXF, including the offset
    # from ball centre to the unrounded rail outline.
    radius = 960 + np.sqrt(41**2-33**2) - 1
    for x in (-350, -250, -150, 150, 250, 350):
        slice_at_x = rail.intersection(sh.LineString([(414+x,-1),(414+x,150)]))
        rise = radius - np.sqrt(radius**2 - x**2)
        assert abs(slice_at_x.length - (model["low"]+40-(radius-960)-model["deck"]+rise)) < .004
    for x in (0, 828-(414-EDGE)):
        flat = sh.LineString([(x,rail.bounds[3]),(x+414-EDGE,rail.bounds[3])])
        assert rail.boundary.buffer(.001).contains(flat)
    assert np.isclose(model["drop"],profile.point(START)[0])
    assert [trial["loss"] for trial in model["motions"]] == [.005,.01,.02]
    assert np.isclose(model["sink"], np.sqrt(41**2-33**2)-np.sqrt(41**2-(POCKET+1)**2))
    for trial in model["motions"]:
        samples = np.array(trial["travel"])
        start,turn,end = (trial[k]//10 for k in ("release","turn","catch"))
        assert np.allclose(samples[0],samples[-1]) and samples[0,0] == -PARK
        assert samples[start,0] == -START
        assert np.all(np.diff(samples[start:turn+1,0])>0)
        assert np.all(np.diff(samples[turn:end+1,0])<0)
        assert 0 < -samples[end,0] < samples[turn,0] < START
        assert abs(START + samples[end,0] - trial["short"]) < .051
        assert np.isclose(samples[0,1]+model["sink"],profile.point(PARK)[0])
        assert np.all(np.diff(samples[:21,1])>0) and np.all(samples[:21,0]==-PARK)
        assert np.allclose(samples[:21],samples[:-22:-1])
        for x,z,_ in samples[20:-20]:
            assert abs(profile.point(x)[0]-z) < .00001
        for i,j in [(start,turn),(turn,end)]:
            z,s,_ = profile.point(samples[i,0])
            h,t,_ = profile.point(samples[j,0])
            assert abs(z-h-trial["loss"]*abs(s-t)) < .00001


def contours(folder, layer, name):
    doc = ezdxf.readfile(folder / (name+".dxf"))
    assert doc.units == 4 and not doc.audit().errors
    return [sh.Polygon([v.xy for v in make_path(e).flattening(.002, 12)])
            for e in doc.modelspace() if e.dxf.layer == layer]


def check(name):
    folder = root / "Projects" / ("Cord-"+name) / "DXF"
    lanes = []
    for pattern in ("*engrave*.dxf", "*EigenArts*.dxf"):
        assert not list(folder.glob(pattern)), (name, pattern)
    for sheet in ("Middle", "Bottom", "Top"):
        edge=0 if sheet=="Top" else -TAB_RADIUS
        drawing = ezdxf.readfile(folder/(sheet+".dxf"))
        assert not any(layer.dxf.name.startswith("Skim_") for layer in drawing.layers)
        if name == "Tracks":
            parts = polygons(folder/(sheet+".dxf"),underside_width=120 if sheet=="Bottom" else None)
            panel, = [p for p in parts if p.bounds==(edge,0,WIDTH,LENGTH)]
            assert len(panel.interiors)==5
        else:
            outline, = contours(folder,"Outside",sheet)
            holes = contours(folder,"Inside",sheet)
            if name=="Pendulum":
                assert len(holes)==(4 if sheet=="Top" else 0)
                for hole in holes:
                    assert np.allclose([hole.centroid.x,hole.centroid.y],
                                       [13 if hole.centroid.x<60 else 107,353 if hole.centroid.y<480 else 607])
            elif name=="Curved-Tracks":
                hole,=holes
                assert np.allclose(hole.bounds,(15.8,53.8,104.2,906.2) if sheet=="Top" else (28,66,92,894))
            else:
                assert len(holes)==int(name=="Domino" and sheet!="Bottom")
            panel = outline.difference(sh.union_all(holes))
        # Snap floating-point residue at the line/arc joins before comparing edges.
        outline = sh.set_precision(sh.Polygon(panel.exterior), 1e-6)
        assert outline.bounds == (edge,0,WIDTH,LENGTH), (name,sheet,outline.bounds)
        for y in GUIDES:
            line=sh.LineString([(-10,y),(WIDTH+10,y)])
            left,_,right,_=outline.intersection(line).bounds
            assert np.allclose([left,right],[edge,WIDTH+(edge-SOCKET_PLAY if edge else 0)],atol=.001)
        lanes.append(panel)
    assert sh.Polygon(lanes[0].exterior).equals(sh.Polygon(lanes[1].exterior))
    skim=contours(folder,"Skim_0.5mm","Middle-Tab-Skim-0.5mm")
    assert len(skim)==len(GUIDES) and FACE_TRIM==.5
    tabs=lanes[0].intersection(sh.box(-10,0,0,LENGTH))
    assert tabs.difference(sh.union_all(skim)).area<1e-5
    grooves = contours(folder,GROOVE_LAYER,GROOVE_FILE)
    setup = contours(folder.parent/"Options",GROOVE_LAYER,"Middle-Setup")
    assert grooves==setup and len(grooves)==2 and CORD < ID < OD <= GROOVE < SHEET
    assert np.isclose(AXIS,20.8) and np.isclose(AXIS-OD/2,SHEET+FLOOR)
    assert np.isclose(2*SHEET-AXIS-OD/2,.2)
    model=json.loads((folder.parent/"view.json").read_bytes())
    points=np.array(model["meshes"]["Middle"][0])
    along=points[:,0]+LENGTH/2 if name=="Tracks" else points[:,1]
    for groove, station in zip(grooves,STATIONS):
        assert np.allclose(groove.bounds,(-4,station-GROOVE/2,124,station+GROOVE/2))
        assert abs(groove.intersection(lanes[0]).area-120*GROOVE)<1e-5
        assert all(groove.distance(r)>7 for r in lanes[0].interiors)
        assert lanes[2].covers(groove.intersection(lanes[0]).buffer(-.01))
        for wall in (station-GROOVE/2,station+GROOVE/2):
            heights=points[np.isclose(along,wall,rtol=0,atol=.001),2]
            assert np.allclose([min(heights),max(heights)],[FLOOR,SHEET],atol=.001)
    if name=="Pendulum":
        blank, = contours(folder,"Outside","Strip")
        holes = sorted(contours(folder,"Inside","Strip"),key=lambda h:h.centroid.y)
        assert np.allclose(blank.bounds,(0,0,20,250.2),atol=.002)
        assert np.allclose([(h.centroid.x,h.centroid.y) for h in holes],
                           [(10,10),(10,34),(10,240.2)],atol=.002)
        assert np.allclose([h.bounds[2]-h.bounds[0] for h in holes],[5,5,12],atol=.002)
        marks=[e.dxf.start.y for e in ezdxf.readfile(folder/"Strip.dxf").modelspace()
               if e.dxf.layer=="Bend_reference"]
        assert np.allclose(sorted(marks),[52,218.2],atol=.005)
    if name=="Curved-Tracks":
        assert not contours(folder,"Seat_4mm","Bottom")
        assert model["deck"]==2*SHEET and np.isclose(model["low"],27.3649167)
        opening=sh.Polygon(lanes[0].interiors[0])
        assert opening.equals(sh.Polygon(lanes[1].interiors[0]))
        assert opening.equals(contours(folder.parent/"Options","Inside","Middle-Setup")[0])
        feet=[e for e in ezdxf.readfile(folder/"Bottom.dxf").modelspace() if e.dxf.layer=="Feet_2mm"]
        assert len(feet)==8 and np.isclose(min(opening.distance(sh.Point(e.dxf.center.xy))-e.dxf.radius for e in feet),5.8)
        mounts=[m[2][3] for _,k,_,m in model["base"] if k in ("Rail","Stop")]
        assert mounts==[model["deck"]]*4
        slots=contours(folder.parent/"Options","Through","Middle-Magnets")
        assert all(opening.disjoint(s) for s in slots)
        assert len(slots)==10 and slots==contours(folder.parents[1]/"Cord-Tracks/Options","Through","Middle-Magnets")
        rail, = contours(folder,"Outside","Rail")
        assert np.isclose(rail.bounds[2],828)
        section=rail.intersection(sh.LineString([(414,-1),(414,150)]))
        assert 20 < section.length < 20.1
        stop, = contours(folder,"Outside","Stop")
        assert np.isclose(rail.bounds[3],stop.bounds[3])
        drawing=ezdxf.readfile(folder/"Assembled-Seats.dxf")
        circles=[e for e in drawing.modelspace() if e.dxf.layer==f"Pocket_{DEPTH}mm"]
        assert len(circles)==2
        for e,y in zip(circles,(426-PARK,426+PARK)):
            assert e.dxftype()=="CIRCLE" and e.dxf.radius==POCKET
            assert np.allclose(e.dxf.center.xyz,(44,y,0))
        check_return(rail,model)
    if name=="Domino":
        seats = contours(folder,"Seats_2.6mm","Middle")
        assert len(seats)==22 and all(g.distance(s)>35 for g in grooves for s in seats)
    return sh.set_precision(sh.Polygon(lanes[0].exterior), 1e-6)


if __name__=="__main__":
    lanes = [check(name) for name in ("Tracks","Domino","Curved-Tracks","Pendulum")]
    for left,right in product(lanes, repeat=2):
        for offset in (0,480,-480):
            mate=translate(right, WIDTH, offset)
            seam=left.intersection(mate)
            assert seam.area < 1e-6 and seam.length>LENGTH-abs(offset)-40-19*(4-abs(offset)//240), (seam.area,seam.length)
            # Tip and shoulders at half depth, away from the straight contact faces.
            for y in GUIDES:
                if y+offset in GUIDES:
                    nose=mate.intersection(sh.box(WIDTH-8,y+offset-10,WIDTH-3,y+offset+10))
                    assert not nose.is_empty and nose.distance(left)>.90
    print("Both tube passages clear. All sixteen pairs fit flush and half a lane apart.")
