"""One split rail tenon and one solid tenon at the actual tight spacing."""
from build import SheetPart,tabwidth,tabs,recess,slot,bit,th,tabdepth,sheet,dx,root,path,rect
import ezdxf
from profiles import document,save
from ezdxf.addons.drawing import matplotlib as plot
def sample(name,points):
    return SheetPart(name,th,recess(path(points,bit)))
one=sample('One piece',[(-36,0),*tabs([0]),(36,0),(36,46),(-36,46)])
lower=sample('Lower',[(-36,0),(-30,0,'D'),(-30,-24),(4,-24),(4,46),(-36,46)])
cap=sample('Cap',[(4,-24),(30,-24),(30,0,'D'),(36,0),(36,46),(4,46)])
receiver=SheetPart('Receiver',th,rect(0,0,66,92,3),[slot(x,46,th,tabwidth) for x in [23,43]])
sheet(dx/'Test_Tenons_12mm.dxf',[(receiver,10,10,0),(one,88,10,0),(lower,172,10,0),(cap,224,10,0)],266,112)
doc=document({'Wood':7,'Seat':4,'Notes':7,'Outline':3})
m=doc.modelspace()
def note(x,y,string,h=3):
    m.add_text(string,dxfattribs={'height':h,'layer':'Notes'}).set_placement((x,y))
def line(a,b,layer='Seat'):
    m.add_line(a,b,dxfattribs={'layer':layer})
def box(x,y,w,h,layer='Wood'):
    m.add_lwpolyline([p[:2] for p in rect(x,y,w,h)],close=True,dxfattribs={'layer':layer})
def dim(a,b,where,angle=0):
    m.add_linear_dim(base=where,p1=a,p2=b,angle=angle,dimstyle='Standard',
        dxfattribs={'layer':'Seat'},override={'dimtxt':2.4,'dimexe':1.2,'dimexo':.6,'dimasz':1.5,'dimgap':.7,
            'dimdec':2,'dimzin':8,'dimtad':1,'dimclrd':2,'dimclre':2,'dimclrt':2}).render()
note(0,220,'DOMINO   /   R04      Removable frame',7)
note(0,210,'1:1   mm       Newton V01 profile       12 mm plywood       Review drawing only',3.3)
note(0,194,'01    Split tenon',4.4)
lower.draw(m,4,103,0,'Wood')
cap.draw(m,44,103,0,'Wood')
line((0,115),(80,115),'Outline')
dim((10,103),(70,103),(0,94))
dim((70,103),(76,127),(89,0),90)
dim((10,103),(10,115),(-4,0),90)
line((70,111),(82,102))
note(75,97,'R2',2.8)
note(2,182,'34 lower  +  26 cap')
note(108,194,'02    Twin mortises',4.4)
receiver.draw(m,115,90,0,'Wood')
dim((138,166),(158,166),(0,188))
note(108,80,'60.25 x 12.25     /     R1.5875 relief')
note(213,194,'03    Seated ring',4.4)
one.draw(m,222,103,0,'Wood')
box(208,115,20,12,'Outline')
box(288,115,20,12,'Outline')
for x in [228.2,287.8]:
    m.add_circle((x,111),1.75,dxfattribs={'layer':'Seat'})
line((228,111),(288,111))
dim((288,111),(294,127),(312,0),90)
note(214,182,'Groove centre 4 beyond face')
note(213,90,'Ring cord 3.5   /   confirm free size')
note(0,65,'04    Underside clearance',4.4)
box(0,32,144,12)
for x in [1,131]: box(x,14,12,18)
for x in [19,113]:
    box(x,20,12,12)
    for xx in [x-1.8,x+13.8]: m.add_circle((xx,28),1.75,dxfattribs={'layer':'Seat'})
line((-5,14),(149,14),'Outline')
dim((13,14),(13,32),(-5,0),90)
dim((31,14),(31,20),(43,0),90)
note(0,2,'144 wide trial base    /    strips on edge')
note(171,65,'05    Support strips and ring counts',4.4)
for i,s in enumerate(['Full board    2 x 924  +  2 x 598','Trial lane     2 x 924  +  2 x 142',
              'All strips 18 high x 12 thick.','Full board    20 end rings  +  36 underneath',
              'Trial lane     4 end rings  +  8 underneath','Check the two closest rings on the test piece.']):
    note(171,51-8*i,s)
save(doc,dx/'00_Joints.dxf')
plot.qsave(ezdxf.readfile(dx/'00_Joints.dxf').modelspace(),str(root/'Joints.png'),dpi=120,size_inches=(13,9))

