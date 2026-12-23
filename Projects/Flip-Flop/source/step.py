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
        body=cq.Solid.extrudeLinear(wire(p),ins,(0,0,12))
    else:
        d,h=rounds[k]
        body=cylinder(d/2,h,z=-h/2)
        if k=='KeyShaft':
            body=body.cut(cq.Solid.makeBox(10,20,12,(-5,-10,44.5)))
    assert body.isValid() and len(body.Solids())==1,k
    return body

def export():
    models={k:solid(k) for k in counts}
    assy=cq.Assembly(name='Flip-Flop')
    palette={'Pale':(.96,.84,.6),'Teal':(.06,.47,.44),'Lake':(.09,.30,.53),'Birch':(.9,.73,.51),'Amber':(.98,.61,.09),'Hub':(.66,.38,.20)}
    for name,k,c,m in items:
        m=np.array(m)
        rot=tr.transformations.euler_from_matrix(m)
        loc=cq.Location(tuple(m[:3,3]),tuple(np.degrees(rot)))
        assy.add(models[k],name=name,loc=loc,color=cq.Color(*palette[c]))
    assy.export(str(ROOT/'Flip-Flop.step'))
    print('STEP assembly',len(items),'parts',flush=True)

if __name__=='__main__':export()
