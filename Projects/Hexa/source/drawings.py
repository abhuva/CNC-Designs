"""1:1 DXF templates, fit samples and stock schedules for both Hexa sets."""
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
for q,r,k,t in cluster:
    v=centre((q,r))
    line(m,place(LARGE,(q,r),t*2),'Reference')
    label(m,v[0]-70,v[1],19,k)
    label(m,v[0]-70,v[1]-34,13,f'({q},{r})')
for cell,i,k in border({(q,r) for q,r,_,_ in cluster}):
    line(m,place(finish(EDGES[k]),cell,i),'Reference')
    x,y=centre(cell)+(A+84)*N[i]
    label(m,x-44,y-6,11,k)
label(m,-750,790,32,'HEXA   /   TRAIL      R01    +    REFERENCE ONLY')
label(m,-750,733,19,'450 point to point    /    389.711 pitch    /    30 base    /    mm')
label(m,-750,-794,18,'3 path tiles   +   4 textures   +   18 removable edges     /     no glue')
save(m,'00_Crossing')
for k,p in [('01_Trail',LARGE),('02_Pattern',SMALL)]:
    m=sheet()
    line(m,p)
    save(m,k)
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
for i,k in enumerate(EDGES):
    q=finish(EDGES[k])
    a,b,c,d=q.bounds
    x=15+(i%4)*245
    y=28+(i//4)*460
    line(m,translate(q,x-a,y-b))
    label(m,x,y-18,8,k)
    assert c-a<235 and d-b<425
save(m,'05_Edges')
# A pair isolated from the real mating outlines. Orient cuts vertically.
m=sheet()
sample=sh.box(A-100,-72,A+100,72)
for j,p in enumerate([LARGE,translate(LARGE,PITCH,0)]):
    q=sample.intersection(p)
    assert q.geom_type=='Polygon'
    line(m,translate(q,10+180*j-q.bounds[0],82))
save(m,'06_TestTrail')
m=sheet()
for i in range(3):line(m,translate(SMALL,33+71*i,37))
save(m,'07_TestPatterns')
m=sheet()
for i,k in enumerate(PORTS):
    x,y=500*(i%4),-540*(i//4)
    line(m,translate(LARGE,x,y),'Reference')
    for j,h in PORTS[k].items():
        u,v=N[j]*111
        label(m,x+u-16,y+v,17,str(30+h))
    label(m,x-55,y,16,k)
    label(m,x-148,y-268,18,f'{k}    /    east = side 0')
label(m,-200,306,25,'HEXA    /    TOP HEIGHT AT EACH PATH EXIT    /    mm    /    REFERENCE ONLY')
save(m,'08_Ports')
with (ROOT/'Layouts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['Assembly','Axial q','Axial r','Part','Turn CCW degrees','Centre X mm','Centre Y mm'])
    for name,rows in {**presets,**patterns}.items():
        for q,r,k,t in rows:w.writerow([name,q,r,k,120*t,*np.round(centre((q,r))*(S if name in patterns else 1),3)])
        if name in presets:
            for cell,i,k in border({(q,r) for q,r,_,_ in rows}):
                w.writerow([name,*cell,k,60*i,*np.round(centre(cell),3)])
with (ROOT/'Parts.csv').open('w',encoding='utf-8',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['RELIEF FILE','X span mm','Y span mm','Maximum height mm','Volume litres','Ports 0 to 5 top heights mm'])
    import trimesh as tr
    for path in sorted(ROOT.glob('*/*.stl')):
        m=tr.load_mesh(path,process=False)
        w.writerow([path.relative_to(ROOT).as_posix(),*np.round(m.extents,3),round(m.volume/1e6,4),
                    ' '.join(str(30+PORTS[path.stem].get(i,0)) for i in range(6)) if path.stem in PORTS else ''])
print('9 drawing sheets and schedules')
