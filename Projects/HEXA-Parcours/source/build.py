"""Heightfield meshing and compact indexed viewer data. All STLs in mm."""
import sys, json,base64
import trimesh as tr
from scipy.spatial import Delaunay

from geometry import *
from terrain import MAPS, STEP, PREVIEW

def grid(poly,step):
    lo,bo,hi,to=poly.bounds
    xs=np.arange(lo+step/2,hi,step)
    ys=np.arange(bo+step/2,to,step)
    pts=np.array(np.meshgrid(xs,ys)).reshape(2,-1).T
    return pts[sh.contains_xy(poly.buffer(-.63*step),*pts.T)]
def surface(poly,step,fun):
    # Keep every corner and subdivide long edges to sample the relief there.
    contour=np.array(sh.segmentize(poly,step*.94).exterior.coords)[:-1]
    pts=grid(poly,step)
    # Omit interior samples well inside horizontal flats.
    h=fun(pts)
    keep=np.zeros(len(pts),bool)
    for shift in [[0,2],[0,-2],[2,0],[-2,0]]:
        keep|=abs(fun(pts+np.array(shift)*step)-h)>1e-8
    # Sparse anchors keep triangles local even on long flats.
    p=np.vstack([contour,pts[keep|(np.arange(len(pts))%17==0)]])
    faces=Delaunay(p).simplices
    a,b,c=p[faces].transpose(1,0,2)
    cross=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1])
    f=faces[(cross>1e-8)&sh.contains_xy(poly,*p[faces].mean(axis=1).T)]
    n=len(p)
    side=np.arange(len(contour))
    nxt=np.roll(side,-1)
    floor=np.array(poly.exterior.coords)[:-1]
    ids={tuple(pt):i for i,pt in enumerate(contour)}
    starts=np.array([ids[tuple(pt)] for pt in floor])
    low=np.arange(len(floor))+n
    match=low[np.searchsorted(starts,side,side='right')-1]
    bottom=tr.creation.triangulate_polygon(poly,engine='earcut')[1][:,::-1]+n
    v=np.vstack([np.column_stack([p,fun(p)]),np.column_stack([floor,low*0])])
    t=np.vstack([f,bottom,np.c_[side,match,nxt],np.c_[low,np.roll(low,-1),np.roll(starts,-1)]]).astype(int)
    obj=tr.Trimesh(v,t,process=False)
    assert obj.is_watertight and obj.is_winding_consistent and obj.volume>0,(poly.bounds,len(f),len(t))
    return obj,len(f)
def make(k,draft):
    if k in MAPS:
        return surface(LARGE, PREVIEW if draft else STEP, lambda p:height(k,p))
    if k in EDGES:return surface(finish(EDGES[k]),5 if draft else 2,lambda p:height(k,p))
    return surface(LARGE,5.1 if draft else 1.8,lambda p:height(k,p))
def encode(m,n):
    def pack(a,dtype):return base64.b64encode(np.asarray(a,dtype=dtype).tobytes()).decode()
    index = '<u4' if len(m.vertices) >= 65536 else '<u2'
    return [pack(np.rint(m.vertices*100),'<i4'),pack(m.faces,index),n,index == '<u4']
def sample(k):
    # Same XY lattice and Z function as the centre of the CAM tile.
    # A regular patch needs only its Z coordinates in the offline viewer.
    n = 300
    origin = np.array(LARGE.bounds[:2]) + STEP / 2
    offsets = origin + np.round(-origin / STEP) * STEP
    axis = (np.arange(n+1)-n/2)*STEP
    p = np.array(np.meshgrid(axis,axis)).reshape(2,-1).T + offsets
    z = np.rint(height(k,p)*100).astype('<u2')
    return dict(size=n*STEP, count=n, z=base64.b64encode(z.tobytes()).decode())

def export_samples():
    folder = ROOT / 'Samples'
    folder.mkdir(exist_ok=True)
    for k in MAPS:
        patch = sample(k)
        n = patch['count']
        z = np.frombuffer(base64.b64decode(patch['z']), dtype='<u2') / 100
        axis = np.linspace(-patch['size']/2, patch['size']/2, n+1)
        xy = np.array(np.meshgrid(axis,axis)).reshape(2,-1).T
        grid_ids = np.arange(len(z)).reshape(n+1,n+1)
        a = grid_ids[:-1,:-1].ravel()
        c = a + n + 1
        # Same diagonal as the viewer's PlaneGeometry, going SW to NE.
        rim = np.r_[grid_ids[0,:-1], grid_ids[:-1,-1], grid_ids[-1,:0:-1], grid_ids[:0:-1,0]]
        floor = np.arange(len(rim)) + len(z)
        vertices = np.vstack([np.c_[xy,z], np.c_[xy[rim],floor*0], [0,0,0]])
        nxt, low = np.roll(rim,-1), np.roll(floor,-1)
        faces = np.vstack([np.c_[a,a+1,c+1],np.c_[a,c+1,c],
                           np.c_[rim,floor,nxt],np.c_[floor,low,nxt],
                           np.c_[low,floor,floor*0+len(vertices)-1]])
        solid = tr.Trimesh(vertices, faces, process=False)
        assert solid.is_volume
        solid.export(folder / (k+'.stl'))

def export(draft):
    if not draft:
        export_samples()
    meshes={}
    for k in [*PORTS,*EDGES]:
        m,n=make(k,draft)
        print(k,len(m.faces),round(m.volume/1000,1),flush=True)
        if draft:meshes[k]=encode(m,n)
        else:
            folder='Trail' if k in PORTS else 'Edges'
            m.export(ROOT/folder/(k+'.stl'))
    if draft:
        from layouts import scene
        data=scene()
        data['samples'] = {k:sample(k) for k in MAPS}
        data.update(meshes=meshes,ports=PORTS,pitch=PITCH,steps=STEPS)
        (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
if __name__=='__main__':export('--viewer' in sys.argv)
