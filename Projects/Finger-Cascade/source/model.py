"""Finger Cascade R01. Coordinates in mm. Origin at the centre of the deck's front edge."""
from pathlib import Path
import math, json
from collections import Counter
import numpy as np
import shapely as sh
import trimesh as tr

ROOT=Path(__file__).resolve().parents[1]
DXF=ROOT/'DXF'
DXF.mkdir(exist_ok=True)
thickness={}
profiles={}
rounds={}
mesh={}
volumes={}
items=[]
groups=[]
PALETTE={'Birch':0xe9bc81,'Teal':0x107971,'Amber':0xf6a129,'Lake':0x2479ac,
         'Hub':0x9e5730,'Vermilion':0xe94822,'Pale':0xffdfad,'Steel':0xb1bfc9,'Glass':0xc4e8f4,'Rubber':0x344442}

def T(x=0,y=0,z=0,rx=0,ry=0,rz=0):
    m=tr.transformations.euler_matrix(*np.radians([rx,ry,rz]))
    m[:3,3]=(x,y,z)
    return m

def rr(x,y,w,h,r):
    return sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r,quad_segs=10)

def arc(x,z,r,a,b,n=24):
    return [(x+r*math.cos(t),z+r*math.sin(t)) for t in np.linspace(math.radians(a),math.radians(b),n+1)]

def remember(k,obj):
    obj.update_faces(obj.nondegenerate_faces())
    obj.remove_unreferenced_vertices()
    assert obj.is_watertight and obj.volume>0,k
    volumes[k]=obj.volume,obj.center_mass
    mesh[k]=[obj.vertices.round(6).tolist(),obj.faces.tolist()]

def plate(k,p,h,holes=(),cut=()):
    inner=list(cut)+[sh.Point(x,y).buffer(d/2,quad_segs=24) for x,y,d in holes]
    q=p.difference(sh.union_all(inner))
    assert q.is_valid and q.geom_type=='Polygon' and len(q.interiors)==len(inner),k
    thickness[k]=h
    profiles[k]=p,holes,cut
    remember(k,tr.creation.extrude_polygon(q,h,engine='earcut'))

def rod(k,d,h):
    rounds[k]=(d,h)
    remember(k,tr.creation.cylinder(d/2,h,sections=64))

def put(k,c,pose,group='case'):
    items.append([k+str(len(items)+1),k,c,pose.round(9).tolist()])
    groups.append(group)


from shapely.affinity import scale
X,Y=132,62
H=Y-math.sqrt(39)
TILT=5
PRESS=22
PIVOT=(43,36)
tilt=T(z=3*math.cos(math.radians(TILT)),rx=TILT)@T(z=12)
def press(a):
    return T(0,*PIVOT)@T(rx=a)@T(0,-43,-36)
def side(k,c,x,group='case'):
    put(k,c,T(x,0,0,rx=90,rz=90),group)

# Centre of a ball touching the lower guide and then the inside corner.
def seat(t,r=8):
    if t<5-r/math.sqrt(17):
        return H+math.sqrt(r*r-(5-t)**2)
    return H+(t-5)*.25+r*math.hypot(1,.25)
def path(r=9.5):
    a=math.radians(38)
    p=arc(-85,205,47,180,38,78)
    v=np.array(p[-1])
    w=np.array([90,seat(42,r)])
    c=v+np.array([44,-44/math.tan(a)])
    d=w+np.array([-53,53*.25])
    for u in np.linspace(0,1,85)[1:]:
        p.append((1-u)**3*v+3*(1-u)**2*u*c+3*(1-u)*u*u*d+u**3*w)
    return p
def mirror(p):
    return scale(p,-1,1,origin=(0,0))
p=path()
lane=sh.LineString([(-132,H)]+p+[(132,seat(5,9.5)-1.25)]).buffer(9.5,cap_style='flat',quad_segs=8)
lane=lane.union(mirror(lane))
# Preserve square shoulders either side of the striker. The bottom rail
# is tangent to the incoming line until the final corner at x=127.
for s in (-1,1):
    trim=sh.Polygon([(110,45),(153,45),(153,H),(127,H),(110,H+17*.25)])
    lane=lane.difference(trim if s==1 else mirror(trim))
outline=rr(0,164.25,342,223.5,12)
blanks=outline.difference(lane)
slits=[sh.box(s*X-5,50,s*X+5,65) for s in (-1,1)]
# Round off the splitter points and centre crossover tips. Keep the two
# pocket lips square by restoring the last 40 mm of each intake.
raw=blanks
keep=sh.union_all([sh.box(89,45,158,72),sh.box(-158,45,-89,72)])
blanks=blanks.buffer(-2,quad_segs=6).buffer(2,quad_segs=6).difference(keep).union(raw.intersection(keep))
blanks=blanks.difference(sh.union_all(slits)).simplify(.026,preserve_topology=True)
isles=sorted(blanks.geoms,key=lambda q:q.area,reverse=True)
bolts=[(s*x,y,4.6) for x,y in [(157,78),(157,249),(87,130),(87,197),(37,80)] for s in (-1,1)]+[(0,253,4.6)]
plate('Deck',rr(0,140,350,280,16),12,bolts)
put('Deck','Pale',T(z=-12))
for q in isles:
    x,y=q.centroid.coords[0]
    k=('Left' if x<0 else 'Right')+'Guide' if abs(x)>30 else ('Apron' if y<130 else 'Crown')
    holes=[b for b in bolts if q.contains(sh.Point(*b[:2]))]
    assert k not in profiles and len(holes)>0,(k,q.bounds)
    plate(k,q,18,holes)
    put(k,{'Crown':'Teal','Apron':'Teal','LeftGuide':'Birch','RightGuide':'Birch'}[k],T())
assert sum(len(profiles[k][1]) for k in profiles if k!='Deck')==len(bolts)
plate('Shield',outline.difference(sh.union_all(slits)),3,bolts)
put('Shield','Glass',T(z=18),'shield')
# Tapered skids put the top surface at five degrees on a flat table.
plate('Skid',sh.Polygon([(y,-12) for y in (10,270)]+[(y,-15-y*math.tan(math.radians(TILT))) for y in (270,10)]),12)
for s in (-1,1):side('Skid','Hub',s*116-6)
for k,d,h in [('Bolt',4,40),('Cap',9,3),('Nut',8,4),('Axle',6,27),('Limit',4,26),('Pilot',5,7)]:
    if k=='Nut':remember(k,tr.creation.annulus(2.15,4,height=4,sections=24))
    else:rod(k,d,h)
for x,y,_ in bolts:
    for k,z in [('Bolt',1),('Cap',22.5),('Nut',-14)]:
        put(k,'Steel',T(x,y,z),'fixing')
# One rotating L-shaped key. The captive transverse dowel follows two arcs.
track=sh.LineString([(press(a)@[0,44,22,1])[1:3] for a in np.linspace(0,PRESS,20)]).buffer(2.15,quad_segs=10)
plate('Cheek',rr(40,22.5,23,45,2),8,[(43,36,6.1)],[track])
plate('Hammer',sh.Polygon([(7,30),(38,30),(38,2),(49.16,2),(54.76,42),(7,42)]),
      8,[(43,36,6.3),(44,22,4)])
plate('Touch',rr(0,16,38,22,5),8)
def coil():
    a=np.linspace(0,math.tau*6,181)
    tube=tr.creation.sweep_polygon(sh.Point(0,0).buffer(.4,quad_segs=3),
          np.column_stack((4.2*np.cos(a),4.2*np.sin(a),np.linspace(.4,29.6,len(a)))))
    remember('Spring',tube)
coil()
for s in (-1,1):
    x=s*X
    group='left' if s<0 else 'right'
    for u in (-12.6,4.6):side('Cheek','Birch',x+u)
    side('Hammer','Hub',x-4,group)
    put('Touch','Lake' if s<0 else 'Amber',T(x,0,42),group)
    put('Limit','Steel',T(x,44,22,ry=90),group)
    put('Axle','Steel',T(x,43,36,ry=90))
    put('Pilot','Hub',T(x,19,3.5))
    put('Spring','Steel',T(x,19,0),group+'Spring')
remember('Ball',tr.creation.icosphere(subdivisions=3,radius=8))
def queue(i):
    if not i:return 0
    a,b=0,20
    for _ in range(50):
        t=(a+b)/2
        if math.hypot(t,seat(t)-Y)<16:a=t
        else:b=t
    return b+16*(i-1)/math.hypot(1,.25)
for s,i in [(-1,0),(-1,1),(1,0)]:
    t=queue(i)
    put('Ball','Steel',T(s*(X-t),seat(t),8),'ball')
# Paint masks are separate from the through-cut geometry.
marks={}
points=arc(-85,197,23,180,52,36)
tip=np.array(points[-1])
u=np.array([math.sin(math.radians(52)),-math.cos(math.radians(52))])
v=np.array([-u[1],u[0]])
arrow=sh.Polygon([(-109.7,150)]+arc(-85,197,24.7,180,52,32)+[tip+v*6-u,tip+u*10,tip-v*6-u]+arc(-85,197,21.3,52,180,32)+[(-106.3,150)])
for name,p,c in [('UpLeft',arrow,'Lake'),('UpRight',mirror(arrow),'Amber')]:
    marks[name]=p
    remember(name,tr.creation.extrude_polygon(p,.04,engine='earcut'))
    put(name,c,T(z=18),'art')
for j,c in enumerate(['Lake','Pale','Amber']):
    name='Dot'+str(j)
    marks[name]=sh.Point(13*(j-1),99).buffer(4,quad_segs=12)
    remember(name,tr.creation.extrude_polygon(marks[name],.04,engine='earcut'))
    put(name,c,T(z=18),'art')
counts=Counter(k for _,k,c,m in items)
if __name__=='__main__':
    print([(k,p.bounds,len(p.exterior.coords)) for k,(p,h,c) in profiles.items()])
    print(counts)
