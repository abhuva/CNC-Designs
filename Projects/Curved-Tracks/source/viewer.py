from pathlib import Path
import sys

src = Path(__file__).resolve().parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(src.parents[2] / "Tools/Rendering"))
from viewer_pages import assembly_pages

assembly_pages(src, previews={'Lane':'Curved-Tracks.png', 'Joined':'Together.png', 'Magnet':'Joint.png'})
