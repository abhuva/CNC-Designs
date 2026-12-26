"""Parametric stock, assembly poses and portable exports for the three hand automata."""
from pathlib import Path
import math, json, csv, sys
from collections import Counter, defaultdict
from functools import lru_cache

import numpy as np
import shapely as sh
from shapely.affinity import translate, rotate, scale
import trimesh as tr

WOOD='Birch'
COLORS=dict(Birch=0xe6bc83, Maple=0xffdea1, Walnut=0x774632, Teal=0x087d77,
            Deep=0x154254, Red=0xe65432, Amber=0xffae24, Blue=0x3175b7,
            Mint=0x8bcfa5, Steel=0x85969a, Glass=0x98d7e4, Ink=0x233640)
pi=math.pi
def rect(x,y,w,h,r=0):
    p=sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r)
    return p.buffer(r,quad_segs=6) if r else p
def circle(r,x=0,y=0):
    return sh.Point(x,y).buffer(r,quad_segs=32)
def turn(p,deg,x=0,y=0):
    return translate(rotate(p,deg,origin=(0,0)),x,y)
def pose(x=0,y=0,z=0,rz=0,rx=0,ry=0):
    m=tr.transformations.euler_matrix(*np.radians([rx,ry,rz]))
    m[:3,3]=x,y,z
    return m
def motion(v):
    return pose(*v)

class Design:
    def __init__(self,file,name,direction,upright=0):
        self.root=Path(file).resolve().parents[1]
        self.name=name
        self.direction=direction
        self.world=pose(z=upright,rx=90) if upright else pose()
        self.shapes={}
        self.items=[]
        self.moves={}
        self.steps=360
        self.cycle=1
        self.initial=0
        self.hardware={}
        self.pockets={}  # profile in local XY, depth from the top
        self.slopes={}
    def sheet(self,k,p,t,holes=(),stock='Ply'):
        p=sh.orient_polygons(p)
        assert p.is_valid and p.geom_type=='Polygon',k
        q=p
        for x,y,d in holes:
            cut=circle(d/2,x,y)
            assert q.contains(cut),(k,x,y,d)
            q=q.difference(cut)
        assert k not in self.shapes and q.is_valid,k
        self.shapes[k]=(stock,t,p,list(holes),sh.orient_polygons(q))
    def round(self,k,d,h=0,stock='Hardware'):
        self.shapes[k]=(stock,h,None,[],None)
        self.hardware[k]=(d,h)
    def put(self,k,col=WOOD,x=0,y=0,z=0,rz=0,rx=0,ry=0,group='',layer=0):
        assert k in self.shapes and col in COLORS,k
        self.items.append((k,col,pose(x,y,z,rz,rx,ry),group,layer))
    def mesh(self,k):
        _,h,p,_,q=self.shapes[k]
        if p is None:
            d,h=self.hardware[k]
            if not h:return tr.creation.icosphere(subdivisions=3,radius=d/2)
            return tr.creation.cylinder(radius=d/2,height=h,sections=48).apply_translation([0,0,h/2])
        m=tr.creation.extrude_polygon(q,h,engine='earcut')
        if k in self.pockets:
            channel,depth=self.pockets[k]
            assert q.contains(channel) and 0<depth<h
            # Keep the outer wall and underside. Add recess walls, floor and lands.
            def cap(poly,z):
                verts,faces=tr.creation.triangulate_polygon(poly,engine='earcut')
                return tr.Trimesh(np.column_stack([verts,np.full(len(verts),z)]),faces)
            recess=tr.creation.extrude_polygon(channel,depth,engine='earcut')
            recess.apply_translation([0,0,h-depth])
            recess.update_faces(recess.face_normals[:,2]<.5)
            recess.invert()
            m.update_faces(m.face_normals[:,2]<.5)
            m=tr.util.concatenate([m,recess]+[cap(poly,h) for poly in sh.get_parts(q.difference(channel))])
            m.merge_vertices()
            assert m.is_volume and abs(m.volume-(q.area*h-channel.area*depth))<.01
        if k in self.slopes:
            i=m.vertices[:,2]>0
            m.vertices[i,2]+=m.vertices[i,:2]@self.slopes[k]
        assert m.is_volume,k
        return m
    def placement(self,item,phase):
        _,_,m,g,_=item
        return self.world @ (motion(self.moves[g](phase)) @ m if g else m)
    def data(self):
        meshes={}
        for k in self.shapes:
            m=self.mesh(k)
            meshes[k]=[m.vertices.round(5).tolist(),m.faces.tolist()]
        rows=[]; parts=[]
        for i,item in enumerate(self.items):
            k,c,m,g,l=item
            rows.append([f'{k}-{i+1}',k,c,self.placement(item,self.initial).round(8).tolist()])
            parts.append([k,c,m.round(8).tolist(),g,l])
        samples={k:np.array([f(i/self.steps) for i in range(self.steps+1)]).round(6).tolist() for k,f in self.moves.items()}
        return dict(name=self.name,colors=COLORS,meshes=meshes,case=rows,parts=parts,
                    world=self.world.round(8).tolist(),samples=samples,cycle=self.cycle,
                    initial=self.initial,views={'case':[self.direction,1440,1000,1.1,self.name]})
    def export(self):
        (self.root/'assembly.json').write_text(json.dumps(self.data(),separators=(',',':')),encoding='utf8')
        for k in self.slopes:self.mesh(k).export(self.root/(k+'.stl'))
        self.drawings()
        print(self.name,len(self.shapes),'part types,',len(self.items),'instances')
    def drawings(self):
        import ezdxf
        from ezdxf import zoom
        dx=self.root/'DXF'
        dx.mkdir(exist_ok=True)
        counts=Counter(i[0] for i in self.items)
        assert counts.keys()==self.shapes.keys(),set(self.shapes)-set(counts)
        batches=defaultdict(list)
        for k,(stock,t,p,holes,q) in self.shapes.items():
            if p is not None and stock not in ('ShaftDetail','MagnetDetail'):batches[stock,math.ceil(self.mesh(k).extents[2]) if k in self.slopes else t].extend([k]*counts[k])
        sheets=defaultdict(set)
        for (stock,t),parts in batches.items():
            def new():
                doc=ezdxf.new('R2010')
                doc.units=4
                for layer,color in [('Outside',7),('Inside',3),('Drill',5),('Note',2)]:
                    doc.layers.add(layer,color=color)
                return doc
            def save(doc):
                zoom.extents(doc.modelspace())
                doc.saveas(dx/file)
            page=1
            doc=new()
            x=y=10; row=0
            for k in sorted(parts,key=lambda k:-self.shapes[k][2].bounds[3]+self.shapes[k][2].bounds[1]):
                _,_,p,holes,_=self.shapes[k]
                a,b,c,d=p.bounds
                w=max(c-a,3*len(k)+10);h=d-b
                if x+w>975:x=10;y+=row+19;row=0
                if y+h+10>975:
                    save(doc);doc=new();page+=1;x=y=10;row=0
                file=f'{stock}-{t:g}mm-{page}.dxf'
                sheets[k].add(file)
                m=doc.modelspace()
                for loop,layer in [(p.exterior,'Outside')]+[(l,'Inside') for l in p.interiors]:
                    m.add_lwpolyline([(u-a+x,v-b+y+9) for u,v in list(loop.coords)[:-1]],
                                     close=True,dxfattribs={'layer':layer})
                if k in self.pockets:
                    channel,depth=self.pockets[k]
                    layer=f'Pocket{depth:g}mm'
                    if layer not in doc.layers:doc.layers.add(layer,color=1)
                    for loop in [channel.exterior,*channel.interiors]:
                        m.add_lwpolyline([(u-a+x,v-b+y+9) for u,v in list(loop.coords)[:-1]],
                                         close=True,dxfattribs={'layer':layer})
                for u,v,diam in holes:
                    m.add_circle((u-a+x,v-b+y+9),diam/2,dxfattribs={'layer':'Drill'})
                m.add_text(k,height=3,dxfattribs={'layer':'Note'}).set_placement((x,y))
                row=max(row,h);x+=w+14
            save(doc)
        with (self.root/'Parts.csv').open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['Part','Qty','Stock','Width or diameter mm','Depth mm','Thickness or length mm','Drawings'])
            for k,(stock,t,p,holes,q) in self.shapes.items():
                # The D end is modelled separately but milled into the same blank.
                if k=='DriveTip':
                    continue
                if k=='CrankAxle':
                    assert counts[k]==counts['DriveTip']
                    tip=self.shapes['DriveTip'][1]
                    t+=tip
                    stock+=f' (mill DriveTip on final {tip:g} mm)'
                if p is not None:
                    a,b,c,d=p.bounds
                    dims=round(c-a,3),round(d-b,3),round(self.mesh(k).extents[2],3) if k in self.slopes else t
                else:dims=self.hardware[k][0],'',t or 'sphere'
                w.writerow([k,counts[k],stock,*dims,' / '.join(sorted(sheets[k]))])
    def step(self):
        import cadquery as cq
        def loop(r):
            return cq.Wire.makePolygon([cq.Vector(x,y,0) for x,y in list(r.coords)[:-1]],close=True)
        solids={}
        for k,(stock,t,p,holes,q) in self.shapes.items():
            if p is None:
                d,h=self.hardware[k]
                solid=cq.Solid.makeCylinder(d/2,h) if h else cq.Workplane().sphere(d/2).val()
            else:
                inner=[loop(l) for l in p.interiors]
                inner.extend(cq.Wire.makeCircle(d/2,(x,y,0),(0,0,1)) for x,y,d in holes)
                if k in self.slopes:
                    u,v=self.slopes[k]
                    top=cq.Wire.makePolygon([cq.Vector(x,y,t+x*u+y*v) for x,y in list(p.exterior.coords)[:-1]],close=True)
                    solid=cq.Solid.makeLoft([loop(p.exterior),top],True)
                else:
                    solid=cq.Solid.extrudeLinear(loop(p.exterior),inner,(0,0,t))
                area=p.area-sum(pi*(diam/2)**2 for x,y,diam in holes)
                volume=area*t
                if k in self.pockets:
                    channel,depth=self.pockets[k]
                    tool=cq.Solid.extrudeLinear(loop(channel.exterior),[loop(l) for l in channel.interiors],(0,0,depth+1))
                    solid=solid.cut(tool.translate((0,0,t-depth)))
                    volume-=channel.area*depth
                assert solid.isValid() and abs(solid.Volume()-volume)<.1,k
            solids[k]=solid
        assy=cq.Assembly(name=self.name)
        for i,item in enumerate(self.items):
            k,c,*_=item
            m=self.placement(item,self.initial)
            loc=cq.Location(tuple(m[:3,3]),tuple(np.degrees(tr.transformations.euler_from_matrix(m))))
            rgb=[((COLORS[c]>>b)&255)/255 for b in [16,8,0]]
            assy.add(solids[k],name=f'{k}-{i+1}',loc=loc,color=cq.Color(*rgb,.22 if c=='Glass' else 1))
        assy.export(str(self.root/(self.name+'.step')))
        print('STEP assembly exported',len(self.items))
    def check(self):
        import ezdxf
        count=0
        for f in (self.root/'DXF').glob('*.dxf'):
            doc=ezdxf.readfile(f)
            assert doc.units==4 and not doc.audit().errors,f
            for e in doc.modelspace().query('LWPOLYLINE'):
                assert e.closed and sh.Polygon(e.get_points('xy')).is_valid,(f,e)
                count+=e.dxf.layer=='Outside'
        assert count==sum(self.shapes[k][2] is not None and self.shapes[k][0] not in ('ShaftDetail','MagnetDetail') for k,*_ in self.items)
        for k in self.shapes:assert self.mesh(k).is_volume,k
        print(count,'closed cut outlines, all components watertight')
    def run(self,check):
        if '--step' in sys.argv:self.step()
        elif '--check' in sys.argv:self.check();check()
        else:self.export()

def lid_parts(d,points,z):
    # The last 6 mm of the frame has through seats. Its backing closes each seat.
    d.round('LidMagnet',10,4,'Neodymium')
    d.round('Keeper',10,1.5,'Mild steel')
    for x,y in points:
        d.put('LidMagnet','Steel',x,y,z-6,layer=3)
        d.put('Keeper','Steel',x,y,z-1.5,layer=5)
