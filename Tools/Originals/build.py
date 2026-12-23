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
    for f,k in [('Lines','lines'),('Juggleboard','early')]:
        file=dx/'Studies'/(f+'.dxf')
        bottom=polygons(file)[0]
        top=sh.Polygon(bottom.exterior,[p.exterior for p in polygons(file,'1') if p.area>10000])
        assert len(top.interiors)==5 and top.is_valid
        model.mode(k,f+'.dxf','Earlier 520 × 1000 drawing. Layer 1 supplies the upper slots. Shared perimeter and 12 mm sheet thickness are visual assumptions.')
        for j,pp in enumerate([bottom,top]):
            model.add(k+str(j),slab(rotate(centre(pp),-90)),['Honey','Maple'][j],matrix((0,0,12*j)),(0,0,70*j))
    model.save(root)

def tracks(root):
    model=Model('Tracks')
    dx=root/'DXF'
    sheets=[polygons(next(dx.glob('*_'+a+'.dxf'))) for a in ['Bottom','Top']]
    lanes=[min((p for p in pp if len(p.interiors)==5),key=lambda p:p.bounds[0]) for pp in sheets]
    long=[next(p for p in pp if len(p.interiors)==10) for pp in sheets]
    short=next(p for p in polygons(dx/'Juggleboard_Modular.dxf') if p.bounds[1]>970 and len(p.interiors)==6)
    for n,key,title in [(3,'trio','Three lanes'),(5,'five','Five lanes'),(1,'single','Single lane')]:
        model.mode(key,title,'Connectors sit underneath. The 120 mm pitch leaves 2 mm between adjacent lanes.' if n>1 else 'A single 118 × 960 mm lane with two 12 mm layers. Connector holes remain open.')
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
                    # Align with the lane bores, 20 mm from each end.
                    poly=rotate(centre(short),-90,origin=(0,0)) if n==3 else centre(long[j])
                    if side<0:poly=scale(poly,-1,1,origin=(0,0))
                    x=side*457.5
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

def newton(root):
    model=Model('Newton')
    sheets=sorted((root/'DXF').glob('Newton_V01_Part*.dxf'))
    assert len(sheets)==8
    groups=[polygons(f,minimum=1800) for f in sheets]
    assert list(map(len,groups))==[4,5,5,5,4,5,16,4]
    model.mode('frame','Newton','Ten independent loops. Select a line and pull down on one side to lift its partner. Frame placement and rigging are a reconstruction from the assembled example.',(1.23,-1.47,.94),1250,1190,1.10)
    # First mitred member supplies a five-station pattern on 127 pitch.
    timber=min(groups[0],key=lambda q:q.bounds[0])
    assert len(timber.interiors)==16
    strip=translate(timber,-431,-431)
    # Photo-based yellow cap and green side frames. These illustrative solids
    # are kept separate from the exact profile views of the original sheets.
    cap=sh.box(-431,-431,431,431).buffer(-28).buffer(28).difference(
        sh.box(-344,-344,344,344).buffer(-60).buffer(60))
    for j in range(4):
        for c in (-200,200):
            cap=cap.difference(rotate(sh.box(-412,c-31,-398,c+31),90*j,origin=(0,0)))
    side=sh.box(-400,0,400,800).difference(sh.box(-352,44,352,756).buffer(-68).buffer(68))
    for c in (-200,200):
        side=side.union(sh.box(c-30,-26,c+30,826).difference(sh.box(c-35,40,c+35,760)))
    for k in range(4):
        for z in [12,824]:
            model.add('mitre',lambda:slab(strip),'Yellow',matrix((0,0,z),90*k),role='frame')
        # Local X along the face, Z vertical after rotation.
        model.add('upright',lambda:slab(side),'Lime',matrix(z=90*k)@matrix((0,-399,24),x=90),role='frame')
        for z in (224,424,624):
            model.add('ear',lambda:tr.creation.box((7,38,60)),'Lime',matrix(z=90*k)@matrix((414,-378,z)),role='frame')
    for z in (0,836):
        model.add('cap',lambda:slab(cap),'Yellow',matrix((0,0,z)),role='frame')
    # The tangent legs lie outside the wood opening, facing the player.
    # Stagger the perpendicular runs so their crossings remain distinct.
    for i in range(10):
        c=(i%5-2)*127
        lo,hi=(82,766) if i<5 else (97,751)
        def pos(side,z):
            return (c,side*366,z) if i<5 else (side*366,c,z)
        for z in (lo,hi):
            model.rod(pos(-1,z),pos(1,z),1.85,idx=i)
        for j,sign in enumerate([-1,1]):
            model.rod(pos(sign,lo),pos(sign,hi),1.85,idx=i)
            for z in (lo,hi):
                guide=matrix(pos(sign,z),90 if i>=5 else 0)
                for dx in [-7,7]:
                    model.rod(tuple(np.add(pos(sign,z),[dx,0,0] if i<5 else [0,dx,0])),
                              tuple(np.add(pos(sign,24 if z==lo else 824),[dx,0,0] if i<5 else [0,dx,0])),2.7,'Steel','guide',i)
                model.add('ring',lambda:tr.creation.torus(7,2.7,major_sections=24,minor_sections=8),'Steel',
                          guide@matrix(x=90),role='guide',index=i)
            delta=[174,-65,30,-173,130,-120,160,-20,125,-162][i]
            model.ball(pos(sign,424+sign*delta),i,31,'handle',COLORS[(i+j*2)%5])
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
