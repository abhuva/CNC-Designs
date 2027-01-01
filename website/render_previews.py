"""Render perspective covers for the home page with Blender's Python module."""
import argparse
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tomllib

import bpy
import numpy as np
from mathutils import Vector

WEB = Path(__file__).resolve().parent
ROOT = WEB.parent
OUT = WEB / "assets" / "previews"


def studio(item):
    """Reuse the project's assembly, lights and materials without rendering its drawings."""
    folder = ROOT / "Projects" / item["folder"]
    source = folder / "source"
    if item["folder"] == "Magnets-Base":
        source = ROOT / "Projects/Domino-Board/source"
    if item.get("archive") or item.get("viewer") in ("originals", "static"):
        source = ROOT / "Tools" / "Originals"
    sys.path.insert(0, str(source))
    try:
        renderer = runpy.run_path(str(source / "render.py"))
    finally:
        sys.path.pop(0)
    if item.get("viewer") == "static":
        data = json.loads((folder / "assembly.json").read_bytes())
        for color in {part[1] for part in data["parts"]}:
            rgb = bytes.fromhex(color.removeprefix("#"))
            renderer["materials"][color] = renderer["mat"](color, tuple((c / 255) ** 2.2 for c in rgb))
        data["models"] = {"assembly": data["parts"]}
        return renderer["model"](data, "assembly"), (-.48, -1, .84)
    if item["slug"] == "domino-board":
        data = renderer["solo_preview"]()
        return renderer["model"](data, "solo"), data["views"]["solo"][0]
    if item["slug"] == "magnets-base":
        data = renderer["base_preview"]()
        return renderer["model"](data, "magnetic"), data["views"]["magnetic"][0]
    if item["slug"] == "contour":
        return renderer["pair"](), (.61, -2, 1.08)
    if item["slug"] == "marble-plate":
        return renderer["populate"](renderer["data"], "Marble-Plate"), (-.44, -1, .84)

    if item.get("archive") or item.get("viewer") == "originals":
        data = json.loads((folder / "view.json").read_bytes())
        choice = next(iter(data["views"]))
    else:
        assembly = folder / "assembly.json"
        if not assembly.is_file():
            assembly = source / "assembly.json"
        data = json.loads(assembly.read_bytes())
        choice = next(k for k, view in data["views"].items() if view[4] + ".png" == item["image"])
    return renderer["model"](data, choice), data["views"][choice][0]


def fit_camera(camera, objects, direction, aspect):
    """Fit the projected mesh, including the corners nearest the camera."""
    bpy.context.view_layer.update()
    world = []
    for obj in objects:
        xyz = np.empty(3 * len(obj.data.vertices), dtype=np.float32)
        obj.data.vertices.foreach_get("co", xyz)
        transform = np.asarray(obj.matrix_world)
        world.append(xyz.reshape(-1, 3) @ transform[:3, :3].T + transform[:3, 3])
    vertices = np.concatenate(world)
    centre = (vertices.min(axis=0) + vertices.max(axis=0)) / 2
    axis = Vector(direction).normalized()
    rotation = (-axis).to_track_quat("-Z", "Y")
    x, y, z = ((vertices - centre) @ np.asarray(rotation.to_matrix())).T
    camera.rotation_euler = rotation.to_euler()
    camera.data.type = "PERSP"
    camera.data.sensor_fit = "HORIZONTAL"
    camera.data.lens = 42
    focal = camera.data.lens / camera.data.sensor_width

    # Sensor shifts centre the silhouette without changing the viewing angle.
    near = z.max() + camera.data.clip_start
    far = near + 4 * np.ptp(vertices, axis=0).max()
    for _ in range(24):
        distance = (near + far) / 2
        scale = focal / (distance - z)
        u, v = x * scale, y * scale
        if max(np.ptp(u), np.ptp(v) * aspect) > .875:
            near = distance
        else:
            far = distance
    camera.location = Vector(centre) + axis * distance
    camera.data.shift_x = (u.min() + u.max()) / 2
    camera.data.shift_y = (v.min() + v.max()) / 2


def render(item):
    if item["folder"].startswith("Cord-"):
        # The Cord family renders the opening pose directly in the shared viewer.
        src = ROOT / "Projects" / item["folder"] / item["image"]
        image = bpy.data.images.load(str(src), check_existing=False)
        scene = bpy.data.scenes.new("Cord preview")
        try:
            scene.view_settings.view_transform = "Standard"
            scene.render.image_settings.file_format = "WEBP"
            scene.render.image_settings.quality = 94
            image.save_render(str(OUT / (item["slug"] + ".webp")), scene=scene)
        finally:
            bpy.data.images.remove(image)
            bpy.data.scenes.remove(scene)
        return
    # This model is built directly in Three.js, with no intermediate CAD meshes.
    if item["slug"] == "step-key-puzzle":
        subprocess.run(["node", "source/previews.cjs", "--card", str(OUT / "step-key-puzzle.webp")],
                       cwd=ROOT / "Projects" / item["folder"], check=True)
        return
    objects, direction = studio(item)
    scene = bpy.context.scene
    width, height = 912, 600
    fit_camera(scene.camera, objects, direction, width / height)
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.cycles.samples = 8
    scene.render.image_settings.file_format = "WEBP"
    scene.render.image_settings.quality = 91
    scene.render.filepath = str(OUT / (item["slug"] + ".webp"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    catalog = tomllib.loads((WEB / "catalog.toml").read_text(encoding="utf-8"))["project"]
    cards = {item["slug"]: item for item in catalog if not item.get("parent")}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="*", help="Project slugs to render (default is all cards)")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    for slug in args.slugs or cards:
        if slug not in cards:
            parser.error(f"Unknown card {slug}")
        print(f"Rendering {slug}", flush=True)
        render(cards[slug])
