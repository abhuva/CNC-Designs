"""Neutral CAD assembly. The slot, fillet and outside profiles follow the DXF chords."""
from build import *
import cadquery as cq

def wire(p):
    return cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in list(p.exterior.coords)[:-1]],close=True)

def cylinder(r,h,x=0,y=0,z=0,axis=(0,0,1)):
    return cq.Solid.makeCylinder(r,h,(x,y,z),axis)

def solid(k):
    if k in parts:
        p,cut,holes=parts[k]
        ins=[wire(q) for q in cut]+[cq.Wire.makeCircle(d/2,(x,y,0),(0,0,1)) for x,y,d in holes]
        body=cq.Solid.extrudeLinear(wire(p),ins,(0,0,18))
        # Mating edge bores drilled in the jig, outside the two-axis cutting files.
        if k.startswith(('Front','Back')):
            for sign in ([1,-1] if k.startswith('Back') else [1]):
                for h in (36,190,364,538,692):
                    body=body.cut(cylinder(4.1,EDGE_LENGTH-15,sign*(495-EDGE_LENGTH-2),h,9,(sign,0,0)))
        if k=='EndBase':
            for y in (-350,-212,212,350):
                body=body.cut(cylinder(4.1,27,y,-1,9,(0,1,0)))
    elif k.endswith('Cap'):
        body=cylinder(12,8,z=-4).cut(cylinder(7 if k=='AxleCap' else 8,10,z=-5))
    else:
        d,h={'Axle':(14,234),'Lock':(16,66),'Edge':(8,EDGE_LENGTH),'Foot':(8,60),'Keeper':(5,36)}[k]
        body=cylinder(d/2,h,z=-h/2)
        if k=='Axle':body=body.cut(cylinder(2.5,20,-10,0,-103,(1,0,0)))
        # Handed mounting at the two ends of the splice is handled below.
        if k=='Lock':body=body.cut(cylinder(2.5,20,0,-10,21,(0,1,0)))
    assert body.isValid() and len(body.Solids())==1,k
    return body

def export():
    models={k:solid(k) for k in counts}
    assy=cq.Assembly(name='Cascade')
    palette={'Teal':(.06,.47,.44),'Lake':(.09,.30,.53),'Birch':(.9,.73,.51),'Amber':(.98,.61,.09),'Hub':(.66,.38,.20)}
    for name,k,c,m in items:
        m=np.array(m)
        if k=='Lock' and m[0,3]<0:m=m@T(rx=180)
        rot=tr.transformations.euler_from_matrix(m)
        loc=cq.Location(tuple(m[:3,3]),tuple(np.degrees(rot)))
        assy.add(models[k],name=name,loc=loc,color=cq.Color(*palette[c]))
    assy.export(str(ROOT/'Cascade.step'))
    print('STEP assembly',len(items),'parts',flush=True)

if __name__=='__main__':export()
