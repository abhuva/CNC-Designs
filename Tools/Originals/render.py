"""Blender Cycles studio views, using the tessellated CAD solids and their assembly transforms."""
import bpy as b, sys, json
from mathutils import Matrix,Vector
from pathlib import Path
projects=Path(__file__).resolve().parents[2]/"Projects"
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
materials={
 'Edge':mat('Edge',(.6,.326,.144),ply=True),
 'Teal':mat('Teal',(.012,.315,.32),True),
 'Ground':mat('Ground',(.64,.69,.72)),
 'Blue':mat('Blue',(.018,.21,.53)),
 'Steel':mat('Steel',(.43,.51,.55)),
 'Honey':mat('Honey',(.57,.26,.092),True),
 'Maple':mat('Maple',(.79,.514,.264),True),
 'Walnut':mat('Walnut',(.25,.095,.03),True),
 'Red':mat('Red',(.75,.025,.014)),
 'Gold':mat('Gold',(.97,.51,.025)),
 'Coral':mat('Coral',(.75,.12,.038),True),
 'Yellow':mat('Yellow',(.92,.64,.029),True),
 'Lime':mat('Lime',(.31,.625,.135),True),
 'Green':mat('Green',(.022,.365,.13)),
 'Cord':mat('Cord',(.92,.88,.79))}
steel=materials['Steel'].node_tree.nodes.get('Principled BSDF')
steel.inputs['Metallic'].default_value=.84
steel.inputs['Roughness'].default_value=.3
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

def has_stamp(data, key):
    return key == 'lane1' or (key == 'Top' and any(v[2] == 9 for v in data['meshes'][key][0]))

def model(data,choice):
    objs=[]
    for key,color,transform,*_ in data["models"][choice]:
        engraved = choice in ('compact', 'trio', 'five', 'single') and has_stamp(data, key)
        if (key,color) not in cache:
            verts,tris=data['meshes'][key]
            mesh=b.data.meshes.new(key+color)
            mesh.from_pydata(verts,[],tris)
            mesh.update()
            mesh.materials.append(materials[color])
            if color in ['Maple','Honey','Teal','Coral','Gold'] and not key.startswith(('sphere','rod')):
                mesh.materials.append(materials['Edge'])
                if engraved:
                    mesh.materials.append(materials['Honey'])
                for f in mesh.polygons:
                    if abs(f.normal.z)<.1: f.material_index=1
                    elif engraved and 0 < f.center.z < 12:
                        f.material_index = 2  # exposed ply at the bottom of the stamp
            cache[key,color]=mesh
        o=obj(key,cache[key,color]);objs.append(o)
        o.matrix_world=Matrix(transform)
        if key.startswith(('rod','sphere')):
            for face in o.data.polygons: face.use_smooth=True
            continue
        if key == 'Top' and engraved:
            # A bevel crosses the tapered lettering and leaves hairlines on the top face.
            continue
        mod=o.modifiers.new('Soft edge','BEVEL');mod.width=.20
        if engraved:
            mod.width = .035  # keep the fine tips of the recessed mark
        mod.segments=3;mod.limit_method='ANGLE';mod.angle_limit=.38;mod.use_clamp_overlap=False
        mod.harden_normals=True
        o.modifiers.new('Weighted normals','WEIGHTED_NORMAL')
    return objs

def juggleboard(data, fast):
    choice = 'trio' if data['name'] == 'Tracks' else 'compact'
    objects = model(data, choice)
    direction, width, height, margin = data['views'][choice][:4]
    cam.data.type = 'PERSP'
    cam.data.lens = 45
    cam.location = Vector(direction).normalized() * 2000
    point(cam, (0, 0, 0))
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 50 if fast else 100
    scene.cycles.samples = 4 if fast else 24
    b.context.view_layer.update()
    vertices = [o.matrix_world @ v.co for o in objects for v in o.data.vertices]
    # In the original two-sheet assembly the balls extend below the board.
    ground.location.z = min(v.z for v in vertices) - .18
    fit, _ = cam.camera_fit_coords(b.context.evaluated_depsgraph_get(),
                                   [c for vertex in vertices for c in vertex])
    axis = Vector(direction).normalized()
    cam.location = fit + axis * fit.dot(axis) * (margin - 1)
    suffix = '_proof.png' if fast else '.png'
    scene.render.filepath = str(out / ('Overview' + suffix))
    b.ops.render.render(write_still=True)
    if any(has_stamp(data, part[0]) for part in data['models'][choice]):
        stamp_detail(choice, suffix)
    for o in objects:
        b.data.objects.remove(o, do_unlink=True)
    cam.data.type = 'ORTHO'
    scene.render.resolution_percentage = 100

def stamp_detail(choice, suffix):
    # Show the mark at its actual scale next to the mouth of a lane.
    if choice == 'trio':
        focus = Vector((-451, 0, 48))
        cam.location = focus + Vector((-35, -86, 159))
    else:
        # Look down the centre lane from the player's end so the signature reads upright.
        focus = Vector((-438, 0, 36))
        cam.location = focus + Vector((-100, 0, 371))
    cam.data.lens = 52
    point(cam, focus)
    scene.render.resolution_x = 1120
    scene.render.resolution_y = 700
    scene.render.filepath = str(out / ('Stamp' + suffix))
    b.ops.render.render(write_still=True)
def render(data,choice,direction,w,h,margin,filename,fast):
    objs=model(data,choice)
    cam.location=Vector(direction).normalized()*2600
    point(cam,(0,0,0))
    b.context.view_layer.update()
    world=[o.matrix_world@v.co for o in objs for v in o.data.vertices]
    low=min(v.z for v in world)
    ground.location.z=low-.18
    iv=cam.matrix_world.inverted()
    pts=[iv@v for v in world]
    xmin,xmax=min(v.x for v in pts),max(v.x for v in pts)
    ymin,ymax=min(v.y for v in pts),max(v.y for v in pts)
    cam.location+=cam.rotation_euler.to_matrix()@Vector(((xmin+xmax)/2,(ymin+ymax)/2,0))
    cam.data.ortho_scale=max(xmax-xmin,(ymax-ymin)*w/h)*margin*max(1,h/w)
    scene.render.resolution_x=w//2 if fast else w
    scene.render.resolution_y=h//2 if fast else h
    scene.cycles.samples=3 if fast else 6
    scene.render.filepath=str(out/(filename+('_proof' if fast else '')+'.png'))
    b.ops.render.render(write_still=True)
    for o in objs: b.data.objects.remove(o,do_unlink=True)
if __name__=='__main__':
    for folder in ['Juggleboard','Juggleboard/v1.0','Tracks','Puzzle','Newton','Domino-Board/Originals']:
        if folder not in sys.argv and 'all' not in sys.argv:continue
        out=projects/folder
        cache.clear()
        data=json.loads((out/'view.json').read_bytes())
        if folder in ('Juggleboard', 'Juggleboard/v1.0', 'Tracks'):
            juggleboard(data, 'fast' in sys.argv)
            continue
        key=next(iter(data['views']))
        render(data,key,*data['views'][key][:4],'Overview','fast' in sys.argv)
