"""Domino board • dimension study. Edit constants here, then run with Python."""
from pathlib import Path
import math,json
import cadquery as cq
from profiles import SheetPart,path,rect,document,save,sheet
from motion import Fan
from math import degrees


root=Path(__file__).resolve().parent
dx=root/'DXF'
dx.mkdir(exist_ok=True)
L,W=960,600
lanes,N=5,10
th,card_t=12,6
bit,fit=3.175,.25
step,rail_c,body=114,47,80
ys=[(i-(lanes-1)/2)*step for i in range(lanes)]
rails=[y+s*rail_c for y in ys for s in (-1,1)]
start=66
pitch=(L-2*start)/(N-1)
xs=[start+i*pitch for i in range(N)]
axis,cap,stop=40,32,95
z0=th+axis
inset=25
inner=inset+th
bore=20.0
seat=bore/2
od=bore-1
radius=od/2
disc_t=12
reach,foot,ear=150,4,8
rail_in=rail_c-th/2
rail_out=rail_c+th/2
sideplay=rail_in-body/2
# Keep the disc clear of an adjacent card even if both shift toward one another.
stand=2*sideplay+.5
disc_in=body/2+stand
span=disc_in+disc_t
disc_c=disc_in+disc_t/2
gap=seat-radius
def overlap(shift):
    return min(rail_out,span+shift)-max(rail_in,disc_in+shift)
engagement=min(overlap(-sideplay),overlap(sideplay))
assert 0<gap and engagement>=.6*disc_t and 2*(span+sideplay)<step
assert disc_in-sideplay>rail_in
tabdepth=th-.35
row=Fan(N,pitch,reach,card_t,foot,start-inner,stop-axis)
rtabs=[160,480,800]
etabs=ys[::2]
endtab=14
def slot(cx,cy,w,h):
    return rect(cx-(w+fit)/2,cy-(h+fit)/2,w+fit,h+fit,'D',bit)
def tabs(centres,width):
    result=[]
    for c in centres:
        a,b=c-width/2,c+width/2
        result.extend([(a,0,'D'),(a,-tabdepth),(b,-tabdepth),(b,0,'D')])
    return result
def base(width,rr,ee):
    holes=[slot(x,y,60,th) for x in rtabs for y in rr]
    holes.extend(slot(x,y,th,40) for x in [inset+th/2,L-inset-th/2] for y in ee)
    return SheetPart('Base',th,rect(0,-width/2,L,width,6),holes)
def endwall(width,rr,ee):
    points=[(-width/2,0),*tabs(ee,40),(width/2,0),(width/2,stop,7),(-width/2,stop,7)]
    holes=[slot(y,axis,th,2*endtab) for y in rr]
    return SheetPart('Stop',th,path(points,bit),holes)
def side(top):
    a,b=inner,L-inner
    h=axis
    def profile():
        # Lower half. Crown is mirrored about the seam to form the upper half.
        lo=h-cap if top else 0
        return path([(a,lo),*([] if top else tabs(rtabs,60)),(b,lo),
            (b,h-endtab,'D'),(b+tabdepth,h-endtab),(b+tabdepth,h)]
            +[(a-tabdepth,h),(a-tabdepth,h-endtab),(a,h-endtab,'D')],bit)
    loop=profile()
    j=next(j for j,(x,y,_) in enumerate(loop) if x>b and y==h)+1
    loop[j:j]=[pt for x in reversed(xs) for pt in [(x+seat,h,-1),(x-seat,h,0)]]
    if top: loop=[(x,2*h-y,-u) for x,y,u in loop]
    return SheetPart('Cap' if top else 'Rail',th,loop)
def paddle():
    b=body/2
    pts=[(-span,-foot),(span,-foot),(span,ear-foot),(b,ear-foot,'D'),(b,reach,9),
        (-b,reach,9),(-b,ear-foot,'D'),(-span,ear-foot)]
    return SheetPart('Card',card_t,path(pts,bit))
def make_disc():
    outer=[(-radius,0,1),(radius,0,1)]
    return SheetPart('Disc',disc_t,outer,[slot(0,0,card_t,ear)])
def sample(top):
    # Clip the left outside corner to identify the smallest of the three holes.
    pts=[(0,-25,0),(5,-30,0),(168,-30,0),(168,0,0)]
    for x,d in [(140,bore+.5),(84,bore),(28,bore-.5)]:
        pts += [(x+d/2,0,-1),(x-d/2,0,0)]
    pts.append((0,0,0))
    if top: pts=[(x,-y,-b) for x,y,b in pts]
    return SheetPart('Test upper' if top else 'Test lower',th,pts)
base5=base(W,rails,etabs)
end5=endwall(W-16,rails,etabs)
base1=base(132,[-rail_c,rail_c],[0])
end1=endwall(124,[-rail_c,rail_c],[0])
lower=side(False);upper=side(True);card=paddle();disc=make_disc()
assert step/2>rail_c+th/2
assert all(abs(x-c)>seat+bit for x in xs for c in [inner,L-inner])
parts={'Base':base5.solid,'Stop':end5.solid,'Cap':upper.solid,'Rail':lower.solid,'Card':card.solid,
       'Disc':disc.solid,'Base1':base1.solid,'Stop1':end1.solid}
orient=cq.Location((0,0,0),(1,1,1),120)
along=cq.Location((0,0,0),(1,0,0),90)
def move(x,y,z):
    return cq.Location((x,y,z))
def tilt(t):
    return cq.Location((0,0,0),(0,1,0),degrees(t))
def assembly(single=False,phases=None,detail=False):
    items=[]
    def add(key,color,loc):
        items.append((key+'_%03d'%len(items),key,color,loc))
    marks=[0] if single else ys
    flag='1' if single else ''
    phases=phases or [0]*len(marks)
    if not detail:
        add('Base'+flag,'Birch',move(0,0,0))
        for x in [inset,L-inner]:
            add('Stop'+flag,'Birch',move(x,0,th)*orient)
    for k,(y,phase) in enumerate(zip(marks,phases)):
        for s in [-1,1]:
            for key in ['Rail','Cap']:
                add(key,'Birch',move(0,y+s*rail_c+th/2,th)*along)
        color=['Teal','Amber','Lake','Amber','Teal'][k%5]
        for x,t in zip(xs,row.pose(phase)):
            loc=move(x,y,z0)*tilt(t)
            add('Card',color,loc*move(-card_t/2,0,0)*orient)
            for sign in (-1,1):
                add('Disc','Hub',loc*move(0,sign*disc_c+disc_t/2,0)*along)
    return items
def output_step(items,name):
    assy=cq.Assembly(name=name)
    colors={'Hub':(.67,.38,.16),'Birch':(.9,.73,.47),'Teal':(.02,.61,.58),'Lake':(.14,.37,.66),'Amber':(.97,.64,.12)}
    for label,key,color,loc in items:
        assy.add(parts[key],name=label,color=cq.Color(*colors[color]),loc=loc)
    path=root/(name+'.step')
    assy.export(str(path))
    print(name,len(items),'solids')
def render_data(data,objects,key):
    data[key]=[]
    for name,p,color,loc in objects:
        if p not in data['meshes']:
            vs,fs=parts[p].tessellate(.015,.09)
            data['meshes'][p]=[[v.toTuple() for v in vs],fs]
        m=loc.wrapped.Transformation()
        mat=[[m.Value(i,j) for j in range(1,5)] for i in range(1,4)]+[[0,0,0,1]]
        data[key].append((name,p,color,mat))
def draw_profiles():
    # One 1:1 set in the combined master plus split material layouts.
    doc=document({'Base':7,'Rail':3,'Cap':4,'Card':2,'Stop':5,'Disc':6,'Ear':1,'Notes':7})
    m=doc.modelspace()
    def note(x,y,string,h=8):
        m.add_text(string,dxfattribs={'height':h,'layer':'Notes'}).set_placement((x,y))
    note(0,1090,'DOMINO   /   R03      1:1   mm      REVIEW ONLY',21)
    note(0,1050,'Plain disc pivot   |   Check fit, retention and seam alignment on the sample',12)
    for part,x,y,txt in [(base5,0,400,'01    Base    1x'),(lower,0,292,'02    Lower rail    10x'),
            (upper,0,206,'03    Cap    10x'),(end5,0,40,'04    End stop    2x'),(card,1000,844,'05    Card    50x')]:
        part.draw(m,x,y,0,part.name)
        note(x,y+part.h+10,txt)
    note(1000,775,'06    Disc    100x')
    disc.draw(m,1000,729,0,'Disc')
    m.add_circle((1080,739),seat,dxfattribs={'layer':'Rail'})
    disc.draw(m,1080-radius,739-radius,0,'Disc')
    for i,txt in enumerate([f'Disc OD {od:g} x {disc_t:g}',f'Slot {card_t+fit} x {ear+fit}',f'Ear {card_t} x {ear}',
         f'Disc inset from shoulder {stand:g}',f'Bore {bore:g}',f'Radial gap {gap:.2f}',
         f'Side clearance {sideplay:.1f}',f'Min. overlap {engagement:.1f}','Pitch 92','Axis 40 above deck','Pivot to tip 150']):
        note(1000,688-23*i,txt,7)
    save(doc,dx/'00_Master.dxf')
    sheet(dx/'01_Base_12mm.dxf',[(base5,0,0,0)])
    sheet(dx/'02_Rails_12mm_x2.dxf',[(lower,10,10+i*64,0) for i in range(5)]+
          [(upper,10,330+i*46,0) for i in range(5)]+[(end5,962,4,1)])
    sheet(dx/'03_Cards_6mm_x2.dxf',[(card,10+i*118,8+j*166,0) for j in range(3) for i in range(10) if j*10+i<25])
    sheet(dx/'Trial_Frame_12mm.dxf',[(base1,10,10,0),(lower,10,160,0),(lower,10,230,0),
         (upper,10,300,0),(upper,10,350,0),(end1,10,410,0),(end1,150,410,0)])
    sheet(dx/'Trial_Cards_6mm.dxf',[(card,10+i*118,10,0) for i in range(N)])
    bottom,top=sample(False),sample(True)
    sheet(dx/'Test_Rails_12mm.dxf',[(p,8,8+38*i,0) for i,p in enumerate([bottom,top,bottom,top])],184,160)
    sheet(dx/'Test_Card_6mm.dxf',[(card,8,8,0)],120,180)
    # Reuse a 20-disc layout per lane.
    sheet(dx/f'04_Discs_{disc_t}mm_per_lane.dxf',[(disc,10+30*i,10+30*j,0) for i in range(10) for j in range(2)],310,80)
    sheet(dx/f'Test_Discs_{disc_t}mm.dxf',[(disc,10,10,0),(disc,40,10,0)],70,40)
def detail():
    center=xs[4]
    l=lower.solid.intersect(cq.Solid.makeBox(84,150,20,(center-42,-15,-1))).Solids()[0]
    u=upper.solid.intersect(cq.Solid.makeBox(84,150,20,(center-42,-15,-1))).Solids()[0]
    parts.update(LowerCut=l,UpperCut=u)
    return [('Lower','LowerCut','Birch',move(-center,th/2,0)*along),
            ('Upper','UpperCut','Birch',move(-center,th/2,68)*along),
            ('Disc','Disc','Hub',move(0,disc_t/2,axis+34)*tilt(.34)*along),
            ('Card','Card','Teal',move(0,span+31,axis+34)*tilt(.34)*move(-card_t/2,0,0)*orient)]
def main():
    draw_profiles()
    trial=assembly(True,[N-1])
    board=assembly(False,[0,N-1,(N-1)/2,0,N-1])
    data={'bore':bore,'od':od,'width':disc_t,'ear':ear,'stock':card_t,'meshes':{},'views':{'board':[[-1,-1.34,1.15],1720,1232,1.12,'Domino'],
        'trial':[[-.65,-1.6,.89],1610,700,1.09,'Single_lane'],
        'detail':[[-1.5,-1,.53],984,1180,1.13,'Pivot']}}
    render_data(data,board,'board')
    render_data(data,trial,'trial')
    render_data(data,detail(),'detail')
    (root/'assembly.json').write_text(json.dumps(data))
    row.check()
    output_step(trial,'Single_lane')
    output_step(board,'Domino')
    disc.solid.exportStep(str(root/'Disc.step'))
if __name__=='__main__': main()

