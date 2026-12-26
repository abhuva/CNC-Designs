"""Crossweave. Twelve radial forks carry five keyed travellers over two tangent lines."""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from drive import *

d=Design(__file__,'Crossweave',[.32,-1,1.56])
outer,seats=drive(d)
R=72
alpha=math.acos(R/A)
def at(u):
    # Local angle advances with the wheel. The last part of each slot
    # follows the straight tangent between the circular tracks and centre.
    side=-1 if u%2<1 else 1
    a=2*pi*(u%1)
    delta=min(a,2*pi-a)
    r=R/math.cos(max(0,alpha-delta))
    x=side*(A-r*math.cos(a))
    y=r*math.sin(a)
    direction=max(alpha,min(2*pi-alpha,a))
    return x,y,math.degrees(-side*direction)+90

arc=[at(u)[:2] for u in np.linspace(0,1,321)]
lane=sh.LineString(arc).buffer(6.7,quad_segs=5)
channel=lane.union(scale(lane,-1,1,origin=(0,0)))
parts=sorted(sh.get_parts(outer.difference(channel)),key=lambda p:-p.area)
assert len(parts)==3
d.sheet('GuideFence',parts[0],6)
d.put('GuideFence','Birch',z=27,layer=.5)
for p,key,x in zip(sorted(parts[1:],key=lambda p:p.centroid.x),['IslandL','IslandR'],[-A,A]):
    d.sheet(key,p,6,[(x,0,12.4)])
    d.put(key,'Maple',z=27,layer=.5)
frame=outer.difference(rect(0,0,356,184,68))
d.sheet('Rim',frame,12)
d.put('Rim','Birch',z=33,layer=2)
d.sheet('Crown',frame,6,seats)
d.put('Crown','Walnut',z=45,layer=3)
fork=sh.LineString([(68,0),(90,0)]).buffer(6.55,quad_segs=8)
fork=fork.union(sh.Polygon([(76,-6.55),(86,-8.6),(86,8.6),(76,6.55)]))
wheel=circle(83.4).difference(sh.union_all([turn(fork,i*30) for i in range(12)]))
d.sheet('Star',wheel,9,[(0,0,12)]+[(42*math.cos(i*pi/3),42*math.sin(i*pi/3),26) for i in range(6)])
d.moves.update(left=lambda t:[-A,0,0,720*t],right=lambda t:[A,0,0,-720*t])
for g in ['left','right']:
    d.put('Star','Deep' if g=='left' else 'Teal',z=33.5,group=g,layer=1.5)
shoe=sh.LineString([(-10,0),(10,0)]).buffer(5,quad_segs=8)
d.sheet('Runner',shoe,5.5,[(0,0,8)],'Acetal')
d.sheet('Sleeve',circle(6),10,[(0,0,8.2)],'Acetal')
d.sheet('Counter',circle(15),6,[(0,0,8)])
d.round('Stud',8,21.5,'Hardwood dowel')
ticks=[0,5,10,15,20]
for i,tick in enumerate(ticks):
    g='counter'+str(i)
    def station(t,j=tick):
        x,y,a=at(t*2+j/12)
        return [x,y,0,a+(360 if (2*t+j/12)%2>=1 else 0)]
    d.moves[g]=station
    for k,c,z,level in [('Runner','Ink',27.25,.8),('Sleeve','Maple',32.75,1.6),
                        ('Stud','Walnut',27.25,2.4),('Counter',['Red','Amber','Maple','Mint','Blue'][i],42.75,2.6)]:
        d.put(k,c,z=z,group=g,layer=level)
d.initial=.045
d.cycle=10
def check():
    check_gears()
    for u in np.linspace(0,2,721):
        x,y,a=at(u)
        assert channel.contains(turn(shoe,a,x,y)),('runner',u)
        for side in (-1,1):
            if math.hypot(x-side*A,y)<90:
                polar=math.degrees(math.atan2(y,x-side*A))
                off=(polar+side*360*u+15)%30-15
                r=math.hypot(x-side*A,y)
                assert wheel.distance(sh.Point(r*math.cos(math.radians(off)),r*math.sin(math.radians(off))))>6,('slot',u,side)
        if u<=1:
            xy=[at(u+j/12)[:2] for j in ticks]
            assert min(math.dist(a,b) for i,a in enumerate(xy) for b in xy[i+1:])>31,('pucks',u)
    print('721 poses checked for guide, fork and counter clearance')
if __name__=='__main__':d.run(check)
