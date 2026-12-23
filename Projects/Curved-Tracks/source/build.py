"""One lane, two identical running rails and stops, concealed coupling."""
from geometry import *
import cadquery as cq
from profiles import SheetPart,path,rect,document,save,sheet
DX.mkdir(exist_ok=True)
def slot(x,y,w,h):
    return rect(x-(w+FIT)/2,y-(h+FIT)/2,w+FIT,h+FIT,'D',BIT)

def bottom(xs,w,z=12):
    pts=[]
    for c in xs:
        a,b=c-w/2,c+w/2
        pts.extend([(a,z,'D'),(a,.5),(b,.5),(b,z,'D')])
    return pts

def rail_profile():
    pts=path([(-END,12),*bottom(TABS,80),(END,12),(END,PEAK),(-END,PEAK)],BIT)
    pts[-2]=(END,PEAK,-tan(asin(END/R)/2))
    return pts

def end_profile():
    a,b=29.8,41.5
    return path([(-a,12),*bottom([0],34),(a,12),(a,50,'D'),(b,50),(b,92),(a,92,'D'),
            (a,156,10),(-a,156,10),(-a,92,'D'),(-b,92),(-b,50),(-a,50,'D')],BIT)

def deck_holes(xs):
    return [slot(c,y,80,12) for c in xs for y in (-36,36)]

deck=SheetPart('Base',12,rect(-450,-58,900,111),deck_holes(TABS)+[slot(c,0,12,34) for c in (-420,420)])
rail=SheetPart('Rail',12,rail_profile(),[slot(c,71,12,42) for c in (-420,420)])
stop=SheetPart('Stop',12,end_profile())
# Run an R1 bearing roundover along the inside running edge after profiling.
edge=[e for e in rail.solid.Edges() if e.geomType()=='CIRCLE' and e.Length()>800 and abs(e.Center().z)<.001]
assert len(edge)==1
finished=rail.solid.Solids()[0].fillet(EASE,edge)
assert finished.isValid()
def box(x,y,z,a,b,c):
    return cq.Solid.makeBox(a,b,c,(x,y,z))
def disk(x,y,r,d):
    return cq.Solid.makeCylinder(r,d,(x,y,6),(0,1,0))
rim=box(-450,53,0,900,6,12)
for x in MAGS:
    rim=rim.cut(disk(x,53,4.1,5.1))
assert rim.isValid()
parts={'Base':deck.solid,'Rail':finished,'Stop':stop.solid,'Carrier':rim,
       'Steel':box(-450,-59,0,900,1,12),'Magnet':disk(0,53,4,5),
       'Ball':cq.Solid.makeSphere(BALL,angleDegrees1=-90)}
def loc(x=0,y=0,z=0):
    return cq.Location((x,y,z))
def rot(axis,angle):
    return cq.Location((0,0,0),axis,angle)
def lane(y=0,x=-350,tint='Vermilion',ball=True):
    items=[]
    def add(key,finish,placement=loc()):
        items.append((key+'_'+str(len(items)),key,finish,loc(0,y)*placement))
    add('Base','Birch')
    front=loc(0,-30)*rot((1,0,0),90)
    add('Rail','Birch',front)
    add('Rail','Birch',rot((0,0,1),180)*front)
    for p in [-426,414]:
        add('Stop','Birch',loc(p)*rot((1,1,1),120))
    add('Carrier','Carrier')
    add('Steel','Steel')
    for a in MAGS:
        add('Magnet','Magnet',loc(a))
    if ball:add('Ball',tint,loc(x,0,height(x)))
    return items
def output(items,name):
    assy=cq.Assembly(name=name)
    colors={'Birch':(.9,.73,.47),'Vermilion':(.94,.24,.1),'Steel':(.54,.62,.65),
            'Carrier':(.77,.49,.25),'Magnet':(.36,.43,.48)}
    for label,key,color,location in items:
        assy.add(parts[key],name=label,color=cq.Color(*colors[color]),loc=location)
    assy.export(str(ROOT/(name+'.step')))
def view(data,items,key):
    data[key]=[]
    for name,p,color,location in items:
        if p not in data['meshes']:
            vs,fs=parts[p].tessellate(.006,.085)
            data['meshes'][p]=[[[round(v,5) for v in q.toTuple()] for q in vs],fs]
        m=location.wrapped.Transformation()
        mat=[[m.Value(i,j) for j in range(1,5)] for i in range(1,4)]+[[0,0,0,1]]
        data[key].append((name,p,color,mat))
def image_data():
    data=dict(params=params(),meshes={},views={
        'lane':[[-.65,-1.55,1.05],1740,790,1.10,'Curved-Tracks'],
        'pair':[[-.95,-1.48,1.66],1570,960,1.10,'Together'],
        'apart':[[1.2,-1.4,1.3],1350,880,1.14,'Joint']})
    view(data,lane(),'lane')
    view(data,lane(-59,-262)+lane(59,196,'Blue'),'pair')
    # Detail from the last coupling station with the carrier drawn away.
    detail=[]
    for j,item in enumerate(lane(ball=False)):
        name,p,color,place=item
        if p=='Stop' or p=='Rail':continue
        if p=='Magnet' and place.toTuple()[0][0]<370:continue
        if p in ['Base','Steel','Carrier']:
            part=parts[p].intersect(box(282,-80,-2,178,160,22))
            parts[p+'End']=part
            p+='End'
        if p=='SteelEnd':place=loc(0,118+47)
        if p=='CarrierEnd':place=loc(0,30)
        if p=='Magnet':place=loc(0,14)*place
        detail.append((name,p,color,place))
    view(data,detail,'apart')
    (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')))
def pocket_file(file,length,stations):
    doc=document({'Outside':7,'Pocket_5p10':4})
    m=doc.modelspace()
    m.add_lwpolyline([(0,0),(length,0),(length,12),(0,12)],close=True,dxfattribs={'layer':'Outside'})
    for x in stations:
        m.add_circle((x,6),4.1,dxfattribs={'layer':'Pocket_5p10'})
    save(doc,DX/file)
def drawings():
    # 920 x 530 layout. Bottom face of rail blanks includes 11.5 mm tabs.
    sheet(DX/'01_Plywood_12mm.dxf',[(deck,10,10,0),(rail,18,132,0),(rail,18,278,0),
          (stop,10,426,1),(stop,184,426,1)],920,530)
    pocket_file('02_Carrier_6mm.dxf',900,[x+450 for x in MAGS])
    d=document({'Outside':7})
    d.modelspace().add_lwpolyline([(0,0),(900,0),(900,12),(0,12)],close=True,dxfattribs={'layer':'Outside'})
    save(d,DX/'03_Steel_1mm.dxf')
    sample=SheetPart('TestDeck',12,rect(-65,-58,130,111),deck_holes([0]))
    def testpiece():
        return SheetPart('TestRail',12,path([(-60,12),*bottom([0],80),(60,12),(60,54),(-60,54)],BIT))
    test=testpiece()
    sheet(DX/'04_Test_12mm.dxf',[(sample,8,8,0),(test,148,8,0),(test,148,72,0)],280,138)
    pocket_file('05_Test_Carrier_6mm.dxf',130,[65])
if __name__=='__main__':
    drawings()
    output(lane(ball=False),'Curved-Tracks')
    output(lane(),'Assembly')
    image_data()
    print('Rail peak',PEAK,'ball floor gap',height(0)-BALL-STOCK,'ball drop',height(TRAVEL)-height(0))
