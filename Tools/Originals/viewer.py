from pathlib import Path
import argparse
import base64
import struct
import json
import sys
from jinja2 import Environment, StrictUndefined

def board_data(model):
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
    return json.dumps(dict(meshes=meshes, models=models, views=views, roll=model["roll"]),
                      separators=(",", ":"), ensure_ascii=False)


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
        if dest in ('Juggleboard', 'Tracks'):
            tracks = dest == 'Tracks'
            gallery = env.from_string(read(src / 'lane-sets.html')).render(
                tracks=tracks, site=SITE, other='Juggleboard' if tracks else 'Tracks',
                initial=8 if tracks else 6,
                layouts=[
                    (1, 'One track on its own.'),
                    (3, 'Three separate tracks side by side.'),
                    (6, 'The five-lane Juggleboard with one track alongside it.'),
                    (8, 'The Juggleboard with all three tracks alongside it.'),
                ])
            design_notes = design_notes.replace('__LANE_SETS__', gallery)
        badge = "Original" if item.get("archive") else "Draft"
        controls = env.from_string(read(src / "juggleboard.template")).render(
            tracks=dest.split("/")[0] == "Tracks", original=item.get("archive"), revision=item["revision"])
        build_pages(folder, controls, read(src / "juggleboard.js"), board_data(json.loads(data)),
                    design_notes, credit=True, badge=badge,
                    reset="Reset", overlay=read(src / "ball-controls.html"),
                    label=f"3D {item['title']}. Press a lane number to roll a ball.")
    else:
        context = dict(newton=dest == "Newton", puzzle=dest == "Puzzle", info=notes[dest])
        controls = env.from_string(read(src / "viewer.template")).render(**context)
        script = env.from_string(read(src / "viewer.js")).render(**context)
        build_pages(folder, controls, script, data, design_notes,
                    credit=dest != "Puzzle", badge="Originals", reset="Reset")
