"""Generate review meshes from untouched DXFs. Coordinates and viewer dimensions in mm."""
from pathlib import Path
import math, json, hashlib, sys
import ezdxf
from ezdxf.path import make_path
import shapely as sh
from shapely.affinity import translate, rotate, scale
import trimesh as tr
import numpy as np

HERE = Path(__file__).resolve().parent
PROJECTS = HERE.parents[1] / 'Projects'
FOLDERS = ['Juggleboard', 'Tracks', 'Puzzle', 'Newton', 'Domino-Board/Originals']
COLORS = ['Red','Blue','Gold','Green','Teal']
def check(root):
    checks=json.loads((root/'Originals.json').read_text())
    assert len(checks)==len(list((root/'DXF').rglob('*.dxf')))
    for record in checks:
        file=root/record['file']
        assert hashlib.sha256(file.read_bytes()).hexdigest()==record['sha256'], file
        doc=ezdxf.readfile(file)
        assert doc.units==4 and len(doc.modelspace())==record['entities']
        assert not doc.audit().errors
    print(root.name,len(checks),'source checksums and audits passed',flush=True)

def polygons(file,layer='0',minimum=100):
    lines=[]
    for entity in ezdxf.readfile(file).modelspace():
        if entity.dxf.layer==layer and entity.dxftype() in ('ARC','CIRCLE','LINE'):
            points=[tuple(p)[:2] for p in make_path(entity).flattening(.04,12)]
            lines.append(sh.LineString(np.round(points,4)))
    poly,cuts,dangles,invalid=sh.polygonize_full(sh.get_parts(sh.union_all(lines)))
    if cuts.length+dangles.length+invalid.length>.01:
        print(file.name,layer,'unpolygonized mm',round(cuts.length+dangles.length+invalid.length,3))
    return sorted([p for p in poly.geoms if p.area>minimum],key=lambda p:-p.area)

def centre(p):
    x,y,a,b=p.bounds
    return translate(p,-(x+a)/2,-(y+b)/2)

def slab(p,t=12):
    return tr.creation.extrude_polygon(p,t,engine='earcut')

def matrix(pos=(0,0,0),z=0,x=0):
    m=tr.transformations.euler_matrix(math.radians(x),0,math.radians(z))
    m[:3,3]=pos
    return m

class Model:
    def __init__(self,name):
        self.data={'name':name,'models':{},'views':{}}
        self.cache={}
    def mode(self,key,title,note,dir=(-.66,-1.5,1.52),width=1480,height=1030,margin=1.12):
        self.items=[]
        self.data['views'][key]=[dir,width,height,margin,title,note]
        self.data['models'][key]=self.items
    def add(self,key,geometry,color,pose=None,shift=(0,0,0),role='wood',index=-1):
        if key not in self.cache:
            geom=geometry() if callable(geometry) else geometry
            geom.update_faces(geom.nondegenerate_faces())
            geom.remove_unreferenced_vertices()
            assert geom.volume>0 and np.isfinite(geom.vertices).all(),key
            self.cache[key]=[np.round(geom.vertices,4).tolist(),geom.faces.tolist()]
        self.items.append([key,color,(matrix() if pose is None else pose).round(7).tolist(),shift,role,index])
    def ball(self,pos,i,r=40,role='ball',color=None):
        self.add('sphere'+str(r),lambda:tr.creation.icosphere(subdivisions=3,radius=r),color or COLORS[i%5],matrix(pos),(0,0,80),role,i)
    def rod(self,a,b,r,color='Cord',role='line',idx=-1):
        v=np.subtract(b,a)
        m=tr.geometry.align_vectors([0,0,1],v/np.linalg.norm(v))
        m[:3,3]=np.add(a,b)/2
        k=f'rod{r}_{np.linalg.norm(v):.3f}'
        self.add(k,lambda:tr.creation.cylinder(r,np.linalg.norm(v),sections=16),color,matrix()@m,role=role,index=idx)
    def save(self,root):
        self.data['meshes']=self.cache
        (root/'view.json').write_text(json.dumps(self.data,separators=(',',':')),encoding='utf-8')

def board(root):
    model=Model('Juggleboard')
    dx=root/'DXF'
    thickness, radius = 12, 40
    stack = ('Bottom', 'Bottom', 'Top')
    profiles = {}
    for key in dict.fromkeys(stack):
        poly=polygons(next(dx.glob('*_'+key+'.dxf')))[0]
        assert len(poly.interiors)==9
        profiles[key]=rotate(translate(poly,-300,-480),-90,origin=(0,0))
    # A ball rests on the upper edges of the second Bottom sheet.
    rail_z=2*thickness
    height=len(stack)*thickness
    half_gap=profiles['Bottom'].distance(sh.Point(0,0))
    ball_z=rail_z+math.sqrt(radius**2-half_gap**2)
    assert math.isclose(half_gap,30) and ball_z>radius
    model.mode('compact','Compact',f'Two Bottom sheets and one Top sheet. The Ø80 mm balls sit on the middle layer with {ball_z-radius:.2f} mm of clearance above the table along the straight runs.')
    for j,key in enumerate(stack):
        model.add(key,lambda:slab(profiles[key],thickness),'Honey' if key=='Bottom' else 'Maple',
                  matrix((0,0,thickness*j)),(0,0,40*j))
    for j,x in enumerate([-172,154,-65,199,-190]):
        y=240-120*j
        for station in (-220,x,0,220):
            point=sh.Point(station,y)
            assert math.isclose(profiles['Bottom'].distance(point),half_gap)
            assert math.hypot(profiles['Top'].distance(point),ball_z-height)>radius
        model.ball((x,y,ball_z),j,radius)
    for x in (-450,450):
        for y in (-180,180):model.rod((x,y,0),(x,y,height),4,'Walnut','dowel')
    model.save(root)

def tracks(root):
    model=Model('Tracks')
    dx=root/'DXF'
    sheets=[polygons(next(dx.glob('*_'+a+'.dxf'))) for a in ['Bottom','Top']]
    lanes=[min((p for p in pp if len(p.interiors)==5),key=lambda p:p.bounds[0]) for pp in sheets]
    long=[next(p for p in pp if len(p.interiors)==10) for pp in sheets]
    short=next(p for p in polygons(dx/'Juggleboard_Modular.dxf') if p.bounds[1]>970 and len(p.interiors)==6)
    for n,key,title in [(3,'trio','Three lanes'),(5,'five','Five lanes'),(1,'single','Single lane')]:
        model.mode(key,title,'The rounded connector corners face outwards under the lane ends. The 120 mm pitch leaves 2 mm between adjacent lanes.' if n>1 else 'A single 118 × 960 mm lane with two 12 mm layers. Connector holes remain open.')
        base=24 if n>1 else 0
        for i in range(n):
            y=(i-(n-1)/2)*120
            for j,poly in enumerate(lanes):
                model.add('lane'+str(j),lambda:slab(rotate(centre(poly),-90)),['Honey','Maple'][j],matrix((0,y,base+j*12)),(0,y*.40,48+j*62))
            model.ball(([-170,90,201,-114,25][i],y,base+12+math.sqrt(700)),i)
            if n>1:
                for x in [-460,460]:
                    for off in (-32.5,32.5):model.rod((x,y+off,0),(x,y+off,40),4,'Walnut','dowel')
        if n>1:
            for side in (-1,1):
                for j in (0,1):
                    # Both drawings put the R20 corners on the negative X edge
                    # after orienting the bars. Mirror only the right-hand pair.
                    poly=rotate(centre(short),-90,origin=(0,0)) if n==3 else centre(long[j])
                    if side>0:poly=scale(poly,-1,1,origin=(0,0))
                    x=side*462.5
                    # The outside edge is flush with the lane ends and loses
                    # 20 mm at each corner. The full-width straight edge faces in.
                    for end,span in ((480,120*n-40),(445,120*n)):
                        ys=[v for u,v in poly.exterior.coords if math.isclose(x+u,side*end)]
                        assert ys and math.isclose(max(ys)-min(ys),span)
                    holes=sorted((round(h.centroid.x+x,3),round(h.centroid.y,3)) for h in poly.interiors)
                    assert holes==[(side*460,(i-(n-1)/2)*120+d) for i in range(n) for d in (-32.5,32.5)]
                    model.add(f'link{n}_{j}_{side}',lambda:slab(poly),'Teal',matrix((x,0,j*12)),(0,0,-28*(1-j)))
    model.save(root)

def puzzle(root):
    model=Model('Puzzle')
    layouts=sorted((root/'DXF').glob('*.dxf'))
    pp=polygons(layouts[0])
    assert len(pp)==8
    fit=[]
    model.mode('fit','Assembled','Four profiles from the full drawing form a 400 mm square. The viewer uses 12 mm for display. No stock thickness is specified.',(-.4,-1.1,1.7),1310,1090)
    for poly in pp:
        if poly.bounds[1]>=500:continue
        side=int(poly.centroid.x>225)
        row=int(poly.centroid.y>225)
        part=translate(poly,-200-50*side,-200-50*row)
        idx=2*row+side
        fit.append(part)
        model.add('tile'+str(idx),slab(part),['Teal','Gold','Maple','Coral'][idx],matrix(),((2*side-1)*48,(2*row-1)*48,0))
    assert abs(sum(p.area for p in fit)-sh.union_all(fit).area)<.01
    assert len(fit)==4
    for i,f in enumerate(layouts):
        layout=polygons(f)
        assert len(layout)==[8,8,2,2][i]
        model.mode('sheet'+str(i),['Full sheet','Offcuts','Offcut 1','Offcut 2'][i],f.name+' · Parts at the original offsets. The 500 × 1000 guide rectangle is hidden.',(0,-.8,2.1))
        x,y,a,b=sh.union_all(layout).bounds
        for k,poly in enumerate(layout):
            model.add(f'{i}-{k}',slab(rotate(translate(poly,-(x+a)/2,-(y+b)/2),-90,origin=(0,0))),'Maple')
    model.save(root)

def studies(root):
    model=Model('Domino · Original studies')
    dx=root/'DXF'
    model.mode('deck','V1 deck','600 × 960 base with 30 internal contours. Sheet thickness is illustrative. Open construction geometry is hidden.')
    model.add('deck',slab(rotate(centre(polygons(dx/'Domino V1.dxf')[0]),-90)),'Maple')
    for layer,t in [('Plates',6),('Draw',12)]:
        pp=polygons(dx/'Domino Board.dxf',layer)
        model.mode(layer,layer+' layer',f'{len(pp)} closed parts from the {layer} layer. The {t} mm thickness is for display.')
        x,y,a,b=sh.union_all(pp).bounds
        for i,p in enumerate(pp):
            model.add(layer+str(i),slab(translate(p,-(x+a)/2,-(y+b)/2),t),['Teal','Maple','Gold'][i%3])
    model.save(root)

def newton_profiles(source):
    """Photo-matched assembly from the four-sided study. Source coordinates in mm."""
    layer0=polygons(source,'0',1800)
    braces=polygons(source,'layer 1',1800)
    middle=polygons(source,'Layer Unterteil 1',1800)
    faces=polygons(source,'Layer Unterteil 2',1800)
    # Layer 0 carries the mortises. The large centre opening has a line gap
    # at a corner in the source, so use its straight limits and R40 arcs.
    outline=next(p for p in layer0 if p.bounds[1]>1000)
    outline=translate(outline,-400,-1506)
    window=sh.box(-340,-314,340,314).buffer(40,quad_segs=32)
    perimeter=sh.Polygon(outline.exterior).difference(window)
    bores=[sh.Polygon(h) for h in outline.interiors if h.bounds[2]-h.bounds[0]>7]
    slots=[p for p in bores if p.area>300]
    assert len(slots)==10 and len(bores)==30
    # Only the four perimeter members, excluding the stock/centre rectangle.
    def rails(parts):
        return [translate(p,-400,-1506) for p in parts if p.area<150000]
    face=rails(faces)
    clearances=[sh.Polygon(h) for p in rails(middle) for h in p.interiors
                if math.isclose(h.bounds[2]-h.bounds[0],35,abs_tol=.01)]
    legs=[sh.Polygon(h) for p in face for h in p.interiors
          if math.isclose(h.bounds[2]-h.bounds[0],7,abs_tol=.01)]
    assert len(face)==4 and len(clearances)==20 and len(legs)==40
    stations=[]
    for hole in clearances:
        x,y=(round(v,3) for v in hole.centroid.coords[0])
        dx,dy=(7,0) if abs(x)>abs(y) else (0,7)
        for sign in (-1,1):
            point=sh.Point(x+sign*dx,y+sign*dy)
            assert sum(p.centroid.distance(point)<.01 for p in legs)==1
        stations.append((x,y))
    assert math.isclose(sum(p.area for p in face),sh.union_all(face).area)
    # Combine the V2 slot and access patterns into the requested middle layer.
    core=perimeter.difference(sh.union_all(bores+clearances))
    # The outer cover has half-round finger openings at the ten side tabs.
    doc=ezdxf.readfile(source)
    scallops=[sh.Point(e.dxf.center.x-400,e.dxf.center.y-1506).buffer(55,quad_segs=32)
              for e in doc.modelspace().query('ARC')
              if e.dxf.layer=='Layer Oberteil2' and abs(e.dxf.radius-55)<.001]
    assert len(scallops)==10
    cover=perimeter.difference(sh.union_all(scallops+[p for p in bores if p.area<300]))
    assert all(cover.contains(hole) for hole in clearances)
    assert all(cover.disjoint(slot) for slot in slots)
    assert all(p.is_valid for p in [core,cover,*face])
    # The assembly drawing shows a mitred 800 mm frame and a second 820 mm
    # frame with mortises. Keep their true tabs, corner radii and dowel holes.
    rails_a=[p for p in layer0 if p.bounds[2]<=825 and p.bounds[3]<900 and len(p.interiors)==4]
    wall_a=sh.union_all(rails_a)
    wall_b=next(p for p in layer0 if len(p.interiors)==23)
    assert len(rails_a)==4 and wall_a.geom_type=='Polygon'
    sides=[]
    for x0,p in [(400,wall_a),(1300,wall_b)]:
        corners=[translate(q,-x0,0) for q in braces if q.bounds[3]<900 and abs(q.centroid.x-x0)<420]
        assert len(corners)==4
        sides.append((translate(p,-x0,0),corners))
    # Check that every top and bottom tab clears its matching mortise.
    for axis,(wall,_) in enumerate(sides):
        for z in (-24,800):
            tabs=wall.intersection(sh.box(-500,z+.01,500,z+23.99))
            assert len(tabs.geoms)==2+axis
            for tab in tabs.geoms:
                left,_,right,_=tab.bounds
                for sign in (-1,1):
                    y=sign*380
                    x=sign*406
                    section=sh.box(x-6,left,x+6,right) if axis else sh.box(left,y-6,right,y+6)
                    assert any(slot.contains(section) for slot in slots)
    return cover,core,face,sides,stations


def bow():
    """U-bolt in the XZ plane. Z=0 is the exposed face, nuts sit behind it."""
    # The drawing fixes the 14 mm leg pitch. Hardware section is illustrative.
    pts=[(-7,0,-21)]+[(7*math.cos(t),0,7+7*math.sin(t)) for t in np.linspace(math.pi,0,25)]+[(7,0,-21)]
    loop=tr.creation.sweep_polygon(sh.Point(0,0).buffer(2.5,quad_segs=4),np.array(pts),engine='earcut')
    nuts=[tr.creation.cylinder(5.3,5,sections=6).apply_translation((x,0,-14.5)) for x in (-7,7)]
    return tr.util.concatenate([loop,*nuts])


def link(height):
    # A separate coloured link like the ones visible in the assembled example.
    r=6
    pts=[(0,r*math.cos(t),height-r+r*math.sin(t)) for t in np.linspace(0,math.pi,15)]
    pts+=[(0,r*math.cos(t),6+r+r*math.sin(t)) for t in np.linspace(math.pi,math.pi*2,15)]
    pts.append(pts[0])
    return tr.creation.sweep_polygon(sh.Point(0,0).buffer(1.7,quad_segs=3),np.array(pts),engine='earcut')


def newton_assembly(model,source):
    cover,core,face,sides,stations=newton_profiles(source)
    model.mode('frame','Newton','Two matching three-layer panels. Hide the rig and pull the layers apart to inspect the woodwork.',(1.23,-1.47,.94),1250,1190,1.10)
    # Local stack runs from the exterior cover towards the open centre.
    # Mirror the order at the top without moving the slightly offset stations.
    for sign in (-1,1):
        for key,pieces,z,colour in [('cover',[cover],6,'Yellow'),('clearance',[core],18,'Gold'),('guideFace',face,30,'Yellow')]:
            for i,p in enumerate(pieces):
                model.add(key+str(i),lambda:slab(p),colour,matrix((0,0,424+sign*(424-z)-6)),
                          (0,0,sign*{'cover':3,'clearance':2,'guideFace':1}[key]),'frame')
    for axis,(panel,corners) in enumerate(sides):
        for sign in (-1,1):
            # Centre the wall thickness on the panel slots of the panels.
            shift=(0,sign,0) if axis==0 else (sign,0,0)
            for k,poly in enumerate([panel,*corners]):
                offset=(380 if axis==0 else 406)+(12 if k else 0)
                transform=matrix((0,sign*offset+6,24),x=90) if axis==0 else matrix((sign*offset-6,0,24),z=90,x=90)
                model.add(f'wall{axis}_{k}',lambda:slab(poly),'Lime',transform,shift,'frame')
    # One U-bolt per pair of holes. Crossing cords run at two heights.
    for i in range(10):
        across=i<5
        row=sorted(x for x,y in stations if y< -400) if across else sorted(y for x,y in stations if x< -420)
        c=row[i%5]
        lo=74 if across else 86
        hi=848-lo
        def pos(side,z):
            return (c,side*440,z) if across else (side*455,c,z)
        for z in (lo,hi):
            model.rod(pos(-1,z),pos(1,z),1.85,idx=i)
        # Reused rope clip saddle, shown schematically on the lower return.
        model.add('splice',lambda:tr.creation.box((11,24,7)),'Steel',matrix(pos(0,lo),0 if across else 90),role='splice',index=i)
        for j,side in enumerate((-1,1)):
            assert pos(side,0)[:2] in stations
            model.rod(pos(side,lo),pos(side,hi),1.85,idx=i)
            for end in (-1,1):
                pose=matrix(pos(side,424+end*388),90 if across else 0,180 if end==1 else 0)
                model.add('bow',bow,'Steel',pose,(0,0,end),'bolt',i)
                model.add('clip'+str(lo),lambda:link(lo-36+3),COLORS[i%5],pose,(0,0,end),'guide',i)
            delta=[174,-65,30,-173,130,-120,160,-20,125,-162][i]
            model.ball(pos(side,424+side*delta),i,31,'handle',COLORS[(i+j*2)%5])


def newton(root):
    model=Model('Newton')
    sheets=sorted((root/'DXF').glob('Newton_V01_Part*.dxf'))
    assert len(sheets)==8
    groups=[polygons(f,minimum=1800) for f in sheets]
    assert list(map(len,groups))==[4,5,5,5,4,5,16,4]
    newton_assembly(model,root/'DXF/Studies/Newton_Test_v2.dxf')
    for i,(pieces,f) in enumerate(zip(groups,sheets)):
        thick=[12,12,12,12,12,12,10,6][i]
        model.mode('sheet'+str(i+1),'Part '+str(i+1),f.name+' · Closed profiles on layer 0. Guide geometry is hidden.',(0,-.7,2.4))
        x,y,a,b=sh.union_all(pieces).bounds
        for j,poly in enumerate(pieces):
            ply=rotate(translate(poly,-(x+a)/2,-(y+b)/2),-90,origin=(0,0))
            model.add(f'N{i}_{j}',slab(ply,thick),'Maple')
    model.save(root)

if __name__=='__main__':
    for name,fn in zip(FOLDERS,[board,tracks,puzzle,newton,studies]):
        if name in sys.argv or len(sys.argv)==1:
            check(PROJECTS/name)
            fn(PROJECTS/name)
