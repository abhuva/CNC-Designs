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
    return json.dumps(dict(meshes=meshes, parts=model["models"]["compact"],
                           direction=model["views"]["compact"][0]), separators=(",", ":"))


src=Path(__file__).resolve().parent
repo=src.parents[1]
notes={
 'Juggleboard':None,
 'Tracks':'Modular v1.0 · 118 × 960 per lane. The files include 360 and 600 mm connectors.',
 'Newton':'The assembly follows the four-sided Newton_Test_v2 study. Parts 1–8 show the separate V01 sheets.',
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
parser.add_argument("project", nargs="?", choices=notes)
project = parser.parse_args().project
for dest,info in notes.items():
    if project and dest != project:
        continue
    folder=repo/'Projects'/dest
    data=(folder/'view.json').read_text()
    model=json.loads(data)
    credit = dest != 'Puzzle'
    if dest == 'Juggleboard':
        board = env.from_string((src/'juggleboard.template').read_text(encoding='utf-8'))
        html = board.render(data=board_data(model), library=library, license_text=license_text,
                            script=(src/'juggleboard.js').read_text(encoding="utf-8"))
    else:
        html = template.render(newton=dest=='Newton', multiple_views=len(model['views'])>1,
                               data=data, info=info, library=library, license_text=license_text)
    title = 'Domino Board · Early drawings' if dest == 'Domino-Board/Originals' else model['name']
    design_notes = (src / (folder.name + '-notes.html')).read_text(encoding='utf-8')
    build_pages(folder, title, 'Originals', html, design_notes, credit=credit)
