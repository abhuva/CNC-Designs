"""Generate review drawings, CNC outlines, the stock schedule and stability figures."""
import csv
from build import *

def document():
    doc=ezdxf.new('R2010',setup=True)
    doc.units=4
    for name,color in [('Outside',7),('Inside',3),('Drill',5),('Stock',8),('Notes',2),('Pins',1)]:
        doc.layers.add(name,color=color)
    return doc,doc.modelspace()

def draw(m,key,x,y):
    outer,cut,holes=parts[key]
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
            p=parts[key][0]
            a,b,c,d=p.bounds
            q=translate(p,x-a,y-b)
            assert all(q.distance(other)>=9.99 for other in placed)
            assert sh.box(5,5,995,995).covers(q),key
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

layout('01_Plinth_x2',2,[['Plinth']])
layout('02_BackBase_x1',1,[['BackBase']])
layout('03_BackTop_x1',1,[['BackTop']])
layout('04_EndBase_x2',2,[['EndBase']])
layout('05_Sides_x2',2,[['FrontBase','FrontTop','EndTop','Splice']])
def fittings():
    return ['Stop']*2+['Fence']*4+['Pivot']*2
layout('06_Through_x2',2,[['Through']]*3+[fittings()]*3+[['Slide']*6])
layout('07_Catch_x1',1,[['Catch'],fittings(),['Slide']*2])
assert cutqty==Counter({k:v for k,v in counts.items() if k in parts}),(counts,cutqty)
# Small independent transfer trial. Two short coupons duplicate the actual ends.
for name,key,offset in [('Outlet','Through',1),('Landing','Catch',-1)]:
    o,c,_=parts[key]
    a=o.difference(c[0]).intersection(sh.box(180 if offset>0 else -460,-100,460 if offset>0 else -180,100))
    assert a.geom_type=='Polygon' and not a.interiors
    parts[name]=(a,[],[])
parts['PinGauge']=(sh.box(0,0,72,168),[],[(36,y,14.4) for y in range(14,168,28)])
doc,m=document()
for k,x,y in [('Outlet',-170,90),('Landing',762,90),('PinGauge',598,10),
              ('Pivot',728,38),('Slide',772,94),('Stop',90,188),('Stop',264,188)]:
    draw(m,k,x,y)
for i in range(4):draw(m,'Fence',364+116*i,188)
write(doc,'08_Test_Ends')

doc,m=document()
def linework(points,layer='Stock',close=True):
    m.add_lwpolyline(points,close=close,dxfattribs={'layer':layer})
def box(x,y,w,h):
    linework([(x,y),(x+w,y),(x+w,y+h),(x,y+h)])
label(m,-495,1590,'CASCADE    /    R02    +    REFERENCE ONLY    /    mm',26)
label(m,-495,1530,f'FRONT     {OPEN*2} clear   /   28 fall per {SPAN}    /    rows counted from 1',15)
box(-495,0,990,36)
for z in [36,764]:
    box(-477,z,477-OPEN,728)
    box(OPEN,z,477-OPEN,728)
    for x in [-PIN,PIN]:
        for i in range(26):
            m.add_circle((x,z+14+i*28),7.2,dxfattribs={'layer':'Drill'})
for i,r in enumerate(ROWS):
    sign=(-1)**i
    M=ramp_pose(r,1,sign)
    stop=424 if i==6 else 408
    for a,b,c,d in [(-460,-18,460,0),(-442,0,-424,74),(stop,0,stop+18,74),(-PIN-TIP,-60,-PIN+HEEL,-18),(PIN-HEEL,-60,PIN+TIP,-18)]:
        linework([(q[0],q[2]) for q in [M@[x,0,h,1] for x,h in [(a,b),(c,b),(c,d),(a,d)]]],'Outside')
    for s,row in [(-sign,r),(sign,r-1)]:
        m.add_circle((s*PIN,50+28*row),7,dxfattribs={'layer':'Pins'})
        label(m,s*(PIN-40)-6,45+28*row,str(row+1))
    label(m,510,50+28*r,'CATCH' if i==6 else ('RIGHT' if sign==1 else 'LEFT'))
label(m,720,1530,'END     2 x 728    /    860 stance',15)
box(720,0,860,36)
draw(m,'EndBase',1150,36)
draw(m,'EndTop',1150,764)
box(1058,606,184,316)
for key,x in [('Through',0),('Catch',1110)]:
    draw(m,key,x,-190)
    label(m,x-460,-70,key.upper()+'    /    920 x 160     /     60 between edges',14)
    for s in (-1,1):
        for y in (-63,63):box(x+(PIN-HEEL if s>0 else -PIN-TIP),-190+y-9,HEEL+TIP,18)
        stop=408 if key=='Through' else 424
        box(x+(stop if s>0 else -442),-270,18,160)
        for y in (-65,65):box(x+(stop-104 if s>0 else -424),-190+y-9,104,18)
label(m,-480,-350,f'18 ply   /   36 laminated base   /   14 pins at {SPAN} centres   /   0, 28 or 56 mm fall',18)
doc.set_modelspace_vport(2150,center=(545,613))
doc.saveas(DXF/'00_Assembly.dxf')
assert not ezdxf.readfile(DXF/'00_Assembly.dxf').audit().errors

with (ROOT/'Parts.csv').open('w',newline='',encoding='utf-8') as file:
    writer=csv.writer(file,lineterminator='\n')
    writer.writerow(['Component','Count','Stock','Width or OD mm','Height or length mm','Thickness mm'])
    for k,n in counts.items():
        v=np.ptp(meshes[k][0],axis=0).round(2)
        writer.writerow([k,n,'Plywood' if k in parts else 'Hardwood',v[0],v[1] if k in parts else v[2],18 if k in parts else ''])

def mass(items,top=1.492):
    values=[]
    for _,k,c,pose in items:
        vol,local=masses[k]
        values.append([vol*650e-9,*((pose@np.r_[local,1])[:3])])
    a=np.asarray(values)
    kg=a[:,0].sum()
    x,y,z=np.average(a[:,1:],axis=0,weights=a[:,0])
    moment=kg*9.81*(430-abs(y))*.001
    return np.round([kg,x,y,z,moment,moment/top],2).tolist()

for name,rows,tall in [('short',[21,14,7],False),('tall',ROWS,True),('two',[47,40],True)]:
    print(name,mass(assemble(rows,1,tall),1.492 if tall else .764))
print('plate pair',mass(items[:2]),'counts',counts)
