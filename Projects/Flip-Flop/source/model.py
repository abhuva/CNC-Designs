"""Flip-Flop R01. Coordinates in mm. Front is negative Y."""
from pathlib import Path
import math, json
from collections import Counter
import numpy as np
import shapely as sh
import trimesh as tr

ROOT=Path(__file__).resolve().parents[1]
DXF=ROOT/'DXF'
DXF.mkdir(exist_ok=True)
# Two illustrative paths from the port planes to the moving rocker.
PROBES=[[[150,-158,104],[66.48,7.3,104]],[[-20,-110,264],[-20,-4.16,136.992]]]
Z=76
ANGLE=22
B=40
profiles={}
rounds={}
mesh={}
volumes={}
items=[]
groups=[]
PALETTE={'Birch':0xe9bc81,'Teal':0x107971,'Amber':0xf6a129,'Lake':0x2479ac,
         'Hub':0x9e5730,'Vermilion':0xe94822,'Pale':0xffe6b5}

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

def plate(k,p,holes=(),cut=()):
    inner=list(cut)+[sh.Point(x,y).buffer(d/2,quad_segs=24) for x,y,d in holes]
    q=p.difference(sh.union_all(inner))
    assert q.is_valid and q.geom_type=='Polygon' and len(q.interiors)==len(inner),k
    profiles[k]=p,holes,cut
    remember(k,tr.creation.extrude_polygon(q,12,engine='earcut'))

def rod(k,d,h):
    rounds[k]=(d,h)
    remember(k,tr.creation.cylinder(d/2,h,sections=64))

def put(k,c,pose,group='case'):
    items.append([k+str(len(items)+1),k,c,pose.round(9).tolist()])
    groups.append(group)

def front(k,c,y,group='case',x=0,z=0):
    put(k,c,T(x,y,z,rx=90),group)

def side(k,c,x,group='case'):
    put(k,c,T(x,0,0,rx=90,rz=90),group)

def key(x,z):
    return sh.Point(x,z).buffer(8.35,quad_segs=16).union(rr(x,z,41,11,3))

# Glued base and posts. Tongues are flush or recessed below the floor.
mortises=[sh.box(x-6.2,y-22.2,x+6.2,y+22.2) for x in (-181,181) for y in (-105,5)]
plate('Base',rr(0,-102,390,344,22),cut=mortises)
put('Base','Birch',T())
plate('Side',sh.union_all([sh.box(-145.6,12,43,252),sh.box(-127,.5,-83,12),sh.box(-17,.5,27,12)]))
for x in (-187,175):side('Side','Birch',x)
# The rear travel slot is blanked off on the outside.
slot=sh.LineString(arc(0,Z,math.hypot(34,6),math.degrees(math.atan2(6,34))-ANGLE,
                        math.degrees(math.atan2(6,34))+ANGLE)).buffer(4.2,quad_segs=12)
plate('Back',sh.box(-187,12,187,252),[(0,Z,10.4)],[slot,key(-136,222),key(136,222)])
front('Back','Birch',55)
plate('StopCover',rr(17,Z,80,74,14))
front('StopCover','Teal',67)

# A T-shaped interchangeable panel is retained by a fixed window frame.
plate('Bezel',sh.union_all([sh.box(-187,132,187,252),sh.box(-85,12,85,132)]),
      cut=[rr(0,77,142,100,21),rr(0,192,300,84,21)])
front('Bezel','Teal',-145.6)
plate('Infill',sh.union_all([sh.box(-174,133,174,251),sh.box(-84,12,84,133)]))
front('Infill','Birch',-133.3,'panel')
# Fixed returns and a removable internal bearing cradle.
plate('Hood',sh.box(85,-133,175,-43))
for s in (-1,1):put('Hood','Birch',T(0,0 if s==1 else -176,132,rz=0 if s==1 else 180))
plate('Partition',sh.box(-133,12,-43,142))
for x in (-85,73):side('Partition','Birch',x)
plate('Guard',sh.box(-72,12,72,141),[(0,Z,10)],
      [rr(0,112,118,36,10),rr(0,38,116,29,9)])
front('Guard','Birch',-43,'carrier')
plate('Spacer',sh.box(-133,12,-55,140))
for x in (-72,60):side('Spacer','Birch',x,'carrier')
rod('Axle',10,109)
put('Axle','Hub',T(0,-.5,Z,rx=90),'carrier')

# Seven identical laminations except for the blind peg seat in the rear leaf.
# A convex R6 nose runs into R42 internal arcs and the straight discharge wings.
right=[(0,60)]+arc(0,54,6,90,0,12)[1:]+arc(48,54,42,180,270,36)[1:]
right+=arc(63,7,5,90,0,10)+[(68,5)]+arc(63,5,5,0,-90,10)[1:]+[(12,-5)]
rock=sh.Polygon(right+[(0,-12)]+[(-x,z) for x,z in reversed(right[1:])])
plate('Rocker',rock,[(0,0,10.4)])
plate('RockerRear',rock,[(0,0,10.4),(34,6,8)])
def rotate(a):
    return T(z=Z,ry=-a)@T(z=-Z)
for j in range(7):
    put('RockerRear' if j==6 else 'Rocker','Amber',rotate(ANGLE)@T(0,-30+12*j,Z,rx=90),'rotor')
rod('StopPin',8,23)
put('StopPin','Hub',rotate(ANGLE)@T(34,41.5,Z+6,rx=90),'rotor')

# The offset feed guides the ball away from the hands before it reaches the rocker.
plate('Lid',rr(0,-47,390,222,10),[(0,-87,86)])
put('Lid','Birch',T(z=252),'lid')
plate('FeedCheek',sh.Polygon([(-133,144),(-43,144),(-43,198),(43,198),(43,252),(-133,252)]))
for x in (-56,44):side('FeedCheek','Birch',x,'lid')
def slope(k,w,y0,z0,y1,z1):
    length=math.hypot(y1-y0,z1-z0)
    plate(k,sh.box(-w/2,0,w/2,length))
    return T(0,y0,z0,rx=math.degrees(math.atan2(z1-z0,y1-y0)))@T(z=-12)
feed=slope('Feed',88,-131,165,-43,154)
put('Feed','Pale',feed,'lid')
out=slope('Return',77,-169,24.2,41,47.3)
bottom=[(out@[0,v,0,1])[1:3] for v in (0,math.hypot(210,23.1))]
# Truncate each tapered rail before its feather edge.
def under(y):
    a,b=bottom
    return a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0])
plate('Runner',sh.Polygon([(-123,12),(37,12),(37,under(37)),(-123,under(-123))]))
# U-shaped wells, open at the back, with a round front edge.
cup=sh.Polygon([(-60,-158),(-60,-208)]+arc(0,-208,60,180,360,48)[1:]+[(60,-158),(46,-158),(46,-208)]+arc(0,-208,46,360,180,48)[1:]+[(-46,-158)])
plate('Cup',cup)
for s in (-1,1):
    put('Return','Pale',T(s*136.5)@out)
    for x in (110,161):side('Runner','Birch',s*x-6)
    for h in (12,24,36):put('Cup','Lake' if s<0 else 'Amber',T(s*130,0,h))

# Two long wooden keys hold the lift-off lid. Rear cross slots pass a
# horizontal lug. Turn it vertical just beyond the cleat to retain the key.
plate('LidCleat',sh.box(-37,192,37,252),cut=[key(0,222)])
plate('Receiver',sh.box(-39,192,39,252),[(0,222,16.6)])
rod('KeyShaft',16,181)
rod('Head',54,12)
# The crossbar is glued into the shaft. Its mortise is a secondary operation.
plate('Crossbar',rr(0,0,10,38,2))
for s in (-1,1):
    x=s*136
    front('LidCleat','Teal',-66,'lid',x)
    front('Receiver','Birch',-121,'case',x)
    for k,y in [('Head',61),('KeyShaft',-35.5)]:
        put(k,'Hub',T(x,y,222,rx=90),'key')
    front('Crossbar','Hub',-80,'key',x,222)

remember('Ball',tr.creation.icosphere(subdivisions=4,radius=40))
counts=Counter(k for _,k,c,m in items)
if __name__=='__main__':
    print(counts)
    print('Rocker volume and centroid',volumes['Rocker'])
