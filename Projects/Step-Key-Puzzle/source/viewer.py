"""Build the Step Key Puzzle viewer, design notes and printable cards."""
import sys
from pathlib import Path

src = Path(__file__).resolve().parent
folder = src.parent
if not (src / "viewer_pages.py").is_file():
    sys.path.insert(0, str(folder.parents[1] / "Tools" / "Rendering"))
import viewer_pages as pages


if __name__ == "__main__":
    script = "\n".join(pages.read(src / f) for f in ("mechanism.js", "physics.js", "viewer.js"))
    pages.build_pages(folder, pages.read(src / "controls.html"), script, "{}",
                      pages.read(src / "notes.html"), up="y",
                      previews={"whole":"Board.png", "joint":"Joint.png", "centre":"Centre.png",
                                "count":"Counter.png", "drain":"Return.png", "slides":"Sliders.png"},
                      alt="Wooden 4 by 4 marble puzzle with five keys and a return",
                      label="Step Key puzzle. D F J K turn pairs. Space steps. Set up changes the caps.")
    paper = "\n".join(pages.read(src / f) for f in ("mechanism.js", "paper.js"))
    handbook = pages.read(src / "handbook.html").replace("__MECHANISM__",paper)
    (folder / "Handbook.html").write_bytes((handbook+"\n").encode())
