from pathlib import Path
import json
p=Path(__file__).resolve().parent
src=p
root=p.parent
assembly=p/'assembly.json'
if assembly.exists():
    data=json.loads(assembly.read_text())
else:
    # The published viewer embeds the assembly on a fresh checkout.
    page=(root/'Review.html').read_text(encoding='utf-8')
    data,_=json.JSONDecoder().raw_decode(page.rsplit('const data=',1)[1])
for v,f in data['meshes'].values():
    for pt in v: pt[:]=[round(x,5) for x in pt]
template=(p/'viewer.template').read_text(encoding='utf-8-sig')
html=template.replace('__THREE__',(p/'package/build/three.min.js').read_text(encoding='utf8')).replace('__LICENSE__',(p/'package/LICENSE').read_text(encoding='utf8')).replace('__DATA__',json.dumps(data,separators=(',',':')))
# The downloadable ZIP carries the shared page builder beside this script.
import sys
sys.path.insert(0, str(src.parents[2] / "Tools" / "Rendering") if not (src / "viewer_pages.py").is_file() else str(src))
from viewer_pages import build_pages
build_pages(root, "Domino Board", "R04", html, (src / "notes.html").read_text(encoding="utf-8"), credit=True)
