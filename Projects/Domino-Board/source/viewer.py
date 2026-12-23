from pathlib import Path
import json
p=Path(__file__).resolve().parent
data=json.loads((p/'assembly.json').read_text())
for v,f in data['meshes'].values():
    for pt in v: pt[:]=[round(x,5) for x in pt]
template=(p/'viewer.template').read_text(encoding='utf-8-sig')
text=template.replace('__THREE__',(p/'package/build/three.min.js').read_text(encoding='utf8')).replace('__LICENSE__',(p/'package/LICENSE').read_text(encoding='utf8')).replace('__DATA__',json.dumps(data,separators=(',',':')))
(p/'Review.html').write_text(text,encoding='utf8')
