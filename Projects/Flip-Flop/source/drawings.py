"""Through profiles at 1:1, an independent rocker trial and a non-cutting drawing."""
from model import *
from shapely.affinity import translate, rotate as turn
import csv,ezdxf


def document():
    doc=ezdxf.new('R2010',setup=True)
    doc.units=4
    for name,color in [('Outside',7),('Inside',3),('Drill',5),('Stock',8),('Notes',2),('Pins',1)]:
        doc.layers.add(name,color=color)
    return doc,doc.modelspace()

def draw(m,key,x,y):
    outer,holes,cut=profiles[key]
    for layer,contour in [('Outside',outer)]+[('Inside',q) for q in cut]:
        m.add_lwpolyline([(a+x,b+y) for a,b in list(contour.exterior.coords)[:-1]],
                         close=True,dxfattribs={'layer':layer})
    for a,b,d in holes:
        m.add_circle((a+x,b+y),d/2,dxfattribs={'layer':'Drill'})

def label(m,x,y,s,h=12):
    m.add_text(s,height=h,dxfattribs={'layer':'Notes'}).set_placement((x,y))

cutqty=Counter()
def layout(name,n,shelves):
    doc,m=document()
    y=5
    placed=[]
    for row in shelves:
        h=0
        x=5
        for key in row:
            p=profiles[key][0]
            a,b,c,d=p.bounds
            q=translate(p,x-a,y-b)
            assert all(q.distance(other)>=9.99 for other in placed)
            assert sh.box(4.99,4.99,995,995).covers(q),key
            placed.append(q)
            draw(m,key,x-a,y-b)
            cutqty[key]+=n
            h=max(h,d-b)
            x+=c-a+10
        y+=h+10
    write(doc,name)

def write(doc,name):
    f=DXF/(name+'.dxf')
    doc.set_modelspace_vport(1100,center=(500,500))
    doc.saveas(f)
    check=ezdxf.readfile(f)
    assert check.units==4 and not check.audit().errors
    for ent in check.modelspace():
        if ent.dxf.layer in ('Outside','Inside'):
            assert ent.closed and sh.Polygon(ent.get_points('xy')).is_valid
        if ent.dxf.layer=='Drill':assert ent.dxf.radius>0


leaves=['Rocker']*6
layout('01_Case',1,[['Base','Lid','Guard'],['Bezel','Back','StopCover'],['Side']*2+['Infill','Hood','Hood']])
layout('02_Mechanism',1,[leaves,['RockerRear']+['Cup']*6,
    ['Return']*2+['Partition']*2+['Spacer']*2+['FeedCheek']*2,
    ['Runner']*4+['Feed'],['LidCleat']*2+['Receiver']*2+['Crossbar']*2])
assert cutqty==Counter({k:counts[k] for k in profiles})
layout('03_Front_Option',0,[['Infill']])
plate('TestBack',sh.box(-72,12,72,141),[(0,Z,10.4)],[slot])
layout('04_Rocker_Trial',0,[leaves,['RockerRear','Guard','TestBack']])
with (ROOT/'Parts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Part','Qty','Stock','Width or diameter mm','Length mm','Thickness mm','Sheet','Notes'])
    for k,n in counts.items():
        note={'Infill':'Replace with sheet 03 for clear version','KeyShaft':'Through mortise 10 x 12 at 40 from tip',
              'RockerRear':'Pin projects 11 towards back','Axle':'Fix to Guard only','Head':'Glue to shaft shoulder',
              'Side':'Square or relieve Base slots to suit tabs'}.get(k,'')
        if k in rounds:
            w.writerow([k,n,'Hardwood round',*rounds[k],'','Turned',note])
        else:
            a,b,c,d=profiles[k][0].bounds
            w.writerow([k,n,'Plywood',round(c-a,3),round(d-b,3),12,
                '01' if k in 'Base Lid Guard Bezel Back StopCover Side Infill Hood'.split() else '02',note])
doc,m=document()
label(m,25,956,'FLIP-FLOP   /   R01      +      ASSEMBLY STUDY',22)
label(m,25,920,'REFERENCE ONLY     /     millimetres     /     adult bench prototype',12)
def outline(points,layer='Stock'):
    m.add_lwpolyline(points,close=True,dxfattribs={'layer':layer})
def circle(x,y,r):
    m.add_circle((x,y),r,dxfattribs={'layer':'Pins'})
def rect(x,y,w,h):
    outline([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
label(m,25,866,'PLAN     /     390 x 344',14)
draw(m,'Base',220,756)
draw(m,'Lid',220,756)
for s in [-1,1]:
    draw(m,'Cup',220+s*130,756)
    circle(220+s*130,543,40)
label(m,25,452,'Cup centres 260 apart, 61 from front',11)
label(m,25,425,'Inlet D86, centre 187 from front',11)
label(m,524,866,'FRONT     /     264 high',14)
draw(m,'Bezel',725,540)
rect(530,540,390,12)
rect(530,792,390,12)
for s in [-1,1]:
    rect(725+s*130-60,552,120,36)
    circle(725+s*130,592,40)
label(m,524,500,'T-shaped insert behind fixed bezel',11)
label(m,524,473,'Return tunnels 90 wide below hoods',11)
for s,x in [(1,220),(-1,720)]:
    z=177
    label(m,x-190,346,('A    /    SEND RIGHT' if s==1 else 'B    /    SEND LEFT'),14)
    draw(m,'Back',x,z-Z)
    p=turn(rock,s*ANGLE,origin=(0,0))
    outline([(x+a,z+b) for a,b in list(p.exterior.coords)[:-1]],'Pins')
    v=rotate(s*ANGLE)@[34,0,Z+6,1]
    circle(x+v[0],z-Z+v[2],4)
    circle(x,z,5)
    circle(x,z+92,40)
    label(m,x-190,63,'Pivot 76 above floor    /    '+str(s*ANGLE)+' degrees',11)
label(m,25,14,'Rocker R42 seats    +    rear pin D8    +    pivot D10    /    do not cut this drawing',10)
write(doc,'00_Assembly')
print('DXF readback complete. Sheet 01 + 02:',sum(cutqty.values()),'flat parts.',sum(counts.values()),'total.')
