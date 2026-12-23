from pathlib import Path
import json
p=Path(__file__).resolve().parent
data=json.loads((p/'assembly.json').read_text())
for v,f in data['meshes'].values():
    for pt in v: pt[:]=[round(x,5) for x in pt]
template=(p/'viewer.template').read_text(encoding='utf-8-sig')
text=template.replace('__THREE__',(p/'package/build/three.min.js').read_text(encoding='utf8')).replace('__LICENSE__',(p/'package/LICENSE').read_text(encoding='utf8')).replace('__DATA__',json.dumps(data,separators=(',',':')))
# Published project ZIPs carry the shared controls beside this script.
controls=p/'display.html'
if not controls.is_file():
    controls=p.parents[2]/'Tools/Rendering/display.html'
text=text.replace('__DISPLAY__',controls.read_text(encoding='utf-8'))
(p/'Review.html').write_text(text,encoding='utf8')
