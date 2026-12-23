"""Through profiles at 1:1, a catch trial and a non-cutting drawing."""
from model import *
from shapely.affinity import translate, rotate as turn
import csv,ezdxf


def document():
    doc=ezdxf.new('R2010',setup=True)
    doc.units=4
    for name,color in [('Outside',7),('Inside',3),('Drill',5),('Stock',8),('Notes',2),('Pins',1),('Paint',4),('Setout',6)]:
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
            if key in ['Deck','TrialDeck']:
                for side in ([1,-1] if key=='Deck' else [1]):
                    for t in [-12.6,4.6]:
                        trace(m,sh.box(side*X+t,30.5,side*X+t+8,49.5),x-a,y-b,'Setout')
                    m.add_circle((x-a+side*X,y-b+19),2.5,dxfattribs={'layer':'Setout'})
            if n and thickness[key]==18:
                for q in marks.values():
                    if p.covers(q):trace(m,q,x-a,y-b,'Paint')
            cutqty[key]+=n
            h=max(h,d-b)
            x+=c-a+10
        y+=h+10
    write(doc,name)

def write(doc,name):
    f=DXF/(name+'.dxf')
    from ezdxf import zoom
    zoom.extents(doc.modelspace())
    doc.saveas(f)
    check=ezdxf.readfile(f)
    assert check.units==4 and not check.audit().errors
    for ent in check.modelspace():
        if ent.dxf.layer in ('Outside','Inside'):
            assert ent.closed and sh.Polygon(ent.get_points('xy')).is_valid
        if ent.dxf.layer=='Drill':assert ent.dxf.radius>0



def trace(m,p,x,y,layer='Stock'):
    m.add_lwpolyline([(a+x,b+y) for a,b in list(p.exterior.coords)[:-1]],
                     close=True,dxfattribs={'layer':layer})
layout('01_Deck_12',1,[['Deck'],['Skid','Skid']])
layout('02_Guides_18',1,[['Crown','Apron'],['LeftGuide','RightGuide']])
keyset=['Cheek','Cheek','Hammer','Touch']
layout('03_Keys_8',1,[keyset*2])
layout('04_Shield_3',1,[['Shield']])
assert cutqty==Counter({k:counts[k] for k in profiles})
notes={'Nut':'M4 locknut. Envelope only. Check actual stack.','Bolt':'M4 x 40 through screw, head shown separately',
       'Cap':'Included with bolt. Do not count twice','Spring':'Light compression spring, OD 9.2 nominal, installed height 30, match by force',
       'Pilot':'Bottom spring locator','Limit':'Fix in hammer only','Axle':'Retain in cheeks, free in hammer',
       'Ball':'Polished steel, matched set','Hammer':'Close hardwood grain from tip to pivot'}
with (ROOT/'Parts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Part','Qty','Stock','Width or diameter mm','Length mm','Thickness mm','Drawing','Notes'])
    for k,n in counts.items():
        if k in marks:continue
        if k in profiles:
            a,b,c,d=profiles[k][0].bounds
            h=thickness[k]
            w.writerow([k,n,{3:'Polycarbonate',8:'Birch ply',12:'Birch ply',18:'Birch ply'}[h],round(c-a,3),round(d-b,3),h,
                         {12:'01',18:'02',8:'03',3:'04'}[h],notes.get(k,'')])
        else:
            d,h={**rounds,'Ball':(16,''),'Nut':(8,4),'Spring':(9.2,30)}[k]
            w.writerow([k,n,'Wood' if k=='Pilot' else 'Purchased',d,h,'','',notes[k]])
# Split the 155 x 146 mm test corner by stock. Its open edges must be stopped on the jig.
window=sh.box(20,0,175,146)
for k in ['Deck','Crown','Apron','RightGuide','Shield']:
    p,holes,cut=profiles[k]
    q=p.intersection(window)
    plate('Trial'+k,q,thickness[k],[b for b in holes if q.contains(sh.Point(*b[:2]))])
layout('05_Trial_12',0,[['TrialDeck']])
layout('06_Trial_18',0,[['TrialCrown','TrialApron','TrialRightGuide']])
layout('07_Trial_8',0,[keyset])
layout('08_Trial_3',0,[['TrialShield']])

doc,m=document()
label(m,15,458,'FINGER CASCADE   /   R01     +     ASSEMBLY STUDY',14)
label(m,15,428,'Reference only    /    mm    /    board coordinates before 5 degree tilt',8)
for k in ['Deck','Crown','Apron','LeftGuide','RightGuide']:draw(m,k,197,107)
for s in (-1,1):
    for x in (-12.6,4.6):trace(m,sh.box(x,28.5,x+8,51.5),197+s*X,107)
    trace(m,profiles['Touch'][0],197+s*X,107)
    for i in range(2 if s==-1 else 1):
        t=queue(i)
        m.add_circle((197+s*(X-t),107+seat(t)),8,dxfattribs={'layer':'Pins'})
    m.add_lwpolyline([(197+s*x,107+y) for x,y in [(-X,Y)]+path()+[(X,Y)]],dxfattribs={'layer':'Stock'})
label(m,22,82,'350 x 280    /    keys on 264 centres    /    D16 balls',7)
label(m,22,62,'Rails 18   +   clear cover 3   +   deck 12',7)
for a,y in [(0,305),(PRESS,178)]:
    label(m,408,y+69,'KEY    /    '+str(a)+' degrees',9)
    draw(m,'Cheek',410,y)
    for p in (profiles['Hammer'][0],sh.box(5,42,27,50)):
        trace(m,turn(p,a,origin=PIVOT),410,y,'Pins')
    trace(m,sh.box(0,-12,110,0),410,y)
    m.add_circle((410+(62 if not a else 69.36),y+8),8,dxfattribs={'layer':'Pins'})
label(m,407,125,'Pivot D6   Y43   Z36',7)
label(m,407,108,'Stop D4   Y44   Z22 at rest',7)
label(m,407,91,'Spring axis Y19   /   slot 10',7)
label(m,407,74,'Front edge Y0   /   deck top Z0',7)
write(doc,'00_Assembly')
print('9 DXFs verified, full set',sum(cutqty.values()),'sheet parts')
