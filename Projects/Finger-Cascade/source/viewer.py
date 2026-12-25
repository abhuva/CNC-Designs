"""Pack three.js, attribution and the Finger Cascade assembly into a single offline file."""
from pathlib import Path
src=Path(__file__).resolve().parent
root=src.parent
def read(name):
    return (src/name).read_text(encoding='utf-8-sig')
html=read('viewer.template').replace('__DATA__',(root/'assembly.json').read_text())
html=html.replace('__LIB__',read('package/build/three.min.js')).replace('__LICENSE__',read('package/LICENSE'))
# The downloadable ZIP carries the shared page builder beside this script.
import sys
sys.path.insert(0, str(src.parents[2] / "Tools" / "Rendering") if not (src / "viewer_pages.py").is_file() else str(src))
from viewer_pages import build_pages
build_pages(root, "Finger Cascade", "R01", html, (src / "notes.html").read_text(encoding="utf-8"))
