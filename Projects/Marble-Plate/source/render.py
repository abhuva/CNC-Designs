"""Blender Cycles views from the exact profile sampled by geometry.py."""
import bpy as b, sys, json, math
from mathutils import Vector
from math import sin,cos,pi
from pathlib import Path
from geometry import ROOT as out, PROJECT, THREE
data=json.loads((out/'shape.json').read_text())
b.ops.wm.read_factory_settings(use_empty=True)
sc=b.context.scene
sc.render.engine='CYCLES'
sc.render.threads_mode='FIXED'
sc.render.threads=6
sc.cycles.samples=10
sc.cycles.max_bounces=5
sc.cycles.use_denoising=True
sc.cycles.adaptive_threshold=.09
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.view_settings.view_transform='AgX'
sc.view_settings.look='AgX - Medium High Contrast'
sc.world=b.data.worlds.new("Studio")
sc.world.use_nodes=True
sky=sc.world.node_tree.nodes.get('Background')
sky.inputs[0].default_value=(.82,.91,1,1)
sky.inputs[1].default_value=.5

def paint(name,c,rough):
    m=b.data.materials.new(name);m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs['Roughness'].default_value=rough
    p.inputs['Base Color'].default_value=(*c,1)
    return m,p
def ramp(m,source,pairs):
    n=m.node_tree.nodes.new('ShaderNodeValToRGB')
    s=n.color_ramp;s.elements.remove(s.elements[1])
    for i,(key,col) in enumerate(pairs):
        e=s.elements.new(key) if i else s.elements[0];e.position=key;e.color=(*col,1)
    m.node_tree.links.new(source,n.inputs[0])
    return n.outputs[0]
wood,w=paint('Maple',(.68,.39,.17),.36)
nd=wood.node_tree.nodes;link=wood.node_tree.links.new
uv=nd.new('ShaderNodeTexCoord').outputs['Object']
scale=nd.new('ShaderNodeVectorMath');scale.operation='MULTIPLY'
scale.inputs[1].default_value=(.012,.29,.165);link(uv,scale.inputs[0])
n=nd.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=1;n.inputs['Detail'].default_value=4.5
n.inputs['Roughness'].default_value=.55;n.inputs['Distortion'].default_value=.19
link(scale.outputs[0],n.inputs[0])
col=ramp(wood,n.outputs[0],[(.16,(.43,.197,.062)),(.32,(.64,.365,.155)),(.46,(.73,.46,.229)),(.52,(.81,.56,.303)),(.71,(.76,.48,.25)),(.89,(.55,.29,.084))])
link(col,w.inputs[0])
bump=nd.new('ShaderNodeBump');bump.inputs['Strength'].default_value=.13;bump.inputs['Distance'].default_value=.055
link(n.outputs[0],bump.inputs['Height']);link(bump.outputs[0],w.inputs['Normal'])
cut,cp=paint('Cut wood',(.59,.325,.125),.43)
ground,gp=paint('Slate',(.34,.405,.421),.74)
def marble(i):
    colour=data['colours'][i]
    rgb=tuple((int(colour[k:k+2],16)/255)**2.2 for k in (1,3,5))
    m,p=paint('Marble',rgb,.13)
    p.inputs['Coat Weight'].default_value=.5
    p.inputs['Coat Roughness'].default_value=.08
    p.inputs['Transmission Weight'].default_value=.14
    p.inputs['IOR'].default_value=1.5
    link=m.node_tree.links.new
    n=m.node_tree.nodes.new('ShaderNodeTexNoise')
    n.inputs['Scale'].default_value=1.45;n.inputs['Detail'].default_value=1.4
    n.inputs['Distortion'].default_value=.55
    link(m.node_tree.nodes.new('ShaderNodeTexCoord').outputs['Generated'],n.inputs[0])
    pal=ramp(m,n.outputs[0],[(.25,tuple(x*.32 for x in rgb)),(.48,rgb),(.565,tuple(min(1,x*1.35) for x in rgb)),(.58,(.86,.8,.58)),(.60,rgb),(.76,tuple(x*.48 for x in rgb))])
    link(pal,p.inputs[0])
    return m
balls=[marble(i) for i in range(len(data["tracks"]))]
def obj(name,d):
    o=b.data.objects.new(name,d);sc.collection.objects.link(o);return o
def aim(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,coord,power,size,clr):
    l=b.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=clr
    o=obj(name,l);o.location=coord;aim(o,(0,0,20))
lamp('Large window',(-175,-185,385),1700000,235,(1,.91,.79))
lamp('Softbox',(255,195,245),1150000,165,(.86,.94,1))
lamp('Edge',(-230,250,195),620000,120,(1,.97,.86))
cam=obj('Camera',b.data.cameras.new('Camera'));sc.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=5000
b.ops.mesh.primitive_plane_add(size=3500,location=(0,0,-.02))
floor=b.context.object
floor.data.materials.append(ground)
def populate(data,kind):
    section=kind=='Section'
    test=kind=='Hand-Test'
    params=data['test'] if test else data['profile']
    m=b.data.meshes.new('Profile')
    v=[];faces=[];segs=100 if test else 360 if section else 720
    rows=[]
    for j in range(segs+1):
        a=(j/segs-.5)*math.radians(data['angle']) if test else j*pi/segs*(1 if section else 2)
        row=[]
        for r,z in params[:-1]:
            row.append(len(v));v.append((r*cos(a),r*sin(a),z))
        rows.append(row)
    for a,b1 in zip(rows,rows[1:]):
        for i in range(len(a)-1+int(test)):
            k=(i+1)%len(a);faces.append((a[i],a[k],b1[k],b1[i]))
    if section or test: faces.extend((rows[0][::-1],rows[-1]))
    m.from_pydata(v,[],faces);m.update()
    o=obj('Marble Plate',m);o.data.materials.append(wood);o.data.materials.append(cut)
    for j,f in enumerate(m.polygons):
        if (section or test) and j>=len(faces)-2:
            f.material_index=1
        elif f.center.z>.001 and (not test or f.center.z>0 and abs(f.normal.z)>.001):
            f.use_smooth=True
    objects=[o]
    for i,t in enumerate(data['tracks']):
        a=0 if test or section else math.radians(([155,55,-55] if len(data["tracks"])==3 else [156,106,38,-13,-62])[i])
        x,y=t['radius']*cos(a),t['radius']*sin(a)
        z=t['ballZ']
        b.ops.mesh.primitive_uv_sphere_add(radius=data["ball"],segments=56,ring_count=32,location=(x,y,z))
        ball=b.context.object;objects.append(ball);ball.data.materials.append(balls[i])
        ball.rotation_euler=(i*.52,i*.9,i*1.1)
        for f in ball.data.polygons:f.use_smooth=True
    return objects

def draw(kind,quick=False):
    section=kind=='Section'
    test=kind=='Hand-Test'
    objects=populate(data,kind)
    target=Vector(((58 if THREE else 78),0,12) if test else (0,0,12))
    if section:
        # Keep the right half of the section in frame.
        target=Vector((data["radius"]/2-1,0,17))
        cam.location=target+Vector((0,-720,60))
        width=117 if THREE else 157;size=(1404,552) if THREE else (1664,496)
    elif test:
        cam.location=target+Vector((-330,-570,480));width=116 if THREE else 163;size=(1320,1000)
    else:
        cam.location=target+Vector((-280,-550,525));width=234 if THREE else 323;size=(1696,1280)
    if kind=='Comparison':
        assert not THREE, 'Run Comparison from the five-track configuration'
        other=populate(json.loads((PROJECT/'Three-Track'/'shape.json').read_text()),kind)
        for obj in objects: obj.location.x+=110
        for obj in other: obj.location.x-=150
        objects+=other
        cam.location=target+Vector((0,-640,560))
        width=542;size=(1820,838)
    aim(cam,target);cam.data.ortho_scale=width
    sc.render.resolution_x=size[0]//(2 if quick else 1);sc.render.resolution_y=size[1]//(2 if quick else 1)
    sc.cycles.samples=3 if quick else 9
    sc.render.filepath=str(out/(kind+('_proof' if quick else '')+'.png'))
    b.ops.render.render(write_still=True)
    for x in objects:b.data.objects.remove(x,do_unlink=True)
for k in ['Marble-Plate','Section','Hand-Test']:
    if k in sys.argv or 'all' in sys.argv:draw(k,'proof' in sys.argv)
if 'Comparison' in sys.argv:draw('Comparison','proof' in sys.argv)
