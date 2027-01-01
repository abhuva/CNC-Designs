"""Use the shared Domino adapter in the checkout or its bundled copy offline."""
from pathlib import Path
import sys

project = Path(__file__).resolve().parent.parent
if not (project / "source/domino_viewer.py").exists():
    sys.path.insert(0, str(project.parent / "Domino-Board/source"))
from domino_viewer import build

build(project, base_project=True)
