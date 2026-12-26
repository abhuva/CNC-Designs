"""Step Key. The mechanism lies in XY, increasing Z faces the player."""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from workshop import *

d=Design(__file__,'Step-Key',[.55,-1.7,.93],12)
d.initial=.055
d.steps=1440
d.cycle=12
d.sheet('Plinth',rect(0,0,350,196,14),12)
d.put('Plinth','Walnut',z=66,rx=90,layer=-1)
d.sheet('Back',rect(0,98,324,196),9)
d.put('Back','Birch',layer=-3)
# The rear lane is 20 mm deep. A low divider reveals its crown from above.
d.sheet('Divider',sh.Polygon([(-108,0),(108,0),(108,164),(-108,134)]),6)
d.put('Divider','Maple',z=29,layer=-.5)
d.sheet('Return',sh.Polygon([(-108,100),(108,100),(108,134),(-108,123)]),20,stock='Hardwood')
d.put('Return','Teal',z=9,layer=-2)
seats=[]
for name,thick,z,level in [('Side',18,9,-2),('Side',18,27,0),('Shim',4,45,2),('Edge',6,49,3)]:
    if name not in d.shapes:
        holes=[(0,y,11.4) for y in (16,177)] if name=='Edge' else []
        d.sheet(name,rect(0,95,22,190),thick,holes)
    for x in (-151,151):
        d.put(name,'Walnut' if name=='Edge' else 'Birch',x,0,z,layer=level)
        if name=='Edge':seats.extend([(x,y) for y in (16,177)])
lid_parts(d,seats,55)
window=rect(0,98,324,196).difference(rect(0,29,30,78,5))
d.sheet('Window',window,5,stock='Acrylic')
d.put('Window','Glass',z=55,layer=5)
# The rear edge of each 6 mm cap is supported by the back wall.
d.sheet('RoofSeat',rect(0,0,22,46),6,[(0,a,11.4) for a in [-11,11]])
for x in (-151,151):
    d.put('RoofSeat','Walnut',x,190,32,rx=-90,layer=3)
    for z in [21,43]:
        d.put('LidMagnet','Steel',x,190,z,rx=-90,layer=3)
        d.put('Keeper','Steel',x,194.5,z,rx=-90,layer=5)
d.sheet('Roof',rect(0,0,324,55),5,stock='Acrylic')
d.put('Roof','Glass',0,196,27.5,rx=-90,layer=5)
d.sheet('Pier',rect(0,50,32,100),46,stock='Hardwood')
for x in [-124,124]:d.put('Pier','Birch',x,0,9,layer=-.3)
# Local coordinates of the ramp blanks are X and -Z. Machine from above.
for k,x,h,slope in [('LowTurn',-124,16.62,(-.10,.26)),('HighTurn',124,42.64,(.09,-.40))]:
    d.sheet(k,rect(0,0,32,46),h,stock='SlopeBlank')
    d.slopes[k]=slope
    d.put(k,'Amber',x,100,32,rx=-90,layer=.5)

def tread(a,b,bottom,left,right):
    return sh.Polygon([(a,bottom),(b,bottom),(b,right),(a,left)])
fixed=[]
moving=[]
for i in range(5):
    x=-108+48*i
    h=108+12*i
    q=tread(x,x+24,77,h,h-4)
    name='Ledge'+str(i)
    fixed.append(q)
    d.sheet(name,q,20,stock='Hardwood')
    d.put(name,'Maple',z=35,layer=1)
    if i<4:moving.append(tread(x+24.6,x+47.4,47,h-5,h-9))
comb=sh.union_all(moving+[rect(0,48,166.8,14)]).simplify(.001)
d.sheet('Lift',comb,18)
d.put('Lift','Teal',z=36,group='lift',layer=1.5)
d.sheet('Stop',rect(0,0,20,12),20,stock='Hardwood')
for x in (-60,60):d.put('Stop','Walnut',x,35,35,layer=1)
# A round heel is integral to the 18 mm lever. Both cheeks support the axle.
lever=sh.LineString([(-47,0),(49,0)]).buffer(10,quad_segs=24)
d.sheet('Lever',lever,18,[(0,0,10.4)])
d.sheet('Touch',rect(0,0,70,42,7),12)
d.sheet('Cheek',rect(0,27,32,54),12,[(0,42,10)])
d.round('Fulcrum',10,46,'Hardwood dowel')
for x in [-11,23]:d.put('Cheek','Birch',x,0,92,ry=-90,layer=2)
d.put('Fulcrum','Walnut',-23,42,92,ry=90,layer=2)
d.put('Lever','Deep',9,0,0,ry=-90,group='key',layer=3)
d.put('Touch','Red',0,10,42,rx=-90,group='key',layer=3)
def ease(s):
    v=max(0,min(1,s))
    return v*v*(3-2*v)
def stroke(v):
    return 22*(ease(v/.22)-ease((v-.62)/.20))
def lift(t):return [0,stroke(t*4%1),0,0]
def key(t):return [0,42,92,0,math.degrees(math.asin((lift(t)[1]-11)/47))]
d.moves.update(lift=lift,key=key)

# Rolling envelopes are illustrative. Height follows tangency to the upper
# edges including the small unsupported interval at each joint.
def front(x,h):
    z=0
    for a,b,y,dy in ledges:
        slope=-4/(b-a)
        u=max(a,min(b,x+slope*8/math.hypot(slope,1)))
        if abs(u-x)<8:
            z=max(z,y+slope*(u-a)+dy*h+math.sqrt(64-(u-x)**2))
    return z
ledges=[(-108+i*48,-84+i*48,108+i*12,0) for i in range(5)]
ledges.extend([(-83.4+i*48,-60.6+i*48,103+i*12,1) for i in range(4)])
def route(t):
    step=(t*4)%4
    i=int(step)
    v=step-i
    h=stroke(v)
    start=-68.15+i*48
    end=-44.15+i*48 if i<3 else -92.15
    if i==3 and .22<=v<=.62:
        # Keep the ball outboard of the divider while crossing lanes.
        points=[(.22,start,front(start,22),45),(.28,102,front(102,22),45),
                (.31,124,158,45),(.36,124,146,19),(.39,106,142.1,19),
                (.51,-106,131.21,19),(.54,-124,129,19),
                (.58,-124,120.5,45),(.62,end,front(end,22),45)]
        for a,b in zip(points,points[1:]):
            if a[0]<=v<=b[0]:
                u=(v-a[0])/(b[0]-a[0])
                x,y,z=[p+(q-p)*u for p,q in zip(a[1:],b[1:])]
                if z>=43:y=max(y,front(x,22))
                if z<=21:y=max(y,128.5+x*11/216+8.02)
                if x>100:y=max(y,132+.40*(z-9)+.09*(x-108)+8.66)
                if x<-100:y=max(y,121-.26*(z-9)-.1*(x+108)+8.31)
                return [x,y,z,0]
    x=start+(end-start)*ease((v-.22)/.23)
    if v>=.62:x=end+24*ease((v-.82)/.18)
    return [x,front(x,h),45,0]

d.round('Marble',16,0,'Glass ball')
for i,c in enumerate(['Red','Blue','Amber','Mint']):
    g='ball'+str(i)
    d.moves[g]=lambda t,i=i:route(t+i/4)
    d.put('Marble',c,group=g,layer=2)
def check():
    for t in np.linspace(0,.25,361):
        h=lift(t)[1]
        q=translate(comb,0,h)
        assert all(q.intersection(p).area<1e-5 for p in fixed)
        a=math.radians(key(t)[4])
        assert abs(42+47*math.sin(a)+10-(41+h))<1e-6
        assert 36<92-47*math.cos(a)<54
        balls=[route(t+i/4)[:3] for i in range(4)]
        assert min(math.dist(a,b) for i,a in enumerate(balls) for b in balls[i+1:])>16
        for x,y,z in balls:
            assert 17<=z<=47 and abs(x)<132 and y<188
            if abs(x)<116:assert z<=21 or z>=43
            if z>=43:
                pt=sh.Point(x,y)
                assert min(p.distance(pt) for p in fixed+[q])>=7.999,(t,x,y,z)
    print('361 key positions, comb clearance, heel contact, ball spacing and front treads checked')
if __name__=='__main__':d.run(check)
