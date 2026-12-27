from pathlib import Path
import argparse
import base64
import struct
import json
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
    return json.dumps(dict(meshes=meshes, models=models, views=views),
                      separators=(",", ":"), ensure_ascii=False)


src=Path(__file__).resolve().parent
repo=src.parents[1]
boards = ('Juggleboard', 'Tracks')
notes={
 'Newton':'The model follows the four-sided V2 study. The eight V01 cutting sheets are available in Design notes.',
 'Puzzle':'Two identical sets of four pieces on the complete sheet. A single set is shown assembled.',
 'Domino-Board/Originals':'These early drawings predate the current removable board. The deck, plates and rail are separate studies.'
}
env=Environment(undefined=StrictUndefined,keep_trailing_newline=True)
template=env.from_string((src/'viewer.template').read_text(encoding='utf-8'))
import sys
sys.path.insert(0, str(src.parent / "Rendering"))
from viewer_pages import build_pages
library=(src/'package/build/three.min.js').read_text(encoding='utf-8')
license_text=(src/'package/LICENSE').read_text(encoding='utf-8')
parser = argparse.ArgumentParser(description="Build offline viewers for original drawings")
projects = (*boards, *notes)
parser.add_argument("project", nargs="?", choices=projects)
project = parser.parse_args().project
for dest in projects:
    if project and dest != project:
        continue
    folder=repo/'Projects'/dest
    data=(folder/'view.json').read_text(encoding="utf-8")
    model=json.loads(data)
    credit = dest != 'Puzzle'
    if dest in boards:
        board = env.from_string((src/'juggleboard.template').read_text(encoding='utf-8'))
        html = board.render(data=board_data(model), tracks=dest=='Tracks', library=library, license_text=license_text,
                            script=(src/'juggleboard.js').read_text(encoding="utf-8"))
    else:
        html = template.render(newton=dest=='Newton', puzzle=dest=='Puzzle',
                               data=data, info=notes[dest], library=library, license_text=license_text)
    title = 'Domino Board · Early drawings' if dest == 'Domino-Board/Originals' else model['name']
    design_notes = (src / (folder.name + '-notes.html')).read_text(encoding='utf-8')
    build_pages(folder, title, 'Originals', html, design_notes, credit=credit)
