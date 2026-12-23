"""Two stations at board pitch for an edge-rub check with real parts."""
from build import SheetPart,seat,th,dx,pitch,card,disc,disc_t,sheet
def sample(top):
    pts=[(0,-40,0),(160,-40,0),(160,0,0)]
    for x in (34+pitch,34):
        pts.extend([(x+seat,0,-1),(x-seat,0,0)])
    pts.append((0,0,0))
    if top: pts=[(x,-y,-b) for x,y,b in pts]
    return SheetPart('Pair cap' if top else 'Pair rail',th,pts)
lo,hi=sample(False),sample(True)
assert disc_t==th
sheet(dx/'Pair_Frame_and_Discs_12mm.dxf',[(p,10,10+i*50,0) for i,p in enumerate((lo,hi,lo,hi))]+
      [(disc,185,20+i*50,0) for i in range(4)],215,210)
sheet(dx/'Pair_Cards_6mm.dxf',[(card,10,10,0),(card,130,10,0)],250,174)
