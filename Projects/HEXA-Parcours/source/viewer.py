from pathlib import Path
import sys

src = Path(__file__).resolve().parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(src.parents[2] / "Tools/Rendering"))
from viewer_pages import assembly_pages

assembly_pages(src, overlay='<div id="tap">Select a tile or tap + to extend</div>',
               previews={'Rock':'Rock.png', 'Pebbles':'Pebbles.png', 'Sand':'Sand.png'},
               pitch=[-1.55, 1.55],
               zoom=[.5, 8],
               reset="Fit view")
