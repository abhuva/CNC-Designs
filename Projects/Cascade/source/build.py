"""Cascade R02. All dimensions in mm. Run from a complete project folder."""
from pathlib import Path
from collections import Counter
import math, json
import numpy as np
import shapely as sh
from shapely.affinity import translate, scale
import trimesh as tr
import ezdxf

ROOT=Path(__file__).resolve().parents[1]
DXF=ROOT/'DXF'
DXF.mkdir(exist_ok=True)
GRID=28
PIN=440            # through-rod axes relative to frame centre
SPAN=2*PIN
OPEN=424           # inner face of the right-hand post
KEY=450            # tongue centres, aligned with the narrow posts
KEY_WIDTH=36
HEEL=62            # inboard length of each bearing, 18 mm outboard
TIP=18
EDGE_LENGTH=36
HEIGHT=728
BASE=36
ROWS=list(range(47,4,-7))
STOCK=18
parts={}
meshes={}
groups={}
masses={}
counts=Counter()

def rr(x,y,w,h,r):
    return sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r,quad_segs=8)

def poly(points,r=10):
    return sh.Polygon(points).buffer(-r).buffer(r,quad_segs=6)

def mirror(p):
    return scale(p,-1,1,origin=(0,0))

def hole(x,y,d):
    return sh.Point(x,y).buffer(d/2,quad_segs=12)

def profile(key,outer,cut=(),holes=()):
    shape=outer.difference(sh.union_all([*cut,*[hole(*v) for v in holes]]))
    assert shape.is_valid and shape.geom_type=='Polygon',key
    assert len(shape.interiors)==len(cut)+len(holes),key
    parts[key]=(outer,cut,holes)
    mesh(key,tr.creation.extrude_polygon(shape,STOCK,engine='earcut'))

def mesh(key,m):
    m.update_faces(m.nondegenerate_faces())
    m.remove_unreferenced_vertices()
    assert m.volume>0 and m.is_watertight,key
    meshes[key]=[np.round(m.vertices,5).tolist(),m.faces.tolist()]
    masses[key]=(m.volume,m.center_mass)

# Lower panels carry a tongue at each column. The back is an open shear web.
grid=[(PIN,14+i*GRID,14.4) for i in range(26)]
window=rr(347,364,120,626,27)
tongue=sh.box(KEY-KEY_WIDTH/2,-35,KEY+KEY_WIDTH/2,0)
front=sh.box(OPEN,0,477,HEIGHT)
rear=sh.box(-477,0,477,HEIGHT)
# The two windows leave a continuous diagonal and transverse rails.
webs=[poly([(-246,48),(185,48),(-246,600)],22),
      poly([(246,680),(-185,680),(246,128)],22)]
# Edge dowels register end walls to the front and back edges.
edge=[(y,z,8.2) for y in (-93,93) for z in (36,190,364,538,692)]
joint=[(y,z,16.4) for y in (-54,54) for z in (52,126)]
for low in (True,False):
    suffix='Base' if low else 'Top'
    profile('Front'+suffix,front.union(tongue) if low else front,holes=grid)
    back=rear.union(tongue).union(mirror(tongue)) if low else rear
    profile('Back'+suffix,back,[window,mirror(window),*webs],grid+[(-x,y,d) for x,y,d in grid])
    wall=sh.box(-102,0,102,HEIGHT)
    if low:
        wing=sh.Polygon([(-404,0),(404,0),(404,45),(102,338),(-102,338),(-404,45)])
        wall=wall.union(wing)
    profile('End'+suffix,wall,holes=edge+[(y,HEIGHT-z if low else z,d) for y,z,d in joint])
profile('Splice',rr(0,0,184,316,24),holes=joint+[(y,-z,d) for y,z,d in joint])
anchors=[(s*486,y,8.2) for s in (-1,1) for y in (-350,-212,212,350)]
# The four keyways are square at the corners. Chisel after routing.
profile('Plinth',rr(0,0,990,860,20),[sh.box(x-KEY_WIDTH/2-.3,y-9.2,x+KEY_WIDTH/2+.3,y+9.2)
         for x in (-KEY,KEY) for y in (-93,93)],anchors)

# Broad end lands with a 116 mm waist. Opening on the downstream end only.
outline=[(-460,-80),(-242,-80),(-155,-58),(155,-58),(242,-80),(460,-80),
         (460,80),(242,80),(155,58),(-155,58),(-242,80),(-460,80)]
deck=poly(outline,14)
slot=sh.LineString([(-390,0),(390,0)]).buffer(30,quad_segs=16)
# Keep the original mouth at X324 and stop face at X408. Close the
# unused tail behind the stop so the opening ends before the posts.
drop=sh.LineString([(-390,0),(366,0)]).buffer(30,quad_segs=16).union(rr(372,0,96,104,30))
profile('Through',deck,[drop])
profile('Catch',deck,[slot])
profile('Stop',sh.box(-80,0,80,74))
profile('Fence',sh.Polygon([(0,0),(104,0),(104,56),(26,56),(0,30)]))
profile('Pivot',sh.box(-TIP,-24,HEEL,18),holes=[(0,0,14.4)])
profile('Slide',sh.box(-HEEL,-24,TIP,18),[sh.LineString([(0,0),(3.2,0)]).buffer(7.2,quad_segs=12)])

# Turned parts. Local Z is the pin axis. The cap is a glued-on hardwood collar.
for label,r,length in [('Axle',7,234),('Lock',8,66),('Keeper',2.5,36),('Edge',4,EDGE_LENGTH),('Foot',4,60)]:
    mesh(label,tr.creation.cylinder(r,length,sections=24))
for label,r in [('AxleCap',7),('LockCap',8)]:
    mesh(label,tr.creation.annulus(r,12,8,sections=32))
mesh('Ball',tr.creation.icosphere(subdivisions=4,radius=40))

def T(x=0,y=0,z=0,rx=0,ry=0,rz=0):
    m=tr.transformations.euler_matrix(*np.radians([rx,ry,rz]))
    m[:3,3]=(x,y,z)
    return m

def add(g,k,c,m):
    groups.setdefault(g,[]).append([k,c,m.round(8).tolist()])

for z in (0,18):add('base','Plinth','Birch',T(z=z))
for x,y,_ in anchors:add('base','Foot','Hub',T(x,y,30))
for low in (True,False):
    g='base' if low else 'upper'
    suffix='Base' if low else 'Top'
    z=BASE+(0 if low else HEIGHT)
    add(g,'Back'+suffix,'Birch',T(0,102,z,rx=90))
    for sign in (-1,1):
        add(g,'Front'+suffix,'Teal',T(0,-84 if sign>0 else -102,z,rx=90,rz=0 if sign>0 else 180))
        add(g,'End'+suffix,'Birch',T(477 if sign>0 else -495,0,z,rx=90,rz=90))
        for y,h,_ in edge:add(g,'Edge','Hub',T(sign*(495-EDGE_LENGTH/2),y,z+h,ry=90))
for s in (-1,1):
    add('upper','Splice','Teal',T(495 if s>0 else -513,0,764,rx=90,rz=90))
    for y,h,_ in joint:
        for sign in (-1,1):
            z=764+sign*h
            add('upper','Lock','Hub',T(s*502,y,z,ry=90))
            add('upper','LockCap','Amber',T(s*473,y,z,ry=90))
            add('upper','Keeper','Amber',T(s*523,y,z,rx=90))
for k,y,z in [('Axle',7,0),('AxleCap',-106,0),('Keeper',110,0)]:
    add('pin',k,'Hub' if k=='Axle' else 'Amber',T(0,y,z,ry=90 if k=='Keeper' else 0,rx=0 if k=='Keeper' else 90))

# Ramp coordinates have their origin on the top face, increasing along travel.
add('drop','Through','Birch',T(z=-18))
add('catch','Catch','Birch',T(z=-18))
for s in (-1,1):
    # Recess the outlet stop 16 mm relative to the receiving stop.
    for group in ('drop','catch'):
        end=408 if s>0 and group=='drop' else 424
        add(group,'Stop','Teal',T(end if s>0 else -442,0,0,rx=90,rz=90))
        for side in (-1,1):
            add(group,'Fence','Teal',T(s*(end-104),side*65+s*9,0,rx=90,rz=0 if s>0 else 180))
    for side in (-1,1):
        add('fittings','Pivot' if s<0 else 'Slide','Lake',T(s*PIN,side*63+9,-36,rx=90))

def ramp_pose(row,step,sign):
    angle=math.degrees(math.atan2(GRID*step,SPAN))
    return T(-PIN*sign,0,50+GRID*row,ry=angle,rz=0 if sign>0 else 180)@T(PIN,0,36)

def assemble(rows=ROWS,step=1,tall=True):
    items=[]
    def group(name,pose=np.eye(4)):
        for k,c,m in groups[name]:
            items.append([k+str(len(items)),k,c,(pose@m).round(8).tolist()])
    group('base')
    if tall:group('upper')
    for i,row in enumerate(rows):
        sign=(-1)**i
        pose=ramp_pose(row,step,sign)
        group('drop' if i<len(rows)-1 else 'catch',pose)
        group('fittings',pose)
        group('pin',T(-sign*PIN,0,50+GRID*row))
        group('pin',T(sign*PIN,0,50+GRID*(row-step)))
    return items

items=assemble()
counts.update(k for _,k,c,m in items)
demo=items+[['Stageball','Ball','Vermilion',(ramp_pose(47,1,1)@T(-180,0,math.sqrt(700))).tolist()]]
data={'pin':PIN,'opening':2*OPEN,'grid':GRID,'groups':groups,'meshes':meshes,'tower':demo,'views':{'tower':[[.42,-1.92,.70],1220,1400,1.12,'Cascade']}}
if __name__=='__main__':
    (ROOT/'assembly.json').write_text(json.dumps(data,separators=(',',':')),encoding='utf-8')
