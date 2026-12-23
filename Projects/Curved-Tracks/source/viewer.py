"""Pack three.js, attribution and the section into a single offline file."""
from pathlib import Path
src=Path(__file__).resolve().parent
root=src.parent
def read(name):
    return (src/name).read_text(encoding='utf-8-sig')
html=read('viewer.template').replace('__DATA__',(root/'assembly.json').read_text())
html=html.replace('__LIB__',read('package/build/three.min.js')).replace('__LICENSE__',read('package/LICENSE'))
(root/'Review.html').write_text(html,encoding='utf-8')
