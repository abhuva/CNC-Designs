"""Twin Tides R01. A concealed figure-eight transfer and three-turn crank."""
from pathlib import Path
import sys
src = Path(__file__).resolve().parent
if not (src / 'workshop.py').exists():
    sys.path.insert(0, str(src.parents[2] / 'Tools' / 'Automata'))
from drive import *
from relief import STOCK, relief


class TideDesign(Design):
    @lru_cache(None)
    def mesh(self, k):
        if k in STOCK:
            return relief(k, self.shapes[k][2], 1.65 if k == 'Shore' else 1.05)
        return super().mesh(k)

    def export(self):
        super().export()
        for k in STOCK:
            fine = relief(k, self.shapes[k][2], .65 if k == 'Shore' else .32)
            fine.export(self.root / (k + '.stl'))
            print(k, len(fine.faces), 'triangles, peak', round(fine.bounds[1,2], 3))


d = TideDesign(__file__, 'Twin-Tides', [.26, -1, 1.22])
d.steps, d.initial, d.cycle = 720, .12, 16
X, R, ARM_Z, THROW = 224, 72, 59, 35
outer = rect(47.5, 0, 493, 232, 19)
mounts = [(-A, 0, 12), (A, 0, 12)]
crank = [(X, 0, 12.4)]
cap = outer.intersection(sh.box(175, -120, 300, 120))
lake = outer.intersection(sh.box(-210, -120, 175, 120))
# Fixed posts support the scenery through the hollow rotating hubs.
d.sheet('Back', outer, 9, mounts + crank)
d.put('Back', 'Walnut', layer=-4)
rear = outer.difference(sh.union_all([circle(90, -A), circle(90, A), circle(62, X)]))
d.sheet('DriveFrame', rear, 12)
d.put('DriveFrame', 'Birch', z=9, layer=-3)
d.sheet('Deck', outer, 6, [(x,0,18.6) for x in (-A,A)] + crank)
d.put('Deck', 'Walnut', z=21, layer=0)
d.sheet('TimingWheel', gear(42), 9, [(0,0,18)])
d.sheet('InputWheel', gear(28), 9, [(0,0,12)])
d.sheet('HubTube', circle(9), 26, [(0,0,12.4)], 'Acetal')
d.sheet('HubWasher', circle(12), 1, [(0,0,18.6)], 'Acetal')
d.sheet('Thrust', circle(11), 1, [(0,0,12.5)], 'Acetal')
d.round('Post', 12, 49, 'Fixed hardwood dowel')
d.round('CrankAxle', 12, ARM_Z, 'Hardwood dowel')
d.moves.update(left=lambda t: [-A,0,0,-720*t], right=lambda t: [A,0,0,720*t],
               input=lambda t: [X,0,0,-1080*t])
for x,g in [(-A,'left'), (A,'right'), (X,'input')]:
    side = g == 'input'
    d.put('InputWheel' if side else 'TimingWheel', 'Teal' if side else 'Amber',
          rz=180/42 if g == 'right' else 0, z=10.5, group=g, layer=-2)
    for z, level in [(9,-2.5), (20,-1.5)]:
        d.put('Thrust' if side else 'HubWasher','Ink',z=z,group=g,layer=level)
    if side:
        d.put('CrankAxle','Walnut',group=g,layer=-1)
    else:
        d.put('Post','Walnut',x=x,layer=-3.5)
        d.put('HubTube','Steel',z=10.5,group=g,layer=-1)

# Crossweave's fork profiles, below the guide so the shoes mask the drive.
fork = sh.LineString([(68,0),(90,0)]).buffer(6.55,quad_segs=8)
fork = fork.union(sh.Polygon([(76,-6.55),(86,-8.6),(86,8.6),(76,6.55)]))
wheel = circle(83.4).difference(sh.union_all([turn(fork,i*30) for i in range(12)]))
d.sheet('Star', wheel, 9, [(0,0,18)])
for g in ['left','right']:
    d.put('Star','Deep',z=27.5,group=g,layer=1)
rim = outer.difference(rect(0,0,352,180,66))
d.sheet('Rim', rim, 10, crank)
d.put('Rim','Birch',z=27,layer=.75)

alpha = math.acos(R/A)
def station(u):
    side = -1 if u%2 < 1 else 1
    a = 2*pi*(u%1)
    r = R/math.cos(max(0,alpha-min(a,2*pi-a)))
    direction = max(alpha,min(2*pi-alpha,a))
    # +X of the hull points forward for clockwise input. Unwrap at both transfers.
    yaw = math.degrees(-side*direction) + 270 + (360 if side == 1 else 0)
    return side*(A-r*math.cos(a)), r*math.sin(a), yaw

arc = sh.LineString([station(u)[:2] for u in np.linspace(0,1,321)])
arc = arc.simplify(.002)
route = arc.union(scale(arc,-1,1,origin=(0,0)))
def banks(name, blank, half, z, color, level, holes):
    water = route.buffer(half,quad_segs=6)
    group = sorted(sh.get_parts(blank.difference(water)),key=lambda p:-p.area)
    assert len(group)==3
    d.sheet(name+'Edge',group[0],6,holes)
    d.put(name+'Edge',color,z=z,layer=level)
    for p,s,x in zip(sorted(group[1:],key=lambda p:p.centroid.x),['L','R'],[-A,A]):
        d.sheet(name+s,p,6,[(x,0,12)])
        d.put(name+s,color,z=z,layer=level)
    return water
channel = banks('Guide',outer,6.7,37,'Deep',2,crank)
slit = banks('Water',lake,2.4,43,'Teal',3,[])
d.sheet('SideCap',cap,12,crank)
d.put('SideCap','Walnut',z=43,layer=3)

# Land has its own STL for each relief cut. STEP includes the stock envelopes.
shore = max(sh.get_parts(lake.difference(route.buffer(16))),key=lambda p:p.area).simplify(.015)
d.sheet('Shore',shore,STOCK['Shore'],stock='Relief')
d.put('Shore','Birch',z=49,layer=4)
for k,x in [('Rainier',-A),('StHelens',A)]:
    d.sheet(k,circle(54),STOCK[k],stock='Relief')
    d.put(k,'Maple',x=x,z=49,layer=4)

shoe = sh.LineString([(-10,0),(10,0)]).buffer(5,quad_segs=8)
hull = sh.Polygon([(-12,-7),(4,-7),(13,0),(4,7),(-12,7)]).buffer(1.7)
d.sheet('Runner',shoe,5.5,[(0,0,3)],'Acetal')
d.sheet('Sleeve',circle(6),10,[(0,0,3.3)],'Acetal')
d.round('Pin',3,30,'Brass rod')
d.sheet('Hull',hull,7,[(0,0,3)],'Hardwood')
d.sheet('Cabin',rect(0,0,13,11,2),4,stock='Hardwood')
d.round('Funnel',4,3,'Walnut dowel')
ticks = [0,5,10,15,20]
for i,tick in enumerate(ticks):
    g = 'counter'+str(i)
    def boat(t,j=tick):
        x,y,a = station(j/12-2*t)
        return [x,y,0,a]
    d.moves[g] = boat
    d.put('Sleeve','Ink',z=27.25,group=g,layer=1.2)
    d.put('Runner','Deep',z=37.25,group=g,layer=2.3)
    d.put('Pin','Steel',z=27.25,group=g,layer=2.6)
    d.put('Hull',['Red','Amber','Blue','Mint','Walnut'][i],z=50.25,group=g,layer=4.5)
    d.put('Cabin','Maple',x=-2,z=57.25,group=g,layer=5)
    d.put('Funnel','Walnut',x=-4,z=61.25,group=g,layer=5.5)

# A removable D-ended crank, wholly on the right-hand extension.
male = circle(6).intersection(sh.box(-7,-7,4,7))
d.sheet('DriveTip',male,12,stock='ShaftDetail')
d.put('DriveTip','Walnut',z=ARM_Z,group='input',layer=5)
opening = male.buffer(.18,quad_segs=3)
for y in (-math.sqrt(20),math.sqrt(20)):
    opening = opening.union(circle(1.05,3.8,y))
lever = sh.LineString([(0,0),(THROW,0)]).buffer(12,quad_segs=12)
d.sheet('Handle',lever.difference(opening),12,[(THROW,0,10)])
d.put('Handle','Amber',z=ARM_Z,group='input',layer=6)
d.round('HandlePeg',10,44,'Hardwood dowel')
d.put('HandlePeg','Walnut',x=THROW,z=ARM_Z,group='input',layer=6.5)
d.sheet('PalmGrip',circle(12),32,[(0,0,10)],'Hardwood')
d.put('PalmGrip','Maple',x=THROW,z=ARM_Z+12,group='input',layer=7)

def check():
    check_gears()
    for a in np.linspace(0,360/28,61):
        assert not turn(gear(28),-a,X).intersects(turn(gear(42),180/42+a*2/3,A))
    margin = X - THROW - 12 - lake.bounds[2]
    assert margin >= 2
    assert rim.intersection(sh.union_all([circle(84,x) for x in (-A,A)])).is_empty
    print('Crank sweep outside lake by', margin, 'mm')
    land = sh.union_all([shore,circle(54,-A),circle(54,A)])
    sh.prepare(land)
    sh.prepare(channel)
    sh.prepare(slit)
    clear = 100
    for i in range(1441):
        t = i/1440
        x,y,_,a = d.moves['counter0'](t)
        assert channel.contains(turn(shoe,a,x,y)), ('shoe',t)
        assert slit.contains(circle(1.5,x,y)), ('pin',t)
        assert not land.intersects(turn(hull,a,x,y)), ('boat',t)
        for side in (-1,1):
            if math.hypot(x-side*A,y)<90:
                polar = math.degrees(math.atan2(y,x-side*A))
                off = (polar-side*720*t+15)%30-15
                r = math.hypot(x-side*A,y)
                assert wheel.distance(sh.Point(r*math.cos(math.radians(off)),r*math.sin(math.radians(off))))>6, ('slot',t,side)
        points = [station(j/12-2*t)[:2] for j in ticks]
        clear = min(clear, min(math.dist(p,q) for n,p in enumerate(points) for q in points[n+1:]))
    assert clear > 32
    print('1441 poses clear, minimum sampled centre distance',round(clear,3))
    for k in STOCK:
        obj = tr.load_mesh(d.root/(k+'.stl'))
        assert obj.is_volume and obj.bounds[0,2]==0 and obj.bounds[1,2]<=STOCK[k]
        print(k,'watertight',len(obj.faces),'faces')
    for move in d.moves.values():
        assert np.allclose(motion(move(0)),motion(move(1)))

if __name__ == '__main__':
    d.run(check)
