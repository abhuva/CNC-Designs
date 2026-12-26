"""Blender Cycles studio views, using the tessellated CAD solids and their assembly transforms."""
import bpy as b, json, math
import numpy as np
import trimesh as tr
from mathutils import Matrix,Vector
from pathlib import Path
out=Path(__file__).resolve().parents[1]
b.ops.wm.read_factory_settings(use_empty=True)
scene=b.context.scene
scene.render.engine='CYCLES'
scene.cycles.samples=10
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
scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.73,.82,.92,1)
scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.29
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
        vec.inputs[1].default_value=(.007,.15,.09) if not ply else (0,0,1.9)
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

materials={k:mat(k,c,True) for k,c in {
    'Birch':(.76,.49,.25),'Honey':(.59,.29,.105),'Maple':(.88,.64,.34),
    'Sea':(.019,.29,.26),'Deep':(.016,.092,.13),'Apricot':(.99,.31,.06)}.items()}
materials['Ground']=mat('Ground',(.65,.71,.72))
def add_item(obj):
    scene.collection.objects.link(obj)
    return obj
def obj(name,data):
    return add_item(b.data.objects.new(name,data))
def point(o,target):
    o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def lamp(name,coord,power,size,clr):
    l=b.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;l.color=clr
    o=obj(name,l);o.location=coord;point(o,(0,0,0))

lamp('Window',(-1700,-1280,1140),44800000,1020,(1,.92,.78))
lamp('Bounce',(1100,750,2010),19800000,1750,(.88,.93,1))
lamp('Strip',(1550,-700,690),6500000,870,(1,.94,.9))
cam=obj('Camera',b.data.cameras.new('Camera'));scene.camera=cam
cam.data.type='PERSP';cam.data.clip_end=16000
b.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.2))
ground=b.context.object
ground.data.materials.append(materials['Ground'])

def model(data,choice):
    cache={}
    objs=[]
    for name,key,color,transform in data[choice]:
        if (key,color) not in cache:
            folder='Edges' if '-' in key else 'Trail'
            part=tr.load_mesh(out/folder/(key+'.stl'))
            mesh=b.data.meshes.new(key+color)
            mesh.from_pydata(part.vertices.tolist(),[],part.faces.tolist())
            mesh.update()
            mesh.materials.append(materials['Maple' if color=='Sea' else color])
            mesh.materials.append(materials['Sea'])
            for f in mesh.polygons:
                if f.normal.z>.025:
                    f.use_smooth=True
                    if color=='Sea' and f.center.z>31:f.material_index=1
            cache[key,color]=mesh
        o=obj(name,cache[key,color]);objs.append(o)
        o.matrix_world=Matrix(transform)
    return objs
if __name__=='__main__':
    data=json.loads((out/'assembly.json').read_text())
    for choice in ['trail']:
        objs=model(data,choice)
        direction,w,h,_,name=data['views'][choice]
        target=Vector((0,0,29))
        cam.location=target+Vector(direction).normalized()*2640
        point(cam,target)
        cam.data.lens=48
        scene.render.resolution_x=w
        scene.render.resolution_y=h
        scene.cycles.samples=9
        scene.render.filepath=str(out/(name+'.png'))
        b.ops.render.render(write_still=True)
    # Close views of the actual relief solids. Keep one material and one light
    # angle across the series so that the surface itself makes the shadows.
    for o in objs:
        o.hide_render = True
    b.data.objects['Window'].location=(-1500,-470,520)
    b.data.objects['Window'].data.size=490
    b.data.objects['Window'].data.energy=32000000
    scene.render.resolution_x=1440
    scene.render.resolution_y=960
    scene.cycles.samples=14
    cam.data.lens=64
    for key, height, distance in [('Rock',52,375),('Pebbles',39,330),('Sand',31,149)]:
        tile = next(o for o in objs if o.name==key)
        tile.hide_render = False
        tile.matrix_world = Matrix.Identity(4)
        tile.data.materials[0] = materials['Birch']
        target=Vector((0,0,height))
        cam.location=target+Vector((.32,-1,.76)).normalized()*distance
        point(cam,target)
        scene.render.filepath=str(out/(key+'.png'))
        b.ops.render.render(write_still=True)
        tile.hide_render = True
