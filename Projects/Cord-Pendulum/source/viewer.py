"""Rebuild from the project checkout or its extracted archive."""
from pathlib import Path
import sys
folder=Path(__file__).resolve().parents[1]
tools=folder.parents[1]/"Tools"
if not (folder/"source/lanes.py").exists():
    sys.path[:0]=[str(tools/name) for name in ("Cord","Rendering","DXF")]
from lanes import build
if __name__=="__main__":
    build(folder)
