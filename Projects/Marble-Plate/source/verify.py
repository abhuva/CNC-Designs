"""Run after build.py to check the files as imported, in millimetres."""
from geometry import *
import cadquery as cq
import ezdxf
import numpy as np
import trimesh
from shapely.geometry import Polygon

def loadstep(name, count=1):
    part=cq.importers.importStep(str(ROOT/(name+'.step'))).val()
    assert part.isValid() and len(part.Solids())==count
    return part

def compare(name, height):
    part=loadstep(name)
    mesh=trimesh.load_mesh(ROOT/(name+'.stl'))
    assert mesh.is_volume and mesh.body_count==1 and mesh.is_watertight
    bb=part.BoundingBox()
    assert np.allclose([bb.zmin,bb.zmax],[0.,height],atol=1.e-5)
    assert np.allclose(mesh.extents,[bb.xlen,bb.ylen,bb.zlen],atol=.006)
    assert abs(mesh.volume/part.Volume()-1)<.0002
    print(name,'STEP and STL',mesh.extents.round(3),round(part.Volume(),2),'mm3')
    return part

plate=compare('Marble-Plate',H)
sample=compare('Hand-Test',H-TEST_DROP)
assert abs(plate.BoundingBox().xlen-2*R)<1.e-5
parts=sorted(loadstep('Assembly',6).Solids(),key=lambda x:x.Center().x)
assert abs(parts[0].Volume()-plate.Volume())<.01
for t,ball in zip(TRACKS,parts[1:]):
    r=t['radius']
    assert np.allclose(ball.Center().toTuple(),[r,0,t['ballZ']],atol=1.e-6)
    assert abs(ball.Volume()-4*pi*BALL**3/3)<1.e-5
    for part,drop in [(plate,0),(sample,TEST_DROP)]:
        sphere=ball.translate((0,0,-drop))
        assert part.distance(sphere)<1.e-5
        assert part.intersect(sphere).Volume()<1.e-5
        for radius,height in [(r,t['floor']),(t['left'],t['inner']),(t['right'],t['outer']),
                              (t['left']+WIDTH,t['inner'])]:
            assert part.Faces() and min(f.distance(cq.Vertex.makeVertex(radius,0,height-drop)) for f in part.Faces()) < 1.e-5
    print('R',r,'nominal contact and lip stations OK')
for f in sorted((ROOT/'DXF').glob('*.dxf')):
    d=ezdxf.readfile(f)
    assert d.units==4 and not d.audit().errors
    m=d.modelspace()
    if f.name.startswith('01'):
        line=list(m)[0]
        assert len(m)==1 and line.closed and np.allclose(line.get_points('xyb'),FULL.vertices())
        assert Polygon(FULL.sampled()).is_valid
    elif f.name.startswith('02'):
        assert sorted(c.dxf.radius for c in m)==RADII+[R]
    else:
        assert len(m.query('CIRCLE[layer=="BALL_REF"]'))==10
    print('DXF audit OK',f.name)
assert len(list((ROOT/'DXF').glob('*.dxf')))==3
assert json.loads((ROOT/'shape.json').read_text())==json.loads(json.dumps(parameters()))
print('Verified R01')
