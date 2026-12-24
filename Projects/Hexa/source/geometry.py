"""Hexa R01. XY in millimetres. Side 0 faces east, sides run anticlockwise."""
from pathlib import Path
import math
import numpy as np
import shapely as sh
from shapely.affinity import rotate, translate, scale
ROOT=Path(__file__).resolve().parents[1]
A=225*math.sqrt(3)/2
PITCH=2*A
S=60/450
GAP=.6
MINI_GAP=.22
DEPTH=150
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
def finish(p,mini=False):
    if mini:p=scale(p,S,S,origin=(0,0))
    p=p.buffer(-(.5*MINI_GAP if mini else .5*GAP),join_style='round')
    return sh.orient_polygons(p.simplify(.003 if mini else .025))
LARGE=finish(ideal)
SMALL=finish(ideal,True)

def edge(male,minus,plus):
    # 'male' describes the tile, not the trim. I marks a re-entrant corner.
    d=DEPTH/math.sqrt(3)
    return sh.Polygon(np.vstack([[(A,-112.5),(A+DEPTH,-112.5+(d if minus else -d)),
                   (A+DEPTH,112.5+(-d if plus else d)),(A,112.5)],side(male)[::-1]]))
EDGES={('Tab' if m else 'Socket')+'-'+a+b:edge(m,a=='I',b=='I')
       for m in (False,True) for a in 'OI' for b in 'OI'}
def border(cells):
    for cell in cells:
        for i in range(6):
            if neighbour(cell,i) in cells:continue
            yield cell,i,('Tab' if i%2==0 else 'Socket')+'-'+''.join(
                'I' if neighbour(cell,j) in cells else 'O' for j in (i-1,i+1))

# Ports are indexed by outward normal. The number is the rise over the 30 mm base.
PORTS={k:{} for k in ['Plain','Pebbles','Waves','Ridges','Rock','Hill']}
PORTS.update({'Straight':{0:30,3:30},'Turn60A':{0:30,2:30},'Turn60B':{1:30,3:30},
              'Turn120A':{0:30,1:30},'Turn120B':{1:30,2:30},'ForkA':{0:30,2:30,4:30},'ForkB':{1:30,3:30,5:30},
              'EntryA':{0:30},'EntryB':{3:30},'RiseA':{3:30,0:60},'RiseB':{0:30,3:60},
              'High':{0:60,3:60}})
def smooth(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
def rail(d):return 1-smooth((d-44)/28)
def ray(p,i,start):
    along=p@N[i]
    return np.hypot(np.minimum(0,along-start),p[:,0]*N[i,1]-p[:,1]*N[i,0])
def height(k,p):
    x,y=p.T
    z=x*0+30
    if k=='Plain':return z
    if k in EDGES:return 30-26*smooth((x-A-63)/(DEPTH-63))
    if not PORTS[k]:
        r=np.hypot(x,y)
        gap=np.minimum.reduce([np.linalg.norm(p-(A-34)*N[i],axis=1) for i in [1,3,5]])
        fade=(1-smooth((r-126)/54))*smooth((gap-32)/30)
        if k=='Hill':return z+55*(1-smooth(r/180))*fade
        if k=='Ridges':return z+fade*(1+np.cos(x*math.tau/66))*7
        if k=='Waves':return z+fade*(1+np.cos((y+17*np.sin(x/47))*math.tau/92))*10
        if k=='Rock':
            return z+fade*(23+10*np.sin((x+y*.3)/32)+8*np.cos((y-x*.55)/24)+5*np.sin((x-y)/18))
        for i in range(-2,3):
            for j in range(-2,3):
                u,v=61*i+30.5*j,53*j
                if math.hypot(u,v)>131:continue
                rad=28+1.3*math.sin(13*i+j)
                z+=fade*(15+4*math.cos(4*i+j))*(1-smooth(np.hypot(x-u,y-v)/rad))
        return z
    exits=list(PORTS[k])
    if k.startswith('Entry'):return z+30*rail(abs(y))*smooth(((p@N[exits[0]])+130)/260)
    if k.startswith('Turn'):
        i,j=exits
        B=130
        c=B*(N[i]+N[j])/(1+N[i]@N[j])
        dist=abs(np.linalg.norm(p-c,axis=1)-np.linalg.norm(c-B*N[i]))
        dist[(p@N[i]>B)|(p@N[j]>B)]=1e5
        return z+30*rail(np.minimum.reduce([dist,ray(p,i,B),ray(p,j,B)]))
    if k.startswith('Fork'):
        return z+30*(1-np.prod([1-rail(ray(p,i,0)) for i in exits],axis=0))
    h=PORTS[k][3]+(PORTS[k][0]-PORTS[k][3])*smooth((x+130)/260)
    return z+h*rail(abs(y))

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
