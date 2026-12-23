"""Marble Plate R01. Radius and elevation in mm, measured from the bottom centre."""
from math import sin,cos,pi,sqrt,hypot,atan2,atan,tan,ceil,acos,radians
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R,H=140.,50.
BALL=5.
BED=6.
INNER=4.
WIDTH=12.
PITCH=20.
RADII=[40+i*PITCH for i in range(5)]
RISES=[2.,2.5,3.,3.5,4.]
LEVEL=H-sum(RISES)
ROUND=3.
TEST_MIN,TEST_MAX,TEST_ANGLE,TEST_DROP=22.,134.,44.,25.
# Pick the tangent lip radius so the horizontal opening at the lower lip is exactly 12.
OUTER_X=sqrt(2*BED*INNER-INNER**2)
INNER_X=WIDTH-OUTER_X
LIP=(INNER_X**2+INNER**2)/(2*INNER)-BED
TRACKS=[]
class Outline:
    def __init__(self,x,z):
        self.pts=[(x,z)]
        self.bulges=[]
    def add(self,x,z,b=0.):
        if hypot(x-self.pts[-1][0],z-self.pts[-1][1])<1e-8:return
        self.pts.append((x,z));self.bulges.append(b)
    def arc(self,x,z,turn):
        self.add(x,z,tan(turn/4))
    def segments(self):
        return zip(self.pts,self.pts[1:],self.bulges)
    def vertices(self):
        return [(*p,b) for p,b in zip(self.pts,self.bulges)]
    def sampled(self,tol=.005):
        out=[self.pts[0]]
        for (x,z),(u,v),b in self.segments():
            if b:
                cx=(x+u)/2-(v-z)*(1-b*b)/(4*b)
                cz=(z+v)/2+(u-x)*(1-b*b)/(4*b)
                rad=hypot(cx-x,cz-z);a=atan2(z-cz,x-cx);sweep=4*atan(b)
                n=max(2,ceil(abs(sweep)/(2*acos(1-tol/rad))))
                for i in range(1,n):out.append((cx+rad*cos(a+sweep*i/n),cz+rad*sin(a+sweep*i/n)))
            out.append((u,v))
        return out

def shoulder(depth):
    dz=max(0.,BED+LIP-depth)
    dx=sqrt((BED+LIP)**2-dz*dz)
    return dx,atan2(dz,dx)

def section(test=False):
    a=TEST_MIN if test else 0.
    z=LEVEL-(TEST_DROP if test else 0.)
    path=Outline(a,z)
    for i,(r,rise) in enumerate(zip(RADII,RISES)):
        d=INNER+rise
        x1,t1=shoulder(INNER);x2,t2=shoulder(d)
        bed=z-INNER
        if not test and len(TRACKS)<=i:
            TRACKS.append(dict(radius=r,floor=bed,inner=z,outer=z+rise,
                left=r-x1,right=r+x2,ballZ=bed+BALL,depth=d))
        path.add(r-x1,z)
        path.arc(r-BED*cos(t1),bed+BED-BED*sin(t1),t1-pi/2)
        path.arc(r,bed,pi/2-t1)
        path.arc(r+BED*cos(t2),bed+BED-BED*sin(t2),pi/2-t2)
        if d>BED+LIP:path.add(r+BED,bed+d-LIP)
        z+=rise
        path.arc(r+x2,z,t2-pi/2)
    if test:path.add(TEST_MAX,z)
    else:
        path.add(R-ROUND,z)
        path.arc(R,z-ROUND,-pi/2)
    path.add(path.pts[-1][0],0.)
    path.add(a,0.)
    path.add(a,LEVEL-(TEST_DROP if test else 0.))
    return path

FULL=section()
TEST=section(True)
def parameters():
    return dict(radius=R,height=H,ball=BALL,bed=BED,inner=INNER,width=WIDTH,lip=LIP,
        tracks=TRACKS,profile=FULL.sampled(),test=TEST.sampled(),angle=TEST_ANGLE,drop=TEST_DROP,
        colours=['#137f82','#e58b1b','#2d60ba','#ce4738','#298051'])
if __name__=='__main__':
    (ROOT/'shape.json').write_text(json.dumps(parameters()))
    print(TRACKS)
