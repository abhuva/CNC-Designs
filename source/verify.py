from pathlib import Path
import cadquery as cq

from build import row,assembly,parts,N,root,step,rail_c,span,sideplay,gap,bore,ear,card_t,body,disc_t,od,disc_in,disc_c,rail_in,rail_out,overlap,engagement,th,fit,bit,along,orient,move,tilt,xs,z0
from itertools import combinations
from math import degrees
def validate(filename,n,expected=None):
    imported=cq.importers.importStep(str(root/filename)).val()
    solids=imported.Solids()
    assert len(solids)==n
    assert imported.isValid()
    vol=sum(s.Volume() for s in solids)
    if expected:
        assert abs(sum(parts[key].Volume() for name,key,color,loc in expected)-vol)<.01
    print(filename,len(solids),'solids',round(vol,2),'cubic mm')
def check_joints():
    trial=assembly(True,[N-1])
    items=[(name,parts[key].located(loc)) for name,key,color,loc in trial]
    boxes=[p.BoundingBox() for name,p in items]
    tested=set()
    for i,j in combinations(range(len(items)),2):
        a,b=boxes[i],boxes[j]
        if any(min(getattr(a,k+'max'),getattr(b,k+'max'))-max(getattr(a,k+'min'),getattr(b,k+'min'))<.00001 for k in 'xyz'): continue
        n,s=items[i];m,t=items[j]
        key=(n.split('_')[0],m.split('_')[0])
        if key in tested and 'Card' not in key: continue
        vol=s.intersect(t).Volume()
        assert vol<.0001,(n,m,vol)
        tested.add(key)
    print('Joint pairs',sorted(tested))
if __name__=='__main__':
    validate('Single_lane.step',37,assembly(True,[N-1]))
    validate('Domino.step',173,assembly())
    validate('Disc.step',1)
    import math
    rim=od/2-bit/2-math.hypot((card_t+fit)/2-bit/math.sqrt(8),(ear+fit)/2-bit/math.sqrt(8))
    print('Minimum rim at cutter relief',rim)
    assert gap>0 and rim>1 and span+sideplay<step/2
    assert (bore-od)/2==gap
    for i in range(201):
        y=sideplay*(i/100-1)
        assert overlap(y)>=engagement-1e-8
        assert disc_in+y>body/2+sideplay
    print('Overlap at -1, 0, +1', [overlap(y) for y in (-sideplay,0,sideplay)])
    print('Gap with card and neighbour moving toward each other',disc_in-body/2-2*sideplay)
    print('Minimum gap between neighbouring lanes',step-2*(span+sideplay))
    print('End angles', [round(degrees(t),2) for t in row.pose(0)])
    check_joints()
    # Test the nearly horizontal pair at opposing axial limits in both directions.
    for phase in (0,N-1):
        angles=row.pose(phase)
        i,j=(N-1,N-2) if phase==0 else (0,1)
        for side in (-1,1):
            card=parts['Card'].located(move(xs[i],side*sideplay,z0)*tilt(angles[i])*move(-card_t/2,0,0)*orient)
            # Shift the neighbour in the opposite direction. Its disc must clear the card.
            disc=parts['Disc'].located(move(xs[j],side*(disc_c-sideplay)+disc_t/2,z0)*tilt(angles[j])*along)
            d=card.distance(disc)
            print('Closest disc to adjacent card',phase,side,d)
            assert d>.499

