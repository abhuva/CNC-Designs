from path import *
from shapely.affinity import rotate as turn

def check():
    assert len(items)==sum(counts.values())
    solids=[]
    for (_,k,c,m),group in zip(items,groups):
        if group!='rotor':solids.append(tr.Trimesh(*mesh[k]).apply_transform(m))
    fixed=tr.util.concatenate(solids)
    points=route()
    rotor=tr.Trimesh(*mesh['Rocker'])
    for s in (1,-1):
        xyz=points[:,:3]*np.array([s,1,1])
        _,d,_=tr.proximity.closest_point(fixed,xyz)
        local=np.array([(rotate(-s*a)@np.r_[v,1])[:3] for v,a in zip(xyz,points[:,3])])
        # Every lamination has the same exposed running edge.
        test=np.column_stack([local[:,0],local[:,2]-Z,np.full(len(local),6.)])
        _,r,_=tr.proximity.closest_point(rotor,test)
        print('Side',s,'fixed',d.min(),xyz[d.argmin()],'rocker',r.min(),xyz[r.argmin()])
        assert min(d.min(),r.min())>39.98
    for a in np.linspace(-ANGLE,ANGLE,177):
        q=turn(rock,a,origin=(0,0))
        assert q.bounds[1]+Z>12 and q.bounds[3]+Z<141
        assert max(abs(q.bounds[0]),q.bounds[2])<73
        assert slot.covers(turn(sh.Point(34,6+Z).buffer(4),a,origin=(0,Z)))
    # Reach screening only. No anthropometric or certification assumptions.
    ramp=tr.Trimesh(*mesh['Feed']).apply_transform(feed)
    lid_hole=sh.Point(0,-87).buffer(43)
    assert sh.MultiPoint(ramp.vertices[:,:2]).convex_hull.covers(lid_hole)
    moving=tr.util.concatenate([tr.Trimesh(*mesh[k]).apply_transform(m)
        for (_,k,c,m),g in zip(items,groups) if g=='rotor'])
    for name,(p,q) in zip(('return','inlet'),PROBES):
        v=np.linspace(np.array(p)*1.23-np.array(q)*.23,q,501)
        _,g,_=tr.proximity.closest_point(fixed,v)
        _,r,_=tr.proximity.closest_point(moving,v)
        # Study rods fully clear fixed wood but touch the moving assembly.
        print(name,'D10 rod to rocker, length inside',round(np.linalg.norm(np.subtract(q,p)),1),
              'minimum fixed distance',g.min(),'tip distance',r[-1])
        assert min(g)>5.3 and r[-1]<5
    vr=sum(volumes[k][0]*n for k,n in counts.items() if k.startswith('Rocker') or k=='StopPin')
    for s in [-1,1]:
        moment=0
        for (_,k,_,m),g in zip(items,groups):
            if g!='rotor':continue
            v,centre=volumes[k]
            pos=rotate(s*ANGLE-ANGLE)@m@np.r_[centre,1]
            moment+=v*pos[0]*.00065
        lever=48*math.cos(math.radians(ANGLE))-54*math.sin(math.radians(ANGLE))
        assert moment*s<0
        print('Tilt',s*ANGLE,'rocker g',round(vr*.00065,1),'moment g mm',round(moment,1),
              'seated lever',round(lever,2),'ideal breakaway g',round(abs(moment)/lever,1))
if __name__=='__main__':check()
