"""Build the hand-driven machines with the same stage as every other viewer."""
from html import escape
from pathlib import Path
import sys


def pages(src, meta):
    shared = Path(__file__).resolve().parent
    if not (src / "viewer_pages.py").is_file():
        sys.path.insert(0, str(shared.parent / "Rendering"))
    from viewer_pages import build_pages, read
    controls = read(shared / "automata.template")
    for key, value in meta.items():
        controls = controls.replace("__" + key + "__", escape(value))
    build_pages(src.parent, controls, read(shared / "automata.js"), read(src.parent / "assembly.json"),
                read(src / "notes.html"), reset="Fit view", pitch=[-1.54, 1.54], zoom=[.45, 6])
