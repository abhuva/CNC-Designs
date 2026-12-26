"""Reopen CAM files and check perimeter mitres and path heights."""
from layouts import *
from terrain import MAPS, STEP
import trimesh as tr
import ezdxf
from itertools import combinations
def check():
    for poly,ratio,gap in [(LARGE,1,GAP)]:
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
    print('Profiles match across all six sides. Edge variants in presets',sorted(used))
    files=list((ROOT/'Trail').glob('*.stl')) + list((ROOT/'Edges').glob('*.stl'))
    assert len(files)==len(PORTS)+len(EDGES)
    for f in files:
        m=tr.load_mesh(f)
        assert m.is_volume and np.isfinite(m.vertices).all() and m.bounds[0,2]==0 and m.bounds[1,2]<=90.01,f
        if f.stem in MAPS:
            p = m.vertices[m.vertices[:,2] > 0]
            xy = p[:,:2]
            assert len(p) > 400000, f
            assert np.max(abs(p[:,2] - height(f.stem,xy))) < .002, f
            assert p[:,2].min() == 30 and p[:,2].max() <= 30 + MAPS[f.stem][0] + .001
            # A single, upward-facing top with no folded triangles.
            assert np.all(m.face_normals[m.triangles[:,:,2].min(axis=1)>0,2] > 0)
            print(f.stem, len(p), 'top vertices, pitch', STEP, 'mm, peak', p[:,2].max())
    print(len(files),'watertight course STLs')
    import json, base64
    data = json.loads((ROOT/'assembly.json').read_bytes())
    samples = data['samples']
    for name in MAPS:
        assert np.allclose(height(name, np.array(LARGE.exterior.coords)), 30)
        vertices, faces, _, wide = data['meshes'][name]
        n = len(base64.b64decode(vertices)) // 12
        assert wide == (n >= 65536)
        indices = np.frombuffer(base64.b64decode(faces), dtype='<u4' if wide else '<u2')
        assert indices.max() == n-1 and len(indices) % 3 == 0
        block = tr.load_mesh(ROOT/'Samples'/(name+'.stl'))
        assert block.is_volume and np.allclose(block.extents[:2], 144)
        top = block.vertices[block.vertices[:,2] > 0]
        expected = np.frombuffer(base64.b64decode(samples[name]['z']), dtype='<u2').reshape(301,301)
        ij = np.rint((top[:,:2]+72)/STEP).astype(int)
        assert len(top)==expected.size and np.allclose(top[:,2],expected[ij[:,1],ij[:,0]] / 100)
    print('3 watertight test cuts match the viewer')
    assert len(list((ROOT/'DXF').glob('*.dxf')))==5
    for f in (ROOT/'DXF').glob('*.dxf'):
        doc=ezdxf.readfile(f)
        assert doc.units==4 and not doc.audit().errors,f
        for e in doc.modelspace():
            if e.dxf.layer=='Outside':assert e.closed and sh.Polygon(e.get_points('xy')).is_valid
if __name__=='__main__':check()
