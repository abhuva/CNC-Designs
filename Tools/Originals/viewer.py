from pathlib import Path
import argparse
import base64
import struct
import json
import sys
from jinja2 import Environment, StrictUndefined

def recesses(mesh, depth):
    """Group the triangles on each pocket floor, including islands in the letters."""
    vertices, faces = mesh
    links = {i: set() for i, v in enumerate(vertices) if v[2] == depth}
    for face in faces:
        if all(i in links for i in face):
            for i in face:
                links[i].update(face)
    while links:
        queue = {next(iter(links))}
        group = set()
        while queue:
            i = queue.pop()
            group.add(i)
            queue.update(links.pop(i) - group)
        xy = [vertices[i] for i in group]
        yield [f(p[k] for p in xy) for f in (min, max) for k in (0, 1)], group


def finish_data(model):
    """Use the actual engraved outlines and foot centres, including the reversed underside."""
    track = "single" in model["models"]
    feet, inks = [], {}
    for key, depth in (("Top", 9), ("Bottom", 2)):
        mesh = model["meshes"][key]
        codes = bytearray(len(mesh[0]))
        signature = []
        for (x0, y0, x1, y1), indices in recesses(mesh, depth):
            width, height = x1 - x0, y1 - y0
            if key == "Bottom" and abs(width - 16.4) < .01 and abs(height - 16.4) < .01:
                feet.append([(x0 + x1) / 2, (y0 + y1) / 2])
            elif key == "Bottom" and y0 > 0:
                for i in indices:
                    codes[i] = 3  # Unpainted version lettering
            else:
                along = x0 + x1 if key == "Bottom" else -y0 - y1
                signature.append((along, width * height, indices))
        if key == "Top" or track:
            # Reading order puts the three shapes of the E first and Arts last.
            signature.sort(key=lambda stroke: stroke[0])
            expected = 3 if track and key == "Top" else 11
            if len(signature) != expected:
                raise ValueError(f"Check the {key} signature before assigning varnish colours")
            head = min(range(3), key=lambda n: signature[n][1])
            for n, (_, _, indices) in enumerate(signature):
                for i in indices:
                    codes[i] = 2 if n == head or n >= 7 else 1
        inks[key] = base64.b64encode(codes).decode("ascii")
    if len(feet) != (8 if track else 10):
        raise ValueError("Check the foot recesses")
    grain = base64.b64encode((src / "plywood_diff_1k.jpg").read_bytes()).decode("ascii")
    return dict(feet=sorted(feet), inks=inks, grain="data:image/jpeg;base64," + grain,
                swatches=json.loads(read(src / "swatches.json")))


def board_data(model, finished):
    """Pack the exact GPU buffer formats instead of thousands of nested JSON arrays."""
    def encode(rows, fmt):
        pack = struct.Struct(fmt).pack
        return base64.b64encode(b"".join(pack(*row) for row in rows)).decode("ascii")

    meshes = {
        name: [encode(vertices, "<3f"), encode(triangles, "<3H")]
        for name, (vertices, triangles) in model["meshes"].items()
    }
    # Omit Blender's output size and margins, and the DXF part indices.
    models = {key: [part[:5] for part in parts] for key, parts in model["models"].items()}
    views = {key: dict(direction=view[0], title=view[4], note=view[5])
             for key, view in model["views"].items()}
    data = dict(meshes=meshes, models=models, views=views, roll=model["roll"])
    if finished:
        data["finish"] = finish_data(model)
    return json.dumps(data, separators=(",", ":"), ensure_ascii=False)


src = Path(__file__).resolve().parent
offline = (src.parent / "viewer_pages.py").is_file()
root = src.parents[2] if offline else src.parents[1] / "Projects"
sys.path.insert(0, str(src.parent if offline else src.parent / "Rendering"))
from viewer_pages import SITE, build_pages, metadata, read
boards = ('Juggleboard', 'Juggleboard/v1.0', 'Tracks', 'Tracks/v1.0')
notes={
 'Newton':'The model follows the four-sided V2 study. The eight V01 cutting sheets are available in Design notes.',
 'Puzzle':'Two identical sets of four pieces on the complete sheet. A single set is shown assembled.',
 'Domino-Board/Originals':'These early drawings predate the current removable board. The deck, plates and rail are separate studies.'
}
env = Environment(undefined=StrictUndefined, keep_trailing_newline=True, lstrip_blocks=True)
parser = argparse.ArgumentParser(description="Build offline viewers for original drawings")
projects = [item["folder"] for item in json.loads(read("viewer.json"))
            if item.get("archive") or item.get("viewer") == "originals"] if offline else (*boards, *notes)
parser.add_argument("project", nargs="?", choices=projects)
project = parser.parse_args().project
for dest in projects:
    if project and dest != project:
        continue
    folder = root / dest
    data = read(folder / "view.json")
    item = metadata(folder)
    design_notes = read(src / item.get("notes_file", folder.name + "-notes.html"))
    if dest in boards:
        finished = item.get("finished_view", False)
        script = read(src / "juggleboard.js")
        picker = styles = ""
        tracks = dest.split("/")[0] == "Tracks"
        other = 'Juggleboard' if tracks else 'Tracks'
        if finished:
            script += "\n" + read(src / "finish.js") + "\n" + read(src / "picker.js")
            styles = read(src / "finish.css")
            mark = src / "EigenArts.svg" if offline else src.parents[1] / "Branding/EigenArts.svg"
            picker = env.from_string(read(src / "finish-controls.html")).render(
                logo=read(mark), site=SITE, other=other)
        if not item.get("archive"):
            gallery = env.from_string(read(src / 'lane-sets.html')).render(
                tracks=tracks, site=SITE, other=other,
                initial=8 if tracks else 6,
                layouts=[
                    (1, 'One track on its own.'),
                    (3, 'Three separate tracks side by side.'),
                    (6, 'The five-lane Juggleboard with one track alongside it.'),
                    (8, 'The Juggleboard with all three tracks alongside it.'),
                ])
            design_notes = design_notes.replace('__LANE_SETS__', gallery)
            design_notes = design_notes.replace('__LANE_CONTACT__', read(src / 'lane-contact.html'))
        badge = "Original" if item.get("archive") else "Draft"
        controls = env.from_string(read(src / "juggleboard.template")).render(
            tracks=tracks, original=item.get("archive"), revision=item["revision"], picker=picker)
        build_pages(folder, controls, script, board_data(json.loads(data), finished),
                    design_notes, credit=True, badge=badge,
                    reset="Reset", overlay=read(src / "ball-controls.html"), styles=styles,
                    label=f"3D {item['title']}. Press a lane number to roll a ball.")
    else:
        context = dict(newton=dest == "Newton", puzzle=dest == "Puzzle", info=notes[dest])
        controls = env.from_string(read(src / "viewer.template")).render(**context)
        script = env.from_string(read(src / "viewer.js")).render(**context)
        build_pages(folder, controls, script, data, design_notes,
                    credit=dest != "Puzzle", badge="Originals", reset="Reset")
