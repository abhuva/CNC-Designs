"""Reopen CAM files and check miniature joints and motif alignment."""
from layouts import *
import trimesh as tr
import ezdxf
from itertools import combinations
def check():
    import json
    pitch = json.loads((ROOT/'assembly.json').read_bytes())['pitch']
    assert np.isclose(pitch, PITCH*S)
    for poly,ratio,gap in [(SMALL,S,MINI_GAP)]:
        cluster=[translate(poly,*(centre(c)*ratio)) for c in [(0,0)]+STEPS]
        distances=[a.distance(b) for a,b in combinations(cluster,2)]
        print('Seven tiles, scale',ratio,'min plan gap',min(distances))
        assert min(distances)>gap-.08
        for i in [2,4]:assert poly.hausdorff_distance(turn(poly,i))<.055
        assert turn(poly,1).intersection(cluster[2]).area>1
    for k in MOTIFS:
        for i in range(6):
            p=np.linspace(-4,4,81)
            x=(A+(61 if i%2==0 else -61))*S
            h=relief(k,turn_points(np.c_[x+p*0,p],i))
            assert np.max(abs(h-(9+2.4*(1-smooth(abs(p)/2.1)))))<.001
    print('Profiles match across all six sides.')
    files=list(ROOT.glob('*/*.stl'))
    assert len(files)==len(MOTIFS)+1
    for f in files:
        m=tr.load_mesh(f)
        assert m.is_volume and np.isfinite(m.vertices).all() and m.bounds[0,2]==0 and m.bounds[1,2]<=11.41,f
    print(len(files),'watertight STLs')
    assert len(list((ROOT/'DXF').glob('*.dxf')))==4
    for f in (ROOT/'DXF').glob('*.dxf'):
        doc=ezdxf.readfile(f)
        assert doc.units==4 and not doc.audit().errors,f
        for e in doc.modelspace():
            if e.dxf.layer=='Outside':assert e.closed and sh.Polygon(e.get_points('xy')).is_valid
if __name__=='__main__':check()
