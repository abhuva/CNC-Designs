"""Neutral CAD assembly. The slot, fillet and outside profiles follow the DXF chords."""
from model import *
import cadquery as cq

def wire(p):
    return cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in list(p.exterior.coords)[:-1]],close=True)

def cylinder(r,h,x=0,y=0,z=0,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,(x,y,z),axis)

def solid(k):
    if k in profiles:
        p,holes,cut=profiles[k]
        ins=[wire(q) for q in cut]+[cq.Wire.makeCircle(d/2,(x,y,0),(0,0,1)) for x,y,d in holes]
        body=cq.Solid.extrudeLinear(wire(p),ins,(0,0,thickness[k]))
    elif k=='Spring':
        # Purchased spring envelope, including the bore for the bottom pilot.
        body=cylinder(4.6,30).cut(cylinder(3.8,32,z=-1))
    elif k=='Nut':body=cylinder(4,4,z=-2).cut(cylinder(2.15,6,z=-3))
    elif k=='Ball':body=cq.Solid.makeSphere(8,angleDegrees1=-90)
    else:
        d,h=rounds[k]
        body=cylinder(d/2,h,z=-h/2)
    assert body.isValid() and len(body.Solids())==1,k
    return body

def export():
    models={k:solid(k) for k in counts if k not in marks}
    assy=cq.Assembly(name='Finger-Cascade')
    palette={'Steel':(.62,.67,.71),'Glass':(.81,.95,1,.13),'Pale':(.96,.84,.6),'Teal':(.06,.47,.44),'Lake':(.09,.30,.53),'Birch':(.9,.73,.51),'Amber':(.98,.61,.09),'Hub':(.66,.38,.20)}
    for name,k,c,m in items:
        if k in marks:continue
        m=tilt@np.array(m)
        rot=tr.transformations.euler_from_matrix(m)
        loc=cq.Location(tuple(m[:3,3]),tuple(np.degrees(rot)))
        assy.add(models[k],name=name,loc=loc,color=cq.Color(*palette[c]))
    assy.export(str(ROOT/'Finger-Cascade.step'))
    print('STEP assembly',len(items)-len(marks),'parts',flush=True)

if __name__=='__main__':export()
