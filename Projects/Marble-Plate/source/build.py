"""Exact revolutions, optional triangulated surfaces and CAD reference drawings."""
from geometry import *
import cadquery as cq
import ezdxf, numpy as np, trimesh
from ezdxf import bbox
from mapbox_earcut import triangulate_float64
DX=ROOT/'DXF'
DX.mkdir(parents=True,exist_ok=True)
def solid(path,angle):
    es=[]
    for (r,z),(s,h),b in path.segments():
        a=(r,0,z);c=(s,0,h)
        if b:
            mid=((r+s+b*(h-z))/2,0,(z+h-b*(s-r))/2)
            es.append(cq.Edge.makeThreePointArc(a,mid,c))
        else:es.append(cq.Edge.makeLine(a,c))
    wire=cq.Wire.assembleEdges(es)
    obj=cq.Solid.revolve(wire,[],angle,(0,0,0),(0,0,1))
    if angle<360:obj=obj.rotate((0,0,0),(0,0,1),-angle/2)
    assert obj.isValid() and len(obj.Solids())==1
    return obj.Solids()[0]

def mesh(path,angle):
    # Radial samples have <=0.005 mm sag. Circumferential spacing is at most 0.625 degrees.
    section=np.array(path.sampled()[:-1])
    n=ceil(angle/360*576)
    closed=angle==360
    theta=np.linspace(0,2*pi,n,endpoint=False) if closed else np.linspace(-radians(angle/2),radians(angle/2),n+1)
    r=section[:,0];h=section[:,1]
    verts=np.stack([np.outer(np.cos(theta),r),np.outer(np.sin(theta),r),np.tile(h,(len(theta),1))],axis=2).reshape((-1,3))
    ids=np.arange(len(verts)).reshape((len(theta),-1))
    ids[:,r==0]=ids[0,r==0]
    A=ids[:n];B=np.roll(ids,-1,axis=0)[:n]
    C=np.roll(B,-1,axis=1);D=np.roll(A,-1,axis=1)
    faces=np.vstack([np.stack(group,axis=2).reshape(-1,3) for group in [(A,D,C),(A,C,B)]])
    faces=faces[(faces[:,0]!=faces[:,1])&(faces[:,1]!=faces[:,2])&(faces[:,2]!=faces[:,0])]
    if not closed:
        cap=triangulate_float64(section,np.array([len(section)],dtype=np.uint32)).reshape(-1,3)
        faces=np.vstack([faces,ids[0,cap],ids[-1,cap[:,::-1]]])
    result=trimesh.Trimesh(verts,faces,process=False)
    result.remove_unreferenced_vertices()
    result.fix_normals()
    assert result.is_volume and result.body_count==1
    return result

def model(path,angle,name):
    obj=solid(path,angle)
    obj.exportStep(str(ROOT/(name+'.step')))
    surface=mesh(path,angle)
    surface.export(str(ROOT/(name+'.stl')))
    print(name,round(obj.Volume(),2),len(surface.faces),'facets',surface.bounds)
    return obj

def new():
    d=ezdxf.new('R2000',units=4)
    for k,i in [('PROFILE',7),('TRACK_AXIS',4),('RIM',7),('BALL_REF',2),('NOTES',7),('LIP_REF',3),('CENTRE',1)]:
        d.layers.add(k,color=i)
    d.header['$MEASUREMENT']=1;d.header['$LUPREC']=3
    return d,d.modelspace()
def write(d,name):
    ext=bbox.extents(d.modelspace())
    d.set_modelspace_vport(height=max(ext.size.y,ext.size.x*.65)*1.12,center=ext.center.xy)
    d.saveas(DX/name)
def outline(m,sec,x=0,y=0,mirror=1):
    m.add_lwpolyline([(x+mirror*r,y+z,mirror*b) for r,z,b in sec.vertices()],format='xyb',close=True,dxfattribs={'layer':'PROFILE'})
def drawings():
    d,m=new()
    outline(m,FULL)
    write(d,'01_Revolve_RZ.dxf')
    d,m=new()
    m.add_circle((0,0),R,dxfattribs={'layer':'RIM'})
    for t in TRACKS:
        m.add_circle((0,0),t['radius'],dxfattribs={'layer':'TRACK_AXIS'})
    write(d,'02_Track_Centres.dxf')
    d,m=new()
    def note(x,y,s,h=3.0):
        m.add_text(s,dxfattribs={'height':h,'layer':'NOTES'}).set_placement((x,y))
    def line(p,q,layer='CENTRE'):
        m.add_line(p,q,dxfattribs={'layer':layer})
    note(-R,R+32,f'MARBLE PLATE    /    {COUNT} TRACKS    /    {REV}',8)
    note(-R,R+18,'1:1    mm     /     REVIEW ONLY      /      Z0 at underside',3.6)
    for rad in [R,R-ROUND]: m.add_circle((0,0),rad,dxfattribs={'layer':'RIM'})
    for t in TRACKS:
        for l in ['left','right','radius']:
            m.add_circle((0,0),t[l],dxfattribs={'layer':'TRACK_AXIS' if l=='radius' else 'LIP_REF'})
        m.add_circle((t['radius'],0),BALL,dxfattribs={'layer':'BALL_REF'})
    line((-R-7,0),(R+7,0));line((0,-R-7),(0,R+7))
    note(R+25,122,'01    Radial layout',5)
    for i,txt in enumerate([f'Outside diameter {2*R:g}   /   Height {H:g}',f'{COUNT} tracks   /   {PITCH:g} pitch   /   {SPAN:g} span','Ball diameter 10   /   Bed radius 6',
                     'Opening 12 at inner lip height',f'Centre land Z{LEVEL:g}   /   Rim Z{H:g}','Top corner R3   /   lip R1.029']):
        note(R+25,110-9*i,txt)
    note(R+25,35,'02    Track elevations',5)
    for j,title in enumerate(['Ring','Radius','Floor Z','Inner Z','Outer Z','Wall']):
        note(R+25+j*24,23,title)
    for i,t in enumerate(TRACKS):
        for j,v in enumerate([i+1,t['radius'],t['floor'],t['inner'],t['outer'],t['depth']]):
            note(R+25+j*24,11-10*i,f'{v:g}')
    note(R+25,-47,'Wall measured from bed to outer crest.')
    note(R+25,-77,'03    Revolution',5)
    note(R+25,-89,'Use 01_Revolve_RZ.dxf for the solid.')
    note(R+25,-99,'Revolve 360 degrees about X=0 in this view.')
    note(R+25,-109,'Keep the flat base at Z=0.')
    note(-R,-R-24,'04    Diametral section with 10 mm balls',5)
    for side in (-1,1):
        outline(m,FULL,0,-R-76,side)
    for t in TRACKS:
        m.add_circle((t['radius'],t['ballZ']-R-76),BALL,dxfattribs={'layer':'BALL_REF'})
    note(R+25,-R-51,f'Max. face removal {H-LEVEL+INNER:g} from Z{H:g}')
    note(R+25,-R-61,f'Minimum remaining thickness {LEVEL-INNER:g}')
    note(R+25,-R-71,'Ball projection above inner lip 6')
    write(d,'00_Review.dxf')
if __name__=='__main__':
    body=model(FULL,360,NAME)
    sample=model(TEST,TEST_ANGLE,'Hand-Test')
    assy=cq.Assembly(name=f'{NAME}-{REV}')
    assy.add(body,name='Plate',color=cq.Color(.85,.62,.35))
    for i,(t,col) in enumerate(zip(TRACKS,parameters()['colours'])):
        rgb=[int(col[a:a+2],16)/255 for a in (1,3,5)]
        assy.add(cq.Solid.makeSphere(BALL,(t['radius'],0,t['ballZ']),angleDegrees1=-90),name=f'Marble-{i+1}',color=cq.Color(*rgb))
    assy.export(str(ROOT/'Assembly.step'))
    drawings()
    (ROOT/'shape.json').write_text(json.dumps(parameters()))
