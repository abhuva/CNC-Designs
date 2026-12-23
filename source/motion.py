"""Cross section through the middle of a row. Angles in radians from vertical.
A positive angle points toward the far end (+X). Finite thickness contact.
"""
from math import sin,cos,atan2,asin,hypot,degrees
from itertools import pairwise
from shapely.geometry import Polygon

class Fan:
    def __init__(self,n,pitch,reach,thickness,below,offset,rise):
        self.n,self.p,self.h,self.a,self.b=n,pitch,reach,thickness/2,below
        self.r=hypot(self.h,self.a)
        self.phi=atan2(self.a,self.h)
        if self.h<=pitch:
            raise ValueError('The tip must extend past the next pivot.')
        self.cross=asin(pitch/(2*self.r))-self.phi
        self.end=atan2(offset,rise)-asin(self.a/hypot(offset,rise))
        assert self.end>0 and hypot(offset,rise)<self.h
    def next(self,beta):
        """Angle of a leaning card when its leading top corner touches the adjacent face."""
        return beta+asin((self.p*cos(beta)-self.a)/self.r)-self.phi
    def pose(self,phase):
        """Continuous chain of touching cards, phase 0 to n-1. Outer intervals include end stops."""
        c=self.cross
        i=min(self.n-1,int(phase+0.5))
        lo=0 if i==0 else i-0.5
        hi=self.n-1 if i==self.n-1 else i+0.5
        u=-self.end if i==0 else -c
        v=self.end if i==self.n-1 else c
        t=u+(phase-lo)*(v-u)/(hi-lo)
        angles=[t]
        for j in range(i): angles.insert(0,self.next(angles[0]))
        for j in range(i+1,self.n): angles.append(-self.next(-angles[-1]))
        return angles
    def corners(self,i,t):
        return [(i*self.p+z*sin(t)+x*cos(t),z*cos(t)-x*sin(t))
                for x,z in [(-self.a,-self.b),(self.a,-self.b),(self.a,self.h),(-self.a,self.h)]]
    def check(self,samples=200):
        gap=overlap=0
        for k in range(samples+1):
            q=self.pose((self.n-1)*k/samples)
            polys=[Polygon(self.corners(i,t)) for i,t in enumerate(q)]
            for a,b in pairwise(polys):
                gap=max(gap,a.distance(b));overlap=max(overlap,a.intersection(b).area)
            for a,b in zip(polys,polys[2:]):
                overlap=max(overlap,a.intersection(b).area)
        print('maximum adjacent gap / overlap',gap,overlap)
        assert gap<1e-6 and overlap<1e-6
if __name__=='__main__':
    for n,p,h,t in [(10,94,152,6),(8,101,135,6),(12,75,135,5)]:
        row=Fan(n,p,h,t,5,23,48)
        print([round(degrees(x),1) for x in row.pose(0)])
        row.check(70)
