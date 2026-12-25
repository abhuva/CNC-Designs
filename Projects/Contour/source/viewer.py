"""Build the independent Render and Design notes pages for the site and offline use."""

import json
from html import escape
from pathlib import Path
from urllib.parse import quote

from profiles import PALETTE, ROOT, SIZES, curve

source = Path(__file__).resolve().parent


def read(name):
    return (source / name).read_text(encoding="utf-8").strip()


def drawings(size):
    paths = sorted((ROOT / "DXF" / size).glob("*.dxf"))
    if len(paths) != 18:
        raise ValueError(f"{size} needs all 18 drawings")
    links = "".join(
        f'<li><a download href="{quote(p.relative_to(ROOT).as_posix())}">{escape(p.stem)}</a></li>'
        for p in paths
    )
    return f"""<article><h3>{size}</h3>
<a download href="{size}.step">Download {size} STEP</a>
<details><summary>{len(paths)} DXF drawings</summary><ul>{links}</ul></details></article>"""


# The downloadable ZIP carries the shared page builder beside this script.
import sys
sys.path.insert(0, str(source.parents[2] / "Tools" / "Rendering") if not (source / "viewer_pages.py").is_file() else str(source))
from viewer_pages import build_pages


def build():
    data = {"colors": PALETTE}
    for size in SIZES:
        q = json.loads(read(size + ".json"))
        q["heights"] = [
            [
                round(curve(t / 4, q["travel"], path)[0], 5)
                for t in range(4 * q["travel"] + 1)
            ]
            for path in q["paths"]
        ]
        data[size] = q
    viewer = read("render.html")
    for key, path in {
        "SCRIPT": "viewer.js",
        "LICENSE": "package/LICENSE",
        "THREE": "package/three.min.js",
    }.items():
        viewer = viewer.replace(f"__{key}__", read(path))
    build_pages(
        ROOT, "Contour", "R04",
        viewer.replace("__DATA__", json.dumps(data, separators=(",", ":"))),
        read("notes.html").replace("__FILES__", "\n".join(map(drawings, SIZES))),
    )


if __name__ == "__main__":
    build()
