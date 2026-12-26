"""Two counter-rotating shafts. Local XY is the working face, Z points through the lid."""
from workshop import *
from drive import gear

SUN_X=80
INPUT_TEETH=56
CRANK_X=2*SUN_X+2*INPUT_TEETH
THROW=60
ARM_Z=51
HAND_RADIUS=45
def drive(d):
    # Flush straight joint across the top. Only the four outer corners are rounded.
    outside=rect(91,0,620,266,19)
    window=outside.intersection(sh.box(-220,-134,219,134))
    holes=[(x,0,12.4) for x in (-SUN_X,SUN_X,CRANK_X)]
    seats=[(x,y) for x in (-202,202) for y in (-116,116)]
    d.sheet('Back',outside,9,holes)
    d.put('Back','Walnut',layer=-3)
    rear=outside.difference(sh.union_all([circle(r,x) for x,r in [(-80,86),(80,86),(CRANK_X,2*INPUT_TEETH+6)]]))
    d.sheet('DriveFrame',rear,12)
    d.put('DriveFrame','Birch',z=9,layer=-2)
    d.sheet('Deck',outside,9,holes)
    d.put('Deck','Maple',z=21,layer=0)
    d.sheet('TimingWheel',gear(40),9,[(0,0,12)])
    lightening=[(70*math.cos(i*pi/4),70*math.sin(i*pi/4),38) for i in range(8)]
    d.sheet('InputWheel',gear(INPUT_TEETH),9,[(0,0,12),*lightening])
    d.round('SunAxle',12,42.5,'Hardwood dowel')
    d.round('CrankAxle',12,ARM_Z,'Hardwood dowel')
    d.sheet('Thrust',circle(11),1,[(0,0,12.5)],'Acetal')
    for g in ['left','right','input']:
        if g=='input':
            d.put('InputWheel','Teal',z=10.5,group=g,layer=-1)
            d.put('CrankAxle','Walnut',group=g,layer=1)
        else:
            d.put('TimingWheel','Amber',rz=4.5 if g=='right' else 0,z=10.5,group=g,layer=-1)
            d.put('SunAxle','Walnut',group=g,layer=1)
        for t in (9,20):d.put('Thrust','Ink',z=t,group=g,layer=-1)
    # The independent fixed cap ends 1 mm to the right of the removable lid.
    cap=outside.intersection(sh.box(220,-134,402,134))
    d.sheet('SideCap',cap,18,[(CRANK_X,0,14)])
    d.put('SideCap','Walnut',z=30,layer=2)
    d.sheet('Window',window,5,stock='Acrylic')
    d.put('Window','Glass',z=43,layer=5)
    lid_parts(d,seats,43)
    # A milled flat on the last 12 mm transfers torque without a locking screw.
    male=circle(6).intersection(sh.box(-7,-7,4,7))
    d.sheet('DriveTip',male,12,stock='ShaftDetail')
    d.put('DriveTip','Walnut',z=ARM_Z,group='input',layer=5.5)
    opening=male.buffer(.18,quad_segs=3)
    # Dogbones clear the two internal corners with a 2 mm cutter.
    for y in (-math.sqrt(20),math.sqrt(20)):
        opening=opening.union(circle(1.05,3.8,y))
    lever=sh.LineString([(0,0),(THROW,0)]).buffer(15,quad_segs=12)
    d.sheet('Handle',lever.difference(opening),12,[(THROW,0,10)])
    d.put('Handle','Red',z=ARM_Z,group='input',layer=6)
    d.round('HandlePeg',10,46,'Hardwood dowel')
    d.put('HandlePeg','Walnut',x=THROW,z=ARM_Z,group='input',layer=6)
    # The bored wooden grip fits over the projecting peg.
    d.sheet('PalmGrip',circle(14),34,[(0,0,10)],'Hardwood')
    d.put('PalmGrip','Maple',x=THROW,z=ARM_Z+12,group='input',layer=6)
    return window,[(x,y,11.4) for x,y in seats]
