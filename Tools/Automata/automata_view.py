"""Build both offline pages without requiring CAD or Blender."""
from pathlib import Path
import sys
from html import escape

def pages(src,meta):
    root=src.parent
    shared=Path(__file__).resolve().parent
    offline=(src/'viewer_pages.py').is_file()
    sys.path.insert(0,str(src if offline else shared.parent/'Rendering'))
    from viewer_pages import build_pages
    package=src/'package' if offline else shared.parent/'Originals/package'
    def read(path):
        return path.read_text(encoding='utf-8-sig')
    html=read(shared/'automata.template')
    for key,value in meta.items():
        html=html.replace('__'+key+'__',escape(value))
    html=html.replace('__NAME__',root.name).replace('__DATA__',read(root/'assembly.json'))
    html=html.replace('__LIB__',read(package/'build/three.min.js')).replace('__LICENSE__',read(package/'LICENSE'))
    build_pages(root,meta['TITLE'],meta.get('REVISION','R01'),html,read(src/'notes.html'))
