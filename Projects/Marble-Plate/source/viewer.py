"""Pack three.js, attribution and the section into a single offline file."""
from pathlib import Path
src=Path(__file__).resolve().parent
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
def read(name):
    return (src/name).read_text(encoding='utf-8-sig')
html=read('viewer.template').replace('__DATA__',(root/'shape.json').read_text())
for key,value in labels.items():
    html=html.replace('__'+key+'__',value)
html=html.replace('__LIB__',read('package/build/three.min.js')).replace('__LICENSE__',read('package/LICENSE'))
# The downloadable ZIP carries the shared page builder beside this script.
import sys
sys.path.insert(0, str(src.parents[2] / "Tools" / "Rendering") if not (src / "viewer_pages.py").is_file() else str(src))
from viewer_pages import build_pages
build_pages(root, "Marble Plate", REV, html, read("three-notes.html" if THREE else "notes.html"))
