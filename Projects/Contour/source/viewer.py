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


def page(name, title, content):
    text = read("template.html").replace("__TITLE__", title)
    for label, filename in (("Render", "Review.html"), ("Notes", "Notes.html")):
        attr = ' aria-current="page"' if name == filename else ""
        text = text.replace(f"__{label.upper()}__", attr)
    (ROOT / name).write_text(
        text.replace("__CONTENT__", content) + "\n", encoding="utf-8", newline="\n"
    )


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
    shared = ROOT.parents[1] / "Tools" / "Rendering" / "display.html"
    viewer = read("render.html")
    for key, path in {
        "DISPLAY": shared if shared.is_file() else "display.html",
        "SCRIPT": "viewer.js",
        "LICENSE": "package/LICENSE",
        "THREE": "package/three.min.js",
    }.items():
        viewer = viewer.replace(f"__{key}__", read(path))
    page(
        "Review.html",
        "Render",
        viewer.replace("__DATA__", json.dumps(data, separators=(",", ":"))),
    )
    page(
        "Notes.html",
        "Design notes",
        read("notes.html").replace("__FILES__", "\n".join(map(drawings, SIZES))),
    )


if __name__ == "__main__":
    build()
