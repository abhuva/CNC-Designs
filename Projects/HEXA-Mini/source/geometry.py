"""HEXA Mini R01. XY in millimetres. Side 0 faces east, sides run anticlockwise."""
from pathlib import Path
import math
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate, scale
ROOT=Path(__file__).resolve().parents[1]
A=225*math.sqrt(3)/2
PITCH=2*A
S=60/450
MINI_GAP=.22
N=np.array([(math.cos(i*math.pi/3),math.sin(i*math.pi/3)) for i in range(6)])
STEPS=[(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)]
def neighbour(cell,i):
    a,b=STEPS[i%6]
    return cell[0]+a,cell[1]+b
def centre(cell):
    return PITCH*(cell[0]*N[0]+cell[1]*N[1])
def turn(p,i):
    return rotate(p,60*i,origin=(0,0))
def place(p,cell,i=0):
    return translate(turn(p,i),*centre(cell))

# Close the two internal corners with a radius before splitting the profile.
tongue=sh.union_all([sh.box(-40,-80,0,80),sh.box(-12,-17,34,17),sh.Point(34,0).buffer(27,quad_segs=48)])
tongue=tongue.buffer(6.7,quad_segs=22).buffer(-6.7,quad_segs=22).intersection(sh.box(-1,-55,70,55))
def turn_points(p,i):
    a,b=N[i]
    return np.asarray(p)@np.array([[a,b],[-b,a]])
def profile():
    q=sh.orient_polygons(tongue)
    coords=list(q.exterior.coords)[:-1]
    j=max(range(len(coords)),key=lambda i:coords[i][0])
    coords=coords[j:]+coords[:j]
    cut=next(i for i,(x,y) in enumerate(coords) if x<-.5)
    return np.array([(x,y) for x,y in coords[cut:]+coords[:cut] if x>-.001 and abs(y)<40])
key=profile()
assert key[0,1]<0<key[-1,1] and np.max(np.abs(key[[0,-1],0]))<.001
def side(male):
    return key*[1 if male else -1,1]+[A,0]
ideal=sh.Polygon(np.vstack([turn_points(np.vstack([[A,-112.5],side(i%2==0)]),i) for i in range(6)]))
assert ideal.is_valid
SMALL=sh.orient_polygons(scale(ideal,S,S,origin=(0,0)).buffer(-MINI_GAP/2,join_style='round').simplify(.003))
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)

# Five six-port line drawings. Each path is normal to the edge across the lock.
MOTIFS=['Loop','Bloom','Ribbon','Star','Prism']
def motif(k):
    end=N*(A+70)*S
    inner=N*14
    lines=[]
    if k in ('Loop','Bloom','Ribbon'):
        pairs={'Loop':[(0,1),(2,3),(4,5)],'Bloom':[(1,2),(3,4),(5,0)],'Ribbon':[(0,3),(1,2),(4,5)]}
        for i,j in pairs[k]:
            if abs(i-j)==3:lines.append([end[i],end[j]])
            else:
                u,v=inner[i],inner[j]
                c=(u+v)/3
                lines.append([end[i]]+[(1-t)**2*u+2*t*(1-t)*c+t*t*v for t in np.linspace(0,1,29)]+[end[j]])
    elif k=='Star':
        for i in range(3):lines.append([end[i],end[i+3]])
    else:
        for i in range(6):lines.append([end[i],inner[i]])
        lines.append(list(inner)+[inner[0]])
        for i in (0,2,4):lines.append([inner[i],(0,0)])
    return sh.MultiLineString(lines)
LINES={k:motif(k) for k in MOTIFS}
def relief(k,p):
    d=sh.distance(sh.points(p),LINES[k])
    return 9+2.4*(1-smooth(d/2.1))
