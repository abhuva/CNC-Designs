"""Blender Cycles studio views, using the tessellated CAD solids and their assembly transforms."""

import json
import sys
from pathlib import Path

import bpy as b
from mathutils import Vector
from profiles import PALETTE

out = Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
scene = b.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 10
scene.cycles.max_bounces = 3
scene.render.threads_mode = "FIXED"
scene.render.threads = 6
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.09
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.world = b.data.worlds.new("Sky")
scene.world.use_nodes = True
scene.world.node_tree.nodes.get("Background").inputs[0].default_value = (
    0.82,
    0.9,
    1,
    1,
)
scene.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.46


def mat(name, rgb, grain=False, ply=False):
    m = b.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    nd = m.node_tree.nodes
    link = m.node_tree.links.new
    pr = nd.get("Principled BSDF")
    pr.inputs["Roughness"].default_value = 0.39
    pr.inputs[0].default_value = (*rgb, 1)
    if grain or ply:
        xyz = nd.new("ShaderNodeTexCoord").outputs["Object"]
        vec = nd.new("ShaderNodeVectorMath")
        vec.operation = "MULTIPLY"
        link(xyz, vec.inputs[0])
        vec.inputs[1].default_value = (0.016, 0.27, 0.12) if not ply else (0, 0, 1.9)
        if ply:
            split = nd.new("ShaderNodeSeparateXYZ")
            link(vec.outputs[0], split.inputs[0])
            wave = nd.new("ShaderNodeMath")
            wave.operation = "SINE"
            link(split.outputs[2], wave.inputs[0])
            fac = wave.outputs[0]
        else:
            noise = nd.new("ShaderNodeTexNoise")
            noise.inputs["Scale"].default_value = 1
            noise.inputs["Detail"].default_value = 4
            link(vec.outputs[0], noise.inputs[0])
            fac = noise.outputs[0]
        mix = nd.new("ShaderNodeMixRGB")
        mix.inputs[1].default_value = (*(u * (0.65 if ply else 0.72) for u in rgb), 1)
        mix.inputs[2].default_value = (*(u * 1.22 for u in rgb), 1)
        link(fac, mix.inputs[0])
        link(mix.outputs[0], pr.inputs[0])
    return m


data = {"colors": PALETTE}
dest = out.parent
materials = {
    k: mat(
        k,
        tuple(((v >> i & 255) / 255) ** 2.2 for i in [16, 8, 0]),
        k in ("walnut", "maple", "light"),
    )
    for k, v in data["colors"].items()
}
materials["Ground"] = mat("Ground", (0.64, 0.62, 0.56))
for c in ["steel", "brass"]:
    n = materials[c].node_tree.nodes.get("Principled BSDF")
    n.inputs["Metallic"].default_value = 0.84
    n.inputs["Roughness"].default_value = 0.3


def add_item(obj):
    scene.collection.objects.link(obj)
    return obj


def obj(name, data):
    return add_item(b.data.objects.new(name, data))


def point(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def lamp(name, coord, power, size, clr):
    l = b.data.lights.new(name, "AREA")
    l.energy = power
    l.shape = "DISK"
    l.size = size
    l.color = clr
    o = obj(name, l)
    o.location = Vector(coord) * 0.74 + Vector((0, -80, 185))
    l.energy *= 0.5476
    l.size *= 0.74
    point(o, (0, -80, 185))


lamp("Window", (-900, -1120, 2250), 47500000, 1650, (1, 0.91, 0.8))
lamp("Bounce", (910, 775, 2130), 27500000, 1120, (0.86, 0.94, 1))
lamp("Strip", (1400, -900, 880), 16800000, 1040, (1, 0.94, 0.9))
cam = obj("Camera", b.data.cameras.new("Camera"))
scene.camera = cam
cam.data.type = "PERSP"
cam.data.clip_end = 16000
b.ops.mesh.primitive_plane_add(size=20000, location=(0, 0, -0.2))
ground = b.context.object
ground.data.materials.append(materials["Ground"])
cache = {}


def place(source, name, i, offset, stroke=None, spread=0):
    q = json.loads((source / (name + ".json")).read_text())
    idx, t, h = q["demo"] if stroke is None else stroke
    objs = []
    for k, color, g in q["parts"] + [
        [q["names"][idx], "light", "panel"],
        [q["names"][idx], "light", "front"],
    ]:
        if spread and g == "lid":
            continue
        if color == "accent":
            color = ["teal", "red"][i]
        mesh = b.data.meshes.new(k)
        vs, tris = q["meshes"][k]
        mesh.from_pydata(vs, [], tris)
        mesh.update()
        mesh.materials.append(materials[color])
        o = obj(k, mesh)
        dy = (-138 if g == "front" else 0) + spread * {
            "front": -1,
            "panel": 1,
            "frontFix": -1.38,
            "rearFix": 1.38,
            "grip": -1.85,
        }.get(g, 0)
        o.location = (
            offset
            + (t - q["travel"] / 2 if g in ("truck", "head", "wheel", "grip") else 0),
            dy,
            h if g in ("head", "wheel", "grip") else 0,
        )
        objs.append(o)
        mod = o.modifiers.new("Edges", "BEVEL")
        mod.width = (
            2.2
            if k in ["Deck", "Palm pad"]
            else (0.65 if color in ["maple", "light", "walnut"] else 0.24)
        )
        mod.segments = 3
        mod.limit_method = "ANGLE"
        mod.angle_limit = 0.38
        mod.use_clamp_overlap = True
        mod.harden_normals = True
        o.modifiers.new("Normals", "WEIGHTED_NORMAL")
    return objs


def render(name, target, direction, distance, w, h):
    cam.location = Vector(target) + Vector(direction).normalized() * distance
    point(cam, target)
    cam.data.lens = 48
    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.cycles.samples = 8
    scene.render.filepath = str(dest / (name + ".png"))
    b.ops.render.render(write_still=True)


def pair():
    return place(out, "Compact", 0, -422) + place(out, "Large", 1, 237)


if __name__ == "__main__":
    if "detail" not in sys.argv:
        objects = pair()
        render("Contour-R04", (15, -72, 274), (0.61, -2, 1.08), 2020, 1760, 1144)
        for o in objects:
            o.hide_render = True
    if "main" not in sys.argv:
        place(out, "Compact", 0, 0, (5, 47, 12), spread=140)
        render("Rollers", (0, -127, 116), (1.6, -1.16, 1.28), 1250, 1488, 1096)
