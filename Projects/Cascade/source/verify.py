"""Independent checks for the default build and all nine slope transitions."""
from build import *

def check():
    # Project the two ramp ends into the same local XZ plane as the ball.
    # A full sphere is tested against all faces, including the underside.
    def ramp(row,step,sign,kind):
        solids=[]
        for k,c,m in groups[kind]+groups['fittings']:
            solids.append(tr.Trimesh(*meshes[k]).apply_transform(ramp_pose(row,step,sign)@m))
        for x,r in [(-sign*PIN,row),(sign*PIN,row-step)]:
            for k,c,m in groups['pin']:
                solids.append(tr.Trimesh(*meshes[k]).apply_transform(T(x,0,50+GRID*r)@m))
        return tr.util.concatenate(solids)
    def centre(row,step,sign,x):
        M=ramp_pose(row,step,sign)
        z=math.sqrt(40**2-30**2)
        u=(x-M[0,3]-M[0,2]*z)/M[0,0]
        return (M@[u,0,z,1])[:3]
    assert len(ROWS)==7 and HEIGHT==GRID*26
    # The envelope includes every angle from level to steep. The downstream
    # edge sweeps an arc about the high pin, 36 mm below the running face.
    max_x=parts['Through'][1][0].bounds[2]
    reach=math.hypot(PIN+max_x,36)-PIN
    assert 2*OPEN==848 and reach<OPEN<PIN-12
    assert PIN+7.2<495-EDGE_LENGTH-2  # edge bores miss the rod column
    for name in ('FrontBase','FrontTop','BackBase','BackTop'):
        shape,_,holes=parts[name]
        assert all(abs(x)==PIN and d==14.4 for x,y,d in holes)
        if name.startswith('Front'):
            assert shape.bounds[0]==OPEN
    for name,s in [('Slide',1),('Pivot',-1)]:
        a,_,b,_=parts[name][0].bounds
        for y in (-63,63):
            block=sh.box(s*PIN+a,y-STOCK/2,s*PIN+b,y+STOCK/2)
            assert deck.difference(drop).contains(block)
    print('Clear opening',OPEN*2,'mm, drop-to-post margin at least',round(OPEN-reach,2),'mm')
    for step in (0,1,2):
        M=ramp_pose(47,step,1)
        for x,z in [(-PIN,1366),(PIN,1366-step*GRID)]:
            p=np.linalg.inv(M)@[x,0,z,1]
            assert abs(p[2]+36)<1e-6 and PIN-.001<=abs(p[0])<=PIN+3.2
        upper=ramp(47,step,1,'drop')
        assert upper.bounds[1,2]<1492 and upper.bounds[1,0]<469 and upper.bounds[0,0]>-469
        for other in (0,1,2):
            lower=ramp(40,other,-1,'catch')
            a,b=centre(47,step,1,367),centre(40,other,-1,367)
            pts=np.concatenate([np.linspace(centre(47,step,1,-367),a,151),
                                np.linspace(a,b,101),np.linspace(b,centre(40,other,-1,-367),151)])
            _,dist,_=tr.proximity.closest_point(tr.util.concatenate([upper,lower]),pts)
            assert dist.min()>39.999,(step,other,dist.min(),pts[dist.argmin()])
            print('steps',step,other,'drop',round(a[2]-b[2],2),'min radius',round(dist.min(),3))
    # Closed, countable DXF profiles and hardware in the generated reference CAD.
    for f in DXF.glob('*.dxf'):
        doc=ezdxf.readfile(f)
        assert not doc.audit().errors and doc.units==4
    import cadquery as cq
    obj=cq.importers.importStep(str(ROOT/'Cascade.step'))
    solids=obj.solids().vals()
    assert len(solids)==len(items),len(solids)
    print('Reopened',len(solids),'STEP solids')
    for s,(_,k,_,pose) in zip(solids,items):
        v=np.array(meshes[k][0])@np.array(pose)[:3,:3].T+np.array(pose)[:3,3]
        box=s.BoundingBox()
        assert np.allclose([box.xmin,box.ymin,box.zmin],v.min(axis=0),atol=.2),k
        assert np.allclose([box.xmax,box.ymax,box.zmax],v.max(axis=0),atol=.2),k

if __name__=='__main__':check()
