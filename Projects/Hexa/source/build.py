"""Heightfield meshing and compact indexed viewer data. All STLs in mm."""
import sys, json,base64
import trimesh as tr
from scipy.spatial import Delaunay

from geometry import *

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
    if k=='Blank' or k in MOTIFS:
        return surface(SMALL,.62 if draft else .32,
             lambda p:9+p[:,0]*0 if k=='Blank' else relief(k,p))
    if k in EDGES:return surface(finish(EDGES[k]),5 if draft else 2,lambda p:height(k,p))
    return surface(LARGE,5.1 if draft else 1.8,lambda p:height(k,p))
def encode(m,n):
    def pack(a,dtype):return base64.b64encode(np.asarray(a,dtype=dtype).tobytes()).decode()
    assert len(m.vertices)<65536
    return [pack(np.rint(m.vertices*100),'<i4'),pack(m.faces,'<u2'),n]
def paint(k):
    band=LINES[k].buffer(.85,quad_segs=8).intersection(SMALL)
    obj=tr.util.concatenate([tr.creation.extrude_polygon(p,.04,engine='earcut') for p in sh.get_parts(band)])
    obj.apply_translation((0,0,9))
    return encode(obj,0)
def export(draft):
    meshes={}
    for k in [*PORTS,*EDGES,'Blank',*MOTIFS]:
        m,n=make(k,draft)
        print(k,len(m.faces),round(m.volume/1000,1),flush=True)
        if draft:meshes[k]=encode(m,n)
        else:
            folder='Trail' if k in PORTS else 'Edges' if k in EDGES else 'Patterns'
            m.export(ROOT/folder/(k+'.stl'))
    if draft:
        for k in MOTIFS:meshes[k+'Ink']=paint(k)
        from layouts import scene
        data=scene()
        data.update(meshes=meshes,ports=PORTS,motifs=MOTIFS,scale=S,pitch=PITCH,steps=STEPS)
        (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
if __name__=='__main__':export('--viewer' in sys.argv)
