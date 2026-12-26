"""Two counter-rotating shafts. Local XY is the working face, Z points through the lid."""
from workshop import *

A=84
def gear(n,void=False):
    """20 degree involutes. For an internal wheel return the tooth-space cutter."""
    R=n*2
    base=R*math.cos(math.radians(20))
    def inv(r):
        a=math.acos(min(1,base/r))
        return math.tan(a)-a
    lo,hi=(R-3.65,R+5.25) if void else (R-5.3,R+3.8)
    def half(r):
        return pi/(2*n)+(.22 if void else -.22)/R+inv(R)-inv(r)
    radii=np.linspace(max(lo,base),hi,5).tolist()
    if lo<base:radii.insert(0,lo)
    profile=[(r,-half(r)) for r in radii]+[(r,half(r)) for r in reversed(radii)]
    coords=[]
    for i in range(n):
        for r,a in profile:
            w=i*2*pi/n+a
            coords.append((r*math.cos(w),r*math.sin(w)))
    return sh.Polygon(coords)

def drive(d):
    teeth=A//2
    height=51
    width,h=398,232
    outside=rect(0,0,width,h,19)
    holes=[(x,0,12.4) for x in (-A,A)]
    seats=[(x*(width/2-17),y*(h/2-17)) for x in [-1,1] for y in [-1,1]]
    d.sheet('Back',outside,9,holes)
    d.put('Back','Walnut',layer=-3)
    rear=outside.difference(sh.union_all([circle(A+6,x) for x in [-A,A]]))
    d.sheet('DriveFrame',rear,12)
    d.put('DriveFrame','Birch',z=9,layer=-2)
    d.sheet('Deck',outside,6,holes)
    d.put('Deck','Maple',z=21,layer=0)
    d.sheet('TimingWheel',gear(teeth),9,[(0,0,12)])
    d.round('LeftAxle',12,42.5,'Hardwood dowel')
    d.round('CrankAxle',12,height+6,'Hardwood dowel')
    d.sheet('Thrust',circle(11),1,[(0,0,12.5)],'Acetal')
    for s,k in [(-1,'LeftAxle'),(1,'CrankAxle')]:
        g='left' if s<0 else 'right'
        d.put('TimingWheel','Amber',rz=0 if s<0 else 180/teeth,z=10.5,group=g,layer=-1)
        d.put(k,'Walnut',group=g,layer=1)
        for t in (9,20):d.put('Thrust','Ink',z=t,group=g,layer=-1)
    d.sheet('Window',outside,5,[(A,0,24)],'Acrylic')
    d.put('Window','Glass',z=height,layer=5)
    lid_parts(d,seats,height)
    # A milled flat on the last 12 mm transfers torque without a locking screw.
    male=circle(6).intersection(sh.box(-7,-7,4,7))
    d.sheet('DriveTip',male,12,stock='ShaftDetail')
    d.put('DriveTip','Walnut',z=height+6,group='right',layer=5.5)
    opening=male.buffer(.18,quad_segs=3)
    # Dogbones clear the two internal corners with a 2 mm cutter.
    for y in (-math.sqrt(20),math.sqrt(20)):
        opening=opening.union(circle(1.05,3.8,y))
    lever=sh.LineString([(0,0),(55,0)]).buffer(15,quad_segs=12)
    d.sheet('Handle',lever.difference(opening),12,[(55,0,10)])
    d.put('Handle','Red',z=height+6,group='right',layer=6)
    d.round('HandlePeg',10,46,'Hardwood dowel')
    d.put('HandlePeg','Walnut',x=55,z=height+6,group='right',layer=6)
    # The bored wooden grip fits over the projecting peg.
    d.sheet('PalmGrip',circle(14),34,[(0,0,10)],'Hardwood')
    d.put('PalmGrip','Maple',x=55,z=height+18,group='right',layer=6)
    return outside,[(x,y,11.4) for x,y in seats]

def check_gears(A=84):
    teeth=A//2
    p=gear(teeth)
    for a in np.linspace(0,360/teeth,41):
        assert not turn(p,-a,-A).intersects(turn(p,a+180/teeth,A)),a
    print('Timing pair clears one mesh period')
