from pathlib import Path
import sys

src = Path(__file__).resolve().parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(src.parents[2] / "Tools/Rendering"))
from viewer_pages import build_pages, read
from geometry import ROOT as root, THREE, REV, SPAN, R, LEVEL, H, TRACKS
labels={
    'REV': REV,
    'NUMBER': 'Three' if THREE else 'Five',
    'SPAN': f'{SPAN:g}',
    'DIAMETER': f'{2*R:g}',
    'DISH': f'{H-LEVEL:g}',
    'OUTER': f"{TRACKS[-1]['radius']:g}",
    'FLOOR': f"{TRACKS[0]['floor']:g}",
    'ABOVE': f"{10-TRACKS[-1]['depth']:g}",
}

def expand(name):
    text = read(src / name)
    for key, value in labels.items():
        text = text.replace('__' + key + '__', value)
    return text


build_pages(root, expand("viewer.template"), expand("viewer.js"), read(root / "shape.json"),
            read(src / ("three-notes.html" if THREE else "notes.html")),
            title="Marble Plate", up="y", zoom=[.5, 5],
            previews={"Section": "Section.png", "Hand test": "Hand-Test.png"})
