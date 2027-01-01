"""Blender Cycles studio views, using the tessellated CAD solids and their assembly transforms."""
import bpy as b, sys, json
from mathutils import Matrix,Vector
from pathlib import Path
out=Path(__file__).resolve().parent
scene=b.context.scene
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
 'Steel':mat('Steel',(.27,.44,.55)),'Bar':mat('Bar',(.12,.16,.19)),
 'Teal':mat('Teal',(.012,.315,.32),True),'Amber':mat('Amber',(.98,.423,.034),True),
 'Lake':mat('Lake',(.04,.202,.42),True),
 'Hub':mat('Hub',(.46,.19,.055),True),'Ground':mat('Ground',(.64,.69,.72))}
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
lamp('Window',(-460,-520,1300),18500000,1020,(1,.91,.8))
lamp('Bounce',(600,670,900),12400000,840,(.86,.94,1))
lamp('Strip',(-1050,480,620),7600000,520,(1,.94,.9))
cam=obj('Camera',b.data.cameras.new('Camera'));scene.camera=cam
cam.data.type='ORTHO';cam.data.clip_end=16000
b.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.2))
ground=b.context.object
ground.data.materials.append(materials['Ground'])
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
            if color in ['Birch','Teal','Lake','Amber','Hub']:
                mesh.materials.append(materials['Edge'])
                for f in mesh.polygons:
                    if abs(f.normal.z)<.1: f.material_index=1
            cache[key,color]=mesh
        o=obj(name,cache[key,color]);objs.append(o)
        o.matrix_world=Matrix(transform)
        if color=='Rubber':
            for face in o.data.polygons: face.use_smooth=True
            continue
        mod=o.modifiers.new('Soft edge','BEVEL');mod.width=.22 if key in ['Disc','Card','Rail','Cap','MountRail','MountCap','MountDisc','MountCard','LowerCut','UpperCut'] else .55
        mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.38;mod.use_clamp_overlap=False
        mod.harden_normals=True
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return objs
def render(data,choice,direction,w,h,margin,filename,fast):
    objs=model(data,choice)
    cam.location=Vector(direction).normalized()*2600
    point(cam,(0,0,0))
    b.context.view_layer.update()
    world=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
    low=min(v.z for v in world)
    ground.location.z=low-(.18 if choice!='detail' else 12)
    iv=cam.matrix_world.inverted()
    pts=[iv@v for v in world]
    xmin,xmax=min(v.x for v in pts),max(v.x for v in pts)
    ymin,ymax=min(v.y for v in pts),max(v.y for v in pts)
    cam.location+=cam.rotation_euler.to_matrix()@Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
    cam.data.ortho_scale=max(xmax-xmin,(ymax-ymin)*w/h)*margin*max(1,h/w)
    scene.render.resolution_x=w//2 if fast else w
    scene.render.resolution_y=h//2 if fast else h
    scene.cycles.samples=3 if fast else 4
    dest=out.parent / ('R05' if 'r05' in sys.argv else '.') if choice in ('magnetic','complete') else out
    if "dock" in data:
        if choice == "solo":
            dest = out.parent
        else:
            dest = out.parents[1] / "Magnets-Base"
            if choice == "complete":
                dest = dest / "With-Domino"
    scene.render.filepath=str(dest/(filename+'.png'))
    b.ops.render.render(write_still=True)
    for o in objs: b.data.objects.remove(o,do_unlink=True)
def lane():
    return json.loads((out/('magnetic.json' if 'r05' in sys.argv else 'glued.json')).read_text())

def assembled():
    data=lane()
    data['complete']=data['magnetic']+data['mechanism']
    return data


def solo_preview():
    data = lane()
    data["solo"] = [part for part in data["magnetic"] if part[1] in ("Top","Grip")] + data["mechanism"]
    for _,_,_,matrix in data["solo"]:
        matrix[2][3] -= data["dock"]["baseHeight"]
    data["views"]["solo"] = [*data["views"]["complete"][:-1], "Domino_Solo_R06"]
    return data


def base_preview():
    base=lane()
    if "dock" in base:
        base["magnetic"]=[row for row in base["magnetic"] if row[1] not in ("Top","Grip")]
        return base
    # Leave space above the slots for the blocks in the exploded illustration.
    for _,key,_,matrix in base['magnetic']:
        matrix[2][3]+={'Top':148,'Middle':60,'Key':87,'Magnet':95,'Backer':95,'Pin':30,'Foot':-18}.get(key,0)
    return base


if __name__=='__main__':
    if 'r05' not in sys.argv and ('solo' in sys.argv or 'all' in sys.argv):
        solo=solo_preview()
        render(solo,'solo',*solo['views']['solo'],'fast' in sys.argv)
    if 'complete' in sys.argv or 'all' in sys.argv:
        full=assembled()
        render(full,'complete',*full['views']['complete'],'fast' in sys.argv)
    if 'magnetic' in sys.argv or 'all' in sys.argv:
        base=base_preview()
        render(base,'magnetic',*base['views']['magnetic'],'fast' in sys.argv)
    for choice in ['joint','bottom','board','trial','detail']:
        if choice in sys.argv or ('all' in sys.argv and 'r05' in sys.argv):
            data=json.loads((out/'assembly.json').read_text())
            render(data,choice,*data['views'][choice],'fast' in sys.argv)

