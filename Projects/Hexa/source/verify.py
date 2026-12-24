"""Reopen CAM files and check both joint scales, perimeter mitres and path heights."""
from layouts import *
import trimesh as tr
import ezdxf
from itertools import combinations
def check():
    for poly,ratio,gap in [(LARGE,1,GAP),(SMALL,S,MINI_GAP)]:
        cluster=[translate(poly,*(centre(c)*ratio)) for c in [(0,0)]+STEPS]
        distances=[a.distance(b) for a,b in combinations(cluster,2)]
        print('Seven tiles, scale',ratio,'min plan gap',min(distances))
        assert min(distances)>gap-.08
        for i in [2,4]:assert poly.hausdorff_distance(turn(poly,i))<.055
        assert turn(poly,1).intersection(cluster[2]).area>1
    used=set()
    for name,rows in presets.items():
        field={(q,r):(k,t) for q,r,k,t in rows}
        pieces=[place(LARGE,c,2*t) for c,(k,t) in field.items()]
        for cell,i,k in border(field):
            pieces.append(place(finish(EDGES[k]),cell,i))
            used.add(k)
        assert all(p.is_valid for p in pieces)
        d=min(a.distance(b) for a,b in combinations(pieces,2))
        print(name,len(rows),'tiles',len(pieces)-len(rows),'trim min clearance',round(d,3))
        assert d>.50
        for cell,(k,t) in field.items():
            for i in range(6):
                a=PORTS[k].get((i-2*t)%6,0)
                other=neighbour(cell,i)
                j,r=field.get(other,('Plain',0))
                assert PORTS[j].get((i+3-2*r)%6,0)==a,(k,i,j)
    assert used==set(EDGES)
    # Compare every connector with its specified profile along the complete joint.
    for k,ports in PORTS.items():
        for i in range(6):
            p=np.vstack([[[A,-112.5]],side(i%2==0),[[A,112.5]]])
            p=np.asarray(sh.segmentize(sh.LineString(p),.5).coords)
            h=height(k,turn_points(p,i))
            delta=np.max(abs(h-(30+ports.get(i,0)*rail(abs(p[:,1])))))
            assert delta<.001,(k,i,delta)
    for k in MOTIFS:
        for i in range(6):
            p=np.linspace(-4,4,81)
            x=(A+(61 if i%2==0 else -61))*S
            h=relief(k,turn_points(np.c_[x+p*0,p],i))
            assert np.max(abs(h-(9+2.4*(1-smooth(abs(p)/2.1)))))<.001
    print('Profiles match across all six sides. Edge variants in presets',sorted(used))
    files=list(ROOT.glob('*/*.stl'))
    assert len(files)==len(PORTS)+len(EDGES)+len(MOTIFS)+1
    for f in files:
        m=tr.load_mesh(f)
        assert m.is_volume and np.isfinite(m.vertices).all() and m.bounds[0,2]==0 and m.bounds[1,2]<=90.01,f
    print(len(files),'watertight STLs')
    assert len(list((ROOT/'DXF').glob('*.dxf')))==9
    for f in (ROOT/'DXF').glob('*.dxf'):
        doc=ezdxf.readfile(f)
        assert doc.units==4 and not doc.audit().errors,f
        for e in doc.modelspace():
            if e.dxf.layer=='Outside':assert e.closed and sh.Polygon(e.get_points('xy')).is_valid
if __name__=='__main__':check()
