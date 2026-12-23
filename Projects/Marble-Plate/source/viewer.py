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
# Published project ZIPs carry the shared controls beside this script.
controls=src/'display.html'
if not controls.is_file():
    controls=src.parents[2]/'Tools/Rendering/display.html'
html=html.replace('__DISPLAY__',controls.read_text(encoding='utf-8'))
(root/'Review.html').write_text(html,encoding='utf-8')
