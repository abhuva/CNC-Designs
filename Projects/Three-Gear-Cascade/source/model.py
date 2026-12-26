"""Three-Gear Cascade R04. Three travellers and a long side crank on a rectangular base."""
from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
from side_drive import *

d=Design(__file__,'Three-Gear-Cascade',[.17,-1,1.65])
outer,seats=drive(d)
S,P=20,20
R=2*(S+P)                         # pitch radii add to the orbit radius
pins=[(-25,17),(14,-7),(-11,24)] # local to the traveller at the left-loop datum
ratio=(S+P)/P
edge=180*(1-1.5/ratio)           # 540 degrees of roll per lobe
blend=6
half=(S+P)/S*(720-2*edge)        # 70 sun teeth
period=2*half
sun=gear(S)
planet=gear(P)
ring=gear(S+2*P,True)
space=sh.union_all([translate(ring,s*R,0) for s in (-1,1)])
# Relieve the last partial teeth as the traveller changes between
# planetary rolling and the guided transfer at the common tangent.
space=space.union(rect(0,0,24,202,5))
frame=max(sh.get_parts(outer.difference(space)),key=lambda p:p.area)

def ease(z):
    if z<=-blend:return 0
    if z>=blend:return z
    return (z+blend)**2/(4*blend)

def roll(a):
    # Hold the traveller heading through the throat. Blend into rolling
    # before the stationary outer teeth come back into contact.
    return ratio*(ease(a-edge)-ease(a-360+edge))

def drive_angle(a):
    # External mesh. The sum of the two rotations weighted by the
    # tooth counts equals orbital rotation times the combined count.
    return ((S+P)*a+P*roll(a))/S

angles=np.linspace(0,360,3601)
cranks=np.array([drive_angle(a) for a in angles])
def carrier(t):
    left=t%1<.5
    a=float(np.interp((2*t%1)*half,cranks,angles))
    x=R*(1-math.cos(math.radians(a)))
    return [-x if left else x,-R*math.sin(math.radians(a)),0,roll(a) if left else 540-roll(a)]

def pin_centres(t):
    x,y,_,p=carrier(t)
    c=math.cos(math.radians(p)); s=math.sin(math.radians(p))
    return [(x+i*c-j*s,y+j*c+i*s) for i,j in pins]

# One blind pocket. All islands remain attached to the 5 mm backing.
traces=np.array([pin_centres(t) for t in np.linspace(0,1,7201)])
sweep=sh.union_all([sh.LineString(z).simplify(.015).buffer(1.76,quad_segs=6)
                    for z in traces.transpose(1,0,2)])
guide=sweep.buffer(1.55,quad_segs=5).buffer(-1.55,quad_segs=6).simplify(.035)
d.pockets['Deck']=(guide,4)
d.moves.update(left=lambda t:[-R,0,0,-period*t],right=lambda t:[R,0,0,period*t])
crank_period=period*40/INPUT_TEETH
d.moves['input']=lambda t:[CRANK_X,0,0,-crank_period*t]
d.sheet('Sun',sun,12,[(0,0,12)])
for g in ['left','right']:
    d.put('Sun','Deep',z=30.5,rz=180/S,group=g,layer=2)
d.sheet('Race',frame,7)
d.put('Race','Birch',z=30,layer=2)
d.sheet('RaceFace',frame,6,seats)
d.put('RaceFace','Walnut',z=37,layer=3)
d.sheet('Traveller',planet,12,[(x,y,3) for x,y in pins])
d.round('GuidePin',3,15,'Polished dowel')
d.steps=5600
offsets=[0,47/140,93/140]
for i,delay in enumerate(offsets):
    g='carrier'+str(i)
    d.moves[g]=lambda t,v=delay:carrier(t+v)
    d.put('Traveller',['Teal','Amber','Mint'][i],z=30.5,group=g,layer=2)
    for x,y in pins:d.put('GuidePin','Walnut',x,y,27.5,group=g,layer=1.5)
d.initial=.182
d.cycle=16
def check():
    assert R==SUN_X and crank_period==1800 and period==2520
    assert abs(drive_angle(360)-half)<1e-8 and abs(roll(360)-540)<1e-8
    for i in offsets:assert abs(i*period*S/360-round(i*period*S/360))<1e-8
    # Two distinct meshing pairs. A 9 degree sweep covers one timing tooth.
    timing,input_gear=gear(40),gear(INPUT_TEETH)
    for a in np.linspace(0,9,91):
        right=turn(timing,4.5+a,R)
        assert not turn(timing,-a,-R).intersects(right)
        assert not turn(input_gear,-a*40/INPUT_TEETH,CRANK_X).intersects(right)
    # The arm can pass above the right edge of the lid. Park it pointing
    # right before lifting the panel. Check both the swept arc and the parked pose.
    deck_top=30
    lid_top=43+d.shapes['Window'][1]
    assert ARM_Z-max(lid_top,deck_top+d.shapes['SideCap'][1])>=3
    arm=d.shapes['Handle'][2]
    reach=CRANK_X-arm.bounds[2]
    assert 0<space.bounds[2]-reach<10 and CRANK_X-THROW>space.bounds[2]
    assert translate(arm,CRANK_X,0).distance(outer)>35
    assert d.shapes['SideCap'][2].distance(outer)>.99
    drive_frame=d.shapes['DriveFrame'][4]
    assert drive_frame.distance(sh.Point(CRANK_X,0))>116
    assert min(drive_frame.distance(sh.Point(s*R,0)) for s in (-1,1))>84
    print('Arm reaches',round(space.bounds[2]-reach,2),'mm over opening in plan,',
          ARM_Z-lid_top,'mm vertical allowance,',CRANK_X-15-219,'mm parked clearance')
    print('Hand circle overlap',round(space.bounds[2]-CRANK_X+THROW+HAND_RADIUS,2),'mm')
    path=guide.buffer(-1.5)
    sh.prepare(path)
    assert sh.contains_xy(path,traces[:,:,0],traces[:,:,1]).all()
    # Find the tightest of all three pairs. The phase differences are exact
    # multiples of one index (1/140 of a cycle), so each traveller reuses the same samples.
    n=140000
    t=np.arange(n)/n
    a=np.deg2rad(np.interp(2*t%1*half,cranks,angles))
    xy=R*(np.where(t<.5,-1,1)*(1-np.cos(a))-1j*np.sin(a))
    tight=min(np.min(np.abs(xy-np.roll(xy,round((i-j)*n))))
              for i in offsets for j in offsets if i>j)
    gap=tight-2*max(math.hypot(*p) for p in planet.exterior.coords)
    # Bound distance lost between samples by twice the peak path speed
    # times half a sampling interval.
    bound=gap-R*math.radians(period)*S/(S+P)/n
    assert bound>12
    print('Three travellers, minimum centres',round(tight,3),'mm, tip circle gap',
          round(gap,3),'mm, continuous lower bound',round(bound,3),'mm')
    for t in np.linspace(0,1,2801):
        x,y,_,a=carrier(t)
        q=turn(planet,a,x,y)
        assert not q.intersects(frame),('race',t)
        for side in (-1,1):
            if math.hypot(x-side*R,y)<R+8:
                assert not q.intersects(turn(sun,180/S+side*period*t,side*R)),('sun',t,side)
    for side in (0,.5):
        for a in range(8,19):
            t=side+drive_angle(a)/period
            x=carrier(t)[0]
            assert any(not path.contains(sh.Point(i-2*x,j)) for i,j in pin_centres(t))
    print('2801 gear poses, 7201 guide poses and both direct wrong exits checked')
    for i in offsets:print('At datum',i,carrier(i))
if __name__=='__main__':d.run(check)
