from pathlib import Path
import sys
src=Path(__file__).resolve().parent
if not (src/'workshop.py').exists():
    sys.path.insert(0,str(src.parents[2]/'Tools'/'Automata'))
import runpy
tools=src if (src/'automata_studio.py').exists() else src.parents[2]/'Tools'/'Automata'
studio=runpy.run_path(str(tools/'automata_studio.py'))
model=studio['model']
if __name__=='__main__':studio['cover'](src.parent)
