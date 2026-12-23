"""Pack three.js, attribution and the Finger Cascade assembly into a single offline file."""
from pathlib import Path
src=Path(__file__).resolve().parent
root=src.parent
def read(name):
    return (src/name).read_text(encoding='utf-8-sig')
html=read('viewer.template').replace('__DATA__',(root/'assembly.json').read_text())
html=html.replace('__LIB__',read('package/build/three.min.js')).replace('__LICENSE__',read('package/LICENSE'))
# Published project ZIPs carry the shared controls beside this script.
controls=src/'display.html'
if not controls.is_file():
    controls=src.parents[2]/'Tools/Rendering/display.html'
html=html.replace('__DISPLAY__',controls.read_text(encoding='utf-8'))
(root/'Review.html').write_bytes(html.encode('utf-8'))
