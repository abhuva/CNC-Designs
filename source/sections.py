"""Dimensioned sections for review. These outlines are projections and are not for CAM."""
from build import dx,row,xs,th,z0,stop,card,reach,body,L,inner,inset,foot,span,N,document,save
from profiles import rect
from math import degrees
doc=document({'Frame':7,'Cards':4,'Axes':1,'Notes':7,'Dimensions':2})
m=doc.modelspace()
def note(x,y,string,h=8):
    m.add_text(string,dxfattribs={'height':h,'layer':'Notes'}).set_placement((x,y))
def line(points,layer='Frame'):
    m.add_lwpolyline([p[:2] for p in points],close=True,dxfattribs={'layer':layer})
def dim(base,a,b,angle=0):
    d=m.add_linear_dim(base=base,p1=a,p2=b,angle=angle,dimstyle='Standard',
        dxfattribs={'layer':'Dimensions'},override={'dimtxt':6,'dimexe':3,'dimexo':2,'dimasz':3,'dimgap':2,
            'dimdec':2,'dimzin':8,'dimtad':1,'dimclrd':2,'dimclre':2,'dimclrt':2})
    d.render()
def cross(x,y):
    for dx1,dy1 in [(6,0),(0,6)]:
        m.add_line((x-dx1,y-dy1),(x+dx1,y+dy1),dxfattribs={'layer':'Axes'})
note(0,952,'DOMINO    /    R04      Longitudinal sections',18)
note(0,918,'1:1    mm      |      Card centres. Rail tabs omitted.      |      REVIEW ONLY',9)
for i,(phase,label) in enumerate([(0,'01    Left end raised'),((N-1)/2,'02    Centre transition'),(N-1,'03    Right end raised')]):
    y=(2-i)*315+36
    note(0,y+221,label,10)
    line(rect(0,y,L,th))
    for x in [inset,L-inner]:
        line(rect(x,y+th,th,stop))
        line(rect(x,y-12,th,12))
        for xx in (x-1.8,x+th+1.8): m.add_circle((xx,y-4),1.75,dxfattribs={'layer':'Axes'})
    for x in [6,L-18]: line(rect(x,y-18,th,18))
    m.add_line((0,y-18),(L,y-18),dxfattribs={'layer':'Frame'})
    for j,t in enumerate(row.pose(phase)):
        line([(x+xs[0],Y+y+z0) for x,Y in row.corners(j,t)],'Cards')
        cross(xs[j],y+z0)
    if i==0:
        dim((0,y-33),(0,y),(L,y))
        dim((-29,y),(inset,y+th),(inset,y+th+stop),90)
        dim((995,y),(L,y+th),(xs[-1],y+z0),90)
        dim((0,y+140),(xs[3],y+z0),(xs[4],y+z0))
        note(559,y+142,'10 pivots   /   9 equal spaces',8)
    if i==1:
        dim((0,y-32),(0,y),(xs[0],y+z0))
        dim((0,y-32),(xs[-1],y+z0),(L,y))
    if i==2:
        dim((0,y-32),(inner,y+th),(xs[0],y+z0))
        dim((0,y-32),(xs[-1],y+z0),(L-inner,y+th))
note(1070,855,'Card    /    6 mm',10)
x,y=1140,641
card.draw(m,x-span,y-foot,0,'Cards')
cross(x,y)
dim((0,y+reach+22),(x-body/2,y+reach-9),(x+body/2,y+reach-9))
dim((x+87,0),(x+span,y),(x,y+reach),90)
dim((0,y-30),(x-span,y-foot),(x+span,y-foot))
from build import bore,sideplay,engagement,gap,ear,card_t,disc,disc_t,radius,od,fit,stand
note(1060,545,'Plain disc    /    1:1',9)
disc.draw(m,1080-radius,489-radius,0,'Cards')
m.add_circle((1160,489),bore/2,dxfattribs={'layer':'Frame'})
disc.draw(m,1160-radius,489-radius,0,'Cards')
for s in [-1,1]:
    m.add_line((1160+s*bore/2,489),(1160+s*30,489),dxfattribs={'layer':'Frame'})
dim((0,450),(1080-radius,489),(1080+radius,489))
dim((1201,0),(1160,489-bore/2),(1160,489+bore/2),90)
for i,txt in enumerate([f'Ear {card_t} x {ear}',f'Slot {card_t+fit} x {ear+fit}',f'Disc OD {od:g} x {disc_t}',f'Bore diameter {bore:.2f}',
    f'Radial gap {gap:.2f}',f'Side play +/-{sideplay:.1f}',f'Shoulder to disc {stand:.1f}',f'Min. overlap {engagement:.1f}',
    'Outer face flush','with end of ear']):
    note(1060,412-i*24,txt,8)
save(doc,dx/'00_Sections.dxf')
print('Dimension entities',len(m.query('DIMENSION')))
import ezdxf
from ezdxf.addons.drawing import matplotlib as plot
plot.qsave(ezdxf.readfile(dx/'00_Sections.dxf').modelspace(),str(dx.parent/'Sections.png'),dpi=135,size_inches=(13,10))
