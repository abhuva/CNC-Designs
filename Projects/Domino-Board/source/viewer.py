"""Build Domino or its earlier frame with the shared viewer."""
from pathlib import Path
import sys
from domino_viewer import build

project = Path(__file__).resolve().parent.parent
previous = "--r05" in sys.argv
build(project / "R05" if previous else project, previous=previous)
