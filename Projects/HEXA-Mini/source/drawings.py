"""1:1 DXF templates, fit samples and stock schedules for HEXA Mini."""
import csv
import ezdxf
from ezdxf import zoom
from layouts import *
D=ROOT/'DXF'
def sheet():
    doc=ezdxf.new('R2010')
    doc.units=4
    for name,color in [('Outside',7),('Engrave',3),('Reference',5),('Note',2)]:
        doc.layers.add(name,color=color)
    return doc.modelspace()
def save(m,name):
    zoom.extents(m)
    m.doc.saveas(D/(name+'.dxf'))
def line(m,p,layer='Outside'):
    closed=p.geom_type=='Polygon'
    pts=list(p.exterior.coords)[:-1] if closed else list(p.coords)
    m.add_lwpolyline(pts,close=closed,dxfattribs={'layer':layer})
def label(m,x,y,h,s):
    m.add_text(s,height=h,dxfattribs={'layer':'Note'}).set_placement((x,y))
def motif_dxf(m,k,x,y):
    for curve in sh.get_parts(LINES[k].intersection(SMALL)):
        line(m,translate(curve,x,y),'Engrave')
    line(m,translate(SMALL,x,y))

m=sheet()
line(m,SMALL)
save(m,'02_Pattern')
m=sheet()
for i,k in enumerate(MOTIFS):
    motif_dxf(m,k,39+74*i,39)
    label(m,19+74*i,1,3,k)
save(m,'03_Engrave')
m=sheet()
for j in range(4):
    for i in range(5):motif_dxf(m,MOTIFS[(i+2*j)%5],34+72*i,34+70*j)
save(m,'04_Twenty')
m=sheet()
for i in range(3):line(m,translate(SMALL,33+71*i,37))
save(m,'07_TestPatterns')
with (ROOT/'Layouts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Assembly','Axial q','Axial r','Part','Turn CCW degrees','Centre X mm','Centre Y mm'])
    for name,rows in patterns.items():
        for q,r,k,t in rows:w.writerow([name,q,r,k,120*t,*np.round(centre((q,r))*S,3)])
with (ROOT/'Parts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['RELIEF FILE','X span mm','Y span mm','Maximum height mm','Volume litres'])
    import trimesh as tr
    for path in sorted(ROOT.glob('*/*.stl')):
        m=tr.load_mesh(path,process=False)
        w.writerow([path.relative_to(ROOT).as_posix(),*np.round(m.extents,3),round(m.volume/1e6,4)])
print('4 drawing sheets and schedules')
