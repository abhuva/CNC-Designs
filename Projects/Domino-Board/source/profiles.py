"""One profile for both a closed DXF path and a planar CAD wire. Units in mm."""
import math
import cadquery as cq
import ezdxf
from ezdxf import bbox
from ezdxf.path import make_path
from shapely.geometry import Polygon
from shapely.affinity import translate,rotate

def vadd(a,b,s=1):
    return (a[0]+s*b[0],a[1]+s*b[1])
def unit(a,b):
    return tuple((y-x)/math.dist(a,b) for x,y in zip(a,b))
def path(points,bit=0):
    """Orthogonal vertices. Optional third value is a radius or 'D' for a corner relief."""
    pts=[]
    for i,p in enumerate(points):
        b=p[:2]
        if len(p)<3 or not p[2]:
            pts.append((*b,0))
            continue
        d=unit(points[i-1][:2],b)
        e=unit(b,points[(i+1)%len(points)][:2])
        sign=d[0]*e[1]-d[1]*e[0]
        assert abs(abs(sign)-1)<1e-8
        dog=p[2]=='D'
        r=bit/math.sqrt(2) if dog else p[2]
        pts.append((*vadd(b,d,-r),sign*(1 if dog else math.tan(math.pi/8))))
        pts.append((*vadd(b,e,r),0))
    return pts
def rect(x,y,w,h,r=0,bit=0):
    return path([(x,y,r),(x+w,y,r),(x+w,y+h,r),(x,y+h,r)],bit)
def wire(loop):
    edges=[]
    for (x,y,b),(X,Y,_) in zip(loop,loop[1:]+loop[:1]):
        p=(x,y,0);q=(X,Y,0)
        if b:
            mid=((x+X+b*(Y-y))/2,(y+Y-b*(X-x))/2,0)
            edges.append(cq.Edge.makeThreePointArc(p,mid,q))
        else:
            edges.append(cq.Edge.makeLine(p,q))
    return cq.Wire.assembleEdges(edges)

class SheetPart:
    def __init__(self,name,depth,outer,holes=()):
        self.name=name
        self.depth=depth
        self.loops=[outer,*holes]
        self.solid=cq.Solid.extrudeLinear(wire(outer),[wire(h) for h in holes],(0,0,depth))
        assert self.solid.isValid() and self.solid.Volume()>0,name
        bb=self.solid.BoundingBox()
        self.x0,self.y0=bb.xmin,bb.ymin
        self.w,self.h=bb.xlen,bb.ylen
    def draw(self,m,x,y,angle=0,layer=None):
        def coord(a,b):
            a-=self.x0;b-=self.y0
            return [(x+a,y+b),(x+self.h-b,y+a),(x+self.w-a,y+self.h-b),(x+b,y+self.w-a)][angle%4]
        for j,loop in enumerate(self.loops):
            m.add_lwpolyline([(*coord(a,b),bulge) for a,b,bulge in loop],format='xyb',
                   close=True,dxfattribs={'layer':layer or ('Inside' if j else 'Outside')})

def document(layers):
    d=ezdxf.new('R2000',units=4)
    for k,color in layers.items(): d.layers.add(k,color=color)
    return d

def save(doc,dest):
    m=doc.modelspace()
    ext=bbox.extents(m)
    doc.set_modelspace_vport(height=max(ext.size.y,ext.size.x*.62)*1.13,center=ext.center.xy)
    doc.header['$LUNITS']=2
    doc.header['$MEASUREMENT']=1
    doc.header['$LUPREC']=2
    doc.saveas(dest)
    test=ezdxf.readfile(dest)
    audit=test.audit()
    assert test.units==4 and not audit.errors and not audit.fixes
    return test.modelspace()

def sheet(dest,layout,width=1200,height=600,*,min_x=0):
    doc=document({'Inside':4,'Outside':7})
    for part,x,y,angle in layout:
        part.draw(doc.modelspace(),x,y,angle)
    m=save(doc,dest)
    outlines=[]
    assert len(m)==sum(len(p.loops) for p,*_ in layout)
    entities=iter(m)
    for part,*_ in layout:
        polys=[]; areas=[]
        for _ in part.loops:
            e=next(entities)
            assert e.closed
            poly=Polygon([v.xy for v in make_path(e).flattening(.002,12)])
            assert poly.is_valid and poly.area>0,part.name
            polys.append(poly)
            pts=list(e.get_points('xyb'))
            area=0
            for (x,y,u),(X,Y,_) in zip(pts,pts[1:]+pts[:1]):
                area+=(x*Y-X*y)/2
                if u:
                    theta=4*math.atan(u)
                    r=math.hypot(X-x,Y-y)*(1+u*u)/(4*abs(u))
                    area+=r*r*(theta-math.sin(theta))/2
            areas.append(abs(area))
        out=polys[0]
        assert all(out.contains(h) for h in polys[1:])
        assert abs(areas[0]-sum(areas[1:])-part.solid.Volume()/part.depth)<1e-5,part.name
        a,b,c,d=out.bounds
        assert min(a-min_x,b,width-c,height-d)>=-1e-5,(part.name,out.bounds)
        for prior in outlines: assert out.distance(prior)>=3.2,(part.name,out.distance(prior))
        outlines.append(out)
    print(dest.name,len(outlines),'parts',len(m),'closed profiles')
    return doc

