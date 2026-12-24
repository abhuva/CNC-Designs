"""Neutral flat stock for editing the connectors. Relief masters are the STLs."""
from geometry import *
import cadquery as cq
for name,p,h in [('Trail-Flat',LARGE,30),('Pattern-Flat',SMALL,9)]:
    outline=cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in list(p.exterior.coords)[:-1]],close=True)
    obj=cq.Solid.extrudeLinear(outline,[],(0,0,h))
    f=ROOT/(name+'.step')
    assert obj.isValid()
    cq.exporters.export(obj,str(f))
    part=cq.importers.importStep(str(f)).val()
    assert part.isValid() and abs(part.Volume()-p.area*h)<.1
    print(name,'STEP reopened')
