import json
from pathlib import Path
import sys

src = Path(__file__).resolve().parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(src.parents[2] / "Tools/Rendering"))
from viewer_pages import build_pages, read

data = json.loads(read(src / "assembly.json"))
for vertices, _ in data["meshes"].values():
    for point in vertices:
        point[:] = [round(x, 5) for x in point]
build_pages(src.parent, read(src / "viewer.template"), read(src / "viewer.js"),
            json.dumps(data, separators=(",", ":")), read(src / "notes.html"),
            credit=True, pitch=[-1.54, 1.54])
