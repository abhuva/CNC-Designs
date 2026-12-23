"""Reopen the delivered files, including STEP bodies and all closed cutting paths."""
from geometry import *
import cadquery as cq
import ezdxf
from ezdxf.path import make_path
from shapely.geometry import Polygon
from itertools import combinations
def check_step(name,n):
    part=cq.importers.importStep(str(ROOT/(name+'.step'))).val()
    solids=part.Solids()
    assert len(solids)==n and part.isValid()
    for a,b in combinations(solids,2):
        if a.distance(b)<1e-5:
            assert a.intersect(b).Volume()<1.e-5
    print(name,len(solids),'solids, all valid, no interference')
    return solids

def run():
    solids=check_step('Curved-Tracks',13)
    check_step('Assembly',14)
    block=cq.Compound.makeCompound(solids)
    bb=block.BoundingBox()
    assert all(abs(a-b)<.0001 for a,b in zip((bb.xlen,bb.ylen,bb.zlen),(L,PITCH,156)))
    rails=[s for s in solids if abs(s.BoundingBox().xlen-884)<.001]
    stops=[s for s in solids if abs(s.BoundingBox().zmax-156)<.001]
    assert len(rails)==len(stops)==2
    for x in [-374,-350,-260,-150,0,90,225,360,374]:
        ball=cq.Solid.makeSphere(BALL,(x,0,height(x)),angleDegrees1=-90)
        for rail in rails:
            assert rail.distance(ball)<1.e-5
            assert rail.intersect(ball).Volume()<.0001
        assert abs(min(s.distance(ball) for s in stops)-(TRAVEL-abs(x)))<.0001
    print('Both running edges and end stops checked. Centre clearance',height(0)-BALL-STOCK)
    mags=[s for s in solids if abs(s.Volume()-pi*4**2*5)<.01]
    steel=next(s for s in solids if abs(s.BoundingBox().ylen-1)<.001)
    assert len(mags)==6
    next_strip=steel.translate((0,PITCH,0))
    assert all(abs(s.distance(next_strip)-1)<1e-5 for s in mags)
    assert block.intersect(block.translate((0,PITCH,0))).Volume()<.0001
    print('Module pitch',PITCH,'six aligned magnets at 1 mm nominal gap')
    counts={'01':17,'02':7,'03':1,'04':5,'05':2}
    for path in sorted(DX.glob('*.dxf')):
        doc=ezdxf.readfile(path)
        assert doc.units==4 and not doc.audit().errors
        m=doc.modelspace()
        if path.name[:2] in counts:
            assert len(m)==counts.pop(path.name[:2])
            for e in m:
                if e.dxftype()=='CIRCLE':
                    assert e.dxf.layer=='Pocket_5p10' and abs(e.dxf.radius-4.1)<1e-8
                else:
                    assert e.closed and Polygon([v.xy for v in make_path(e).flattening(.005,10)]).is_valid
        print('DXF OK',path.name)
    assert not counts
if __name__=='__main__':run()
