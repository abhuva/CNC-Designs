"""Blender Cycles studio views, using the tessellated CAD solids and their assembly transforms."""
import bpy as b, sys, json, math
from mathutils import Matrix,Vector
from pathlib import Path

b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=7
scene.cycles.max_bounces=3
scene.render.threads_mode='FIXED'
scene.render.threads=6
scene.cycles.use_denoising=True
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.09
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world=b.data.worlds.new("Sky")
scene.world.use_nodes=True
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.82,.9,1,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.46
def mat(name,rgb,grain=False,ply=False):
    m=b.data.materials.new(name)
    m.diffuse_color=(*rgb,1)
    m.use_nodes=True
    nd=m.node_tree.nodes; link=m.node_tree.links.new
    pr=nd.get("Principled BSDF")
    pr.inputs["Roughness"].default_value=.39
    pr.inputs[0].default_value=(*rgb,1)
    if grain or ply:
        xyz=nd.new('ShaderNodeTexCoord').outputs['Object']
        vec=nd.new('ShaderNodeVectorMath');vec.operation='MULTIPLY'
        link(xyz,vec.inputs[0])
        vec.inputs[1].default_value=(.016,.27,.12) if not ply else (0,0,1.9)
        if ply:
            split=nd.new('ShaderNodeSeparateXYZ');link(vec.outputs[0],split.inputs[0])
            wave=nd.new('ShaderNodeMath');wave.operation='SINE';link(split.outputs[2],wave.inputs[0])
            fac=wave.outputs[0]
        else:
            noise=nd.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=1
            noise.inputs['Detail'].default_value=4
            link(vec.outputs[0],noise.inputs[0])
            fac=noise.outputs[0]
        mix=nd.new('ShaderNodeMixRGB')
        mix.inputs[1].default_value=(*(u*(.65 if ply else .72) for u in rgb),1)
        mix.inputs[2].default_value=(*(u*1.22 for u in rgb),1)
        link(fac,mix.inputs[0]);link(mix.outputs[0],pr.inputs[0])
    return m
materials={'Rubber':mat('Rubber',(.022,.035,.038)),'Birch':mat('Birch',(.79,.526,.28),True),'Edge':mat('Edge',(.6,.326,.144),ply=True),
 'Teal':mat('Teal',(.012,.315,.32),True),'Amber':mat('Amber',(.98,.423,.034),True),
 'Lake':mat('Lake',(.04,.202,.42),True),
 'Hub':mat('Hub',(.46,.19,.055),True),'Ground':mat('Ground',(.64,.69,.72))}
materials.update({
 'Vermilion':mat('Vermilion',(.76,.051,.016)),
 'Pale':mat('Pale',(.91,.67,.40),True),
 'Blue':mat('Blue',(.018,.21,.53)),
 'Carrier':mat('Carrier',(.69,.406,.19),True),
 'Magnet':mat('Magnet',(.43,.48,.52)),
 'Steel':mat('Steel',(.43,.51,.55))})
for c in ['Magnet','Steel']:
    n=materials[c].node_tree.nodes.get('Principled BSDF')
    n.inputs['Metallic'].default_value=.84
    n.inputs['Roughness'].default_value=.3
def add_item(obj):
    scene.collection.objects.link(obj)
    return obj
def obj(name,data):
    return add_item(b.data.objects.new(name,data))
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,coord,power,size,clr):
    l=b.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=clr
    o=obj(name,l);o.location=Vector(coord)*.32+Vector((0,-80,80));l.energy*=.1024;l.size*=.32;point(o,(0,-75,105))
lamp('Window',(-900,-1120,2250),47500000,1650,(1,.91,.8))
lamp('Bounce',(910,775,2130),27500000,1120,(.86,.94,1))
lamp('Strip',(1400,-900,880),16800000,1040,(1,.94,.9))
cam=obj('Camera',b.data.cameras.new('Camera'));scene.camera=cam
cam.data.type='PERSP';cam.data.clip_end=16000
b.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.2))
ground=b.context.object
ground.data.materials.append(materials['Ground'])
materials.update({
 'Deep':mat('Deep',(.012,.065,.09),True),
 'Red':mat('Red',(.88,.082,.022),True),
 'Mint':mat('Mint',(.16,.68,.44),True),
 'Maple':mat('Maple',(.97,.69,.36),True),
 'Ink':mat('Ink',(.025,.038,.045)),
 'Walnut':mat('Walnut',(.25,.095,.037),True),
 'Glass':mat('Glass',(.36,.78,.85))})
glass=materials['Glass']
nodes=glass.node_tree.nodes
link=glass.node_tree.links.new
mix=nodes.new('ShaderNodeMixShader')
edge=nodes.new('ShaderNodeLayerWeight')
edge.inputs['Blend'].default_value=.32
link(edge.outputs['Fresnel'],mix.inputs[0])
link(nodes.new('ShaderNodeBsdfTransparent').outputs[0],mix.inputs[1])
link(nodes.get("Principled BSDF").outputs[0],mix.inputs[2])
link(mix.outputs[0],nodes.get("Material Output").inputs[0])
cache={}
def model(data,choice):
    objs=[]
    for name,key,color,transform in data[choice]:
        if (key,color) not in cache:
            verts,tris=data['meshes'][key]
            mesh=b.data.meshes.new(key+color)
            mesh.from_pydata(verts,[],tris)
            mesh.update()
            mesh.materials.append(materials[color])
            if color in ['Birch','Maple'] and key not in ('PalmGrip','Counter'):
                mesh.materials.append(materials['Edge'])
                for f in mesh.polygons:
                    if abs(f.normal.z)<.1: f.material_index=1
            cache[key,color]=mesh
        o=obj(name,cache[key,color]);objs.append(o)
        o.matrix_world=Matrix(transform)
        # Separate coincident optical interfaces by 0.05 mm for Cycles only.
        if color=='Glass':o.location+=o.matrix_world.to_3x3()@Vector((0,0,.05))
        if key=='Marble':
            for face in o.data.polygons: face.use_smooth=True
            continue
        if key not in ('Touch','Handle','PalmGrip','HandlePeg','Counter','Foot'):continue
        mod=o.modifiers.new('Soft edge','BEVEL');mod.width=.08 if key.startswith(('Steel','Carrier','Magnet')) else .20
        mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.38;mod.use_clamp_overlap=True
        mod.harden_normals=True
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return objs

def cover(out):
    data=json.loads((out/'assembly.json').read_text())
    objs=model(data,'case')
    direction=Vector(data['views']['case'][0]).normalized()
    b.context.view_layer.update()
    points=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
    target=Vector([(min(p[i] for p in points)+max(p[i] for p in points))/2 for i in range(3)])
    cam.location=target+direction
    point(cam,target)
    inv=cam.rotation_euler.to_quaternion().inverted()
    projected=[inv@(p-target) for p in points]
    cam.data.lens=48
    distance=max(p.z+max(abs(p.x),abs(p.y)*1.44)*2*48/36 for p in projected)*1.05
    cam.location=target+direction*distance
    scene.render.resolution_x=1440
    scene.render.resolution_y=1000
    scene.cycles.samples=10
    scene.render.filepath=str(out/(data['name']+'.png'))
    b.ops.render.render(write_still=True)
